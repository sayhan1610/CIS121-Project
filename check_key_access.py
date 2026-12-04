"""Exact resident-name and tech-ID verification for temporary key requests."""

from add_dictionary import people


def check_key_access(user_name, tech_id):
    """Match both fields exactly against the resident data loaded by add_dictionary."""
    resident = people.get(user_name)
    return resident is not None and resident["tech_id"] == tech_id


if __name__ == "__main__":
    print(check_key_access("Kento", 1812947))
    print(check_key_access("Peter", 0))