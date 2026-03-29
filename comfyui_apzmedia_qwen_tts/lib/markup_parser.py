"""Parse [voice: description] text [/voice] segments (state machine, no regex on full script)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

OPEN_TAG = "[voice:"
CLOSE_TAG = "[/voice]"


@dataclass
class Segment:
    voice_description: str
    text: str


class MarkupParseError(ValueError):
    pass


def parse_script(script: str, default_voice: str = "") -> List[Segment]:
    """
    Split script into segments. Text outside tags uses default_voice as voice_description.
    Unclosed [voice: or missing [/voice] raises MarkupParseError.
    """
    if not script:
        return [Segment(voice_description=default_voice, text="")]

    segments: List[Segment] = []
    i = 0
    n = len(script)

    while i < n:
        start = script.find(OPEN_TAG, i)
        if start == -1:
            tail = script[i:]
            if tail:
                segments.append(Segment(voice_description=default_voice, text=tail))
            break
        if start > i:
            segments.append(Segment(voice_description=default_voice, text=script[i:start]))
        desc_start = start + len(OPEN_TAG)
        desc_end = script.find("]", desc_start)
        if desc_end == -1:
            raise MarkupParseError(
                f"Unclosed {OPEN_TAG!r} tag starting at character {start}"
            )
        desc = script[desc_start:desc_end].strip()
        inner_start = desc_end + 1
        close_idx = script.find(CLOSE_TAG, inner_start)
        if close_idx == -1:
            raise MarkupParseError(
                f"Missing {CLOSE_TAG!r} for [voice:...] block near character {start}"
            )
        inner = script[inner_start:close_idx].strip()
        segments.append(Segment(voice_description=desc, text=inner))
        i = close_idx + len(CLOSE_TAG)

    if not segments:
        return [Segment(voice_description=default_voice, text=script)]
    return segments
