"""Step 7: rules and scores for Guess the Song. No Streamlit code in here."""
import json
import random
from dataclasses import asdict, dataclass, field
from pathlib import Path

SAVE_FILE = Path(__file__).resolve().parent.parent / "data" / "game.json"
TURN_POINTS = 10   # the team whose turn it is
STEAL_POINTS = 5   # another team answers instead


@dataclass
class Game:
    teams: list[str]
    song_ids: list[str]       # one per round, already shuffled
    clip_seconds: int = 20
    round: int = 0
    scores: dict[str, int] = field(default_factory=dict)
    revealed: bool = False
    clip_position: float = 0.3  # where the clip starts, as a fraction of the song
    winner: str = ""            # who got the current round, "" if nobody yet

    @property
    def finished(self) -> bool:
        return self.round >= len(self.song_ids)

    @property
    def turn(self) -> str:
        return self.teams[self.round % len(self.teams)]

    @property
    def song_id(self) -> str:
        return self.song_ids[self.round]

    def award(self, team: str | None) -> None:
        """Give the round to a team (None means nobody) and reveal the answer."""
        if self.revealed:
            return
        if team:
            self.scores[team] += TURN_POINTS if team == self.turn else STEAL_POINTS
            self.winner = team
        self.revealed = True

    def adjust(self, team: str, points: int) -> None:
        self.scores[team] += points

    def next_round(self) -> None:
        self.round += 1
        self.revealed = False
        self.winner = ""
        self.clip_position = random_position()

    def new_clip(self) -> None:
        self.clip_position = random_position()

    def clip_start(self, duration: float) -> float:
        latest = max(duration - self.clip_seconds, 0)
        return min(self.clip_position * duration, latest)

    def leaders(self) -> list[str]:
        best = max(self.scores.values())
        return [team for team, score in self.scores.items() if score == best]


def random_position() -> float:
    # Skip the very start (silence, intros) and the fade-out at the end.
    return random.uniform(0.15, 0.7)


def new_game(teams: list[str], song_ids: list[str], rounds_per_team: int,
             clip_seconds: int = 20) -> Game:
    teams = [t.strip() for t in teams if t.strip()]
    if len(teams) < 2:
        raise ValueError("Enter at least two team names.")
    if len({t.lower() for t in teams}) != len(teams):
        raise ValueError("Team names must be different.")
    if len(song_ids) < len(teams):
        raise ValueError(f"Add at least {len(teams)} songs, one per team.")

    # Every team gets the same number of turns, and no song repeats.
    turns = min(rounds_per_team, len(song_ids) // len(teams))
    picked = random.sample(song_ids, turns * len(teams))
    return Game(teams=teams, song_ids=picked, clip_seconds=clip_seconds,
                scores={t: 0 for t in teams}, clip_position=random_position())


def save(game: Game, path: Path = SAVE_FILE) -> None:
    """Keep the scores safe if the browser is refreshed mid-event."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(game), ensure_ascii=False), encoding="utf-8")


def load(path: Path = SAVE_FILE) -> Game | None:
    if not path.exists():
        return None
    return Game(**json.loads(path.read_text(encoding="utf-8")))


def clear(path: Path = SAVE_FILE) -> None:
    path.unlink(missing_ok=True)
