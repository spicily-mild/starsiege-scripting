# Player Admin

Player Admin lets trusted players run a Starsiege server from inside the game. It was made by `][)ull`; the readme is
dated 7/11/00. With a password, a player can kick, ban or kill another player, send them a message, or look up their
IP address.

It is a small tool: one script for the server and a file of three keys for the admin. It is not a game mode and has no
maps.

**To put it to use:** choose a password, add one line to your server file, and give the password to your helpers. The
steps are in [Installing and running](#installing-and-running).

**Before you use it,** read [The password and its dangers](#the-password-and-its-dangers). The script writes the
password into its log, and nothing stops a stranger from guessing.

One version is known. This page was read in the files; it was not checked in a running game.

## Before you start

- The server and each admin install a script; other players do not.
- The readme describes a server started with a `Server_*.cs` file. It says nothing of a game hosted from the menu.
- A ban cannot be taken back from inside the game. The readme warns: "there's no unban".

**Words used on this page**

| Word | Meaning |
|---|---|
| admin | here: anyone who knows the password |
| server file | the script with a server's settings; its name begins with `Server_` |
| console | where you type commands, on the server or in a player's game |
| key map | the file that says what each key does |
| kick, ban | put a player off the server; a ban keeps them out for a time |
| IP address | the number of a player's internet connection |
| player ID | the number the server gives a player who joins, such as `2050` |
| AI | a vehicle driven by the computer |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| callback | a function that the game calls for you |
| remote function | a function on the server that a player's game can call |
| stock | came with the game |

**On this page**

1. [What it does](#what-it-does)
2. [The files](#the-files)
3. [Installing and running](#installing-and-running)
4. [Commands and keys](#commands-and-keys)
5. [Settings](#settings)
6. [The password and its dangers](#the-password-and-its-dangers)
7. [Together with other admin tools](#together-with-other-admin-tools)
8. [How it hooks into the game](#how-it-hooks-into-the-game)
9. [Techniques worth knowing](#techniques-worth-knowing)
10. [Known problems](#known-problems)
11. [Credits and sources](#credits-and-sources)
12. [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

An admin sends the server a command together with the password. The server then does three things:

1. It writes the attempt to the file `AdminLog.txt`.
2. It checks the password. If it is wrong, the sender gets a chat line that says so, and nothing else happens.
3. If it is right, it carries out the command.

There are five commands: `kick`, `kill`, `ban`, `message` and `get IP`.

- **There is no login.** The password goes with every command.
- **There are no ranks.** Everyone who has the password can use all five commands, on every player.
- **There is no list of banned players.** A ban lasts for the minutes you give, and a restart of the server ends it.

The readme says what it is for: "you can allow friends or squadmates the ability to kick undesirable persons intruding
upon your private property (your server PC)".

<details>
<summary>Evidence and details</summary>

- All of it is the function `remoteAdmin()` in `PlayerAdmin.cs`, lines 34-93 [C].
- `kick()` and `ban()` are the game's own commands. The end of a ban at a restart is from the readme of another tool,
  QBan [C].
- In 1.004 `ban()` keeps the address together with the port [E, 1.004, not run]. A banned player who comes back from
  another port may therefore get in earlier.

</details>

## The files

The files are not included with this page. They come in `playeradmin.zip`.

| File | What it is | Where the readme puts it |
|---|---|---|
| `PlayerAdmin.cs` | the server's script | `Multiplayer` folder of the server |
| `_PlayerAdmin.cs` | three keys for an admin | `Keymaps` folder of the admin |
| `autoexec.cs` | the game's start-up script, with the console switched on | `Scripts` folder, only if you have none |
| `PlayerAdminReadMe.txt` | the readme | anywhere |

Mind the two similar names: the one that begins with `_` is for the admin's machine.

<details>
<summary>Evidence and details</summary>

To see whether you have the same files, compare their sha256 checksums:

```
cc14fafc69ee73770059a2d1a0fb6628bcd8f68e85888712eca9b3d122740830  PlayerAdmin.cs
13bbff9767a0722586352b8c93ae8a5a00818143af8eab85491eceb986451ffe  _PlayerAdmin.cs
afa458c2e9646be8d889d00b519f7c8a749ab826a08577f36b90fe607ce04b6a  autoexec.cs
f125c3f13f87ee2bb59d9628b82a9859e3ddd3a0cdcf1f225a3dbc56d2c05dd8  PlayerAdminReadMe.txt
```

- The files have no version number. In the zip `PlayerAdmin.cs` and `_PlayerAdmin.cs` are dated 11 July 2000,
  `autoexec.cs` 31 March 2000 and the readme 23 February 2001.
- The `autoexec.cs` is that of version 1.004 with one line changed: `if ($me::enableMissionEditor)` is made a comment,
  so `Console::enable(true);` always runs [S, compared].

</details>

## Installing and running

### On the server

1. Put `PlayerAdmin.cs` in the `Multiplayer` folder.
2. Open it in a text editor such as Notepad. Change the password near the top and keep the quotation marks:

   ```
   $AdminPW = "password"; // **Change this to your personal password!**
   ```

3. Open your server file. Add this line at the top:

   ```
   exec("PlayerAdmin.cs");
   ```

4. Start the server.
5. Give the password to the players you trust.

**Never open the server with the password from the zip.** Everybody who has the zip knows it. How to choose a good
one: [The password and its dangers](#the-password-and-its-dangers).

### On an admin's machine: the keys

1. Put `_PlayerAdmin.cs` in the `Keymaps` folder.
2. Open it in a text editor. Write the server's password in place of `password`, in **all three** lines. Keep the `\"`
   on both sides of it.
3. Find out which key map you use: press F11 in the game.
4. Open that key map's file and add this line at the bottom:

   ```
   exec("_PlayerAdmin.cs");
   ```

### On an admin's machine: the console

The console gives you all five commands. The keys give only three.

1. Do you have an `autoexec.cs` in your `Scripts` folder? If not, copy the one from the zip there.
2. If you have one, open it and find these lines:

   ```
   if ($me::enableMissionEditor)
      Console::enable(true);
   ```

3. Put `//` in front of the `if`, and nothing else. The readme prints `file://if` at this place. The zip's own
   `autoexec.cs` has `//if`, which is right.
4. Restart the game. In play, the `~` key opens and closes the console.

### Personal data

**`AdminLog.txt` holds names, IP addresses and the password.** Do not share it as it is.

- Each attempt writes the sender's name, IP address and the password they typed.
- If the target was given as a player ID, their name and IP address are in the line too.
- `get IP` shows a player's address to the admin in chat.

<details>
<summary>Evidence and details</summary>

- The steps are from `PlayerAdminReadMe.txt` [C]. The warning about `file://` comes from comparing the readme with the
  shipped `autoexec.cs`.
- If your `autoexec.cs` has no such `if` line (that of version 1.000 has none), add `Console::enable(true);` on a line
  of its own.
- The log line is put together in `AdminLog()`, lines 7-31. The file name has no folder, so look for it in the game
  folder first; the readme does not say where it is. The line has no date or time.

</details>

## Commands and keys

### The three keys

First target the player's vehicle. Then press the key and let it go: the command is sent on release.

| Key | What it does | As shipped |
|---|---|---|
| Ctrl-Shift-K | kicks your target | message: "Don't call us, we'll call you." |
| Ctrl-Shift-B | bans your target | 60 minutes, message: `Yes, I did say "GO AWAY!"` |
| Ctrl-Shift-I | shows your target's IP address | in your chat |

**Look at your target twice before you press.** The keys do not ask you to confirm.

### Typing a command

1. Open the console with `~`.
2. Type `playerlist();` and press Enter. It lists the players with their player IDs.
3. Type the command. The readme gives the form:

   ```
   remoteEval(2048, Admin, "password", "command", "to whom", "reason", "how long");
   ```

`remoteEval()` asks another computer to run a function, and `2048` is the server. To ban player `2050` for 30 minutes
with the password `shh`, for example:

```
remoteEval(2048, Admin, "shh", "ban", "2050", "Please stop.", "30");
```

| Command | Reason | How long | What the script does |
|---|---|---|---|
| `kick` | optional | not used | puts the player off the server with your reason; they may come back at once |
| `ban` | needed | needed, in minutes | puts the player off with your reason and keeps them out for that time |
| `kill` | optional | not used | shows the reason in a message box and destroys the player's vehicle |
| `message` | needed: it is the text | not used | shows a message box |
| `get IP` | not used | not used | shows you the player's IP address in chat |

- **Capitals matter** in everything between quotation marks. `"Kick"` is not a command.
- **To whom** is a player ID, or `"My Target"` for the player you are targeting.
- **`"0"` means everyone, and is meant for `message` only.** With `kill`, `"0"` destroys nothing, but everyone gets the
  box with your reason.
- **Keep a message short:** 254 characters at most. The game may cut a longer one.
- **After `kill` and `message` you get no answer,** even when they were carried out.

<details>
<summary>Evidence and details</summary>

- Keys: `_PlayerAdmin.cs`, three `bindCommand()` lines; `break` is the release of a key [C].
- Commands: `PlayerAdmin.cs` lines 52-92, and the readme [C]. The ban example is made up for this page.
- `"My Target"` is not in the readme's list for typed commands, but the script takes it from any sender (lines 46-51).
- Without a reason, `kick` sends "You have been kicked as a warning" and `kill` sends "You have been killed as a
  warning."
- `kill` is `healObject(%curvehicle, -1000000);`. A vehicle destroyed by a script counts for whoever hit it last. If
  nothing had hit it, it counts as its own destroyer [R, 1.000; not run with `healObject()` after a player's hit].
- The limit of 254 characters is the message box's own [R, 1.000 server, 1.003r client].
- An unknown command, sent with the right password, gets two chat lines that list the commands and the form.

</details>

## Settings

There is one setting.

| Global | Default | Where | Meaning |
|---|---|---|---|
| `$AdminPW` | `"password"` | `PlayerAdmin.cs`, line 5 | the password for all commands |

The key file has no setting of its own, but you can edit its three lines. This is the kick line as shipped:

```
bindCommand(keyboard0, break, control, shift, "k", TO, "RemoteEval(2048, Admin, \"password\", \"kick\", \"My Target\", \"Don't call us, we'll call you.\");");
```

- To use another key, change `"k"`.
- To send another text, change the last one. Leave the `\"` around it.
- In the ban line, the `60` is the number of minutes.

## The password and its dangers

The password is the only protection. Any player on the server can send the command; the script asks for nothing else.

### Someone who does not have it can

- try as many passwords as they like
- fill `AdminLog.txt`: every attempt adds a line with whatever text they sent. The script sets no limit

### Someone who has the password can

- kick, ban or kill any player, other admins included
- read the IP address of every player
- put message boxes on everyone's screen, again and again

They cannot change your settings, change the map or run other scripts through it. The script knows only the five
commands.

### How the password can get out

- **By guessing.** Wrong tries are not counted, and nobody is put off the server for them.
- **From `AdminLog.txt`.** Every use writes the password there, the right one too.
- **From an admin's key file.** It stands there in plain text, three times. An admin who shares their key maps shares
  it.

### What to do

1. Choose a long password with letters in it. **Do not use a number:** the script then accepts more than one spelling.
2. **Never leave it empty** (`""`). Then anyone who sends no password gets in.
3. Do not use a password that you use anywhere else.
4. Look through `AdminLog.txt` now and then for passwords that are not yours. The log does not mark them as wrong.
5. If an admin leaves or the password gets out, change it in `PlayerAdmin.cs` and restart the server. Everyone else
   needs the new one: you cannot lock out one person alone.

<details>
<summary>Evidence and details</summary>

- The check is one line, 39: `if(%password != $AdminPW)` [C].
- **Any player can call it.** `remoteEval(2048, Admin, ...)` runs `remoteAdmin()` on the server [R, 1.003r and 1.000].
  The game does not filter who calls which function [E].
- **Empty password.** A value that is not given is empty, and empty is equal to `""` [R, 1.000, 1.003r and 1.004].
- **A number.** Two texts that both look like numbers are compared as numbers: `"05"` equals `"5"` [R, 1.004,
  1.003r and 1.000]. The word `True` may match a number too, since the game compares that word as on or off [E]; this
  was not run with two variables. Texts with letters are compared exactly, capitals included.
- **The server's console** shows each attempt as well (lines 42 and 45). It prints the password only when it was
  wrong.

</details>

## Together with other admin tools

**No clash of names was found.** No other script read for this page has a remote function `remoteAdmin()`, a function
`AdminLog()` or a global `$AdminPW`.
Each of these can be loaded beside Player Admin:

| Tool | Its remote functions | Its password |
|---|---|---|
| Rock's Server Admin Package | `remoteRocksRemote()` | `$AdminPassword` |
| QBan | `remoteQban()`, `remoteBan()` and others | `$Qpassword` |
| {GotLag?}'s GUI Server Admin | `remoteexec()`, typed into `autoexec.cs` | `$ADMIN_PASSWORD` |
| the BoP map pack | `remoteLogin()`, `remoteKick()`, `remoteBan()` | its own login |

**But the tools do not know of each other:**

- Each has its own password. Do not use the same one: Player Admin writes it into its log.
- A `ban` from Player Admin does not go on the ban list of QBan or of Rock's package. To keep someone out for good,
  use one of those: [QBAN.md](QBAN.md), [ROCKS_SERVER_ADMIN.md](ROCKS_SERVER_ADMIN.md).
- Rock's keys use Alt, so they do not meet these three keys.

**Two other key maps use some of the same keys.** If you use one of them, change the key in one of the two files.

- `D3_Keymap.cs` (Dolphin III, the copy in `Dolphin III - Beta 1.rar`): Ctrl-Shift-I
- `FireStorm_Keymap.cs` (FireStorm): Ctrl-Shift-I and Ctrl-Shift-B

<details>
<summary>Evidence and details</summary>

- Searched: all scripts of the collection this page was written from, for the names and for keys with Ctrl and Shift
  [C]. No stock key map has Ctrl-Shift with K, B or I [S].
- `remoteAdminLogin()` in `duelStdLib.cs` (`:e: Drake`) and `remoteAdminChat()` in {GotLag?}'s `ServerAdmin.cs` only
  look similar. The whole name counts.
- QBan and the BoP library both define `remoteBan()`. That is a clash between those two, not with Player Admin.

</details>

## How it hooks into the game

It does not change how the game or a map works. It redefines no callback and no stock function, so maps, scoreboards,
logs and death messages stay as they are. It needs no line in a map.

It adds two functions and one global to the server:

| Name | What it is |
|---|---|
| `remoteAdmin(%player, %password, %what, %who, %reason, %howlong)` | the remote function that does the work |
| `AdminLog(...)`, with the same six values | writes the line in `AdminLog.txt` |
| `$AdminPW` | the password |

A map or tool of yours must not use these names. `%player` is the sender's player ID. The server fills it in, so a
sender cannot pretend to be someone else.

## Techniques worth knowing

This section is for people who write scripts.

### A function that players can call

A server function whose name begins with `remote` can be called from a player's game. The call leaves out `remote`:

```
remoteEval(2048, Admin, "password", "kick", "My Target");      // the player's game
function remoteAdmin(%player, %password, %what, %who, %reason, %howlong)      // PlayerAdmin.cs
```

The server puts the sender's player ID in front of the values. Any player can make such a call, so the function must
check who may use it, before it does anything.

### From "my target" to a player

The server knows what each vehicle is targeting. `PlayerAdmin.cs` goes from the admin to their vehicle, to its target,
to the player in it:

```
  %vehicle=PlayerManager::PlayerNumToVehicleId(%player);
  %target=getTargetId(%vehicle);
  %who=PlayerManager::VehicleIdToPlayerNum(%target);
```

The last value is 0 if the target is not a player's vehicle. Test for that in your own script; this one does not.

### Quotation marks inside a key command

`bindCommand()` takes the whole command as one text. A quotation mark inside it is written `\"`. A quotation mark
inside a text inside the command is written `\\\"`, as in the ban line of `_PlayerAdmin.cs`:

```
\"Yes, I did say \\\"GO AWAY!\\\"\"
```

## Known problems

The first is stated by the author. The others were read in the code.

- **No unban.** Only the end of the time or a restart of the server lets a banned player back in.
- **The log does not say who was hit by a key.** The script notes the name before it looks up your target. So the log
  line, and the chat answer after a kick or ban, do not name the player. With a typed player ID they do.
- **No target is not noticed.** If you target nothing, or an AI, the script goes on with player `0`.
  - `message` and `kill` to `"My Target"` then show their message box to **everyone**. `kill` destroys nothing.
  - What `kick` and `ban` do with `0` is not known. The chat says `KICKED` or `BANNED` in any case.
- **`kill` needs a vehicle.** A player without one gets the message box, and nothing is destroyed.

### A repair you can make

This is a suggestion made for this page. It is not part of the mod, and it was not run. Keep a copy of the old file.

1. In `PlayerAdmin.cs`, delete the block that begins with `if(%who == "My Target")`, up to its `}` (lines 46-51).
2. Put this in its place higher up, directly below the `{` of `remoteAdmin()`:

   ```
   if(%who == "My Target")
   {
     %vehicle=PlayerManager::PlayerNumToVehicleId(%player);
     %target=getTargetId(%vehicle);
     %who=PlayerManager::VehicleIdToPlayerNum(%target);
     if(!%who) { say(%player, 0, "Admin: you are not targeting a player."); return; }
   }
   ```

3. To keep the password out of the log, replace line 13, which begins with `%write =`, with this:

   ```
   %write = %name@" ("@%ip@") attempted to "@%what@" "@%whoName@" ("@%whoip@")";
   ```

With step 3 the log no longer shows which attempts had a wrong password. The server's console still does.

<details>
<summary>Evidence and details</summary>

- The name is read at line 37, and in `AdminLog()` at line 10; the target is looked up only at lines 46-51 [C]. At
  that point `%who` is still the text `My Target`. What `getName()` gives for that text is not known.
- `vehicleIdToPlayerNum()` gives 0 for everything but a player's vehicle, and `playerNumToVehicleId()` is empty for a
  player who is still waiting to enter the game and for anything that is not a player ID [R, 1.004 and 1.000].
- `messageBox(0, ...)` goes to everyone; the readme uses it so for `message`. `kill` sends its box the same way, at
  line 63.
- An attempt with no target is stopped by the repair before it is logged or its password is checked. It does nothing.

</details>

## Credits and sources

Player Admin and its readme are by `][)ull`; the script's head signs `][)ull WR`. `][)ull` also made
[Harvester](HARVESTER.md). The readme of QBan calls the package "a great example" of the use of `remoteEval()`.

<details>
<summary>Files read for this page</summary>

- All four files of `playeradmin.zip`.
- For the comparison: stock `autoexec.cs`; `ServerAdmin.cs` by {GotLag?} (`GLpack.zip`); the remote functions of
  `qban.cs` ([OF] Pincushion), `RocksServerAdmin.cs` (Rock), `BoPstdlib.cs` (~BoP~Crow) and `duelStdLib.cs` (`:e:
  Drake`).

</details>

## How we know

This page was read in the mod's scripts and readme; it was not checked in a running game. Line numbers are those of
`PlayerAdmin.cs`. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here mostly the mod's own |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
