# APZmedia Qwen TTS

## What This Is

A polished ComfyUI custom node suite for Qwen3-TTS, built for publishing via GitHub and ComfyUI Manager. It replaces and extends the SLVGITHUB/QWEN3_TTS_DVA fork with a fully English interface, a voice library system for storing and reusing designed voices, a VoiceDesign node for natural-language casting and direction, per-segment emotion control via inline markup, and a flexible audio saver that writes outside the ComfyUI folder.

## Core Value

A ComfyUI user can design a voice, save it to a named library, and generate directed multi-emotion speech — all without touching code or dealing with Russian labels.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] All node labels, defaults, tooltips, and error messages are in English (no Russian/Cyrillic)
- [ ] VoiceDesign node: single natural-language field describing voice character + emotional direction (e.g. "warm female voice, slightly nervous and rushing")
- [ ] Segmented generation: inline markup `[voice: description] text [/voice]` splits text into segments, generates each with its own voice description, concatenates audio output
- [ ] Voice Library Save node: saves a generated/cloned voice audio to a named folder (configurable path), with metadata (name, description, date)
- [ ] Voice Library Loader node: user sets source folder path, browses saved voices by name, outputs reference audio ready for VoiceClone generation
- [ ] VoiceClone Generate node: takes reference audio from library or recording, generates speech in that voice
- [ ] Audio Saver node: accepts absolute path + filename template with tokens ({date}, {speaker}, {text_preview}), falls back to ComfyUI output folder if path is invalid
- [ ] All existing DVA nodes cleaned up: clearer widget labels, correct English strings, consistent node naming under APZmedia prefix
- [ ] Publishable as a ComfyUI Manager package: proper pyproject.toml, README, node registration

### Out of Scope

- Training custom TTS models — this wraps Qwen3-TTS inference only
- Audio-level emotion mixing (blending waveforms) — replaced by natural-language direction approach
- DashScope/cloud API integration — local model inference only for v1
- GUI outside of ComfyUI — nodes only, no standalone app

## Context

- Based on fork: https://github.com/SLVGITHUB/QWEN3_TTS_DVA
- Upstream model: https://github.com/QwenLM/Qwen3-TTS
- Qwen3-TTS API uses `instruct` string for emotion/style direction (natural language, not enums)
- Three model variants: Base (voice cloning), CustomVoice (9 preset speakers), VoiceDesign (arbitrary voice from description)
- VoiceClonePromptItem is a pre-computed speaker embedding reusable across generations — the basis for the voice library
- Voice library flow: VoiceDesign → save audio → Voice Library Save → Voice Library Loader → VoiceClone Generate
- DVA fork has 7 nodes; most have Russian UI strings, unclear widget names, and the emotion mixer (comma-separated weight strings) is being replaced entirely
- Target users: ComfyUI power users doing voiceover, audiobook, podcast, game dialogue work

## Constraints

- **Compatibility**: Must work with ComfyUI node registration conventions (NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS)
- **Dependencies**: qwen-tts ≥0.1.0, torch ≥2.0.0, transformers ≥4.37.0, soundfile ≥0.12.0, numpy ≥1.24.0
- **Python**: 3.8+ minimum
- **Audio format**: Voice library stores WAV (16-bit PCM); saver supports configurable sample rate 8–48kHz
- **No breaking changes to model API**: Must use Qwen3-TTS public API only (no monkey-patching internals)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Replace emotion mixer with VoiceDesign + instruct approach | Audio waveform mixing doesn't produce meaningful emotion blends; natural language direction is how the model actually works | — Pending |
| Inline markup for per-segment emotion (`[voice: ...]`) | Simpler than multiple input sockets in ComfyUI; entire script stays in one text widget | — Pending |
| Voice library as a folder of WAV + JSON metadata files | Portable, inspectable, no database dependency; users can manage voices in Finder/Explorer | — Pending |
| APZmedia prefix for all node names | Avoids collision with DVA fork if both installed; clear brand identity for ComfyUI Manager | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition:**
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone:**
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-03-28 after initialization*
