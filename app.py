"""Entry point: menu and home page. Run with: run.bat"""
import streamlit as st

from chitti import library, lyrics


def home() -> None:
    st.title("🦜 చిట్టి చిలక · ChittiChilaka")
    songs = library.all_songs()
    timed = sum(bool(lyrics.parse_lrc(s.lyrics)) for s in songs)
    left, right = st.columns(2)
    left.metric("Songs ready", sum(s.ready for s in songs))
    right.metric("With karaoke lyrics", timed)
    st.markdown(
        "1. **Before the event:** add songs in *Song Library* and listen to each one.\n"
        "2. **Guess the Song:** set up teams and play.\n"
        "3. **Karaoke:** pick a song and sing."
    )


st.navigation([
    st.Page(home, title="Home", icon="🏠", default=True),
    st.Page("pages/1_Song_Library.py", title="Song Library", icon="🎵"),
    st.Page("pages/2_Guess_the_Song.py", title="Guess the Song", icon="🎯"),
    st.Page("pages/3_Karaoke.py", title="Karaoke", icon="🎤"),
]).run()
