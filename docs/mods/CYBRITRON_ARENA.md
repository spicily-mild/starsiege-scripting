# CybriTron Arena, Earth Arena and Starsiege Assault

CybriTron Arena is a set of multiplayer maps for Starsiege by `Nightfall[oAo]`. Players start in a lobby. A portal
takes them into an arena, where each fights computer-driven vehicles, one after another. Others can watch. Earth Arena
is the map of the set made for JeneTrix, on `:e: Drake`'s arena map.

An older map of the same kind is **Starsiege Assault** by Orogogus (1999), a game of its own:
[see below](#starsiege-assault).

**With this page you can** run these maps, change their settings, mend their faults, and make an arena map of your own.
All of it was read in the scripts and map files. **It was not checked in a running game.**

## Before you start

- **The mods' files are not included.** "The files" says which downloads hold them.
- **Mend two faults before you put the CybriTron maps in a rotation,** and one of them in Starsiege Assault too: see
  [Known problems](#known-problems).
- For duels between players from a lobby, by Orogogus, see [STARSIEGE_ARENA.md](STARSIEGE_ARENA.md).

**Words used on this page**

| Word | Meaning |
|---|---|
| map | the `.mis` holds the objects, the `.cs` is the script |
| AI, CybriTron | a vehicle driven by the computer; these maps call theirs CybriTrons |
| slot | one place for a fighter. A map with 3 slots takes 3 fighters |
| `exec`; global | the command that loads another script; a variable with `$`, which outlives the map |
| trigger | an area that tells the script when a vehicle enters it |
| script class | a word on an object in the mission editor. It decides which function answers for it |
| callback | a function that the game calls, such as `vehicle::onDestroyed()` |
| player ID, vehicle ID | the numbers of a player and of their vehicle in a script |

**On this page**

[What it does](#what-it-does) · [Starsiege Assault](#starsiege-assault) · [The files](#the-files) ·
[Installing and running](#installing-and-running) · [Making a map for it](#making-a-map-for-it) · [Settings](#settings) ·
[How it hooks into the game](#how-it-hooks-into-the-game) · [Techniques worth knowing](#techniques-worth-knowing) ·
[Known problems](#known-problems) · [Credits and sources](#credits-and-sources) · [How we know](#how-we-know)

## What it does

A turn in one of the four `AI_CybriTron` maps goes like this:

1. You start in the lobby on the Yellow team. Yellow is nobody's enemy.
2. You drive into the arena's portal. If a slot is free, you are moved into the arena and become Purple.
3. A random CybriTron on the Red team is made for you.
4. When it is destroyed, the one who destroyed it gets repairs, and the next CybriTron comes.
5. When you are destroyed, your turn ends. Your score is announced if it reaches the best ten.
6. A player who reaches the map's number of kills ends the map for everybody, with a show.

**The team colour is the role:** Yellow watches, Purple fights, Red is the AI. All fighters of a map share one arena,
and each has one CybriTron at a time.

### The four maps

| | Earth Arena | Mars | Venus | Blue World |
|---|---|---|---|---|
| Fighters at once | 5 | 3 | 2 | 2 |
| Kills that end the map | 10 | 20 | 20 | 30 |
| Different vehicles to meet | 25 | 21 | 16 | 42 |
| Repairs for a kill | kills 1 to 5, growing | every kill | every kill | every kill |
| Ammunition for a kill | no; an orb appears each minute | yes | yes | yes |
| The show lasts about | 1 minute | 2 minutes | 2 minutes | 1½ minutes |

### What happens to a player

| Case | Result |
|---|---|
| joins late | starts in the lobby and may enter whenever a slot is free |
| finds all slots taken | gets a message; Venus and Blue World also move them away from the portal |
| is destroyed, leaves, or goes to the vehicle lab | the turn ends, the CybriTron is removed, the slot is free |
| presses Esc and stays in the wait room | the vehicle stays in the arena and **keeps the slot** |

<details>
<summary>Evidence and details</summary>

- All from the four main scripts [C]. The slots are `$arenas`, set in `onMissionStart()`.
- The vehicle comes from `cloneVehicle()` in `setMoles()`; on Mars and Venus the function is `CloneCybriTrons()`.
- Earth Arena heals 500, 1000, 3500, 5000 and 99999 for the first five kills, then nothing. The other maps call
  `healObject(%destroyer, 50000)` six times and `reloadObject(%destroyer, 1000)`.
- A kill counts for the fighter whose CybriTron it was, whoever fired. The repairs go to the vehicle that destroyed it.
- At a leave the game calls `player::onRemove()`, then `vehicle::onDestroyed()` [R, 1.003r and 1.000]. The second one
  removes the CybriTron and enters the score. In `player::onRemove()` the line that should delete the CybriTron names
  no object: `deleteobject(" @ %player.AI[%i] @ ");`.
- Going to the vehicle lab destroys the old vehicle [E, 1.004; S]. Esc alone destroys nothing [R, 1.000 server].

</details>

### Spectators and lists

- **Spectators lose their weapons** on the way to the stands. They get them back when they enter the arena (Earth Arena)
  or leave the stands (the other three).
- **On Venus a player can order extra AI** by scanning three flames: a red or a blue enemy, or a purple helper. Scan the
  helper, and it guards you. The extra enemies do not count as kills, but destroying one repairs you.
- **Each map keeps the ten best turns,** with name, vehicle and kills. Two objects near the lobby show the list and your
  own best since the map was loaded.
- The game's own scoreboard counts 1 point for a kill and nothing for a death.

**`TDM_Earth_Arena`, `TDM_Blue_World_Arena` and `TDM_CybriTron_Venus`** use the same places for players against players,
without AI. Their kill counting does not work: see [In the TDM maps](#in-the-tdm-maps).

## Starsiege Assault

**Starsiege Assault is a small game in one script: `StarsiegeAssault.cs` by Orogogus, dated December 1999.** One player
in one arena fights waves of AI that grow.

1. You start in a walled lobby and drive onto the teleporter.
2. You arrive in one of two large walled arenas, if one is free.
3. Wave 1 is one AI vehicle, wave 2 is two, wave 3 is three, and so on.
4. When you are destroyed, your turn ends and your kills are entered in the lists.

There is no goal and no end. Two pads in the lobby show your own best and the ten best turns.

- **Players do not show on radar here; the AI do.**
- Nobody is repaired between waves. Each arena has a pad for ammunition.
- Scanning a vehicle lists its weapons and components.

### Running it

1. Unzip `StarsiegeAssault.zip` into `multiplayer\`.
2. To host from the menu, choose **Create Game** and pick `StarsiegeAssault`.
3. For a dedicated server, move `Server_StarsiegeAssault.cs` into the game folder and start the server with it. It
   allows 3 players and has no time limit.
4. If you want the map to change, fill in the empty time limit in that file: `$server::TimeLimit = 30;`.
5. In that case mend `StarsiegeAssault.cs` too: write `$boxes` for `%boxes` in the first `for` loop. Without that, a
   player who is in the second arena at a map change blocks it until the server restarts.

**It writes a log of players.** Every join and leave goes into `multiplayer\serverlog.txt` with name, date and time, and
how long the player stayed. Network addresses are not written.

**What you can change:**

- **The AI:** the `Pilot Mole` block near the top sets their skill. The list in `setMoles()` says which of them come.
- **A vehicle of your own:** park it in the `.mis` in the group `Embryos`, and copy a line that uses `cloneVehicle()`.

<details>
<summary>Evidence and details</summary>

- All read in the script and its readme [C]. Steps 1 to 3 and the two changes to the AI are the readme's.
- The AI: 31 choices of equal chance; four of them pick between a factory vehicle and one parked in `Embryos`. A
  factory vehicle is made with `newObject("Foebot", %type, %targType)`. The attack order comes 5 seconds later.
- The readme says that the best list lasts "until the server restarts". The code goes further: it writes the ten best
  to `multiplayer\SSAssaultScores.cs` and reads them at the start of the mission. Personal bests are lost.
- The empty time limit is no syntax error. The game reads on, and the line takes the 0 of the next one, the mass limit.
- A wreck of an AI is deleted after 5 seconds. AI alive at a map change stay on the server: see "Smaller faults".
- Terrain: `DM_City_on_the_Edge.ted.vol`, which comes with the game [S]. Players need no files.

</details>

## The files

`Starsiege-Nightfall_Map_Pack_v1.6.zip` holds all seven maps of the set, and a few others. The files of Mars:

| File | What it is |
|---|---|
| `AI_CybriTron_Mars.cs`, `.mis` | the main script and the map |
| `AI_CybriTron_Mars_systems.cs` | doors, vendors, score boards, transporters |
| `AI_CybriTron_Mars_rules.cs`, `..._scores.cs` | the rules text and scoreboard; the saved best list, empty in the download |
| `NFX-Sound_Strings.cs` | names for the sounds, shared by all the maps |

The other maps follow the same pattern. Earth Arena also has a `_fireworks` file for its show. They all go into
`multiplayer\`.

**Players need a download only for Blue World:** its new terrain, `AI_CybriTron_Blue_World_Arena.ted.vol`. The others
stand on terrain of the game. Venus uses a campaign terrain, `hc1.ted.vol`; the pack brings a copy for the server.

### Versions and copies

`AI_CybriTron_Earth_Arena.cs` and `TDM_Earth_Arena.cs` are version 1.1, both of 24 March 2020. Venus is 1.0 and Blue
World 1.1, both of 23 December 2020. Mars is 2.0, of 25 December 2020.

**Every copy that was compared has the same text,** so the faults below are in all of them. The scripts also come inside
the author's build of the game, Starsiege-Nightfall (2022). Starsiege Assault is in `StarsiegeAssault.zip` and in
`starsparkle2.zip`.

<details>
<summary>Evidence and details</summary>

- Compared: the pack, and the same files in the Starsiege-Nightfall build. The dates are those in the heads of the main
  scripts. `Starsiege-TDM_Venus_Arena-v1.zip` holds only the TDM map of Venus; its head comments differ.
- Terrain: `Starsiege_Football.ted.vol` (Earth Arena), `DM_City_on_the_Edge.ted.vol` (Mars). The pack's `hc1.ted.vol`
  equals the game's own, byte for byte.

sha256 (a number that tells you whether you have the same file):

```
1bf1b88cfda8c97153755267de8d35da28b8ec31db93d3179f504c6afaab2303  AI_CybriTron_Earth_Arena.cs
1cf6261215edebec9f3c2e08f98c45b01a49ac79ac059f0fe704f744c12fe298  AI_CybriTron_Earth_Arena_systems.cs
ec9407b8d19acf1624e06ac0b1d152be207c404cae2c8932f4137d3c98d3b3df  AI_CybriTron_Mars.cs
4831d4eea21965f6f296ac87b024b1b250ad4f50ca92a6a2aadadc5cee83a99f  AI_CybriTron_Venus.cs
0f2185b57a907d10a14e76081f2f3656a266325f17a0c1dbcc1fe15e1120834b  AI_CybriTron_Blue_World.cs
4b93f56996f934b01d9321a84f70f94d8f85000ce0bfe9a83c240a4cba950a66  TDM_Earth_Arena.cs
557c514742ba13f18a34371814b3ee526be08dd69c928a7fa2ff40fcbd87d05a  StarsiegeAssault.cs
```

</details>

## Installing and running

The map pack has no readme. These steps follow from the scripts.

1. Unzip the pack into `multiplayer\`. **The game folder must also hold a folder named `Temp`:** without it the game
   cannot copy the parked vehicles, and no AI comes.
2. Mend the best list and the slots: see [Known problems](#two-faults-to-mend-first).
3. To host from the menu, choose **Create Game** and pick the map.
4. For a dedicated server, write a server file of your own: **the pack has none.** Change the lines below in a stock team
   server file. [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) tells how to start it.
5. For Blue World, tell your players where to get the terrain file.

```
$server::TeamPlay = true;
$server::AllowTeamRed = false;
$server::AllowTeamBlue = false;
$server::AllowTeamYellow = true;
$server::AllowTeamPurple = true;
$MissionCycling::Stage0 = "AI_CybriTron_Earth_Arena";
```

**The maps need team play.** In a deathmatch every vehicle is an enemy of every other, Yellow included. For the TDM
maps allow all four teams: their players choose one.

**The bans on weapons and vehicles are for Create Game only.** Mars and Blue World forbid many, Earth Arena six
components, Venus one. On a dedicated server, copy the `allowWeapon()`, `allowComponent()` and `allowVehicle()` lines
from `setDefaultMissionItems()` into your server file.

**Personal data:** the CybriTron maps write no log of players. The best list, `..._scores.cs`, holds ten players' names.

## Making a map for it

There is no library, so a new arena is a copy with your own objects. **Mars is the plainest one to start from.**

**First copy the map's ground file (`.ted.vol`) to a safe place outside the game folder.** The mission editor can write
it anew when it saves, and then you cannot join other players on that ground. Put your copy back after you have saved.

1. Copy the `.mis` and the four `AI_CybriTron_Mars` scripts under a new name.
2. In the main script, change `$missionName`, the three `exec` lines of the copies, the file name in `saveScores()` and
   the two `$server::HudMapViewOffset` lines, which move the map view to the arena.
3. In the mission editor, build your arena and place the objects of the next table.
4. Set `$arenas` to the number of slots.
5. Write a block for each slot in `Arena::trigger::onEnter()` (where fighters arrive) and `spawnAI()` (where AI arrive).
6. In the `_systems` file, change the places in all `setPosition()` and `randomTransport()` lines: the ways to the
   stands and back.
7. Mend the [two faults](#two-faults-to-mend-first) in your copy.

### What the `.mis` must hold

| Object | Name on Mars | Notes |
|---|---|---|
| The portal, a trigger | script class `Arena` | Earth: `ArenaPortal`; Blue World: `ZenTransporter2` |
| The parked vehicles | `MissionGroup/Cybritrons/Cybritron1` and so on | the number in `RandomInt(1,21)` must match them |
| Where the AI go | `AIPath` in the group `Paths` | Earth has three paths, `Path1` to `Path3` |
| Drop points | group `DropPoints` | in the lobby: here all players start |
| Two score boards | script classes `SB1`, `SB2` | triggers here, structures on Earth |
| The ammunition orb | script class `ZenAmmo` | a structure that a fighter scans |

**Put the AI's arrival places in the open.** The author notes in Earth Arena: "THE AI HATE THE BUILDINGS! THEREFORE
THEY SPAWN OUTSIDE THE BUILDINGS."

### The order in the script

The map's own functions stand below these lines, so that they replace the library's. From `AI_CybriTron_Mars.cs`:

```
exec("multiplayerStdLib.cs");
exec("AI_CybriTron_Mars_rules.cs");
exec("AI_CybriTron_Mars_systems.cs");
exec("AI_CybriTron_Mars_scores.cs");
exec("NFX-Sound_Strings.cs");
```

## Settings

These are in the main script of each map, unless another file is named.

| Where | Value | Meaning |
|---|---|---|
| `$arenas` in `onMissionStart()` | 5, 3, 2, 2 | slots, in the order of the table of maps |
| `%player.kills == 20` in `vehicle::onDestroyed()` | 20; Blue World 30, Earth 10 | the kill that ends the map |
| the `Pilot` block | skill 0.9 to 1.0, accuracy 0.8 to 0.9 | how good the AI are; see [`AI_PILOTS.md`](../AI_PILOTS.md) |
| `VIPDoor1::structure::onScan()`, `VIPDoor2` | three names and squads | who may open Earth Arena's VIP doors (`_systems` file) |
| `$healRate`, `$padWaitTime` | 100 and 60 on Earth | repair pads: strength, and seconds until they work again |

**Do not rename the pilot of Blue World.** Its script tells the AI from the players by the name `CybriTron`. With
another name the AI are not moved into the arena.

## How it hooks into the game

The main script defines these callbacks. If you add code, add it inside them; a second function of the same name
would replace the first.

| Function | What the maps do in it |
|---|---|
| `player::onAdd()`, `vehicle::onAdd()` | greet the player; make them Yellow and "in the lobby" |
| `vehicle::onTargeted()` | tells a player whom they have targeted |
| `vehicle::onDestroyed()` | counts kills, pays repairs, sends the next AI, ends a turn |
| `player::onRemove()` | frees the slot |
| `vehicle::onScan()`, Venus only | an order to guard |

The `_rules` file defines `setRules()`, `initScoreBoard()`, `getPlayerScore()` and `getTeamScore()`. There are no
remote commands and no client scripts.

**What you lose from the stock library:** the penalty for destroying a team-mate, and the code that frees a repair pad
when its user leaves the game.

For your own additions: `%player.home` is the number of the player's slot, and 100 means the lobby. `$arenaOwner[slot]`
holds the fighter's player ID, or 0. A CybriTron keeps its slot in `.home` too, on its vehicle ID.

## Techniques worth knowing

### Drawing a free slot

A free slot is a 0 in a numbered global. The map first asks whether there is any free one, then draws until it hits
one. Without that question the loop would never end on a full map. From `StarsiegeAssault.cs` (Orogogus):

```
%Scotty = randomInt(0, ($boxes-1));
while($boxOwner[%Scotty] != 0)
{
	%Scotty = randomInt(0, ($boxes-1));
}
```

### Taking weapons away for a while

The maps delete what hangs on the vehicle's weapon group and later heal the vehicle ten times. The heals bring the
weapons back. The author thanks Drake for the script. From `AI_CybriTron_Venus_systems.cs` (Nightfall[oAo]), shortened:

```
%weapGroupId = %vehicleId + 1;
// ... each object in that group is deleted; when the player comes back:
for(%i=0; %i != 10; %i++)
healObject(%vehicleId, 999999);
```

**That the group's number is the vehicle ID plus 1 is the author's assumption.** No document says so.

## Known problems

### Two faults to mend first

**1. The best list is wiped.** This is in all four `AI_CybriTron` maps. The script reads the saved list near its
top and empties the list near its end. The first load after a server start is spared. From the second load on, the list
is empty, and the next good turn saves the emptied one.

**2. Slots are lost.** This is in all seven maps and in Starsiege Assault. A load of the map frees only the first slot.
Whoever is in the arena when the map ends, by a win or by the time limit, blocks their slot. After some rounds, a map
for five may take only one.

**A possible repair,** a suggestion that was not run:

1. In the main script, delete the `exec` of the `_scores` file near the top.
2. Find the two `for` loops above `saveScores()`. Put this in their place, with your map's file name:

   ```
   for (%i=0; %i<5; %i++) { $arenaOwner[%i] = 0; }
   for (%i=0; %i<10; %i++) { $bestKills[%i] = 0; $bestKillsVehicle[%i] = ""; $bestPlayer[%i] = ""; }
   exec("AI_CybriTron_Earth_Arena_scores.cs");
   ```

3. In `saveScores()`, change `True` to `False`. The file is then written anew each time; with `True` it only grows.
4. In `TDM_Earth_Arena`, which has 20 slots, write 20 in place of 5. For Starsiege Assault: "[Running it](#running-it)".

### After these maps: teams that no longer fight

**The next map on the same server inherits the sides.** The CybriTron maps make Yellow an enemy of nobody and never
undo it. On the next team map, Yellow players are nobody's enemy, and Red may have lost Blue as an enemy.

Run these maps on a server of their own, or add this to the empty `onMissionEnd()` of each `AI_CybriTron` map. It is a
suggestion for a team server and was not run:

```
setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED, *IDSTR_TEAM_BLUE, *IDSTR_TEAM_PURPLE);
setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW, *IDSTR_TEAM_BLUE, *IDSTR_TEAM_PURPLE);
setHostile(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED, *IDSTR_TEAM_PURPLE);
setHostile(*IDSTR_TEAM_PURPLE, *IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED, *IDSTR_TEAM_BLUE);
```

### Faults by map

| Map | What you notice | Why |
|---|---|---|
| Blue World | who fought first may not get into the stands or the announcers' box | known to the author, who suspects the team change |
| Blue World, Mars | an unarmed player cannot use the transporter to the stands | the function stops first |
| Venus | a new CybriTron may not go for its fighter | the attack order holds the text ` @ %herc @ `, not the vehicle |
| Venus | an enemy AI that a fighter scans is told to guard them | the order is given whatever the test found |
| Earth Arena | the ammunition orb stops for all when one fighter dies | one global stands for the whole arena |
| Earth Arena | who enters from the VIP lounge does not start the orb | it calls `unlockOrb()`, defined nowhere |

### Smaller faults

- **Your own best may never be stored.** Once any player has finished a second turn, `$check` stays 1, and no new name
  is added until the server restarts. Starsiege Assault has this too.
- **Earth Arena's champion may miss the best list.** A turn is entered only when it ends by the loss of the vehicle, and
  the map ends a minute after the winning kill.
- **The map view stays shifted.** Mars and both Venus maps set `$server::HudMapViewOffsetX` and `Y`; later maps inherit them.
- **AI can stay behind on the server.** A vehicle made by a script outlives the map, and at a time limit nothing removes
  those in the arena. The clean-up after a win looks only for objects named exactly `CybriTron`.

For the last one, add `addToSet("MissionGroup", %herc);` to `setMoles()` or `CloneCybriTrons()`, right after the line
`%herc.home = ...;`. The game then deletes the vehicle with the map. It is the stock way, and was not run in these maps.

### In the TDM maps

**No player is credited with a kill.** The script looks for the slot on the destroyed vehicle, but keeps it on the
player. So nobody wins, and the best list gets no kills. Set a time limit or a kill limit in the server file.

**`TDM_CybriTron_Venus` fills up.** It frees no slot when a fighter dies. After four fights nobody gets in until the
map is loaded again, and then only one slot is free. Leave this map out, or mend it first.

<details>
<summary>Evidence and details</summary>

- The list: the emptying loop runs up to `$maxListing`, which is first set in `onMissionStart()`. On the first load it
  has no value and the loop does nothing. Any map of this family that has run sets it. In
  `AI_CybriTron_Earth_Arena.cs`: `exec` at line 44, `$maxListing` at 209, the loop at 938, `export` at 954 [C].
- The slots: the loop says `%i<=%arenas`. It must be `$arenas`, and that too is set only later. `%arenas` has no value,
  so the loop ends after slot 0.
- `StarsiegeAssault.cs` keeps its best list well: it empties first, reads the file later and exports with `False`. Its
  slot loop has the same slip: `%i<=%boxes`, though `$boxes` is set just above.
- On Mars, Venus and Blue World the show ends with a `damagearea()` that reaches 100000 meters or more. Its vehicle is an
  unset variable, so by [E, 1.004], not run, it strikes from the middle of the map. If that ends every turn, a win blocks
  no slot there. Earth Arena has no such blast.
- Only the Create Game screen calls `setDefaultMissionOptions()` and `setDefaultMissionItems()` [E, 1.000 and 1.004].
- `setHostile()` holds for the maps after it: the sides are set back only when the server is created [E, 1.004]. Each
  call forgets the team's old enemies first [E, 1.004].
- For the Venus order, write `order(%herc, attack, %playerVeh);` in `CloneCybriTrons()`. The three flames have the same
  slip. They also take the scanned flame for the player, so nobody gets their message.
- Script-made vehicles outlive a mission change, and those in `MissionGroup` do not [R, 1.004 and 1.003r]. The parked
  vehicles are named `Cybritron1` and so on; what name a clone carries is not known. On Mars, Venus and Blue World one
  more CybriTron is made after the winning kill. On Venus the extra AI also stay when a turn ends.
- `cloneVehicle()` fails without the folder `Temp` [S; R, 1.003r]. Starsiege Assault uses it for four of its vehicles.
- All three TDM maps have `%arena = %destroyed.home;` in `vehicle::onDestroyed()`, but set `.home` only on player IDs.
- `TDM_Blue_World_Arena.cs` notes the third and fourth fighter under the second slot, so its limit of four does not hold.

</details>

## Credits and sources

- **Nightfall[oAo]** made the CybriTron maps, the TDM versions and the sound list.
- **JeneTrix** of Starsiege.IO: Earth Arena was written for them, and the map names them among its three makers.
- **`:e: Drake`** made `DUEL_Earth_Arena`, the map under Earth Arena, and the script that removes weapons. The duels on
  that map are described in [DUELING.md](DUELING.md).
- An older map of the kind, `Gladiator_a][u_Mars` (2001), is signed in decorated letters that read "Nightfall".
- **Orogogus** made Starsiege Assault (1999). The CybriTron maps work in the same way: slots, numbered waves, a best
  list, and the same fault with lost slots.

Read for this page: the scripts and `.mis` files of the seven maps, the readme of the Starsiege-Nightfall build,
`StarsiegeAssault.zip`, `scripts.html` by Orogogus, `Gladiator_a][u_Mars.cs`, and stock `multiplayerStdLib.cs`.

## How we know

Nothing was run for this page. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here mostly the mods' own |
| [S] | a script or map that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
