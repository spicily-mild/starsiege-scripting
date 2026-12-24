# The AI's text files: `aitree.txt`, `aiutility.txt`, and the network editor

**This file is the home of** the two text files that steer the new AI of Starsiege Improved, and of the editor for the old
AI's networks: their form, their words, how to load your own. **Not here:** what the AI does with the settings as they
come (`ai.md`), the `$AI::` switches (`variables.md`, section 6), pads on a map (`map-making.md`).

Contents: 1 `aitree.txt`: what an AI without an order does · 2 `aiutility.txt`: how it fights · 3 `editAINet`: the networks
of the old AI · 4 Not known

**For both text files:**

- They lie in the game folder of the machine that runs the mission. Players need nothing.
- **Without a file nothing breaks:** the same text is inside the program.
- **Give your file a name of its own and name it in the server file.** The game reads it again only when the *name*
  changes. To try a new version without a restart, save it under another name.
- A line the game does not understand is reported in the console with its number, and skipped.
- **How sure:** the built-in texts were seen at work (run). Test servers have also run with changed files (run), but which
  lines were changed there, and what each one did, is not written down here. So take a single word or number below as
  read in the program and not run (built).

## 1. `aitree.txt`: what an AI without an order does

### Change a few things

This file keeps the built-in rules and changes three of them:

```text
# mytree.txt: my changes on top of the built-in rules
off flag                 # nobody guards the flag by rule
set pad.range 800        # pads farther than 800 m are not known
set tree.budget 16       # look at 16 AI per frame instead of 8
```

In the server file:

```
$AI::TreeFile = "mytree.txt";
$AI::Why = 1;                    // AITREE lines: which rule sent whom. Take it out later
```

**No AI at the pads, the flag rule stays:** a file with the two lines `off repair` and `off reload`, and
`$AI::retreatToPad = 0;` beside it, for the AI that flee by themselves.

### Write rules of your own

**As soon as your file has one `selector` or `sequence` line, the whole built-in tree is replaced.** So write out every
rule you want to keep. These are the built-in rules, as a start for your own:

```text
selector root
  sequence repair
    selector
      cond health < 0.3
      sequence
        cond holding
        cond health < 0.95
      end
    end
    action healpad
  end
  sequence reload
    selector
      cond ammo < 0.25
      sequence
        cond holding
        cond ammo < 0.95
      end
    end
    action ammopad
  end
  sequence regroup
    selector
      cond leaderlost
      cond holding
    end
    action regroup
  end
  sequence flag
    cond flagknown
    action guardflag
  end
end
```

(Some of the `end` lines were put in here by the rule that each `selector` and `sequence` has one.)

The rule `repair` in words: if health is below 30 %, or if I am already on this errand and still below 95 %, drive to a
pad.

| Word | Means |
|---|---|
| `selector [name]` | try the children in order, stop at the first that works |
| `sequence [name]` | do the children in order, stop at the first that fails |
| `cond FACT < NUMBER` | a question |
| `cond FACT` | "is it more than 0.5": yes for a thing that is true |
| `action NAME` | does something; fails when it cannot, and then the next rule gets its chance |
| `end` | closes the last `selector` or `sequence` |
| `#` | a comment |

- **"Not" is written `< 0.5`:** `cond hastarget < 0.5` asks "has it no target?".
- **Keep the `holding` part.** Without it an AI turns round at 31 % health.
- Indents are for your eyes only. Only the comparison `<` is known.
- `off RULE`, `set NAME NUMBER` and `padname` lines may stand in the same file.

**The questions**

| Word | Means |
|---|---|
| `health` | 0 to 1 |
| `ammo` | 0 to 1: the average of the weapons that use ammunition; 1 when there are none |
| `hastarget`, `underfire`, `retreating` | has a target; is being shot at; wants to flee |
| `padknown`, `paddist` | a usable repair pad is known; its distance as a part of `pad.range` |
| `squad`, `leaderlost` | others of its group and team live; the leader it followed is gone |
| `flagknown` | its team's flag was found, near enough |
| `threat` | how dangerous this place is, 0 to 1 |
| `holding` | the present order came from this same rule |

**The actions:** `healpad`, `ammopad`, `regroup`, `guardflag`, `none`. Three more names, `attackcalled`, `retreat` and
`cover`, are withdrawn: such a line is switched off, and the log says so.

**The rule `regroup` cannot start as the game comes.** It acts only for a formation the rules made, and only this rule
makes one. `$AI::regroupOwn = 0;` lets it act on the squads of your script too.

### The pad lists and the numbers

- `padname *Heal` means "ends with Heal". The first `padname` line replaces the whole built-in list of pad names.
- `padammo` lists the pads that give ammunition. For an AI that lacks both health and ammunition, a pad that gives both
  counts as half as far away (built).
- `padsolo` lists the pads that serve one vehicle at a time. Only one AI is sent to such a pad (built).
- **The lines are written so,** as in the `aitree.txt` of build 54 (built):

  ```text
  padammo ZenAmmo
  padammo ZenAll
  padammo *Ammo
  padammo *Zen
  padsolo *Zen
  padsolo *Ammo
  ```

  The first `padammo` or `padsolo` line of your file replaces the built-in list of that word. So write out every line
  you want to keep.

| Line | Default | Means |
|---|---|---|
| `set tree.budget` | 8 | AI looked at in one frame |
| `set tree.scripthold` | 30 | seconds the rules stay away after `Clear` or `Retreat` |
| `set pad.range` | 1500 | metres to a pad |
| `set flag.range` | 2500 | metres to the flag |
| `set tree.heal.full` | 0.95 | healed: starts up again |
| `set tree.heal.stall` | 10 | seconds on a pad without a gain, then it gives up |
| `set tree.heal.bar` | 60 | seconds such a pad stays closed to this AI; twice as long at each repeat, up to 8 times, until it is healed |
| `set tree.heal.travel` | 120 | seconds on the way, then it gives up |

`tree.heal.hitwake` stands in the file too, but the game no longer reads it: changing it does nothing (built).

### When nothing happens

- Look in the log for `AISYSTEM: tree in use`. It names the file, the number of rules and of errors.
- Has your script given the AI an order? Then the rules are silent (`ai.md`, section 2).
- Is `orderFreq` in the `Pilot` block? It is how often the AI looks at the rules.
- Flyers and drones have no rules.

## 2. `aiutility.txt`: how it fights

Each maneuver gets points, and the highest number wins. A line of the built-in file:

```text
term circle 1.0   detected lin 1 0   skill lin 0.4 0.6
```

In words: circling is worth 1.0, times 1 when I am not detected and 0 when I am, times 0.4 for a beginner up to 0.6 for a
veteran.

| Word | Means |
|---|---|
| `term MANEUVER WEIGHT FACT lin A B ...` | adds points: the weight times each curve |
| `FACT lin A B` | A when the fact is 0, B when it is 1, a straight line between |
| `mult MANEUVER ...` | multiplies the finished sum by the curve of one fact |
| `set NAME NUMBER` | one value |

**What `mult` is for:** it can switch a maneuver off. In the built-in text one is 0 when the target is out of range, so
nobody chooses `snipe` then (built).

**A small file of your own** makes beginners slower on the trigger, and nobody rams:

```text
set react.max 1.5
term ram 0.0
```

```
$AI::CurveFile = "mycurves.txt";
```

- **The first `term` or `mult` line for a maneuver removes all built-in lines of that maneuver.** To change one line of
  `snipe`, copy them all from the `aiutility.txt` that comes with the game.
- **A value your new file does not name keeps what the last file gave it.** Write all values, or restart the server.
- An AI with no ammunition and no charge rams whatever the file says.

**Maneuvers:** `circle`, `flank`, `snipe`, `ram`, `strafe`, `straight`, and `retreat`.

**Facts,** each from 0 to 1: `skill`, `aggr`, `underfire`, `targeted`, `detected`, `facing` (the target's nose points at
me), `crowd` (0 for the first attacker of the target, 1 from the third on), `health`, `armed`, `tgthealth`, `tgtarmed`,
`range`, `inrange`, `tgtvehicle`, `snipebonus`, and from the squad `called`, `outnumbered`, `flankside`.

| Line | Default | Means |
|---|---|---|
| `set commit.time` | 5 | seconds a maneuver is kept |
| `set commit.bonus` | 0.05 | points for the running one |
| `set react.max` | 0.8 | seconds a beginner holds fire after a new target |
| `set bb.called` | 2.0 | points for the squad's target |
| `set bb.crowdcap` | 4 | squad members on one target before it counts as full; 0 = no limit |
| `set bb.crowdpen` | 1.5 | points a full target loses |
| `set bb.refresh` | 1.5 | seconds between two looks at the squad |
| `set bb.radius` | 500 | metres for counting friends and enemies |
| `set bb.flank`, `set bb.snipeside` | 1.5, 0.5 | points for a place on the own side of the target |
| `set bb.outsnipe` | 0.15 | how much more an outnumbered AI likes sniping |
| `set im.norm` | 2.0 | how much danger counts as full |
| `set im.maxrange` | 1500 | the longest reach of an enemy that is counted, in metres |
| `set q.threat` | 1.0 | weight of a safe place for snipers and flankers |
| `set cover.rmin`, `set cover.rmax` | 150, 400 | how far off a hiding place may be |
| `set cover.hidden` | 2.0 | weight of being hidden there |
| `set cover.stuck` | 20 | metres of progress asked for in three seconds; 0: never give a place up |

The `bb.` lines are not in the file that comes with the game; it reads them all the same.

## 3. `editAINet`: the networks of the old AI

`editAINet("turretFire.ai");` opens Dynamix's own editor for the files that steered the AI of 1999 (run, build 50 on;
under Wine, not yet on Windows 10 or 11). It is for turrets above all: with the new AI on, the maneuver and retreat
networks of Hercs and tanks are not asked.

1. Work in a copy of the game folder. The game must run in a window or in the frameless full screen.
2. Type the command in the console. It is refused on a dedicated server.
3. Change a number, press Enter, then File, Save.
4. Quit the game and start it again.
5. Type the command again. The line must now name your own file:
   `editAINet: turretFire.ai, 6 boxes, read from .\turretFire.ai`

**Example:** turrets that hold their fire (built). In the box `Fire` change the last number from `1.0000` to `0.25`: a turret
fires when the result is above 0.5.

- Do not rename boxes or the states in them. There is no undo. An added or removed arrow sets numbers of a box back.
- The changed file belongs on the machine that hosts. To undo it, delete it and restart.
- Do not use the editor on a machine that is hosting for others: the game stands still while its Save window is up.

## 4. Not known

- How a `mult` line is written in full, and whether there are curves other than `lin`.
- The names and limits of the other numbers. The pad visit, the aim, the retreat and the choice of a firing place use more
  than the tables above show. The head of the `aitree.txt` that comes with the game lists more.
