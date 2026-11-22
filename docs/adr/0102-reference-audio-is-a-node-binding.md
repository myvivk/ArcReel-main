---
status: accepted
---

# Reference audio is a node binding

## Decision

A workflow video endpoint may bind the semantic key `reference_audios`. Its targets are audio-loader nodes (normally `LoadAudio`) whose output feeds an autogrow input named `ref_audios.ref_audio_N`. The binding answers **which loader nodes are reference-audio slots**; the slot number `N` always comes from the wiring in the workflow, not from the binding order, so the key is multi-select and order-free.

Three states follow `docs/adr/0082`:

- A non-empty list writes uploaded reference audio only into the bound slots.
- An empty list means the author confirmed the workflow accepts no reference audio; capabilities report none.
- A missing key means "never inferred". Stored definitions keep working through the previous name-based convention, so upgrading does not silently drop audio. Opening and saving the endpoint persists the binding.

Inference adds candidates from any audio loader whose downstream consumer input starts with `ref_audios.ref_audio_`, independent of the model node's `class_type`. The same rules pass now also recognise `MiniMaxH3AudioConditioningT8` as a holder of `prompt` and of `ref_images.ref_image_N` reference-image slots.

## Context

Reference audio was introduced in the RunningHub integration with convention-only detection: the request builder scanned the workflow for `ref_audios.ref_audio_N` consumers, and capabilities counted those slots. That kept the first delivery small, but it contradicted the "node bindings are the only truth" rule: the binding editor showed twelve video keys, no audio row, and no way to confirm or correct which `LoadAudio` nodes carried voice references. Authors of workflows with both a driving audio input and reference-audio slots could not tell the two apart from the UI.

## Propagation

- `build_workflow` resolves bound targets, sorts them by `N`, and writes uploads in that order. Slots outside the binding keep their literal values.
- `binding_video_capabilities` counts `reference_audio_mode` / `max_reference_audio_count` from the bound targets, falling back to the convention for definitions that predate the key.
- Endpoint-test previews fill reference-audio placeholders next to image placeholders.

## Tradeoffs

A workflow whose reference-audio slots are not wired through `ref_audios.ref_audio_N` cannot be bound without changing the workflow or the convention; the key is not a generic "any audio input" escape hatch. Binding a `LoadAudio` that feeds a different input (driving audio, background music) is ignored at build time rather than rejected at save time, because the UI cannot know the author's intent; the ignored target has no audio slot to write into.

The order-free key means the UI cannot express "upload file 0 into slot 2" beyond what the workflow wiring already says. That is intentional: the model's `ref_audio_N` order is the contract, and the application's reference-audio list is already ordered by first speech.

## Verification

Python lint/type analysis and static review; no tests are run or edited. The rule table and the schema are validated when loaded, and the new key was exercised against the stored MiniMax H3 workflow definition.
