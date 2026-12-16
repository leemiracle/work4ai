<!-- source: DeepWiki mcp.deepwiki.com · repo MeteorNOX/DeepSeek-Balance-Whale-Widget · page 4 Frontend Widget (assets/whale-widget.js) · fetched 2026-11-13 -->

# Frontend Widget (assets/whale-widget.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/whale-widget.js](assets/whale-widget.js)
- [whale-widget-prompt.md](whale-widget-prompt.md)

</details>



The frontend widget runtime is packaged as a self-contained vanilla JavaScript IIFE [assets/whale-widget.js:1-3] injected into the DSH HTML index by the host plugin [whale-widget-prompt.md:48](). It provides a browser-side companion interface that tracks user balances, manages interactive speech bubbles, handles acoustic feedback, and synchronizes persistent preferences with the host server via `/dsh-whale/*` HTTP routes [whale-widget-prompt.md:38-47]. 

As a parent page, this document outlines the high-level browser runtime architecture, initialization life cycle, and subsystem delegation. For specific implementation details, refer to the child pages:
- [Rendering, Drag, Snapping & Animation](#4.1)
- [Bubble System & Click Sequences](#4.2)
- [Sound & Custom Roles](#4.3)

---

## 1. Runtime Initialization & DOM Mounting

The script executes immediately upon injection into the browser view. To prevent duplicate execution or uninvited rendering on non-chat views (such as the DSH plugin marketplace or document previews), it uses an IIFE singleton guard combined with a strict chat root detector (`dshwIsChatRoot`) [assets/whale-widget.js:1-33].

```mermaid
graph TD
    A["BrowserInjection"] --> B["IIFEGuardWindowCheck[window.__dshWhaleWidget]"]
    B -->|Passed| C["ChatRootDetector[dshwIsChatRoot]"]
    C -->|Found| D["StartOnce[dshwStartOnce]"]
    C -->|NotFound| E["MutationObserverAndPoll[dshwObserver/dshwFallbackPoll]"]
    E -->|DOMReady| D
    D --> F["WidgetInitialization[dshwInit]"]

    sub-section-1["Initialization Flow"]
```
Sources: `assets/whale-widget.js:1-77`, `whale-widget-prompt.md:48`

If the main chat DOM container (`#root` containing composer inputs or Lexical textboxes) is not yet rendered, the runtime defers initialization using a `MutationObserver` alongside a fallback polling interval [assets/whale-widget.js:53-76]. Once the chat root appears, it triggers `dshwInit()` exactly once [assets/whale-widget.js:35-39].

Sources: `assets/whale-widget.js:1-77`

---

## 2. Browser Architecture & Subsystem Mapping

Once initialized, the widget mounts its DOM hierarchy onto the page, establishing loops for polling balance updates, handling user interactions, and rendering state changes [whale-widget-prompt.md:92-100]. 

```mermaid
graph TD
    A["WhaleWidgetScript[assets/whale-widget.js]"] --> B["DOMMountTree[dshwv-root]"]
    A --> C["AudioRuntime[dshwvAudio]"]
    A --> D["StateSync[HostEndpoints]"]

    B -->|Child Page 4.1| B1["RenderingAndDrag"]
    B -->|Child Page 4.2| B2["BubbleSystem"]
    C -->|Child Page 4.3| C1["SoundSetsAndCustomRoles"]

    sub-section-2["Code Entity Space Mapping"]
```
Sources: `assets/whale-widget.js:1-165`, `whale-widget-prompt.md:85-100`

The runtime orchestrates several core modules that bridge user gestures with host-side persistence:

| Subsystem | Role & Responsibilities | Code Entities / Functions |
| :--- | :--- | :--- |
| **DOM & Layout** | Manages the root container, horizontal mirroring, Q-bounce scaling, and drag/snap behaviors. | `dshwv-root`, `dshwv-body`, `dshwIsChatRoot` [assets/whale-widget.js:16-33, whale-widget-prompt.md:92-100] |
| **Audio Engine** | Web Audio API wrapper providing low-latency playback, buffer pre-decoding, and synchronized audio cue scheduling. | `dshwvAudio()`, `dshwvAudioBuffer()`, `dshwvWarm()`, `dshwvSound()` [assets/whale-widget.js:96-165] |
| **Bubble & Menu** | Renders SVG speech bubbles, random quotes, turn cost popups, and configuration flyouts. | `div.dshwv-bubble`, `div.dshwv-menu`, `dshwv-text` [whale-widget-prompt.md:92-100] |

Sources: `assets/whale-widget.js:16-165`, `whale-widget-prompt.md:85-100`

---

## 3. Audio Subsystem Runtime

To achieve responsive acoustic feedback without triggering native media center controls or Touch Bar playback bars on macOS, the widget utilizes the Web Audio API with pre-decoded `AudioBufferSourceNode` segments [assets/whale-widget.js:82-94].

```mermaid
graph TD
    A["AudioInitialization[dshwvAudio]"] --> B["AudioBufferCache[dshwvAudioBuffers]"]
    B --> C["WarmingFunction[dshwvWarm]"]
    C --> D["PlaybackExecution[dshwvSound]"]
    D --> E["StopHandling[dshwvSoundStop]"]

    sub-section-3["Audio Code Entity Space"]
```
Sources: `assets/whale-widget.js:96-165`

Audio files are prefetched and pre-decoded into memory via `dshwvAudioBuffer()` to guarantee instantaneous synchronization upon user interaction [assets/whale-widget.js:110-124]. 

Sources: `assets/whale-widget.js:96-165`

---

## 4. Sub-Topics & Child Pages

Detailed implementation specifications for each runtime subsystem are maintained in their respective child documentation pages:

- **[Rendering, Drag, Snapping & Animation](#4.1)**: Covers the `dshwv-root` DOM tree layout, edge-snapping algorithms, horizontal UI mirroring, Q-bounce press deformation, and numeric rolling animations.
- **[Bubble System & Click Sequences](#4.2)**: Details the bubble layout engine, module row limits, weighted random quote selection, inline image rendering, and quick-edit UI panels.
- **[Sound & Custom Roles](#4.3)**: Explores sound sets (press/release), task-end audio cues, the audio fragment API, and custom skin/avatar uploads.

Sources: `whale-widget-prompt.md:85-100`

---

