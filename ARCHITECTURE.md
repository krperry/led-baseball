# Architecture

The design follows LED Football: a few flat files, with the rules apart from
everything else.

| File | Job | Knows about |
|---|---|---|
| `game.py` | rules, times, chances | nothing else |
| `opponent.py` | the computer batter | `game.py` |
| `sounds.py` | makes waves with numpy | names and times in `game.py` |
| `picture.py` | draws lights, digits and menus | nothing else |
| `main.py` | keys, menus, speech, sound, settings | all of them |

## The game's state

`Game` is a small state machine:

    ready -> windup -> pitch -> show -> ready
                         |        |
                         |        +-> half -> ready, or over
                         +-> show (beeps) -> live -> show
                         +-> show (home run) -> trot -> show
                         +-> walk -> show

- `show` plays a list of steps, such as a sound with the field dark and then a
  pause. When the list ends it calls the function that comes next.
- Runners are numbers along a path of 12 lights. 0 is home, 3 is first, 6 is
  second, 9 is third and 12 is home again. They always move together.
- `Rules` holds everything that enhanced games and practice may change. Its
  defaults are the classic game.
- All times and chances are constants at the top of `game.py`.

## Time

`update(seconds)` moves the game on. It handles each change at its exact
moment, however the time is cut up, so the frame rate does not matter. A test
plays the same game in steps of 1 thousandth, 50 thousandths and 6 seconds and
compares them.

The main loop uses `time.perf_counter`. It runs about 500 times a second,
because on PRO 2 a light lasts only 25 thousandths of a second. The picture is
drawn at most 60 times a second, and only when something has changed.

## Events, lights and digits

After each step the program reads three things from the game:

- `events`: a list such as `("ball", "home", 6, 0.0835)` or `("step", (4, 1))`
- `lights()`: the names of the lit lights
- `display()`: the digits and the dot

The picture uses only `lights()` and `display()`. The sounds and speech use
only `events`. Both come from the same state, and a test checks that they
agree at every light of a pitch.

## Sound

`main.py` has a channel each for the original sounds, ball, batter, leading
runner, fielder, menus and announcer. A new sound takes the place of the old
one in its channel, and nothing is ever queued, so no sound comes late. That
is also how sounds are kept from piling up: at most one ball, two runners, one
fielder and one original sound can play at once.

Waves are made when first needed and then kept. The mixer's buffer is 256
samples, about 6 thousandths of a second. The original sounds are pulses and
ours are round tones, so the two groups are easy to tell apart.

`hit(delay)` looks up where the ball was a moment ago. That is how the Sound
delay setting makes up for slow headphones.

## Speech

`tell()` turns the events of a play into one message. It waits until the
play's sounds are over. Pressing P drops waiting messages and silences the
screen reader. `make_speaker()` is LED Football's, using accessible_output2,
with a way to be quiet added.

## Keys

System key repeat is off. RUN is the only key whose release matters. Losing
the window lets go of RUN and stops a play that is going on.

## Menus and settings

`PAGES` lists the menu pages and `OPTIONS` lists every choice with its values
and default. Adding a line to each is enough to add a setting. Settings are
one JSON file. Values that make no sense become the defaults.

## Tests

    uv run pytest

- `tests/test_game.py`: the rules, with loaded dice and no clock
- `tests/test_app.py`: keys, sounds, speech and menus, with dummy sound and
  video devices

The compiled game also has a self-test, which `build.ps1` runs.
