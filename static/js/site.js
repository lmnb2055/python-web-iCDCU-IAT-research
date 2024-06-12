jQuery(document).ready(function(){
    
});

function detect_EI() {
    document.addEventListener('keydown', function(event) {
        var keystroke = event.key.toUpperCase();
        // detect E or I key stroke
        if (keystroke === 'E' || keystroke === 'I') {
            //alert('The ' + keystroke + ' key was pressed.');
            // find the first unhidden prompt
            var itemLen = jQuery('#item_length').val(); //alert(itemLen);
            var itemDivId = '';
            var itemInd = 0;
            var itemDivId2 = '';
            var itemId = '';
            jQuery('div.item_div').each(function(){ 
                itemDivId = this.id; //alert(itemDivId);
                itemInd = parseInt(itemDivId.split('_')[2]);
                itemDivId2 = 'item_div_' + (itemInd+1); //alert(itemDivId2);
                itemId = jQuery('#'+itemDivId).find('h1.item').attr('id'); //alert(itemId);
                if (!jQuery('#'+itemDivId).hasClass('d-none')) { return false; } 
            });
            //alert(itemDivId+'|'+itemDivId2+'|'+itemId);
            //
            var answer = jQuery('#'+itemId+'_answer').val(); //alert(answer);
            if (keystroke==answer) {
                jQuery('#'+itemId+'_true').removeClass('d-none');
                jQuery('#'+itemId+'_false').addClass('d-none');
            } else {
                jQuery('#'+itemId+'_true').addClass('d-none');
                jQuery('#'+itemId+'_false').removeClass('d-none');;
            }
            //
            if (itemInd<itemLen) {
                setTimeout(function(){
                    jQuery('#item_current').html(itemInd+1);
                    jQuery('#'+itemDivId).addClass('d-none');
                    jQuery('#'+itemDivId2).removeClass('d-none');
                }, 500);
            } else {
                jQuery('#item_div_continue').removeClass('d-none');
            }
        }
    });
}

function random_set() {
    //var res = jQuery('#res').val(); 
    //res = JSON.parse(res); alert(res.round);

}