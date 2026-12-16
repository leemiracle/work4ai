<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft · page 4 ArtCraft Native (egui App) · fetched 2026-11-16 -->

# ArtCraft Native (egui App)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/README.md](artcraft-native/README.md)
- [artcraft-native/src/app.rs](artcraft-native/src/app.rs)
- [artcraft-native/src/main.rs](artcraft-native/src/main.rs)

</details>



## Purpose and Scope

`artcraft-native` is a pure-Rust desktop client for ArtCraft built using the [`egui`](https://github.com/emilk/egui) immediate-mode UI framework [`artcraft-native/README.md:1-3`](). Unlike the primary desktop application in `crates/desktop/artcraft`, `artcraft-native` contains no Tauri runtime, no Node.js processes, and no JavaScript webviews, relying instead on direct HTTP calls through the shared `artcraft_client` API crates [`artcraft-native/README.md:3-6`](). The only embedded webview is reserved exclusively for the Midjourney sign-in workflow to capture login cookies [`artcraft-native/README.md:3-6`](). 

The visual design implements a brutalist webapp aesthetic featuring near-black surfaces, white/15 hairlines, and 3px corner radiuses on controls, matching the frontend web client [`artcraft-native/README.md:7-9`](). Typography uses Archivo for display headers, Inter for body copy, and Geist Mono for labels, with brand blue accenting primary actions [`artcraft-native/README.md:7-9`]().

```mermaid
graph TD
  subgraph "ArtCraft Native App"
    A[main.rs] --> B[app::ArtcraftApp]
    B --> C[backend::Backend]
    B --> D[shell::Shell]
    B --> E[pages::CreateImagePage]
    B --> F[pages::CreateVideoPage]
    B --> G[pages::CreateAudioPage]
  end
  subgraph "Shared Crates"
    C --> H[artcraft_client]
    C --> I[artcraft_router]
  end
  style A fill:none
  style B fill:none
  style C fill:none
  style D fill:none
  style E fill:none
  style F fill:none
  style G fill:none
  style H fill:none
  style I fill:none
```
Sources: `artcraft-native/src/main.rs:1-28`[], `artcraft-native/src/app.rs:73-118`[]

---

## 4.1. Native Backend Runtime & Wire Layer

The `backend` module manages asynchronous operations using a dedicated Tokio runtime, routing server responses back to the UI thread via event channels [`artcraft-native/README.md:30-34`](). It handles session persistence, token synchronization with the Tauri app's cookie jar (`<cache dir>/ai.artcraft.app/.cookies`), and local configuration management [`artcraft-native/README.md:22-27`]().

To prevent breaking changes when server enum definitions evolve, the wire layer (`backend::wire`) utilizes lenient decoding rules for batch prompts, audio model lists, and session jobs [`artcraft-native/README.md:32-54`](). Media assets are handled by an asynchronous `MediaCache` that downloads and decodes thumbnails and previews off-thread, while `backend::audio` manages single-clip playback, waveform rendering, and seek operations [`artcraft-native/README.md:35-36`](). Provider integrations for Midjourney and fal manage asynchronous jobs through a local worker module that resumes unfinished tasks across restarts [`artcraft-native/README.md:37-61`]().

For deep technical details on Tokio task scheduling, lenient wire deserialization structs, and media caching mechanics, see [Native Backend Runtime & Wire Layer](#4.1).

Sources: `artcraft-native/README.md:22-61`[], `artcraft-native/src/backend/mod.rs:1-15`[]

---

## 4.2. Native Pages, Prompt Box & Overlays

The UI layout is divided into primary creation interfaces (`CreateImagePage`, `CreateVideoPage`, and `CreateAudioPage`), auxiliary pages like Home and Library, and a customized window shell with a sidebar and custom title bar [`artcraft-native/README.md:40-43`](). 

```mermaid
graph TD
  subgraph "Page Dispatch"
  P[ArtcraftApp] -->|Page::CreateImage| CI[CreateImagePage]
  P -->|Page::CreateVideo| CV[CreateVideoPage]
  P -->|Page::CreateAudio| CA[CreateAudioPage]
  end
  subgraph "Prompt Framework"
  CI --> PB[PromptBox]
  CV --> PB
  CA --> PB
  PB --> REF[ReferencesDeck]
  PB --> SEL[ModelSelector]
  end
  style P fill:none
  style CI fill:none
  style CV fill:none
  style CA fill:none
  style PB fill:none
  style REF fill:none
  style SEL fill:none
```
Sources: `artcraft-native/src/app.rs:73-118`[], `artcraft-native/src/shell.rs:1-30`[]

The shared prompt box serves as the central control surface for generation requests, supporting auto-growing text inputs, focus mode, history counters, and markdown-style mentions like `@Character`, `@Image1`, or `@Video1` with inline autocomplete [`artcraft-native/README.md:63-88`](). Reference management allows dragging, dropping, pasting, and picking assets from the library or reference deck [artcraft-native/README.md:72-74](). Overlays handle complex interactions including account settings, character creation modals, library pickers, and lightbox media inspection [artcraft-native/README.md:42]().

For comprehensive documentation on prompt box state management, grid layouts, and overlay dialogs, see [Native Pages, Prompt Box & Overlays](#4.2).

Sources: `artcraft-native/README.md:63-97`[], `artcraft-native/src/app.rs:86-114`[]

---

## 4.3. Native UI Toolkit & Theme

`artcraft-native` implements a custom styling system atop `egui` to enforce the application's brutalist design tokens [artcraft-native/README.md:7-9, 44](). The theme configuration defines precise spacing rules, color palettes, and typography hierarchies loaded from application assets [artcraft-native/README.md:7-9](). 

The UI toolkit provides reusable widgets including custom window chrome with drag-and-resize regions, Lucide-styled vector icon renderers, toast notification managers, and specialized audio waveform visualizers [artcraft-native/README.md:43-44](). Visual regression and widget tests validate layout compliance across platforms [artcraft-native/README.md:44]().

For complete specifications on theme token definitions, custom widget implementations, and testing frameworks, see [Native UI Toolkit & Theme](#4.3).

Sources: `artcraft-native/README.md:7-9`[], `artcraft-native/src/theme.rs:1-20`[]

---

