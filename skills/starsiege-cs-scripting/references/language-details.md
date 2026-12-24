# The language: the fine print

**Home of:** every case behind the language rules of `SKILL.md` section 1: bare words, names of your own, tags,
comparisons, number text, `return;` outside a function, and the forms that lose the rest of a file. **Not here:** the
rules themselves (`SKILL.md`, section 1); dot-operator variables (`dot-operator-variables.md`).

## Bare words can change case

**Bare words are strings, and one given as a value can come back in another case:** `%v.mark = a;` read back `A`, and
the bare word `F3` passed as an argument arrived as `f3` [R, 1.004 and 1.000]. The game keeps one table of every name
it has met and compares without case, so a bare word takes the spelling met first, by any script [E]. Names are still
found; only text that is printed, saved or compared with case changes. Quote the word (`"a"`) to keep its spelling.

## Names of your own

**Give your own functions and `$globals` a prefix,** a short string at the start of the name itself, above all in a
library: `my_getKills()`, `DM_getKills()`, `$DM_herc1` next to `$TDM_herc1`. A reader can then trace each name to its
file and spot a mixed-up name at once, and a name of yours never replaces a library's function or an engine command by
accident (the later definition wins: `SKILL.md` 1.2).

- In a test, use descriptive names. A shipped script may use short ones, since every name costs disc space and parsing
  on the slow engine, but keeps them descriptive and distinct from every retail name: abbreviate, keep the prefix.
- Why it matters to a reader: a game mode's names come from files several `exec()` calls deep, and a name that could be
  another script's, or the game's, sends the reader through every file of the chain.
- The case: SQCGen 3.1 passes `say()` the words `"MyTeam"`, `"MyTarget"` and `"MyTeamMyTarget"`, where stock
  `quickchat.cs` lists `"Team"`, `"Target"`, `"TargetTeam"`: nothing shows whether such a word is the game's or the
  script's own [C].
- No rule is set for dot-operator variable names, Script Class names or object names (`SKILL.md` 1.2).

## Tags

**A tag is defined once; the first text stays.** Defining its id again prints `Error: id <id> already defined to a
tag.` (the id without its leading zeros: `09900001` printed `9900001`), and no command removes or replaces a tag [R,
1.000 and 1.003r]. Functions and `$globals` are the opposite: the later definition wins.

- **Never define a tag with id 0:** "Darkstar relies on the fact that SimTag id zero is never defined" (Dynamix's note
  at the top of `sim.strings.cs`) [S].
- **Execute a file of tags once per session,** under a `$global` guard, before the files that use it. ShatteredStar's
  Tarazedi mod (`gseTarazedi.zip`) runs its tag files so, before its data files: `datGSE.cs` has `function
  initGhostsStarsiegeExpansionStrings(){ if( $initGSEstrings != true ){ $initGSEstrings = true; exec( "gse.Strings.cs"
  ); exec( "gsIM.Strings.cs" ); exec( "gseSound.cs" ); } }`, called before its `exec( "datWeaponTarazedi.cs" );` lines
  [C]. Tag lines may also stand in an `if` block themselves: stock `gui.strings.cs` defines `IDSTR_CD_INSERT_1` in both
  branches of an `if`/`else`, of which one runs [S].
- **A stock tag's text changes only by being the first definition:** a loose `sim.strings.cs` in the game folder is
  executed by stock `console.cs` at start-up instead of the copy in `scripts.vol` (Tarazedi MOD, ShatteredStar;
  `cure.zip`) [S, C]. A mod's own text takes new tags of its own (Tarazedi's later `gSim.Strings.cs`) [C].
- Stock `sim.strings.cs` holds the component description tags too: `IDCSPEC_SHL_HUM2 = 00303102, "Protection Factor
  ...";`, used by stock `datShield.cs`'s `shieldInfo1` line [S, stock 1.004].
- **Ids starting `09` are used by no stock or corpus tag;** a tag `IDMY_TAG = 09900001` worked like a stock one [R,
  1.000 and 1.003r]. Not known: any meaning of an id's range to the engine.

## Comparing with `true`, `false` and numbers

- **Against `true` or `false`, text and a bare number answer differently** [R, 1.000, 1.003r and 1.004]. Text (quoted,
  or held in a variable): `%x == true` agrees with `if (%x)` except for `"1abc"` (`if` true, `== true` false); `"5"`,
  `"-1"`, `"2"`, `"0.5"` and `"True"` are `== true`, `"0"` and `"False"` are `== false`, and `"abc"` and `""` are
  neither. A bare number goes by the number rule below, `true` counting as 1: the bare `1 == true` is true, the bare
  `5 == true` false. Text against the word `True` or `False` (any case) is compared as on/off [E]. `if (%x)` avoids
  the question.
- **With a number literal or arithmetic on one side, text is read as its leading number, else 0:** `"1abc" == 1`,
  `"abc" == 0`, `"1e3" == 1000` true, `"0x10" == 16` false; `"1abc" + 0` is 1, `" 5" * 2` 10. So `%name == 0` is true
  for any non-numeric name. To force a text comparison, append the same character to both sides: `%a @ " " == %b @ "
  "` [C; R, 1.004, 1.003r and 1.000].

## Number text

**A computed number is kept as text of 6 significant digits:** `12288.123456 + 0` is `12288.1`, `1234567 + 0` is
`1.23456e+06` [R, 1.004, 1.003r and 1.000].

- 1.004 and 1.003r cut the number off after the sixth digit (`0.1 + 0.2` is `0.299999`); retail 1.000 rounds it (`0.3`) [R, all three].
- A bare number is cut so when assigned (`%x = 12288.123456;` holds `12288.1`); quoted text keeps every digit until
  arithmetic touches it [R, all three].
- Positions keep more: `12288.5` is read back exactly [R, all three].
- A whole result reads with no point (`"1e3" + 0` is `1000`) [R, all three]; 999,999 is written in full [R, 1.003r].
  Rounding and fixed places: `patterns.md` 7.

## `return;` outside a function

**At the top level of a file `return;` skips the rest of that file:** nothing below it runs, and no function below it is
defined [C, not run]. Two authors use it, inside an `if`: Starsiege Nova's `Nova_OpenGL.cs` on a dedicated server, `if
($cargv1 == "-s") { return; }`, and dangerfreak's remotelib, `if (strLen($rc_version)>1) { return; }`, so that a file
`exec`ed again does not set its values anew.

## Forms that lose the rest of a file

**Save a script as plain ANSI text, typed in Notepad.** Script text copied out of a Word document (`.doc`) into Notepad
and saved as a `.cs` file is broken when it runs: the document's curly quotes (`“ ”`) are not the language's `"`, and a
file saved as Unicode or UTF-8 starts with a mark the language does not have. Rock's server admin guide says the same:
"Do NOT cut and paste it from this document ... you will get syntax errors", "edited with Notepad. Do not use WordPad
either" [C].

- A curly quote (as cp1252 or as UTF-8 bytes) is a syntax error at its line (`Line: 2 - SYNTAX ERROR.`): the line above
  it runs, nothing below [R, 1.004, 1.003r and retail 1.000].
- A UTF-8 mark at the start is a syntax error at line 1: nothing of the file runs [R, the same three].
- A file saved as UTF-16 (Notepad's "Unicode") runs nothing and prints no error at all [R, the same three].
- `exec` returns `True` for every one of them: `True` does not say the file ran [R, the same three].
- Not run: a curly quote inside a `"..."` string. Not known: whether a word processor changes a doubled backslash
  (`\\`). No script of the corpus has any of these forms; `cs_lint.py` reports all three.
- **Leave out the letter ÿ (byte 255, Alt-0255), in comments too:** dun_Starscaper found that it "causes a syntax error,
  even commented out" (`PPcampaignStdLib.cs`) [C; not run]. `cs_lint.py` does not report it.

**A file that ends in stray bytes after its last line end** prints `<file> Line: N - SYNTAX ERROR.`, with N the line of
those bytes, and everything above it runs (`exec` returns `True`) [R, retail 1.000]. A file pulled out of a `.vol` by the
usual extractors keeps the volume's padding, one to three bytes (174 files of the corpus end so). The error line costs
such a file nothing, but anything added below the bytes is lost: remove them before appending to the file (the first
syntax error ends the file, below). `cs_lint.py` warns of the bytes.

**These lose the rest of the file too** (`Line: N - SYNTAX ERROR.`; the function the line is in is lost, `exec` still
returns `True`) [R, 1.000]: `echo("a", );`, a bare `{ }` block at file scope, `if (1 == 1);`, `;;`, and an `else` with
no `if` before it, in both corpus forms, `%i = 5; else if (%i < 9) { ... }` and `if (1) { else { ... } }`.

- So Gen. Powio's PowiUps `ItemStdLib.cs` v1.7.1 (line 88, `%i=randomInt(1,32);` then `else if(%i<9)` in
  `structure::onScan()`) loads nothing from that function on; the same form is in `ATR1_BridgesSS.cs:147` and
  `IHI_HELL.cs:48` [C; the files themselves not run].
- In `eval` or `schedule` text the error prints when the text runs, and the caller goes on [R, 1.003r and 1.000].
- `echo hello;` declares an object of class `echo`: `Unknown class echo`, and the file goes on [R, 1.003r and
  1.000].
- `set X y` and `alias a "b"` (the older console form in `ted.vol`'s scripts) are syntax errors in an `exec`'d file
  [R, 1.004, 1.003r and 1.000].

## 23 `if` conditions at most

**A chain or a nest holds 23 `if` conditions; the 24th is a syntax error** [R, 1.004 and 1.000]. In a chain `if ...
else if ...` the 24th condition, and among `if` nested in each other the 24th, is `Line: N - SYNTAX ERROR.` on its line
(an `else if` counts as one level deeper). In `eval()` text the same 24-condition chain ends the server (0xC0000005),
where a plain syntax error in `eval()` text only prints. 160 separate `if` blocks in one function load.

- Tested with a two-part condition (`((%r.first == "water") && (%r.second == "wI"))`); not run: a simpler condition, a
  mix of chain and nesting.
- Split a long chain into separate `if` blocks or functions, as the M.I.B. map `DM_Elements.cs` does with its comment
  "too many "if" checks triggers a scripting bug" [C]. `cs_lint.py` reports the 24th.
- Why [E, retail 1.000]: the parser's tables equal, byte for byte, those built from Tribes' grammar (`gram.y`), so what
  parses in Tribes 1.x parses here as far as the grammar goes (the commands differ). Its state stack holds 150 entries
  where Tribes' holds 350, and a script nested or chained deeper than that does not parse. The exe holds a message
  `Parser stack overflow`, yet no run printed it: a 24-deep chain in a file shows only `Line: N - SYNTAX ERROR.`, and
  in `eval()` text the server ended with no line [R, 1.000 and 1.004]. The grammar has no error rule, so the first
  syntax error ends the parse of the file or `eval()` text.
