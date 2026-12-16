<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · page 7 Player Package · fetched 2026-11-22 -->

# Player Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/packages/player.mdx](docs/packages/player.mdx)
- [packages/core/src/runtime/bridge.anotherSite.test.ts](packages/core/src/runtime/bridge.anotherSite.test.ts)
- [packages/core/src/runtime/bridge.test.ts](packages/core/src/runtime/bridge.test.ts)
- [packages/core/src/runtime/bridge.ts](packages/core/src/runtime/bridge.ts)
- [packages/core/src/runtime/state.test.ts](packages/core/src/runtime/state.test.ts)
- [packages/core/src/runtime/state.ts](packages/core/src/runtime/state.ts)
- [packages/core/src/runtime/transportPark.test.ts](packages/core/src/runtime/transportPark.test.ts)
- [packages/core/src/runtime/types.ts](packages/core/src/runtime/types.ts)
- [packages/player/README.md](packages/player/README.md)
- [packages/player/src/controls.test.ts](packages/player/src/controls.test.ts)
- [packages/player/src/controls.ts](packages/player/src/controls.ts)
- [packages/player/src/direct-timeline-clock.ts](packages/player/src/direct-timeline-clock.ts)
- [packages/player/src/hyperframes-player.test.ts](packages/player/src/hyperframes-player.test.ts)
- [packages/player/src/hyperframes-player.ts](packages/player/src/hyperframes-player.ts)
- [packages/player/src/parent-media.test.ts](packages/player/src/parent-media.test.ts)
- [packages/player/src/parent-media.ts](packages/player/src/parent-media.ts)
- [packages/player/src/playback-state.ts](packages/player/src/playback-state.ts)
- [packages/player/src/range-playback.test.ts](packages/player/src/range-playback.test.ts)
- [packages/player/src/runtime-message-handler.test.ts](packages/player/src/runtime-message-handler.test.ts)
- [packages/player/src/runtime-message-handler.ts](packages/player/src/runtime-message-handler.ts)
- [packages/player/src/shader-loader-element.ts](packages/player/src/shader-loader-element.ts)
- [packages/player/src/shader-loader-state.test.ts](packages/player/src/shader-loader-state.test.ts)
- [packages/player/src/shader-loader-state.ts](packages/player/src/shader-loader-state.ts)
- [packages/player/src/styles.ts](packages/player/src/styles.ts)
- [packages/player/src/video-source.ts](packages/player/src/video-source.ts)

</details>



## Purpose and Scope

`@hyperframes/player` is a zero-dependency web component package for embedding HyperFrames compositions in plain HTML or framework applications. Its main element, `<hyperframes-player>`, hosts a composition and provides playback, sizing, and optional controls; the package also supports playing video files through the same player interface. [packages/player/README.md:1-3]()[packages/player/README.md:23-31]()[packages/player/README.md:45-58]()

This parent page summarizes the package’s role and how its major pieces fit together. For implementation details, see [HyperframesPlayer Web Component](#7.1) and [Mobile Media and Controls UI](#7.2). [packages/player/src/hyperframes-player.ts:1-7]()

Sources: `packages/player/README.md:1-3,23-31,45-58`; `packages/player/src/hyperframes-player.ts:1-7`

---

## Core Architecture Overview

The player embeds composition HTML in an iframe and coordinates playback between the host element and the composition runtime. The component imports helpers for probing composition metadata, setting up controls, creating and scaling the iframe, tracking a direct timeline clock, managing parent-frame media, and handling runtime messages. [packages/player/src/hyperframes-player.ts:1-7]()

The runtime bridge uses typed messages in both directions: the parent sends control actions, while the runtime reports playback state and timeline information. This divides responsibilities between the player, which presents the embedding API and UI, and the runtime, which operates within the composition. [packages/core/src/runtime/types.ts:21-74]()[packages/core/src/runtime/types.ts:113-127]()[packages/core/src/runtime/bridge.ts:14-44]()

**Diagram: Player initialization and runtime message flow**

```mermaid
sequenceDiagram
    participant Host as "Host Page"
    participant Player as "hyperframes-player"
    participant Probe as "CompositionProbe"
    participant Runtime as "Runtime in iframe"
    Host->>Player: "Set src or srcdoc"
    Player->>Probe: "Probe composition"
    Player->>Runtime: "Send control messages"
    Runtime->>Player: "Post ready, state, and timeline messages"
    Player->>Host: "Expose playback state and events"
```

Sources: `packages/player/src/hyperframes-player.ts:1-7`; `packages/core/src/runtime/types.ts:64-74,113-127`

**Diagram: Natural-language subsystems mapped to code entities**

```mermaid
graph LR
    Embed as "Composition embedding"
    Element as "HyperframesPlayer"
    Frame as "createCompositionIframe"
    Embed --> Element
    Element --> Frame

    Playback as "Timeline playback"
    Clock as "DirectTimelineClock"
    Messages as "handleRuntimeMessage"
    Playback --> Clock
    Element --> Messages

    Mobile as "Parent-frame media"
    Manager as "ParentMediaManager"
    Mobile --> Manager
    Element --> Manager
```

Sources: `packages/player/src/hyperframes-player.ts:1-7,97-121,153-156`

---

## Public API and Attributes

The component exposes media-player-style attributes, including `src`, `srcdoc`, `width`, `height`, `controls`, `muted`, `volume`, `poster`, and `playback-rate`. The observed attributes also include options for sandbox origin, shader previews, loading UI, low-power idle behavior, and playback ranges. [packages/player/README.md:72-97]()[packages/player/src/hyperframes-player.ts:97-121]()

The package documentation describes a JavaScript API with familiar playback operations and state, including `play()`, `pause()`, `seek()`, `currentTime`, `duration`, and `paused`. The component also supports video sources when `type` identifies a video MIME type. For the full API and lifecycle details, see [HyperframesPlayer Web Component](#7.1). [docs/packages/player.mdx:85-109]()[packages/player/README.md:45-58]()

Sources: `packages/player/README.md:45-58,72-97`; `packages/player/src/hyperframes-player.ts:97-121`; `docs/packages/player.mdx:85-109`

---

## PostMessage Bridge and Timeline Synchronization

The runtime protocol defines parent-to-runtime control messages and runtime-to-parent state and timeline messages. The runtime bridge posts outbound messages to the parent, while the player imports a message handler to process runtime messages. [packages/core/src/runtime/types.ts:21-74]()[packages/core/src/runtime/types.ts:113-127]()[packages/core/src/runtime/bridge.ts:73-80]()[packages/player/src/hyperframes-player.ts:1-7]()

`DirectTimelineClock` is part of the player’s playback implementation. The details of clocking, message handling, and playback state are covered in [HyperframesPlayer Web Component](#7.1). [packages/player/src/hyperframes-player.ts:1-7]()[packages/player/src/hyperframes-player.ts:153-155]()

**Diagram: Runtime protocol entities**

```mermaid
graph LR
    Player as "HyperframesPlayer"
    Handler as "handleRuntimeMessage"
    Types as "RuntimeStateMessage"
    Timeline as "RuntimeTimelineMessage"
    Bridge as "postRuntimeMessage"
    Player --> Handler
    Handler --> Types
    Handler --> Timeline
    Bridge --> Types
```

Sources: `packages/player/src/hyperframes-player.ts:1-7`; `packages/core/src/runtime/types.ts:64-74,113-127`; `packages/core/src/runtime/bridge.ts:73-80`

---

## Responsive Composition Display

The component creates an iframe and uses a `ResizeObserver` as part of its layout state; its imports include `scaleIframeToFit` for responsive composition display. The package documentation describes the player as detecting composition dimensions and scaling the composition to fit its container. [packages/player/src/hyperframes-player.ts:1-3,123-131]()[packages/player/README.md:23-31]()

For scaling behavior and resize handling details, see [HyperframesPlayer Web Component](#7.1). [packages/player/src/hyperframes-player.ts:1-3,123-131]()

Sources: `packages/player/src/hyperframes-player.ts:1-3,123-131`; `packages/player/README.md:23-31`

---

## Mobile Media and Controls

The player includes a `ParentMediaManager` subsystem for parent-frame media, and the package documents `audio-src` as an optional parent-frame audio URL. This subsystem supports playback scenarios where media needs to be managed outside the composition iframe. See [Mobile Media and Controls UI](#7.2) for the mobile workaround and media proxy details. [packages/player/src/hyperframes-player.ts:1-7,153-156]()[packages/player/src/parent-media.ts:1-10]()[packages/player/README.md:72-85]()

The optional controls are built by `createControls`; the controls API includes callbacks for play, pause, seeking, scrubbing, speed, mute, and volume. The documented speed presets are `[0.25, 0.5, 1, 1.5, 2, 4]`. See [Mobile Media and Controls UI](#7.2) for control construction and slideshow-element details. [packages/player/src/controls.ts:11-25]()[packages/player/src/controls.ts:87-101]()

Sources: `packages/player/src/hyperframes-player.ts:1-7,153-156`; `packages/player/src/parent-media.ts:1-10`; `packages/player/README.md:72-85`; `packages/player/src/controls.ts:11-25,87-101`

---

## Player Package Entities Diagram

```mermaid
graph TD
    subgraph PlayerPackage["packages/player"]
        HP["HyperframesPlayer"]
        Probe["CompositionProbe"]
        Controls["setupControls"]
        Media["ParentMediaManager"]
        Clock["DirectTimelineClock"]
        Handler["handleRuntimeMessage"]
    end
    subgraph CoreRuntime["packages/core runtime"]
        Types["RuntimeStateMessage"]
        Timeline["RuntimeTimelineMessage"]
        Bridge["postRuntimeMessage"]
    end
    HP --> Probe
    HP --> Controls
    HP --> Media
    HP --> Clock
    HP --> Handler
    Handler --> Types
    Handler --> Timeline
    Bridge --> Types
```

This maps the player’s principal code entities to the composition embedding, controls, parent-media, and runtime-message responsibilities described above. [packages/player/src/hyperframes-player.ts:1-7]()[packages/core/src/runtime/types.ts:64-74,113-127]()[packages/core/src/runtime/bridge.ts:73-80]()

Sources: `packages/player/src/hyperframes-player.ts:1-7`; `packages/core/src/runtime/types.ts:64-74,113-127`; `packages/core/src/runtime/bridge.ts:73-80`

---

## Child Pages for Details

- **[HyperframesPlayer Web Component](#7.1)** — Observed attributes, public methods and events, probe-and-inject lifecycle, iframe bridge, playback state, direct timeline clock, and responsive scaling. [packages/player/src/hyperframes-player.ts:1-7,97-121,153-155]()
- **[Mobile Media and Controls UI](#7.2)** — Parent-frame media handling, media proxies and thumbnails, controls factory and scrubber, speed presets, hide timer, and slideshow element. [packages/player/src/parent-media.ts:1-10]()[packages/player/src/controls.ts:11-25,87-101]()

Sources: `packages/player/src/hyperframes-player.ts:1-7,97-121,153-155`; `packages/player/src/parent-media.ts:1-10`; `packages/player/src/controls.ts:11-25,87-101`

---

