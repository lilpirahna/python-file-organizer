"""Tests for organizer.py. Run with:  python -m unittest -v"""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import organizer


def make_files(folder, names, text="hello"):
    """Helper: create small files with the given names inside folder."""
    for name in names:
        (Path(folder) / name).write_text(text)


class TestGetCategory(unittest.TestCase):
    def test_common_types(self):
        self.assertEqual(organizer.get_category("photo.jpg"), "Images")
        self.assertEqual(organizer.get_category("essay.docx"), "Documents")
        self.assertEqual(organizer.get_category("song.mp3"), "Audio")
        self.assertEqual(organizer.get_category("clip.mp4"), "Video")
        self.assertEqual(organizer.get_category("stuff.zip"), "Archives")
        self.assertEqual(organizer.get_category("script.py"), "Code")
        self.assertEqual(organizer.get_category("setup.exe"), "Programs")

    def test_unknown_and_no_extension(self):
        self.assertEqual(organizer.get_category("mystery.xyz"), "Other")
        self.assertEqual(organizer.get_category("README"), "Other")

    def test_uppercase_extension(self):
        # phones and cameras often save files like IMG_1234.JPG
        self.assertEqual(organizer.get_category("IMG_1234.JPG"), "Images")
        self.assertEqual(organizer.get_category("Report.PDF"), "Documents")


class TestOrganize(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_moves_files_into_categories(self):
        make_files(self.folder, ["a.jpg", "b.pdf", "c.mp3", "d.unknown"])
        summary = organizer.organize(self.folder)

        self.assertTrue((self.folder / "Images" / "a.jpg").exists())
        self.assertTrue((self.folder / "Documents" / "b.pdf").exists())
        self.assertTrue((self.folder / "Audio" / "c.mp3").exists())
        self.assertTrue((self.folder / "Other" / "d.unknown").exists())
        self.assertEqual(summary, {"Images": 1, "Documents": 1, "Audio": 1, "Other": 1})

    def test_dry_run_moves_nothing(self):
        make_files(self.folder, ["a.jpg", "b.pdf"])
        summary = organizer.organize(self.folder, dry_run=True)

        self.assertTrue((self.folder / "a.jpg").exists())
        self.assertTrue((self.folder / "b.pdf").exists())
        self.assertFalse((self.folder / "Images").exists())
        self.assertFalse((self.folder / organizer.LOG_NAME).exists())
        self.assertEqual(summary, {"Images": 1, "Documents": 1})

    def test_skips_subfolders_and_hidden_files(self):
        (self.folder / "My Folder").mkdir()
        make_files(self.folder, [".hidden", "a.txt"])
        organizer.organize(self.folder)

        self.assertTrue((self.folder / "My Folder").is_dir())
        self.assertTrue((self.folder / ".hidden").exists())

    def test_does_not_overwrite_existing_file(self):
        # There is already an Images/photo.jpg from an earlier run
        (self.folder / "Images").mkdir()
        (self.folder / "Images" / "photo.jpg").write_text("old photo")
        (self.folder / "photo.jpg").write_text("new photo")

        organizer.organize(self.folder)

        self.assertEqual((self.folder / "Images" / "photo.jpg").read_text(), "old photo")
        self.assertEqual((self.folder / "Images" / "photo (1).jpg").read_text(), "new photo")

    def test_order_ignores_capital_letters(self):
        # Linux puts "IMG..." before "history..." unless we ignore capitals
        make_files(self.folder, ["IMG_2041.JPG", "history essay.docx", "apple.txt"])
        with mock.patch("builtins.print") as fake_print:
            organizer.organize(self.folder, dry_run=True)
        printed = [call.args[0] for call in fake_print.call_args_list]
        self.assertEqual(
            [line.split(" -> ")[0] for line in printed],
            ["[dry run] apple.txt", "[dry run] history essay.docx", "[dry run] IMG_2041.JPG"],
        )

    def test_running_twice_is_safe(self):
        make_files(self.folder, ["a.jpg", "b.pdf"])
        organizer.organize(self.folder)
        summary = organizer.organize(self.folder)  # second run, nothing new

        self.assertEqual(summary, {})
        self.assertTrue((self.folder / "Images" / "a.jpg").exists())
        self.assertTrue((self.folder / "Documents" / "b.pdf").exists())


class TestUndo(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_undo_puts_files_back(self):
        make_files(self.folder, ["a.jpg", "b.pdf", "c.zip"])
        organizer.organize(self.folder)
        restored = organizer.undo_moves(self.folder)

        self.assertEqual(restored, 3)
        for name in ["a.jpg", "b.pdf", "c.zip"]:
            self.assertTrue((self.folder / name).exists())
        # empty category folders and the log should be cleaned up
        self.assertFalse((self.folder / "Images").exists())
        self.assertFalse((self.folder / organizer.LOG_NAME).exists())

    def test_undo_does_not_overwrite_new_file(self):
        # organize, then a NEW a.jpg shows up before the user hits undo
        make_files(self.folder, ["a.jpg"], text="first")
        organizer.organize(self.folder)
        (self.folder / "a.jpg").write_text("second")

        organizer.undo_moves(self.folder)

        self.assertEqual((self.folder / "a.jpg").read_text(), "second")
        self.assertEqual((self.folder / "a (1).jpg").read_text(), "first")

    def test_undo_with_nothing_to_undo(self):
        self.assertEqual(organizer.undo_moves(self.folder), 0)


class TestCommandLine(unittest.TestCase):
    def test_bad_folder_returns_error(self):
        self.assertEqual(organizer.main(["this/folder/does/not/exist"]), 1)


class TestUserInput(unittest.TestCase):
    """Pretend to be a user typing answers, including wrong ones."""

    def test_menu_rejects_bad_choices(self):
        # user types "5", then "hi", then nothing, then finally "2"
        with mock.patch("builtins.input", side_effect=["5", "hi", "", "2"]), \
             mock.patch("builtins.print"):
            self.assertEqual(organizer.ask_for_choice(), "2")

    def test_folder_prompt_rejects_fake_folder(self):
        with tempfile.TemporaryDirectory() as real:
            with mock.patch("builtins.input", side_effect=["not/a/real/folder", real]), \
                 mock.patch("builtins.print"):
                self.assertEqual(organizer.ask_for_folder(), Path(real))

    def test_full_menu_run_with_practice_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            demo = Path(temp) / "demo"
            # Enter = practice folder, 2 = organize, 4 = quit
            with mock.patch.object(organizer, "DEMO_FOLDER", demo), \
                 mock.patch("builtins.input", side_effect=["", "2", "4"]), \
                 mock.patch("builtins.print"):
                self.assertEqual(organizer.main([]), 0)
            self.assertTrue((demo / "Images" / "IMG_2041.JPG").exists())
            self.assertTrue((demo / "Other" / "weird_file").exists())


if __name__ == "__main__":
    unittest.main()
