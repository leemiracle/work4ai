<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 7 Podcast Generation System · fetched 2026-11-19 -->

# Podcast Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/podcasts.py](api/routers/podcasts.py)
- [commands/podcast_commands.py](commands/podcast_commands.py)
- [docs/2-CORE-CONCEPTS/podcasts-explained.md](docs/2-CORE-CONCEPTS/podcasts-explained.md)
- [docs/3-USER-GUIDE/creating-podcasts.md](docs/3-USER-GUIDE/creating-podcasts.md)
- [docs/3-USER-GUIDE/interface-overview.md](docs/3-USER-GUIDE/interface-overview.md)
- [frontend/src/components/podcasts/EpisodeCard.test.tsx](frontend/src/components/podcasts/EpisodeCard.test.tsx)
- [open_notebook/podcasts/models.py](open_notebook/podcasts/models.py)
- [tests/test_podcast_audio_containment.py](tests/test_podcast_audio_containment.py)
- [tests/test_podcast_episode_model_resolution.py](tests/test_podcast_episode_model_resolution.py)
- [tests/test_podcast_job_status_batching.py](tests/test_podcast_job_status_batching.py)
- [tests/test_podcast_path.py](tests/test_podcast_path.py)
- [tests/test_podcast_speaker_profile.py](tests/test_podcast_speaker_profile.py)

</details>



## Purpose & Scope

The Podcast Generation System is an AI-powered pipeline that transforms research sources and notes into structured audio dialogues. It orchestrates multi-stage workflows—generating outlines, writing conversational transcripts, and synthesizing speech via text-to-speech (TTS) providers—running asynchronously via a background job queue. 

This is a parent overview page. For deep technical details, implementation specifics, and user workflows, refer to the following child pages:
- [Episode & Speaker Profiles](#7.1) — Detailed documentation of speaker personas, episode configurations, database models, API endpoints, and UI configuration panels.
- [Generation Pipeline](#7.2) — Technical breakdowns of the execution workflow, prompt templates, file containment (`PODCASTS_FOLDER`), TTS integration, and failure classification / retry logic.
- [Podcast UI & Playback](#7.3) — Frontend components including `GeneratePodcastDialog`, content selection trees, `EpisodeCard`, and podcast playback management.

---

## System Architecture

The podcast subsystem bridges user-defined configuration profiles with asynchronous execution layers via `surreal-commands`. 

### Component & Code Entity Mapping

The following diagram bridges natural language subsystem concepts to exact code entities across the API backend, command runner, and domain models.

```mermaid
graph TB
    subgraph "Frontend_And_API_Layer"
        Router["api/routers/podcasts.py"]
        Service["PodcastService (api/podcast_service.py)"]
    end
    
    subgraph "Domain_Model_Layer"
        EProfile["EpisodeProfile (open_notebook/podcasts/models.py)"]
        SProfile["SpeakerProfile (open_notebook/podcasts/models.py)"]
        Episode["PodcastEpisode (open_notebook/podcasts/models.py)"]
    end
    
    subgraph "Job_Execution_Layer"
        Cmd["generate_podcast_command (commands/podcast_commands.py)"]
        Builder["build_episode_output_dir (commands/podcast_commands.py)"]
        Failure["explain_generation_failure (commands/podcast_commands.py)"]
    end
    
    subgraph "External_Integration"
        PC["podcast_creator library"]
    end

    Router -->|"calls"| Service
    Service -->|"submits job"| Cmd
    Cmd -->|"loads config"| EProfile
    Cmd -->|"resolves speakers"| SProfile
    Cmd -->|"creates storage"| Builder
    Cmd -->|"invokes engine"| PC
    PC -->|"returns assets"| Cmd
    Cmd -->|"records state"| Episode
    Cmd -->|"handles errors"| Failure
```
**Sources:** [api/routers/podcasts.py:124-185](), [commands/podcast_commands.py:27-165](), [open_notebook/podcasts/models.py:39-180]()

---

## Domain Models & Profiles Overview

Podcast generation relies on two primary configuration entities managed in SurrealDB:
- **`EpisodeProfile`**: Defines the "director" settings, including language models for outline generation (`outline_llm`) and transcript writing (`transcript_llm`), token limits (`max_tokens`), segment counts (`num_segments`), and default briefing instructions [open_notebook/podcasts/models.py:39-83]().
- **`SpeakerProfile`**: Defines the "cast" (1 to 4 speakers), storing each participant's name, `voice_id`, backstory, personality, and associated TTS voice model [open_notebook/podcasts/models.py:132-166]().

| Natural Language Concept | Code Entity | Core Responsibilities |
| :--- | :--- | :--- |
| **Episode Profile** | `EpisodeProfile` | Controls outline/transcript LLMs, segments, language, and briefing templates [open_notebook/podcasts/models.py:39-83]() |
| **Speaker Profile** | `SpeakerProfile` | Manages voice models, speaker personas, and per-speaker overrides [open_notebook/podcasts/models.py:132-166]() |
| **Podcast Episode** | `PodcastEpisode` | Tracks execution job status, storage paths, and audio streaming metadata [api/routers/podcasts.py:109-122]() |

For full details, see [Episode & Speaker Profiles](#7.1).

**Sources:** [open_notebook/podcasts/models.py:39-180](), [api/routers/podcasts.py:109-122]()

---

## Generation Pipeline Overview

The podcast generation workflow executes asynchronously inside the worker framework when `generate_podcast_command` is invoked [commands/podcast_commands.py:120-123]().

### Pipeline Execution Flow

The sequence below illustrates how content and profiles flow through model resolution, output directory construction, and the `podcast-creator` library integration.

```mermaid
sequenceDiagram
    participant Worker as "Background Worker"
    participant Cmd as "generate_podcast_command (commands/podcast_commands.py)"
    participant Profiles as "EpisodeProfile & SpeakerProfile (open_notebook/podcasts/models.py)"
    participant Builder as "build_episode_output_dir (commands/podcast_commands.py)"
    participant Engine as "podcast_creator library"

    Worker->>Cmd: "PodcastGenerationInput"
    Cmd->>Profiles: "get_by_name() / resolve()"
    Cmd->>Profiles: "_resolve_model_config()"
    Cmd->>Builder: "build_episode_output_dir()"
    Cmd->>Engine: "configure() & create_podcast()"
    Note over Engine: 1. Generate Outline (LLM)
    Note over Engine: 2. Generate Transcript (LLM)
    Note over Engine: 3. Synthesize Audio (TTS)
    Engine-->>Cmd: "PodcastGenerationOutput"
    Cmd->>Worker: "Save audio path & transcript"
```
**Sources:** [commands/podcast_commands.py:27-165](), [open_notebook/podcasts/models.py:11-36]()

Key aspects of the pipeline covered in detail on child pages include:
- **Audio Containment**: Storing audio paths relative to `PODCASTS_FOLDER` and enforcing strict path resolution via `resolve_contained_audio_path()` [tests/test_podcast_path.py:32-46](), [tests/test_podcast_audio_containment.py:5-10]().
- **Error Classification**: Translating raw model errors (e.g., mismatched speaker names or unsupported TTS voices) into actionable hints using `explain_generation_failure()` [commands/podcast_commands.py:46-96]().

For full details, see [Generation Pipeline](#7.2).

**Sources:** [commands/podcast_commands.py:27-165](), [tests/test_podcast_path.py:32-46](), [tests/test_podcast_audio_containment.py:5-10]()

---

## Podcast UI & Playback Overview

The frontend layer provides interactive dialogs for initiating generation, content selection trees, and status tracking cards:
- **`GeneratePodcastDialog`**: Manages source and note selection across notebooks, calculates estimated token sizes, and accepts additional instructions [docs/3-USER-GUIDE/creating-podcasts.md:53-65]().
- **`EpisodeCard`**: Renders episode states (processing, queued, completed, failed), integrated audio players, expandable outlines/transcripts, and retry actions [docs/3-USER-GUIDE/creating-podcasts.md:71-80]().

For full details, see [Podcast UI & Playback](#7.3).

**Sources:** [docs/3-USER-GUIDE/creating-podcasts.md:53-80](), [frontend/src/components/podcasts/EpisodeCard.test.tsx:1-137]()

---

