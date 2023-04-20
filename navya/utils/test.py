import frappe
import datetime
import calendar


@frappe.whitelist()
def test_ask():
	nte=frappe.get_doc({
		'doctype': 'Item',
		'item_code':'pkkkesdsds',
		"item_group":"All Item Groups"

})
	nte.insert()
	frappe.logger().debug(f"fuels")
	frappe.db.commit()


#get all date of last month
@frappe.whitelist()
def get_last_month_date():
	from datetime import date, timedelta, datetime
	month = datetime.now().month
	if month!=1:
		month=month-1
		print(month)
		year = datetime.now().year
		number_of_days = calendar.monthrange(year,month)[1]
		first_date = date(year, month, 1)
		last_date = date(year, month, number_of_days)
		delta = last_date - first_date
		return [(first_date + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(delta.days + 1)]
	if month==1:
		month=12
		print(month)
		year = datetime.now().year
		number_of_days = calendar.monthrange(year,month)[1]
		first_date = date(year, month, 1)
		last_date = date(year, month, number_of_days)
		delta = last_date - first_date
		return [(first_date + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(delta.days + 1)]




@frappe.whitelist()
def get_all_sunday_of(year=None):
    # January 1st of the given year
	from datetime import date, timedelta
	today = datetime.date.today()
	year = today.year
	dt = date(year, 1, 1)
	# First Sunday of the given year       
	dt += timedelta(days = 6 - dt.weekday())  
	
	while dt.year == year:
		yield dt
		dt += timedelta(days = 7)


@frappe.whitelist()
def get_all_sunday_of_yr():
    # January 1st of the given year
	from datetime import date, timedelta
	today = datetime.date.today()
	year = today.year
	all_sunday=[]
	for s in get_all_sunday_of(year):
		all_sunday.append(str(s))
	

	return all_sunday



   