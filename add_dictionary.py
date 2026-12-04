"""Read and update resident records used by the app's lookup and key modules."""

from pathlib import Path


RESIDENTS_FILE = Path(__file__).with_name("Residents.txt")


def load_people():
    """Load name|tech_id rows and reject malformed or duplicate records."""
    loaded_people = {}
    assigned_tech_ids = set()
    normalized_names = set()

    with RESIDENTS_FILE.open(encoding="utf-8") as data_file:
        for line_number, line in enumerate(data_file, 1):
            if not line.strip():
                continue
            fields = line.rstrip("\r\n").split("|")
            if len(fields) != 2:
                raise ValueError(
                    f"Resident record on line {line_number} must have 2 fields."
                )

            resident_name, tech_id_text = (field.strip() for field in fields)
            if not resident_name.strip():
                raise ValueError(
                    f"Resident name on line {line_number} cannot be empty."
                )
            normalized_name = resident_name.casefold()
            if normalized_name in normalized_names:
                raise ValueError(f"Resident {resident_name} is listed more than once.")
            normalized_names.add(normalized_name)

            try:
                tech_id = int(tech_id_text)
            except ValueError as error:
                raise ValueError(
                    f"Tech ID for {resident_name} must be a positive whole number."
                ) from error
            if tech_id <= 0:
                raise ValueError(
                    f"Tech ID for {resident_name} must be a positive whole number."
                )
            if tech_id in assigned_tech_ids:
                raise ValueError(f"Tech ID {tech_id} is assigned more than once.")
            assigned_tech_ids.add(tech_id)
            loaded_people[resident_name] = {"tech_id": tech_id}

    return loaded_people


# Other feature modules import this mapping so every lookup uses the same records.
people = load_people()


def find_person(name):
    """Find a resident for general lookups; key requests use exact matching instead."""
    normalized_name = name.strip().casefold()
    for resident_name, resident_data in people.items():
        if resident_name.casefold() == normalized_name:
            return resident_data
    return None


def add_to_dictionary(name, tech_id):
    """Add or update a resident, then persist the shared mapping to Residents.txt."""
    resident_name = name.strip()
    if not resident_name:
        raise ValueError("Resident name cannot be empty.")
    if any(character in resident_name for character in "|\r\n"):
        raise ValueError("Resident name cannot contain a pipe or newline.")
    if isinstance(tech_id, bool) or not isinstance(tech_id, int) or tech_id <= 0:
        raise ValueError("Tech ID must be a positive whole number.")

    existing_name = next(
        (
            current_name
            for current_name in people
            if current_name.casefold() == resident_name.casefold()
        ),
        None,
    )
    if any(
        current_name != existing_name and data["tech_id"] == tech_id
        for current_name, data in people.items()
    ):
        raise ValueError("Tech ID is already assigned to another resident.")

    saved_name = existing_name or resident_name
    updated_people = {
        current_name: data.copy() for current_name, data in people.items()
    }
    updated_people[saved_name] = {"tech_id": tech_id}

    # Replace the file only after the complete updated resident list is written.
    temporary_file = RESIDENTS_FILE.with_name(RESIDENTS_FILE.name + ".tmp")
    with temporary_file.open("w", encoding="utf-8") as data_file:
        for current_name, data in updated_people.items():
            data_file.write(f"{current_name}|{data['tech_id']}\n")
    temporary_file.replace(RESIDENTS_FILE)

    people.clear()
    people.update(updated_people)
