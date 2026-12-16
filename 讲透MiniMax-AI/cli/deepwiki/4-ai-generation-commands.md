<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 4 AI Generation Commands · fetched 2026-12-14 -->

# AI Generation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [SDK.md](SDK.md)
- [skill/SKILL.md](skill/SKILL.md)
- [src/commands/image/generate.ts](src/commands/image/generate.ts)
- [src/commands/music/generate.ts](src/commands/music/generate.ts)
- [src/commands/speech/synthesize.ts](src/commands/speech/synthesize.ts)
- [src/commands/video/generate.ts](src/commands/video/generate.ts)

</details>



This page provides a high-level overview of the generative AI capabilities within the MiniMax CLI (`mmx`). The CLI organizes these capabilities into specialized resource groups, each targeting a specific modality of the MiniMax platform.

The `CommandRegistry` maps these natural language resources to their respective implementation files [src/registry.ts:9-18](). Each command group supports a common set of global flags defined in `GLOBAL_OPTIONS` (like `--api-key` and `--region`) but features unique flags tailored to its specific media type [src/command.ts:44-57]().

### Command Mapping Architecture

The following diagram bridges the user-facing command space to the internal code structure and specific command implementations.

**Command to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        A["mmx text chat"]
        B["mmx image generate"]
        C["mmx video generate"]
        D["mmx speech synthesize"]
        E["mmx music generate"]
        F["mmx vision describe"]
        G["mmx search query"]
    end

    subgraph "Code Entity Space (src/commands/)"
        A1["text/chat.ts"]
        B1["image/generate.ts"]
        C1["video/generate.ts"]
        D1["speech/synthesize.ts"]
        E1["music/generate.ts"]
        F1["vision/describe.ts"]
        G1["search/query.ts"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    G --> G1
```
Sources: [src/registry.ts:9-18](), [skill/SKILL.md:46-230](), [README.md:65-132]()

---

### Text Chat
The `text chat` command is the primary interface for Large Language Model (LLM) interaction, defaulting to the `MiniMax-M2.7` model [skill/SKILL.md:49](). It constructs a `ChatRequest` using a messages API that supports multi-turn conversations and system prompts [skill/SKILL.md:57-59]().

*   **Key Features**: SSE streaming with `thinking` block handling, tool-calling support via `ChatTool` [skill/SKILL.md:65](), and automatic TTY detection for streaming [skill/SKILL.md:64]().
*   **For details, see [Text Chat](#4.1)**.

### Image Generation
The `image generate` command utilizes the `image-01` model to create visual content from text prompts [src/commands/image/generate.ts:18](). It supports parameters including aspect ratios, seeds, and subject references for character consistency [src/commands/image/generate.ts:23-30]().

*   **Key Features**: Character consistency via `subject_reference` [src/commands/image/generate.ts:106-129](), local file to Data URI conversion for reference images [src/commands/image/generate.ts:124](), and prompt optimization [src/commands/image/generate.ts:28]().
*   **For details, see [Image Generation](#4.2)**.

### Video Generation
The `video generate` command interfaces with the `MiniMax-Hailuo` model series [src/commands/video/generate.ts:17](). Video generation is an asynchronous process; the CLI submits a `VideoRequest` and can either return a task ID immediately (`--async`) or use a polling engine to wait for completion [src/commands/video/generate.ts:133-150]().

*   **Key Features**: Image-to-video (I2V) via `first_frame_image` [src/commands/video/generate.ts:91-93](), Start-End-Frame (SEF) interpolation [src/commands/video/generate.ts:96-105](), and automatic polling via `poll()` [src/commands/video/generate.ts:143-150]().
*   **For details, see [Video Generation](#4.3)**.

### Speech Synthesis
The `speech synthesize` command provides high-definition text-to-speech (TTS) capabilities using models like `speech-2.8-hd` [src/commands/speech/synthesize.ts:18](). It populates a `SpeechRequest` with detailed `voice_setting` and `audio_setting` objects [src/commands/speech/synthesize.ts:72-89]().

*   **Key Features**: Streaming raw audio to stdout [src/commands/speech/synthesize.ts:106-110](), subtitle generation and SRT file conversion [src/commands/speech/synthesize.ts:122-148](), and custom pronunciation dictionaries [src/commands/speech/synthesize.ts:94-99]().
*   **For details, see [Speech Synthesis](#4.4)**.

### Music Generation
The `music generate` command uses the `music-2.6` model to synthesize full musical tracks [src/commands/music/generate.ts:18](). It translates granular flags like genre, mood, and BPM into a structured prompt for the model [src/commands/music/generate.ts:105-112]().

*   **Key Features**: Instrumental mode (native or lyrics-workaround) [src/commands/music/generate.ts:26](), `lyrics-optimizer` for auto-generating song words [src/commands/music/generate.ts:25](), and reference-based cover generation via `mmx music cover` [README.md:113-116]().
*   **For details, see [Music Generation](#4.5)**.

### Vision and Search
The CLI includes specialized utility commands for multimodal understanding and real-time data retrieval.

*   **Vision**: The `vision describe` command allows the VLM (Vision-Language Model) to analyze images via local paths, URLs, or existing `file_id` references [README.md:121-124]().
*   **Search**: The `search query` command provides access to MiniMax-powered web search, supporting organic results and machine-readable JSON output [README.md:129-131]().
*   **For details, see [Vision and Search](#4.6)**.

---

### Request Lifecycle Overview

Generative commands follow a standardized internal lifecycle to transform CLI flags into API-ready payloads and handle the resulting data (files, streams, or task IDs).

**Internal Request Lifecycle**
```mermaid
graph TD
    subgraph "CLI Entry"
        Start["User Command"] --> Parse["parseFlags()"]
    end

    subgraph "Preparation"
        Parse --> Auth["resolveCredential()"]
        Auth --> Build["Construct Request Object (e.g., SpeechRequest)"]
        Build --> Encode["resolveImageInput() / localFileToDataUri()"]
    end

    subgraph "Execution"
        Encode --> HTTP["request() / requestJson()"]
        HTTP --> Stream["pipeAudioStream() / pipeChatStream()"]
        HTTP --> Polling["poll() (src/polling/poll.ts)"]
    end

    subgraph "Output"
        Stream --> Render["formatOutput()"]
        Polling --> Save["saveAudioOutput() / downloadFile()"]
    end
```
Sources: [src/commands/video/generate.ts:92-143](), [src/commands/speech/synthesize.ts:72-119](), [src/commands/image/generate.ts:124-156](), [skill/SKILL.md:32-41]()

---

