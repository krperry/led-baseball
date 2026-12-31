# Changelog

The version is in `main.py` and `pyproject.toml`, and a test checks that they
match.

## 1.4.0, 31 December 2026

- T now pitches, so that your left hand can throw the ball. P still works.
- Grave, the key above Tab, says the last message again, where T did that
  before.
- S tells the inning together with the score. I still tells the inning alone.

## 1.3.0, 31 December 2026

- **Game controllers are now off until you turn them on.** If you play with a
  controller, turn on Game controllers in Settings. You need the keyboard for
  that once. While it is off, the game does not look for controllers at all.
- The game can look for a new version and install it. Choose Check for updates
  in the main menu. It looks by itself only if you turn that on in Settings.
- If the game stops with an error or does not answer any more, it writes a
  report. You can read it, save it, email it or delete it. Your name, your
  files and other personal information are not in it, and nothing is sent
  until you send it yourself.
- Inside LED Games, the game follows the Settings of LED Games, until you
  change a line in the game itself.
- A problem with a screen reader or a controller no longer ends the game. A
  controller that nobody used can be taken away without stopping the game, and
  one that vibrates too slowly is left alone.
- The game also starts when Windows lists no screen.
- The game no longer ends when a controller in use is taken away.
- It starts without a sound device, and says so.
- Your settings are safe if the computer stops while they are saved.

## 1.2.0, 30 December 2026

- Works with a game controller, in the menus and in the games. The part Game
  controller in the help tells what each button does, and so does Controller
  buttons in the Help menu. The keyboard works as before.
- The controller vibrates with what happens in a game. Controller vibration,
  in Settings, turns that off.

## 1.1.0, 29 December 2026

- Settings has a new line, Game sounds. Three kinds of sound can now each be
  on or off: the opening announcement, the sounds for blind players, and the
  game sounds. Turning one off never changes the other two.
- The opening announcement fits everybody. It no longer talks about listening.

## 1.0.1, 24 December 2026

- Pressing Enter, Space, Right Arrow or Escape during the opening announcement
  now only skips it, and then the main menu speaks. Before, Enter also chose
  the first line of a menu that you had not heard.
- A shorter opening announcement

## 1.0.0, 24 December 2026

The first version.

- Classic PRO 1 and PRO 2, with times and chances measured from the original
- The original's sounds, rebuilt from measurements
- Sounds for the ball, runners and fielders, in stereo or mono
- Speech through JAWS, NVDA, other screen readers or Windows
- A drawing of the handheld with all 28 lights and four digits
- Practice for batting and running, sound lessons and a sound quiz
- Enhanced games with a computer opponent
- An opening announcement and the script that makes it
- A Windows installer
- Open source under the MIT License
