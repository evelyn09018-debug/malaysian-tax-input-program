# SQITK3073 Individual Project — Malaysian Tax Input Program

## Files
- `main.py`: Main menu, registration/login, tax calculation workflow.
- `functions.py`: Validation, YA 2026 progressive tax calculation, pandas CSV functions.
- `users.csv`: Local user registration data. Do not publish real IC information.
- `tax_records.csv`: Five assignment test cases and any local tax records.
- `requirements.txt`: Required Python library.

## Run in PyCharm
1. Open this project folder in PyCharm.
2. Configure a Python 3 interpreter.
3. Open the PyCharm Terminal and run `pip install -r requirements.txt`.
4. Run `main.py`.
5. Choose option 3 to calculate, save and display test cases T01–T05.
6. Choose option 1 to register, then option 2 to log in.

## Important privacy note
The assignment requires the last four digits of a 12-digit IC number as the password and asks for IC information to be stored in `users.csv`. This is a coursework design, not secure authentication. Do not enter real IC details for screenshots or upload `users.csv` containing real personal data to a public GitHub repository. The `.gitignore` excludes `users.csv`.

## Tax calculation assumptions
The program applies the tax bands and RM400 individual rebate exactly as stated in the assignment brief (YA 2026). The RM400 rebate is applied only when chargeable income does not exceed RM35,000, and it is limited to the tax before rebate so final tax cannot be negative.
