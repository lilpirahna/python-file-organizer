# Step 1: Planning

## The problem

My Downloads folder is honestly a mess. It has PDFs from school, screenshots, random zip files, music, and installers all mixed together. Every time I need something I have to scroll forever or use search. I could sort it by hand, but it takes a long time and it just gets messy again a week later.

Because of this, I decided to write a Python program that sorts a folder automatically. This is a pretty good example of why learning basic automation is useful. A task that takes me 15-20 minutes by hand can be done in about a second, and I can run it again whenever I want.

## Who is it for

Mainly me, but really anyone with a cluttered Downloads or Desktop folder. It should be easy enough to run from the command line without knowing much about Python.

## Requirements

What the program **must** do:

1. Take a folder path from the user.
2. Look at every file in that folder (not subfolders).
3. Decide a category for each file based on its extension (for example `.jpg` goes to Images, `.pdf` goes to Documents).
4. Create the category folders if they don't exist yet.
5. Move each file into its category folder.
6. Print a summary of how many files went where.

What it **should** do (nice to have):

7. A "dry run" mode that only shows what *would* happen, without moving anything. I think this is important because moving files around is kind of scary if you get it wrong.
8. Never overwrite a file that's already there.
9. Keep a log of every move so the user can undo it.
10. An undo option that puts everything back.

## Categories

| Folder    | Extensions                                              |
|-----------|---------------------------------------------------------|
| Images    | .jpg .jpeg .png .gif .bmp .webp .heic .svg             |
| Documents | .pdf .doc .docx .txt .ppt .pptx .xls .xlsx .csv .odt    |
| Audio     | .mp3 .wav .flac .aac .m4a .ogg                          |
| Video     | .mp4 .mov .avi .mkv .webm                               |
| Archives  | .zip .rar .7z .tar .gz                                  |
| Code      | .py .js .html .css .java .cpp .c .json                  |
| Programs  | .exe .msi                                               |
| Other     | anything else, including files with no extension        |

## Tools I'm using

- **Python 3.13** with only the standard library (`os`, `shutil`, `pathlib`, `argparse`, `json`). No installs needed, which makes it easier for someone else to run.
- **unittest** for testing, since it comes with Python.
- **Git and GitHub** to save versions and share the project.

## Risks I thought about

- **Losing files.** If two files have the same name, one could overwrite the other. That's the worst thing that could happen, so it needs to be tested.
- **Moving the wrong things.** The program shouldn't touch subfolders or hidden system files.
- **Wrong folder.** If someone types the wrong path, the program should stop with a clear message instead of crashing.

## Plan for the lifecycle

1. Planning (this file)
2. Design: write pseudocode before any real code ([2_pseudocode.md](2_pseudocode.md))
3. Development: write `organizer.py`
4. Testing: write `test_organizer.py` and run it
5. Debugging: fix whatever the tests find and write it down ([3_testing_and_debugging.md](3_testing_and_debugging.md))
6. Maintenance: ideas for later in the README
