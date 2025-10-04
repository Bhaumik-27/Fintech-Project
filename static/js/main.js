// Main JavaScript file for Finzee application

document.addEventListener('DOMContentLoaded', function() {
    // Add fade-in animation to main content
    const mainContent = document.querySelector('.container');
    if (mainContent) {
        mainContent.classList.add('fade-in');
    }

    // Handle challenge form submission
    const challengeForm = document.getElementById('challenge-form');
    if (challengeForm) {
        challengeForm.addEventListener('submit', function(e) {
            const goalAmount = document.getElementById('goal-amount').value;
            if (isNaN(goalAmount) || goalAmount <= 0) {
                e.preventDefault();
                alert('Please enter a valid amount greater than 0');
            }
        });
    }

    // Handle expense form submission
    const expenseForm = document.getElementById('expense-form');
    if (expenseForm) {
        expenseForm.addEventListener('submit', function(e) {
            const inputs = expenseForm.querySelectorAll('input[type="number"]');
            let valid = true;
            
            inputs.forEach(input => {
                if (input.value && (isNaN(input.value) || input.value < 0)) {
                    valid = false;
                }
            });
            
            if (!valid) {
                e.preventDefault();
                alert('Please enter valid amounts (must be numbers and not negative)');
            }
        });
    }

    // Update progress bars
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(bar => {
        const width = bar.getAttribute('data-progress') + '%';
        bar.style.width = width;
    });

    // Challenge update form
    const updateForms = document.querySelectorAll('.update-challenge-form');
    updateForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const currentAmount = form.querySelector('.current-amount').value;
            const goalAmount = form.querySelector('.goal-amount').textContent;
            
            if (isNaN(currentAmount) || currentAmount < 0) {
                e.preventDefault();
                alert('Please enter a valid amount');
            }
        });
    });

    // Quiz functionality
    const quizForms = document.querySelectorAll('.quiz-form');
    quizForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const questions = form.querySelectorAll('.quiz-question');
            let score = 0;
            let total = questions.length;
            
            questions.forEach(question => {
                const selectedOption = question.querySelector('input[type="radio"]:checked');
                if (selectedOption && selectedOption.value === 'correct') {
                    score++;
                    question.classList.add('correct-answer');
                } else {
                    question.classList.add('wrong-answer');
                }
            });
            
            const resultElement = form.querySelector('.quiz-result');
            resultElement.textContent = `You scored ${score} out of ${total}`;
            resultElement.style.display = 'block';
            
            // Update hidden score field for form submission
            const scoreInput = form.querySelector('input[name="score"]');
            if (scoreInput) {
                scoreInput.value = score;
            }
            
            // Show submit button to save score
            const submitBtn = form.querySelector('.submit-score');
            if (submitBtn) {
                submitBtn.style.display = 'block';
            }
        });
    });
});