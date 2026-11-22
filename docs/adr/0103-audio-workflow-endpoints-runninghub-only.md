---
status: accepted
---

# Audio workflow endpoints are RunningHub-only for now

## Decision

A ComfyUI / RunningHub workflow endpoint may declare `media_type: audio`. Audio endpoints use four semantic keys — `text`, `voice`, `language`, `output` — and `text` + `output` are required. Inference for audio workflows runs from `inference_rules.audio.json`, whose first entry recognises the Qwen3 TTS Voice Design shape (`TDQwen3TTSVoiceDesign` with `text` / `instruct` / `language`, output `SaveAudio`).

The runtime adapter is `RunningHubAudioBackend`, wrapped by the existing `CustomAudioBackend`. It submits the workflow through the same RunningHub create/poll/artifact path as video and image endpoints, downloads the produced audio, and reports `characters = len(text)` for billing. Voices are a small built-in preset catalog: the project stores a preset id, and the backend maps it to the natural-language voice description the workflow expects. An unknown non-empty voice value is passed through as a description.

Local ComfyUI audio is deliberately not implemented: the endpoint spec raises `provider_unsupported_media` for an audio definition driven by a non-RunningHub provider. Audio artifact suffixes (`.flac`, `.wav`, `.mp3`) and container magic (`fLaC`, `RIFF/WAVE`, `ID3`/MPEG frame sync) are registered at the shared artifact layer.

## Context

RunningHub workflows can already be imported and run as image or video endpoints, but the TTS lane only accepted built-in audio endpoints (`openai-tts`, `dashscope`). A user with a Qwen3 TTS workflow had no way to bind text/voice/language and no `AudioBackend` to drive it. The broader design in `方案设计/8. RunningHub 供应商接入方案.md` estimated a generic audio-workflow extension; this change delivers the narrow slice needed for one workflow without committing to generic audio inference or local ComfyUI transport.

## Mapping

- `text` → the node input that carries the text, normally `TDQwen3TTSVoiceDesign.text`.
- `voice` → the voice-description input, normally `instruct`. Presets live in `RunningHubAudioBackend`; labels are i18n keys rendered by the route layer. Descriptions follow the twelve dimensions Qwen's VoiceDesign examples use (gender, pitch, speed, volume, age, clarity, fluency, accent, texture, emotion, tone, personality). The character sample dialog composes them from the character's `voice_style` and profile, so a bare style such as "十五岁少年，嗓音清亮冷峻" gains an explicit gender and the missing technical dimensions instead of being sent verbatim.
- `language` → the workflow's language input, passed through from `AudioSynthesisRequest.language_type` (default `Chinese`).
- `output` → the saving node (`SaveAudio`); `PreviewAudio` is excluded because it does not write a file.
- The downloaded artifact is normalized to WAV with the bundled ffmpeg before the synthesis result is returned. Audio resource paths are fixed to `.wav`, and the narration path re-checks the container against that extension; writing FLAC bytes into a `.wav` path makes the voice sample, narration and reference-audio checks fail with an unparsable-audio error.

## Tradeoffs

- The voice catalog is fixed in the backend, so adding presets requires a code change rather than a definition edit. That keeps project settings stable across model switches; a free-text voice editor is not part of the TTS contract.
- `speed` is not supported by this workflow, so the endpoint declares only `text_to_speech` and the project speed setting has no effect.
- The endpoint-test section stays hidden for audio endpoints: its request preview and trial-run cards are shaped around image/video assets. Audio endpoints are exercised through narration generation.
- The pull dialog still creates a video definition; the user switches the media type to speech in the endpoint detail before saving. This keeps the pull request contract unchanged.

## Verification

Python lint and type analysis; the live RunningHub workflow was pulled read-only and its audio inference, definition validation, endpoint spec construction and workflow writing were exercised without submitting a task. No tests are run or edited, and no coins are spent during verification.
