from chitti import library


def test_guess_names():
    title = "Butta Bomma Full Video Song (4K) | Ala Vaikunthapurramuloo | Allu Arjun"
    assert library.guess_names(title) == ("Butta Bomma", "Ala Vaikunthapurramuloo")


def test_song_save_load_delete(tmp_path, monkeypatch):
    monkeypatch.setattr(library, "SONGS_DIR", tmp_path)
    song = library.Song(id="abc", title="చిట్టి చిలకా")
    library.save(song)
    assert library.all_songs() == [song]
    library.delete("abc")
    assert library.all_songs() == []
