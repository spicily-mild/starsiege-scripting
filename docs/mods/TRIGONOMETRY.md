# TrigonometryStdLib

TrigonometryStdLib, the "Trigonometry Standard Library", is one script file of ready-made maths functions by
Com. Sentinal [M.I.B.]. You load it into your own script and call the function you need: to put things in a circle,
to turn an object toward another, or to work out a direction.

It is for people who write scripts. It is not a game mode: nothing happens until a script calls one of its functions.
You do not need to remember any trigonometry: the few ideas it takes are explained below.

## Before you start

**Two things to know before you use it:**

- `getAngle()` gives no answer when the target is due north. The fix is in [Known problems](#known-problems).
- Its angles are not the game's headings. You take 90 away, as [Angles and headings](#angles-and-headings) shows.

All of this was read in the scripts, not checked in a running game. You can skip **Evidence and details** on a first
read. The rules of the language are in [`BASICS.md`](../BASICS.md).

**Words used on this page**

| Word | Meaning |
|---|---|
| function | a named piece of script. You run it by writing its name and brackets: `sin(30)` |
| argument, return | an argument is a value you put between the brackets. To return is to hand back a value |
| library | a file of functions made for other scripts to use |
| `exec` | the command that loads another script |
| global, local | variables. `$global` is seen by every script, `%local` only by the function it is in |
| x, y, z | a place on the map: x grows to the east, y to the north, z upward |
| degree, radian | two units for an angle. A full turn is 360 degrees or about 6.28 radians |
| heading | which way an object faces |
| vehicle ID | the number of a vehicle in the game |

**On this page**

- Start: [the ideas behind it](#the-ideas-behind-it), [the files](#the-files), [installing it](#installing-it)
- Use: [the functions](#the-functions), [angles and headings](#angles-and-headings),
  [using it in a script](#using-it-in-a-script),
  [what the game offers by itself](#what-the-game-offers-by-itself)
- Take care: [what it costs](#what-it-costs),
  [names it shares with other scripts](#names-it-shares-with-other-scripts), [known problems](#known-problems)
- More: [techniques worth knowing](#techniques-worth-knowing), [credits and sources](#credits-and-sources),
  [how we know](#how-we-know)

## The ideas behind it

**An angle says how far something is turned.** This library starts at east with 0 and counts to the
left: north is 90, west 180, south 270.

**Degrees and radians are two rulers for the same thing.** 180 degrees are about 3.14159 radians.

**Cosine and sine turn an angle into a place.** Imagine a circle with a radius of 1 meter. Walk from its middle to its
edge, in the direction of the angle:

- the cosine says how far east you went. A negative number means west;
- the sine says how far north you went. A negative number means south.

For a circle of 100 meters you multiply both by 100. At an angle of 30 degrees you end 86.6 meters east and 50 meters
north of the middle.

## The files

The library is not included with this document.

| File | What it is | Found in |
|---|---|---|
| `TrigonometryStdLib.cs` | the library, version 2.1 | `TrigonometryStdLib.zip`, on its own |
| the same file | the same version | the M.I.B. map packs 6 and 6.1 |

**Take version 2.1.** The author's news of 29 June 2001 says that it repairs errors in `sin()`. In an older copy, check
that `sin(270)` gives -1.

| Version | Date | What is different |
|---|---|---|
| no number | 9 February 2001 | in M.I.B. Map Pack 5. `sin()` and `cos()` search through long lists of conditions |
| 2.0 | not known | known only by name |
| 2.1 | 29 June 2001 | `sin()` and `cos()` look the answer up in a table |

<details>
<summary>Evidence and details</summary>

```
0d7311fdaef8881431694099133cdd29d031b9fd581e26c811bdbb526dd329b2  2.1, 70,657 bytes, CR LF line ends
b9ad906a80f847bf000a9339661701089f63bd6ea15b9287843a0c6e4c0ed0c4  2.1, 67,327 bytes, LF line ends
3968f9f7dc9c792c5e5dbfc1194c26ac0dab956123de10333bfebbd36fe5cb5a  no number, 107,379 bytes
```

- The dates are those of the files inside the zips.
- The two copies of 2.1 have the same text. The one with LF line ends is in ^TFW^ Wilzuun's script collections.
- The M.I.B. website's news of 06/29/01: "recently discovered bugs dealing with the sin() function".
- The same news says that HercBoost had the same functions and was repaired with it. HercBoost 2.0 has one wrong entry,
  `$sin270 = 1;`, and 2.1 has `-1`. Version 2.0 of this library probably had the same error; no copy of it was seen.
- A forum post by `eye` of 21 April 2008 names version 2.0 as the one with the errors, and calls 2.1 "much more
  efficient (less lag)".
- In the version with no number, `sin()` and `cos()` give the same results as in 2.1, calculated from the code for
  every quarter of a degree from -360 to 720. So the errors that were repaired are not in that file. All its other
  functions have the same code as in 2.1.

</details>

## Installing it

There is no readme with the file alone. The readme of M.I.B. Map Pack 5 has a short section on it, which these steps
follow. The folder is where a map script and its libraries are kept.

1. Put `TrigonometryStdLib.cs` into the `multiplayer` folder, beside your map's script.
2. Load it near the top of your script, after the game's own libraries:

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("TrigonometryStdLib.cs");
```

3. Call its functions inside your own functions, below that line.

**The machine that runs the script needs the file.** For a map script that is the server. For a script that runs on a
player's own computer it is that player.

**You may copy single functions instead.** The readme allows it: "just copy the commands you need". Copy what the
function calls as well:

| To use | Copy these too |
|---|---|
| `sin()`, `cos()` | `adjustAngle()`, `round()` and the lines `$sin0` to `$sin360`, `$cos0` to `$cos360` |
| `tan()`, `cot()`, `sec()`, `csc()` | `sin()` and `cos()` with all they need |
| `getAngle()` | `getVector()` and `getVector2()` to `getVector9()` |
| `raiseToPower()` | `isInteger()`, `round()` |
| `simplifyAngle()` | `adjustAngle()` |

The other functions need nothing else.

<details>
<summary>Evidence and details</summary>

- The readme says the file "must be included with your map as a download". For a server's script on stock terrain,
  players do not need the map's files: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".
- `VirtualHud.cs` by PlagueDog, a script for the player's own screen, loads it with `exec(TrigonometryStdLib);` [C].

</details>

## The functions

**Angles go into `sin()`, `cos()` and their relatives in degrees.** Only `degToRad()` and `radToDeg()` have to do with
radians.

### Sine, cosine and their relatives

All six take an angle in degrees, of any size, also negative. They return a plain number.

| Function | Returns | Example |
|---|---|---|
| `sin(%angle)` | the sine, from -1 to 1 | `sin(30)` is 0.5 |
| `cos(%angle)` | the cosine, from -1 to 1 | `cos(60)` is 0.5 |
| `tan(%angle)` | sine divided by cosine | `tan(45)` is 1 |
| `cot(%angle)` | cosine divided by sine | `cot(45)` is 1 |
| `sec(%angle)` | 1 divided by the cosine | `sec(60)` is 2 |
| `csc(%angle)` | 1 divided by the sine | `csc(30)` is 2 |

**They know whole degrees only.** The angle is rounded first, so `sin(30.4)` is the same as `sin(30)`.

**Four of them have angles without an answer**, because they would divide by zero: `tan()` and `sec()` at 90 and 270,
`cot()` and `csc()` at 0 and 180.

<details>
<summary>Evidence and details</summary>

All figures here are calculated from the code, not run in the game.

- The two tables hold the right value for every whole degree from 0 to 360, to six decimals.
- Between whole degrees the result is off by at most 0.0087. That puts an object up to 0.9 meters wrong on a circle of
  100 meters, and up to 9 meters wrong on one of 1,000 meters.
- `sin(10.5)` gives the sine of 11, which is 0.190809. The true value is 0.182236.
- `tan()` is poor near 90 and 270: `tan(89.4)` gives 57.29, and the true value is 95.49.
- The game gives `+INF` for a division by zero [R, 1.004].

</details>

### Direction and distance

| Function | Arguments | Returns |
|---|---|---|
| `getAngle(%x1, %y1, %x2, %y2)` | two places. The first is where you look from | the direction to the second, in whole degrees |
| `getVector(%deltaX, %deltaY)` | how far east and how far north | the same direction |
| `getHypotenuse(%deltaX, %deltaY, %deltaZ)` | the differences in x, y and z. The third may be left out | the straight distance, in the unit you put in |
| `getOtherSide(%hypotenuse, %side)` | the long side and one short side of a triangle with a square corner | the other short side |

For example, `getAngle(0, 0, 100, 100)` is 45: north-east. `getHypotenuse(30, 40)` is 50.

In `getOtherSide()` the first number must be the larger one.

**`getAngle()` has gaps and is less exact near north and south:** see [Known problems](#known-problems).

<details>
<summary>Evidence and details</summary>

- `getVector()` returns whole degrees from 0 to 359. Calculated from the code, it is within about 0.6 degrees of the
  true direction, except close to north and south.
- Between 89 and 90 it always says 89, between 90 and 91 always 91. The error there reaches almost 1 degree. South is
  the same: 269 and 271.
- `getVector2()` to `getVector9()` are the rest of `getVector()`. Do not call them yourself.

</details>

### Tools for angles

| Function | What it does | Example |
|---|---|---|
| `degToRad(%degrees)` | degrees to radians | `degToRad(90)` is about 1.5708 |
| `radToDeg(%radians)` | radians to degrees | `radToDeg(1.5708)` is about 90 |
| `adjustAngle(%angle)` | brings degrees into the range from 0 to below 360 | `adjustAngle(-90)` is 270 |
| `simplifyAngle(%angle, %axis)` | how many degrees an angle is away from the east-west line | `simplifyAngle(210)` is 30 |
| `pi()` | returns 3.14159 | |

`simplifyAngle()` with `"y"` as the second argument measures from the north-south line. Its results are from 0 to 90.

`adjustAngle()` takes off or adds 360 again and again until the angle fits. Keep a counter that grows forever from
reaching huge numbers.

### Plain arithmetic

These take and return plain numbers.

| Function | What it does | Example |
|---|---|---|
| `round(%number)` | to the nearest whole number | `round(2.5)` is 3, `round(-2.7)` is -3 |
| `abs(%number)` | takes the minus sign away | `abs(-5)` is 5 |
| `square(%number)`, `cube(%number)` | multiplies a number by itself, two or three times | `square(5)` is 25, `cube(2)` is 8 |
| `raiseToPower(%number, %exponent)` | the exponent is a whole number, also a negative one; others are rounded | `raiseToPower(2, 10)` is 1024 |
| `isInteger(%number)` | is it a whole number? | true or false |
| `getAverage(%num1, %num2)` | the average of 2 to 10 numbers | `getAverage(1, 2, 6)` is 3 |

An exact half below zero goes toward zero: `round(-2.5)` is -2.

## Angles and headings

The game's own headings and the angles of this library start at different places. Both grow to the left.

| Direction | Library's angle | Game's heading |
|---|---|---|
| east | 0 | -90 |
| north | 90 | 0 |
| west | 180 | 90 |
| south | 270 | 180 |

So there are two rules:

- **From an angle to a heading, take 90 away:** `%heading = %angle - 90;`
- **From a heading to an angle, add 90:** `%angle = %heading + 90;`

**The commands use two units:**

| Command | Unit |
|---|---|
| `setPosition(%object, %x, %y, %z, %heading)` | takes degrees |
| `getPosition(%object, d)` | gives degrees |
| `getPosition(%object, rot)` | gives radians |

With `d` you need no conversion. With `rot`, use `radToDeg()`. Many old scripts do that.

A vehicle that a player drives keeps its heading when a script moves it with `setPosition()`. Vehicles that the script
made, and other objects, do turn.

<details>
<summary>Evidence and details</summary>

- `setPosition()` takes degrees; `getPosition()` with `rot` gives radians and with `d` degrees [R, 1.003r and 1.000].
- Set to 90, a heading reads 1.570796 with `rot` [R, 1.003r and 1.000].
- Heading 0 faces north: `BoostStdLib.cs` moves a vehicle at heading 0 toward greater y [C].
- A player's vehicle keeps its heading [R, retail 1.000 server, 1.003r and 1.000 clients].

</details>

## Using it in a script

The four examples are from scripts that use this library, or that carry copies of its functions.

### Put things in a circle

^TFW^ Wilzuun's `circleStdLib.cs` works out the place of each thing with two short functions. This is the first one:

```
function positionX(%numItems, %thisNum, %radius)
{
    %alpha = 360/%numItems; // angle between the elements
    %angle = %alpha * %thisNum; // angle for N element
    %x = %radius * cos(%angle); // X coordinates
    return %x;
}
```

`positionY()` is the same with `sin()`. The file does not load the library itself: your script must.

The script adds the middle of the circle to both. With 4 things on a circle of 100 meters, number 0 stands 100 meters
east of the middle, number 1 north, number 2 west, number 3 south.

Count from 0 to one less than the number of things: number 4 would stand on number 0. Above 360 things, some share a
place, because the library knows whole degrees only.

### Turn an object toward another

In Col. Stormtrooper MIB's `DM_The_Crowd.cs`, a person on the map turns to the player who scans them. `%d` is the
person, `%r` the player's vehicle:

```
   %x1 = getPosition(%d, x);
   %y1 = getPosition(%d, y);
   %z1 = getPosition(%d, z);
   %x2 = getPosition(%r, x);
   %y2 = getPosition(%r, y);
   %zrot = getAngle(%x1, %y1, %x2, %y2) - 90;
   setPosition(%d, %x1, %y1, %z1, %zrot, 0);
```

The object that turns comes first in `getAngle()`. The `- 90` makes a heading of the angle. If the player is due
north, add the fix from [Known problems](#known-problems).

### Move something forward

`BoostStdLib.cs`, also by Com. Sentinal [M.I.B.], moves a vehicle 10 meters the way it faces:

```
      %hypotenuse = 10;
      %rot = getPosition(%vehicleId, rot);
      %angle = RadToDeg(%rot);
      //Not sure exactly why I need to add 90 degrees, but it works
      %xOffset = cos(%angle + 90) * %hypotenuse;
      %yOffset = sin(%angle + 90) * %hypotenuse;
```

The offsets are then added to the vehicle's x and y. The table in [Angles and headings](#angles-and-headings) shows
why the 90 is needed: headings start at north, the library's angles at east.

### Distance or direction between two vehicles

**For the distance you do not need this library.** The game has a command for it: `getDistance(%vehicle1, %vehicle2)`,
in meters.

`getHypotenuse()` is for places that are not objects. dun_Starscaper's `PPcampaignStdLib.cs` measures from the player
to the place where a drop pod lands; `%arg1` and `%arg2` are its x and y:

```
%dist= getHypotenuse(getPosition($Player,x)-%arg1,getPosition($Player,y)-%arg2);
```

**For the direction, use `getAngle()`.** The `quickchat.cs` in `SentsQchats.zip` tells the player where the target is:

```
         %angle = getAngle(%x1, %y1, %x2, %y2);
         %dir = getDirection(%angle);
```

`getDirection()` is that script's own function. It turns the angle into a word such as `"E"` or `"NE"`.

## What the game offers by itself

| You need | The game's command |
|---|---|
| a square root | `sqrt()` |
| the whole part of a number | `floor()` |
| the distance between two objects | `getDistance(%a, %b)` |
| a heading in degrees | `getPosition(%object, d)` |

The game has no command for sine, cosine, rounding or absolute value. That is the gap this library fills.

`floor()` cuts toward zero, so `floor(-2.7)` is -2. The library's `round()` allows for that and gives -3.

## What it costs

- **Loading:** the file is about 70 KB and makes 722 globals. By the measure in [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md) they take
  about 65 KB of memory, until the game is closed. A second load makes no new ones.
- **`sin()` and `cos()` are cheap:** each makes two short function calls and one look-up.
- **`getAngle()` is slow for some directions.** It goes through up to 180 conditions, one after another. Avoid it for
  many objects many times a second.

<details>
<summary>Evidence and details</summary>

- The search starts at due east and due west. It ends just north of west and just south of east: directions there take
  all 180 conditions, spread over nine functions.
- About 90 bytes for each new global name [E; R, 1.003r].

</details>

## Names it shares with other scripts

**It hooks into nothing.** It defines no callback (a function that the game calls), changes no setting and writes no
file.

**But its names are plain words**, such as `abs`, `round` and `sin`. When two scripts define the same name, the one
loaded last wins, for every script. These do so:

| Function | Another file that defines it | The difference |
|---|---|---|
| `sin()`, `cos()` | `DF_RemoteLib.cs` by Dangerfreak | takes a heading in radians: `sin(0)` is 1 there. Rough values |
| `sin()`, `cos()` | `alignedFly.cs` by ][)ull | wants a step number in its own short table |
| `sin()`, `cos()` | `objlib.cs` by [OF]Pincushion | none that matters: degrees, rounded |
| `round()` | `Harvest_StdLib.cs` by ][)ull | the same purpose, another way |
| `abs()` | `GLUtil.cs` by {GotLag?} | the same purpose, another way |

So do not load `DF_RemoteLib.cs` or `alignedFly.cs` in a script that uses this library's `sin()`.

Many maps carry copies of single functions. Most of these have the same code and do no harm.

**Do not name a function or a global of your own like one of the library's.** That includes `$sin0` to `$sin360`
and `$cos0` to `$cos360`.

<details>
<summary>Evidence and details</summary>

- `alignedFly.cs` also fills a table named `$Sin[00]`, `$Sin[01]` and so on. Capital letters make no difference in a
  name, and the entries from 10 up are the same globals as this library's `$sin10` and on.
- Scripts seen for this page that define the names, and how many have the library's own code: `adjustAngle()` 45 of 45,
  `radToDeg()` 43 of 45, `getAngle()` 12 of 12, `sin()` and `cos()` 9 of 12, `round()` 65 of 76, `abs()` 29 of 96.
- `DF_RemoteLib.cs` counts from north, as a heading does. Its `sin()` and `cos()` are straight-line estimates.

</details>

## Techniques worth knowing

**A table can take the place of a calculation.** The game has no sine. The library writes all the answers into globals
once, and the function only looks one up:

```
function sin(%angle)
{
   %angle = round(adjustAngle(%angle));
   return $sin[%angle];
}
```

The table stands below the functions, one line for each degree. It begins like this:

```
$sin0 = 0;
$sin1 = 0.017452;
```

`$sin[%angle]` and `$sin1` are the same variable when `%angle` is 1. The same works for anything you can list
beforehand, such as a price for each vehicle.

`adjustAngle()` brings the angle into one full turn first. So the caller may pass -90 or 725, and the table stays short.

## Known problems

### No angle for due north

**When the second place is exactly north of the first, `getAngle()` returns nothing.** It should return 90. With
`- 90` behind it, "nothing" counts as 0, so an object turns to -90: east, not north. In the same way, `getDirection()`
in the quick chat example answers `"E"`.

This can happen easily: on a circle, or with objects placed at round numbers, two things often have the same x.

^TFW^ Wilzuun met it too and wrote in `sphereStdLib.cs`: "For what ever magical reason, 90 degrees always comes up as
a blank string." The scripts repair it afterwards:

```
if (%zRot == "") %zRot = 90;
```

**A safer way is to ask before you call.** This is a proposal, from no known script and not run:

```
if (%x1 == %x2)
{
   if (%y2 > %y1) %angle = 90;
   else %angle = 270;
}
else %angle = getAngle(%x1, %y1, %x2, %y2);
```

It covers due south too, and gives 270 when both places are the same. There is no
direction to find then.

<details>
<summary>Evidence and details</summary>

- `getVector()` first divides the y difference by the x difference. With an x difference of 0 the result is infinite,
  so the condition `%tan >= 42.963107` in `getVector5()` is met. Inside it, only an x above or below 0 sets the angle.
- The branch written for this case, `else if(%deltaX == 0)`, stands below that one and is not reached for due north.
- If the game read the infinite value as 0 in a comparison, the first condition of `getVector()` would be met. The
  result would be empty as well.
- For due south the division gives a negative infinite value. Read as such, it reaches the right branch and gives 270.
  How the game compares it is not known.
- Whether `%zRot == ""` is also true for an angle of 0 (due east) is not known. The proposal does not depend on it.

</details>

### `abs()` and `getVector()` do not say `return`

`abs()` works out its answer but has no `return` line. `getVector()` passes the work on to `getVector2()` in the same
way. They rely on the game to hand back the last value it worked out.

**In your own copy of `abs()`, add `return %answer;` as the last line.** That is safe in every case.

<details>
<summary>Evidence and details</summary>

- Without that behaviour of the game, `getAngle()` would be empty for most directions. Com. Sentinal's `SS_HyperBall.cs`
  and Wilzuun's scripts use it for all directions, and Wilzuun notes only the one gap [C].

</details>

### Do not copy `FaceObject.cs`

`FaceObject.cs`, in ^TFW^ Wilzuun's map tool kit, offers `setFaceAngle()` to turn one object toward another. It cannot
work as written: it reads both places from the same object, and its `setPosition()` line names no object. Use the code
of `DM_The_Crowd.cs` above.

## Credits and sources

The library is by Com. Sentinal [M.I.B.].

| Script used here | Author |
|---|---|
| `DM_The_Crowd.cs` | Col. Stormtrooper MIB |
| `circleStdLib.cs` 3.0, `sphereStdLib.cs` | ^TFW^ Wilzuun |
| `BoostStdLib.cs` 2.1 (HercBoost), `SS_HyperBall.cs` | Com. Sentinal [M.I.B.] |
| `PPcampaignStdLib.cs` (Post-Prometheus) | dun_Starscaper |
| `VirtualHud.cs` | PlagueDog |
| `quickchat.cs` in `SentsQchats.zip` | Raven; changed by Sentinal |

`HunterStdLib.cs` by dun_Starscaper loads the library too, to scatter flags around a wreck: [`HUNTER.md`](HUNTER.md). HercBoost has a
page of its own: [`HERCBOOST.md`](HERCBOOST.md).

<details>
<summary>Evidence and details</summary>

- Read whole: `TrigonometryStdLib.cs`, `circleStdLib.cs` and `VirtualHud.cs`. The other scripts were read only where
  they use or define these functions.
- Documents: `MIB_MapPack5_Readme.txt`, the M.I.B. website's news page, and the forum post named above.

</details>

## How we know

What this page says a function does was read from its code. The results were calculated from the code outside the
game, with a copy of the functions in another language. Nothing was checked in a running game for this page.

| Tag | Known from |
|---|---|
| none | the code of `TrigonometryStdLib.cs`, unless another source is named |
| [C] | a community script, credited by handle |
| [R, version] | a run of that version of the game |
| [E] | a reading of the game's program |

The facts tagged [R, version] and [E] are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md) and the command reference that goes with
it.
