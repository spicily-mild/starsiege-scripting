# Community mods for Starsiege

One page per mod. Each page tells you what the mod does, how to install it, how to change its settings and, where that
is possible, how to make a map for it. For scripters it adds what can be learned from the code, and the problems seen in it.

The pages were written from the mods' own scripts and readmes. The mods themselves are not included, and none of them was
tested for these pages. Authors are credited by handle, as their files give them.

**Words used on this page**

| Word | Meaning |
|---|---|
| game mode | a way to play with rules of its own, on maps made for it |
| library | a script that many maps load; it holds the mode's rules |
| Herc | the walking war machine you drive |

## Game modes

### Taking, holding and destroying

| Document | Mod | Author | Form |
|---|---|---|---|
| [CAPTURE_AND_HOLD.md](CAPTURE_AND_HOLD.md) | Capture and Hold: take bases by powering down on their pads, score while you hold them | Buckaroo Banzai and Kore (mode), Orogogus (library) | library `CnHStdLib.cs` |
| [KING_OF_THE_HILL.md](KING_OF_THE_HILL.md) | King of the Hill: take the throne and hold it | RedPhoenix | library `KOTHstdLib.cs` |
| [HARVESTER.md](HARVESTER.md) | Harvester: mine ore, build, destroy the other team's targets | `][)ull`, from Orogogus's idea | library `Harvest_StdLib.cs` |
| [COMMAND_AND_DESTROY.md](COMMAND_AND_DESTROY.md) | Command & Destroy: earn credits, buy AI and turrets | Gen. Raven [M.I.B.] | no library: inside each map |
| [ELIMINATION.md](ELIMINATION.md) | Elimination: the last team with a player left wins the map | Orogogus | library `Elimination.cs` |
| [DEFEND_AND_DESTROY.md](DEFEND_AND_DESTROY.md) | Defend and Destroy: destroy the other team's targets; with two libraries other maps can use | ACrisp [oAo] | library `DDStdlib.cs` |
| [SIEGE.md](SIEGE.md) | SIEGE: one team attacks a base, the other defends it | Temujin | library `siege.cs` |
| [OCCUPATION.md](OCCUPATION.md) | Occupation: one fort that holds one player; everybody else is thrown out | Temujin | no library: inside each map |
| [MULTI_TEAM_CAMPAIGN.md](MULTI_TEAM_CAMPAIGN.md) | Multi-Team Campaign: teams of players with objectives of their own | Dungat | library `multiCampaignStdlib.cs` |
| [JAILBREAK.md](JAILBREAK.md) | Jailbreak: the destroyed wait in jail until a team mate frees them | Orogogus | no library: one map |

### Fights, tag and races

| Document | Mod | Author | Form |
|---|---|---|---|
| [SWARM.md](SWARM.md) | Swarm: a game of tag for Hercs | maps by NTDF-Vyper[Squad Leader]; the libraries' author is not known | libraries `SwarmStdLib.cs`, `movingSwarmStdLib.cs` |
| [HUNTER.md](HUNTER.md) | Hunter: collect the flags the destroyed drop and carry them to the Nexus; also with teams | dun_Starscaper | library `HunterStdLib.cs` |
| [PAINTBALL.md](PAINTBALL.md) | Paintball: a deathmatch in which one hit destroys | :e: PyRo; the mode by MaNiaK | library `PBstdLib.cs` |
| [NASHERC_RACING.md](NASHERC_RACING.md) | NASHERC Racing: laps on a track | Com. Sentinal [M.I.B.] | library `NASHERCstdLib.cs` |
| [STARSIEGE_ARENA.md](STARSIEGE_ARENA.md) | Starsiege Arena: duels from a lobby; Team Arena: two teams beam down to fight | Orogogus | no library: inside each map |
| [HIDE_AND_SEEK.md](HIDE_AND_SEEK.md) | Hide & Seek: find a hidden player and scan the vehicle to destroy it | Com. Sentinal [M.I.B.] | no library: inside each map |
| [MIB_WEAPON_MAPS.md](MIB_WEAPON_MAPS.md) | M.I.B. weapon and mine maps: ion cannons, spyder mines, energy fields and more, and Flag Tag | Gen. Raven, Com. Sentinal and Gen. Powio [M.I.B.] | no library: inside each map |
| [BALL_GAMES.md](BALL_GAMES.md) | HyperBall, hockey and soccer: vehicles play with a ball that a script moves | Com. Sentinal [M.I.B.]; Orogogus and Kore; a map with Dangerfreak's prefix | no library: inside each map |
| [MIB_GAME_MAPS.md](MIB_GAME_MAPS.md) | M.I.B. game maps: build during the game, chess, an arena, a maze, stunts | Com. Sentinal, Gen. Powio and Gen. Deathrow [M.I.B.] | library `Interactive_Mission_Editor.cs`; the rest inside each map |
| [DUELING.md](DUELING.md) | Dueling: one-on-one duels, started by scanning a player | `:e: Drake` | library `duelStdLib.cs` |

### Players against the computer

| Document | Mod | Author | Form |
|---|---|---|---|
| [OVERRUN.md](OVERRUN.md) | Overrun: hold a base against waves of AI | Orogogus, [OF] Pincushion, SDS Dolf Kooz | library `OVStdLib.cs` |
| [OVERRUN_CONVOY.md](OVERRUN_CONVOY.md) | Overrun Convoy: bring a convoy home through waves of AI | Dolf Kooz | library `ovcStdlib.cs` |
| [MERCENARIES_INC.md](MERCENARIES_INC.md) | Mercenaries, Inc.: log in, hunt AI for pay, buy vehicles and drones (unfinished) | Orogogus | server and client mod |
| [MP_CAMPAIGNS.md](MP_CAMPAIGNS.md) | Multiplayer Campaigns: 41 missions for players who fight the computer together | Dolf Kooz, Slade, Filthy Clyde, ACrisp and others | no library: inside each map |
| [MIB_CAMPAIGN.md](MIB_CAMPAIGN.md) | M.I.B. Multiplayer Campaign: six missions for players together | Com. Sentinal [M.I.B.] | no library: inside each map |
| [CYBRITRON_ARENA.md](CYBRITRON_ARENA.md) | CybriTron Arena and Earth Arena: fight the computer in an arena, one after another | Nightfall[oAo], JeneTrix; Orogogus | no library: inside each map |
| [ROCKS_GAME_SCRIPTS.md](ROCKS_GAME_SCRIPTS.md) | Four Horsemen, Killer Klones and Turkey Shoot: three games against AI on the stock deathmatch maps | Rock | server scripts |

## Campaigns for one player

| Document | Mod | Author | Form |
|---|---|---|---|
| [QSSP.md](QSSP.md) | QSSP: a library that runs a mission from words written on its enemies; the campaigns Haunts and Traces | ShatteredStar, SoMeOnE, Mercurial | libraries `QSS_libSequence_*.cs` |
| [POST_PROMETHEUS.md](POST_PROMETHEUS.md) | Post-Prometheus: a campaign of twelve missions | dun_Starscaper and others | library `PPcampaignStdLib.cs` |

## Server and admin tools

| Document | Tool | Author |
|---|---|---|
| [ROCKS_SERVER_ADMIN.md](ROCKS_SERVER_ADMIN.md) | Rock's Server Admin Package: warn, kick, ban and more from inside the game | Rock |
| [PLAYER_ADMIN.md](PLAYER_ADMIN.md) | Player Admin: kick, ban, kill and message with a password, by key or console | ][)ull |
| [BOP_LIBRARY.md](BOP_LIBRARY.md) | BoP Standard Library: remote admin, bans, scan control, teleporters; with a map pack | ~BoP~Crow |
| [VOTING.md](VOTING.md) | SSVote: players vote to end the map or kick; MapVote: players choose the next map | Orogogus; [OF] Pincushion |
| [INSTANT_AI.md](INSTANT_AI.md) | InstantAI: fills the teams with computer pilots on any map | [OF] Pincushion |
| [QBAN.md](QBAN.md) | QBan: a ban list that outlasts a restart | [OF] Pincushion |

## Tools for the player

| Document | Tool | Author |
|---|---|---|
| [SQCGEN.md](SQCGEN.md) | SQCGen: make your own quick chats | [OF] Pincushion |
| [HERCBOOST.md](HERCBOOST.md) | HercBoost: fly a Herc with keys; BoostX: take off and land with a flyer. Both need a script on the server | Com. Sentinal [M.I.B.]; {TE} \|Emperor\| Logan |

## Libraries for scripters

| Document | Library | Author |
|---|---|---|
| [OBJLIB.md](OBJLIB.md) | objlib: build a map's bases, pads and drop points by script in the mission editor | [OF]Pincushion |
| [EVENTSTDLIB.md](EVENTSTDLIB.md) | EventStdLib: a timer you can call off or run early | Super Powio |
| [GLUTIL.md](GLUTIL.md) | GLUtil: cutting and searching text, and other helpers | {GotLag?} |
| [TRIGONOMETRY.md](TRIGONOMETRY.md) | TrigonometryStdLib: sine, cosine, angles and distances; angles explained from the start | Com. Sentinal [M.I.B.] |

## Smaller scripts, in a few words

These have no page of their own.

- **`CTF_Mirage.cs`** (Gen. Raven [M.I.B.]): capture the flag with 30 flags in each base, only one of them real.
- **`VehicleLimiter.cs`** (Gen. Raven [M.I.B.]): a highest number for each type of vehicle, for each team or for the whole
  server. The directions at the top of the file say which two calls to add to your scripts.
- **`StatStdLib.cs`** (Dull): counts each player's kills and deaths against every opponent and with every vehicle, and
  tells them in the chat when the map ends. As written it does not count suicides: the line uses `%player`, a name that is
  empty in that function. It should be `%killed`.
