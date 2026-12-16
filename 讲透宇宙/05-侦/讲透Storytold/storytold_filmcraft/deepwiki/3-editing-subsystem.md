<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 3 Editing Subsystem · fetched 2026-11-16 -->

# Editing Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/edit/src/lib.rs](crates/edit/src/lib.rs)
- [crates/edit/src/tests.rs](crates/edit/src/tests.rs)
- [crates/engine/src/linked_speed_tests.rs](crates/engine/src/linked_speed_tests.rs)
- [crates/engine/src/ripple_delete_tests.rs](crates/engine/src/ripple_delete_tests.rs)
- [crates/engine/src/split_edit_ripple_trim_tests.rs](crates/engine/src/split_edit_ripple_trim_tests.rs)
- [crates/engine/src/trim.rs](crates/engine/src/trim.rs)
- [crates/project/src/essential.rs](crates/project/src/essential.rs)

</details>



## Purpose and Scope

The Editing Subsystem provides the core timeline manipulation engine for FilmCraft, implementing professional, Premiere Pro-style non-linear editing (NLE) semantics [crates/edit/src/lib.rs:7-15](). It handles deterministic edit algebra (inserts, overwrites, lifts, extracts, and ripple deletes), precision trimming (regular, ripple, roll, slip, slide), multi-track sync locks, linked selections, multicam synchronization, clip time remapping, and caption/transcript workflows. 

As a PARENT page, this document outlines the high-level architecture of the editing subsystem and its interactions with the engine. For exhaustive implementation details, refer to the respective child pages:
- [Edit Algebra](#3.1)
- [Trimming & Dynamic Trim](#3.2)
- [Sequences, Multicam & Clip Tools](#3.3)
- [Graphics, Text & Captions](#3.4)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Edit Algebra Operations"] --> B["Dynamic Trimming & JKL Shuttle"]
        C["Multicam & Sequence Tools"] --> D["Captions & Transcripts"]
    end
    subgraph "Code Entity Space"
        E["crates/edit/src/lib.rs"] --> F["crates/engine/src/trim.rs"]
        G["crates/edit/src/multicam.rs"] --> H["crates/edit/src/captions.rs"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: `crates/edit/src/lib.rs:1-24`, `crates/engine/src/trim.rs:1-38`

---

## 3.1 Edit Algebra

The edit algebra subsystem guarantees that track items never overlap and that edit actions are fully validated before application [crates/edit/src/lib.rs:3-5](). Functions operate on a copy-on-write clone of the active `Sequence`, returning an `EditError` if constraints (such as sync-lock violations or insufficient media handles) are breached [crates/edit/src/lib.rs:3-48]().

Key operations include **Overwrite** (replacing underlying track material), **Insert** (pushing downstream clips on targeted and sync-locked tracks), **Lift** (leaving a gap), **Extract** (closing a gap via ripple), and **Ripple Delete** (removing items and shifting subsequent items) [crates/edit/src/lib.rs:7-12](). Complex multi-track operations manage sync locks and split edits (J/N cuts) seamlessly [crates/edit/src/tests.rs:92-106, crates/engine/src/split_edit_ripple_trim_tests.rs:1-32].

For detailed mechanics on overwrite, insert, lift, extract, ripple delete, razor cuts, track transitions, sync locks, and linked selections, see [Edit Algebra](#3.1).

```mermaid
graph TD
    Session["Session::execute"] --> Command["CommandRegistry"]
    Command --> EditAlg["crates/edit/src/lib.rs"]
    EditAlg -->|Validates| Track["Track & TrackItem"]
    EditAlg -->|Checks Sync| SyncLock["Sync Locks & Links"]
    EditAlg -->|Mutates| Sequence["Sequence Document Model"]
```
Sources: `crates/edit/src/lib.rs:3-16`, `crates/edit/src/tests.rs:91-106`

Sources: `crates/edit/src/lib.rs:1-48`, `crates/edit/src/tests.rs:79-106`

---

## 3.2 Trimming & Dynamic Trim

Trimming modifies existing edit points without rebuilding the timeline structure. An edit point consists of a clip edge combined with a `TrimKind` (`Trim`, `Ripple`, or `Roll`) [crates/engine/src/trim.rs:1-38](). 

The subsystem supports a **Trim Monitor** displaying outgoing and incoming frame counters (`TrimShift`), as well as **Dynamic Trimming** driven by J/K/L shuttle controls where playback loops around the edit point and commits changes as a single undo transaction [crates/engine/src/trim.rs:9-17, 52-65]. 

For comprehensive coverage of trim modes, trim monitors, J/K/L shuttle playheads, extend-to-playhead actions, and split edits, see [Trimming & Dynamic Trim](#3.2).

Sources: `crates/engine/src/trim.rs:1-65`

---

## 3.3 Sequences, Multicam & Clip Tools

Sequence and clip tools manage container structures, track configurations, multicam synchronization, and speed/duration mapping. Tracks maintain properties such as targeting state, track height, muting, soloing, and sync locks [crates/engine/src/trim.rs:122-125]. Multicam workflows coordinate multi-angle source sequences, synchronizing clips by timecode, audio waveforms, or marker points. 

Clip tools handle rate stretching, frame holds, speed curves, and nested sequence expansions. For details on track parameters, multicam synchronization sources, and advanced clip operations, see [Sequences, Multicam & Clip Tools](#3.3).

Sources: `crates/edit/src/multicam.rs:1-25`, `crates/engine/src/linked_speed_tests.rs:1-47`

---

## 3.4 Graphics, Text & Captions

The graphics and captions pipeline handles title overlays, shape generators, text layout/shaping, and closed caption generation/parsing. Graphic clips utilize vector and raster template parameters stored directly within track items [crates/edit/src/lib.rs:37-64]. 

Caption subsystems support standard exchange formats such as TTML, STL, and MCC, bridging raw transcription data with timeline subtitle tracks [crates/edit/src/captions.rs:1-30, crates/edit/src/transcript.rs:1-20]. For full implementation references regarding text layout engines, template formatting, and caption parsing rules, see [Graphics, Text & Captions](#3.4).

Sources: `crates/edit/src/captions.rs:1-25`, `crates/edit/src/transcript.rs:1-15`

---

