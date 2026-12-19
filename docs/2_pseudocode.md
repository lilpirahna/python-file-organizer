# Step 2: Design (Pseudocode)

Before writing any actual Python, I wrote out the steps in plain English-ish code. It's way easier to figure out the logic this way, because you're not worrying about typos or syntax yet. I wrote this before coding. The lines marked **added later** are things I had to add after testing showed I missed them (more about that in the [dev journal](3_dev_journal.md)).

## Main program

```
START
    GET folder path from the user
    GET options: dry_run (yes/no), undo (yes/no)

    IF folder does not exist OR is not a folder THEN
        PRINT "Error: that folder doesn't exist"
        STOP

    IF undo is chosen THEN
        CALL undo_moves(folder)
    ELSE
        CALL organize(folder, dry_run)
        PRINT summary
END
```

## Choosing a category

```
FUNCTION get_category(file_name)
    extension = the part of file_name after the last "."
    make extension lowercase                      <- added later (bug 2)
    FOR each category, list_of_extensions IN CATEGORIES
        IF extension IN list_of_extensions THEN
            RETURN category
    RETURN "Other"
END FUNCTION
```

## Organizing the folder

```
FUNCTION organize(folder, dry_run)
    summary = empty count for each category
    moves = empty list

    FOR each item IN folder
        IF item is a folder THEN skip it
        IF item name starts with "." THEN skip it (hidden file)
        IF item is the log file THEN skip it      <- added later (bug 3)

        category = get_category(item name)
        destination = folder / category / item name

        IF destination already exists THEN        <- added later (bug 1)
            destination = make_unique_name(destination)

        IF dry_run THEN
            PRINT "Would move item -> category"
        ELSE
            create the category folder if needed
            move item to destination
            ADD (old place, new place) to moves

        add 1 to summary[category]

    IF not dry_run AND moves is not empty THEN
        save moves to the log file
    RETURN summary
END FUNCTION
```

## Making a unique name

```
FUNCTION make_unique_name(path)
    number = 1
    REPEAT
        new_path = name + " (" + number + ")" + extension
        number = number + 1
    UNTIL new_path does not exist
    RETURN new_path
END FUNCTION
```

## Undo

```
FUNCTION undo_moves(folder)
    IF no log file THEN
        PRINT "Nothing to undo"
        STOP
    READ list of moves from log file
    FOR each move IN moves (in reverse order)
        IF the old place is taken now THEN        <- added later (bug 4)
            old place = make_unique_name(old place)
        IF the file is still at the new place THEN
            move it back to the old place
    DELETE the log file
    REMOVE category folders that are now empty
END FUNCTION
```

## Flowchart (the quick version)

```
 [Start] -> [Get folder] -> <Folder exists?> --no--> [Print error] -> [End]
                                  |
                                 yes
                                  v
                            <Undo chosen?> --yes--> [Undo moves] -> [End]
                                  |
                                  no
                                  v
                       [For each file in folder]
                                  |
                       [Find category by extension]
                                  |
                       <Dry run?> --yes--> [Print plan]
                                  |
                                  no
                                  v
                       [Move file, record move]
                                  |
                       [Save log, print summary] -> [End]
```
