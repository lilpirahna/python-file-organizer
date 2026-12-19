"""
File Organizer
--------------
Sorts the files in a folder into subfolders (Images, Documents, Audio, etc.)
based on their file extension.

Usage:
    python organizer.py <folder>             # organize the folder
    python organizer.py <folder> --dry-run   # only show what would happen
    python organizer.py <folder> --undo      # put everything back
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

# Which extensions go in which folder
CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".svg"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx", ".csv", ".odt"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg"],
    "Video": [".mp4", ".mov", ".avi", ".mkv", ".webm"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".json"],
    "Programs": [".exe", ".msi"],
}
OTHER = "Other"
LOG_NAME = "organizer_log.json"


def get_category(file_name):
    """Return the folder name a file belongs in, based on its extension."""
    # .lower() so that IMG_1234.JPG counts the same as photo.jpg (bug 2)
    extension = Path(file_name).suffix.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return OTHER


def make_unique_name(path):
    """If path already exists, return 'name (1).ext', 'name (2).ext', etc. (bug 1)"""
    path = Path(path)
    number = 1
    new_path = path
    while new_path.exists():
        new_path = path.with_name(f"{path.stem} ({number}){path.suffix}")
        number += 1
    return new_path


def organize(folder, dry_run=False):
    """Move every file in `folder` into a category subfolder.

    Returns a dictionary like {"Images": 3, "Documents": 2}.
    """
    folder = Path(folder)
    summary = {}
    moves = []

    for item in sorted(folder.iterdir()):
        if item.is_dir():
            continue
        if item.name.startswith("."):
            continue
        if item.name == LOG_NAME:
            # don't move our own log file into Code/ (bug 3)
            continue

        category = get_category(item.name)
        destination = make_unique_name(folder / category / item.name)

        if dry_run:
            print(f"[dry run] {item.name} -> {category}/{destination.name}")
        else:
            destination.parent.mkdir(exist_ok=True)
            shutil.move(str(item), str(destination))
            moves.append({"from": str(item), "to": str(destination)})

        summary[category] = summary.get(category, 0) + 1

    if not dry_run and moves:
        log_path = folder / LOG_NAME
        log_path.write_text(json.dumps(moves, indent=2))

    return summary


def undo_moves(folder):
    """Move files back to where they were, using the log file."""
    folder = Path(folder)
    log_path = folder / LOG_NAME
    if not log_path.exists():
        print("Nothing to undo (no log file found).")
        return 0

    moves = json.loads(log_path.read_text())
    restored = 0
    for move in reversed(moves):
        new_place = Path(move["to"])
        # if a new file with the same name showed up since, don't overwrite it (bug 4)
        old_place = make_unique_name(move["from"])
        if new_place.exists():
            shutil.move(str(new_place), str(old_place))
            restored += 1

    log_path.unlink()

    # clean up any category folders that are empty now
    for category in list(CATEGORIES) + [OTHER]:
        category_folder = folder / category
        if category_folder.is_dir() and not any(category_folder.iterdir()):
            category_folder.rmdir()

    return restored


def print_summary(summary, dry_run):
    total = sum(summary.values())
    if total == 0:
        print("No files to organize.")
        return
    verb = "would be moved" if dry_run else "moved"
    print(f"\n{total} file(s) {verb}:")
    for category, count in sorted(summary.items()):
        print(f"  {category:<10} {count}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Sort files in a folder by type.")
    parser.add_argument("folder", help="the folder to organize")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen without moving anything")
    parser.add_argument("--undo", action="store_true", help="undo the last organize")
    args = parser.parse_args(argv)

    folder = Path(args.folder).expanduser()
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a folder that exists.")
        return 1

    if args.undo:
        restored = undo_moves(folder)
        print(f"Restored {restored} file(s).")
    else:
        summary = organize(folder, dry_run=args.dry_run)
        print_summary(summary, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
