# LED Baseball

An accessible Python version of the 1978 Mattel Electronics Baseball
handheld. You can play it entirely by ear. It also draws the handheld, with
its red lights and keys, for sighted players. Both play the same game by the
same rules.

It is a companion to
[LED Football](https://github.com/krperry/mattal-football).

## Start

On Windows, download the installer from the
[latest release](https://github.com/krperry/led-baseball/releases/latest) and
run it. You do not need Python or an administrator password. The installer is
not signed, so Windows may warn about it.

To run from the source code instead, install
[uv](https://docs.astral.sh/uv/) and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Practice, then Learn the sounds, then Batting practice.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## The original

Mattel Electronics sold Baseball, model 2942, in 1978. George Klose invented
it and Mark Lesser wrote its program, which fits in 896 bytes. It had 28 red
lights, four digits, four keys and a one-bit beeper.
[RESEARCH.md](RESEARCH.md) has the details and the sources.

## How to play

You bat and run the bases. The computer pitches and plays the field.

1. Press T. After 1.5, 2 or 2.5 seconds the ball comes, one light at a time.
2. Press the Space bar when it is in the strike zone, on the high notes.
3. One, two or three beeps mean a hit. Hold R to run, and let go to stop.
4. Be on a base when the fielder's light goes out and the low beat stops.
5. After three outs, press Enter to start the next half inning.

## Keys

- T: pitch, or throw
- Space bar: hit
- R or Right Arrow: run, for as long as you hold it
- Enter: the handheld's SCORE key. After three outs it starts the next half
  inning.
- S: score and inning
- C: count of balls, strikes and outs
- B: bases
- G: all about the game
- K: batting numbers
- Grave (`), the key above Tab: repeat the last message
- F1 or H: what to do now; press again for the full help page
- Escape: stop the game and open the game menu

S, C, B, G, K and Grave only tell you something. They never change the game.
In the menus, use Up and Down Arrow, Enter or Right Arrow to choose, and Left
Arrow or Escape to go back. The mouse also works.

Two keys differ from LED Football: here T pitches and R runs. Escape pauses,
and Grave repeats the last message, as it does in all the games.

## Rules

- Five innings. Visitor bats first. A game can end in a tie.
- Three strikes are an out, four balls a walk, three outs a half inning.
- Where you meet the ball decides the hit:

| Pitch | Front of the zone | Over the plate | Back of the zone |
|---|---|---|---|
| Fast ball | 2 bases | 3 bases or a home run | 1 base |
| Slow ball | 1 base | 2 bases | 1 base |
| Curve ball | 1 base | 2 bases | 1 base |

- Even a well timed swing can miss, or be caught.
- Your runners are fast, medium or slow, by chance. All of them move together.
- Caught before first base, the batter is out. Caught farther on, the leading
  runner is out.
- After a walk or a home run, hold R. Nobody can put you out.

## Kinds of games

- **Classic PRO 1:** the original's normal speed.
- **Classic PRO 2:** the original's fast speed. The ball is over 50 percent
  faster and you miss a little more often.
- **Enhanced game:** our additions. Choose the innings, extra innings, two
  more kinds of pitches, the speed, a more forgiving swing, and a computer
  opponent that bats for Home. These choices never affect classic games.
- **Practice:** endless pitches that tell you how early or late you were, hits
  to run on, every sound with its name, and a sound quiz.

One or two people can play a classic game, as on the original. Two people
take turns at the keyboard. One person bats for both teams.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### In the game

| Control | What it does |
| --- | --- |
| Directional pad or left stick, right | RUN: hold it to run, let go to stop. |
| A | Swing. After three outs: go on. |
| B | PITCH: ask for the next pitch. |
| X or Right trigger | RUN: hold it to run, let go to stop. |
| Y | All of the above. |
| Left bumper | The count: balls, strikes and outs. |
| Right bumper | The score, the inning and who bats. |
| Left trigger | Where the runners are. |
| Right stick, up and down | Choose one of these, and press the stick to do it: Batting numbers for both teams. |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices in `%APPDATA%\LED Baseball\settings.json`.

- Sounds for blind players: on or off. When off, a game has only the
  original's sounds and no speech.
- Game sounds: on or off. These are the original's sounds. When off, the
  sounds for blind players and the opening announcement do not change.
- Announcements: full, short or off
- Speakers: stereo or mono
- Volumes: master, original sounds, ball, runners, fielders, menus, announcer
- Pitch of the ball sounds: low, regular or high
- Sound delay: makes up for wireless headphones
- Display: brightness, high contrast, full screen
- Opening announcement: on, off, or play it now
- Restore the default settings

Your screen reader sets the volume of the speech.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it. Its
words are in `make_announcement.py`, which made `assets/welcome.wav`:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and "Play
ball!" as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call playball.wav

Add `--long` for the longer words. The crowd, organ and bat are made by the
script.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDBaseballSetup-<version>.exe` with Inno Setup 6. It then
deletes older installers from `dist`. The installer needs no administrator
password, and players do not need Python. If Inno Setup is not in
`C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer as above, and publishes it on
GitHub with the changelog's part as the notes. Older installers are deleted
from `dist`. Older releases stay on GitHub, and the link to the latest release
always leads to the newest. You need the
[GitHub command line](https://cli.github.com/).

## Files

- `game.py`: the rules, with no sound or graphics
- `opponent.py`: the computer batter for enhanced games
- `sounds.py`: every sound, made from arithmetic
- `picture.py`: draws the handheld
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
- `main.py`: keys, menus, speech and sound playback
- `make_announcement.py` and `make_icon.py`: make two of the assets
- `assets/`: the help page, the announcement and the icon
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md),
[CHANGELOG.md](CHANGELOG.md), [CHECKLIST.md](CHECKLIST.md) and
[ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

LED Baseball is open source under the [MIT License](LICENSE). You may use,
change and share it, as long as you keep the license text with it.

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

The original game is by George Klose and Mark Lesser. Sean Riddle recovered
its program from the chip, and hap of the MAME team worked out the processor.
Without them the original's timing could not have been measured.

This is a fan-made game and is not connected with Mattel. It contains no part
of the original program, manual or artwork.
