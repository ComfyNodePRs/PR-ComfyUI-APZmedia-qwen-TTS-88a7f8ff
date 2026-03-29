import pytest

from comfyui_apzmedia_qwen_tts.lib.markup_parser import MarkupParseError, parse_script


def test_plain_text_uses_default_voice():
    segs = parse_script("Hello world", default_voice="default")
    assert len(segs) == 1
    assert segs[0].voice_description == "default"
    assert segs[0].text == "Hello world"


def test_tagged_segment():
    segs = parse_script("[voice: warm] Hi there [/voice]", default_voice="d")
    assert len(segs) == 1
    assert segs[0].voice_description == "warm"
    assert segs[0].text == "Hi there"


def test_mixed_plain_and_tagged():
    segs = parse_script('Intro [voice: angry] No! [/voice] outro', default_voice="calm")
    assert len(segs) == 3
    assert segs[0].voice_description == "calm" and segs[0].text == "Intro "
    assert segs[1].voice_description == "angry" and segs[1].text == "No!"
    assert segs[2].voice_description == "calm" and segs[2].text == " outro"


def test_unclosed_open_raises():
    with pytest.raises(MarkupParseError):
        parse_script("[voice: x] no close")


def test_missing_close_tag_raises():
    with pytest.raises(MarkupParseError):
        parse_script("[voice: x] text")
