# Computer pilots on Improved

**This file is the home of** what AI vehicles do differently on Starsiege Improved, as far as a script needs it. **Not
here:** what holds on both games (the AI skill), what a script types for an AI (the `.cs` skill, section 8), the `$AI::`
settings one by one (`variables.md`, section 6), the two text files with the AI's rules (`ai-files.md`), how a map is
built for AI (`map-making.md`).

Contents: 1 The new AI, on and off · 2 Repair and ammunition pads · 3 Orders and formations · 4 The `Pilot` block · 5
Targets, squads, retreat, parts · 6 Driving, and AI that get stuck · 7 How many AI · 8 AI on the scoreboard · 9 Seeing what an AI
does · 10 Flyers, drones, turrets, the campaign · 11 Not known

## 1. The new AI, on and off

**It is on by default.** It chooses maneuvers, retreat and aim in its own way, gives an AI with no order errands of its
own, and steers by a map of the obstacles. AI runs on the server: the settings of a player who joined do nothing for it.

| You want | In the server file |
|---|---|
| no trips to the pads | section 2 |
| the driving of stock 1.004 | section 6 |
| the decisions of 1999 | `$AI::System = 0;` (played) |
| as near to stock as it gets | the twelve lines below |

`$AI::System = 0;` also ends the errands, the pads, the squads and the new steering. It does not end the repairs that
have a switch of their own. This list was put together from the single switches, and nobody has run it as a whole:

```
$AI::System = 0;
$pref::AI::EvidenceFix = 0;
$AI::fireLOS = 0;
$AI::targetCrowdCap = 0;
$AI::turretClosingFix = 0;
$AI::formationModeFix = 0;
$AI::bumpVehicles = 0;
$AI::unstick = 0;
$AI::routePlan = 0;
$AI::collisionNotAttack = 0;
$AI::pickBound = 0;
$AI::Components = 0;
```

A few things have no switch and stay different: the defaults of a `Pilot` block, `%type` in `onAttacked`, and the
repairs of crashes.

## 2. Repair and ammunition pads

**What a player sees:** a badly damaged AI leaves the fight, stops on a pad, crouches, and comes back healed. The visit
itself was played (build 41, before today's steering). With today's steering a person saw AI confused at pads and
walking round them.

**When an AI goes there.** There are two ways, and only one of them asks about your orders:

| Way | When | Under an order |
|---|---|---|
| its rules | health below 30 %, or ammunition below a quarter | never |
| its own retreat | whenever it decides by itself to flee | yes, too |

- **The orders that silence the rules:** `Attack`, `HoldPosition`, `Guard`, `Formation` while the leader lives,
  `ShutDown` true (run). After `Clear` or `Retreat` they stay silent for 30 seconds.
- `Speed`, `HoldFire`, `ZigZag` and `MakeLeader` are not on that list: do not count on them.
- A `Guard` on an object that has been deleted no longer counts, nor a `Formation` whose leader is dead.
- An AI does not flee while all its weapons are ready. How that depends on the pilot: section 5.
- "Ammunition" is the average of the weapons that use it. A vehicle with energy weapons only counts as full. One whose
  weapons are all shot off is sent to a pad that heals, because the repair puts weapons back (built).

**To keep AI off the pads:**

| Reach | How |
|---|---|
| an AI with a standing order | `$AI::retreatToPad = 0;` in the server file |
| every AI, and no guarding of flags | `$AI::Tree = 0;` and `$AI::retreatToPad = 0;` |
| every AI, only the pads | a rule file with `off repair` and `off reload`, and `$AI::retreatToPad = 0;` |

These follow from the code; no run compared them (built). The rule file: `ai-files.md`, section 1.

```
// in the server file
$AI::retreatToPad = 0;
```

```
// in the map: a sentry that stays, ordered one second after it was made
function my_post(%v, %x, %y, %z)
{
   schedule("order(" @ %v @ ", Guard, " @ %x @ ", " @ %y @ ", " @ %z @ ");", 1);
}
```

**To let an AI repair itself,** leave it without an order. For one that had an order, `order(%v, Clear);` does it: 30
seconds later the rules may act.

**On the way** (built): it does not turn off to chase. It fights an enemy within 40 m ahead of it, for 20 seconds at
most. At most 64 AI are on such a trip at one time.

**On the pad** it stops near the middle, shuts itself down, and stays down for at least 6 seconds. It starts up again

- when it is healed or loaded (at 95 %);
- at the first hit by an enemy's weapon. Bumps, falls and friendly shots do not wake it;
- at an order that wins (section 3);
- after 10 seconds without a gain. Then this pad is closed to this AI for a minute, and longer each time.

**What your script notices:**

- The pad's own functions, `onEnter` and `onContact`, run as for any vehicle.
- **`vehicle::onArrived` is not called** when an AI reaches a pad or a hiding place on its own trip (run).
  `$AI::ownArrive = 0;` brings the call back.
- The AI reads what the stock pad script writes: `%trigger.depleted`, `%trigger.wait` and `%trigger.special`. A pad script
  of your own that sets them keeps AI away in the same way (built).

Which pads an AI finds, and how to build one: `map-making.md`, section 1.

## 3. Orders and formations

The keywords and values are the stock ones. Different is:

- **`Clear` is not "stay here".** 30 seconds later a damaged AI may leave for a pad, and on a flag map an AI may go to
  its flag. End a chase with a new `Guard`, or with `HoldPosition`.
- **A `Guard` or `Formation` order waits while the AI is on a pad trip,** and runs when the visit is over (built).
  `Attack`, `Retreat`, `Clear` and `ShutDown` win at once. So to move it now, give `Clear` first and then
  the `Guard`. `$AI::padKeepsOrder = 0;` lets a `Guard` or `Formation` win too.
- **`HoldPosition` keeps an AI from starting to flee, but does not end a trip to a pad** (built). An AI on
  `HoldPosition` does not leave, for a pad or elsewhere. Given while he already drives to a pad, it lets him drive on:
  he shuts down there and starts up at once without a repair. To stop him: `Clear`, then `HoldPosition`.
- **`Clear` and the next order may stand one after the other,** as Dynamix's missions do; no wait between them is needed (stock
  scripts).
- **`Clear` alone** takes the trip away, but he may flee again. It does not end an earlier hold: `HoldPosition` with
  `false`, or an `Attack`, does (built).
- **An AI with no order guards its own flag** on a map with the stock paths, such as `MissionGroup\blueBase\blueFlag`, when
  the flag is within 2,500 m. This is on by default and nobody has seen it act (built).
- **A follower no longer freezes** when its leader drives off while no player looks (played). On stock a new order wakes
  such a follower.
- **`order()` after a held AI's target was deleted** no longer crashes (played).

**Followers nobody sees are not driven, on both games:** the server puts them on their place beside the leader. Improved
does this only when the vehicle and its leader are more than 3,000 m from every player, stock at 1,200 m
(`$Server::vehicleScopeDistance`). So more followers have to walk here, and can get stuck. For a comparison with stock
set it to 1200.

## 4. The `Pilot` block

- **Write all ten fields.** A field left out gets a default, build 36 on (built): `skill` 0.2, `accuracy` 0.4,
  `aggressiveness` 0.5, `activateDist` 500, `deactivateBuff` 200, `targetFreq` 2.0, `trackFreq` 0.2, `fireFreq` 0.5,
  `LOSFreq` 0.1, `orderFreq` 1.5. Stock has no defaults.
- **`orderFreq` has a use:** it is how often, in seconds, the AI looks at its rules (run). 0 means at every frame, which
  costs time.
- **Write 0.0 to 1.0** for `skill`, `accuracy` and `aggressiveness`. The new AI reads anything above 1.0 as 1.0, while the
  scatter of the shots grows again with an `accuracy` above 1.0 (built).
- **What `skill` does here** (built): after a new target an AI holds its fire for 0.8 seconds at skill 0 and 0.2 at
  skill 1. Its aim is off at first and settles within a few seconds. A weak pilot aims less far ahead.
- **An AI without a pilot never fires** (run). It drives and obeys, but looks for no target. It has none when it was made
  with an id that no loaded block has, for example by `Loadout::spawn`. A `setPilotId()` with such an id, from 16 up, on a
  vehicle that has a pilot already leaves it the old one. When AI will not fight, check first that the file with the block
  is loaded.
- **`setPilotId()` can be called again and again,** build 42 on (played). On stock each call costs memory.

**The campaign's pilots in multiplayer** (built). With `$server::CampaignPilots = "Human";` in the server file the ids 1
to 6 and 8 to 15 give Dynamix's human pilots with their skill; `"Cybrid"` gives 1 to 10. Without it these ids give no
pilot, as on stock. So a map for both asks first:

```
function onMissionLoad()
{
   if ($server::CampaignPilots == "Human")
      setPilotId("MissionGroup/enemies/lead", 5);       // cs_lint: ok, asked first (5 is Deathwish)
   else
      setPilotId("MissionGroup/enemies/lead", 21);      // a default pilot every version has
}
```

- The checker warns about the 5, because on stock it gives no pilot. The words `cs_lint: ok` tell it that the test stands
  above.
- Change the setting between missions only. An edited pilot file needs a restart.
- Pilots of your own take ids from 28 up, as before.

## 5. Targets, squads, retreat, parts

**Squads** (run). A squad is a group of vehicles in the mission with one leader named by `MakeLeader`. The members are told
the leader's target, and members on one target go to different sides of it.

```
order("MissionGroup/redSquad/lead", MakeLeader, true);
order("MissionGroup/redSquad", Formation, Delta);
order("MissionGroup/redSquad/lead", Attack, "MissionGroup/blueSquad/lead");      // the others can follow his target
```

- **Give the `Attack` to the leader alone.** A member with an `Attack` or `HoldPosition` order of its own is not told the
  squad's target until that order is done. `Guard` and `Formation` do not matter.
- Vehicles that all stand in one big group count as one squad.
- With no leader, or one without a target, the called target is the one most of the team fights.

**Many AI on one enemy** (run). On stock about 18 attack one target and the next ones take none. Here that limit is
lifted, so more can attack one player or one turret. It was on in large battles; a crowd against a single target was not
tried. `$AI::targetCrowdCap = 0;` brings the limit back.

**Hidden enemies.** The new AI knows only enemies its sensors show. A vehicle hidden with `setVehicleRadarVisible` stays
unknown to it (built).

**Fire past cover.** An AI fires at an enemy that is half hidden, and from behind a low wall its guns look over (run).

**Maneuvers.** The stock rules (AI skill, section 5) are no guide here. The new AI adds up points for each maneuver; the
points stand in a text file you can change: `ai-files.md`, section 2. It keeps a maneuver for at least about 5 seconds. A
sniper looks for a place at half to most of its longest range, up to 900 m, instead of stock's 150 to 350 m.

**Retreat** (built, from its tables):

- With all weapons loaded it never retreats, however damaged.
- With no ammunition and no charge it depends on `aggressiveness`: at 0 it leaves at once, at 1 only below a third of its
  health.
- The new AI counts the charge of energy weapons, so one that has just fired them can read as empty.
- By itself it runs from hill to hill, 150 to 400 m at a time (run). Buildings are not looked for. `order(%v, Retreat);`
  works as on stock.
- An AI that cannot fire and has no pad stays at the first hidden place instead of running to the edge of the map (run).

**Parts an AI works by itself** (run, build 54 on; nobody has watched it in play). By fixed rules it uses the shield
modulator, the shield capacitor, the reactor capacitor, the jammer (ECM) and the thermal diffuser of its vehicle. On stock
it never touches the modulator, and uses the other four only in need (the AI skill, "The rules to know first").

- **A script that posts such a part takes it over** (built). After the first `postAction()` for a part the AI leaves that
  part, and only that one, to your script for as long as this vehicle lives.
- **So the stock shield loop and the AI do not get in each other's way:** the loop's first post takes the modulator over.
  A script for both games keeps the loop; one for Improved alone needs none.
- **Post the tracking on a loop or not at all.** After a single post the AI no longer works the modulator, and on stock
  one post may leave the tracking off (the AI skill, section 8). Whether one post is enough here is not known.
- **`postAction(%ai, IDACTION_ECM_TOGGLE, 1);` once still means "on"** (built). To have the jammer off, post it twice.
  A script for Improved alone leaves this post out too, so that the AI keeps its jammer.
- `$AI::System = 0;` ends it as well: the stock rules then run. A jammer or diffuser that is on at that moment is not
  switched off by it (built).
- `$AI::Components = 0;` in the server file ends it for every AI, as on stock. Single parts have switches of their own:
  `variables.md`, section 6.

## 6. Driving, and AI that get stuck

**The new steering is on by default** (`$AI::Move` 1). A person saw movement in open battle that was much better than
stock, AI that walked round pads, and one that walked straight into a wall (played). In a city with large buildings it was
worse than stock: in one run nobody watched, vehicles stood still in 40 of 100 looks, against 3 to 6 before.

**Why:** on the AI's map a building is its box, so a courtyard, an archway or a hall counts as wall.

| AI stand or push in a city | In the server file, before the mission loads |
|---|---|
| the first thing to try | `$AI::Move = 0;` : stock's feelers, which see the real shape |
| to test whether it is the new AI at all | `$AI::System = 0;` for ten minutes |
| meant as the cure, watched by nobody yet | `$AI::geoL1 = 1;` : buildings by their real shape |

The driving of 1.004 as a whole:

```
$AI::Move = 0;
$AI::bumpVehicles = 0;
$AI::unstick = 0;
$AI::routePlan = 0;
```

**When an AI is stuck** it steps aside after 2 seconds, backs up after 4, looks for another way after 8. After about 15 the
server calls `onAIStuck` once (run). With `$AI::Move` at 0 an older check does it, every 5 to 7 seconds in four steps.

```
// moves a stuck AI 30 m to the side and gives it its post again
function onAIStuck(%vehicleId)
{
   echo("stuck: " @ %vehicleId);
   if (%vehicleId.my_post == "")
      return;
   %x = getPosition(%vehicleId, x) + 30;
   %y = getPosition(%vehicleId, y);
   setPosition(%vehicleId, %x, %y, getTerrainHeight(%x, %y) + 5);
   schedule("order(" @ %vehicleId @ ", Guard, \"" @ %vehicleId.my_post @ "\");", 1);
}
```

It is a proposal, not run. It works for vehicles on which the map has set `%v.my_post`, for example to
`"MissionGroup/NavAlpha"`. The function stays defined when the map changes.

**Routes.** With the default settings AI drive straight at the goal; a route is planned and thrown away. The driver that
follows planned routes is off by default. It was tried in single runs, and nobody has watched it:

```
$AI::Path = 1;
$AI::Move = 2;
$AI::geoL1 = 1;
$AI::spotL1 = 1;
$AI::pathCtg = 1;
```

Only a `Guard` order on a fixed place at least 150 m away gets a route, and the way to a pad. `Attack`, map paths,
followers and flyers do not.

**The bump.** For the AI itself a bump by a friend is no attack any more (built). `vehicle::onAttacked` is still called for
it, with `%type` 1.

## 7. How many AI

These ran. They are what was tried, not a promise:

| AI | How long | Joined | Sure |
|---|---|---|---|
| 200 | several battles | one person | played |
| 192 | about 5.5 hours in one mission | one player | run |
| 200 | 7 minutes | nobody | run |

- The server's loop is fast by itself: no line is needed.
- **The new AI costs little:** about 1 % of one processor core for 200 AI (run).
- **Two crashes are not explained.** A server with the new AI ended twice after 3 to 15 minutes. A weak place was mended,
  and later runs did not show it again. `$AI::System = 0;` does not use that code.
- **The memory box at about 200 AI is gone** (played). A player's machine no longer fills up in a long mission: from 260 to
  328 MB in 4.5 hours (played, build 40 on).
- Keep the restart now and then: no server has run for many hours with the last repair.
- A stock player is shown far fewer shots in such a battle: `variables.md`, section 2.
- **Ids are used again at once, on both games.** In one battle almost every new vehicle had the id of an earlier wreck. A
  `schedule()` that names a vehicle for later can hit a stranger, and `isObject()` cannot tell. Give each vehicle a number
  of its own (a proposal, not run):

```
// add to the map's vehicle::onAdd, below the library's lines:   my_birth(%this);
function my_birth(%v)
{
   $my_births++;
   $my_life[%v] = $my_births;
}

function my_deleteLater(%v, %seconds)
{
   schedule("my_deleteIf(" @ %v @ ", " @ $my_life[%v] @ ");", %seconds);
}

function my_deleteIf(%v, %life)
{
   if (isObject(%v) && $my_life[%v] == %life)
      deleteObject(%v);
}
```

## 8. AI on the scoreboard

`$Server::AIScoreboard = true;` in the server file gives every AI with a pilot a row, in the squad "AI", with kills and
deaths (run). It is off by default and suits a handful of AI with different names, not 200.

- **A column's function gets the vehicle ID of the AI** where it gets a player ID for a player. `getKills` takes both. A
  function of your own has to as well.
- The rows appear when somebody first opens the board, or at a pilot's first kill or death.
- Every row makes a "joined" line in the chat, and a "left" line at the next mission.
- Team totals, the frag limit and the number of players count people only.
- `serverResetScores()` leaves the AI rows.
- A private chat line to an AI's row goes to everybody.
- In a game hosted from the menu, END GAME is refused after a mission while AI rows are listed.

## 9. Seeing what an AI does

| Type | Shows |
|---|---|
| `$AI::Why = 1;` | `AIWHY`: the choice and its reasons; `AITREE`: the rule behind an errand; `AIPAD`: whose hit woke it; `AICOVER`: the retreat |
| `$AI::orderStats = 10;` | every 10 seconds, the leaders named with `MakeLeader` and their first follower |
| `$AI::stats = 1;` | why AI do not fire, and `AISTUCK` with the place |
| `$pref::AI::Why = true;` | `AIDRONE`: what each truck is doing |
| `AIMAP();` | writes the AI's map into the game folder: `map-making.md`, section 3 |

- **A leader with an order, `task 0` and `speed 0`** is worth a look.
- **A drone with `task 0`** has no order. One with `task 2` and a high `thr` is held up by something.
- `$pref::AI::Why` is saved with the preferences: switch it off again.
- **The log is full of counters by default.** Lines that begin with `AISTAT:`, `AISQUAD:`, `AIMAP:`, `AIINFL:` or `AISYSTEM:`
  are no errors. The `AISYSTEM:` lines at the start of a mission name the AI settings it runs with.

## 10. Flyers, drones, turrets, the campaign

- **Flyers** keep the old AI. They have no rules, no squads and no routes, and pick no target by themselves. A flyer that
  climbs does not look ahead and can fly into a hill, on both games: put a path point above each ridge.
- **Drones** only follow orders, as on stock. The new steering drives them too; `$AI::Move = 0;` gives a truck the old
  driving.
- **Turrets** prefer an enemy that comes closer, and drop one that has left their range. On stock they hold on to one that
  faces away and hardly moves (run: they fight with either setting, not that one is better).
- **The campaign:** the new AI steers its enemies and squad mates too. In one human mission a group ran away instead of
  fighting, and did not with all AI changes off; why was not settled (played). `$AI::System = 0;` for a campaign nearer to
  the original.

## 11. Not known

- Why AI are confused at pads with the new steering.
- Whether the names of campaign pilots show as readable text in multiplayer.
- How the scoreboard with AI rows looks on a stock client.
