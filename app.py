from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'finzee_secret_key'

# Database initialization
def init_db():
    conn = sqlite3.connect('finzee.db')
    c = conn.cursor()
    
    # Create users table
    c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        rewards INTEGER DEFAULT 0
    )
    ''')
    
    # Create challenges table
    c.execute('''
    CREATE TABLE IF NOT EXISTS challenges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        challenge_type TEXT NOT NULL,
        goal_amount REAL NOT NULL,
        current_amount REAL DEFAULT 0,
        completed BOOLEAN DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create expenses table
    c.execute('''
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        savings REAL,
        pocket_money REAL,
        monthly_salary REAL,
        daily_expense REAL,
        daily_saving REAL,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create learning progress table
    c.execute('''
    CREATE TABLE IF NOT EXISTS learning (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        topic TEXT NOT NULL,
        progress INTEGER DEFAULT 0,
        quiz_score INTEGER DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Routes
@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = sqlite3.connect('finzee.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user[4], password):
            session['user_id'] = user[0]
            session['name'] = f"{user[1]} {user[2]}"
            session['email'] = user[3]
            flash('Login successful!', 'success')
            return redirect(url_for('welcome'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        password = request.form['password']
        
        hashed_password = generate_password_hash(password)
        
        conn = sqlite3.connect('finzee.db')
        c = conn.cursor()
        
        try:
            c.execute("INSERT INTO users (first_name, last_name, email, password) VALUES (?, ?, ?, ?)",
                     (first_name, last_name, email, hashed_password))
            conn.commit()
            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already exists', 'danger')
        finally:
            conn.close()
    
    return render_template('signup.html')

@app.route('/welcome')
def welcome():
    if 'user_id' not in session:
        flash('Please login first', 'danger')
        return redirect(url_for('login'))
    
    return render_template('welcome.html', name=session.get('name'))

@app.route('/learn')
def learn():
    if 'user_id' not in session:
        flash('Please login first', 'danger')
        return redirect(url_for('login'))
    
    # Get user's learning progress
    conn = sqlite3.connect('finzee.db')
    c = conn.cursor()
    c.execute("SELECT topic, progress, quiz_score FROM learning WHERE user_id = ?", (session['user_id'],))
    learning_progress = c.fetchall()
    conn.close()
    
    # If no progress found, initialize with default topics
    if not learning_progress:
        topics = ['Budgeting', 'Investing', 'Saving', 'Credit', 'Taxes']
        conn = sqlite3.connect('finzee.db')
        c = conn.cursor()
        for topic in topics:
            c.execute("INSERT INTO learning (user_id, topic) VALUES (?, ?)", (session['user_id'], topic))
        conn.commit()
        c.execute("SELECT topic, progress, quiz_score FROM learning WHERE user_id = ?", (session['user_id'],))
        learning_progress = c.fetchall()
        conn.close()
    
    return render_template('learn.html', learning_progress=learning_progress)

@app.route('/challenge')
def challenge():
    if 'user_id' not in session:
        flash('Please login first', 'danger')
        return redirect(url_for('login'))
    
    # Get user's challenges
    conn = sqlite3.connect('finzee.db')
    c = conn.cursor()
    c.execute("SELECT id, challenge_type, goal_amount, current_amount, completed FROM challenges WHERE user_id = ?", 
              (session['user_id'],))
    challenges = c.fetchall()
    conn.close()
    
    return render_template('challenge.html', challenges=challenges)

@app.route('/add_challenge', methods=['POST'])
def add_challenge():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'})
    
    challenge_type = request.form['challenge_type']
    goal_amount = request.form['goal_amount']
    
    conn = sqlite3.connect('finzee.db')
    c = conn.cursor()
    c.execute("INSERT INTO challenges (user_id, challenge_type, goal_amount) VALUES (?, ?, ?)",
             (session['user_id'], challenge_type, goal_amount))
    conn.commit()
    conn.close()
    
    flash('Challenge added successfully!', 'success')
    return redirect(url_for('challenge'))

@app.route('/update_challenge', methods=['POST'])
def update_challenge():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'})
    
    challenge_id = request.form['challenge_id']
    current_amount = request.form['current_amount']
    
    conn = sqlite3.connect('finzee.db')
    c = conn.cursor()
    
    # Get challenge details
    c.execute("SELECT goal_amount, completed FROM challenges WHERE id = ? AND user_id = ?", 
              (challenge_id, session['user_id']))
    challenge = c.fetchone()
    
    if not challenge:
        conn.close()
        return jsonify({'success': False, 'message': 'Challenge not found'})
    
    goal_amount = challenge[0]
    completed = challenge[1]
    
    # Update challenge amount
    c.execute("UPDATE challenges SET current_amount = ? WHERE id = ?", (current_amount, challenge_id))
    
    # Check if challenge is completed
    if float(current_amount) >= float(goal_amount) and not completed:
        c.execute("UPDATE challenges SET completed = 1 WHERE id = ?", (challenge_id,))
        # Add rewards to user
        c.execute("UPDATE users SET rewards = rewards + 100 WHERE id = ?", (session['user_id'],))
        flash('Congratulations! You completed a challenge and earned 100 reward points!', 'success')
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('challenge'))

@app.route('/expense')
def expense():
    if 'user_id' not in session:
        flash('Please login first', 'danger')
        return redirect(url_for('login'))
    
    # Get user's expense records
    conn = sqlite3.connect('finzee.db')
    c = conn.cursor()
    c.execute("SELECT date, savings, pocket_money, monthly_salary, daily_expense, daily_saving FROM expenses WHERE user_id = ? ORDER BY date DESC", 
              (session['user_id'],))
    expenses = c.fetchall()
    conn.close()
    
    return render_template('expense.html', expenses=expenses)

@app.route('/add_expense', methods=['POST'])
def add_expense():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'})
    
    date = request.form['date']
    savings = request.form['savings']
    pocket_money = request.form['pocket_money']
    monthly_salary = request.form['monthly_salary']
    daily_expense = request.form['daily_expense']
    daily_saving = request.form['daily_saving']
    
    conn = sqlite3.connect('finzee.db')
    c = conn.cursor()
    c.execute("INSERT INTO expenses (user_id, date, savings, pocket_money, monthly_salary, daily_expense, daily_saving) VALUES (?, ?, ?, ?, ?, ?, ?)",
             (session['user_id'], date, savings, pocket_money, monthly_salary, daily_expense, daily_saving))
    conn.commit()
    conn.close()
    
    flash('Expense record added successfully!', 'success')
    return redirect(url_for('expense'))

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        flash('Please login first', 'danger')
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('finzee.db')
    c = conn.cursor()
    
    # Get user details
    c.execute("SELECT first_name, last_name, email, rewards FROM users WHERE id = ?", (session['user_id'],))
    user = c.fetchone()
    
    # Get completed challenges
    c.execute("SELECT challenge_type, goal_amount FROM challenges WHERE user_id = ? AND completed = 1", (session['user_id'],))
    completed_challenges = c.fetchall()
    
    # Get learning progress
    c.execute("SELECT topic, progress, quiz_score FROM learning WHERE user_id = ?", (session['user_id'],))
    learning_progress = c.fetchall()
    
    # Get latest expense record
    c.execute("SELECT savings, daily_saving FROM expenses WHERE user_id = ? ORDER BY date DESC LIMIT 1", (session['user_id'],))
    expense = c.fetchone()
    
    conn.close()
    
    return render_template('profile.html', user=user, completed_challenges=completed_challenges, 
                          learning_progress=learning_progress, expense=expense)

@app.route('/contact')
def contact():
    if 'user_id' not in session:
        flash('Please login first', 'danger')
        return redirect(url_for('login'))
    
    return render_template('contact.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)