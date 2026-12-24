# SSVote and MapVote

These are two small server tools that let players vote inside the game. They do different jobs:

- **SSVote**, by Orogogus: players vote during a map to end it, to kick a player, or to switch team damage or respawn.
- **MapVote**, by [OF] Pincushion: between two maps, players shoot at a row of Hercs to choose the next map.

With this page you can choose one, install it, change its settings, and see what it replaces in the game.

One version of each is known: SSVote, its script last edited on 4 March 2001, and MapVote 0.5 of 2 May 2001. This page
was read in the files; nothing on it was checked in a running game.

## Before you start

### Which one to take

| | SSVote | MapVote |
|---|---|---|
| Players vote on | ending the map, a kick, team damage, respawn | the next map |
| When | at any time during a map | on a map of its own, for up to 90 seconds |
| How they vote | with four keys | by shooting or scanning a Herc |
| Players install | a key file, if they want to vote | nothing |
| The server needs | a replaced stock file | two new files and a changed map list |
| Made for | maps that load `DMstdLib.cs` | dedicated servers; the author tested deathmatch maps |

- **Only want players to choose the map?** Take MapVote. It replaces no stock file.
- **Want them to end a map or kick somebody?** Take SSVote. First read [its known problems](#known-problems-of-ssvote):
  its respawn vote does not do what it says.
- **Both on one server?** [The two together](#the-two-together) says what to expect.

### How to read this page

You can skip **Evidence and details** on a first read.

**Words used on this page**

| Word | Meaning |
|---|---|
| Herc | the walking war machine you drive |
| dedicated server | a server started on its own, with nobody playing on it |
| server file | the script with a server's settings; its name begins with `Server_` |
| map list | the lines `$MissionCycling::Stage0`, `Stage1` and so on in the server file |
| library | a script that many maps load, such as `DMstdLib.cs` for deathmatch |
| `exec` | the command that loads another script |
| callback | a function that the game calls for you. `player::onAdd()` is called when a player joins |
| global | a variable that starts with `$`. Every script can see it |
| player ID | the number the server gives a player who joins, such as `2050` |
| key map | the file that says what each key does |
| AI | a vehicle driven by the computer |
| stock | as it came with the game |

**On this page**

1. [The files](#the-files)
2. [SSVote: what players do](#ssvote-what-players-do)
3. [SSVote: installing](#ssvote-installing)
4. [SSVote: settings](#ssvote-settings)
5. [SSVote: how it hooks into the game](#ssvote-how-it-hooks-into-the-game)
6. [Known problems of SSVote](#known-problems-of-ssvote)
7. [MapVote: what players do](#mapvote-what-players-do)
8. [MapVote: installing](#mapvote-installing)
9. [MapVote: settings](#mapvote-settings)
10. [MapVote: how it hooks into the game](#mapvote-how-it-hooks-into-the-game)
11. [Known problems of MapVote](#known-problems-of-mapvote)
12. [Together with other tools](#together-with-other-tools)
13. [Techniques worth knowing](#techniques-worth-knowing)
14. [Credits and sources](#credits-and-sources)
15. [How we know](#how-we-know)

## The files

The files are not included with this page.

| File | From | What it is | Where it goes |
|---|---|---|---|
| `SSVote.cs` | `ssvote.zip` | the voting script | server: `multiplayer\` |
| `DMStdLib.cs` | `ssvote.zip` | a changed copy of the stock library | server: `multiplayer\`, over the stock file |
| `votingkeymap.cs` | `ssvote.zip` | a key map with the four voting keys | each voter: `keymaps\` |
| `MapVote.cs` | `mapvote05.zip` | the voting script, with instructions at its top | server: `multiplayer\` |
| `MapVote.mis` | `mapvote05.zip` | the voting map | server: `multiplayer\` |

`ssvote.zip` has no readme, so its places are read from the files. The places for MapVote are the author's.

<details>
<summary>Evidence and details</summary>

To see whether you have the same files, compare their sha256 checksums:

```
0270e775bb332bd693191433e9a916ff9a95c6b46d11d5c88ba96ec15aab5b66  SSVote.cs
7c3deb145d26625156b830d7b0ca2f8dc78b23ef7c479f730aa2de114f664e4a  DMStdLib.cs
326e4627af7caa96c40ed5f3cc9e5fe302cc9deb9128ba10bd73c80a0a3962ac  votingkeymap.cs
c7440433591f91beff15f83620371c87b16720eff544d833331b62254a8689a3  MapVote.cs
b82b27d04fb4ac428a0e1b10fa94bdd765ef83d30c8787c80a3b8dc98c7f8d89  MapVote.mis
```

- The author's page, `Scriptlets.html`, gives "Last modified: 6/10/01" for the voting package. `SSVote.cs` says "Last
  edited: 4/Mar/2001 20:58" [C]. The key map in the zip is dated 6 April 2001.
- `votingkeymap.cs` is the stock key map `Keyboard_Mouse.cs` with four lines added [S, compared].

</details>

## SSVote: what players do

### The keys

| Key | What it does |
|---|---|
| `>` (Shift) | shows the next thing you can vote on |
| `<` (Shift) | shows the one before |
| Ctrl-Y | chooses what is shown, or votes yes |
| Ctrl-N | cancels, or votes no |

### Starting a vote

1. Press `>` until the chat shows the vote you want.
2. Press Ctrl-Y. The vote starts, and everyone sees a chat line with your name. You have already voted yes.
3. For a kick there is one step more. After Ctrl-Y, choose the player with `<` and `>`. Then press Ctrl-Y again.

The others now have 10 seconds to press Ctrl-Y or Ctrl-N. A timer shows the time left. Only one vote runs at a time.

### What can be voted on

| Vote | What happens when it passes |
|---|---|
| end the mission | the map ends after 5 seconds |
| kick a player | the player is put off the server; they are not banned and may come back |
| respawn on or off | the setting is switched, and the map ends after 5 seconds |
| team damage on or off | the setting is switched; the map goes on |

### When a vote passes

**A no takes away a yes.** The script takes the yes votes, subtracts the no votes, and compares the result with a
number that depends on how many players are on the server:

| Players on the server | Yes minus no must be at least |
|---|---|
| 1 | 1 |
| 2 or 3 | 2 |
| 4 or 5 | 3 |
| 6 or 7 | 4 |
| 8 or 9 | 5; one more for every two more players |

Example: with five players, three yes votes pass if nobody votes no. Three yes and two no fail.

- **Everybody counts,** also players who have no voting keys or have not dropped in yet.
- **A player alone on the server** passes every vote at once.
- **A vote passes the moment it has enough.** It does not wait for the 10 seconds.
- **You can change your vote** while it runs: the last key counts.

The author's page describes the rule more simply: half the players, rounded down, plus one must vote yes.

<details>
<summary>Evidence and details</summary>

- The count is `SSVote::TallyVotes()`, lines 357-400: it adds 1 for yes and -1 for no, and needs
  `floor(%playerCount / 2) + 1` [C].
- A vote fails at once when everyone has voted without reaching the number, or when the no votes lead by more than that
  number. The author's page says that "the same number" of no votes is enough [C].
- The menu starts at "end the current mission", whichever of `<` and `>` is pressed first.
- The kick menu begins with the first player of the server's list, who may be yourself.
- A player with no key file can type the same command in their console, if it is enabled:
  `remoteEval(2048, SSVote::VoteYes);`.

</details>

## SSVote: installing

### On the server

1. Make a backup of `multiplayer\DMstdLib.cs`.
2. Have you changed your copy, or has another tool? Then do not replace it: go to
   [Together with other tools](#together-with-other-tools).
3. Copy `SSVote.cs` and `DMStdLib.cs` into `multiplayer\`.
4. Make an empty text file `VotingLog.cs` in `multiplayer\`. The zip has none, and the author says elsewhere that the
   game's `fileWrite()` cannot make a new file.
5. Open `SSVote.cs` and find the function `player::OnAdd()`. Change the text of its `say()` line: it greets each player
   with "Testing a voting script" and an old web address for the key file.
6. Look at [the settings](#ssvote-settings): SSVote switches team damage on.
7. Restart the server.

### On each voter's computer

Players can join without this, but then they have no voting keys.

**With the ready key map:** copy `votingkeymap.cs` into `keymaps\` and choose it in the game's input settings (F11 in
the game). It is for keyboard and mouse.

**With your own key map:** open its file in `keymaps\` and add these four lines at the bottom:

```
bindCommand(keyboard0, make, control, "Y", TO, "remoteEval(2048, SSVote::VoteYes);");
bindCommand(keyboard0, make, control, "N", TO, "remoteEval(2048, SSVote::VoteNo);");
bindCommand(keyboard0, make, shift, "<", TO, "remoteEval(2048, SSVote::PrevVote);");
bindCommand(keyboard0, make, shift, ">", TO, "remoteEval(2048, SSVote::NextVote);");
```

They are from Orogogus's `votingkeymap.cs`.

### Personal data in the log

**`VotingLog.cs` holds the name and IP address of every player kicked by vote.** Take care when you share it. It also
gets a line with date and time for each other vote that passes. Despite its ending it is not a script.

<details>
<summary>Evidence and details</summary>

- The changed library ends with `exec("SSVote.cs");`. So every map that loads `DMstdLib.cs` gets SSVote, also in a game
  you host from the menu [C].
- **The log file.** The author's remark is on `Scriptlets.html`, about the script PlayerLog: "fileWrite() can't create
  new files, although it can append or overwrite existing ones" [C]. In runs `fileWrite()` did make a file
  [R, 1.003r and 1.000]. With the empty file in place you need not care which holds for you.
- The author's page confirms that players "must download a keymap or modify their current ones" [C].
- No stock key map uses Ctrl-Y, Ctrl-N or Shift with `<` or `>` [S].

</details>

## SSVote: settings

All of these are at the top of `SSVote.cs`. Change them there.

| Global | Default | Meaning |
|---|---|---|
| `$SSVote::VoteTimeOutSecs` | 10 | seconds a vote lasts |
| `$server::Respawn` | `"true"` | SSVote's own switch for respawn; keep it `"true"` |
| `$server::TeamDamage` | `"true"` | full damage between team-mates |

**SSVote overrules your server file on team damage.** It sets `$server::TeamDamage` to `"true"` when it is first
loaded. Do you want team damage off at the start? Then change that line in `SSVote.cs`:

```
  $server::TeamDamage = "false";
```

After that, only votes change the two switches, and they keep their value from map to map until the server restarts.

There is no setting that removes one of the four votes, and none that protects a player from a kick.

<details>
<summary>Evidence and details</summary>

- Lines 7 and 9-15 of `SSVote.cs` [C]. The block at line 9 runs once per server start, because it sets
  `$SSVote::settings = 1`. `$SSVote::VoteTimeOutSecs` is set anew at each map, so a value in the server file is lost.
- `$server::TeamDamage` is read by the game from 1.003 on. Its default is on in 1.003 and off in 1.004. "Off" leaves 1
  percent of the damage [E, 1.003 and 1.004]. On 1.000 and 1.002 the vote changes nothing in the game.
- `$server::Respawn` is SSVote's own: no other script in the collection searched for this page uses it [C].

</details>

## SSVote: how it hooks into the game

SSVote defines three callbacks. The library's own versions are commented out or replaced.

| Callback | What SSVote's version does | What is lost |
|---|---|---|
| `player::onAdd()` | sends the greeting about the key file | the stock welcome text; the log line for the join |
| `vehicle::onAdd()` | explains the keys in chat | in deathmatch, putting every player on the red team |
| `vehicle::onDestroyed()` | does what the stock one does, and watches for the end of a round when respawn is off | death messages and log lines in the last 5 seconds before a voted map end |

**A map with callbacks of its own keeps them.** They are loaded after the library and replace SSVote's. The votes to
end the map, to kick and on team damage still work there. Only the hints in chat are missing. The 16 stock
maps that load `DMstdLib.cs` have none of the three.

**A map that does not load `DMstdLib.cs`,** such as a capture-the-flag map, does not load SSVote. Use it on a server
whose whole map list loads `DMstdLib.cs`.

<details>
<summary>Evidence and details</summary>

- `SSVote.cs` lines 27-194; the four remote functions are `remoteSSVote::NextVote()`, `remoteSSVote::PrevVote()`,
  `remoteSSVote::VoteYes()` and `remoteSSVote::VoteNo()`, lines 420-552 [C].
- Against stock `DMstdLib.cs` of 1.004, the supplied library differs only in two functions made into comments and the
  `exec` at the end [S, compared]. The rules text and the scoreboard are the stock ones.
- The lost log line is `player::onAddLog()`, which writes a joining player's name and address to `$missionLogFile` [S].
- Of about 400 different `DM_` and `TDM_` map scripts in the collection that load `DMstdLib.cs` themselves, about 240
  have a `player::onAdd()` of their own, 80 a `vehicle::onAdd()` and 40 a `vehicle::onDestroyed()` [C, counted].
- After a passed vote to end the map, SSVote's `vehicle::onDestroyed()` stops at its first line (line 55) [C].
- In a mixed map list, SSVote's remote functions stay defined on the other maps, and so does its `player::onAdd()` where
  the map has none. A mission change deletes only `vehicle::`, `structure::`, `turret::` and `trigger::` functions [S,
  `stdlib.cs`]. But the state of a vote is cleared only when `SSVote.cs` is loaded again. A vote cut off by the map
  change can then leave "Vote in progress" standing.

</details>

## Known problems of SSVote

All of these were read in the code. The author does not mention them.

**Tell your players not to use the respawn vote.** With respawn off, this happens:

| Game | What the script does |
|---|---|
| team play | ends the map at the first vehicle destroyed; the first player in the server's list gives the winning team |
| deathmatch | ends the map when one player is left who has not been destroyed |
| both | does not stop a destroyed player from coming back |

- **Any player can start a kick vote,** also against an admin who is playing. With three players on the server, two of
  them can put off the third, if the third does not vote no in time.
- **A computer-driven vehicle triggers the key hint for everybody.** On a map with AI, the chat gets that line each time
  an AI vehicle appears.
- **10 seconds are short.** Players in a fight may miss the vote, and those who do not vote count against it.

To mend the AI hint, add one line to `vehicle::OnAdd()` in `SSVote.cs`, below the line that sets `%player`. This is a
suggestion made here, not the author's:

```
  if(%player == 0) return;
```

<details>
<summary>Evidence and details</summary>

- **Coming back.** `vehicle::OnAdd()` refuses a player whose `%player.spawned` is 1 (line 43). `vehicle::OnDestroyed()`
  has set it to 2 by then (line 58), so the player passes, and counts as living again. A player who goes back to the
  vehicle bay has their vehicle reported destroyed too [R, 1.003r and 1.000], so they pass as well.
- **Team play.** The test for the winner (lines 156-190) stands inside the loop that looks for the teams (line 119).
  After the first player of the list only one team has been seen, so that team "wins the round". Nothing asks who is
  still alive.
- **Deathmatch.** Lines 70-105. Players who have not dropped in are not counted. If nobody is left, "No one wins". The
  closing line shows the best player's ID in place of their name (line 93).
- **AI.** For an AI vehicle `playerManager::vehicleIDToPlayerNum()` gives 0 [R, 1.004 and 1.000], and `say(0, ...)`
  speaks to everyone [S].

</details>

## MapVote: what players do

MapVote is a small map that runs between your other maps. On it stands a row of Hercs of the type Prometheus, one for
each map in your list.

1. **Target a Prometheus.** The chat tells you which map it stands for.
2. **Shoot it,** or scan it. Everyone sees `<name> voted for <map>.`
3. **Changed your mind?** Shoot another one. Your last vote counts.
4. **Shoot Frosty,** the snowman on a pillar, to see how often each map has been voted for.

The voting ends when all players on the server have voted, or after 90 seconds. A timer shows the time left. The chat
gives the result, and the winning map starts. After that map, MapVote runs again.

| Case | What happens |
|---|---|
| two or more maps have the most votes | the script picks one of them at random |
| nobody votes | the next map of the list is played |
| you leave your vehicle for the vehicle bay | your vote is gone; vote again |
| you join late | you can vote until the time is up |
| you shoot at another player | their vehicle is repaired at each hit |

<details>
<summary>Evidence and details</summary>

- All from `MapVote.cs` [C]. The clock starts with `onMissionStart()`, when the first player drops in.
- A vote is a value on the player's vehicle, `%er.vi`, set in `MVVote()`. `MVCount()` reads it from the vehicle each
  player has at the end. That is why it goes with the vehicle.
- "All players" includes those who have joined but have no vehicle yet, so one waiting player keeps the vote open until
  the time is up.
- With no votes at all, the map played is the one after the last winner in the list. At the first vote after a server
  start it is the second map of the list.
- The statistics are shown to one player at most every 15 seconds. Hitting any building shows them; the map has only
  Frosty and the pillar.

</details>

## MapVote: installing

This is for a dedicated server. The steps are the author's, from the top of `MapVote.cs`.

1. Copy `MapVote.cs` and `MapVote.mis` into `multiplayer\`.
2. Make a copy of your server file, for example `Server_CTF_MapVote.cs`, and open the copy.
3. Find the map list. Copy its first line to the end of the list, and give it the next free number.
4. Change the map name of `Stage0` to `MapVote`.
5. See that the server starts with `Stage0`:

   ```
   $server::Mission = $MissionCycling::Stage0;
   ```

6. Start the server with the new file. Its console should list the maps and their number.

The author's example of a finished list:

```
$MissionCycling::Stage0 = "MapVote";
$MissionCycling::Stage1 = "CTF_Circular_Logic";
$MissionCycling::Stage2 = "CTF_Balance_of_Power";
$MissionCycling::Stage3 = "CTF_City_on_the_Edge";
$MissionCycling::Stage4 = "CTF_Winter_Wasteland";
```

- **Leave no gap in the numbers,** and use 50 maps at most.
- **Keep to one game type.** The author warns that mixing them "probably won't work".
- **To change the list,** edit the server file and restart the server. The script reads the list once.
- **Players need no files.** The voting map stands on the terrain of the stock map `Starsiege_Football`. Your other maps
  may need files; see "When a player cannot join" in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).
- **Tell players** by adding "MapVote" to the server's name, as the author suggests.

<details>
<summary>Evidence and details</summary>

- `MVLoad()` copies `Stage1` to `Stage50` into its own list and empties them (lines 70-139). With a gap in the numbers,
  a map at the end gets no Prometheus, because the script counts the maps and then takes that many from the start [C].
- The terrain is named in `MapVote.mis`: `Starsiege_Football.ted.vol` and `Temperate.Sim.vol`. The map has filled drop
  point groups for all four teams and for deathmatch [C, `MapVote.mis`].
- Why the result works: `MVEnd()` writes the winner into `Stage1` and ends the map. The game then loads `Stage1`, and
  after it `Stage0`, which is MapVote.

</details>

## MapVote: settings

| Global | Default | Where to set it | Meaning |
|---|---|---|---|
| `$MVTime` | 90 | `MapVote.cs`, line 56 | seconds the vote lasts |
| `$MVVHFile` | `"MapVoteVH.cs"` | server file, or `MapVote.cs` | the file for the voting history |

- **To keep no history,** turn the `$MVVHFile` line in `MapVote.cs` into a comment by putting `//` in front.
- **To start the history anew,** stop the server and delete `MapVoteVH.cs` in the game folder.
- **The history holds no personal data:** only map names, counts, the number of votes held and a start date.
- **The text players read** in the game information is `$MVAboutTheGame`. It names an old web page; change it if you
  like.

## MapVote: how it hooks into the game

MapVote is an ordinary map script. It loads no library and replaces no stock file.

| Callback | What it does on the voting map |
|---|---|
| `onMissionLoad()` | reads the map list and the history, starts the music |
| `onMissionStart()` | builds the row of Hercs and starts the clock |
| `vehicle::onAdd()` | explains the vote and shows the timer |
| `vehicle::onTargeted()` | names the map |
| `vehicle::onAttacked()` | repairs the vehicle and counts the vote |
| `vehicle::onScan()` | counts the vote |
| `structure::onAttacked()` | shows the statistics |

**None of this reaches your other maps.** The game drops or redefines these callbacks when the next map loads.

**There is no `player::onAdd()` in it.** Tools that check joining players there need care: see
[Together with other tools](#together-with-other-tools).

<details>
<summary>Evidence and details</summary>

- `loadMission()` in stock `stdlib.cs` deletes all `vehicle::` and `structure::` functions. It then loads
  `missionStdLib.cs`, which defines `onMissionLoad()` and `onMissionStart()` again [S].
- The script has no scoreboard of its own (`initScoreBoard()`), so the one of the map before stays in effect [C].

</details>

## Known problems of MapVote

Stated by the author:

- **It does not work with Overrun's library** `OVStdlib` 3.5. The reason is not given.
- **Capture the flag and team deathmatch "probably" work.** Only deathmatch maps were tested.

Read in the code:

- **If everybody leaves during the vote, the map list can stop.** The script asks for a map called `MapVote.cs`. The
  game adds `.cs` once more and looks for `MapVote.cs.cs`, which does not exist. A map that is not found stops the whole
  map list until you restart the server.

To mend this, change one line near the end of `MVCount()`. This is a suggestion made here, not the
author's. The name is then written as in your map list:

```
	if ((%mi < 0) || (%mi >= $MVNMap)) return "MapVote";
```

<details>
<summary>Evidence and details</summary>

- Line 241 of `MapVote.cs`. `MVEnd()` puts the returned name into `$MissionCycling::Stage1` [C]. Stock `loadMission()`
  adds `.cs` and `.mis` to the name it is given [S]. This case itself was not seen in a run.
- With no player left, `MVCheck()` finds 0 votes for 0 players and ends the vote at its next check, a second later [C].
- A stage that names a missing map stops the list; the server stays up with no map [R, 1.004 and 1.000].
- The same line answers when your list has only one map and nobody votes in the first vote [C].

</details>

## Together with other tools

### A `DMstdLib.cs` that is already changed

QBan, Rock's Server Admin Package and others also change `DMstdLib.cs`. Only one copy can be in the folder, so keep
yours and add SSVote by hand. Put this line at the very end:

```
exec("SSVote.cs");
```

SSVote's three callbacks then replace those loaded before it. If another tool puts its work into the same callbacks,
that work is lost.

### QBan

[QBan](QBAN.md) checks players in `player::onAdd()`.

- **With SSVote:** the function that counts is the one in `SSVote.cs`. Put QBan's check there as the first line, above
  `%player.SSVote::Selection = 0;`:

  ```
  function player::OnAdd(%player)
  {
    if(!Qcheck(%player)) return;
  ```

- **With MapVote:** the author says the two are compatible. But players who join while MapVote is the first map after a
  start are not checked. QBan's page has the one line that closes the gap.

### InstantAI

[InstantAI](INSTANT_AI.md) is loaded after each map and replaces some callbacks.

- **With SSVote:** all three callbacks of SSVote are replaced. The keys and the votes still work, except that a respawn
  vote only ends the map.
- **With MapVote:** InstantAI adds no AI to the voting map. But it replaces `vehicle::onAdd()` and `vehicle::onScan()`:
  the instructions, the timer and the vote by scan are gone. Shooting still votes.

### The two together

They share no function that would stop either one, and they can stand on one server. This was read in the code only.

- **On your deathmatch maps** SSVote works as usual. When players vote to end the map, MapVote comes next.
- **On the voting map** SSVote's keys still answer, if a map with SSVote was played before. Ask players not to end the
  map with them: MapVote has not chosen a winner yet, so the map before is played again.

<details>
<summary>Evidence and details</summary>

- **Ending the voting map early.** `$MissionCycling::Stage1` still holds the last winner then. Before the first vote of
  a server start it is empty [C]. An empty stage marks the end of a map list, and the list then starts again at `Stage0`
  [R, 1.004 and 1.000, with two maps]. So MapVote should run again; with one map alone this was not seen in a run.

</details>

## Techniques worth knowing

This section is for people who write scripts.

### A menu with two keys

A key can only send a fixed command. SSVote makes a menu of it by keeping each player's place in a dot-operator variable
(a value kept on the player ID). From `SSVote.cs`, by Orogogus:

```
  else if(%player.SSvote::Selection == 4) %player.SSvote::Selection = 1;
  else %player.SSvote::Selection++;
```

Each press moves that player on by one, and `SSVote::echoVote(%player)` tells only them where they are.

### A number that makes an old `schedule()` harmless

You cannot take back one single `schedule()` (a library can stand in for it: [`EVENTSTDLIB.md`](EVENTSTDLIB.md)). SSVote gives each vote a
number and passes it along. From `SSVote.cs`:

```
  %temp = $SSVote::VoteStamp;
  schedule("SSVote::VoteTimeOut(" @ %temp @ ");", $SSVote::VoteTimeOutSecs);
```

When a vote ends, the number goes up by one. The time-out of the old vote then finds a different number and does nothing:

```
  if(%votestamp != $SSVote::Votestamp) return;
```

### Choosing the next map from a script

The game reads the map list when a map ends. So a script can write the next map into it first. From `MapVote.cs`, by
[OF] Pincushion:

```
function MVEnd(%map) {
	$MissionCycling::Stage1 = %map;
	$server::Mission = $MissionCycling::Stage1;
	missionEndConditionMet();
}
```

This works because the running map, MapVote, is `Stage0`. The game then takes the stage after it.

### A Herc as a button

MapVote makes a Herc for each map and writes the map's number on it, `%id.mi = %i+1;`. When something hits or scans a
vehicle, the callback looks for that number:

```
function MVVote(%ee,%er) {
	if (%ee.mi == 0) return;
```

A vehicle that never got a number, such as a player's, is no button. Players need no key file and no download for this.

## Credits and sources

- **SSVote:** Orogogus, who describes it as "modeled after Tribes". The author's page allows free use: "Unless otherwise
  stated, people are free to take these scripts and do what they want with them, with or without permission."
- **MapVote:** [OF] Pincushion. The script thanks Orogogus "for the original concept and implementation of interactively
  selectable maps", and DINGO and DRATSAB for testing. The idea for its flashing effect is credited to Raven [M.I.B].

<details>
<summary>Files read for this page</summary>

- All files of `ssvote.zip` and `mapvote05.zip`.
- `Scriptlets.html`, Orogogus's page (last updated 6/23/01), and [OF] Pincushion's page of maps and tools.
- `iai.cs` (`iai10.zip`); for QBan, [its page here](QBAN.md).
- Stock `DMstdLib.cs`, `multiplayerStdLib.cs`, `missionStdLib.cs`, `stdlib.cs` and `Keyboard_Mouse.cs`.

</details>

## How we know

This page was read in the two tools' scripts and pages. Line numbers are those of `SSVote.cs` and `MapVote.cs`. The tags
in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or page; here mostly the tools' own |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md) and [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md). 1.003r is the
community's 1.003 build of 2021.
