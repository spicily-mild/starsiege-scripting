# SQCGen, the Starsiege Quickchat Generator

SQCGen lets you have as many quick chats as you like, instead of the game's nine. A quick chat is a line of text with
a sound that you send with a key. SQCGen was made by [OF] Pincushion between 1999 and 2002.

You write your chats in a text file. A small program turns the file into the script that the game loads. In the game
you type the number of a chat, then a key that says who gets it.

This page starts with version **4.0**, the last one. The files are not included with this page. All of this was read
in the files of the mod. **It was not checked in a running game.**

## Before you start

**Words used on this page**

| Word | Meaning |
|---|---|
| script | a text file of commands that the game runs; its name ends in `.cs` |
| chat list | your own text file with one chat on each line |
| wav file | a sound file, `.wav` |
| volume | a `.vol` file: one file of the game that holds many others, such as sounds |
| numpad | the block of number keys on the right of the keyboard |
| client | the game on a player's own computer |
| server | the game that runs the map and that the players join |
| Select | in SQCGen: a player you picked with Ctrl+Left or Ctrl+Right |
| macro chat | a chat whose text the script makes when you send it |
| function | a named piece of script |
| global | a variable that starts with `$`; each setting is one |
| HUD | the information drawn over your view |

**On this page**

- [Your first own quick chats](#your-first-own-quick-chats)
- [What works on any server](#what-works-on-any-server)
- [The files](#the-files)
- [Using the ready-made list](#using-the-ready-made-list)
- [The keys](#the-keys)
- [Macro chats](#macro-chats)
- [Writing a chat list](#writing-a-chat-list)
- [Sounds and taunt packs](#sounds-and-taunt-packs)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Older versions](#older-versions)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## Your first own quick chats

This makes four chats. **SQCGen replaces your `scripts\quickchat.cs` without asking**, so do not skip step 2.

1. Exit Starsiege.
2. Save a copy of `scripts\quickchat.cs`. It is in the folder of the game, usually `C:\Dynamix\Starsiege`.
3. Unzip `sqcgen40.zip` into a new folder inside the game's folder: `C:\Dynamix\Starsiege\SQCGen`.
4. Open Notepad and type these lines. **Press Enter after the last one too**, or it is lost.

   ```
   // My first chats
   Say("Everybody",1,"Good shot.","F2_DM_goodshot.wav");
   Say("Everybody",1,"Thanks!","F1_TDM_thanks.wav");
   Say("Everybody",1,"I got you!","F2_DM_igotyou.wav");
   Say("Everybody",1,"TargetHello#","HelloWav#");
   ```

5. Save the file as `mychats.txt` in the `SQCGen` folder.
6. Drag `mychats.txt` onto `SQCGen.exe` and drop it. A black window opens for a moment. It should end with
   `4 quickchats.` If it says 3, the last Enter is missing.
7. Start Starsiege and join a server.
8. Press Numpad 1, then Num Lock. Num Lock means "only to me", so you can try the chat without disturbing anyone.
9. Press Numpad 1, then the Enter key of the numpad. Now everybody gets "Thanks!".

**Numbers start at 0**, so "Good shot." is 0 and "Thanks!" is 1. Number 3 is a macro chat: it greets the player you have
targeted by name.

To change your chats, edit `mychats.txt`, drop it on `SQCGen.exe` again, and restart the game.

**If the program does not run:** it is a Windows program of 1999, and whether it runs on your Windows is not known.
You can do its work by hand: open the block below, "By hand".

<details>
<summary>Evidence and details</summary>

- The four lines are from `quickchat.txt`; the list was put together for this page. Steps 1 to 3, 6 and 7 follow
  `SQCGen.html`; the rest was read in `src/SQCGen.c` and `SQCGen.cs` [C].
- **What the program does** (its C source is in the zip, `src/SQCGen.c`) [C]: it writes `scripts\quickchat.cs` in the
  folder above its own. The new file is a copy of `SQCGen.cs`, followed by one line for each chat:

  ```
  $qcT[1]="Thanks!"; $qcW[1]="F1_TDM_thanks.wav";
  ```

- **By hand** (a suggestion, not in the manual): copy `SQCGen.cs` to `scripts\quickchat.cs` and add such lines at its
  end, with your own numbers. `$qcT` is the text and `$qcW` is the sound.
- **Why the last Enter matters:** the program reads a line and stops when the file has ended. A last line without a line
  break is read and then thrown away.
- The program also writes `MapNumpad.txt` and `MapFKeys.txt`: your chats with their numbers, for printing.

</details>

## What works on any server

**The server needs nothing.** SQCGen works only on your own computer. What the other players get depends on what they
have:

| You send | Who can see or hear it |
|---|---|
| text | everyone you send it to |
| a sound from the shipped list | everyone: these sounds come with the game |
| a wav file of your own | only players who have the same file; the others see the text |
| a voice from the campaign | players whose game has loaded that volume, such as SQCGen 4.0 users |
| a macro chat | everyone you send it to: your computer makes the text |

Selecting a player, the target text on the HUD and the ping (the time a message takes to the server and back) need
nothing on the server either. Three things have a limit:

- **Ignoring a player** needs game version 1.004.
- **`TargetDump` and `SelectDump`** are of use only on a game that you host yourself.
- **`WeaponList`** may count wrongly, or worse, on someone else's server: see [Known problems](#known-problems).

<details>
<summary>Evidence and details</summary>

- **The shipped sounds.** Every wav file named in `quickchat.txt` is in `Taunts.vol`, `generic.vol` or `sound.vol`. The
  stock scripts load all three: `sound.cs` and stock `quickchat.cs` [S].
- **Own wav files:** "other players must have them copied to their starsiege directory to hear them" [S, the head of
  stock `quickchat.cs`]. Testcase's taunt page says that the others "just see the printed text" [C].
- **Campaign voices.** `InitQuickChat()` of 4.0 loads 24 volumes, `sm_Riana.vol`, `sm_Jaguar.vol` and so on. Stock
  `quickchat.cs` loads only `Taunts.vol`. The readme of the Ultimate Quickchat Pack says that some `.vol` files are not
  in the game's folder, and tells you to copy them from `data\sounds` on the CD [C].
- **Ignore** uses `ignorePlayer()`, which came with 1.004.
- **The dump** calls `focusServer(); dumpDamage(%vid); focusClient();`. That is a server command, and on another
  machine's server your client has no server to ask.
- **Ping:** `remoteEval(2048,"eval","ping")` comes back without a script on the server [R, 1.003r and 1.004].

</details>

## The files

These are in `sqcgen40.zip`:

| File | What it is |
|---|---|
| `SQCGen.html` | the manual |
| `SQCGen.exe` | the generator |
| `SQCGen.cs` | the script part that goes into every generated file |
| `quickchat.txt` | the shipped chat list: 608 chats |
| `quickchat.cs` | the file generated from that list, ready to use |
| `MapNumpad.txt`, `MapFKeys.txt` | the numbers of those chats, for the two ways of typing them |
| `SQCFilter.exe` | takes the chats out of someone else's `quickchat.cs` |
| `quickchatSTOCK.cs` | the game's original `quickchat.cs` |
| `src\` | the C source of both programs |

**`quickchatSTOCK.cs` is a way back** if you forgot to save your own copy.

<details>
<summary>Evidence and details</summary>

To check that you have the same files, compare their sha256:

```
8203ec7a34ed8c5add8c9aa1ce7d060d833f33af8f4c57a8f2eb34f12cdd93e5  SQCGen.cs      4.0
b11d8cd01de3ee9690b2bbb4a963f7a57408dae1dc0d8ef0c4a2445ad885c16f  quickchat.cs   4.0, generated
13a4b72f3741db325c3ca9e416bbad121583ce3546683811c2f9edb7c98e97d6  quickchat.txt  4.0
150a857fbfbc33f11f979201a48c56244cdb9d0d07809b21584709083d4ac89f  SQCGen.exe     3.1, 3.2 and 4.0
4155ec3c2b529206b7671f55da31d1fcf857848728190435ff0613fcabc1b260  SQCFilter.exe  3.1, 3.2 and 4.0
```

- **A 4.0 file says "SQCGen v3" in its first line.** The program was not changed for 4.0; only `SQCGen.cs`, the list and
  the manual were. Look for `SQCGen.cs v4.0` in the third line.

</details>

## Using the ready-made list

For beginners the manual suggests this way: no list of your own, all 608 chats at once.

1. Do steps 1 to 3 of [Your first own quick chats](#your-first-own-quick-chats).
2. Copy `SQCGen\quickchat.cs` over `scripts\quickchat.cs`.
3. Print `MapNumpad.txt`. It has the number of each chat.
4. Start the game.

**To uninstall,** delete the `SQCGen` folder and put your saved `quickchat.cs` back.

SQCGen writes no log. The first line of a generated `quickchat.cs` holds the folder and name of your list file: look at
it before you share the file.

## The keys

### Sending a chat with the numpad

Type the number, then one of these keys. All are on the numpad.

| Key | Sends to |
|---|---|
| Enter | everybody |
| `+` | your team; in deathmatch this is everybody |
| `*` | the player you have targeted |
| `/` | the player you selected |
| Num Lock | only you |
| `-` | nobody: it clears the number you have typed |

The manual's example: 5, 6, 1, `+` sends chat 561 to your team. A chat that does not go to everybody gets the
recipient added to its text, such as `(Team)`.

**These keys are then not free for driving.** In the game's standard keyboard map the numpad steers. If you drive with
it, use the function keys instead.

### Sending a chat with the function keys

The manual calls this the default, **but the 4.0 files are set to the numpad**. See [Settings](#settings) to change it.

1. Choose who gets your chats: Shift with a numpad key. The choice stays.
2. Press Shift+F1 to Shift+F9 for each digit but the last.
3. Press Ctrl+F1 to Ctrl+F9 for the last digit. This sends the chat.

| Keys | Meaning |
|---|---|
| Shift+Numpad 5 | to everybody (at the start) |
| Shift+Numpad 6 | to your team |
| Shift+Numpad 2 | to your target |
| Shift+Numpad 3 | to the selected player |
| Shift+Numpad `.` | only to you |
| Shift+Numpad Enter | clears what you have typed |

Ctrl+F1 to Ctrl+F9 are the first nine chats. Shift+F2 and then Ctrl+F1 is the tenth. `MapFKeys.txt` has the keys of each
chat: `321` there means Shift+F3, Shift+F2, Ctrl+F1.

**The Shift part stays after a chat.** So the next Ctrl key sends from the same group of nine. Shift+F1 goes back to the
first group.

### The other keys

These work with both ways of typing.

| Key | What it does |
|---|---|
| Alt+F1 | help, in several message boxes |
| Alt+Q | once after each spawn: jammers, cloak, shield focus, nearest enemy; starts the HUD text |
| Ctrl+Left, Ctrl+Right | select the previous or next player |
| Alt+Z, Alt+X | say "Hi" with the name of the last player in the list, or the last but one, to everybody |
| Alt+P | show your ping |
| Alt+F | stop the chats that are playing |
| Alt+K | turn all chats off, your own too. **No key turns them on again** |
| Alt+F11 | start or stop a series of screenshots |
| Alt+F12 | rejoin the last server. **Only from the Join Game page** |

**Press Alt+Q only once for each spawn.** Its script sends the game's own on/off actions for jammer and cloak, so a
second press can turn them off again.

**The HUD text** shows your target's name, weapons, distance and direction, and who is selected. The author warns that
Alt+F12 at another moment can do "weird things", "including crashes".

### Finding a chat

Open the console, the game's text window, with the `~` key and type:

```
findqc("flag");
```

It prints the number and text of each chat that contains the word. Capital letters count. It needs game version 1.003 or
later.

<details>
<summary>Evidence and details</summary>

- All keys are the `bind()` lines of `SQCGen.cs` 4.0, lines 18-94 [C].
- **A third way of typing,** `$qcNumpad=2`, is not in the manual: the number from the keys 0 to 9 above the letters, the
  recipient from the numpad.
- **What the numpad does in the stock keyboard map:** 4 and 6 turn, 8 and 2 are speed, 5 stops, Enter is the reactor
  [S, `_defKeyboard.cs`]. Num Lock is the pause key [S, `_gameActions.cs`].
- **Stock key maps that use the other keys** [S]: Ctrl+Left and Ctrl+Right turn the view in some maps, Alt+F1 gives a
  command in `EarthSiege2.cs`, and Shift+F1 gives one in `_defKeyboard.cs`. The manual says that Shift+F1 "is important
  for Starsiege's single player mode".
- **Alt+Q** is `qc::LockAndLoad()`. It sends `IDACTION_CAMOUFLAGE`, `IDACTION_ECM_TOGGLE`,
  `IDACTION_THERMAL_DIFFUSER_TOGGLE`, `IDACTION_SET_NAME_TAG`, `IDACTION_TARGET_CLOSEST_ENEMY`,
  `IDACTION_SHIELD_TRACK` and four times `IDACTION_SHIELD_FOCUS_ADJ`.
- **The screenshots** come twice a second and end by themselves after 29 (`$qcx::maxFrame` is 30, and the 30th call
  stops). The manual does not say so.
- `findqc()` does not list macro chats. It needs `convertSpaces()`, which retail 1.000 lacks [E].

</details>

## Macro chats

A macro chat has a word with a `#` at its end instead of a text. When you send it, a function of that name makes the
text. You send it like any other chat, to anyone.

| Number in the shipped list | Name | What it says |
|---|---|---|
| 900 | `SQCGenURL` | the version and the author's old web address |
| 901 | `WeaponList` | how many missile and spider vehicles each team has; see [Known problems](#known-problems) |
| 910, 911 | `JoinHello`, `Join2Hello` | hello to the last player in the list, or the last but one |
| 912, 913 | `TargetHello`, `SelectHello` | a random greeting with the name |
| 914 to 925 | `TargetWatch`, `SelectWatch` and ten more | a word, then name, vehicle, weapons, distance, direction |
| 926 | `TargetTakeLead` | "Take the lead" and the name |
| 927 | `TargetFollowMe` | "Follow me" and the name |
| 928, 929 | `TargetIgnore`, `SelectIgnore` | switches Ignore on or off for that player, and **says so in the chat** |
| 930, 931 | `TargetDump`, `SelectDump` | nothing: writes damage to the console of a game you host |

- **Your own list has none of these** until you copy their lines from `quickchat.txt`. The Alt keys work without them.
- Numbers 914 to 925 come in pairs, Target and Select. The words are Watch, Incoming, Kill, Protect, Engaging and Need
  help with. They also put a nav point on the vehicle.
- **The nav point follows the vehicle** for up to 30 seconds, but only if you pressed Alt+Q before.
- **No target?** Then nothing is sent, and you get a message such as "No vehicle targeted."

### Making one of your own

1. Write a function in `SQCGen.cs`. Its name starts with `qc::`, and it returns the text:

   ```
   function qc::HowMany() {return "Players here: "@playerManager::getPlayerCount();}
   ```

   Press Enter after the last line of `SQCGen.cs` too: the program loses a last line without it.

2. Add its line to your list: `Say("Everybody",1,"HowMany#","");`
3. Drop the list on `SQCGen.exe` and restart the game.

**The manual gives the wrong prefix here.** It says `qcx::`, but the script calls `qc::`. A macro function that returns
nothing sends nothing.

<details>
<summary>Evidence and details</summary>

- `HowMany` was written for this page and is in no file of SQCGen.
- `qcx::macro()` takes off the `#` and runs `qc::NAME()` with `eval()` [C]. The same works for the sound: `HelloWav#`
  runs `qc::HelloWav()`, which picks one of three.
- The greetings are the lines `$hitxt[$nhitxt++] = "Hi";` and following. The author's comment: "Add more, or comment out
  any of the following lines".
- The nav point is moved by `qcx::daemon()`, which only Alt+Q starts.
- Why Ignore tells everyone, in the author's comment: "so chat spammers get some negative feedback".

</details>

## Writing a chat list

One line is one chat:

```
Say("Everybody",1,"Some text.","foo.wav");
```

- **Only the text and the wav name count.** The first part can stay `"Everybody"`: you choose who gets the chat with a
  key.
- **`Say` needs its capital S.** With `say` the program takes the wrong parts of the line.
- **No quote marks inside the text.** Use `'`.
- For a backslash in the text, type two: `\\`.
- **Do not begin the text with `//`.** The game would skip the message.
- The wav name must be exactly right, or no sound plays. For a chat without sound, write `""`.
- Empty lines are skipped. A line that begins with `//` is a comment.

To group your chats, give the next one a number yourself. The chats after it count on from there:

```
// id=100
Say("Everybody",1,"I have the flag.","M0_CTF_ihave.wav");
Say("Everybody",1,"Who has the flag?","M0_CTF_whohas.wav");
```

These are 100 and 101. For the function keys write `// fn=321` instead: Shift+F3, Shift+F2, Ctrl+F1. **Do not use a
number twice.** The program does not warn you, and the later chat replaces the earlier one.

**The program looks for `id=` and `fn=` anywhere in a line.** A chat with one of them in its text is lost. A
comment with one of them changes the numbers that follow.

### If something is wrong

| What you see | What to look for |
|---|---|
| `Skipped garble:` in the black window | a line with a missing quote mark; all chats after it get a number one lower |
| text but no sound | the wav name is wrong, or the file is missing or in the wrong format |
| no chats at all | an error in `SQCGen.cs`; take the original again |
| the old chats | the game was not restarted, or the `SQCGen` folder is not directly inside the game's folder |
| someone else's chats | a second `quickchat.cs` in the game's folder itself; delete that one |

<details>
<summary>Evidence and details</summary>

- The format and the table are from `SQCGen.html`; the `id=` trap, the capital S, the quote marks and the ignored first
  part are from `src/SQCGen.c` [C]. The `//` rule is in the head of stock `quickchat.cs` [S].
- **A line with only a dot** at its start skips one number. This is in the source, not in the manual.
- Colour codes such as `<F5>` can stand in a text: the shipped list has `<F5>Warning: Mines.`

</details>

## Sounds and taunt packs

A taunt pack is a zip with wav files and a chat list. To add one:

1. Copy its wav files to the game's folder.
2. Copy the `Say` lines of its list into your own list.
3. Drop your list on `SQCGen.exe` and restart the game.

**Do not copy a `quickchat.cs` from a pack.** Use its lines instead: drop it on `SQCFilter.exe`. That program writes all
its chats to `SQCFilter.txt`, ready to copy. It cannot read a file that SQCGen 3 or 4 has made.

**Only players who have the same pack hear it.**

### Packs with a list for SQCGen

| Zip | List | Made by |
|---|---|---|
| `budtaunts.zip` | `budtaunts.txt`, 14 chats | [OF] Pincushion, June 2000 |
| `pmtaunts.zip` | `PinMisc.txt`, 23 chats | not signed; Pincushion calls the next one "#2" |
| `pm2taunt.zip` | `pinmisc2.txt`, 39 chats | [OF] Pincushion, June 2000 |
| `zwtaunt.zip` | `zwtaunt.txt`, 20 chats | [OF] Pincushion, March 2001 |
| `Seftaunt2.zip` | `SQCGen-2.txt`, 33 chats | Seferg, "Testcase Taunt Pack" |
| `montyqc.zip` | `MontyPython.txt`, 18 chats | not known |
| `SODGARBLE.zip` | `SOD garble.txt`, 18 chats | SOD; the sounds "thnx to BDU Skinless" |
| `braksounds.zip` | `brakchat.txt`, 18 chats | not signed; the file names say Brak |

**`MontyPython.txt` and `SOD garble.txt` have no line break at their end.** If you drop one on the program as it is, its
last chat is lost. Open it and press Enter at the end first.

### Making your own sounds

- **Format:** 8-bit, uncompressed, mono PCM. The author warns that some other formats stop all your quick chats until
  you restart the game.
- **Length:** 15 seconds at most in game version 1.004. Longer files are ignored.
- **Name:** do not begin it with a number, says Testcase: the game "will not play it".

**Only one `quickchat.cs` can be in use.** Some well-known ones have SQCGen's script inside, with more added: the
Ultimate Quickchat Pack, Raven's Quickchats and Sentinal's Quickchats. With SQCGen you replace the one you have.

<details>
<summary>Evidence and details</summary>

- The heads, dates and counts are from the lists themselves [C]. `PinMisc.txt` has no name and no date in its text.
- **Scripts made with SQCGen** [C]: Ultimate Quickchat Pack 2 and 2.9 (^[GoP] TikiMaster^, [GoP]~SoMeOnE and a third
  [GoP] member) have version 3.1 inside, Raven's (Gen. Raven [M.I.B.]) and Sentinal's (Com. Sentinal [M.I.B.]) 3.2, and
  `Braks_Quickchat.cs` 2.0.
- `SQCFilter.exe` looks for `Say(` anywhere in a line, so it also takes chats that are commented out. It writes
  `"Everybody"` for every recipient. A file made by SQCGen 3 or 4 holds its chats as `$qcT` lines, without `Say(`.
- The sound format is from `SQCGen.html`; the name rule from Testcase's taunt page [C]. The 15 seconds are a change of
  the 1.004 patch.

</details>

## Settings

**Change them in `SQCGen.cs`**, then drop your list on `SQCGen.exe` again. A change in `scripts\quickchat.cs` works too,
but the next run of the program overwrites it.

| Global | As shipped | Meaning |
|---|---|---|
| `$qcNumpad` | 1 | how you type numbers: 0 function keys, 1 numpad, 2 number keys |
| `$qcHUDenabled` | 1 | 0 turns the HUD text off: the target and the selected player |
| `$qcHUDx` | 0.010 | its place from the left: 0.0 to 1.0 |
| `$qcHUDy` | 0.210 | its place from the top: 0.0 to 1.0 |
| `$qcMaxchat` | 3000 | the highest number that `findqc()` and the help look at |

To move one key, change its `bind()` line between `START BINDINGS` and `END BINDINGS`. This one is the numpad's `+`:

```
bind(keyboard0, make, "numpad+", TO, "say_qcID10(1);");
```

**Waiting time.** There is no setting for the 5 seconds between two chats: the number stands in `qcx::say()`. The
manual's advice to those who dislike it: "Uninstall SQCGen."

## How it hooks into the game

This section is for people who write scripts.

**It takes the place of a stock script.** The game runs `scripts\quickchat.cs` once when it starts, but not on a
dedicated server. That is why every change needs a restart.

What differs:

| Stock | SQCGen 4.0 |
|---|---|
| `QuickChat1()` to `QuickChat9()`, called by Ctrl+F1 to Ctrl+F9 | not there |
| `InitQuickChat()` loads `Taunts.vol` | the same, and 24 campaign volumes |
| the console is as you set it | the console is switched on |

**With the numpad setting, Ctrl+F1 to Ctrl+F9 have nothing to call any more.**

It defines no map callback (a function that the game calls for a map), so a map that you host keeps all of its own.

Two things can clash with another client script:

- **HUD labels 0 and 1.** SQCGen writes its text there.
- **`remoteping()`.** The answer to SQCGen's ping runs this function. Starsiege Nova (`Nova_NetLib.cs`) defines one with
  the same name; the file that runs last wins.

<details>
<summary>Evidence and details</summary>

- `console.cs` runs `exec( "quickchat.cs" );` in the part for games that are not a dedicated server [S].
- The game calls `InitQuickChat()` at a join and at each entry to the vehicle bay [R, 1.003r client].
- Names: "functions with the prefix qc:: are meant to be called from binds, qcx:: denotes functions used internally and
  NOT suitable for binds" (a comment in `SQCGen.cs`). The keys for typing use names without a prefix: `add_qcID()`,
  `say_qcID10()`, `set_qcWho()`.
- **Which key wins** when a key map and `quickchat.cs` both use it is not known. The manual says that SQCGen "replaces"
  the game's.
- The game has a mute of its own for players who send too fast. A script's `say()` does not pass through it [E, retail
  1.000; R, 1.000 server, 1.003r client]. SQCGen's own 5 seconds are in `qcx::say()`.

</details>

## Older versions

**Use 4.0 unless you have a reason not to.** A list made for an older version works in it.

| Version | Date | What it can do |
|---|---|---|
| 1.0 | 31 March 1999 | nine chats: it puts the first nine lines of a list into `quickchat.cs` |
| 2.0 | 14 April 1999 | 81 chats: Shift+F1 to F9 choose a set, Ctrl+F1 to F9 a chat |
| 3 | 10 June 1999 | any number of chats, numpad or function keys, `SQCFilter.exe` |
| 3.1 | 14 June 1999 | the function keys mended |
| 3.2 | 3 March 2000 | other words for the recipients, a longer list |
| 4.0 | 17 September 2002 | Self and Select, macro chats, HUD text, `findqc()`, help |

What a user of an older version should know:

- **In 1.0 and 2.0 the first part of a `Say` line counts.** It decides who gets the chat. From 3 on, the key decides.
- **In 3.1 the recipients are `"MyTeam"` and `"MyTarget"`.** The manual of 3.2 says that patch 1.004 changed "MyTeam" to
  "Team". So take 3.2 or 4.0 with 1.004.
- **3.2 is set to the numpad,** and 3.1 to the function keys. The manuals of both call the function keys the default.
- **Before 4.0 there is no 5-second wait** and no message only to yourself.

<details>
<summary>Evidence and details</summary>

- The dates of 1.0 to 3 are from the head of `src/SQCGen.c`, those from 3.1 on from the History in `SQCGen.html` [C].
  Version 3 itself was not found as a file.
- **In 3.1 and 3.2 the numpad's `/`** sends to `"MyTeamMyTarget"` and `"TargetTeam"`. In 4.0 that key is the selected
  player.
- **Target.** The manuals from 3.1 on say of Target and TargetTeam: they "actually work just like Everybody", "a bug in
  Starsiege not SQCGen". 4.0 no longer passes the word: it finds the targeted player and sends to that player's number.
- The zips are `sqcgen1.zip`, `sqcgen2.zip`, `sqcgen31.zip`, `sqcgen32.zip` and `sqcgen40.zip`. Version 1 has no
  `SQCGen.cs`.

```
63cea7ae8c2af08fa9198b0ba02a34e7f8c5b073349b9ff0d1e0efb5e427b7e8  SQCGen.cs   2.0
ffbfdb243933e9bbee90d12616d717f21af3ee5b665a0e53a2885835d2f18159  SQCGen.cs   3.1
bf4d35fe6f5bcf6e14f088b33124365d4384c0706d728b61c87e06a479c45a0f  SQCGen.cs   3.2
```

</details>

## Techniques worth knowing

You do not need this section to use SQCGen. All pieces are from `SQCGen.cs` 4.0.

### Text that calls a function

`qcx::macro()` compares the text with itself, cut by one character and with a `#` added. If they are equal, the text
ends in `#`:

```
%cmd = strAlign(strlen(%txt)-1,left,%txt);
if (%cmd@"#" == %txt)
	return eval("qc::"@%cmd@"("@%who@");");
```

### A repeating function that runs only once

`qcx::daemon()` calls itself every second. If Alt+Q starts it again, the new one must stop. It does so when the last
call was less than half a second ago; otherwise the old one can be the one that stops:

```
if ($qcx::daemonTime != "") {
	%dt = getSimTime()-$qcx::daemonTime;
	if (%dt < (0.5*$qcx::daemonFreq))
		return; // daemon already running, stop this one
}
```

## Known problems

The first two are stated by the author. The rest was read in the files.

### While you play

- **Alt+F12 in the wrong place** can crash the game. Use it only on the Join Game page.
- **Someone with exactly your name** may get the messages that were meant only for you. The script finds you by name.
- **Trying again too early makes you wait longer.** Each try starts the 5 seconds again, a refused one too.
- **The HUD text and the moving nav point need Alt+Q first.** So does having a player selected without pressing
  Ctrl+Left or Ctrl+Right.
- **Be careful with `WeaponList` (chat 901) on someone else's server.** It asks for each player's team with a command
  that looks only in the server's own data. It may count wrongly; a similar command froze the game.

### When you make a list

- **The traps of the list format** are under [Writing a chat list](#writing-a-chat-list). The last line without an Enter
  is the one to remember.
- **If the program stops with an error,** `scripts\quickchat.cs` can already be emptied. Put your copy back.

<details>
<summary>Evidence and details</summary>

- **The name:** `qcx::clientPid()` compares `getName()` with `$client::name`. The author's comment: "whoops: what if
  someone else has your exact name?" [C]
- **The wait:** `qcx::say()` sets `$qcx::sayTime` before it tests the 5 seconds [C].
- **`WeaponList`:** `getTeam()` looks only in the server's world and does not test for one [E, 1.004]. So does
  `getObjectId()`, which froze a joined client when it was given a map path [R, 1.000]. `getTeam()` itself was not tried
  there. Starsiege Nova has its own, "which actually works on the client side" [C, `Nova_LibExt.cs`].
- **Ignore:** a player wrote on a forum in 2003 that they could not get the mute of 4.0 to work. They had not spent
  much time on it, "or reading the documentation" [C].
- **The emptied file:** the program opens `scripts\quickchat.cs` for writing before it opens `SQCGen.cs` and the list
  [C, `src/SQCGen.c`].
- **Slips in the in-game help** [C]: for the function keys it names Keypad 1 for the team. The key is Shift+Numpad 6,
  and all the recipient keys there need Shift. For `$qcNumpad=2` it tells you to type on the keypad.
- **A long help page:** with the function keys the first help box has 265 characters. A box of more than 254 is drawn
  cut [R, 1.003r client]. This box itself was not tried.

</details>

## Credits and sources

SQCGen was "conceived, written, tested, and documented by [OF] Pincushion". The manual thanks:

- **Xac**, whose quick chat scripts gave the first idea
- **Testcase**, who tested the early versions and made many packs
- **Raven M.I.B.** for the idea of macro chats, `findqc()` and the help
- **{GotLag?}** for the own vehicle on a client, the ping and the text search (see [GLUTIL.md](GLUTIL.md))
- **Rock**, **Sentinal M.I.B.** and **Orogogus** for the ideas behind selecting a player and the HUD text
- **Billy Bob** for testing 4.0

<details>
<summary>Evidence and details</summary>

Read for this page: all scripts, lists, manuals and C sources of the five SQCGen zips; the lists of the packs; the heads
of the scripts made with SQCGen; the readmes of `braksounds.zip` and `uqcv2.zip`; Testcase's taunt page (testcase.net);
the topic "how To Stop SPamming of Chat Window" (StarSiege Holdover Forums, January 2003). Stock scripts:
`quickchat.cs`, `console.cs`, `sound.cs`, `_gameActions.cs`, `_defKeyboard.cs`, `HG.cs`, `MW.cs` and `EarthSiege2.cs`.

</details>

## How we know

Almost everything here was read in the files of SQCGen and in its manual. Nothing was tried in a running game for this
page. The tags in the folded blocks mean:

| Tag | Known from |
|---|---|
| none, or [C] | community scripts and documents: here mostly SQCGen's own |
| [S] | a script that came with the game |
| [R, exe] | a run of the game, with the version of the program |
| [E, exe] | reading the game's program. This is the weakest: doubt it first |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
