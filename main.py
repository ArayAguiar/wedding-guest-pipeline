"""
main.py
CLI menu for the wedding guest pipeline.
Run individual tasks or the full workflow from one entry point.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


def print_menu():
    print("\n" + "=" * 50)
    print("  WEDDING GUEST PIPELINE")
    print("=" * 50)
    print()
    print("  [1] Upload guests from CSV to Supabase")
    print("  [2] View guest summary from Supabase")
    print("  [3] Generate PDF invitations")
    print("  [4] Export seating plan to CSV")
    print("  [5] Exit")
    print()
    print("=" * 50)


def option_1_upload():
    print("\n--- Upload Guests ---")
    from upload_guests import process_csv
    process_csv()


def option_2_summary():
    print("\n--- Guest Summary ---")
    from read_guests import guests_summary
    guests_summary()


def option_3_generate():
    print("\n--- Generate Invitations ---")
    import asyncio
    from generate_invitations import generate_invitations
    asyncio.run(generate_invitations())


def option_4_seating():
    print("\n--- Export Seating Plan ---")
    from export_seating import export_guests
    export_guests()


def main():
    while True:
        print_menu()
        try:
            choice = input("Select an option (1-5): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nExiting...")
            break

        if choice == "1":
            option_1_upload()
        elif choice == "2":
            option_2_summary()
        elif choice == "3":
            option_3_generate()
        elif choice == "4":
            option_4_seating()
        elif choice == "5":
            print("\nGoodbye!")
            break
        elif choice == "":
            continue
        else:
            print("\nInvalid option. Please choose 1-5.")

        input("\nPress Enter to return to menu...")


if __name__ == "__main__":
    main()