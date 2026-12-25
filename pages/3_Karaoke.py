"""Step 10: sing along."""
import streamlit as st

from chitti import library, lyrics, players

st.set_page_config(page_title="Karaoke", page_icon="🎤", layout="wide")
st.title("🎤 Karaoke")

songs = {s.id: s for s in library.all_songs() if s.ready and lyrics.parse_lrc(s.lyrics)}
if not songs:
    st.info("No song has timed lyrics yet. Add them in Song Library → Lyrics.")
    st.stop()

song_id = st.selectbox("Song", list(songs),
                       format_func=lambda i: f"{songs[i].title}  ({songs[i].language})")
song = songs[song_id]
guide = st.toggle("Keep the singer's voice (for practice)")

offset = players.karaoke(song.original if guide else song.instrumental, song.lyrics,
                         key=f"karaoke-{song.id}")
if offset:
    song.lyrics = lyrics.shift(song.lyrics, offset)
    library.save(song)
    st.rerun()
