# Sahulat — Bill Management Platform

## Features
- Dark charcoal and teal professional interface.
- Dashboard for total, paid, unpaid, overdue and outstanding bills.
- Person name and unique Person ID on every bill record.
- Bill direction: Sent to person or Received from person.
- Filter records by person, payment status and direction.
- Admin overview with unpaid totals grouped by person.
- Mark unpaid bills as paid and store payment dates.
- Analytics and CSV exports.
- Existing CSV records are upgraded automatically and retained.

## Run
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run `pip install -r requirements.txt`.
4. Run `streamlit run app.py`.

Use the same Person ID whenever recording another bill for the same person. This lets the Admin overview group that person's unpaid bills correctly.

Data is stored locally in `data/bills.csv`. This prototype does not include login, cloud sync or role-based admin security.
