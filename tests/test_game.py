import random
import sys
from collections import Counter
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import game
from game import (CATCHER, CURVE, FIRST, HALF, LIGHTS, LIVE, OVER, PITCH,
                  PITCHES, READY, SECOND, SHOW, STRAIGHT, THIRD, TROT, WALK,
                  WINDUP, WINDUPS, Game, Rules, fielder_for, pitch_time)
from opponent import LEVELS, Opponent


class Dice(random.Random):
    """Real dice, except for the rolls a test decides in advance."""
    def __init__(self, *rolls, seed=1):
        super().__init__(seed)
        self.rolls = list(rolls)

    def random(self):
        return self.rolls.pop(0) if self.rolls else super().random()


def new(*rolls, seed=1, **rules):
    g = Game(Rules(**rules), Dice(seed=seed))
    g.rng.rolls = list(rolls)
    return g


def throw(g, name="slow ball"):
    """Press PITCH, with the kind of pitch decided."""
    g.rng.choices = lambda names, weights: [name]
    g.pitch()


def ball_reaches(g, spot):
    for _ in range(20000):
        if g.ball == spot and g.state == PITCH:
            return
        g.update(0.001)
    raise AssertionError(f"the ball never reached {spot}")


def settle(g):
    """Let time pass until the player has something to do."""
    for _ in range(20000):
        if g.state in (READY, HALF, OVER, LIVE, WALK, TROT):
            return
        g.update(0.005)
    raise AssertionError(f"stuck in {g.state}")


def hit(g, spot="front", name="slow ball", out=False, homer=False):
    """Swing at a spot and connect, with the result decided."""
    throw(g, name)
    ball_reaches(g, spot)
    rolls = [0.99]                               # not a miss
    if name == "fast ball" and spot == "home":
        rolls.append(0.0 if homer else 0.99)
    if not homer:
        rolls.append(0.0 if out else 0.99)
    g.rng.rolls = rolls
    g.hit()
    settle(g)


def take(g, strike):
    """Let a pitch go by, with the call decided."""
    throw(g)
    g.rng.rolls = [0.0 if strike else 0.99]
    settle(g)


def run_to(g, place):
    g.run(True)
    for _ in range(20000):
        if not g.runners or g.runners[-1] >= place or g.state == READY:
            break
        g.update(0.001)
    g.run(False)


def names(g):
    return [e[0] for e in g.events]


def last(g, kind):
    return [e for e in g.events if e[0] == kind][-1]


# ---- the start and the scoreboard ----------------------------------------
def test_opening_situation():
    g = new()
    assert (g.inning, g.team, g.outs, g.scores) == (1, 0, 0, [0, 0])
    assert g.state == READY and g.display() == ("1000", 1)
    assert g.lights() == set()


def test_nothing_happens_until_pitch():
    g = new()
    g.update(60)
    assert g.state == READY and g.events == []


def test_dot_shows_who_bats_and_score_has_two_digits_a_team():
    g = new()
    g.scores = [5, 13]
    assert g.display(show_score=True) == ("0513", 1)
    g.team = 1
    assert g.display()[1] == 3


def test_digits_are_dark_during_a_pitch_and_show_the_count_after():
    g = new()
    throw(g)
    assert g.display() == ("    ", None)
    g.rng.rolls = [0.99]
    while g.state != SHOW:
        g.update(0.01)
    assert g.display()[0] == "  10"


# ---- pitches -------------------------------------------------------------
def test_wait_before_a_pitch_is_one_of_three_times():
    seen = set()
    for seed in range(30):
        g = Game(rng=random.Random(seed))
        g.pitch()
        assert g.state == WINDUP
        seen.add(g.timer)
    assert seen == set(WINDUPS)


@pytest.mark.parametrize("name", PITCHES)
def test_ball_follows_its_path_and_keeps_its_times(name):
    g = new()
    throw(g, name)
    g.update(3)
    balls = [e for e in g.events if e[0] == "ball"]
    assert tuple(e[1] for e in balls) == PITCHES[name].path
    assert [e[3] for e in balls] == [pitch_time(name, i) for i in range(9)]


def test_curve_uses_the_lights_beside_the_path():
    assert set(CURVE) - set(STRAIGHT) == {"c2", "c3", "c4"}


def test_slow_pitches_slow_down_only_near_the_plate():
    for index in range(4):
        assert pitch_time("slow ball", index) == pitch_time("fast ball",
                                                            index)
    assert pitch_time("slow ball", 5) > 2 * pitch_time("fast ball", 5)


def test_pro_2_is_faster():
    for name in PITCHES:
        for index in range(9):
            assert pitch_time(name, index, 2) < pitch_time(name, index, 1)


def test_mix_of_pitches_is_half_fast():
    counts = Counter()
    rng = random.Random(4)
    for _ in range(4000):
        g = Game(rng=rng)
        g.pitch()
        counts[g.pitch_name] += 1
    assert set(counts) == {"fast ball", "slow ball", "curve ball"}
    assert abs(counts["fast ball"] / 4000 - 0.5) < 0.03
    assert abs(counts["curve ball"] / 4000 - 0.25) < 0.03


def test_frame_rate_does_not_matter():
    def play(step):
        g = new(seed=9)
        g.pitch()
        for _ in range(round(6 / step)):
            g.update(step)
        return g.events, g.balls, g.strikes
    assert play(0.001) == play(0.05) == play(6)


def test_swing_lands_on_the_light_that_is_lit():
    """However time is cut up, the ball is where the clock says."""
    for index, spot in enumerate(STRAIGHT):
        g = new()
        throw(g, "fast ball")
        g.update(g.timer + sum(pitch_time("fast ball", i)
                               for i in range(index)) + 0.002)
        assert g.ball == spot and spot in g.lights()


# ---- balls, strikes, walks and strikeouts --------------------------------
def test_called_strikes_are_three_in_five():
    rng, strikes = random.Random(2), 0
    for _ in range(3000):
        g = Game(rng=rng)
        g.pitch()
        g.update(4)
        strikes += g.strikes
        assert g.balls + g.strikes == 1
    assert abs(strikes / 3000 - 0.6) < 0.03


@pytest.mark.parametrize("spot", ["mound", "p5", "catcher"])
def test_swing_outside_the_zone_is_a_strike(spot):
    g = new()
    throw(g)
    ball_reaches(g, spot)
    g.hit()
    assert g.strikes == 1 and g.ball == spot     # the light stays there
    assert bool(g.swing.early) == (spot != "catcher")
    settle(g)
    assert g.state == READY and g.outs == 0


def test_swing_can_miss_inside_the_zone():
    g = new()
    throw(g)
    ball_reaches(g, "home")
    g.rng.rolls = [0.0]
    g.hit()
    assert g.strikes == 1 and not g.swing.early and not g.swing.late


def test_swings_before_the_pitch_and_second_swings_do_nothing():
    g = new()
    g.hit()
    throw(g)
    g.hit()
    assert g.state == WINDUP and g.strikes == 0
    ball_reaches(g, "p2")
    g.hit()
    g.hit()
    assert g.strikes == 1


def test_three_strikes_are_an_out():
    g = new()
    for _ in range(3):
        take(g, strike=True)
    assert (g.outs, g.balls, g.strikes) == (1, 0, 0)
    assert "plop" in names(g) and g.stats[0].strikeouts == 1


def test_walk_needs_run_and_cannot_be_put_out():
    g = new()
    for _ in range(4):
        take(g, strike=False)
    assert g.state == WALK and "home" in g.lights()
    g.update(30)
    assert g.state == WALK
    run_to(g, FIRST)
    settle(g)
    assert g.occupied == ["first"] and g.outs == 0
    assert g.stats[0].walks == 1 and g.stats[0].at_bats == 0


def test_walk_moves_every_runner_like_the_original():
    """Mark Lesser called this a bug: a man on second goes to third."""
    g = new()
    g.runners = [SECOND]
    for _ in range(4):
        take(g, strike=False)
    run_to(g, FIRST)
    settle(g)
    assert g.occupied == ["first", "third"]


def test_walk_with_the_bases_loaded_scores():
    g = new()
    g.runners = [THIRD, SECOND, FIRST]
    for _ in range(4):
        take(g, strike=False)
    run_to(g, FIRST)
    settle(g)
    assert g.scores == [1, 0] and len(g.occupied) == 3
    assert names(g).count("tune") == 1


# ---- hits ----------------------------------------------------------------
@pytest.mark.parametrize("name, spot, bases, fielder", [
    ("fast ball", "front", 2, "left"), ("fast ball", "home", 3, "center"),
    ("fast ball", "back", 1, "deep first"),
    ("slow ball", "front", 1, "deep third"),
    ("slow ball", "home", 2, "right"), ("slow ball", "back", 1, "deep first"),
    ("curve ball", "front", 1, "deep third"),
    ("curve ball", "home", 2, "right"),
    ("curve ball", "back", 1, "deep first")])
def test_where_you_meet_the_ball_decides_the_hit(name, spot, bases, fielder):
    g = new()
    hit(g, spot, name)
    assert g.state == LIVE and g.hit_bases == bases
    assert names(g).count("beep") == bases
    assert g.fielder == fielder and {fielder, "home", spot} <= g.lights()


@pytest.mark.parametrize("pro, miss", [(1, 0.16), (2, 0.24)])
def test_chances_of_a_swing_over_the_plate(pro, miss):
    rng, seen, tries = random.Random(5), Counter(), 4000
    for _ in range(tries):
        g = Game(Rules(pro=pro, only_pitch="fast ball"), rng)
        g.pitch()
        g.update(g.timer + 6.5 * pitch_time("fast ball", 0, pro))
        g.hit()
        seen["miss" if g.strikes else "out" if g.outs else
             "homer" if g.stats[0].homers else "hit"] += 1
    for kind, chance in (("miss", miss), ("homer", (1 - miss) / 5),
                         ("out", (1 - miss) * 0.8 / 3)):
        assert abs(seen[kind] / tries - chance) < 0.03


def test_fly_out_flashes_and_runners_stay():
    g = new()
    g.runners = [FIRST]
    throw(g)
    ball_reaches(g, "home")
    g.rng.rolls = [0.99, 0.0]
    g.hit()
    assert g.lights() == set()                   # dark during the sound
    seen = set()
    while g.state == SHOW:
        g.update(0.01)
        seen.add("right" in g.lights())
    assert seen == {True, False}
    assert g.outs == 1 and g.occupied == ["first"]


def test_home_run_shows_off_then_needs_run():
    g = new()
    g.runners = [SECOND, FIRST]
    hit(g, "home", "fast ball", homer=True)
    assert g.state == TROT and names(g).count("tune") == 4
    g.update(20)
    assert g.scores == [0, 0]
    g.events.clear()
    run_to(g, 12)
    settle(g)
    assert g.scores == [3, 0] and g.occupied == []
    assert names(g).count("tune") == 3 and g.stats[0].homers == 1


# ---- running -------------------------------------------------------------
def test_runner_moves_only_while_run_is_held():
    g = new()
    hit(g)
    g.hang = g.timer = 60
    g.run(True)
    g.update(g.runner_time * 2.5)
    assert g.runners == [2] and "B1" in g.lights()
    g.run(False)
    g.update(5)
    assert g.runners == [2]
    g.run(True)
    g.update(g.runner_time * 1.5)
    assert g.runners == [3] and "first" in g.lights()


def test_run_held_from_before_the_hit_must_be_let_go():
    g = new()
    g.run(True)
    hit(g)
    g.update(1.0)
    assert g.runners == [0]
    g.run(False)
    g.run(True)
    g.timer = 60
    g.update(g.runner_time * 1.5)
    assert g.runners == [1]


def test_safe_on_a_base_when_the_light_goes_out():
    g = new()
    hit(g, "home")
    g.timer = 60
    run_to(g, SECOND)
    g.timer = 0.1
    settle(g) or g.update(0.2)
    settle(g)
    assert g.occupied == ["second"] and g.outs == 0
    assert g.stats[0].doubles == 1
    assert last(g, "safe") == ("safe", SECOND, 0)


def caught(runners, batter):
    """The ball comes in with the batter at a place on the path."""
    g = new()
    g.runners = list(runners)
    hit(g)
    g.timer = 60
    run_to(g, batter)
    g.timer = 0.01
    g.update(0.02)
    settle(g)
    return g


@pytest.mark.parametrize("batter", [0, 1, 2])
def test_batter_out_before_first_and_the_others_go_back(batter):
    g = caught([SECOND, FIRST], batter)
    assert g.outs == 1 and g.occupied == ["first", "second"]
    assert g.stats[0].hits == 0


def test_lead_runner_out_and_batter_goes_back_from_an_a_light():
    g = caught([FIRST], 4)
    assert g.outs == 1 and g.occupied == ["first"]


def test_lead_runner_out_and_batter_goes_on_from_a_b_light():
    """The manual's own example: men on first and second, batter at B2."""
    g = caught([SECOND, FIRST], 5)
    assert g.outs == 1 and g.occupied == ["second", "third"]


def test_lone_batter_past_first_is_out_himself():
    g = caught([], 5)
    assert g.outs == 1 and g.occupied == []


def test_runner_from_third_scores_as_the_batter_reaches_first():
    g = caught([THIRD], FIRST)
    assert g.scores == [1, 0] and g.occupied == ["first"]


def test_run_counts_even_if_the_play_ends_in_the_third_out():
    g = new()
    g.runners, g.outs = [THIRD], 2
    hit(g)
    g.timer = 60
    run_to(g, 4)
    g.timer = 0.01
    g.update(0.02)
    settle(g)
    assert g.state == HALF and g.scores == [1, 0]


def test_batter_can_come_all_the_way_home():
    g = new()
    hit(g, "home", "fast ball")
    g.timer = 60
    run_to(g, 12)
    assert g.scores == [1, 0] and g.lights() == {"home", "center"}
    g.timer = 0.01
    g.update(0.02)
    settle(g)
    assert g.state == READY and g.stats[0].homers == 1


def test_runner_speeds_and_time_in_the_field_vary():
    speeds, hangs = set(), set()
    for seed in range(200):
        g = new(seed=seed, only_hit=1)
        g.pitch()
        settle(g)
        speeds.add(g.runner_time)
        hangs.add(round(g.hang, 3))
    assert speeds == set(game.RUNNER_TIMES) and len(hangs) == 8
    assert min(hangs) == 1.18


def test_a_single_can_beat_or_lose_to_the_runner():
    """Whether to run is a real decision, for each length of hit."""
    longest = game.HANG_STEP * 7
    for bases in (1, 2):
        quick = 3 * bases * min(game.RUNNER_TIMES)
        slow = 3 * bases * max(game.RUNNER_TIMES)
        assert quick < game.HANG_TIME[bases]
        assert game.HANG_TIME[bases] < slow < game.HANG_TIME[bases] + longest


# ---- innings and the end -------------------------------------------------
def three_outs(g):
    for _ in range(3):
        hit(g, out=True)


def test_half_innings_wait_for_score():
    g = new()
    three_outs(g)
    assert g.state == HALF and last(g, "half over") == ("half over", 1, 0)
    g.pitch()
    g.update(5)
    assert g.state == HALF
    g.score()
    assert (g.inning, g.team, g.outs, g.state) == (1, 1, 0, READY)
    assert g.display() == ("1000", 3)
    three_outs(g)
    g.score()
    assert (g.inning, g.team) == (2, 0)


def play_out(g):
    while g.state != OVER:
        three_outs(g)
        g.score()
        assert g.inning < 20


def test_game_ends_after_five_innings_and_may_be_a_tie():
    g = new()
    play_out(g)
    assert g.inning == 5 and g.scores == [0, 0]
    assert names(g).count("half over") == 9
    assert names(g).count("game over") == 1
    assert g.display() == ("0000", None)
    g.pitch(), g.score(), g.update(9)
    assert g.state == OVER


def test_last_half_is_played_even_when_home_leads():
    g = new()
    g.scores = [0, 9]
    play_out(g)
    assert names(g).count("half over") == 9


def test_extra_innings_only_when_tied():
    g = new(innings=1, extra_innings=True)
    three_outs(g)
    g.score()
    three_outs(g)
    assert g.state == HALF
    g.score()
    g.scores[0] = 1
    play_out(g)
    assert g.inning == 2


def test_new_game_starts_clean():
    old = new()
    old.scores[0] = 4
    old.stats[0].homers = 2
    assert new().scores == [0, 0] and new().stats[0].homers == 0


# ---- levels, enhanced games and practice ---------------------------------
def test_classic_rules_are_the_defaults():
    r = Rules()
    assert (r.innings, r.extra_innings, r.pitches, r.speed, r.wide_swing) \
        == (5, False, "original", 1.0, False)


def test_level_changes_between_plays_only():
    g = new()
    g.set_pro(2)
    assert g.pro == 2
    g.pitch()
    g.set_pro(1)
    assert g.pro == 2


def test_enhanced_pitches_and_speed():
    seen = set()
    for seed in range(80):
        g = Game(Rules(pitches="extra"), random.Random(seed))
        g.pitch()
        seen.add(g.pitch_name)
    assert seen == set(PITCHES)
    assert pitch_time("fast ball", 0, 1, 0.5) == 2 * pitch_time("fast ball",
                                                                0)


def test_wide_swing_forgives_a_near_miss():
    for spot, wide, strikes in (("p5", True, 0), ("p5", False, 1),
                                ("catcher", True, 0), ("p4", True, 1)):
        g = new(wide_swing=wide)
        throw(g)
        ball_reaches(g, spot)
        g.rng.rolls = [0.99, 0.99]
        g.hit()
        assert g.strikes == strikes


def test_sound_delay_judges_where_the_ball_was_heard():
    g = new()
    throw(g)
    ball_reaches(g, "catcher")
    g.update(0.03)
    g.rng.rolls = [0.99, 0.99]
    g.hit(delay=0.06)
    assert g.swing.spot == "back" and g.strikes == 0


def test_endless_practice_never_changes_sides():
    g = new(endless=True)
    three_outs(g)
    three_outs(g)
    assert g.state == READY and (g.inning, g.team, g.outs) == (1, 0, 0)


def test_practice_throws_the_pitch_you_choose_and_gives_you_hits():
    g = new(only_pitch="curve ball")
    g.pitch()
    assert g.pitch_name == "curve ball"
    g = new(only_hit=2)
    g.pitch()
    settle(g)
    assert g.state == LIVE and g.hit_bases == 2


@pytest.mark.parametrize("level", LEVELS)
def test_computer_batter_plays_whole_games(level):
    rng = random.Random(8)
    g, computer = Game(rng=rng), Opponent(level, rng)
    for _ in range(400000):
        if g.state == HALF:
            g.score()
        computer.update(g, 0.01)
        g.update(0.01)
        g.events.clear()
        assert g.lights() <= LIGHTS
        if g.state == OVER:
            break
    assert g.state == OVER and sum(g.scores) > 0


def test_random_keys_never_break_a_game():
    rng = random.Random(6)
    g = Game(rng=rng)
    for _ in range(60000):
        rng.choice([g.pitch, g.hit, g.score, lambda: g.run(True),
                    lambda: g.run(False), lambda: None])()
        g.update(rng.random() * 0.2)
        assert g.lights() <= LIGHTS and len(g.display()[0]) == 4
        assert 0 <= g.outs <= 3 and g.strikes <= 3 and g.balls <= 4
        assert len(g.runners) <= 4 and g.runners == sorted(
            g.runners, reverse=True)
        g.events.clear()
        if g.state == OVER:
            g = Game(rng=rng)


def test_every_fielder_can_get_the_ball():
    assert {fielder_for(z, p.bases[z]) for p in PITCHES.values()
            for z in range(3)} == set(game.FIELDERS)
    assert CATCHER == len(STRAIGHT) - 1
