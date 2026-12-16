<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README_zh.md
- internal/workbench/workbench.go
- internal/workbench/workbench_test.go
- web/src/shared/i18n/catalogs/en.json
- web/src/shared/i18n/catalogs/zh-cn.json
- web/src/shared/workbench.ts

</details>



## Purpose and Scope

This page provides technical definitions for yovoice-specific domain concepts, architectural components, data structures, and AI models. Each term maps directly to its underlying implementation in the Go backend service, React web UI, or inference engine layers.

---

## Core Domain Terms

### audio.cpp
The native C++ inference engine responsible for executing local text-to-speech, voice cloning, music generation, and sound synthesis models. It communicates with the Go backend through process management and IPC protocols, executing models on Apple Silicon Metal or NVIDIA CUDA.
- **Code Pointers**: `internal/engine/engine.go`, `internal/workbench/workbench.go`
- **Sources**: `internal/workbench/workbench.go:37-58`

### Draft
The core document and project entity representing an editable workspace session. A `Draft` holds synthesis settings, text scripts, subtitle cues, timeline structures, and score definitions depending on the project kind (`text`, `story`, `music`, `score`).
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/schema/draft.go`
- **Sources**: `web/src/shared/workbench.ts:32-33`

### Take (Generation)
A versioned, point-in-time record of generated audio output. Every time a user executes a generation task, yovoice preserves the output as a `Generation` (Take) that includes its own unique ID, file name, duration, and a snapshot of the `SynthesisSettings` used to produce it. This enables side-by-side comparison, auditioning, and reuse.
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/schema/state.go`
- **Sources**: `web/src/shared/workbench.ts:63`

### Stem
An individual audio track or discrete channel component (e.g., vocals, drums, bass, or individual instrument parts) exported separately from a multi-track score or timeline project.
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/score/`
- **Sources**: `web/src/shared/workbench.ts:28-29`

### Activity
The backend representation of an asynchronous, long-running background operation (such as model downloading, runtime installation, or speech synthesis). Activities track progress, status (`running`, `completed`, `failed`, `cancelled`), error metadata, and are broadcast to the client via state synchronization events.
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/workbench/workbench.go`
- **Sources**: `internal/workbench/workbench.go:110-123`, `web/src/shared/workbench.ts:69-71`

### Data Root
The local-first storage directory (`~/.yovoice` by default) containing the SQLite transaction store (`yovoice.db`), uploaded voice samples, generated media assets, downloaded models, logs, and runtimes.
- **Code Pointers**: `internal/store/store.go`, `internal/workbench/workbench.go`
- **Sources**: `internal/workbench/workbench.go:45-74`

### SoundFont
A General MIDI sound bank file (`.sf2` / `.sf3`) utilized by the score rendering engine via `go-meltysynth` to synthesize multi-track MIDI arrangements into audio waveforms.
- **Code Pointers**: `internal/score/`, `web/src/shared/workbench.ts`
- **Sources**: `web/src/shared/workbench.ts:29-31`

### Ripple Delete / Regenerate Mode
A timeline editing behavior where modifying, inserting, or deleting audio clips or timeline segments automatically shifts subsequent clips forward or backward in time (`ripple`), as opposed to leaving gaps or overwriting existing clips (`preserve`).
- **Code Pointers**: `web/src/shared/workbench.ts`, `internal/schema/`
- **Sources**: `web/src/shared/workbench.ts:23`, `web/src/shared/workbench.ts:62`

### Ducking
An audio engineering parameter (`duckDb`) assigned to an `AudioLane` that automatically attenuates (lowers) the volume level of background music or accompaniment tracks when a primary voice or dialogue track is active.
- **Code Pointers**: `web/src/shared/workbench.ts`
- **Sources**: `web/src/shared/workbench.ts:20`

### MCP (Model Context Protocol)
A standardized protocol implementation integrated into yovoice’s remote and local service layers, enabling AI assistants (such as Cursor or Claude Code) to directly discover and execute tools like `render_score` or speech generation tasks.
- **Code Pointers**: `internal/remote/mcp.go`, `docs/api.md`
- **Sources**: `CHANGELOG.md:16-51`

### OrcaRouter
The internal AI provider client and routing layer that handles connections to external LLM providers (DeepSeek, Qwen, Zhipu, OpenAI, Anthropic, OpenRouter, and local Ollama) for AI-assisted lyrics, title, and score composition.
- **Code Pointers**: `internal/llm/`, `CHANGELOG.md`
- **Sources**: `CHANGELOG.md:16-33`

---

## Model Families

### Kokoro
An ultra-lightweight, high-speed text-to-speech model family (e.g., Kokoro-82M) requiring minimal RAM/CPU resources, offering millisecond-latency synthesis across multiple voices and languages.
- **Code Pointers**: `internal/catalog/`, `README.md`
- **Sources**: `README.md:67-88`

### IndexTTS
A robust voice cloning and speech synthesis model family (IndexTTS 2.0 / 2.5) supporting multi-lingual cloning, fine-grained emotion control, and pronunciation adjustments.
- **Code Pointers**: `internal/catalog/`, `internal/engine/`
- **Sources**: `README.md:77-79`

### VoxCPM2
A 2-billion parameter model family providing text-guided voice design, zero-shot voice cloning, and transcript-assisted cloning with 48 kHz multi-lingual output.
- **Code Pointers**: `internal/catalog/`, `README.md`
- **Sources**: `README.md:79-85`

### ACE-Step
A music and song generation model family (ACE-Step 1.5 Turbo / XL Turbo) that produces complete vocal songs and instrumentals from style descriptions and lyric prompts.
- **Code Pointers**: `internal/catalog/`, `README.md`
- **Sources**: `README.md:31-89`

---

## Architecture-to-Code Mapping Diagrams

### Diagram 1: Data Root & Persistence Mapping
Bridging the conceptual data root storage space to concrete Go store structs and file paths.

```mermaid
graph TD
  DataRoot[""Data Root (~/.yovoice)""] --> Store[""store.Store (internal/store/store.go)""]
  Store --> DB[""Database File (yovoice.db)""]
  Store --> Voices[""Media Assets (voices/)""]
  Store --> Outputs[""Generated Audio (outputs/)""]
  Store --> Logs[""Diagnostics & Logs (logs/)""]
  Store --> Models[""Model Files (models/)""]
```
*Sources: `internal/workbench/workbench.go:45-74`, `internal/store/store.go`*

### Diagram 2: Generation & Take Lifecycle Mapping
Bridging the natural language concept of audio creation and takes to the Go execution pipeline and schema entities.

```mermaid
graph TD
  Create[""User Creation Request""] --> WB[""Workbench.begin (internal/workbench/workbench.go)""]
  WB --> EngineReq[""engine.BuildRequest (internal/engine/engine.go)""]
  EngineReq --> Inference[""audio.cpp Inference Engine""]
  Inference --> OutputAsset[""WAV Output File""]
  OutputAsset --> Generation[""schema.Generation / Take (web/src/shared/workbench.ts)""]
  Generation --> Timeline[""AudioTimeline / AudioLane (web/src/shared/workbench.ts)""]
```
*Sources: `internal/workbench/workbench.go:77-138`, `internal/workbench/workbench_test.go:31-36`, `web/src/shared/workbench.ts:19-23`*