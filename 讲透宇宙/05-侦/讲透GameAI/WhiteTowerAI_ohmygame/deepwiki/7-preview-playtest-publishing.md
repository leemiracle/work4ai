<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 7 Preview, Playtest & Publishing · fetched 2026-11-12 -->

# Preview, Playtest & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/preinstalled-plugins.json
- docs/plugin-logos.md
- docs/preview-runtime.md
- scripts/prepare-preinstalled-plugins.ts
- src/daemon/plugin-conversion.ts
- src/daemon/preview.ts
- src/daemon/publish/archive.ts
- src/daemon/publish/client.ts
- src/shared/preview-settings.ts
- src/shared/publish-v1.ts
- test/archive.test.ts
- test/preinstalled-plugins.test.ts
- test/preview-lifecycle.test.ts
- test/preview.test.ts
- test/publish.test.ts

</details>



This page provides a high-level overview of the local execution, agent-driven playtesting, and community publishing pipeline within OhMyGame. The system coordinates local development servers, asset packaging, and remote synchronization so that AI agents and human creators can iterate on games seamlessly.

For detailed technical breakdowns, see the following child pages:
- [Preview Runtime & Proxy](#7.1) — PreviewManager lifecycle, readiness detection, static preview serving, preview proxy, dependency handling, and player windows.
- [Playtest & game_use](#7.2) — Desktop playtest drivers, viewport fitting, automated playtest tools, and player controls.
- [Publishing & Community](#7.3) — Publish archive formats, remote publish clients, community routes, cover management, and profile browsing.

---

## 7.1. Preview Runtime & Proxy

The preview subsystem manages local development servers, static file hosting, and process supervision for web games and interactive stories [src/daemon/preview.ts:102-127](). When a workspace file changes or a user requests execution, `PreviewManager` inspects the project configuration, installs dependencies if necessary [src/daemon/preview.ts:164](), and launches the appropriate preview runtime [src/daemon/preview.ts:102]().

Static files and server-backed apps are exposed through `PreviewProxy`, which handles request forwarding, live-reload injection, and runtime tuning communication [src/daemon/preview.ts:34](). Projects can operate via automatic framework scripts (such as Vite or Next.js), static directory serving, or custom commands [docs/preview-runtime.md:24-30]().

```mermaid
graph TD
  PM["PreviewManager"] -->|acquires lease| S["PreviewSession"]
  S -->|watches files| W["FSWatcher"]
  W -->|triggers rebuild| HB["ArtifactBuilder / preview()"]
  PM -->|spawns child process| CP["ChildProcess"]
  CP -->|listens on port| PX["PreviewProxy"]
  PX -->|serves URL| UI["Web Game Player Window"]

  style PM fill:none,stroke:#000,stroke-width:2px
  style PX fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Preview management and proxy architecture mapping natural concepts to `PreviewManager` and `PreviewProxy`.*

For deep dives into process lifecycles, readiness probes, timeout configurations, and package manager integration, see [Preview Runtime & Proxy](#7.1).

**Sources:** `src/daemon/preview.ts:102-185`, `docs/preview-runtime.md:1-110`

---

## 7.2. Playtest & `game_use`

Playtesting bridges human-in-the-loop verification and automated agent evaluations. Desktop playtest drivers render game viewports with specific scaling constraints (such as mobile landscape frames or custom aspect ratios) [docs/preview-runtime.md:106-110]() while exposing specialized telemetry and inspection tools to the AI agent.

The agent interacts with running games through designated tools (`game_use`), capturing screenshots, simulating input events, and validating state transitions against expected game rules.

For details on viewport fitting, desktop driver mechanics, and agent playtest tools, see [Playtest & game_use](#7.2).

**Sources:** `docs/preview-runtime.md:106-110`

---

## 7.3. Publishing & Community

Publishing packages a project's workspace into a compressed, standardized ZIP archive suitable for community distribution. `ArtifactBuilder` validates the project type, ensures build scripts have executed successfully, and strips internal metadata like `.env` secrets or `.ohmygame` configuration files [src/daemon/publish/archive.ts:36-70](), [test/publish.test.ts:62-91]().

Once compiled, `RemotePublisher` transmits the binary artifact along with metadata (such as titles, descriptions, and WebP game covers located at `__ohmygame/cover.webp`) to the OhMyGame cloud API via multipart uploads [src/daemon/publish/client.ts:56-62](), [src/shared/publish-v1.ts:1-4]().

```mermaid
graph TD
  AB["ArtifactBuilder"] -->|builds folder/zip| Z["Buffer Archive"]
  Z -->|signed request| RP["RemotePublisher"]
  RP -->|POST /v1/games/:id/deployments| API["Community REST API"]
  API -->|stores artifacts| DA["Publish Data Directory"]
  API -->|exposes listing| COM["Community Routes"]

  style AB fill:none,stroke:#000,stroke-width:2px
  style RP fill:none,stroke:#000,stroke-width:2px
  style API fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Publishing pipeline mapping archive generation to `ArtifactBuilder` and transport to `RemotePublisher`.*

For details on publish archive specifications, idempotency keys, upload timeouts, and community browsing endpoints, see [Publishing & Community](#7.3).

**Sources:** `src/daemon/publish/archive.ts:36-105`, `src/daemon/publish/client.ts:40-150`, `src/shared/publish-v1.ts:1-60`, `test/publish.test.ts:62-91`

---

