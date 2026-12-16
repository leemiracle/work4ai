<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · page 5 Engine Package · fetched 2026-11-22 -->

# Engine Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/browser/ffmpeg.test.ts](packages/cli/src/browser/ffmpeg.test.ts)
- [packages/cli/src/browser/ffmpeg.ts](packages/cli/src/browser/ffmpeg.ts)
- [packages/cli/src/browser/launch.env.test.ts](packages/cli/src/browser/launch.env.test.ts)
- [packages/cli/src/browser/manager.test.ts](packages/cli/src/browser/manager.test.ts)
- [packages/cli/src/browser/manager.ts](packages/cli/src/browser/manager.ts)
- [packages/cli/src/browser/preflight.test.ts](packages/cli/src/browser/preflight.test.ts)
- [packages/cli/src/browser/preflight.ts](packages/cli/src/browser/preflight.ts)
- [packages/cli/src/commands/browser.ts](packages/cli/src/commands/browser.ts)
- [packages/cli/src/server/studioServer.renderBrowser.test.ts](packages/cli/src/server/studioServer.renderBrowser.test.ts)
- [packages/cli/src/utils/leftOutReference.test.ts](packages/cli/src/utils/leftOutReference.test.ts)
- [packages/cli/src/utils/receivedRender.win32.test.ts](packages/cli/src/utils/receivedRender.win32.test.ts)
- [packages/core/src/chromeEnv.test.ts](packages/core/src/chromeEnv.test.ts)
- [packages/core/src/chromeEnv.ts](packages/core/src/chromeEnv.ts)
- [packages/engine/src/config.test.ts](packages/engine/src/config.test.ts)
- [packages/engine/src/config.ts](packages/engine/src/config.ts)
- [packages/engine/src/services/browserManager-ownerMarker.test.ts](packages/engine/src/services/browserManager-ownerMarker.test.ts)
- [packages/engine/src/services/browserManager-seatbelt.test.ts](packages/engine/src/services/browserManager-seatbelt.test.ts)
- [packages/engine/src/services/browserManager-vulkanEnv.test.ts](packages/engine/src/services/browserManager-vulkanEnv.test.ts)
- [packages/engine/src/services/browserManager-wslEnv.test.ts](packages/engine/src/services/browserManager-wslEnv.test.ts)
- [packages/engine/src/services/browserManager.test.ts](packages/engine/src/services/browserManager.test.ts)
- [packages/engine/src/services/browserManager.ts](packages/engine/src/services/browserManager.ts)
- [packages/engine/src/services/chromeHostCeiling.test.ts](packages/engine/src/services/chromeHostCeiling.test.ts)
- [packages/engine/src/services/chromeHostCeiling.ts](packages/engine/src/services/chromeHostCeiling.ts)
- [packages/engine/src/services/chromeSandbox.test.ts](packages/engine/src/services/chromeSandbox.test.ts)
- [packages/engine/src/services/frameCapture-pageTabLost.test.ts](packages/engine/src/services/frameCapture-pageTabLost.test.ts)
- [packages/engine/src/services/frameCapture-staticDedupVerificationPage.test.ts](packages/engine/src/services/frameCapture-staticDedupVerificationPage.test.ts)
- [packages/engine/src/services/frameCapture-verificationBackground.test.ts](packages/engine/src/services/frameCapture-verificationBackground.test.ts)
- [packages/engine/src/services/frameCapture-verificationPage.test.ts](packages/engine/src/services/frameCapture-verificationPage.test.ts)
- [packages/engine/src/services/hdrCapture-ownerMarker.test.ts](packages/engine/src/services/hdrCapture-ownerMarker.test.ts)
- [packages/engine/src/services/hdrCapture.ts](packages/engine/src/services/hdrCapture.ts)

</details>



## Purpose and Scope

`@hyperframes/engine` is HyperFrames’ execution layer responsible for seekable-page rendering, browser lifecycle management, frame capture, media extraction, audio mixing, and encoding. Its primary contract is framework-agnostic: composition pages expose a deterministic `seek(time)` interface and runtime protocol hooks (`window.__hf`), enabling headless capture without tying the engine to a specific animation framework [packages/engine/src/index.ts:1-6]() [packages/engine/src/types.ts:107-138]().

This package coordinates with `@hyperframes/producer` to power staged video rendering [packages/producer/src/services/renderOrchestrator.ts:6-22](). This page provides a high-level overview of the engine subsystems. For detailed child pages, see [Frame Capture and Browser Management](#5.1), [Video Frame Extraction and Audio Mixing](#5.2), and [Encoding Pipeline](#5.3).

Sources: [packages/engine/src/index.ts:1-6](), [packages/engine/src/types.ts:107-138](), [packages/producer/src/services/renderOrchestrator.ts:6-22]()

---

## Core Responsibilities

### Browser Management and Frame Capture

The engine utilizes `browserManager.ts` to handle Puppeteer browser lifecycles, executable resolution, launch arguments, and pooled browser leases via `BrowserLeasePool` [packages/engine/src/services/browserManager.ts:2-6]() [packages/engine/src/services/browserManager.ts:52-56](). It probes hardware WebGL info and manages GPU rendering modes (`browserGpuMode`) [packages/engine/src/config.ts:46-54](). Frame capture itself (`frameCapture.ts`) interacts with Chrome's BeginFrame CDP commands or screenshot fallbacks.

For full details, see [Frame Capture and Browser Management](#5.1).

Sources: [packages/engine/src/services/browserManager.ts:2-6](), [packages/engine/src/services/browserManager.ts:52-56](), [packages/engine/src/config.ts:46-54]()

### Video Frame Extraction and Audio Mixing

Before rendering or capture phases, video assets can be pre-extracted using FFmpeg utilities (`videoFrameExtractor`), cached (`extractionCache`), and injected back during playback (`videoFrameInjector`). Audio mixing handles multi-track extraction, padding, trimming, and AAC mixing (`audioMixer`).

For implementation details, see [Video Frame Extraction and Audio Mixing](#5.2).

Sources: [packages/engine/src/types.ts:58-82](), [packages/producer/src/services/renderOrchestrator.ts:12-22]()

### Encoding Pipeline

The encoding layer turns captured frame sequences into final video files or GIFs using `chunkEncoder.ts`, `streamingEncoder.ts`, and `gpuEncoder.ts`. It supports codec selection, CRF presets, chunked concatenation via `ffprobe` utils, and transparency preservation through WebM or MOV containers.

For implementation details, see [Encoding Pipeline](#5.3).

Sources: [packages/engine/src/index.ts:181-211](), [packages/producer/src/services/renderOrchestrator.ts:16-22]()

---

## System Architecture Diagram

**From Render Orchestration to Engine Execution**

```mermaid
flowchart LR
  subgraph Producer["Producer Package"]
    Orchestrator["renderOrchestrator.ts"]
  end
  subgraph Engine["@hyperframes/engine Package"]
    BrowserMgr["browserManager.ts"]
    Capture["frameCapture.ts"]
    HdrCap["hdrCapture.ts"]
    Config["config.ts"]
  end
  Orchestrator --> BrowserMgr
  BrowserMgr --> Capture
  Capture --> HdrCap
  BrowserMgr --> Config
```

Sources: [packages/engine/src/services/browserManager.ts:2-6](), [packages/engine/src/services/hdrCapture.ts:3-20](), [packages/engine/src/config.ts:21-35]()

**From Page Protocol to Capture Execution**

```mermaid
flowchart LR
  subgraph Page["Composition Page"]
    Protocol["HfProtocol"]
    Seek["seek(time)"]
  end
  subgraph Engine["Engine Capture Layer"]
    Session["createCaptureSession"]
    BeginFrame["beginFrameCapture"]
    Screenshot["pageScreenshotCapture"]
  end
  Protocol --> Seek
  Seek --> Session
  Session --> BeginFrame
  Session --> Screenshot
```

Sources: [packages/engine/src/types.ts:107-138](), [packages/engine/src/index.ts:117-149]()

---

## Key Code Entities and Their Roles

| Area | Code Entities | Role |
|---|---|---|
| Browser Lifecycle | `browserManager.ts`, `BrowserLeasePool` [packages/engine/src/services/browserManager.ts:2-6](), [packages/engine/src/services/browserManager.ts:52-56]() | Manages Puppeteer launches, executable resolution, and browser lease pooling. |
| Configuration | `config.ts` [packages/engine/src/config.ts:21-35]() | Typed configuration for rendering parameters, parallel workers, and GPU modes. |
| HDR & WebGPU | `hdrCapture.ts` [packages/engine/src/services/hdrCapture.ts:3-20]() | Captures HDR frames via WebGPU float16 readback and PQ/HLG color conversions. |
| Host Ceiling | `chromeHostCeiling.ts` [packages/engine/src/services/chromeHostCeiling.ts:18-24]() | Resolves Chromium version ceilings and managed shell digests across platforms. |

Sources: [packages/engine/src/services/browserManager.ts:2-6](), [packages/engine/src/services/browserManager.ts:52-56](), [packages/engine/src/config.ts:21-35](), [packages/engine/src/services/hdrCapture.ts:3-20](), [packages/engine/src/services/chromeHostCeiling.ts:18-24]()

---

## Subsystems Overview and Child Pages

### Frame Capture and Browser Management

Covers Chrome launching, pooling via `BrowserLeasePool`, BeginFrame CDP integration, GPU mode probing (`software`, `hardware`, `auto`), and parallel worker coordination [packages/engine/src/services/browserManager.ts:2-56](). For full details, see [Frame Capture and Browser Management](#5.1).

Sources: [packages/engine/src/services/browserManager.ts:2-56](), [packages/engine/src/config.ts:46-54]()

### Video Frame Extraction and Audio Mixing

Covers FFmpeg pre-extraction (`videoFrameExtractor`), caching, frame injection tables, and multi-track audio mixing and padding. For full details, see [Video Frame Extraction and Audio Mixing](#5.2).

Sources: [packages/engine/src/types.ts:58-82](), [packages/producer/src/services/renderOrchestrator.ts:12-22]()

### Encoding Pipeline

Covers chunked and streaming encoders (`chunkEncoder`, `streamingEncoder`), GPU encoders, CRF presets, and transparent video formats. For full details, see [Encoding Pipeline](#5.3).

Sources: [packages/engine/src/index.ts:181-211](), [packages/producer/src/services/renderOrchestrator.ts:16-22]()

---

## Summary

`@hyperframes/engine` provides the core browser and media execution layer for HyperFrames. By separating browser lifecycle management, frame capture, media extraction, and encoding into robust modules, it enables reliable, deterministic rendering across various environments. Continue to [Frame Capture and Browser Management](#5.1), [Video Frame Extraction and Audio Mixing](#5.2), and [Encoding Pipeline](#5.3) for deeper technical documentation.

Sources: [packages/engine/src/index.ts:82-211](), [packages/producer/src/services/renderOrchestrator.ts:12-22]()

---

