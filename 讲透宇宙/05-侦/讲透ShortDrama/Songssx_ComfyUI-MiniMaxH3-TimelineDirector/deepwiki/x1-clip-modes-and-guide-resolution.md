<!-- source: DeepWiki mcp.deepwiki.com · repo Songssx/ComfyUI-MiniMaxH3-TimelineDirector · extra page Clip Modes and Guide Resolution · fetched 2026-11-12 -->

# Clip Modes and Guide Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/images/partial-overlap.webp
- minimax_h3_timeline_director.py

</details>



## Purpose and Scope
This section details the backend resolution logic for the MiniMax H3 Timeline Director. It covers how timeline edit decision lists (EDLs) process different clip modes (`Fixed Guide`, `Editable Reference`, and `Boundary Only`), map media assets to native MiniMax H3 parameter slots (`<Picture N>`, `<Video N>`, `<Audio N>`), generate keyframe guides via `MiniMaxH3AddGuide`, and manage audio streams through reference vs. locked audio policies [minimax_h3_timeline_director.py:1-11, README.md:83-96]().

---

## 1. Clip Mode Semantics
The Timeline Director assigns every timeline segment one of three distinct operational modes that dictate how the underlying media participates in the generation range:

* **Fixed Guide**: The clip's visual content is enforced as a structural guide across the intersecting generation interval, forcing the model to adhere to spatial or temporal keyframes [README.md:83-93]().
* **Editable Reference**: The media functions as a reference video or image asset injected into the H3 conditioning context, allowing style, motion, or character transfer [README.md:83-93]().
* **Boundary Only**: The clip is excluded from active internal conditioning ranges, participating only if it touches the absolute start or end boundaries of the active generation window as a transition anchor.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ClipMode Evaluation"] --> B["Fixed Guide"]
        A --> C["Editable Reference"]
        A --> D["Boundary Only"]
    end
    subgraph "Code Entity Space"
        B --> E["h3_nodes.MiniMaxH3AddGuide"]
        C --> F["TrimmedTimelineVideo"]
        D --> G["FilterBoundaryClips"]
    end
```
> **Diagram 1**: Mapping natural language clip modes to backend classes in `minimax_h3_timeline_director.py` and `nodes_minimax_h3`.

**Sources:** `README.md:83-96`, `minimax_h3_timeline_director.py:1-11`

---

## 2. Asset Mapping and EDL Resolution
At queue execution time, the backend parses the JSON edit decision list (`timeline_data`) and resolves overlapping time intervals [minimax_h3_timeline_director.py:1-11](). Media inputs are wrapped to ensure time boundaries are respected without mutating untrimmed files on disk using `TrimmedTimelineVideo` [minimax_h3_timeline_director.py:86-103]().

```mermaid
sequenceDiagram
    participant UI as TimelineDirectorUI
    participant Backend as minimax_h3_timeline_director.py
    participant Wrapper as TrimmedTimelineVideo
    participant H3 as h3_nodes

    UI->>Backend: Submit timeline_data (EDL)
    Backend->>Backend: Parse active generation range
    Backend->>Wrapper: Instantiate TrimmedTimelineVideo(path, start_time, duration)
    Wrapper->>H3: Map to <Video N> / <Picture N> / <Audio N>
    H3--Y Backend: Return resolved H3 Plan
```
> **Diagram 2**: Data flow for EDL resolution and media wrapping.

Assets are mapped to discrete index limits enforced by global constraints:
* Maximum reference images: `MAX_REF_IMAGES = 9` [minimax_h3_timeline_director.py:48-52]()
* Maximum reference videos: `MAX_REF_VIDEOS = 3` [minimax_h3_timeline_director.py:48-52]()
* Maximum reference audios: `MAX_REF_AUDIOS = 3` [minimax_h3_timeline_director.py:48-52]()

**Sources:** `minimax_h3_timeline_director.py:1-150`

---

## 3. Keyframe Guides and `MiniMaxH3AddGuide`
Portions of video clips overlapping the generated generation range are transformed into fixed guide clips and injected as keyframes [minimax_h3_timeline_director.py:1-11](). 
* Gaps between separate clips automatically utilize native first/last single-frame guides [minimax_h3_timeline_director.py:1-11]().
* The `TrimmedTimelineVideo` class manages active trim windows through `get_active_trim_window()` and yields sub-clips via `as_trimmed()` to match segment boundaries [minimax_h3_timeline_director.py:120-134]().

**Sources:** `minimax_h3_timeline_director.py:1-134`

---

## 4. Locked vs. Reference Audio
Audio streams tied to timeline video clips undergo distinct routing policies:
* **Reference Audio**: Bound source audio follows video edits dynamically, passing through standard AV latent conditioning paths [README.md:17-20, README.md:93-96]().
* **Locked Original Audio**: For long-form digital humans or locked avatars, standalone source waveforms are sliced directly on the timeline and injected via the native AV-latent mask/sigma pipeline, keeping lip motion audio-driven while preserving the uploaded master track unchanged [README.md:17-20]().

**Sources:** `README.md:1-20`, `minimax_h3_timeline_director.py:1-150`

---

