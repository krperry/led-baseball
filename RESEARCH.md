# Research: Mattel Electronics Baseball, 1978

This says what is known about the original, how it was found out, and where
LED Baseball differs.

## Sources

1. The [instruction manual, 2942-0920](https://retrotechwiki.com/File:Mattel_Electronics_Baseball_Instructions_2942-0920.pdf).
   All 16 pages were read. It is the main source for the rules.
2. [Patent US 4,324,402](https://patents.google.com/patent/US4324402A/en),
   which describes the lights, the logic and the chances.
3. [MAME's driver](https://github.com/mamedev/mame/blob/master/src/mame/handheld/hh_rw5000.cpp),
   its B6100 processor code, and its layout of the lights.
4. [Sean Riddle's page](https://www.seanriddle.com/firstmattelledgames.html)
   on the first Mattel LED games.
5. The [guide to the Mark B. Lesser papers](https://www.museumofplay.org/app/uploads/2021/09/Finding-Aid-to-the-Mark-B.-Lesser-papers_030421.pdf)
   at The Strong museum. Only the list of contents is online. The papers
   themselves were not seen.
6. An [interview with Mark Lesser](https://www.digitpress.com/library/interviews/interview_mark_lesser.html).

The manual of the later reproduction could not be downloaded. The gameplay
video was not used, because the program itself could be measured.

### Measuring the original program

Anything marked "measured" below was timed by running the original program in
a small emulator written for this research, following MAME's description of
the processor. Thousands of pitches, swings and runs were played by script.

- Sean Riddle's copy of the program, from an archive of his page, did not
  match MAME's checksum. Three wrong bits explained the difference. With them
  corrected it matched MAME's SHA-1 exactly.
- The emulator and the program are **not** in this repository. LED Baseball is
  new code. It uses only the times and chances that were found.
- Every time depends on the speed of the chip. MAME gives 280 kHz as an
  approximation. The manual's pitch delay of 1.5 to 2.5 seconds came out as
  exactly 1.5, 2.0 and 2.5, which supports it. Real units vary.

## Hardware

| Fact | Finding | Source |
|---|---|---|
| Maker, year, model | Mattel Electronics, 1978, 2942 | manual |
| Inventor | George Klose | patent |
| Programmer | Mark Lesser | museum papers |
| Processor | Rockwell B6100 type, marked B6101-12 | MAME |
| Program size | 896 bytes | Riddle, MAME |
| Lights | 28 single LEDs | MAME |
| Digits | 4, two of them with a dot | MAME |
| Sound | one bit | MAME |
| Power | one 9-volt battery | manual |
| Players | one or two | manual |

## How it plays: verified

### Keys

- PITCH, HIT, RUN, SCORE, and a switch for OFF, PRO 1 and PRO 2. The switch
  could be moved between plays (manual).
- RUN must be held. Letting go stops the runner (manual, measured).
- If RUN is held from before the hit, the runner does not move until RUN is
  let go and pressed again (measured; the manual warns of it).
- HIT before the ball appears does nothing (measured).
- SCORE shows the score while it is held. After a half inning no other key
  works until SCORE is pressed (manual, measured).

### Pitches

- The wait is 1.5, 2.0 or 2.5 seconds, equally often (measured).
- Half are fast, a quarter slow and a quarter curves (measured). A curve uses
  three lights to the right of the straight path, and is always slow.
- The manual also mentions "medium" pitches. The program has only the three.

| Time at each light, in thousandths of a second | PRO 1 | PRO 2 |
|---|---|---|
| First four lights, any pitch | 38 | 25 |
| Next light and strike zone, fast ball | 38 | 25 |
| Next light and strike zone, slow or curve | 83 | 53 |
| Catcher, fast ball | 280 | 180 |
| Catcher, slow or curve | 590 | 390 |

### Swings

- Too early or too late is a strike, and the ball's light stops there for 1.3
  seconds (measured).
- No swing: a strike three times in five, at random (patent, measured). The
  call has nothing to do with the path of the pitch.
- The hit table in the README comes from the patent and was confirmed.
- In the strike zone a swing misses 16 percent of the time on PRO 1 and 24
  percent on PRO 2 (measured).
- A fast ball met over the plate is a home run about one time in five
  (patent; measured about the same). Of the rest, a third are caught
  (measured).
- There are no foul balls, ground outs or throws to a base.

### Running

- A runner takes 0.28, 0.34 or 0.51 seconds for each light, and there are
  three steps to a base. Medium is twice as common as the others (measured).
- PRO 2 does not change the runners or the fielders (measured). The manual
  says that it affects the whole game.
- The fielder's light stays on for one of eight times, 0.17 seconds apart
  (measured):

| Beeps | Seconds |
|---|---|
| 1 | 1.2 to 2.4 |
| 2 | 2.5 to 3.7 |
| 3 | 3.9 to 5.1 |

- All runners move together, forced or not. On a walk, a man on second goes to
  third even if first is empty. Mark Lesser names this as a bug in the
  interview. It is kept.
- A run counts when the runner gets home, even if the play then ends in the
  third out (measured). Its sound comes after the play.
- A fast enough batter can run all the way home on a three-base hit
  (measured).

### Innings

- Five innings, and ties are allowed (manual).
- The bottom of the last inning is played even if Home is ahead (measured).
- Visitor's dot is in the outs digit and Home's is in the strikes digit
  (manual, measured).

### Sounds

All were measured from the program's output.

| Event | Sound |
|---|---|
| Ball or strike | 2188 Hz for 14 thousandths of a second |
| Out | 15 falling notes, from 805 to 543 Hz |
| Hit | 795 Hz, once for each base |
| Run | 795 then 1094 Hz |
| Half inning | 1094 then 795 Hz |
| End of game | 365 Hz, 0.65 seconds |

The field goes dark while a sound plays, because the processor could not do
both.

## Where the sources disagree

| Question | Manual or patent | Measured | Used here |
|---|---|---|---|
| Runner behind the one put out, on a light just before a base | goes on to that base | goes back a base | manual |
| Chance of a miss | 20 percent (patent) | 16 or 24 percent | measured |
| Chance of a catch | 50 percent (patent) | 33 percent | measured |
| Speed-up on PRO 2 | 25 to 30 percent (patent) | about 55 percent | measured |
| Late swing in the glove | a strike for half a second (patent) | a strike until the call | measured |

The first row is the only place where the manual was followed against the
program. The manual gives a worked example, and it is the main source for the
rules. To follow the program instead, change the last lines of `_fielded` in
`game.py`.

## Close, but not exact

- The original stores its dice rolls and timings in its own way. Here the
  same chances are used with Python's random numbers.
- After an out on the bases the original lights the fielder again for 1.3
  seconds. Here only the runners who are left are lit, so the fielder's light
  always means that the ball is loose.
- Between a safe play and the next pitch we pause for 0.3 seconds.
- The picture was drawn new from the manual's drawings and MAME's positions of
  the lights. It is not a copy of the case.

## Not original

- All the sounds listed in the help page as ours, all speech, and the game
  menu
- Practice and enhanced games
- Batting numbers
- Sound delay. It changes when a swing counts, to match what was heard. It is
  off unless the player sets it.

## Still unknown

- The exact speed of a real unit's processor
- Whether every unit sold had this version of the program. The museum lists
  several versions from May to October 1978.
- What the designers' papers say about the sources' differences
