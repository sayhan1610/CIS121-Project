"""Menu-driven app that connects noise, resident, warning, and key workflows."""

from datetime import datetime
from pathlib import Path

# These modules provide the feature logic; this file connects them to menu actions.
from add_dictionary import add_to_dictionary, find_person
from check_key_access import check_key_access
from loop import check_audio_level
from person_list import check_people


# Keep persistent output files beside the application rather than in the caller's folder.
WARNINGS_FILE = Path(__file__).with_name("Warnings.txt")
ACCESS_LOG_FILE = Path(__file__).with_name("AccessLog.txt")


def load_warning_records():
    """Load pipe-delimited warning rows used by resident-history lookups."""
    records = []
    with WARNINGS_FILE.open(encoding="utf-8") as data_file:
        for line_number, line in enumerate(data_file, 1):
            if not line.strip():
                continue
            fields = line.rstrip("\r\n").split("|", 2)
            if len(fields) != 3 or not all(field.strip() for field in fields):
                raise ValueError(
                    f"Warning record on line {line_number} must have 3 non-empty fields."
                )
            records.append(tuple(fields))
    return records


class RASupportSystem:
    """Route menu selections to the app's individual feature modules."""

    def __init__(self):
        # Cache the warning list for the session; new warnings update it and the file.
        self.warning_records = load_warning_records()
        self.running = True

    def run(self):
        while self.running:
            self._display_menu()
            choice = input("Choose an option: ").strip().lower()
            self._handle_choice(choice)

    @staticmethod
    def _display_menu():
        print("\nRA Support System")
        print("1. Check noise level")
        print("2. Check resident and warning history")
        print("3. Request temporary key access")
        print("4. Add or update resident")
        print("5. Issue extended warning")
        print("q. Quit")

    def _handle_choice(self, choice):
        # Each branch connects one menu option to its feature-specific handler below.
        if choice == "1":
            self._check_noise_level()
        elif choice == "2":
            self._check_resident()
        elif choice == "3":
            self._check_temporary_key_access()
        elif choice == "4":
            self._add_or_update_resident()
        elif choice == "5":
            self._issue_extended_warning()
        elif choice == "q":
            print("Goodbye.")
            self.running = False
        else:
            print("Invalid option. Choose 1, 2, 3, 4, 5, or q.")

    def _check_noise_level(self):
        """Use loop.py's thresholds, then store a triggered warning in Warnings.txt."""
        try:
            audio_level = float(input("Enter the sound level in dB: ").strip())
            duration = float(input("Enter the time at that level (seconds): ").strip())
        except ValueError:
            print("Please enter valid numbers for the sound level and time.")
            return

        result = check_audio_level(audio_level, duration)
        if result == "Trigger activated.":
            room_name = input("Enter the closest room to warn: ").strip()
            if not room_name or any(character in room_name for character in "|\r\n"):
                print("Enter a valid room name.")
                return
            self._record_warning(room_name, "noise", "High noise levels")
            print(f"Warning issued to {room_name}: High noise levels.")
        else:
            print(result)

    def _check_resident(self):
        """Combine person_list.py's resident result with this resident's warning history."""
        resident_name = input("Enter the resident's name: ").strip()
        print(check_people(resident_name))
        if find_person(resident_name) is None:
            return

        records = [
            record
            for record in self.warning_records
            if record[0].casefold() == resident_name.casefold()
        ]
        print(f"{resident_name} has {len(records)} warning(s).")
        for _, warning_type, comment in records:
            print(f"- {warning_type}: {comment}")

    def _check_temporary_key_access(self):
        """Verify the exact name and ID via check_key_access.py and log a grant."""
        resident_name = input("Enter the resident's name: ").strip()
        tech_id_text = input("Enter the resident's tech ID to verify: ").strip()
        try:
            tech_id = int(tech_id_text)
        except ValueError:
            print("Access denied: tech ID must be a whole number.")
            return

        if not check_key_access(resident_name, tech_id):
            print("Access denied.")
            return

        timestamp = datetime.now().isoformat(timespec="seconds")
        with ACCESS_LOG_FILE.open("a", encoding="utf-8") as access_log:
            access_log.write(f"{resident_name}|{tech_id}|{timestamp}|granted\n")
        print("Temporary key access granted.")

    def _add_or_update_resident(self):
        """Pass validated menu input to add_dictionary.py for resident persistence."""
        resident_name = input("Enter the resident's name: ").strip()
        tech_id_text = input("Enter the resident's tech ID: ").strip()
        try:
            tech_id = int(tech_id_text)
            add_to_dictionary(resident_name, tech_id)
        except ValueError as error:
            print(error)
        else:
            print("Resident added or updated.")

    def _issue_extended_warning(self):
        """Append a commented warning for a resident already in Residents.txt."""
        resident_name = input("Enter the resident's name: ").strip()
        if find_person(resident_name) is None:
            print("Unknown resident. Add the resident before issuing a warning.")
            return

        comment = input("Enter the extended warning comment: ").strip()
        if not comment or any(character in comment for character in "|\r\n"):
            print("Enter a non-empty comment without a pipe or newline.")
            return
        self._record_warning(resident_name, "extended", comment)
        print(f"Extended warning issued to {resident_name}.")

    def _record_warning(self, recipient, warning_type, comment):
        """Persist a warning and update the in-session history used by resident checks."""
        record = (recipient, warning_type, comment)
        with WARNINGS_FILE.open("a", encoding="utf-8") as warning_file:
            warning_file.write("|".join(record) + "\n")
        self.warning_records.append(record)


def main():
    RASupportSystem().run()


if __name__ == "__main__":
    main()
