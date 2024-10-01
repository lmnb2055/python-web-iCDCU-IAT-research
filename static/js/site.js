jQuery(document).ready(function(){
    detect_Space();
});

function detect_Space() {
    document.addEventListener('keydown', function(event) {
        var keystroke = event.key.toUpperCase(); //alert(keystroke);
        if (keystroke==' ') {
            var time_start = new Date().toISOString().replace('T',' ').replace('Z',''); //alert(time_start);
            jQuery('#time_start').val(time_start);
            jQuery('#step_start').addClass('d-none');
            jQuery('#step_info').removeClass('d-none');
            jQuery('div.item_div:first').removeClass('d-none');
        }
    });

}

function detect_EI() {
    document.addEventListener('keydown', function(event) {
        var itemCurr = jQuery('#item_curr').text();
        var itemTot = jQuery('#item_tot').text();
        var roundCurr = jQuery('#round_curr').text();
        var roundTot = jQuery('#round_tot').text();
        //
        var keystroke = event.key.toUpperCase(); //alert(keystroke);
        // detect E or I key stroke
        if (keystroke === 'E' || keystroke === 'I') {
            //alert('The ' + keystroke + ' key was pressed.');
            // find the first unhidden prompt
            var itemDivId = '';
            var itemDivId2 = '';
            var itemId = '';
            jQuery('div.item_div').each(function(){ 
                itemDivId = this.id; //alert(itemDivId);
                itemInd = parseInt(itemDivId.split('_')[2]);
                itemDivId2 = 'item_div_' + (itemInd+1); //alert(itemDivId2);
                itemId = jQuery('#'+itemDivId).find('h1.item').attr('id'); //alert(itemId);
                itemDesc = jQuery('#'+itemDivId).find('h1.item').text(); //alert(itemDesc);
                if (!jQuery('#'+itemDivId).hasClass('d-none')) { return false; } 
            });
            //alert(itemDivId+'|'+itemDivId2+'|'+itemId);
            var answer = jQuery('#'+itemId+'_answer').val(); //alert(answer);
            if (keystroke!=answer) {
                //jQuery('#'+itemId+'_true').addClass('d-none');
                jQuery('#'+itemId+'_false').removeClass('d-none');;
            } else {
                //jQuery('#'+itemId+'_true').removeClass('d-none');
                jQuery('#'+itemId+'_false').addClass('d-none');
                // update database async
                var time_end = new Date().toISOString().replace('T',' ').replace('Z',''); //alert(time_end);
                data = {
                    'test_id': jQuery('#test_id').val(),
                    'iat_id': jQuery('#iat_id').val(),
                    'iat_desc': jQuery('#iat_desc').val(),
                    'round_id': roundCurr, 
                    'catg_id': jQuery('#catg_id_' + answer).val(),
                    'catg_desc': jQuery('#catg_desc_' + answer).text(),
                    'item_id': itemId.replace('item_',''),
                    'item_desc': itemDesc,
                    'keystroke': keystroke,
                    'answer': answer,
                    'time_start': jQuery('#time_start').val(),
                    'time_end': time_end
                }
                //alert(JSON.stringify(data));
                jQuery.ajax({
                    url: '/test/1',
                    type: 'POST',
                    contentType: 'application/json',
                    data: JSON.stringify(data),
                    success: function(d){
                        // timeout 0.3 second
                        if (itemCurr==itemTot) {
                            if (roundCurr==roundTot) {
                                jQuery('#item_div_next').addClass('d-none'); //alert('hide next');
                                jQuery('#item_div_finished').removeClass('d-none'); //alert('show finished');
                            } else {
                                jQuery('#item_div_next').removeClass('d-none'); //alert('show next');
                                jQuery('#item_div_finished').addClass('d-none'); //alert('hide finished');
                            }
                        } else {
                            setTimeout(function(){
                                jQuery('#'+itemDivId).addClass('d-none');
                                jQuery('#'+itemDivId2).removeClass('d-none');
                                itemNext = parseInt(itemCurr)+1;
                                jQuery('#item_curr').html(itemNext);
                                jQuery('#item_div_next').addClass('d-none'); //alert('show next');
                                jQuery('#item_div_finished').addClass('d-none'); //alert('hide finished');
                                //
                                var time_start = new Date().toISOString().replace('T',' ').replace('Z',''); //alert(time_start);
                                jQuery('#time_start').val(time_start);
                            }, 300);
                            
                        }
                        
                    }
                });
            }
        }
    });
}
