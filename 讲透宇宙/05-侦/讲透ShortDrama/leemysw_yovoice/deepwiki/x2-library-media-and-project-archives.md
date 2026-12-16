<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · extra page Library, Media and Project Archives · fetched 2026-11-12 -->

# Library, Media and Project Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/desktop/rpc.go
- internal/schema/references.go
- internal/schema/schema.go
- internal/workbench/library.go
- internal/workbench/media.go
- internal/workbench/performances_test.go
- internal/workbench/project_archive.go
- internal/workbench/project_archive_test.go
- internal/workbench/voices.go
- web/src/shared/lib/preview-backend.ts

</details>



## Purpose and Scope
This section details the backend implementation of media asset management, voice cataloging, character profile configuration, and project archive packaging within the `yovoice` Go service. These components are defined across `internal/workbench/library.go`, `internal/workbench/media.go`, `internal/workbench/voices.go`, and `internal/workbench/project_archive.go`, relying on underlying schema definitions in `internal/schema/schema.go` and `internal/schema/references.go`. The document covers media lifecycle enforcement, rollback safety, voice cloning imports, reference validation, and atomic project zip import/export workflows.

---

## 1. Media Lifecycle and Asset Management

Media assets in `yovoice` encompass user-imported voices (`voices/`), synthesis outputs (`outputs/`), and character previews. Management operations are coordinated by `internal/workbench/media.go` [internal/workbench/media.go:1-206]() and `internal/workbench/voices.go` [internal/workbench/voices.go:1-119]().

### Voice Import and Validation Pipeline
User-provided audio files for voice cloning or reference are processed via `Workbench.ImportVoice` and `Workbench.importVoice` [internal/workbench/voices.go:15-87](). 
1. **Size and Regularity Checks**: Files are checked via `os.Stat` [internal/workbench/voices.go:20-26]() to ensure they are regular files not exceeding 20 MB (`maxUpload` limit at `internal/workbench/voices.go:119`).
2. **Duration and Format Conversion**: `audio.Duration` [internal/workbench/voices.go:30]() evaluates the input. If the format requires decoding or lacks direct duration parsing, `Workbench` provisions a temporary directory under `downloads/` and invokes `audio.Convert` [internal/workbench/voices.go:32-44]() using an external converter executable. 
3. **Boundary Enforcement**: Voice durations must fall strictly within `1` to `60` seconds [internal/workbench/voices.go:50](). Shorter or longer audio files reject with `msg.ErrAudioDuration`.
4. **Persistence**: A unique identifier is generated via `schema.NewID()` [internal/workbench/schema.go:12](), storing the audio file as `<id>.wav` in the `voices` directory and appending a `schema.Voice` record to the SQLite-backed state via `Store.Update` [internal/workbench/voices.go:63-85]().

### Media Renaming, Lyrics Calibration, and Deletion Safety
* **Renaming**: `Workbench.RenameMedia` [internal/workbench/media.go:50-75]() validates that target identifiers match valid IDs and new names do not exceed 120 characters or contain control characters, updating `schema.Voice` or `schema.Generation` records.
* **Lyric Times**: `Workbench.SetLyricTimes` [internal/workbench/media.go:81-110]() records timestamps for generated singing/speech lines, enforcing monotonic sequence constraints and ensuring time bounds do not exceed track duration plus one second.
* **Deletion & Rollback**: `Workbench.DeleteMedia` [internal/workbench/media.go:111-206]() implements safe deletion guardrails:
  - Checks if a voice is currently referenced by any active character or draft via `State.VoiceUsers` [internal/workbench/media.go:135-139]() (defined in `internal/schema/references.go:4`).
  - Blocks deletion if an active generation task utilizes the voice [internal/workbench/media.go:141-143]() or if an output clip is embedded in any draft timeline [internal/workbench/media.go:144-155]().
  - **Rollback Safety**: Physical files are renamed with a `.deleted` extension prior to state updates [internal/workbench/media.go:162-170](). If state updates fail, the file is restored [internal/workbench/media.go:191-195](). If other records still share the same file reference, the `.deleted` file is restored rather than destroyed [internal/workbench/media.go:198-204]().

Diagram: Media Deletion and Rollback Flow

```mermaid
graph TD
    Start["Call DeleteMedia(kind, id)"] --> Validate["Verify ID and locate file path in media.go"]
    Validate --> CheckRef["Check State.VoiceUsers() / Timeline usage in references.go"]
    CheckRef -->|In Use| Error["Return ErrVoiceReferenced / ErrTimelineInUse"]
    CheckRef -->|Unused| Rename["Rename physical file to path.deleted"]
    Rename --> StateUpdate["Update Store state deleting Voice/Generation record"]
    StateUpdate -->|Failure| Rollback["Restore file from path.deleted"]
    StateUpdate -->|Success| SharedCheck["Check MediaRefs() for shared file use"]
    SharedCheck -->|Shared| RestoreShared["Restore file from path.deleted"]
    SharedCheck -->|Exclusive| RemoveDeleted["Permanent os.Remove(path.deleted)"]
```

Sources: `internal/workbench/media.go`, `internal/workbench/voices.go`, `internal/schema/references.go`

---

## 2. Library and Character Management

Character profiles, preset performances, and voice cloning mappings are managed in `internal/workbench/library.go` [internal/workbench/library.go:1-238]().

### Character Previews and CRUD Operations
* **`PreviewCharacter`**: Generates a temporary character preview audio file by executing the generation pipeline without committing records to project history [internal/workbench/library.go:14-20]().
* **`SaveCharacter`**: Validates character names, demo texts, and performance variation settings (`schema.CharacterPerformance`) [internal/workbench/library.go:23-70](). It ensures all referenced `VoiceID` and `EmotionVoiceID` pointers exist in `state.Voices` [internal/workbench/library.go:42-46, 64-68](). If a preview exists, it copies the preview audio into the persistent `outputs` directory with a new unique filename [internal/workbench/library.go:79-119]().
* **`DeleteCharacter`**: Removes character records and detaches associated character IDs from drafts via `detachCharacter` [internal/workbench/library.go:140-162]().
* **`VoiceFromGeneration`**: Promotes a completed generation output in history to a permanent cloning voice reference via `importVoice` [internal/workbench/library.go:192-211]().

Sources: `internal/workbench/library.go`

---

## 3. Project Archives and Import/Export

Standalone project containers (`.yovoice` files) aggregate drafts, linked histories, voices, characters, and assets into a zipped archive. This functionality is implemented in `internal/workbench/project_archive.go` [internal/workbench/project_archive.go:1-564]().

### Archive Structure and Selective Export
The `projectArchive` struct defines the serialization format [internal/workbench/project_archive.go:23-29]():
```go
type projectArchive struct {
	Version    int                 `json:"version"`
	Draft      schema.Draft        `json:"draft"`
	History    []schema.Generation `json:"history"`
	Voices     []schema.Voice      `json:"voices"`
	Characters []schema.Character  `json:"characters"`
}
```
`Workbench.ExportProject` [internal/workbench/project_archive.go:54-173]() builds a self-contained archive by:
1. Locating the target draft by ID.
2. Traversing timeline clips, subtitles, and synthesis settings to recursively collect dependent generations, characters, and voice references.
3. Enforcing a strict aggregate size limit (`projectArchiveLimit` set to 500 MB) [internal/workbench/project_archive.go:21]().
4. Writing `project.json` manifest and associated audio assets into a temporary ZIP file before atomically renaming it to the target destination path [internal/workbench/project_archive.go:115-172]().

### Safe Import and Deduplication
`Workbench.ImportProject` [internal/workbench/project_archive.go:176-564]() handles ingestion with strict security and deduplication checks:
* **Zip Bombs and Path Traversal**: Scans all zip entries to reject directory traversal attempts (e.g., `../`), symbolic links, uncompressed size anomalies exceeding 500 MB, and file counts greater than 10,000 [internal/workbench/project_archive.go:183-197]().
* **Staging Area**: Extracts media files into a secure temporary directory (`os.MkdirTemp`) under the store root [internal/workbench/project_archive.go:216-241]().
* **Asset Deduplication**: When importing voices or generations, if an identical file content hash already exists in the destination workbench store, the existing asset is reused rather than duplicated on disk.

Diagram: Project Archive Import and Deduplication Dataflow

```mermaid
graph TD
    ZipFile["Incoming .yovoice Zip File"] --> OpenReader["zip.OpenReader() in project_archive.go"]
    OpenReader --> ValidateEntries["Inspect file headers, check path traversal & size limits"]
    ValidateEntries -->|Invalid| Reject["Return bad archive error"]
    ValidateEntries -->|Valid| ExtractStage["Extract to temporary staging dir (os.MkdirTemp)"]
    ExtractStage --> ReadManifest["Decode project.json into projectArchive struct"]
    ReadManifest --> VerifyAssets["Verify referenced outputs/ and voices/ files"]
    VerifyAssets --> Deduplicate["Compare hashes with existing store assets"]
    Deduplicate --> ImportState["Merge unique voices, characters & draft into SQLite store"]
    ImportState --> Success["Return imported schema.Draft"]
```

Sources: `internal/workbench/project_archive.go`

---

## 4. Schema References and Dependency Tracing

Dependency verification relies heavily on traversal functions implemented in `internal/schema/references.go` [internal/schema/references.go:1-126]().

### Key Reference Methods
* **`State.VoiceUsers(id string) []string`**: Scans all characters, performances, character previews, and draft settings to identify which entities reference a specific voice ID, returning their human-readable names for UI blocking prompts [internal/schema/references.go:4-35]().
* **`Draft.AllSettings() []SynthesisSettings`**: Extracts base settings, performance overrides, speaker configurations, and individual cue settings [internal/schema/references.go:38-56]().
* **`Draft.VisibleSettings() []SynthesisSettings`**: Filters settings based on whether base settings are hidden by independent speaker definitions [internal/schema/references.go:58-75]().
* **`Draft.EachSettings(fn func(*SynthesisSettings))`**: Iterates mutably over every synthesis settings block contained within a draft to clean up orphaned voice references upon asset deletion [internal/schema/references.go:91-108]().

Sources: `internal/schema/references.go`

---

