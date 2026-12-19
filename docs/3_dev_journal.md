# My dev journal (testing + debugging)

This is basically my diary of building this thing. Not fancy, just what I did, what broke, and how I fixed it.

---

## Entry 1: getting set up

First problem before I even wrote code: Python wasn't actually installed on my laptop. I typed `python` and Windows just tried to open the Microsoft Store. Super annoying. The only "Python" on my computer was the one that comes inside Blender, which doesn't count.

So I installed Python 3.13 from python.org (I used `winget` in PowerShell, which is like an app store for the command line). After that `python --version` said 3.13.17. Good to go.

**Lesson:** check your tools work before you start. Would've been bad to find this out after writing everything.

---

## Entry 2: writing version 1

I already had my pseudocode, so I just turned it into Python one function at a time:

- `get_category()` looks at the end of the file name (like `.jpg`) and says what folder it goes in.
- `organize()` goes through every file and moves it.
- `undo_moves()` reads the log and moves stuff back.
- `main()` handles the command line stuff.

Honestly, this part was the easiest. The pseudocode did most of the thinking already. I'll be real though, my first version skipped some stuff I'd written as "should do" in my plan because I just wanted to get it working first.

I saved this version to git before testing so I'd have a "before" to compare to.

---

## Entry 3: writing tests

Instead of just running it on my real Downloads folder (scary), I wrote tests with `unittest`. Every test makes a fake temporary folder, puts fake files in it, runs my code, and checks the result. Then the fake folder gets deleted. So I can't mess up any real files.

I wrote 11 tests to start. I tried to think of the annoying cases, not just the easy ones:

- normal files go in the right folders
- dry run doesn't move anything
- subfolders and hidden files get left alone
- files with CAPITAL extensions like `IMG_1234.JPG` (my phone does this)
- a file with the same name already being in the folder
- running it twice in a row
- undo works
- typing a folder that doesn't exist

---

## Entry 4: first test run. 3 failed.

```
Ran 11 tests in 0.036s
FAILED (failures=3)
```

Okay, not great, but this is literally why you test. Here's what broke.

### Bug 1: it deleted a file. Like, for real.

**What happened:** If `Images/photo.jpg` already existed and there was another `photo.jpg` in the main folder, the new one just replaced the old one. The old photo was gone forever. No warning.

**The test said:** `'new photo' != 'old photo'`

**Why:** I just did `shutil.move()` without checking if something was already there. On Windows it just overwrites.

**Fix:** I wrote a `make_unique_name()` function. If `photo.jpg` is taken, it tries `photo (1).jpg`, then `photo (2).jpg`, and so on. Same thing Windows does when you download something twice.

This was the worst bug by far. A file organizer that deletes your files is kind of the opposite of helpful.

### Bug 2: CAPITAL letters broke it

**What happened:** `IMG_1234.JPG` went into Other instead of Images.

**The test said:** `'Other' != 'Images'`

**Why:** Python thinks `.JPG` and `.jpg` are totally different. My list only had lowercase ones.

**Fix:** One word. I added `.lower()` so the extension always gets turned into lowercase before checking. Easy fix, but I never would've noticed if I didn't test it, since all my fake test names were lowercase at first.

### Bug 3: it organized its own log file

**What happened:** The second time I ran it, it said it moved 1 file into Code, even though there was nothing new.

**The test said:** `{'Code': 1} != {}`

**Why:** This one was actually kind of funny. The program saves a log called `organizer_log.json` in the folder. `.json` is in my Code list. So the next run, it picked up its own log and moved it into Code. And then undo couldn't find the log anymore because it got moved. So undo would've been broken too.

**Fix:** Just skip the file if its name is the log file name.

---

## Entry 5: found another one myself

While I was fixing bug 1, I thought: wait, undo moves files back too. What if it has the same problem?

Like, say you organize your folder, then download a new `a.jpg`, then hit undo. Undo would move the old `a.jpg` back... right on top of the new one. Gone.

I wrote a test for it first to see if I was right. I was:

```
FAIL: test_undo_does_not_overwrite_new_file
AssertionError: 'first' != 'second'
```

### Bug 4: undo could overwrite files too

**Fix:** Used the same `make_unique_name()` function in undo. So the old one comes back as `a (1).jpg` and nothing gets lost. Reusing the function I already wrote made this a one-line fix.

**Lesson:** when you fix a bug, look for the same bug in other places. It's usually not just in one spot.

---

## Entry 6: everything passes

```
Ran 12 tests in 0.064s
OK
```

All 12 pass. Then I actually tried the real program on a fake folder with 7 files to make sure it looked right for a human, not just for tests:

```
> python organizer.py demo --dry-run
[dry run] history essay.docx -> Documents/history essay.docx
[dry run] IMG_2041.JPG -> Images/IMG_2041.JPG
[dry run] notes.txt -> Documents/notes.txt
[dry run] project.zip -> Archives/project.zip
[dry run] setup.exe -> Programs/setup.exe
[dry run] song.mp3 -> Audio/song.mp3
[dry run] weird_file -> Other/weird_file

7 file(s) would be moved:
  Archives   1
  Audio      1
  Documents  2
  Images     1
  Other      1
  Programs   1
```

Then I ran it for real, checked every file was in the right folder, and ran `--undo`. All 7 came back and the empty folders got cleaned up. Notice `IMG_2041.JPG` went to Images, so bug 2 is definitely fixed.

---

## Entry 7: making it work online (and bug 5)

My class wants a share link to the program in an online IDE. The problem is my program only worked if you typed the folder after the program name, like `python organizer.py Downloads`. Online IDEs just have a Run button, so it would've crashed right away.

So I added a menu. Now when you run it with nothing extra, it asks which folder to use (or you can press Enter for a practice folder with 7 fake files), and then you pick 1 preview, 2 organize, 3 undo, 4 quit. If you type something dumb like "7" or a folder that doesn't exist, it just asks again. I wrote 3 more tests that pretend to be a user typing wrong answers.

I tried Replit first, but the free plan doesn't let you make projects anymore, so I used OnlineGDB instead. It's free and Sophia's own example uses it.

Then I found **bug 5**. On OnlineGDB the preview listed `IMG_2041.JPG` before `history essay.docx`, but on my laptop it was the other way around. I thought I messed up copying the code, but it was exactly the same. Turns out OnlineGDB runs on Linux, and Linux sorts capital letters first, while Windows doesn't care about capitals. Fix: sort by the lowercase name. Added a test for it too. Now it's 16 tests, all passing.

```
Ran 16 tests in 0.056s
OK
```

---

## Stuff that still isn't perfect (being honest)

- **Undo only remembers the last run.** If you run it twice with new files each time, undo only puts back the second batch. Fixing this would mean keeping a history instead of one log.
- **Categories are hard-coded.** If you want `.pages` files in Documents you have to edit the code. A settings file would be better.
- **It doesn't look inside subfolders.** That's on purpose for now (safer), but some people might want it.

---

## What I learned

- Pseudocode first saved me a ton of time. Writing the code was the fast part.
- Testing found 4 bugs I didn't know about. 2 of them would've deleted someone's files. That's a big deal.
- Writing a test *before* fixing a bug (like I did for bug 4) is smart because then you know for sure the fix worked.
- Saving versions in git meant I could always go back if I broke something.
- Automating something boring is honestly really satisfying. Sorting files by hand takes me like 15 minutes, and this does it in under a second.
