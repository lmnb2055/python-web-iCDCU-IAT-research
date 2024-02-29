jQuery(document).ready(function() {
    jQuery.blockUI();

    setTimeout(function(){
        jQuery.unblockUI();
    },1000);
});

/*
document.addEventListener('input', function(event) {
    if (event.target.classList.contains('user-input')) {
        var userInput = event.target.value;
        var correctAnswer = event.target.getAttribute('data-correct-answer');
        var feedbackDiv = document.getElementById('feedback_' + event.target.name.split('_')[2]);

        if (userInput.toUpperCase() !== correctAnswer) {
            feedbackDiv.style.display = 'block';
        } else {
            feedbackDiv.style.display = 'none';
        }
    }
});
*/
