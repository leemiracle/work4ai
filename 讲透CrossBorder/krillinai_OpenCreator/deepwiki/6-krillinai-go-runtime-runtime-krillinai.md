<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 6 KrillinAI Go Runtime (runtime/krillinai) · fetched 2026-11-17 -->

# KrillinAI Go Runtime (runtime/krillinai)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/krillin/cli-runner.ts](apps/daemon/src/creator/krillin/cli-runner.ts)
- [runtime/krillinai/internal/cli/commands.go](runtime/krillinai/internal/cli/commands.go)
- [runtime/krillinai/internal/pipeline/subtitle.go](runtime/krillinai/internal/pipeline/subtitle.go)
- [runtime/krillinai/internal/pipeline/subtitle_test.go](runtime/krillinai/internal/pipeline/subtitle_test.go)
- [runtime/krillinai/internal/service/youtube_subtitle.go](runtime/krillinai/internal/service/youtube_subtitle.go)
- [runtime/krillinai/internal/service/youtube_subtitle_test.go](runtime/krillinai/internal/service/youtube_subtitle_test.go)

</details>



The `runtime/krillinai` package provides the Go-based media service and command-line interface (`krillinai-cli`) powering OpenCreator's heavy media operations. It handles subtitle acquisition, YouTube caption extraction, speech-to-text transcription, text-to-speech (TTS) synthesis, and FFmpeg-driven video rendering and cover generation. 

As a parent page, this document summarizes the core components of the Go runtime. For detailed implementation mechanics, refer to the child pages:
- [Subtitle & Audio Pipelines](#6.1)
- [CLI Contract & Daemon Adapter](#6.2)

---

## Architecture & System Overview

The Go runtime operates as a standalone binary invoked by the Node.js Fastify daemon (`apps/daemon`). It implements a strict command-line contract, translating incoming CLI flags into modular processing pipelines for subtitles, audio, and rendering.

```mermaid
graph TD
    subGraph "Natural Language Space"
        A["YouTube Video Link"] --> B["Subtitle Acquisition"]
        C["Local Audio Source"] --> D["Speech Transcription"]
        E["Raw Script / SRT"] --> F["TTS Dubbing & Rendering"]
    end

    subGraph "Code Entity Space"
        B --> G["YouTubeSubtitleService (runtime/krillinai/internal/service/youtube_subtitle.go:47-75)"]
        D --> H["GenerateSubtitles (runtime/krillinai/internal/pipeline/subtitle.go:35-142)"]
        F --> I["Command Parse (runtime/krillinai/internal/cli/commands.go:47-60)"]
    end

    G --> J["krillinai-cli Binary"]
    H --> J
    I --> J
```
**Sources:** `runtime/krillinai/internal/service/youtube_subtitle.go:47-75`, `runtime/krillinai/internal/pipeline/subtitle.go:35-142`, `runtime/krillinai/internal/cli/commands.go:47-60`

---

## 6.1 Subtitle & Audio Pipelines

The subtitle and audio subsystems orchestrate speech recognition, platform caption downloading, translation, and SRT timeline management. The `YouTubeSubtitleService` manages VTT track parsing and metadata resolution via `yt-dlp` integration (`[runtime/krillinai/internal/service/youtube_subtitle.go:47-75]()`). 

When platform captions are unavailable or disabled, the pipeline automatically falls back to local audio transcription models (`[runtime/krillinai/internal/pipeline/subtitle.go:35-142]`). The subsystem also validates external binary dependencies (such as `ffmpeg` and `yt-dlp`) and applies customizable subtitle styling rules and fonts.

For complete details on audio2subtitle, youtube subtitle selection, timeline formatting, and dependency verification, see [Subtitle & Audio Pipelines](#6.1).

**Sources:** `runtime/krillinai/internal/service/youtube_subtitle.go:47-75`, `runtime/krillinai/internal/pipeline/subtitle.go:35-142`

---

## 6.2 CLI Contract & Daemon Adapter

The `krillinai-cli` command router defines the CLI contract invoked by the Node.js backend. Commands are parsed and dispatched via `internal/cli/commands.go` (`[runtime/krillinai/internal/cli/commands.go:47-60]()`), supporting subcommands such as `subtitle`, `tts`, `speech`, `render-horizontal`, `render-vertical`, and `pipeline`.

On the daemon side, `cli-runner.ts` prepares the execution environment, materializes configurations, and spawns the Go executable while streaming real-time progress frames (`[apps/daemon/src/creator/krillin/cli-runner.ts:87-193]()`).

```mermaid
graph TD
    subGraph "Natural Language Space"
        A["Node Daemon Request"] --> B["Process Spawning"]
        B --> C["CLI Flag Parsing"]
        C --> D["Task Execution"]
    end

    subGraph "Code Entity Space"
        A --> E["runKrillinCli (apps/daemon/src/creator/krillin/cli-runner.ts:87-193)"]
        C --> F["Parse Command (runtime/krillinai/internal/cli/commands.go:47-60)"]
        D --> G["GenerateSubtitles (runtime/krillinai/internal/pipeline/subtitle.go:35-142)"]
    end

    E --> F
    F --> G
```
**Sources:** `apps/daemon/src/creator/krillin/cli-runner.ts:87-193`, `runtime/krillinai/internal/cli/commands.go:47-60`, `runtime/krillinai/internal/pipeline/subtitle.go:35-142`

For comprehensive documentation on internal CLI commands, dependency loaders, and the adapter bridge connecting the Fastify daemon to the Go binary, see [CLI Contract & Daemon Adapter](#6.2).

**Sources:** `apps/daemon/src/creator/krillin/cli-runner.ts:87-193`, `runtime/krillinai/internal/cli/commands.go:47-60`

---

