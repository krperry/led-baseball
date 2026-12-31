import json
import os
import random
import re
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).parent.parent))
import numpy as np
import pygame
import pytest

import main
import sounds
from game import (FIELDERS, FIRST, HALF, LIGHTS, LIVE, OVER, PITCHES, READY,
                  SCORED, SECOND, THIRD, WALK, Rules)
from main import OPTIONS, PAGES, App
from picture import CARD, HEIGHT, KEYS, ROW, ROWS, SPOTS, TIP, WIDTH


def make_app():
    spoken = []
    a = App(speak=lambda text, interrupt=True: spoken.append(text),
            rng=random.Random(3))
    a.spoken, a.deaf = spoken, 0
    return a


@pytest.fixture(autouse=True)
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "SETTINGS", tmp_path / "led" / "settings.json")


@pytest.fixture
def app():
    """The app with a classic PRO 1 game just started."""
    a = make_app()
    a.stop_welcome()
    a.key(pygame.K_RETURN)
    a.played = []
    really_play = a.play

    def play(group, name, *details, **more):
        a.played.append((group, name, *details))
        really_play(group, name, *details, **more)
    a.play = play
    return a


def run_for(a, seconds, step=0.01):
    for _ in range(int(seconds / step)):
        a.update(step)


def heard(a, name):
    return [p for p in a.played if p[1] == name]


def open_line(a, *lines):
    while a.page != "Main menu":
        a.leave_game() if a.page in ("game", "Game menu") else a.go_back()
    for line in lines:
        a.choice = PAGES[a.page].index(line)
        a.key(pygame.K_RETURN)


def make_hit(a, bases=1, fielder="left"):
    """Put a hit in play that stays loose until a test ends it."""
    a.game.ball = "home"
    a.game.pitch_name = "slow ball"
    a.game._hit(bases)
    a.game.fielder = fielder
    run_for(a, 1)
    a.game.timer = 60


# ---- the ball ------------------------------------------------------------
def test_every_light_of_a_pitch_has_its_sound_at_the_same_moment(app):
    """The ear and the eye get the same ball at the same time."""
    for _ in range(12):
        while app.game.state != READY:
            app.game.run(True)
            app.game.score()
            app.update(0.01)
        app.key(pygame.K_t)
        app.played.clear()
        path = PITCHES[app.game.pitch_name].path
        for _ in range(4000):
            app.update(0.001)
            balls = heard(app, "ball")
            if app.game.state == "pitch":
                assert path[balls[-1][2]] == app.game.ball
                assert app.game.ball in app.game.lights()
        assert [b[2] for b in heard(app, "ball")] == list(range(9))


def test_a_curve_sounds_different_without_stereo(app):
    app.chosen["Speakers"] = "mono"
    straight = pygame.sndarray.array(app.sound("ball", 2, 0.03, False, 1.0))
    curve = pygame.sndarray.array(app.sound("ball", 2, 0.03, True, 1.0,
                                            pan=0.7))
    assert not np.array_equal(straight, curve)
    assert np.array_equal(curve[:, 0], curve[:, 1])


def test_nothing_gives_the_call_away_before_it_is_made(app):
    """The sounds are the same for a coming ball and a coming strike."""
    results = {}
    for seed in range(40):
        app.start(Rules(only_pitch="slow ball"))
        app.game.rng = random.Random(seed)
        app.played.clear()
        app.key(pygame.K_t)
        while app.game.balls + app.game.strikes == 0:
            before = list(app.played)
            app.update(0.005)
        results.setdefault(app.game.balls, set()).add(tuple(before))
    assert len(results) == 2 and results[0] == results[1]


def test_a_player_can_bat_by_ear_alone():
    """Swing on the second high note and use nothing else."""
    a, hits = make_app(), 0
    a.key(pygame.K_RETURN)
    high = []
    really_play = a.play

    def listen(group, name, *details, **more):
        really_play(group, name, *details, **more)
        if name == "ball" and sounds.BALL_NOTES[details[0]] >= 800:
            high.append(details[0])
    a.play = listen
    a.draw = lambda: pytest.fail("no looking")
    for _ in range(60):
        a.start(Rules())
        high.clear()
        a.key(pygame.K_t)
        while a.game.state in ("windup", "pitch"):
            a.update(0.002)
            if len(high) == 2 and not a.game.swing:
                a.key(pygame.K_SPACE)
        assert a.game.swing.spot == "home"
        hits += a.game.outs == 0 and a.game.strikes == 0
    assert hits > 20


# ---- keys ----------------------------------------------------------------
def test_run_is_held_and_let_go(app):
    for key in main.RUN_KEYS:
        app.start(Rules())
        make_hit(app)
        app.key(key)
        run_for(app, 0.8)
        there = app.game.runners[0]
        assert there > 0
        app.key_up(key)
        run_for(app, 2)
        assert app.game.runners[0] == there


@pytest.mark.parametrize("key", [pygame.K_t, pygame.K_p])
def test_both_keys_pitch(app, key):
    assert app.game.state == READY
    app.key(key)
    assert app.game.state != READY


def test_asking_never_changes_the_game(app):
    g = app.game
    g.scores, g.outs, g.balls, g.runners = [3, 2], 1, 2, [THIRD, FIRST]
    for key, words in ((pygame.K_s, "Visitor 3, Home 2. Top of inning 1, "
                                     "Visitor at bat."),
                       (pygame.K_c, "2 balls, 0 strikes. 1 out."),
                       (pygame.K_b, "Runners on first and third."),
                       (pygame.K_i, "Top of inning 1, Visitor at bat."),
                       (pygame.K_k, "Visitor: 0 hits")):
        app.key(key)
        assert app.spoken[-1].startswith(words)
    app.key(pygame.K_g)
    for words in ("Top of inning 1", "1 out.", "2 balls", "first and third",
                  "Home 2", "PRO 1"):
        assert words in app.spoken[-1]
    app.key(pygame.K_BACKQUOTE)
    assert "PRO 1" in app.spoken[-1]
    g.state = HALF
    app.key(pygame.K_s)
    assert g.state == HALF and g.events == []


def test_enter_is_the_score_key(app):
    app.key(pygame.K_RETURN)
    assert app.spoken[-1] == "Visitor 0, Home 0."
    assert app.game.display(app.show_score > 0)[0] == "0000"
    app.game.state, app.game.outs = HALF, 3
    app.key(pygame.K_RETURN)
    run_for(app, 0.1)
    assert app.game.team == 1 and "Home at bat" in app.spoken[-1]


def test_bases_are_told_during_a_run(app):
    app.game.runners = [FIRST]
    make_hit(app)
    app.game.runners = [4, 1]
    app.key(pygame.K_b)
    assert app.spoken[-1] == ("Runners between first and second, between "
                              "home and first.")


def test_keys_pressed_at_the_wrong_time_only_thud(app):
    app.game.state = HALF
    for key in (pygame.K_t, pygame.K_SPACE, pygame.K_r):
        app.key(key)
    assert len(heard(app, "not_now")) == 3 and app.game.state == HALF


def test_operating_system_key_repeat_is_off(app):
    assert pygame.key.get_repeat() == (0, 0)


def test_mouse_presses_the_drawn_keys(app):
    area = app.picture_area()

    def click(name):
        x, y = KEYS[name][0].center
        app.click((area.x + x * area.w // WIDTH,
                   area.y + y * area.h // HEIGHT))
    click("pitch")
    assert app.game.state == "windup"
    app.start(Rules())
    make_hit(app)
    click("run")
    run_for(app, 1.2)
    app.handle(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1))
    assert app.game.runners[0] > 0 and not app.game.run_held


# ---- runners and fielders ------------------------------------------------
def test_each_step_is_heard_and_each_base_has_its_own_note(app):
    make_hit(app)
    app.key(pygame.K_r)
    run_for(app, 7)
    steps = [p[2] for p in heard(app, "runner")]
    assert steps == list(range(1, 13))
    notes = [sounds.runner_note(place) for place in range(13)]
    assert notes == sorted(notes) and len(set(notes)) == 13


def test_leading_runner_is_heard_with_the_batter(app):
    app.game.runners = [SECOND, FIRST]
    make_hit(app)
    app.played.clear()
    app.key(pygame.K_r)
    run_for(app, 0.55)
    assert ("runner", "runner", 1) in app.played
    assert ("leader", "runner", 7, True) in app.played


def test_loose_ball_beats_until_the_light_goes_out(app):
    make_hit(app, fielder="center")
    assert len(heard(app, "loose_ball")) == 1 and not heard(app, "fielded")
    assert app.channels["fielder"].get_busy()
    app.game.timer = 0.01
    app.update(0.02)
    assert len(heard(app, "fielded")) == 1


def test_loose_ball_does_not_tell_how_long_is_left(app):
    """A steady light must be a steady sound."""
    waves = {sounds.loose_ball(f).tobytes() for f in FIELDERS}
    assert len(waves) == len(FIELDERS)
    app.game._hit(1)
    run_for(app, 0.1)
    app.game.timer = 60
    run_for(app, 3)
    assert len(heard(app, "loose_ball")) == 1    # started once, it loops


# ---- speech --------------------------------------------------------------
def test_result_is_spoken_after_its_sound(app):
    app.game.pitch_name, app.game.ball = "slow ball", "home"
    app.game._ball_to(6)
    count = len(app.spoken)
    app.game._strike("called strike")
    app.update(0.01)
    assert len(app.spoken) == count
    run_for(app, 0.3)
    assert app.spoken[-1] == "Called strike. 0 balls, 1 strike."


def test_pitch_silences_waiting_speech(app):
    hushed = []
    app.hush = lambda: hushed.append(1)
    app.say_later(0.5, "too late")
    app.key(pygame.K_t)
    run_for(app, 1.3)
    assert "too late" not in app.spoken and hushed


def test_no_speech_while_the_ball_or_a_runner_moves(app):
    app.key(pygame.K_t)
    count = len(app.spoken)
    while app.game.state in ("windup", "pitch"):
        app.update(0.005)
        assert len(app.spoken) == count
    app.start(Rules())
    run_for(app, 0.5)
    make_hit(app)
    count = len(app.spoken)
    app.key(pygame.K_r)
    run_for(app, 3)
    assert len(app.spoken) == count


def test_third_out_and_end_of_half_are_one_message(app):
    app.game.outs = 2
    app.game.fielder = "left"
    app.game.pitch_name, app.game.ball = "slow ball", "home"
    app.game._out("fly out")
    app.game._show([(("plop",), 0.5, False)], app.game._batter_done)
    run_for(app, 2)
    assert app.spoken[-1].startswith("Caught by the left fielder. 3 outs. "
                                     "Visitor is done in inning 1.")
    assert "Press Enter for Home to bat." in app.spoken[-1]


def test_short_and_no_announcements(app):
    def strike():
        app.start(Rules())
        app.game.pitch_name, app.game.ball = "slow ball", "home"
        app.game._ball_to(6)
        app.game._strike("called strike")
        run_for(app, 0.5)
        return app.spoken[-1]
    app.chosen["Announcements"] = "short"
    assert strike() == "Strike. 0 balls, 1 strike."
    app.chosen["Announcements"] = "off"
    assert "strike" not in strike() and "strike" in app.message
    for _ in range(4):
        app.game.balls += 1
    app.game.events.append(("walk",))
    run_for(app, 0.5)
    assert "Hold R to walk" in app.spoken[-1]    # you must know this


def test_end_of_the_game_gives_the_winner(app):
    app.game.scores, app.game.state = [2, 5], OVER
    app.game.events.append(("game over",))
    run_for(app, 1)
    assert "Home wins. Visitor 2, Home 5." in app.spoken[-1]
    assert app.played[-1] == ("original", "final_horn")
    app.key(pygame.K_RETURN)
    assert app.page == "Main menu" and app.game is None


@pytest.mark.parametrize("blind", main.ON_OFF)
@pytest.mark.parametrize("game", main.ON_OFF)
@pytest.mark.parametrize("opening", main.ON_OFF)
def test_each_kind_of_sound_has_its_own_switch(blind, game, opening):
    app = make_app()
    for name, value in (("Sounds for blind players", blind),
                        ("Game sounds", game),
                        ("Opening announcement", opening)):
        app.set_option(name, value)
    app = make_app()                     # the choices were saved
    pygame.mixer.stop()                  # nothing left from other tests
    assert app.welcoming == (opening == "on")
    app.update(1.6)
    assert app.channels["announcer"].get_busy() == (opening == "on")
    app.stop_welcome()
    for group, name, *details in (
            ("original", "squeak"), ("original", "horn"),
            ("ball", "wind_up"), ("fielder", "fielded"),
            ("menu", "move")):
        app.stop_sounds()
        app.play(group, name, *details)
        assert app.channels[group].get_busy() == (
            (game if group == "original" else blind) == "on"), name


# ---- sounds for blind players do not change the rules --------------------
def test_accessibility_does_not_change_the_game(app):
    def play(indicators):
        app.chosen["Sounds for blind players"] = indicators
        app.start(Rules())
        app.game.rng = rng = random.Random(12)
        keys = random.Random(5)
        states = []
        for _ in range(4000):
            app.key(keys.choice([pygame.K_t, pygame.K_SPACE, pygame.K_r,
                                 pygame.K_RETURN, pygame.K_b]))
            if keys.random() < 0.2:
                app.key_up(pygame.K_r)
            app.update(0.05)
            if app.page != "game":
                break
            states.append((app.game.state, tuple(app.game.scores),
                           frozenset(app.game.lights())))
        return states, rng.random()
    assert play("on") == play("off")


def test_sighted_game_has_only_the_original_sounds_and_no_speech(app):
    app.chosen["Sounds for blind players"] = "off"
    app.start(Rules())
    count, groups = len(app.spoken), []
    for name, channel in list(app.channels.items()):
        app.channels[name] = type("Channel", (), {
            "play": lambda self, sound, loops=0, name=name:
                groups.append(name),
            "stop": lambda self: None, "get_busy": lambda self: False})()
    for _ in range(1500):
        app.key(pygame.K_t)
        app.key(pygame.K_SPACE) if app.game.ball == "home" else None
        app.game.run(app.game.state in (LIVE, WALK, "trot"))
        app.update(0.02)
    assert set(groups) == {"original"} and len(app.spoken) == count


# ---- menus and settings --------------------------------------------------
def test_menus_open_every_page_and_come_back(app):
    for page in ("Enhanced game", "Practice", "Settings", "Help"):
        open_line(app, page)
        assert app.page == page and app.spoken[-1].startswith(page)
        for i, line in enumerate(PAGES[page]):
            if line in PAGES or line in main.TEXTS or (
                    line in OPTIONS and OPTIONS[line][0] != main.ON_OFF) \
                    or line in ("Learn the sounds", "Sound quiz"):
                app.choice = i
                app.key(pygame.K_RIGHT)
                assert app.page == line and app.spoken[-1].startswith(line)
                app.key(pygame.K_LEFT)
                assert (app.page, app.choice) == (page, i)
        app.key(pygame.K_ESCAPE)
        assert app.page == "Main menu"
    app.key(pygame.K_LEFT)
    assert app.running                           # Left Arrow never quits
    app.key(pygame.K_ESCAPE)
    assert not app.running


def test_every_line_of_every_page_leads_somewhere(app):
    starts = ("Classic PRO 1", "Classic PRO 2", "Start the enhanced game",
              "Batting practice", "Base running practice",
              "Go on with the game", main.SWITCH, "Start this game again",
              "Leave the game", "Full help page", main.REPLAY, main.RESTORE,
              "Learn the sounds", "Sound quiz", *main.TEXTS,
              "Check for updates", "Send a problem report",
              "Open the log folder")
    for lines in PAGES.values():
        for line in lines:
            assert line in PAGES or line in OPTIONS or line in starts
    offered = [line for lines in PAGES.values() for line in lines]
    assert set(OPTIONS) <= set(offered)


@pytest.mark.parametrize("name", OPTIONS)
def test_every_option_is_remembered(app, name):
    for value in OPTIONS[name][0]:
        app.set_option(name, value)
        assert make_app().chosen[name] == value


def test_choosing_a_value_with_the_keys(app):
    open_line(app, "Settings", "Volumes", "Ball volume")
    assert app.spoken[-1] == "Ball volume. 100, selected"
    app.key(pygame.K_DOWN)
    app.key(pygame.K_RETURN)
    assert app.page == "Volumes"
    assert app.spoken[-1] == "Volumes. Ball volume: 80"
    assert app.volume("ball") == pytest.approx(0.8)
    app.set_option("Master volume", "20")
    assert app.volume("ball") == pytest.approx(0.16)
    app.set_option("Ball volume", "off")
    assert app.volume("ball") == 0
    open_line(app, "Settings", main.RESTORE)
    assert app.chosen == {n: d for n, (_, d) in OPTIONS.items()}


def test_damaged_settings_are_the_defaults(app):
    main.SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    for text in ("", "[]", "{}", '{"Innings": 40}', '{"Speakers": [1]}'):
        main.SETTINGS.write_text(text)
        assert main.load_options()["Speakers"] == "stereo"
        assert main.load_options()["Innings"] == "9"


def test_classic_games_ignore_the_enhanced_choices(app):
    for name, value in (("Innings", "1"), ("Kinds of pitches", "extra"),
                        ("Speed of pitches", "half"),
                        ("Swing timing", "wide"), ("Opponent", "rookie")):
        app.set_option(name, value)
    open_line(app, "Classic PRO 2")
    assert app.game.rules == Rules(pro=2) and app.opponent is None
    open_line(app, "Enhanced game", "Start the enhanced game")
    r = app.game.rules
    assert (r.innings, r.pitches, r.speed, r.wide_swing) == (
        1, "extra", 0.5, True) and app.opponent


def test_computer_opponent_bats_for_home(app):
    app.set_option("Opponent", "veteran")
    open_line(app, "Enhanced game", "Start the enhanced game")
    app.game.state, app.game.outs = HALF, 3
    app.key(pygame.K_RETURN)
    assert not app.human_bats
    app.key(pygame.K_t)
    assert app.game.state == READY               # it is not your turn
    run_for(app, 60)
    assert "pitch" in {p[0] for p in app.played} or heard(app, "ball")


# ---- stopping and starting -----------------------------------------------
def test_escape_stops_everything_and_go_on_continues(app):
    make_hit(app)
    app.key(pygame.K_r)
    run_for(app, 0.6)
    app.key(pygame.K_ESCAPE)
    g = app.game
    before = (g.now, g.timer, list(g.runners), g.state)
    run_for(app, 5)
    assert (g.now, g.timer, list(g.runners), g.state) == before
    assert app.page == "Game menu"
    app.played.clear()
    app.key(pygame.K_ESCAPE)
    assert app.page == "game" and heard(app, "loose_ball")
    run_for(app, 0.5)
    assert g.now > before[0]


def test_losing_the_window_stops_a_play(app):
    make_hit(app)
    app.handle(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert app.page == "Game menu" and not app.game.run_held


def test_game_menu_switches_level_and_starts_again(app):
    app.game.scores = [4, 0]
    app.key(pygame.K_ESCAPE)
    app.choice = PAGES["Game menu"].index(main.SWITCH)
    assert app.page_items()[app.choice] == "Switch to PRO 2"
    app.key(pygame.K_RETURN)
    assert app.game.pro == 2 and app.page == "Game menu"
    app.choice = PAGES["Game menu"].index("Settings")
    app.key(pygame.K_RETURN)
    app.key(pygame.K_ESCAPE)
    assert app.page == "Game menu"
    app.choice = PAGES["Game menu"].index("Start this game again")
    app.key(pygame.K_RETURN)
    assert app.page == "game" and app.game.scores == [0, 0]


# ---- practice ------------------------------------------------------------
def test_batting_practice_says_how_early_or_late(app):
    for spot, words in (("p4", "milliseconds early"),
                        ("catcher", "milliseconds late"),
                        ("home", "On time, right over the plate")):
        open_line(app, "Practice", "Batting practice")
        assert app.game.rules.endless and app.game.rules.speed == 0.5
        app.key(pygame.K_t)
        while app.game.ball != spot:
            app.update(0.002)
        app.update(0.03)
        app.key(pygame.K_SPACE)
        run_for(app, 1)
        assert words in app.spoken[-1] or words in app.message


def test_running_practice_gives_a_hit_every_time(app):
    app.set_option("Practice hit", "triple")
    open_line(app, "Practice", "Base running practice")
    app.key(pygame.K_t)
    run_for(app, 1.2)
    assert app.game.state == LIVE and len(heard(app, "beep")) == 3


def test_sound_lessons_and_quiz(app):
    open_line(app, "Practice", "Learn the sounds")
    items = app.learn_items()
    assert len({text for text, *_ in items}) == len(items)
    for i in range(len(items)):
        app.choice = i
        app.key(pygame.K_RETURN)
        assert app.channels["menu"].get_busy()
    open_line(app, "Practice", "Sound quiz")
    right, choices = app.quiz
    app.choice = (choices.index(right) + 1) % 4
    app.key(pygame.K_RETURN)
    assert app.spoken[-1] == "No, try again."
    app.choice = choices.index(right)
    app.key(pygame.K_RETURN)
    assert app.spoken[-1].startswith("Right!")


# ---- help and the opening announcement -----------------------------------
def test_f1_says_what_to_do_then_opens_the_help_page(app, monkeypatch):
    opened = []
    monkeypatch.setattr(main.webbrowser, "open",
                        lambda url: opened.append(url) or True)
    make_hit(app)
    app.key(pygame.K_F1)
    assert app.page == "Game menu" and "Hold R" in app.tip
    app.key(pygame.K_h)
    assert opened[0].endswith("assets/help.html") and not app.tip


def start_app(busy=True):
    a = make_app()
    a.heard = []
    a.talking = busy
    a.channels["announcer"] = type("Channel", (), {
        "play": lambda self, sound: a.heard.append(sound),
        "stop": lambda self: None, "get_busy": lambda self: a.talking})()
    return a


def test_announcer_plays_first_then_the_menu_speaks():
    a = start_app()
    run_for(a, 2)
    assert a.heard == [a.welcome] and a.spoken == []
    a.talking = False
    run_for(a, 1)
    assert len(a.spoken) == 1 and a.spoken[0].startswith("LED Baseball")


def test_any_key_skips_the_announcer():
    a = start_app()
    a.key(pygame.K_x)
    run_for(a, 2)
    assert a.heard == [] and a.spoken[0].startswith("LED Baseball")


@pytest.mark.parametrize("key", [pygame.K_RETURN, pygame.K_KP_ENTER,
                                 pygame.K_SPACE, pygame.K_RIGHT,
                                 pygame.K_ESCAPE])
def test_skipping_the_announcer_leads_to_the_menu(key):
    a = start_app()
    run_for(a, 2)
    a.key(key)
    assert a.page == "Main menu" and not a.welcoming
    run_for(a, 1)
    assert len(a.spoken) == 1
    assert a.spoken[0].startswith("LED Baseball")
    a.key(pygame.K_DOWN)                 # the next key works in the menu
    assert a.choice == 1


def test_control_at_startup_does_not_silence_the_game():
    a = start_app()
    for key in main.READER_KEYS:
        a.key(key)
    run_for(a, 2)
    assert a.heard == [a.welcome]
    a.key(pygame.K_LCTRL)                        # now it plays: skip it
    assert not a.welcoming


def test_enter_held_from_launching_does_not_start_a_game():
    a = start_app()
    a.deaf = 0.6
    a.key(pygame.K_RETURN)
    assert a.page == "Main menu" and a.welcoming


def test_announcement_can_be_turned_off_and_replayed(app):
    open_line(app, "Settings", "Opening announcement")
    assert app.spoken[-1] == "Opening announcement: off"
    a = start_app()
    run_for(a, 2)
    assert a.heard == [] and a.spoken[0].startswith("LED Baseball")
    open_line(a, "Settings", main.REPLAY)
    assert a.heard == [a.welcome]


# ---- picture and files ---------------------------------------------------
def test_every_light_has_a_place_on_the_picture():
    assert set(SPOTS) == LIGHTS
    assert len(set(SPOTS.values())) == 28        # as many as the original


def test_words_fit_on_the_screen(app):
    font = app.picture.font
    app.game.scores = [99, 99]
    assert font(24, True).size(app.score_line())[0] < WIDTH
    for state in (READY, LIVE, WALK, HALF, OVER):
        app.game.state = state
        lines = app.picture.wrap(app.what_to_do() + " Press F1 again for "
                                 "the full help.", 28, TIP.w - 60)
        assert 28 + len(lines) * 40 <= TIP.h
        assert font(26, True).size(app.prompt())[0] < WIDTH
    assert 36 + ROWS * ROW <= CARD.h
    for texts in main.TEXTS.values():
        for text in texts:
            lines = app.picture.wrap(text, 32, 640)
            assert 60 + len(lines) * 46 <= CARD.h
    for text, *_ in app.learn_items():
        assert font(26, True).size(text)[0] < 660


def test_drawing_happens_only_when_something_changes(app):
    app.draw()
    seen = app.drawn
    app.draw()
    assert app.drawn is seen
    app.set_option("High contrast", "on")
    app.draw()
    app.key(pygame.K_t)
    run_for(app, 0.2)
    app.draw()
    assert app.drawn != seen


def test_mashing_keys_on_every_page_never_crashes(app, monkeypatch):
    monkeypatch.setattr(main.webbrowser, "open", lambda url: True)
    keys = [getattr(pygame, f"K_{k}") for k in (
        "UP", "DOWN", "LEFT", "RIGHT", "RETURN", "SPACE", "p", "r", "s", "c",
        "b", "i", "g", "k", "t", "F1", "HOME", "END", "ESCAPE")]
    r = random.Random(3)
    for i in range(5000):
        key = r.choice(keys)
        app.key(key)
        if r.random() < 0.5:
            app.key_up(key)
        app.running = True
        app.update(0.05)
        if i % 20 == 0:
            app.draw()


def test_version_matches_the_project():
    project = (Path(main.__file__).parent / "pyproject.toml").read_text()
    assert f'version = "{main.VERSION}"' in project


def test_help_page_links_all_lead_somewhere():
    page = (main.ASSETS / "help.html").read_text(encoding="utf-8")
    ids = set(re.findall(r'id="([^"]+)"', page))
    links = re.findall(r'href="#([^"]+)"', page)
    assert links and set(links) <= ids


def test_settings_file_is_plain_json(app):
    app.set_option("Speakers", "mono")
    assert json.loads(main.SETTINGS.read_text())["Speakers"] == "mono"
    assert SCORED == 12
