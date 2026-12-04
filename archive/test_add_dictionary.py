import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import add_dictionary
from add_dictionary import add_to_dictionary, find_person, people
from check_key_access import check_key_access
from person_list import check_people


class ResidentDictionaryTests(unittest.TestCase):
    def setUp(self):
        self.original_people = copy.deepcopy(people)
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.residents_file = Path(self.temporary_directory.name) / "Residents.txt"
        self.residents_file.write_text(
            "".join(
                f"{name}|{record['tech_id']}\n"
                for name, record in self.original_people.items()
            ),
            encoding="utf-8",
        )
        self.residents_file_patch = patch.object(
            add_dictionary, "RESIDENTS_FILE", self.residents_file
        )
        self.residents_file_patch.start()

    def tearDown(self):
        people.clear()
        people.update(self.original_people)
        self.residents_file_patch.stop()
        self.temporary_directory.cleanup()

    def test_existing_residents_are_available_to_both_lookups(self):
        self.assertEqual(check_people("sAyHaN"), "known person")
        self.assertEqual(check_people("unknown"), "unknown person")
        self.assertTrue(check_key_access("Kento", 1812947))
        self.assertFalse(check_key_access("kento", 1812947))
        self.assertFalse(check_key_access("Marco", 1812947))

    def test_adding_resident_updates_shared_dictionary_and_text_file(self):
        add_to_dictionary(" New Resident ", 12345)

        self.assertEqual(find_person("new resident")["tech_id"], 12345)
        self.assertEqual(check_people("NEW RESIDENT"), "known person")
        self.assertTrue(check_key_access("New Resident", 12345))
        self.assertIn("New Resident|12345\n", self.residents_file.read_text())
        self.assertEqual(add_dictionary.load_people(), people)

    def test_duplicate_tech_id_is_rejected(self):
        add_to_dictionary("First Resident", 12345)

        with self.assertRaisesRegex(ValueError, "already assigned"):
            add_to_dictionary("Second Resident", 12345)

    def test_invalid_name_or_tech_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "name cannot be empty"):
            add_to_dictionary("  ", 12345)
        with self.assertRaisesRegex(ValueError, "positive whole number"):
            add_to_dictionary("New Resident", 0)

    def test_updating_resident_changes_tech_id(self):
        add_to_dictionary("kento", 54321)

        self.assertTrue(check_key_access("Kento", 54321))
        self.assertFalse(check_key_access("Kento", 1812947))
        self.assertEqual(find_person("KENTO")["tech_id"], 54321)

    def test_invalid_text_record_is_reported(self):
        self.residents_file.write_text("New Resident|not-an-id\n", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "positive whole number"):
            add_dictionary.load_people()


if __name__ == "__main__":
    unittest.main()
