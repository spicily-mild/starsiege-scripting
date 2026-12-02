# The language: the fine print

What `SKILL.md` section 1 states in a line, with every case the runs showed.

## Bare words can change case

**Bare words are strings.** A bare word given as a
  value can come back in another case: `%v.mark = a;` read back `A`, and the bare word `F3` passed as an argument arrived
  as `f3` [R, 1.004 and 1.000]. The game keeps one table of every name it has met and compares without case, so a bare
  word takes the spelling met first, by any script [E]. Names are still found; only text that is printed, saved or
  compared with case changes: quote the word (`"a"`) to keep its spelling.

## Comparing with `true`, `false` and numbers

- If either side is the word `True` or `False` (any case), both sides are compared as on/off [E]. For a variable
  holding text, `%x == true` agrees with `if (%x)` but for `"1abc"` (`if` true, `== true` false); `"abc"` and `""`
  are neither `== true` nor `== false`; `"5"`, `"-1"`, `"2"` (quoted or held in `%x`) are `== true`, the bare `5 == true`
  is false, the bare `1 == true` true [R, 1.000, 1.003r and 1.004]. `if (%x)` avoids the question.
- With a number literal or arithmetic on one side, text is read as its leading number, else 0: `"1abc" == 1`,
  `"abc" == 0`, `"1e3" == 1000` true, `"0x10" == 16` false; `"1abc" + 0` is 1, `" 5" * 2` 10. So `%name == 0` is true for
  any non-numeric name. To force a text comparison, append the same character: `%a @ " " == %b @ " "` [C; R].

## Forms that lose the rest of a file

**Save a script as plain ANSI text, typed in Notepad.** Script text copied out of a Word document (`.doc`) into
Notepad and saved as a `.cs` file is broken when it runs: the document's curly quotes (`“ ”`) are not the
language's `"`, and a file saved as Unicode or UTF-8 starts with a mark the language does not have. Notepad and
WordPad save in different formats; Rock's server admin guide says the same: "Do NOT cut and paste it from this
document ... you will get syntax errors", "edited with Notepad. Do not use WordPad either" [C]. Runs of each form
`exec`'d by a server, the same on 1.004, 1.003r and retail 1.000 [R]: a curly quote (as cp1252 or as UTF-8 bytes) is
a syntax error at its line (`Line: 2 - SYNTAX ERROR.`; the line above it ran, nothing below); a UTF-8 mark at the start
is a syntax error at line 1 (nothing of the file runs); a file saved as UTF-16 (Notepad's "Unicode") runs nothing and
prints no error at all. `exec` returned `True` for every one of them: `True` does not say the file ran. Not run: a
curly quote inside a `"..."` string. No script of the corpus has any of these forms. `cs_lint.py` reports all three.

**A file that ends in stray bytes after its last line end** (a file pulled out of `scripts.vol` keeps the volume's padding, one to three bytes: 174 files of the corpus end so) prints `<file> Line: N - SYNTAX ERROR.` with N the line of those bytes, and everything above it runs: the `$global` above was set and the function above ran, `exec` returned `True` [R, retail 1.000, lab StrayLastByte: the bytes `a`, 0xE0 and `abc` after two CR LF lines]. So that one error line costs such a file nothing; `cs_lint.py` warns of the bytes.

These lose the rest of the file too: `echo("a", );`, a bare `{ }` block at file scope, `if (1 == 1);`, `;;`, and an `else` with no `if` before it, in both corpus forms: `%i = 5; else if (%i < 9) { ... }` and `if (1) { else { ... } }` (`Line: N - SYNTAX ERROR.`; the function it is in is lost, `exec` still returns `True`) [R, 1.000]. So Gen. Powio's PowiUps `ItemStdLib.cs` v1.7.1 (line 88, `%i=randomInt(1,32);` then `else if(%i<9)` in `structure::onScan()`) loads nothing from that function on, and the same form is in `ATR1_BridgesSS.cs:147` and `IHI_HELL.cs:48` [C; the file itself was not run];
in `eval` or `schedule` text the error prints when the text runs, and the caller goes on. `echo hello;` declares an object of class `echo`: `Unknown class echo`, and the file goes on [R]. `set X y` and `alias a "b"` (the older console form in `ted.vol`'s scripts) are syntax errors in an `exec`'d file [R].

**An `if` inside 23 others is the last that loads** [R, 1.004 and 1.000]: in a chain `if ... else if ...` the 24th condition, and among `if` nested in each other the 24th, is `Line: N - SYNTAX ERROR.` on its line (so an `else if` counts as one level deeper); in `eval()` text the same 24-condition chain ended the server (0xC0000005) where a plain syntax error in `eval()` text only prints. 160 separate `if` blocks in one function loaded. The run used a two-part condition, `((%r.first == "water") && (%r.second == "wI"))`; a simpler condition and a mix of chain and nesting were not tried. Split a long chain into separate `if` blocks or functions, as the M.I.B. map `DM_Elements.cs` does with its comment "too many "if" checks triggers a scripting bug" [C]; `cs_lint.py` reports the 24th. Why [E, retail 1.000]: the parser's tables equal, byte for byte, those built from Tribes' grammar (`gram.y`), so what parses in Tribes 1.x parses here as far as the grammar goes (the commands differ); its state stack holds 150 entries where Tribes' holds 350, and a script nested or chained deeper than that does not parse (the exe holds a message `Parser stack overflow`, yet no run printed it: a 24-deep chain in a file shows only `Line: N - SYNTAX ERROR.`, and in `eval()` text the server ended with no line [R, 1.000 and 1.004]); the grammar has no error rule, so the first syntax error ends the parse of the file or `eval()` text.
