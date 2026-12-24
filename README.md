# LED Baseball

An accessible Python version of the 1978 Mattel Electronics Baseball
handheld. You can play it entirely by ear. It also draws the handheld, with
its red lights and keys, for sighted players. Both play the same game by the
same rules.

It is a companion to
[LED Football](https://github.com/krperry/mattal-football).

## Start

    uv run main.py

The first run installs what it needs. You need
[uv](https://docs.astral.sh/uv/).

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

1. Press P. After 1.5, 2 or 2.5 seconds the ball comes, one light at a time.
2. Press the Space bar when it is in the strike zone, on the high notes.
3. One, two or three beeps mean a hit. Hold R to run, and let go to stop.
4. Be on a base when the fielder's light goes out and the low beat stops.
5. After three outs, press Enter to start the next half inning.

## Keys

- P: pitch
- Space bar: hit
- R or Right Arrow: run, for as long as you hold it
- Enter: the handheld's SCORE key. After three outs it starts the next half
  inning.
- S: score
- C: count of balls, strikes and outs
- B: bases
- I: inning
- G: all about the game
- K: batting numbers
- T: repeat the last message
- F1 or H: what to do now; press again for the full help page
- Escape: stop the game and open the game menu

S, C, B, I, G, K and T only tell you something. They never change the game.
In the menus, use Up and Down Arrow, Enter or Right Arrow to choose, and Left
Arrow or Escape to go back. The mouse also works.

Two keys differ from LED Football: here P pitches and R runs. So Escape
pauses, and T repeats the last message.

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

## Settings

The game remembers your choices in `%APPDATA%\LED Baseball\settings.json`.

- Sounds for blind players: on or off. When off, a game has only the
  original's sounds and no speech.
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

## Files

- `game.py`: the rules, with no sound or graphics
- `opponent.py`: the computer batter for enhanced games
- `sounds.py`: every sound, made from arithmetic
- `picture.py`: draws the handheld
- `main.py`: keys, menus, speech and sound playback
- `make_announcement.py` and `make_icon.py`: make two of the assets
- `assets/`: the help page, the announcement and the icon
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md),
[CHANGELOG.md](CHANGELOG.md), [CHECKLIST.md](CHECKLIST.md) and
[ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

No license has been chosen yet, so the usual copyright rules apply.

The original game is by George Klose and Mark Lesser. Sean Riddle recovered
its program from the chip, and hap of the MAME team worked out the processor.
Without them the original's timing could not have been measured.

This is a fan-made game and is not connected with Mattel. It contains no part
of the original program, manual or artwork.
