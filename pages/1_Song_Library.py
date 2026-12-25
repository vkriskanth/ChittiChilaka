"""Step 6: add songs before the event, listen to them and fix their details."""
import streamlit as st

from chitti import library, lyrics, players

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

st.subheader(f"Songs in the library: {len(songs)}")
song_id = st.selectbox("Choose a song", list(songs),
                       format_func=lambda i: f"{songs[i].title}  ({songs[i].language})")
song = songs[song_id]

details, listen, words = st.tabs(["Details", "Listen", "Lyrics"])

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

# ---- Step 9: lyrics --------------------------------------------------------
def save_lyrics(text: str) -> None:
    song.lyrics = text.strip()
    library.save(song)
    st.session_state.pop(f"text-{song.id}", None)  # reload the text box
    st.rerun()


with words:
    count = len(lyrics.parse_lrc(song.lyrics))
    if count:
        st.success(f"{count} timed lines. Ready for karaoke.")
    else:
        st.info("No timed lyrics yet. Search online, or paste them and tap the timing.")

    st.markdown("**1. Search online**")
    query = st.text_input("Search words", f"{song.title} {song.movie}".strip(),
                          key=f"query-{song.id}")
    if st.button("Search", key=f"search-{song.id}"):
        try:
            st.session_state.found = (song.id, lyrics.search(query))
        except Exception as error:
            st.error(f"Search failed: {error}")
    found_for, found = st.session_state.get("found", ("", []))
    if found_for == song.id:
        if not found:
            st.warning("Nothing found. Paste the lyrics below instead.")
        else:
            pick = st.selectbox(
                "Matches", range(len(found)),
                format_func=lambda i: f"{found[i]['title']} · {found[i]['album']} · "
                                      f"{found[i]['duration'] - song.duration:+.0f} s vs your video")
            st.text("\n".join(found[pick]["lyrics"].splitlines()[:6]))
            if st.button("Use these lyrics", key=f"use-{song.id}"):
                save_lyrics(found[pick]["lyrics"])

    st.markdown("**2. Or paste and edit**")
    text = st.text_area("One line of the song per line", song.lyrics, height=250,
                        key=f"text-{song.id}")
    if st.button("Save text", key=f"save-{song.id}"):
        save_lyrics(text)

    st.markdown("**3. Tap the timing**")
    plain = [lyrics.STAMP.sub("", line).strip() for line in song.lyrics.splitlines()]
    plain = [line for line in plain if line]
    if not plain:
        st.caption("Save some lyrics first.")
    elif song.ready and st.toggle("Open the tap timer", key=f"tap-{song.id}"):
        times = players.tap_timer(song.original, plain, key=f"timer-{song.id}")
        if times and len(times) == len(plain):
            save_lyrics(lyrics.to_lrc(list(zip(times, plain))))
