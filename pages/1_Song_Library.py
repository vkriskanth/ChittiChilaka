"""Step 6: add songs before the event, listen to them and fix their details."""
import streamlit as st

from chitti import library

st.set_page_config(page_title="Song Library", page_icon="🎵")
st.title("🎵 Song Library")

# ---- Add songs -------------------------------------------------------------
with st.form("add", clear_on_submit=True):
    links = st.text_area("YouTube links, one per line")
    language = st.selectbox("Language of these songs", library.LANGUAGES)
    submitted = st.form_submit_button("Prepare songs", type="primary")

if submitted:
    urls = [line.strip() for line in links.splitlines() if line.strip()]
    for number, url in enumerate(urls, 1):
        with st.status(f"Song {number} of {len(urls)}", expanded=True) as status:
            try:
                song = library.add_from_youtube(url, language, progress=st.write)
                status.update(label=f"Ready: {song.title}", state="complete", expanded=False)
            except Exception as error:  # one bad link must not stop the rest
                st.error(str(error))
                status.update(label=f"Failed: {url}", state="error")

# ---- Look after the library ------------------------------------------------
songs = {s.id: s for s in library.all_songs()}
if not songs:
    st.info("No songs yet. Paste some links above.")
    st.stop()

st.subheader(f"{len(songs)} songs")
song_id = st.selectbox("Choose a song", list(songs),
                       format_func=lambda i: f"{songs[i].title}  ({songs[i].language})")
song = songs[song_id]

details, listen = st.tabs(["Details", "Listen"])

with details:
    with st.form(f"details-{song.id}"):
        title = st.text_input("Song title", song.title)
        movie = st.text_input("Movie or album", song.movie)
        language = st.selectbox("Language", library.LANGUAGES,
                                index=library.LANGUAGES.index(song.language))
        if st.form_submit_button("Save details"):
            song.title, song.movie, song.language = title.strip(), movie.strip(), language
            library.save(song)
            st.rerun()
    if st.checkbox("I want to delete this song", key=f"sure-{song.id}"):
        if st.button("Delete"):
            library.delete(song.id)
            st.rerun()

with listen:
    if song.ready:
        st.write("Instrumental (what the teams will hear)")
        st.audio(str(song.instrumental))
        st.write("Original")
        st.audio(str(song.original))
    else:
        st.warning("Audio is missing. Delete this song and add it again.")
