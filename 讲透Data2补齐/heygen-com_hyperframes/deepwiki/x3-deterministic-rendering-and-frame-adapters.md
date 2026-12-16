<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · extra page Deterministic Rendering and Frame Adapters · fetched 2026-11-22 -->

# Deterministic Rendering and Frame Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/runtime/adapters/gsap.order.test.ts](packages/core/src/runtime/adapters/gsap.order.test.ts)
- [packages/core/src/runtime/adapters/gsap.steps.test.ts](packages/core/src/runtime/adapters/gsap.steps.test.ts)
- [packages/core/src/runtime/adapters/gsap.ts](packages/core/src/runtime/adapters/gsap.ts)
- [packages/core/src/runtime/adapters/gsapAuthoredOrder.ts](packages/core/src/runtime/adapters/gsapAuthoredOrder.ts)
- [packages/core/src/runtime/adapters/gsapStandIn.test-helpers.ts](packages/core/src/runtime/adapters/gsapStandIn.test-helpers.ts)
- [packages/core/src/runtime/audioClockSource.test.ts](packages/core/src/runtime/audioClockSource.test.ts)
- [packages/core/src/runtime/capturedMediaIdleRoute.test.ts](packages/core/src/runtime/capturedMediaIdleRoute.test.ts)
- [packages/core/src/runtime/entry.startupFailure.test.ts](packages/core/src/runtime/entry.startupFailure.test.ts)
- [packages/core/src/runtime/entry.test.ts](packages/core/src/runtime/entry.test.ts)
- [packages/core/src/runtime/entry.ts](packages/core/src/runtime/entry.ts)
- [packages/core/src/runtime/init.authoredOrder.test.ts](packages/core/src/runtime/init.authoredOrder.test.ts)
- [packages/core/src/runtime/init.previewSeek.test.ts](packages/core/src/runtime/init.previewSeek.test.ts)
- [packages/core/src/runtime/init.test.ts](packages/core/src/runtime/init.test.ts)
- [packages/core/src/runtime/init.timelineHidesClip.test.ts](packages/core/src/runtime/init.timelineHidesClip.test.ts)
- [packages/core/src/runtime/init.ts](packages/core/src/runtime/init.ts)
- [packages/core/src/runtime/media.test.ts](packages/core/src/runtime/media.test.ts)
- [packages/core/src/runtime/media.ts](packages/core/src/runtime/media.ts)
- [packages/core/src/runtime/preloadMedia.test.ts](packages/core/src/runtime/preloadMedia.test.ts)
- [packages/core/src/runtime/preloadMedia.ts](packages/core/src/runtime/preloadMedia.ts)
- [packages/core/src/runtime/sealedMediaCors.test.ts](packages/core/src/runtime/sealedMediaCors.test.ts)
- [packages/core/src/runtime/sealedMediaCors.ts](packages/core/src/runtime/sealedMediaCors.ts)
- [packages/core/src/runtime/timedClipHide.ts](packages/core/src/runtime/timedClipHide.ts)
- [packages/core/src/runtime/webAudioTransport.test.ts](packages/core/src/runtime/webAudioTransport.test.ts)
- [packages/core/src/runtime/webAudioTransport.ts](packages/core/src/runtime/webAudioTransport.ts)
- [packages/core/src/runtime/window.d.ts](packages/core/src/runtime/window.d.ts)
- [packages/core/src/studioPreviewMark.ts](packages/core/src/studioPreviewMark.ts)
- [packages/player/src/iframe-dom.ts](packages/player/src/iframe-dom.ts)
- [packages/producer/tests/distributed/static-volume-future-set/output/compiled.html](packages/producer/tests/distributed/static-volume-future-set/output/compiled.html)
- [packages/producer/tests/distributed/static-volume-future-set/output/output.mp4](packages/producer/tests/distributed/static-volume-future-set/output/output.mp4)

</details>



## Purpose and scope

HyperFrames’ runtime exposes composition timelines, seek controls, animation adapters, and media synchronization so a composition can be driven to a requested timeline position. This page describes the runtime interfaces visible in the supplied source excerpts, the adapter pattern, seek-related coordination, and the boundary between deterministic timeline time and browser timing. [packages/core/src/runtime/init.ts:69-104]()[packages/core/src/runtime/init.ts:141-148]()[packages/core/src/runtime/window.d.ts:38-64]()

Sources: [packages/core/src/runtime/init.ts:69-104](), [packages/core/src/runtime/init.ts:141-148](), [packages/core/src/runtime/window.d.ts:38-64]()

---

## The Deterministic Model and Wall-Clock APIs

A deterministic render needs animation and media state to correspond to an explicit composition time, rather than to how long the machine has been running. The runtime includes seek-related APIs and adapters, and its TypeGPU declaration explicitly directs render-loop code to read `window.__hfTypegpuTime` instead of `performance.now()` for the deterministic seek position. [packages/core/src/runtime/window.d.ts:131-140]()

The runtime imports `wallSetTimeout` and `wallClearTimeout` for timeout-based coordination. In the shown media code, these wall-clock timers are used to cap a video seek-completion hold; they do not define the requested composition time. [packages/core/src/runtime/init.ts:1-3]()[packages/core/src/runtime/media.ts:59-83]()

The available source excerpts do not show a general override of `Date.now()` or `requestAnimationFrame`, so this page does not treat those APIs as globally shimmed. The tests do use a manually stepped animation-frame stub, demonstrating a test technique rather than establishing production runtime behavior. [packages/core/src/runtime/init.test.ts:141-163]()

### BeginFrame boundary

BeginFrame is the capture-side concept for asking Chromium to produce a browser frame at a controlled capture step. The provided file excerpts do not include the engine implementation or the call site for BeginFrame, so implementation-specific details—such as the CDP command, timestamp units, or how capture waits for completion—cannot be verified here.

Sources: [packages/core/src/runtime/window.d.ts:131-140](), [packages/core/src/runtime/init.ts:1-3](), [packages/core/src/runtime/media.ts:59-83](), [packages/core/src/runtime/init.test.ts:141-163]()

---

## Frame Adapter Pattern

The runtime imports adapter factories for animation and rendering systems, including GSAP, CSS, Lottie, WAAPI, Three.js, TypeGPU, Anime.js, D3, Mapbox, Leaflet, Google Maps, and MapLibre. These imports establish the adapters as runtime integration points; the excerpt does not show every factory’s initialization or dispatch behavior. [packages/core/src/runtime/init.ts:69-104]()

| Adapter factory | Technology or integration | Evidence in supplied source |
|---|---|---|
| `createGsapAdapter` | GSAP timeline integration | Imported with GSAP seek and rerender helpers. [packages/core/src/runtime/init.ts:71-78]() |
| `createCssAdapter` | CSS animation integration | Imported in runtime initialization. [packages/core/src/runtime/init.ts:69-70]() |
| `createLottieAdapter` | Lottie integration | Imported in runtime initialization. [packages/core/src/runtime/init.ts:80-80]() |
| `createWaapiAdapter` | Web Animations API integration | Imported in runtime initialization. [packages/core/src/runtime/init.ts:104-104]() |
| `createThreeAdapter` | Three.js integration | Imported in runtime initialization. [packages/core/src/runtime/init.ts:81-81]() |
| `createTypegpuAdapter` | TypeGPU integration | Imported in runtime initialization. [packages/core/src/runtime/init.ts:88-88]() |
| `createAnimeJsAdapter` | Anime.js integration | Imported in runtime initialization. [packages/core/src/runtime/init.ts:80-80]() |
| `createD3Adapter` | D3 integration | Imported in runtime initialization. [packages/core/src/runtime/init.ts:87-87]() |
| `createMapboxAdapter`, `createLeafletAdapter`, `createGoogleMapsAdapter`, `createMaplibreAdapter` | Map integrations | Imported in runtime initialization. [packages/core/src/runtime/init.ts:82-86]() |

The GSAP adapter contains a specific deterministic rerender path: `rerenderGsapTimelineAt` takes a timeline and target time, then renders around that time with suppressed events. The implementation handles same-time steps and tweens that begin at the target position, restoring temporarily changed child and parent state afterward. [packages/core/src/runtime/adapters/gsap.ts:8-49]()

**Diagram: Adapter names mapped to runtime code entities**

Sources: [packages/core/src/runtime/init.ts:69-104](), [packages/core/src/runtime/adapters/gsap.ts:8-49]()

```mermaid
flowchart TD
    Runtime["init.ts"]
    Runtime --> GSAP["createGsapAdapter"]
    Runtime --> CSS["createCssAdapter"]
    Runtime --> Lottie["createLottieAdapter"]
    Runtime --> WAAPI["createWaapiAdapter"]
    Runtime --> Three["createThreeAdapter"]
    Runtime --> TypeGPU["createTypegpuAdapter"]
    Runtime --> Anime["createAnimeJsAdapter"]
    Runtime --> D3["createD3Adapter"]
    Runtime --> Maps["createMapboxAdapter / createLeafletAdapter / createGoogleMapsAdapter / createMaplibreAdapter"]
    GSAP --> Rerender["rerenderGsapTimelineAt"]
```

Sources: [packages/core/src/runtime/init.ts:69-104](), [packages/core/src/runtime/adapters/gsap.ts:8-49]()

---

## Global Timelines and State (`window.__timelines`)

`window.__timelines` is declared as a record from composition identifiers to `RuntimeTimelineLike` objects. The same global declaration describes `window.__player`, `window.__hf`, and seek-related state such as `window.__hfTypegpuTime` and `window.__hfWaitForSeekCompletion`. [packages/core/src/runtime/window.d.ts:38-64]()[packages/core/src/runtime/window.d.ts:131-155]()

`window.__hf.seek` accepts a time in seconds and optional runtime seek options. `window.__hfTypegpuTime` is documented as the current seek position for TypeGPU code. Its declaration recommends reading that value in a WebGPU render loop instead of `performance.now()`, and documents the `hf-seek` event as an imperative signal carrying a time. [packages/core/src/runtime/window.d.ts:59-64]()[packages/core/src/runtime/window.d.ts:131-140]()

The runtime’s media synchronization works from timed media elements: `refreshRuntimeMediaCache` scans `video` and `audio` elements, normally retaining those with `data-start`, and derives media clip records and the maximum media end. [packages/core/src/runtime/media.ts:110-148]()

**Diagram: Runtime globals mapped to their declared entities**

Sources: [packages/core/src/runtime/window.d.ts:38-64](), [packages/core/src/runtime/window.d.ts:131-155](), [packages/core/src/runtime/media.ts:110-148]()

```mermaid
flowchart LR
    SeekRequest["Seek request"]
    Player["window.__player"]
    HF["window.__hf.seek"]
    Timelines["window.__timelines"]
    TypeGPU["window.__hfTypegpuTime"]
    Event["hf-seek event"]
    Wait["window.__hfWaitForSeekCompletion"]
    Media["refreshRuntimeMediaCache"]

    SeekRequest --> Player
    SeekRequest --> HF
    HF --> Timelines
    HF --> TypeGPU
    HF --> Event
    Event --> Wait
    Timelines --> Media
```

Sources: [packages/core/src/runtime/window.d.ts:38-64](), [packages/core/src/runtime/window.d.ts:131-155](), [packages/core/src/runtime/media.ts:110-148]()

---

## The Seek and Render-Readiness Lifecycle

The supplied excerpts expose a seek-resolution helper imported into runtime initialization, `resolveRenderSeekTime`, and define `window.__hf.seek` as a public seek entry point. They do not include the body of `renderSeek` or enough of `init.ts` to establish its complete call sequence, so the steps below describe the visible contracts and barriers rather than a full implementation trace. [packages/core/src/runtime/init.ts:141-142]()[packages/core/src/runtime/window.d.ts:59-64]()

### Seek and media coordination

- Runtime initialization imports `resolveRenderSeekTime` alongside `createRuntimePlayer`. [packages/core/src/runtime/init.ts:141-142]()
- `refreshRuntimeMediaCache` gathers timed media and derives runtime media clips from element attributes and metadata. [packages/core/src/runtime/media.ts:110-148]()
- When a video is seeking or still loading its first current frame, `holdSeekBarrierUntilVideoLands` registers a seek-completion promise. The barrier listens for completion-related media events and has a wall-clock timeout cap. [packages/core/src/runtime/media.ts:59-83]()
- The global `__hfWaitForSeekCompletion` declaration provides a promise-based wait API with options for video-frame holds and timeout duration. [packages/core/src/runtime/window.d.ts:149-155]()
- `registerSeekCompletion` is also imported into `media.ts` and used to register the video-frame barrier. [packages/core/src/runtime/media.ts:17-18]()[packages/core/src/runtime/media.ts:69-83]()

**Diagram: Seek request and visible readiness contracts**

Sources: [packages/core/src/runtime/init.ts:141-142](), [packages/core/src/runtime/window.d.ts:59-64](), [packages/core/src/runtime/window.d.ts:149-155](), [packages/core/src/runtime/media.ts:59-83]()

```mermaid
sequenceDiagram
    participant Caller as "Player / render caller"
    participant API as "window.__hf.seek"
    participant Resolver as "resolveRenderSeekTime"
    participant Timeline as "window.__timelines"
    participant Media as "refreshRuntimeMediaCache / media synchronization"
    participant Barrier as "registerSeekCompletion"
    participant Ready as "window.__hfWaitForSeekCompletion"

    Caller->>API: "Request time in seconds"
    API->>Resolver: "Resolve render seek time"
    Resolver-->>API: "Resolved seek time"
    API->>Timeline: "Drive composition timeline"
    API->>Media: "Synchronize timed media"
    Media->>Barrier: "Register video-frame completion hold"
    Caller->>Ready: "Wait for seek completion"
    Ready-->>Caller: "Resolve after registered work completes"
```

Sources: [packages/core/src/runtime/init.ts:141-142](), [packages/core/src/runtime/window.d.ts:59-64](), [packages/core/src/runtime/window.d.ts:149-155](), [packages/core/src/runtime/media.ts:59-83]()

---

## GSAP Rerendering at a Target Time

`rerenderGsapTimelineAt` is a helper for re-rendering an existing GSAP timeline at a target time. It gathers children and landing marks, temporarily adjusts the time scales of children that start after the target, then invokes `renderOntoInAuthoredOrder`. A `finally` block restores the changed time scales and parent duration-related state; saved child render markers are restored afterward. [packages/core/src/runtime/adapters/gsap.ts:12-49]()

`renderOntoInAuthoredOrder` performs a suppressed-events render just below the target time when possible, or just above it at zero, and then renders at the target. This supports correct application of same-time steps and tween start values in authored order. [packages/core/src/runtime/adapters/gsap.ts:51-67]()

Sources: [packages/core/src/runtime/adapters/gsap.ts:12-49](), [packages/core/src/runtime/adapters/gsap.ts:51-67]()

---

