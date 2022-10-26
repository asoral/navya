frappe.listview_settings['Task'] = {


	onload: function(listview) {
		 setTimeout(function(){

			 $('.list-row:contains("Completed")').css('background-color', 'green');
			  $('.list-row:contains("Working")').css('background-color', '#FF8040');
			  $('.list-row:contains("Open")').css('background-color', '#E5E4E2');
			  $('.list-row:contains("Overdue")').css('background-color', '#A70D2A');

		 },2000);

	}


};
