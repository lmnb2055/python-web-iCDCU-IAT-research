jQuery(document).ready(function() {

});

function proceed_to_test() {
    var lang_code = jQuery('#lang_code').val(); //alert(lang_code);
    window.location.href = '/test/' + lang_code;
}