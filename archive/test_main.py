import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class RASupportSystemTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.warnings_file = Path(self.temporary_directory.name) / "Warnings.txt"
        self.access_log_file = Path(self.temporary_directory.name) / "AccessLog.txt"
        self.warnings_patch = patch.object(main, "WARNINGS_FILE", self.warnings_file)
        self.access_patch = patch.object(main, "ACCESS_LOG_FILE", self.access_log_file)
        self.warnings_patch.start()
        self.access_patch.start()
        self.warnings_file.write_text("", encoding="utf-8")

    def tearDown(self):
        self.warnings_patch.stop()
        self.access_patch.stop()
        self.temporary_directory.cleanup()

    @patch("builtins.input", side_effect=["2", "Kento", "q"])
    def test_menu_checks_a_resident_and_quits(self, mock_input):
        with patch("builtins.print") as mock_print:
            main.RASupportSystem().run()

        mock_print.assert_any_call("known person")
        mock_print.assert_any_call("Kento has 0 warning(s).")
        mock_print.assert_any_call("Goodbye.")

    @patch("main.add_to_dictionary")
    @patch("builtins.input", side_effect=["4", "New Resident", "not-a-number", "q"])
    def test_invalid_tech_id_does_not_stop_the_menu(self, mock_input, mock_add):
        with patch("builtins.print") as mock_print:
            main.RASupportSystem().run()

        mock_add.assert_not_called()
        self.assertTrue(
            any(
                isinstance(call.args[0], ValueError)
                and "not-a-number" in str(call.args[0])
                for call in mock_print.call_args_list
            )
        )
        mock_print.assert_any_call("Goodbye.")

    def test_extended_warning_comment_is_saved_and_shown(self):
        app = main.RASupportSystem()
        with patch("builtins.print") as mock_print:
            with patch(
                "builtins.input", side_effect=["Kento", "Please meet with the RA"]
            ):
                app._issue_extended_warning()
            with patch("builtins.input", return_value="Kento"):
                app._check_resident()

        self.assertIn(
            "Kento|extended|Please meet with the RA\n",
            self.warnings_file.read_text(encoding="utf-8"),
        )
        mock_print.assert_any_call("Extended warning issued to Kento.")
        mock_print.assert_any_call("Kento has 1 warning(s).")
        mock_print.assert_any_call("- extended: Please meet with the RA")

    @patch("builtins.input", side_effect=["Kento", "1812947"])
    def test_temporary_key_requires_matching_id_and_logs_grant(self, mock_input):
        app = main.RASupportSystem()

        with patch("builtins.print") as mock_print:
            app._check_temporary_key_access()

        self.assertIn("|1812947|", self.access_log_file.read_text(encoding="utf-8"))
        mock_print.assert_called_once_with("Temporary key access granted.")

    @patch("builtins.input", side_effect=["Kento", "0"])
    def test_temporary_key_rejects_wrong_id(self, mock_input):
        app = main.RASupportSystem()

        with patch("builtins.print") as mock_print:
            app._check_temporary_key_access()

        self.assertFalse(self.access_log_file.exists())
        mock_print.assert_called_once_with("Access denied.")

    @patch("builtins.input", side_effect=["kento", "1812947"])
    def test_temporary_key_requires_exact_name_case(self, mock_input):
        app = main.RASupportSystem()

        with patch("builtins.print") as mock_print:
            app._check_temporary_key_access()

        self.assertFalse(self.access_log_file.exists())
        mock_print.assert_called_once_with("Access denied.")

    @patch("builtins.input", side_effect=["100", "1", "Room 204"])
    def test_noise_trigger_warns_closest_room_with_required_comment(self, mock_input):
        app = main.RASupportSystem()

        with patch("builtins.print") as mock_print:
            app._check_noise_level()

        self.assertIn(
            "Room 204|noise|High noise levels\n",
            self.warnings_file.read_text(encoding="utf-8"),
        )
        mock_print.assert_called_once_with(
            "Warning issued to Room 204: High noise levels."
        )


if __name__ == "__main__":
    unittest.main()
