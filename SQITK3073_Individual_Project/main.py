
from functions import (
    register_user,
    login_user,
    get_positive_amount,
    calculate_income_tax,
    save_tax_record,
    get_user_tax_records,
    load_tax_records,
    create_test_case_records,
    display_tax_result,
)

ASSESSMENT_YEAR = 2026


def tax_calculation_menu(user_id):
    print("\n--- Malaysian Income Tax Calculator (YA 2026) ---")
    annual_income = get_positive_amount("Enter annual income (RM): ")
    total_relief = get_positive_amount("Enter total eligible tax relief (RM): ")

    result = calculate_income_tax(annual_income, total_relief)
    result.update({
        "user_id": user_id,
        "test_case_id": "",
        "year_of_assessment": ASSESSMENT_YEAR,
        "annual_income": annual_income,
        "total_tax_relief": total_relief,
    })

    display_tax_result(result)
    save_tax_record(result)
    print("\nYour tax calculation has been saved successfully.")


def view_saved_records(user_id):
    """Retrieve and display tax records belonging to the logged-in user."""
    records = get_user_tax_records(user_id)
    if records.empty:
        print("\nNo saved tax records were found for this user.")
    else:
        print("\n--- Your Saved Tax Records ---")
        print(records.to_string(index=False))


def main():
    """Display the main menu and control registration, login, and tax functions."""
    while True:
        print("\n========================================")
        print(" MALAYSIAN TAX INPUT PROGRAM - YA 2026")
        print("========================================")
        print("1. Register")
        print("2. Login")
        print("3. Run five assignment test cases")
        print("4. Exit")

        choice = input("Select an option (1-4): ").strip()

        if choice == "1":
            register_user()
        elif choice == "2":
            user_id = login_user()
            if user_id:
                while True:
                    print(f"\nWelcome, {user_id}!")
                    print("1. Calculate income tax")
                    print("2. View saved tax records")
                    print("3. Log out")
                    user_choice = input("Select an option (1-3): ").strip()

                    if user_choice == "1":
                        tax_calculation_menu(user_id)
                    elif user_choice == "2":
                        view_saved_records(user_id)
                    elif user_choice == "3":
                        print("You have logged out.")
                        break
                    else:
                        print("Invalid option. Please enter 1, 2, or 3.")
        elif choice == "3":
            create_test_case_records()
        elif choice == "4":
            print("Thank you for using the Malaysian Tax Input Program.")
            break
        else:
            print("Invalid option. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
