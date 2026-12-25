"""Step 8: the host's screen for Guess the Song."""
import streamlit as st

from chitti import game as rules
from chitti import library, media

st.set_page_config(page_title="Guess the Song", page_icon="🎯")
st.title("🎯 Guess the Song")


@st.cache_data(max_entries=20, show_spinner=False)
def cut(path: str, start: float, length: int) -> bytes:
    return media.clip(path, start, length)


if "game" not in st.session_state:
    st.session_state.game = rules.load()  # survive a browser refresh
game = st.session_state.game


def keep(new_state) -> None:
    st.session_state.game = new_state
    if new_state:
        rules.save(new_state)
    else:
        rules.clear()
    st.rerun()


# ---- Setup -----------------------------------------------------------------
if game is None:
    ready = [s for s in library.all_songs() if s.ready]
    languages = st.multiselect("Songs from", library.LANGUAGES, default=library.LANGUAGES)
    pool = [s.id for s in ready if s.language in languages]
    st.caption(f"Songs available: {len(pool)}")

    count = st.number_input("Number of teams", 2, 8, 2)
    columns = st.columns(2)
    teams = [columns[i % 2].text_input(f"Team {i + 1}", f"Team {i + 1}", key=f"team{i}")
             for i in range(count)]
    rounds = st.slider("Turns for each team", 1, 15, 5)
    seconds = st.slider("Clip length (seconds)", 5, 45, 20, step=5)

    if st.button("Start game", type="primary"):
        try:
            keep(rules.new_game(teams, pool, rounds, seconds))
        except ValueError as error:
            st.error(str(error))
    st.stop()

# ---- Scoreboard ------------------------------------------------------------
for column, (team, score) in zip(st.columns(len(game.scores)), game.scores.items()):
    column.metric(team, score)

with st.expander("Correct a score or end the game"):
    team = st.selectbox("Team", game.teams)
    left, right = st.columns(2)
    if left.button("+5 points"):
        game.adjust(team, 5)
        keep(game)
    if right.button("-5 points"):
        game.adjust(team, -5)
        keep(game)
    if st.button("End game and start over"):
        keep(None)

# ---- Finished --------------------------------------------------------------
if game.finished:
    winners = game.leaders()
    st.balloons()
    st.header(("🏆 Winner: " if len(winners) == 1 else "🤝 Tie: ") + " and ".join(winners))
    if st.button("New game", type="primary"):
        keep(None)
    st.stop()

# ---- One round -------------------------------------------------------------
st.subheader(f"Song {game.round + 1} of {len(game.song_ids)} · {game.turn}'s turn")

try:
    song = library.load(game.song_id)
except FileNotFoundError:
    song = None
if song is None or not song.ready:
    st.warning("This song is no longer in the library.")
    if st.button("Skip it"):
        game.next_round()
        keep(game)
    st.stop()

start = game.clip_start(song.duration)
clip = cut(str(song.instrumental), start, game.clip_seconds)

if not game.revealed:
    st.audio(clip, format="audio/mp3")
    if st.button("Try a different part of the song"):
        game.new_clip()
        keep(game)
    st.write("**Who got it?**")
    for column, team in zip(st.columns(len(game.teams)), game.teams):
        if column.button(f"✅ {team}", key=f"win-{team}", use_container_width=True):
            game.award(team)
            keep(game)
    if st.button("Nobody, show the answer"):
        game.award(None)
        keep(game)
else:
    st.success(f"**{song.title}**" + (f" · {song.movie}" if song.movie else ""))
    st.write(f"Point to {game.winner}" if game.winner else "No points this time")
    st.audio(str(song.original), start_time=int(start), autoplay=True)
    if st.button("Next song", type="primary"):
        game.next_round()
        keep(game)
