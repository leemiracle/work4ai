<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/soundcraft · page 2 Core Domain Model and Time · fetched 2026-11-16 -->

# Core Domain Model and Time

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/model/src/mixer.rs](crates/model/src/mixer.rs)
- [crates/model/src/session.rs](crates/model/src/session.rs)

</details>



This section provides a high-level overview of the core domain model and timebase infrastructure in SoundCraft. The core domain represents the DAW session state as pure, serializable data, while the timebase manages musical and absolute time coordinates (`crates/model`, `crates/time`). 

For deep technical details on specific subsystems, refer to the child pages:
- [Session Document Model](#2.1) — Session, tracks, clips, sources, markers, automation, IDs, and serialization in `soundcraft-model`.
- [Timebase, MIDI and Audio I/O Primitives](#2.2) — `soundcraft-time` tempo/meter maps, MIDI SMF handling, and audio decoding/encoding formats.

---

## 2.1. Session Document Model

The session document model (`soundcraft-model`) defines the complete, pure-data representation of a SoundCraft project. A [`Session`] structure [crates/model/src/session.rs:1]() contains track lists, playlists of clips, mixer routing, automation lanes, markers, and edit window state settings [`EditState`] [crates/model/src/session.rs:152-207] without depending on any real-time audio threads or UI state.

Audio sample data is decoupled from the document tree via a [`SourcePool`] containing shared buffers behind reference-counted pointers (`Arc`), making cloning the session cheap for undo/redo operations [crates/model/src/lib.rs:3-5]. Mixer routing configurations [`Mixer`], channel channel formats [`ChannelFormat`], and strip states (`INSERT_SLOTS`, `SEND_SLOTS`) are strictly structured to mirror professional DAW mixing consoles [crates/model/src/mixer.rs:1-42].

For full implementation details, see [Session Document Model](#2.1).

**Sources:**
- `crates/model/src/lib.rs:1-30`
- `crates/model/src/session.rs:1-208`
- `crates/model/src/mixer.rs:1-42`

---

## 2.2. Timebase, MIDI and Audio I/O Primitives

SoundCraft relies on precise temporal mapping to synchronize audio playback, MIDI events, automation points, and timeline rendering. The timebase layer handles conversions between musical time (bars, beats, ticks) and absolute time (samples, seconds, SMPTE frame rates) via [`TempoMap`] and grid quantization values [crates/model/src/lib.rs:29].

Alongside time calculations, supporting crates manage Standard MIDI Files (SMF) parsing and audio stream container decoding/encoding. These primitives ensure consistent time representations across the audio rendering engine, editor canvas, and external control surfaces.

For full implementation details, see [Timebase, MIDI and Audio I/O Primitives](#2.2).

**Sources:**
- `crates/model/src/lib.rs:1-30`

---

## 2.3. Core Domain Entity Relationships

The following diagram bridges the natural language concepts of a project session to the concrete Rust structs and code entities defined across `soundcraft-model` and `soundcraft-time`.

```mermaid
classDiagram
    class Session {
        +Vec[TrackId] tracks
        +Mixer mixer
        +SourcePool source_pool
        +TempoMap tempo_map
        +EditState edit_state
    }

    class Track {
        +TrackId id
        +TrackKind kind
        +Playlist playlist
    }

    class Playlist {
        +Vec[ClipId] clips
    }

    class Clip {
        +ClipId id
        +ClipContent content
        +Range range
    }

    class SourcePool {
        +BTreeMap[SourceId, Source] sources
    }

    class Mixer {
        +BTreeMap[BusId, Bus] buses
        +BTreeMap[TrackId, InsertSlot] inserts
    }

    Session --> Track : "tracks"
    Session --> SourcePool : "source_pool"
    Session --> Mixer : "mixer"
    Track --> Playlist : "playlist"
    Playlist --> Clip : "clips"
    SourcePool --> SourceId : "references"
```
*Figure 2.1: High-level structural containment of the `Session` entity in `soundcraft-model`.*

**Sources:**
- `crates/model/src/lib.rs:1-30`
- `crates/model/src/session.rs:1-208`

---

