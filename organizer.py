# =============================================================================
# File Organizer
# -----------------------------------------------------------------------------
# This program cleans up a messy folder (like Downloads). It looks at every
# file, figures out what kind of file it is from the ending of its name
# (".jpg" means a picture, ".pdf" means a document, and so on), and moves it
# into a matching folder like "Images" or "Documents".
#
# How to run it:
#   python organizer.py                      -> asks you questions (menu mode)
#   python organizer.py <folder>             -> organizes that folder right away
#   python organizer.py <folder> --dry-run   -> only shows what would happen
#   python organizer.py <folder> --undo      -> puts everything back
# =============================================================================

# These lines load tools that come built into Python. Nothing extra to install.
import argparse   # reads options typed after the program name (like --undo)
import json       # saves and loads the list of moved files as a text file
import shutil     # moves files and deletes folders
import sys        # lets the program report whether it finished OK
from pathlib import Path   # makes working with file and folder paths easier


# -----------------------------------------------------------------------------
# SETTINGS
# This dictionary is the "rule book". Each folder name on the left gets a list
# of file endings on the right. Any file whose ending is in a list goes into
# that folder.
# -----------------------------------------------------------------------------
CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".svg"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx", ".csv", ".odt"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg"],
    "Video": [".mp4", ".mov", ".avi", ".mkv", ".webm"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".json"],
    "Programs": [".exe", ".msi"],
}

# Files that don't match any list above go into this folder.
OTHER = "Other"

# The name of the file where the program writes down every move it made,
# so it can undo them later.
LOG_NAME = "organizer_log.json"

# The practice folder the program makes if the user doesn't give a folder.
DEMO_FOLDER = Path(__file__).parent / "demo_downloads"

# The fake files that go in the practice folder.
DEMO_FILES = [
    "IMG_2041.JPG", "history essay.docx", "song.mp3", "notes.txt",
    "setup.exe", "project.zip", "weird_file",
]


# -----------------------------------------------------------------------------
# FUNCTION: get_category
# Takes a file name and returns the folder it belongs in.
# Example: get_category("photo.jpg") gives back "Images".
# -----------------------------------------------------------------------------
def get_category(file_name):
    # Grab the ending of the name (".JPG") and make it lowercase (".jpg"), so
    # capital and small letters count the same. (This fixed bug 2.)
    extension = Path(file_name).suffix.lower()

    # Go through the rule book one folder at a time.
    for category, extensions in CATEGORIES.items():
        # If the ending is in this folder's list, that's the answer.
        if extension in extensions:
            return category

    # If no list had the ending, the file goes in "Other".
    return OTHER


# -----------------------------------------------------------------------------
# FUNCTION: make_unique_name
# Makes sure we never replace a file that's already there. If "photo.jpg" is
# taken, it tries "photo (1).jpg", then "photo (2).jpg", until it finds a free
# name. (This fixed bugs 1 and 4.)
# -----------------------------------------------------------------------------
def make_unique_name(path):
    path = Path(path)
    number = 1
    new_path = path

    # Keep trying new numbers as long as the name is already taken.
    while new_path.exists():
        new_path = path.with_name(f"{path.stem} ({number}){path.suffix}")
        number += 1

    return new_path


# -----------------------------------------------------------------------------
# FUNCTION: organize
# The main job. Goes through every file in the folder and moves it into the
# right category folder. If dry_run is True, it only prints what it WOULD do
# and doesn't move anything.
# Gives back a count of files per folder, like {"Images": 3, "Documents": 2}.
# -----------------------------------------------------------------------------
def organize(folder, dry_run=False):
    folder = Path(folder)
    summary = {}   # keeps count of how many files go in each folder
    moves = []     # remembers every move so we can undo it later

    # Look at every item in the folder, in alphabetical order. Sorting by the
    # lowercase name means capital letters don't change the order, so the
    # output is the same on Windows, Mac and Linux (like online IDEs).
    for item in sorted(folder.iterdir(), key=lambda p: p.name.lower()):

        # Skip folders. We only move files.
        if item.is_dir():
            continue

        # Skip hidden files (names starting with a dot). These are usually
        # system files that shouldn't be touched.
        if item.name.startswith("."):
            continue

        # Skip our own log file so it doesn't get moved into "Code".
        # (This fixed bug 3.)
        if item.name == LOG_NAME:
            continue

        # Figure out which folder this file belongs in.
        category = get_category(item.name)

        # Work out where it will go, using a new name if that spot is taken.
        destination = make_unique_name(folder / category / item.name)

        if dry_run:
            # Preview mode: just say what would happen.
            print(f"[dry run] {item.name} -> {category}/{destination.name}")
        else:
            # Real mode: make the category folder if it isn't there yet...
            destination.parent.mkdir(exist_ok=True)
            # ...move the file into it...
            shutil.move(str(item), str(destination))
            # ...and write the move down so we can undo it.
            moves.append({"from": str(item), "to": str(destination)})

        # Add one to this folder's count.
        summary[category] = summary.get(category, 0) + 1

    # If we really moved anything, save the list of moves to the log file.
    if not dry_run and moves:
        log_path = folder / LOG_NAME
        log_path.write_text(json.dumps(moves, indent=2))

    return summary


# -----------------------------------------------------------------------------
# FUNCTION: undo_moves
# Reads the log file and moves every file back to where it started.
# Gives back how many files were put back.
# -----------------------------------------------------------------------------
def undo_moves(folder):
    folder = Path(folder)
    log_path = folder / LOG_NAME

    # If there's no log, the folder was never organized, so there's nothing
    # to undo.
    if not log_path.exists():
        print("Nothing to undo (no log file found).")
        return 0

    # Load the list of moves from the log file.
    moves = json.loads(log_path.read_text())
    restored = 0

    # Go through the moves backwards (last one moved = first one put back).
    for move in reversed(moves):
        new_place = Path(move["to"])
        # If a new file with the same name showed up in the meantime, use a
        # new name instead of replacing it. (This fixed bug 4.)
        old_place = make_unique_name(move["from"])

        # Only move it back if it's still where we put it.
        if new_place.exists():
            shutil.move(str(new_place), str(old_place))
            restored += 1

    # The log isn't needed anymore, so delete it.
    log_path.unlink()

    # Delete any category folders that are empty now, to leave things tidy.
    for category in list(CATEGORIES) + [OTHER]:
        category_folder = folder / category
        if category_folder.is_dir() and not any(category_folder.iterdir()):
            category_folder.rmdir()

    return restored


# -----------------------------------------------------------------------------
# FUNCTION: print_summary
# Prints a little report of how many files went into each folder.
# -----------------------------------------------------------------------------
def print_summary(summary, dry_run):
    total = sum(summary.values())

    # If there was nothing to move, just say so.
    if total == 0:
        print("No files to organize.")
        return

    # Use different wording for preview mode vs. real mode.
    verb = "would be moved" if dry_run else "moved"
    print(f"\n{total} file(s) {verb}:")

    # Print each folder name and its count in neat columns.
    for category, count in sorted(summary.items()):
        print(f"  {category:<10} {count}")


# -----------------------------------------------------------------------------
# FUNCTION: make_demo_folder
# Makes a fresh practice folder full of fake files, so you can try the
# program without touching any of your real files.
# -----------------------------------------------------------------------------
def make_demo_folder(folder=None):
    # If no folder was given, use the default practice folder.
    folder = Path(folder or DEMO_FOLDER)

    # If an old practice folder is there, delete it to start fresh.
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir()

    # Create each fake file with a tiny bit of text inside.
    for name in DEMO_FILES:
        (folder / name).write_text("demo file")

    print(f"Made a practice folder called '{folder.name}' with {len(DEMO_FILES)} files.")
    return folder


# -----------------------------------------------------------------------------
# FUNCTION: ask_for_folder
# Asks the user which folder to organize. If they just press Enter, it makes
# the practice folder instead. Keeps asking until it gets a real folder.
# -----------------------------------------------------------------------------
def ask_for_folder():
    while True:
        answer = input("Folder to organize (press Enter to use a practice folder): ").strip()

        # Blank answer means use the practice folder.
        if answer == "":
            return make_demo_folder()

        # Remove quotes in case the user pasted a path like "C:\My Stuff".
        folder = Path(answer.strip('"')).expanduser()

        # If it's a real folder, we're done. Otherwise, explain and ask again.
        if folder.is_dir():
            return folder
        print(f"Sorry, '{answer}' is not a folder that exists. Try again.")


# -----------------------------------------------------------------------------
# FUNCTION: ask_for_choice
# Shows the menu and keeps asking until the user types 1, 2, 3 or 4.
# -----------------------------------------------------------------------------
def ask_for_choice():
    while True:
        print("\nWhat do you want to do?")
        print("  1) Preview (dry run, nothing moves)")
        print("  2) Organize the folder")
        print("  3) Undo the last organize")
        print("  4) Quit")
        choice = input("Type 1, 2, 3 or 4: ").strip()

        # Only accept one of the four menu numbers.
        if choice in ("1", "2", "3", "4"):
            return choice
        print(f"'{choice}' isn't one of the options. Please type 1, 2, 3 or 4.")


# -----------------------------------------------------------------------------
# FUNCTION: interactive
# Menu mode. This runs when the program is started with no extra options,
# like when you press Run in an online IDE.
# -----------------------------------------------------------------------------
def interactive():
    print("=== File Organizer ===")
    folder = ask_for_folder()

    # Keep showing the menu until the user picks Quit.
    while True:
        choice = ask_for_choice()
        if choice == "1":
            print_summary(organize(folder, dry_run=True), dry_run=True)
        elif choice == "2":
            print_summary(organize(folder), dry_run=False)
        elif choice == "3":
            print(f"Restored {undo_moves(folder)} file(s).")
        else:
            print("Bye!")
            return 0


# -----------------------------------------------------------------------------
# FUNCTION: main
# The starting point. If the user typed a folder after the program name, it
# uses that. If not, it switches to menu mode.
# -----------------------------------------------------------------------------
def main(argv=None):
    # If nothing extra was typed, use menu mode.
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        return interactive()

    # Set up the options the program understands.
    parser = argparse.ArgumentParser(description="Sort files in a folder by type.")
    parser.add_argument("folder", help="the folder to organize")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen without moving anything")
    parser.add_argument("--undo", action="store_true", help="undo the last organize")
    args = parser.parse_args(argv)

    # Check the folder exists before doing anything. If not, stop with a
    # clear message instead of crashing.
    folder = Path(args.folder).expanduser()
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a folder that exists.")
        return 1

    # Do whichever job the user asked for.
    if args.undo:
        restored = undo_moves(folder)
        print(f"Restored {restored} file(s).")
    else:
        summary = organize(folder, dry_run=args.dry_run)
        print_summary(summary, args.dry_run)
    return 0


# This line means: only run main() when this file is started directly
# (not when another file, like the tests, borrows its functions).
if __name__ == "__main__":
    sys.exit(main())
