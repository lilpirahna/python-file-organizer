# Step 1: Planning

## The problem

My Downloads folder is a disaster. School PDFs, screenshots, random zip files, music, installers, all just thrown in one place. Every time I need something I'm scrolling forever.

I could clean it by hand, but that takes like 15-20 minutes and it's messy again a week later. So I'm making Python do it for me.

That's kind of the whole point of learning automation. If a computer can do a boring task in 1 second, why am I doing it in 15 minutes? And I can run it again whenever.

## Who's it for

Me, mostly. But anyone with a messy Downloads or Desktop could use it. You shouldn't need to know Python to run it.

## What it has to do

**Must have:**

1. Ask for a folder.
2. Look at every file in it (not the subfolders).
3. Figure out what kind of file it is from the ending, like `.jpg` = picture, `.pdf` = document.
4. Make the folders (Images, Documents, etc.) if they don't exist yet.
5. Move each file into the right folder.
6. Tell you how many files went where.

**Nice to have:**

7. A "dry run" that just shows you what it *would* do without actually moving anything. Moving files around is kind of scary if you mess up, so I want a way to check first.
8. Never overwrite a file that's already there.
9. Keep a record of what it moved.
10. An undo button that puts everything back.

## The folders

| Folder    | File endings                                            |
|-----------|---------------------------------------------------------|
| Images    | .jpg .jpeg .png .gif .bmp .webp .heic .svg             |
| Documents | .pdf .doc .docx .txt .ppt .pptx .xls .xlsx .csv .odt    |
| Audio     | .mp3 .wav .flac .aac .m4a .ogg                          |
| Video     | .mp4 .mov .avi .mkv .webm                               |
| Archives  | .zip .rar .7z .tar .gz                                  |
| Code      | .py .js .html .css .java .cpp .c .json                  |
| Programs  | .exe .msi                                               |
| Other     | everything else, plus files with no ending at all       |

## What I'm using

- **Python 3.13**, only the built-in stuff (`pathlib`, `shutil`, `argparse`, `json`). So nobody has to install anything extra.
- **unittest** for tests. Also built in.
- **Git and GitHub** to save versions and share it.

## What could go wrong

- **Deleting someone's files.** If two files have the same name, one might replace the other. That's the worst possible thing, so I definitely need to test it.
- **Moving stuff it shouldn't.** It should leave subfolders and hidden files alone.
- **Typing the wrong folder.** It should just say "that folder doesn't exist" instead of crashing.

## The plan

1. Planning (this file)
2. Design: write pseudocode before any real code ([2_pseudocode.md](2_pseudocode.md))
3. Development: write `organizer.py`
4. Testing: write `test_organizer.py` and run it
5. Debugging: fix whatever breaks and write it down ([3_dev_journal.md](3_dev_journal.md))
6. Maintenance: ideas for later go in the README
