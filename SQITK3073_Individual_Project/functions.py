from pprint import pprint
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
USERS_FILE = BASE_DIR / "users.csv"
TAX_RECORDS_FILE = BASE_DIR / "tax_records.csv"

USER_COLUMNS = ["user_id", "ic_number"]
TAX_COLUMNS = [
    "user_id", "test_case_id", "year_of_assessment", "annual_income",
    "total_tax_relief", "chargeable_income", "tax_before_rebate",
    "tax_rebate", "final_tax_payable"
]

# Progressive tax bands: (upper limit, marginal tax rate).
# The first RM5,000 is taxed at 0%.
TAX_BANDS = [
    (5000, 0.00),
    (20000, 0.01),
    (35000, 0.03),
    (50000, 0.06),
    (70000, 0.11),
    (100000, 0.19),
    (400000, 0.25),
    (600000, 0.26),
    (2000000, 0.28),
    (float("inf"), 0.30),
]
INDIVIDUAL_REBATE = 400.00
REBATE_INCOME_LIMIT = 35000.00
ASSESSMENT_YEAR = 2026


def ensure_csv_files():
    """Create the required CSV files with headers if they do not exist."""
    if not USERS_FILE.exists():
        pd.DataFrame(columns=USER_COLUMNS).to_csv(USERS_FILE, index=False)
    if not TAX_RECORDS_FILE.exists():
        pd.DataFrame(columns=TAX_COLUMNS).to_csv(TAX_RECORDS_FILE, index=False)


def read_csv_safely(file_path, columns):
    """Read a CSV file and return an empty DataFrame if it is missing or empty."""
    try:
        if not file_path.exists() or file_path.stat().st_size == 0:
            return pd.DataFrame(columns=columns)
        data = pd.read_csv(file_path, dtype={"user_id": str, "ic_number": str})
        for column in columns:
            if column not in data.columns:
                data[column] = ""
        return data[columns]
    except (pd.errors.EmptyDataError, pd.errors.ParserError, OSError) as error:
        print(f"Warning: Unable to read {file_path.name}: {error}")
        return pd.DataFrame(columns=columns)


def validate_user_id(user_id):
    """Return True when a User ID is not blank and contains no spaces."""
    return bool(user_id) and user_id == user_id.strip() and not any(
        character.isspace() for character in user_id
    )


def validate_ic_number(ic_number):
    """Check that the IC number contains exactly 12 digits."""
    return ic_number.isdigit() and len(ic_number) == 12


def register_user():
    """Register a new user and save the User ID and IC number in users.csv."""
    ensure_csv_files()
    users = read_csv_safely(USERS_FILE, USER_COLUMNS)

    print("\n--- User Registration ---")
    while True:
        user_id = input("Create a User ID (no spaces): ").strip()
        if not validate_user_id(user_id):
            print("Invalid User ID. It must not be blank or contain spaces.")
        elif user_id in users["user_id"].astype(str).tolist():
            print("This User ID is already registered. Please choose another.")
        else:
            break

    while True:
        ic_number = input("Enter your 12-digit IC number: ").strip()
        if validate_ic_number(ic_number):
            break
        print("Invalid IC number. Please enter exactly 12 digits.")

    new_user = pd.DataFrame([{"user_id": user_id, "ic_number": ic_number}])
    updated_users = pd.concat([users, new_user], ignore_index=True)
    updated_users.to_csv(USERS_FILE, index=False)

    print("Registration successful.")
    print("Your login password is the last four digits of your IC number.")
    print("For privacy, do not upload a real IC number to a public repository.")


def login_user():
    """Authenticate a user using their User ID and the last four IC digits."""
    ensure_csv_files()
    users = read_csv_safely(USERS_FILE, USER_COLUMNS)

    print("\n--- User Login ---")
    user_id = input("User ID: ").strip()
    password = input("Password (last four IC digits): ").strip()

    matching_users = users[users["user_id"].astype(str) == user_id]
    if matching_users.empty:
        print("Login failed: User ID was not found.")
        return None

    stored_ic = str(matching_users.iloc[0]["ic_number"]).zfill(12)
    if stored_ic[-4:] == password and len(password) == 4 and password.isdigit():
        print("Login successful.")
        return user_id

    print("Login failed: Incorrect password.")
    return None


def get_positive_amount(prompt):
    """Read a non-negative monetary amount and reject invalid input."""
    while True:
        try:
            amount = float(input(prompt))
            if amount < 0:
                print("Amount cannot be negative. Please try again.")
            else:
                return round(amount, 2)
        except ValueError:
            print("Invalid amount. Please enter a number, for example 35000 or 35000.50.")


def calculate_progressive_tax(chargeable_income):
    """Calculate tax by applying each marginal rate only to its tax-band portion."""
    remaining_income = max(float(chargeable_income), 0.0)
    lower_limit = 0.0
    total_tax = 0.0

    for upper_limit, rate in TAX_BANDS:
        taxable_in_band = max(min(remaining_income, upper_limit) - lower_limit, 0.0)
        total_tax += taxable_in_band * rate
        if remaining_income <= upper_limit:
            break
        lower_limit = upper_limit

    return round(total_tax, 2)


def calculate_income_tax(annual_income, total_tax_relief):
    """
    Return chargeable income, tax before rebate, rebate, and final tax payable.
    The assignment requires a RM400 rebate when chargeable income <= RM35,000.
    """
    annual_income = max(float(annual_income), 0.0)
    total_tax_relief = max(float(total_tax_relief), 0.0)
    chargeable_income = max(annual_income - total_tax_relief, 0.0)
    tax_before_rebate = calculate_progressive_tax(chargeable_income)

    if chargeable_income <= REBATE_INCOME_LIMIT:
        tax_rebate = min(INDIVIDUAL_REBATE, tax_before_rebate)
    else:
        tax_rebate = 0.0

    final_tax_payable = max(tax_before_rebate - tax_rebate, 0.0)

    return {
        "chargeable_income": round(chargeable_income, 2),
        "tax_before_rebate": round(tax_before_rebate, 2),
        "tax_rebate": round(tax_rebate, 2),
        "final_tax_payable": round(final_tax_payable, 2),
    }


def display_tax_result(result):
    """Print the tax calculation result in a readable RM format."""
    print("\n========== TAX CALCULATION RESULT ==========")
    print(f"Year of Assessment : {result.get('year_of_assessment', ASSESSMENT_YEAR)}")
    print(f"Annual Income      : RM{result['annual_income']:,.2f}")
    print(f"Total Tax Relief   : RM{result['total_tax_relief']:,.2f}")
    print(f"Chargeable Income  : RM{result['chargeable_income']:,.2f}")
    print(f"Tax Before Rebate  : RM{result['tax_before_rebate']:,.2f}")
    print(f"Tax Rebate         : RM{result['tax_rebate']:,.2f}")
    print(f"Final Tax Payable  : RM{result['final_tax_payable']:,.2f}")
    print("============================================")


def save_tax_record(record):
    """Append one tax record to tax_records.csv without deleting old records."""
    ensure_csv_files()
    existing = read_csv_safely(TAX_RECORDS_FILE, TAX_COLUMNS)
    new_record = {column: record.get(column, "") for column in TAX_COLUMNS}
    updated = pd.concat([existing, pd.DataFrame([new_record])], ignore_index=True)
    updated.to_csv(TAX_RECORDS_FILE, index=False)


def get_user_tax_records(user_id):
    """Return only the saved tax records belonging to the specified User ID."""
    ensure_csv_files()
    records = read_csv_safely(TAX_RECORDS_FILE, TAX_COLUMNS)
    return records[records["user_id"].astype(str) == str(user_id)]


def load_tax_records():
    """Load and return all tax records as a pandas DataFrame."""
    ensure_csv_files()
    return read_csv_safely(TAX_RECORDS_FILE, TAX_COLUMNS)


def create_test_case_records():
    """Calculate, save, and display the five assignment test cases."""

    test_cases = [
        ("T01", 9000, 9000),
        ("T02", 40000, 9000),
        ("T03", 65000, 14000),
        ("T04", 120000, 18000),
        ("T05", 83000, 12000),
    ]

    # Step 1: Convert test cases into a Python List
    records_as_list = []

    for case_id, income, relief in test_cases:
        calculation = calculate_income_tax(income, relief)

        records_as_list.append([
            "ASSIGNMENT_TEST",
            case_id,
            ASSESSMENT_YEAR,
            income,
            relief,
            calculation["chargeable_income"],
            calculation["tax_before_rebate"],
            calculation["tax_rebate"],
            calculation["final_tax_payable"]
        ])

    print("\n--- Step 1: Python List ---")
    pprint(records_as_list, width=100)

    # Step 2: Convert List into Dictionaries
    records_as_dictionaries = [
        dict(zip(TAX_COLUMNS, row))
        for row in records_as_list
    ]

    print("\n--- Step 2: Python Dictionaries ---")
    for record in records_as_dictionaries:
        pprint(record, width=100)

    # Step 3: Convert Dictionaries into Pandas DataFrame
    test_dataframe = pd.DataFrame(
        records_as_dictionaries,
        columns=TAX_COLUMNS
    )

    print("\n--- Step 3: Pandas DataFrame ---")
    print(test_dataframe.to_string(index=False))

    # Step 4: Save records into CSV
    existing = load_tax_records()
    existing = existing[
        existing["test_case_id"].astype(str).str.strip() == ""
    ]

    combined = pd.concat(
        [existing, test_dataframe],
        ignore_index=True
    )

    combined.to_csv(TAX_RECORDS_FILE, index=False)

    print("\n--- Completed Assignment Test Cases ---")
    print(test_dataframe.to_string(index=False))

    print(f"\nFive test cases saved to: {TAX_RECORDS_FILE.name}")

    # Step 5: Retrieve records using pandas
    print("\n--- Retrieved Records Using pandas ---")
    print(load_tax_records().to_string(index=False))
