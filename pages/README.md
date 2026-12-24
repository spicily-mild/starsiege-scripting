# Browser tools

Each file here is a whole tool. Download it and open it with a double click: it runs in your browser, with nothing to install and without the
internet. The files you open in it stay on your computer.

**New, and not tried in the game yet.** The tools were tested in Chrome, with stock files and with many community files. But nobody has played with
anything they make. Keep a copy of every file you replace.

| File | Tool | What it does |
|---|---|---|
| `find-a-command.html` | Find a command | say what a script should do, and get the command for it, with a real line to copy |
| `write-one-line.html` | Write one line | one finished script line from a small form; also a scoreboard, a formation, death messages |
| `read-a-script.html` | What does this script do? | explains a script in plain words: its kind, its game mode, what it changes, what is missing |
| `check-a-script.html` | Check a script | finds mistakes the game does not report, and helps to repair them |
| `add-computer-opponents.html` | Add computer opponents to a map | places computer vehicles on a map, with patrols, and writes the script |
| `add-a-ready-part.html` | Add a ready part to my script | puts one of 28 ready-made parts into a script of yours and shows every new line |
| `check-a-map.html` | Check a map | looks through a map, a map pack or a whole folder for missing files and other faults |
| `change-a-server-file.html` | Change my server file | name, limits, maps and weapons of a dedicated server, in a form |
| `evening-report.html` | Evening report | who played, who won and who shot whom, from the logs of a server |
| `compare-two-files.html` | Compare two files | what differs between two scripts, maps or vehicle files |
| `compare-loadouts.html` | Compare loadouts | weight, speed, firepower and shield of vehicles side by side |

Some pages name tools that are not in this download, such as "Make a script" or "Make a mission". For the first there is `tools/cs_gen.py`.

`add-computer-opponents.html` holds the places and the ground of the game's 24 multiplayer maps, and `check-a-script.html` and `add-a-ready-part.html`
hold four of its scripts. They are Dynamix's work.

Each tool has a guide at the end of its page, with one example step by step.

On GitHub, a click on a file shows its text, not the tool. Use the download button above the text, or download the whole folder with
**Code > Download ZIP** on the front page.

## What is inside

Made on 2026-12-24.

- The checker, version 1.9, the same as `tools/cs_lint.py`: in `add-a-ready-part.html`, `check-a-map.html`, `check-a-script.html`, `read-a-script.html`, `write-one-line.html`.
- The generator, version 1.7, the same as `tools/cs_gen.py`: in `add-a-ready-part.html`, `add-computer-opponents.html`, `check-a-map.html`.
- The ready-made libraries, as they are in `libraries/` of this download: in `add-a-ready-part.html`. `add-computer-opponents.html` holds two of them, `respawnLib.cs` and `horsemenNavs.cs`.

Free to use and share; not to be sold. Starsiege is a game by Dynamix (1999).
