import unittest
from unittest.mock import patch

import main


class RASupportSystemTests(unittest.TestCase):
    @patch("main.check_people", return_value="known person")
    @patch("builtins.input", side_effect=["2", "Kento", "q"])
    def test_menu_checks_a_resident_and_quits(self, mock_input, mock_check_people):
        with patch("builtins.print") as mock_print:
            main.RASupportSystem().run()

        mock_check_people.assert_called_once_with("Kento")
        mock_print.assert_any_call("known person")
        mock_print.assert_any_call("Goodbye.")

    @patch("main.add_to_dictionary")
    @patch("builtins.input", side_effect=["4", "New Resident", "not-a-number", "q"])
    def test_invalid_tech_id_does_not_stop_the_menu(
        self, mock_input, mock_add_to_dictionary
    ):
        with patch("builtins.print") as mock_print:
            main.RASupportSystem().run()

        mock_add_to_dictionary.assert_not_called()
        self.assertTrue(
            any(
                isinstance(call.args[0], ValueError)
                and "not-a-number" in str(call.args[0])
                for call in mock_print.call_args_list
            )
        )
        mock_print.assert_any_call("Goodbye.")


if __name__ == "__main__":
    unittest.main()
