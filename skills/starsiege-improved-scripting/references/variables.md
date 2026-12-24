# The settings for servers, maps and the AI

**This file is the home of** every `$variable` that Starsiege Improved adds for a server, a map script or the AI: its
default, and the value that acts like the stock game. **Not here:** the settings of one player (`player-settings.md`),
what the AI then does (`ai.md`), commands (`new-commands.md`), the variables of the stock game (the `.cs` skill,
`script-kinds.md`, sections 3 and 4).

Contents: 1 Off by default, for a host · 2 Speed and packets · 3 Protection · 4 Console, log and crash · 5 Scripts and
missions · 6 The AI · 7 For measuring only · 8 Not known

**On the stock game each of these is an unused `$global`:** setting it does no harm and needs no test. So a misspelt name
gives no error either, on both games.

**Where to set them:**

| Kind | Place |
|---|---|
| `$Server::`, `$server::`, `$Net::`, `$Telnet::`, `$AI::`, `$pref::AI::` | the server file (`Server_X.cs`), which runs last at the start |
| `$Game::randomSeed` | the map's `.cs` |
| `$pref::` of a player | that player's console or `autoexec.cs` (`player-settings.md`) |

- **Set them before the mission loads.** Some act at once, some at the next connection, map load or start.
- The server file runs after the saved preferences, so its values win.
- **A setting you have not set may print nothing** with `echo()`: the default is in the program.

"Like stock" is the value that gives the stock game's behaviour. "Sure" is said of the default.

## 1. Off by default, for a host

| Variable | Set it to | Gives | Sure |
|---|---|---|---|
| `$Server::startWithoutPlayers` | seconds | the mission starts with nobody joined | run |
| `$server::ExtraVehicles` | `true` | the vehicles of `datExtra.cs` | run, build 51 on |
| `$server::ExtraParts` | `true` | weapon 146, the Finger of God | run, build 52 on |
| `$server::AllowFlyers` | `true` | players fly three flyers by hand | run, build 50 on |
| `$server::CampaignPilots` | `"Human"` or `"Cybrid"` | the campaign's pilots by their ids | built |
| `$Server::AIScoreboard` | `true` | rows for AI on the scoreboard | run |
| `$Server::chatFloodLimit` | `true` | the server mutes chat floods | built |
| `$server::MapDownload` | `true` | in work: sends a missing ground file | run, build 51 on |

**Who can still join:** with `$server::ExtraVehicles` on, only players with Improved and the same files. With every other
one of these, stock players too.

- `startWithoutPlayers`: `SKILL.md`, section 7. It needs `$server::DropInProgress = true;`. Without it the console says so
  and the mission waits.
- `ExtraVehicles`, `ExtraParts`, `AllowFlyers`, `MapDownload`: `new-content.md`.
- `CampaignPilots`, `AIScoreboard`: `ai.md`, sections 4 and 8.

## 2. Speed and packets

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$Server::loopWaitMs` | 1 | 32 | played |
| `$Server::emptyLoopWaitMs` | 32 | 32 | run |
| `$Net::maxPacketRate` | 60 | 30 | played |
| `$Net::maxPacketSize` | 1023 | 450 | played |
| `$pref::Net::fullRate` | true | false | played |
| `$Server::vehicleScopeDistance` | 3000 | 1200 | run, build 34 on |
| `$Server::collisionRetries` | 3 | 3 | built |

**The loop of a dedicated server**

- **`loopWaitMs`:** how long the server waits in each round, in thousandths of a second. It is 1 by itself; a server file
  need not set it.
- **`emptyLoopWaitMs`:** the wait while nobody is joined, so that an empty server rests. It does not slow AI that run
  without players. 0 switches it off.

**Packets.** The full rate needs Improved on both sides, because the more modest side decides.

- **A slow line?** Either the old pair below its old defaults, or the new pair for something in between. Not both:

  ```
  $pref::PacketRate = 8;             // a rate below 10 or a size below 200: both hold as written (built)
  $pref::PacketSize = 200;
  ```

  ```
  $Net::maxPacketRate = 30;          // 1 to 100
  $Net::maxPacketSize = 600;         // 100 to 1023
  ```

- **Upload:** up to about 60 KB a second for each player with Improved, at most 13.5 KB for a stock player (reckoned from
  the limits; a full server was not measured).
- **The stock rules exactly:** `$pref::Net::fullRate = false; $Net::maxPacketRate = 30; $Net::maxPacketSize = 450;` (built).
- **Tell stock players to put two lines in their own `autoexec.cs`,** below the line that runs `defaultPrefs.cs`:

  ```
  $pref::PacketRate = 30;
  $pref::PacketSize = 450;
  ```

  Without them a stock player gets 10 small packets a second. In a battle of 200 AI vehicles then appeared very slowly;
  with the higher rate that was gone (played).
- **Test a big battle with a stock client too.** With 200 AI such a client was shown hardly any shots (played). Two fights
  in different places are easier on everyone than one big one.

**`vehicleScopeDistance`:** within how many metres of a player the server tells him of vehicles: half the side of a box
round him. Stock players get them too. If distant vehicles jump on a full server, set it lower. It also changes how AI in
a formation are moved: `ai.md`, section 3.

## 3. Protection

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$Server::remoteEvalLimit` | 100 | 0 | built |
| `$Server::remoteEvalKick` | 300 | 0 | built |
| `$Server::infoQueryLimit` | 10 | 0 | run |
| `$Server::infoQueryLimitIP` | 100 | 0 | built |
| `$Server::chatTrueSender` | true | false | built |
| `$Server::chatFloodLimit` | false | false | built |
| `$Server::banPersist` | true | false | run |
| `$Server::banByPort` | false | true | built |
| `$Telnet::allowEmptyPassword` | false | true | run |
| `$Telnet::maxFailedLogins` | 8 | 0 | run |
| `$Telnet::lockoutSeconds` | 60 | | run |
| `$Telnet::maxConnections` | 8 | 0 | run |

- **`remoteEvalLimit`, `remoteEvalKick`:** calls a second from one client. Past the first the rest of that second is
  dropped, with one console line that begins `Remote call flood:`. At the second the connection ends. The host's own game
  is not counted. A held key repeats about 30 times a second.
- **`infoQueryLimit`:** questions of a server browser a second from one address. A tool that asks more gets no answer.
- **`chatTrueSender`:** a chat line always appears under the player who sent it.
- **`chatFloodLimit`:** more than five messages in five seconds mute a player for 15 seconds. A client script that sends
  many lines with `say()` can be caught.
- **`banPersist`, `banByPort`:** a ban outlives a restart and covers the whole address: `new-commands.md`, section 5.
  Set `banPersist` early in the server file; it is read once.
- **Telnet:** with `$TelnetPort` set and no `$TelnetPassword`, nobody gets in. Set the password above the port.

A list of what a stock player can notice: the two limits of 100 calls and 10 questions, and a ban that hits others behind
his address.

## 4. Console, log and crash

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$Console::errorLocation` | true | false | run |
| `$Console::traceOnError` | false | false | run |
| `$Console::logTimestamps` | false | false | run |
| `$Console::stdout` | true | false | run |
| `$Console::logBufferEnabled` | false on a dedicated server | true | run |
| `$Console::logBufferLimit` | 10000 | 0 | built |
| `$pref::Crash::ToWER` | false on a dedicated server | false | built |

- **`errorLocation`, `traceOnError`:** the place of an error and the calls that led to it: `debugging.md`, section 1. Set
  them after the start scripts, in the server file or the console.
- **`logTimestamps`:** each line of `console.log` begins with `[HH:MM:SS]` and a space. A log reader that looks at the
  start of a line must allow for it.
- **`stdout`:** a dedicated server copies its console lines to its standard output, for a program that collects them.
- **`logBufferEnabled`** is a stock name with a new default: the copy of all lines in memory is off, so that a server's
  memory does not grow with every line.
- **`logBufferLimit`:** how many lines the game's console can scroll back.
- **`$pref::Crash::ToWER`:** with `false` a crashed server ends at once, so that a restart loop starts it again. It is a
  saved setting, and `true` in a game with a window. If you also play from the server's folder, write
  `$pref::Crash::ToWER = false;` in the server file.

A restart loop for Windows, `start_server.bat` beside the game. It was not tried with a real crash:

```text
@echo off
cd /d "%~dp0"
:loop
start "" /wait Starsiege.exe -s MyServer.cs
echo %date% %time% server ended >> restart.log
timeout /t 10 /nobreak > nul
goto loop
```

## 5. Scripts and missions

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$Game::randomSeed` | 0 | 0 | run, build 38 on |
| `$Campaign::addons` | true | false | run, build 50 on |
| `$ME::UndoSteps` | 32 | 0 | built |
| `$SSX::spawnRuntimeChassis` | not set | | built |

- **`$Game::randomSeed`:** `SKILL.md`, section 7. The console answers with a line that begins `RANDOMSEED:`.
- **`$Campaign::addons`:** `new-content.md`, section 6.
- **`$ME::UndoSteps`:** `map-making.md`, section 5.
- **`$SSX::spawnRuntimeChassis`:** `spawning.md`, section 8.

## 6. The AI

All of them work only on the machine that runs the mission. Stock players can join with any of them. What the main ones
do in play: `ai.md`.

**The main switches**

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$AI::System` | 1 | 0 | played |
| `$AI::Tree` | 1 | 0 | run |
| `$AI::TreeFile` | `"aitree.txt"` | | run |
| `$AI::CurveFile` | `"aiutility.txt"` | | run |
| `$AI::retreatToPad` | 1 | 0 | run |
| `$AI::Move` | 1 | 0 | played |
| `$AI::Map` | 1 | 0 | played |
| `$pref::AI::EvidenceFix` | 63 | 0 | played |

- With `$AI::System` at 0 the rules, the pads, squads, danger map, cover, the obstacle map and the new steering are off
  too, whatever their own switches say. Not off are those marked * below, and `EvidenceFix`.
- **`EvidenceFix`** is a `$pref::`: a value typed for a test is saved. Set it in the server file.

**When a change works** (built). The `$AI::` switches are read all the time, so a change works at once or at the AI's
next decision. None is read only at the start. These are slower:

| Switch | A change works |
|---|---|
| `$AI::TreeFile`, `$AI::CurveFile` | when the name changes; a changed file under the same name is not read again (`ai-files.md`) |
| `$AI::geoL1`, `$AI::Path`, `$AI::mapMaxBlock` | within about 30 seconds |
| `$AI::padDrive`, `$AI::accessAreas` | off at once, on within 30 seconds |
| `$AI::routeCell` | when the route grid is built |
| `$AI::mapDumpAt`, `$AI::pathTestAt` | once a mission |

**On a pad**

| Variable | Default | What 0 does | Sure |
|---|---|---|---|
| `$AI::padSettle` | 1 | shuts down at the first touch of the pad | run |
| `$AI::padDwell` | 1 | an enemy who is only near wakes the AI | run |
| `$AI::padApproach` | 1 | no careful last stretch | run |
| `$AI::padKeepsOrder` | 1 | a guard or formation order ends the pad trip | built |
| `$AI::disarmedAmmo` | 1 | an AI without weapons is not sent to a pad | built |
| `$AI::ownArrive` | 1 | `vehicle::onArrived` is called for these trips too | run |
| `$AI::padDrive` | 1 | the platform of a pad is an obstacle | played |
| `$AI::accessAreas` | 1 | `AIAccess` triggers are not read | built |

**Targets, squads, retreat**

| Variable | Default | What 0 does | Sure |
|---|---|---|---|
| `$AI::Squad` | 1 | no shared target of a squad | run |
| `$AI::Influence` | 1 | no map of danger | run |
| `$AI::Cover` | 1 | a retreat straight away, as stock | run |
| `$AI::coverHold` | 1 | an unarmed AI runs on | run |
| `$AI::contactRule` | 1 | the new AI knows hidden vehicles | built |
| `$AI::regroupOwn` | 1 | the rule `regroup` acts on a script's squads too | built |
| `$AI::treeRotate` | 1 | no fixed turns at the rules | built |
| `$AI::formationModeFix` * | 1 | a follower can freeze, as stock | played |
| `$AI::targetCrowdCap` * | 7 | about 18 attackers on one target at most, as stock | run |
| `$AI::fireLOS` * | 2 | one line from centre to centre, as stock | run |
| `$AI::turretClosingFix` * | 1 | turrets choose as on stock | run |
| `$AI::collisionNotAttack` * | 1 | a bump counts as an attack, as stock | built |
| `$AI::bumpVehicles` * | 1 | as stock | run |
| `$AI::unstick` * | 1 | as stock | run |
| `$AI::routePlan` * | 1 | no routes, as stock | run |
| `$AI::pickBound` * | 1 | more work for the same choice, as stock | run |

**Parts an AI works by itself** (build 54 on; what they do: `ai.md`, section 5)

| Variable | Default | What 0 does | Sure |
|---|---|---|---|
| `$AI::Components` | 1 | no part is worked in the new way, as stock | run |
| `$AI::Scap` | 1 | the shield capacitor and the reactor capacitor are left alone | built |
| `$AI::Smod` | 1 | the shield modulator is left alone | built |
| `$AI::Jam` | 1 | the jammer and the thermal diffuser are left alone | built |

The defaults were read in a run. `$AI::Components` holds all five parts.

**Off by default, still being tried**

| Variable | On | Gives | Sure |
|---|---|---|---|
| `$AI::Path` | 1 | the second route planner | run |
| `$AI::Move` | 2 | AI follow the planned route; needs `$AI::Path` 1 | run |
| `$AI::geoL1` | 1 | buildings by their real shape on the AI's map | run |
| `$AI::spotL1` | 1 | firing and cover places are checked; needs `$AI::Path` 1 | run |
| `$AI::padArea` | 1 | an AI may stop anywhere on a pad; needs `$AI::Path` 1 | run |
| `$AI::pathCtg` | 1 | ways to the nav markers are prepared; needs `$AI::Path` 1 | run |
| `$AI::flyerProbeFix` | 1 or 2 | flyers look ahead while they climb | run |
| `$AI::losCacheMs` | ms | an experiment: leave it at 0 | run |

**Numbers to tune:** `$AI::mapMaxBlock` 1000 (a building wider than this many metres is not on the AI's map),
`$AI::routeMinDist` 150 (metres; nearer goals get no route), `$AI::routeThreatCost` 6 (how far the way to a pad bends
round enemies), `$AI::pathCorridor` 2, `$AI::pathMargin` 2, `$AI::routeBlockCost` 250.

**`$pref::AI::EvidenceFix` is a sum.** Each part mends one thing the stock AI reads wrongly. Most of it acts only with
`$AI::System` at 0.

| Part | Mends |
|---|---|
| 1 | how ready the target's weapons are |
| 2 | how ready its own weapons are: a mean over all of them |
| 4 | the steps of damage |
| 8 | the retreat reads fresh values |
| 16 | skill and aggressiveness are held within 0 to 1 |
| 32 | energy weapons count as full; needs 1 or 2 |

## 7. For measuring only

These print lines for people who build or test. Switch them off again.

| Variable | Prints |
|---|---|
| `$AI::Why = 1;` | why an AI does what it does: `ai.md`, section 9 |
| `$pref::AI::Why = true;` | what drones do, and which campaign pilot an id found |
| `$AI::stats = 1;` | counts of the AI every 5 seconds, and `AISTUCK:` lines |
| `$AI::orderStats = 10;` | what squad leaders and followers do; the number is the seconds between two reports |
| `$AI::CompLog = 1;` | what an AI does with its shield modulator, capacitors, jammer and diffuser; build 54 on |
| `$AI::UtilStats` | on by itself: the `AIMAP:` line every 10 seconds; 0 for a quieter log |
| `$AI::fireLOSWhy = 1;` | which point of a target was free to hit: a very big log |
| `$AI::routeLog = 1;` | one line for each route |
| `$AI::mapDumpAt = 120;` | writes the AI's map to files after that many seconds |
| `$Net::ghostStats = 1;` | what goes into each player's packets |
| `$server::ExtraPartsLog = true;` | each call of weapon 146 |
| `$pref::Mem::Stats = 1;` | memory, a line a minute: `debugging.md`, section 7 |

`$server::playerFlight` is a test switch: a host uses `$server::AllowFlyers`.

## 8. Not known

- For most settings, at which moment they are read. "Before the mission loads" is the safe rule.
- What the client is told when it is dropped for a `remoteEval` flood.
- Whether `$AI::UtilStats = 0;` silences the `AISTAT:`, `AISQUAD:` and `AIINFL:` lines too.
