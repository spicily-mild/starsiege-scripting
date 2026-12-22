# QBan

QBan is a ban tool for dedicated Starsiege servers, made by [OF] Pincushion. It keeps its bans in a file, so they are
still there after the server restarts.

**To put it to use:** you copy its files into your game folder, add one line to `autoexec.cs`, and restart the server.
The steps are in [Installing and running](#installing-and-running). After that it checks each player who joins, and you
type commands such as `Qban(2050);` to ban someone.

One version is known: 0.1, "Last updated: Apr 30, 2001". Its readme, `qban.txt`, is thorough. This page sums it up and
adds what the code shows. What it says was not checked in a running game.

## Before you start

- It needs version 1.003 of the game or later.
- Only the server installs it. Players install nothing.
- It is ready for deathmatch, team deathmatch and capture the flag. Other game types need
  [one more line](#adding-the-check-to-other-game-types).
- An address is not a person. Read [Known problems](#known-problems) too.

**Words used on this page**

| Word | Meaning |
|---|---|
| dedicated server | a server started on its own, with nobody playing on it |
| console | where you type commands. The server has one, and so does each player's game |
| IP address | the number of a player's internet connection, such as `192.168.1.102` |
| port | a second number after the address, behind the `:` |
| subnet | here: all addresses that differ only in their last part |
| player ID | the number the server gives a player who joins, such as `2050` |
| `autoexec.cs` | a script that the game runs at each start |
| library | a script that many maps load, such as `DMstdLib.cs` for deathmatch |
| callback | a function that the game calls for you. `player::onAdd()` is called when a player joins |
| global | a variable that starts with `$`. Every script can see it |
| stock | as it came with the game |

**On this page**

1. [What it does](#what-it-does)
2. [The files](#the-files)
3. [Installing and running](#installing-and-running)
4. [Adding the check to other game types](#adding-the-check-to-other-game-types)
5. [Commands](#commands)
6. [Settings](#settings)
7. [Techniques worth knowing](#techniques-worth-knowing)
8. [Known problems](#known-problems)
9. [Credits and sources](#credits-and-sources)
10. [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

The game has a ban command of its own, `ban()`, but it forgets its bans when the server restarts. QBan does two things
at once: it calls `ban()` for 10 minutes, and it writes the address to its list. A player who comes back later is
recognised and banned again.

- **It checks each player when they join,** and at no other time. It compares their address with every entry of the
  list.
- **It bans players with harmful names by itself.** A name that contains `<R`, `<r`, `<Y` or `<y` gets its player
  banned and added to the list. The readme calls these Nasty Names: codes in a name that harm the server and its clients.
- **It does not stop that harm.** The readme warns that the "damage is done before QBan can kick them". It recommends
  the M.I.B. Hack Immunity Patch as well.
- **It announces names that begin with `/`** to everyone: `<name> joined the game.` The readme calls them "Stealth
  Names".
- **The list works by address, never by name.** The name in an entry is only a note. An entry can also cover a whole
  subnet.
- **You give commands** to ban, unban and list in the server console. Players who have a password can give them too.

<details>
<summary>Evidence and details</summary>

- All of this section is from `qban.cs` [C], and the quoted words are from `qban.txt` [C].
- The check is `Qcheck(%pid)`. It runs on each join, and only then. A match is banned for `$Qmin` minutes with the
  message `$Qreason`.
- The port is stored as `:0`, which matches any port. An address part of 0 matches any value; that is how one entry
  covers a subnet.
- **The 10 minutes.** The readme says that the server refuses that address for this time. In 1.004 `ban()` keeps the
  address together with the port [E, 1.004, not run], so a player who comes back from another port may get in earlier.
  `Qcheck()` then bans them again, since the list ignores the port.

</details>

## The files

All five files come in `qban01.zip`. They are not included with this page.

| File | What it is | Where the readme puts it |
|---|---|---|
| `qban.cs` | the tool | `scripts\` |
| `qbanlist.cs` | the ban list, empty as shipped | the game folder |
| `DMstdLib.cs` | the stock library with one added line | `multiplayer\`, over the stock file |
| `CTFstdLib.cs` | the same for capture the flag | `multiplayer\`, over the stock file |
| `qban.txt` | the readme | `scripts\` |

The added line is what calls QBan when a player joins. It is the first line in `player::onAdd()`:

```
if(!Qcheck(%this)) return;
```

<details>
<summary>Evidence and details</summary>

Compared with the stock files of retail 1.000 and 1.004, the two libraries differ only in that one line.

To see whether you have the same files, compare their sha256 checksums:

```
3d0b578d9274e5a123ec7ab55bfbfa1d93dc3baf78ef4d00541d275d7add67be  qban.cs       0.1
4f36e949b5df385f35cfb622a239fcc55b9d24d0a260021a67a0f1feb6bf309a  DMstdLib.cs
0f9c9124461e90b93d73858037ccb442ff13f511c42a1a48307c4f4e65dbccca  CTFstdLib.cs
```

</details>

## Installing and running

**Check your version first: QBan needs 1.003 or later.** On version 1.000 no address on the list would ever match.

1. Make a backup of `DMstdLib.cs`, `CTFstdLib.cs` and `autoexec.cs`.
2. Copy the files to the places in the table above. You need `DMstdLib.cs` only for deathmatch and team deathmatch, and
   `CTFstdLib.cs` only for capture the flag.
3. Add a new last line to `scripts\autoexec.cs`:

   ```
   if ($CmdLineServer) exec("qban.cs");
   ```

4. Do you run another game type, or have you changed your own copies of the libraries? Then add the check by hand:
   [the next section](#adding-the-check-to-other-game-types).
5. See that `qbanlist.cs` is in the game folder before the server starts, even while it is empty. The
   game does not find a list file that was first made while it runs, until it restarts.
6. Start the server. Its console should print `QBan: Version 0.1 by [OF]Pincushion. The list has N entries.`

### Letting players use the commands

This is off until you choose a password.

1. Set `$Qpassword` in `qban.cs`, for example `$Qpassword = "shh";`.
2. Give the password only to the players who may ban.
3. Each of them must have their console enabled, with `Console::enable(true);` in their own `autoexec.cs`.

### Personal data

**Take care when you share these two files.**

- `qbanlist.cs` holds the names and IP addresses of banned players.
- The server's log, if `$missionLogFile` is set in `autoexec.cs`, holds names and addresses too. QBan adds a line for
  each ban, each rejection and each remote command.

<details>
<summary>Evidence and details</summary>

- The steps are from `qban.txt` [C].
- **Why 1.003.** The address check uses `isEqualIP()`, which came with 1.003 [E, the builds compared]. Retail 1.000
  answers it with `Unknown command` [R, 1.000].
- **Why the list must be there at the start.** `exec()` does not find a file that was first made during the run, until a
  restart or, from 1.003, `appendSearchPath();` [R, 1.003r and 1.000].
- **What QBan writes to the log,** with date and time: each ban and each rejection with name and address, and each
  remote command with the sender's name and address (not the password they typed).
- Stock scripts already write the address of each joining player to that log [S, `missionStdLib.cs`].

</details>

## Adding the check to other game types

**QBan checks nobody unless the game's `player::onAdd()` calls `Qcheck()`.** The two libraries that come with it do.
For any other game type, find the `player::onAdd()` that it uses and add the check as its first line:

```
function player::onAdd(%this)
{
    if (!Qcheck(%this)) return;
    player::onAddLog(%this);
    ...
```

The `...` stands for the rest of the function, which you leave as it is.

- **Which file?** The definition that is loaded last is the one that counts. If the map or its library has a
  `player::onAdd()` of its own, that one replaces the one in `DMstdLib.cs`, so the line goes there.
- **Pass a player ID.** `Qcheck()` returns 0 when it has banned the player, and 1 otherwise.

If the game type has no `player::onAdd()`, the readme gives this one. Put it in the file that has `onMissionStart()` or
`onMissionLoad()`:

```
function player::onAdd(%pid) {Qcheck(%pid);}
```

<details>
<summary>Evidence and details</summary>

- The instruction and both examples are the readme's [C]. `qban.cs` redefines no callback, which is why the line is
  needed.
- Files with a `player::onAdd()` of their own:

| File | Used by |
|---|---|
| `Starsiege_Football.cs` | football; named in the readme |
| the `WAR_` maps | WAR; named in the readme |
| `Harvest_StdLib.cs` | Harvester |
| `OVStdLib.cs` | Overrun |
| `BoPstdlib.cs` | BoP maps; loaded after `DMstdLib.cs` |

</details>

## Commands

First find the player's ID: `playerlist();` shows the players and their IDs. Then ban them. The readme's examples, for
player `2050` and the password `shh`:

```
Qban(2050);
remoteEval(2048,Qban,"shh",2050);
```

The first is typed in the server console. The second is typed by a player in their own console. `remoteEval()` asks
another computer to run a command, and `2048` is the server. This page calls that form a remote command. It works only
after you have [set a password](#letting-players-use-the-commands).

In the table, `ID` is the player ID, `N` is the number of an entry in the list, and `pw` is the password.

| Server console | From a player's console | What it does |
|---|---|---|
| `Qban(ID);` | `remoteEval(2048,Qban,pw,ID);` | bans the player and adds their address to the list |
| `Qbansubnet(ID);` | `remoteEval(2048,Qbansubnet,pw,ID);` | the same, for everyone in that subnet |
| `Qbanname("name");` | `remoteEval(2048,Qbanname,pw,"name");` | `Qban` for the player now on the server with exactly this name |
| `Qbanlist();` | `remoteEval(2048,Qbanlist,pw);` | shows the list with its entry numbers |
| `Qunban(N);` | `remoteEval(2048,Qunban,pw,N);` | removes entry N |
| `Qinfo();` | `remoteEval(2048,Qinfo,pw);` | shows the version and the number of entries |
| `Qload();` | none | reads the list file again after you have edited it |
| `Qsave();` | none | writes the list file; every ban and unban does this by itself |
| `ban(ID,min,"msg");` | `remoteEval(2048,ban,pw,ID,min,"msg");` | the game's own temporary ban; nothing goes on the list |

- **`Qunban` does not let the player in at once.** It does not lift the running `ban()`. The player waits for it to end,
  or for a server restart.
- **After `Qunban`, list again** before you remove another entry: the last entry has taken the number of the removed
  one.

### Editing the list by hand

`qbanlist.cs` has one line for each entry. The readme's example:

```
$Qnm[$Qn]="Script Kiddie #63"; $Qip[$Qn]="IP:192.168.1.102:0"; $Qn++;
```

1. Change, add or remove such lines. The name is only a note and may be empty, `""`. The port, the last number, must be
   0.
2. Keep the line `$Qn=0;` above the entries. Without it, `Qload();` adds the file to the list already in memory.
3. If the server is running, type `Qload();` in its console right away. Until you do, the next ban or unban writes over
   your changes.

`Qload();` does not check players who are already on the server. Use `Qban` for them.

<details>
<summary>Evidence and details</summary>

- The commands are from `qban.txt` and `qban.cs` [C].
- `Qbansubnet` sets the last part of the address to 0, which matches any value.
- The remote form of `ban` uses `$Qmin` and "Come back soon." when the last two values are left out.

</details>

## Settings

You set all of these in `qban.cs`.

| Global | Default | Meaning |
|---|---|---|
| `$Qlistfile` | `"qbanlist.cs"` | the list file; do not name a folder |
| `$Qreason` | a text that says the ban is permanent | shown to the banned player after the game's own ban message |
| `$Qpassword` | `""` | password for the remote commands; capitals matter. Empty: none is accepted |
| `$Qmaxbadpw` | 4 | the wrong password on which the sender is banned: here the fourth |
| `$Qmin` | 10 | minutes for each `ban()` |
| `$Qbad[n]`, `$Qbadn` | the four codes `<R`, `<r`, `<Y`, `<y` | texts not allowed in a name, and their number |
| `$Ql[n]`, `$Qln` | the characters `<RrYy0123456789:.` | the characters the text search can recognise, and their number |

- **Never put a folder in `$Qlistfile`.** The author's comment: "SS may crash if you try".
- **To forbid another text in names,** add a line below the last `$Qbad` line, in the same form. Each new character in
  it must also be added to `$Ql[n]`, in the same way. The script's own last line of each table:

  ```
  $Qbad[$Qbadn] = "<y"; $Qbadn++;
  $Ql[$Qln] = "."; $Qln++;
  ```

- **How long should `$Qmin` be?** The author's advice: long enough to bore a troublemaker, short enough for someone
  banned by mistake.

<details>
<summary>Evidence and details</summary>

- The first five globals are at the top of `qban.cs` [C]. The two tables are at lines 230-247 (`$Ql`) and 277-281
  (`$Qbad`).
- **A password for each server.** `autoexec.cs` runs before the server's own file [S, `console.cs`]. So a line such as
  `$Qpassword = "...";` in the server file replaces the value from `qban.cs`. This is a suggestion; it is not in the
  readme.

</details>

## Techniques worth knowing

This section is for people who write scripts. All three techniques are from `qban.cs`.

### A data file that is a script

QBan saves its list as a script. It reads the list back with `exec()`, which runs a script file.
`Q_save()` starts the file with `export()` and adds the lines with `fileWrite()`:

```
export("$Qtitle",$Qlistfile,overwrite);
fileWrite($Qlistfile,append,%out);
```

This has a danger: whatever stands in the file is run. See [Known problems](#problems-with-the-list-file).

### One function, two ways in

The work is done in one function, `Q_ban(%adm,%pid)`. Two short functions call it: one for the server console, one for
players.

```
function Qban(%pid) { Q_ban(0,%pid); }

function remoteQban(%adm,%pw,%pid) {
	if (!Q_auth(%adm,%pw,"Qban")) return;
	Q_ban(%adm,%pid);
}
```

The console form passes 0 as the admin. The remote form checks the password first, then passes the sender. `Q_msg()`
uses that value to answer in the right place.

### Searching in text without a search command

The language can only cut a text to its first characters. `QletterCheck()` finds a text's last character by trying:

1. Cut off the last character.
2. Add a candidate from a table, `$Ql[]`.
3. Compare with the original. If they are the same, that was the character; if not, try the next one.

A character that is not in the table reads as a space.

<details>
<summary>Evidence and details</summary>

- All from `qban.cs` [C].
- The readme credits Orogogus with the `export()` and `fileWrite()` method.
- `QstrAlignR()` (from Dull's `strAlignR`), `Qstrstr()` and `Qstrrchr()` build on `QletterCheck()`.

</details>

## Known problems

The two under "Problems with bans" are stated by the author. The others were read in the code.

### Problems with bans

- **An address is not a person.** Many players get a new address each time they connect. A subnet ban also hits people
  who did nothing.
- **A long list** is unwieldy, and `Qbanlist` "may be useless or even cause trouble" with one.

### Problems with the list file

**Keep a backup of `qbanlist.cs`.** The list can be lost or damaged in these ways:

- **A player's name can break the file.** This takes a name with a double quote in it, or a backslash at its end. That
  entry and all entries below it can be lost. Part of such a name could even run as script.
- **Is that likely?** Whether the game allows such names is not known. To be safe, empty the name by hand: it is only
  shown in messages and in the list.
- **A save rewrites the whole file from memory.** Comments you wrote in it are lost, and so are lines you added without
  calling `Qload();`.
- **Two servers run from the same game folder share the file.** Each has its own list in memory. The one that saves last
  overwrites the bans the other has added.

### Problems with the commands

- **With an empty password, a player can get banned for trying.** Every remote command then counts as a wrong password,
  and the fourth try puts the sender on the list.
- **Wrong tries are not forgotten** after a right one.
- **`Qbanname` sent by a player gives that player no answer.** The ban itself is made, but the messages appear only in
  the server console. The guard against banning yourself does not work in this form either.

### When other files are loaded

- **In a game hosted from the menu, QBan does not work.** `qban.cs` is loaded only on a dedicated server. The replaced
  libraries are still used there, and they do some harm: the welcome message is missing, and in deathmatch also the log
  line for the join.
- **Other packages replace the same files.** `ssvote.zip`, `atrscoring.zip` and `Sentinal_Modv14.zip` contain a
  `DMstdLib.cs` of their own, without the check. Keep theirs, and add the `Qcheck()` line to its `player::onAdd()`.
- **SSVote:** that function is in `SSVote.cs`, not in its `DMstdLib.cs`: see
  [VOTING.md](VOTING.md).
- **InstantAI** (`iai.cs`) replaces `player::onAdd()` after every map load, without the check: while it is on, QBan
  checks nobody. See [INSTANT_AI.md](INSTANT_AI.md).
- **BoP maps** bring their own `player::onAdd()`, without the check. Add the `Qcheck()` line in `BoPstdlib.cs`.
- **BoP maps also replace the remote command `ban`** until the server restarts. Theirs takes no password
  argument: it bans the admin's current target.
- **`MapVote.cs` as the first map** after a server start: players who join during it are not checked. To close the gap,
  add the readme's one-line `player::onAdd()` to `MapVote.cs`.

<details>
<summary>Evidence and details</summary>

All read in the code [C], unless another tag is given.

- **A name that breaks the file.** `Q_save()` writes the name as it is, between quotes. When the file is next read, that
  line can be a syntax error, which loses it and all entries below it; the next save then writes the shortened list.
  Text after a quote in the name could also run as script, because the list is read with `exec()`.
- **Empty password.** It is `Q_auth()` that counts every try as a wrong password.
- **`remoteQbanname()`.** Line 161 passes `%admid`, which is never set, instead of `%adm`.
- **`Qautocheck(%sec)`** is a repeating check that the readme does not mention and nothing calls. It looks only at the
  first player. Line 315 reads `%pid` before line 316 sets it; with those two lines exchanged (line 316 above the `if`)
  it would look at each player once. It also stops at a mission change, when a dedicated server cancels all scheduled
  calls [S, `stdlib.cs`].
- **A game hosted from the menu.** The replaced libraries are used in every game you host. There `Qcheck()` is an
  unknown command, which returns `False` [E], so `player::onAdd()` stops at its first line.
- **SSVote.** Its `DMstdLib.cs` loads `SSVote.cs`.
- **MapVote.** `MapVote.cs` 0.5, by the same author, says that it "is compatible with QBan", but it has no
  `player::onAdd()` and loads no library that has one. When it is not the first map, it keeps the function of the map
  before it.
- **BoP.** The library has a `remoteBan()` too. `BoPstdlib.cs` is loaded by its maps, after `qban.cs`, so its function
  replaces QBan's.

</details>

## Credits and sources

QBan was written, tested and documented by [OF] Pincushion, who allows sharing: "Feel free to share QBan with anyone who
wants it." The readme thanks:

- **Orogogus** for the `export()`/`fileWrite()` method, and for `remoteEval()`, "rescued from obscurity"
- **Dull** for `strAlignR`, and for the PlayerAdmin package as an example
- **Dr. Awkward**, who first revealed `remoteEval()`
- **M.I.B.** for the immunity patch

<details>
<summary>Files read for this page</summary>

- All files of `qban01.zip`.
- `MapVote.cs` 0.5 from `mapvote05.zip`.
- Parts of `BoPstdlib.cs` (`bopmaps.zip`) and `SSVote.cs` (`ssvote.zip`).
- The `DMstdLib.cs` of the three packages named under [When other files are loaded](#when-other-files-are-loaded).
- Stock `DMstdLib.cs`, `CTFstdLib.cs`, `missionStdLib.cs`, `stdlib.cs`, `console.cs`, `datLoad.cs` and `autoexec.cs`.

</details>

## How we know

This page was read in QBan's scripts and readme; it was not checked in a running game. Line numbers are those of
`qban.cs`. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here mostly QBan's own |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of
2021.
