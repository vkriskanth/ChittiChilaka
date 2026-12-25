import pytest

from chitti import game

SONGS = [f"song{i}" for i in range(7)]


def make(**kwargs):
    return game.new_game(["Red", "Blue"], SONGS, rounds_per_team=5, **kwargs)


def test_every_team_gets_equal_turns_without_repeats():
    g = make()
    assert len(g.song_ids) == 6
    assert len(set(g.song_ids)) == 6


def test_turn_and_steal_points():
    g = make()
    g.award("Red")            # Red's turn
    g.next_round()
    g.award("Red")            # Blue's turn, Red steals
    assert g.scores == {"Red": 15, "Blue": 0}
    assert g.leaders() == ["Red"]


def test_a_round_scores_only_once():
    g = make()
    g.award("Red")
    g.award("Red")
    assert g.scores["Red"] == 10


def test_game_finishes():
    g = make()
    for _ in g.song_ids:
        g.award(None)
        g.next_round()
    assert g.finished


@pytest.mark.parametrize("teams", [["Solo"], ["A", "a"], ["A", " "]])
def test_bad_team_lists(teams):
    with pytest.raises(ValueError):
        game.new_game(teams, SONGS, 2)


def test_clip_stays_inside_song():
    g = make(clip_seconds=30)
    g.clip_position = 0.7
    assert g.clip_start(40) == 10
    assert g.clip_start(10) == 0


def test_save_and_load(tmp_path):
    g = make()
    g.award("Blue")
    game.save(g, tmp_path / "game.json")
    assert game.load(tmp_path / "game.json") == g
