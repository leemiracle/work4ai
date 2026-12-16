<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 7 Startup, Performance and Engine Analysis · fetched 2026-11-16 -->

# Startup, Performance and Engine Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/android/editor_font.rs](crates/cordial-runtime/src/android/editor_font.rs)
- [crates/cordial-runtime/src/android/input.rs](crates/cordial-runtime/src/android/input.rs)
- [crates/cordial-runtime/src/android/wayland.rs](crates/cordial-runtime/src/android/wayland.rs)
- [crates/cordial-runtime/src/android/window.rs](crates/cordial-runtime/src/android/window.rs)
- [crates/cordial-runtime/src/devctl.rs](crates/cordial-runtime/src/devctl.rs)
- [crates/cordial-shell/src/host_window.rs](crates/cordial-shell/src/host_window.rs)
- [docs/NEXT.md](docs/NEXT.md)
- [docs/analysis/startup-and-idle-cost.md](docs/analysis/startup-and-idle-cost.md)

</details>



## Purpose and Scope

This page provides a high-level overview of Cordial's startup sequencing mechanics, performance characteristics, resource utilization, and the engineering research corpus documenting Roblox engine behavior under Linux translation layers. 

Startup orchestration requires synchronizing the host environment, Bionic linker, JNI framework, and the engine's internal FastFlag initialization cycles. Failures in this sequence manifest as startup freezes, idle CPU consumption anomalies, or WSI synchronization stalls. Detailed technical deep dives are maintained in the child pages:

- **[Startup Freeze and the Post Gate](#7.1)** — First and second regime flag cache behaviors, the classic render thread freeze in `vkAcquireNextImageKHR`, `CORDIAL_POST_GATE` ([ADR-065]()), startup watch routines, and capture tooling.
- **[Engine Reverse-Engineering Notes](#7.2)** — The `docs/analysis/` research corpus covering flag initialization, undefined symbol resolution, FastLog channel shapes, observed Java surface methods, execution traces, and protocol diffing against Sober.

---

## 7.1 Startup Freeze and the Post Gate

Startup sequencing in Cordial is bifurcated into two distinct regimes determined entirely by the presence or absence of a valid FastFlag cache (`flag_cache.dat`) within the profile cache directory [docs/NEXT.md:25-48](). 

Under a cache miss (first regime), the engine processes `onFlagsFailed` bootstrap callbacks, queries the CDN for flag definitions (`getFlags: flag cache miss`), and subsequently executes `startLuaApp_` [docs/NEXT.md:33-39](). Conversely, when a valid flag cache exists (second regime), the engine acknowledges `onFlagsLoaded` immediately, bypassing CDN fetching and entering the Lua application state within milliseconds [docs/NEXT.md:37-40]().

A critical failure mode identified in the analysis corpus is the classic startup freeze, wherein the engine's render thread blocks indefinitely inside `vkAcquireNextImageKHR` -> `wsi_wl_swapchain_acquire_next_image_explicit` -> `drmSyncobjTimelineWait` because compositor synchronization tokens are never released [docs/NEXT.md:50-65](). To mitigate this, Cordial implements late-posting mechanisms and post-gate synchronization flags (governed by [ADR-065]()) to ensure that bootstrap handoffs occur outside the vulnerable render-init window [docs/NEXT.md:70-85]().

For comprehensive details on flag cache regimes, render-thread lockups, and capture harnesses, see [Startup Freeze and the Post Gate](#7.1).

```mermaid
graph TD
    Start["Process Launch"] --> CheckCache{"flag_cache.dat exists?"}
    
    CheckCache -->|No: First Regime| MissPath["onFlagsFailed -> CDN getFlags"]
    CheckCache -->|Yes: Second Regime| HitPath["onFlagsLoaded -> Immediate startLuaApp_"]
    
    MissPath --> WindowCheck{"Render Step in Window?"}
    HitPath --> NormalPost["Default Post Timing"]
    
    WindowCheck -->|Yes| Freeze["Classic Freeze: vkAcquireNextImageKHR"]
    WindowCheck -->|No| Healthy["Healthy Launch"]
    
    subgraph "Mitigation Layer"
        PostGate["CORDIAL_POST_GATE / ADR-065"]
        AsyncPost["cordial_post_async"]
    end
    
    Freeze -.->|Mitigated by| PostGate
```

**Sources:** [docs/NEXT.md:25-107]()

---

## 7.2 Engine Reverse-Engineering Notes

Cordial's engineering approach relies on systematic observation and documentation of Roblox's Android build rather than in-process introspection or binary modification [docs/analysis/startup-and-idle-cost.md:1-25](). The research corpus located in `docs/analysis/` compiles empirical findings regarding FastFlag initializations, FastLog (`flog`) channel structures, native symbol bindings, and Java framework interactions [docs/NEXT.md:1-107]().

Performance profiling indicates that while Cordial achieves parity or superiority regarding startup wall-clock times compared to controls like Sober and mocktail, it exhibits bimodal idle behavior [docs/analysis/startup-and-idle-cost.md:15-38](). Specifically, a subset of launches fails to enter the engine's idle throttle state, resulting in a single CPU core pinned at 100% utilization indefinitely [docs/analysis/startup-and-idle-cost.md:100-110](). The analysis corpus documents trace sessions, app-bridge messaging sequences, and text diffing against alternative runtimes to isolate these scheduling anomalies.

For in-depth documentation of FastLog channel topologies, symbol analysis, and comparative benchmarking, see [Engine Reverse-Engineering Notes](#7.2).

```mermaid
graph TD
    AnalysisCorpus["docs/analysis/ Research Corpus"] --> FlagInit["Flag-Init & FastFlag Cache Analysis"]
    AnalysisCorpus --> FlogChannels["FastLog Channel Shapes & Traces"]
    AnalysisCorpus --> JavaSurface["Observed Java Surface Methods"]
    AnalysisCorpus --> PerfMetrics["Startup & Idle Cost Benchmarks"]
    
    PerfMetrics --> BimodalState{"Idle Throttle Active?"}
    BimodalState -->|Yes| Throttled["Idle CPU ~6-8%"]
    BimodalState -->|No| Pinned["Pinned CPU ~104% (Core Lock)"]
    
    subgraph "Code Entities"
        Loader["cordial_load (cordial-load)"]
        Runtime["cordial_runtime"]
        DevCtl["cordial_runtime::devctl"]
    end
    
    FlagInit -.-> Loader
    JavaSurface -.-> Runtime
    PerfMetrics -.-> DevCtl
```

**Sources:** [docs/NEXT.md:1-107](), [docs/analysis/startup-and-idle-cost.md:1-118]()

---

