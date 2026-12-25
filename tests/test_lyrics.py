from chitti import lyrics


def test_lrc_round_trip():
    text = "[00:05.00] first\n[01:02.50] second"
    assert lyrics.parse_lrc(text) == [(5.0, "first"), (62.5, "second")]
    assert lyrics.to_lrc(lyrics.parse_lrc(text)) == text


def test_lrc_ignores_tags_and_handles_repeats():
    text = "[ar: someone]\n[00:10.00][00:20.00] chorus"
    assert lyrics.parse_lrc(text) == [(10.0, "chorus"), (20.0, "chorus")]


def test_shift_never_goes_below_zero():
    assert lyrics.shift("[00:01.00] a", -5) == "[00:00.00] a"


def test_romanize():
    assert lyrics.romanize("చిట్టి చిలకా") == "chitti chilakaa"
    assert lyrics.romanize("अम्मा") == "ammaa"
    assert lyrics.romanize("काम") == "kaam"
    assert lyrics.romanize("कहाँ") == "kahaan"
    assert lyrics.romanize("Hello baby") == "Hello baby"
