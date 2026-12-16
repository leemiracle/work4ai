<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · extra page Generation Pipeline · fetched 2026-11-12 -->

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/catalog/generation_options.json
- internal/engine/request.go
- internal/engine/request_test.go
- internal/schema/validate.go
- internal/workbench/generation.go
- internal/workbench/generation_test.go
- internal/workbench/output_name.go
- internal/workbench/output_name_test.go
- internal/workbench/score.go
- internal/workbench/segments.go
- web/browser-tests/draft-lifecycle.spec.ts
- web/browser-tests/library.spec.ts
- web/src/shared/lib/generation-options.json

</details>



## Purpose and Scope
This page details the end-to-end audio and music synthesis pipeline in the `yovoice` Go backend service. It covers draft entrypoints (`generation.go`) [internal/workbench/generation.go:1](), segment splitting and pre-flight validation (`segments.go`) [internal/workbench/segments.go:1](), human-readable artifact naming (`output_name.go`) [internal/workbench/output_name.go:1](), model-specific engine request compilation (`engine/request.go`) [internal/engine/request.go:1](), and score rendering (`score.go`) [internal/workbench/score.go:1]().

---

## 1. Task Orchestration and Entrypoints

The generation process is initiated through several methods on the `Workbench` struct in `internal/workbench/generation.go`:
* `Generate(d schema.Draft)`: Asynchronous full-project generation [internal/workbench/generation.go:15]().
* `GenerateCue(d schema.Draft, cueID, clipID string)`: Re-generates a specific subtitle cue or replaces a timeline clip [internal/workbench/generation.go:18-23]().
* `Synthesize(ctx context.Context, d schema.Draft) (schema.Generation, error)`: Synchronous generation method used by API endpoints that blocks until completion and returns the resulting `schema.Generation` record without saving persistent project drafts [internal/workbench/generation.go:27-60]().

When a generation task starts, `startGeneration` acquires the exclusive edit mutex (`w.edit.Lock()`), records a diagnostic audit log (`diag.Log`), splits multi-speaker subtitle cues if present, and invokes `prepareSynthesis` [internal/workbench/generation.go:115-161]().

```
Sources: [internal/workbench/generation.go:15-161](), [internal/workbench/segments.go:1-71]()
```

---

## 2. Pre-Flight Validation and Synthesis Preparation

Before invoking the inference engine, `prepareSynthesis` inspects the draft and ensures all constraints are met [internal/workbench/segments.go:24-71]():
1. **Subtitle Parsing**: Translates multi-cue text drafts into a slice of `synthesisPart` structs via `d.SubtitleDrafts()` [internal/workbench/segments.go:26]().
2. **Model Availability**: Verifies that the required model (`draft.ModelID`) exists in `state.Models`, raising `msg.ErrModelRequired` if missing [internal/workbench/segments.go:38-41]().
3. **Voice Media Resolution**: If `draft.RequiresVoice()` is true, it resolves the voice ID to an absolute path in the data root via `w.MediaFile("voices", ...)` [internal/workbench/segments.go:53-58]().
4. **Engine Request Validation**: Calls `engine.BuildRequest` early to catch schema errors before starting the worker thread [internal/workbench/segments.go:62-64]().

```
Sources: [internal/workbench/segments.go:24-71]()
```

---

## 3. Engine Request Building and Payload Schema

The `engine.BuildRequest` function in `internal/engine/request.go` transforms a `schema.Draft` and reference audio paths into the JSON-RPC-like payload expected by `audio.cpp` [internal/engine/request.go:12-202](). It branches based on the model family (`m.Family`):

* **`ace_step`**: Configures music generation routes (`text2music`), formatting lyrics and handling instrumentation flags [internal/engine/request.go:17-33]().
* **`yue2`**: Maps lyrics as the primary body and styles as model options [internal/engine/request.go:34-42]().
* **`kokoro_tts`**: Selects speaker mappings (`d.KokoroSpeaker`) and sets default text chunk sizes [internal/engine/request.go:43-52]().
* **`omnivoice` & `qwen3_tts`**: Handles speed parameters, custom speakers (`Vivian`), language normalization, reference audio (`voice_ref`), and `x_vector_only_mode` flags [internal/engine/request.go:53-93]().
* **`breeze_tts`**: Clamps text chunk sizes and token counts to prevent repetition loops during long-form synthesis [internal/engine/request.go:94-120]().
* **`voxcpm2`**: Applies guidance scale, inference steps, chunk strategies (`continuation` vs `stateless`), and optional reference transcription [internal/engine/request.go:121-157]().
* **Legacy Models**: Constructs sampling parameters (`temperature`, `top_p`, `top_k`, `repetition_penalty`) and emotion vectors (`emotion_vector`, `emotion_alpha`) [internal/engine/request.go:158-201]().

```
Sources: [internal/engine/request.go:12-202]()
```

---

## 4. End-to-End Synthesis Flow

```mermaid
sequenceDiagram
    participant UI as "Web UI / API Client"
    participant WB as "Workbench (generation.go)"
    participant SEG as "Segments (segments.go)"
    participant REQ as "Engine Request (request.go)"
    participant ENG as "audio.cpp Engine"
    participant Store as "SQLite State Store"

    UI->>WB: Generate(d schema.Draft)
    WB->>WB: startGeneration() [Lock]
    WB->>SEG: prepareSynthesis(d, state)
    SEG->>REQ: BuildRequest(draft, voice, emotion)
    REQ-->>SEG: payload map[string]any
    SEG-->>WB: []synthesisPart
    WB->>ENG: engine.Generate(ctx, model, backend, ...)
    ENG-->>WB: Rendered .wav file path
    WB->>Store: Update history & append generation record
    Store-->>UI: Broadcast SSE state update
```
```
Sources: [internal/workbench/generation.go:115-225](), [internal/workbench/segments.go:25-129](), [internal/engine/request.go:12-202]()
```

---

## 5. Artifact Naming and History Management

Generated audio files are stored in the `outputs/` directory [internal/workbench/generation.go:192](). Their filenames are generated by `outputFileName` in `output_name.go`:

```go
func outputFileName(id string, at time.Time, summary string) string
```
* **Format**: `YYYYMMDD-HHMMSS_<summary>_<id_prefix>.wav` [internal/workbench/output_name.go:30-34]()
* **Summary Rules**: Strips non-alphanumeric characters, replaces spaces with hyphens, and truncates to 20 characters [internal/workbench/output_name.go:11-29](). Falls back to the project title via `outputSummary` if the text body is empty [internal/workbench/output_name.go:38-43]().

### History Pruning
To prevent state files and storage from expanding indefinitely during rapid iteration:
* **Text Versions**: `pruneTextVersions` caps history versions per draft at `textVersionLimit` (10), while preserving any older generations actively referenced by audio timelines [internal/workbench/generation.go:81-100]().
* **Orphan History**: `pruneOrphanHistory` cleans up unassociated API generations beyond 50 items, keeping a 24-hour grace period for remote downloads [internal/workbench/generation.go:64-79]().

```
Sources: [internal/workbench/output_name.go:1-43](), [internal/workbench/generation.go:64-100]()
```

---

## 6. Score Rendering Workflow

For drafts where `Kind == "score"`, generation bypasses the AI inference engine entirely [internal/workbench/score.go:15](). Instead, `startScore` executes a direct MIDI-to-audio rendering pipeline [internal/workbench/score.go:34-71]():
1. Verifies that the SoundFont model (`.sf2`) is installed and accessible on disk [internal/workbench/score.go:21-28]().
2. Loads the SoundFont via `score.LoadSoundFont` [internal/workbench/score.go:35]().
3. Renders the arrangement notes to a WAV output file using `score.Render` with real-time progress callbacks [internal/workbench/score.go:51-53]().
4. Measures the resulting audio duration and appends a `schema.Generation` entry to the SQLite store [internal/workbench/score.go:57-67]().

```
Sources: [internal/workbench/score.go:15-72]()
```

---

