# File Organizer

A little Python program that cleans up a messy folder (like Downloads) by sorting files into folders: Images, Documents, Audio, Video, Archives, Code, Programs, and Other.

I made this for a class project to go through the whole software development lifecycle: plan it, design it, write it, test it, fix it.

## What it does

Before:
```
Downloads/
  IMG_2041.JPG
  history essay.docx
  song.mp3
  project.zip
  setup.exe
```

After:
```
Downloads/
  Images/IMG_2041.JPG
  Documents/history essay.docx
  Audio/song.mp3
  Archives/project.zip
  Programs/setup.exe
```

## How to use it

**Try it online (no install):** https://onlinegdb.com/3w0i88fP3Y (press Run, then press Enter to use the practice folder)

To run it on your own computer, you need Python 3 installed. Nothing else, it only uses stuff that comes with Python.

Easiest way: just run it and answer the questions (press Enter to try it on a practice folder first):
```
python organizer.py
```

Or type the folder right away. See what it *would* do first (doesn't move anything):
```
python organizer.py "C:\Users\you\Downloads" --dry-run
```

Actually do it:
```
python organizer.py "C:\Users\you\Downloads"
```

Changed your mind? Put everything back:
```
python organizer.py "C:\Users\you\Downloads" --undo
```

## Run the tests

```
python -m unittest -v
```
There are 16 tests (including ones that pretend to type wrong answers into the menu). They all use fake temporary folders so none of your real files get touched.

## How I made it (the SDLC part)

| Step | What I did | Where |
|------|------------|-------|
| 1. Planning | Figured out the problem, what it needs to do, and what could go wrong | [docs/1_planning.md](docs/1_planning.md) |
| 2. Design | Wrote pseudocode and a flowchart before any code | [docs/2_pseudocode.md](docs/2_pseudocode.md) |
| 3. Development | Wrote the program | [organizer.py](organizer.py) |
| 4. Testing | Wrote 16 tests, 5 bugs showed up along the way | [test_organizer.py](test_organizer.py) |
| 5. Debugging | Fixed all 5 bugs and wrote down how | [docs/3_dev_journal.md](docs/3_dev_journal.md) |
| 6. Maintenance | Stuff to improve later (see below) | |

You can also look at the commit history to see the "before" and "after" versions of the code.

## Bugs testing caught

1. It could **overwrite and delete** a file if one with the same name was already there.
2. Capital letter extensions like `.JPG` went to Other.
3. It moved **its own log file** into the Code folder, which broke undo.
4. Undo could also overwrite files.
5. Files came out in a different order on Linux (OnlineGDB) than on Windows.

All fixed. Full story in the [dev journal](docs/3_dev_journal.md).

## Ideas for later

- Let undo go back more than one run
- A settings file so you can pick your own categories
- Option to sort by date instead of type
- Maybe a simple window/GUI so you don't need the command line
