<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 6 Features · fetched 2026-11-19 -->

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/package.json](npm/package.json)

</details>



This page provides an overview of cc-connect's advanced capabilities. It covers the system's support for voice processing, real-time streaming, and security controls designed for production-grade AI agent deployments.

For detailed information on specific features:
- Voice processing (STT/TTS): See [Voice Processing (STT/TTS)](#6.1)
- Real-time message streaming: See [Streaming Preview](#6.2)
- Rate limiting and security: See [Rate Limiting and Security](#6.3)

---

## Voice Processing (STT/TTS)

cc-connect supports bidirectional voice communication, enabling users to interact with coding agents via voice messages. The system handles the conversion between platform-specific audio formats and AI-compatible transcripts.

### Speech-to-Text (STT)
The system supports multiple STT providers through the `SpeechToText` interface.
- **OpenAI Whisper**: Standard integration for high-accuracy transcription.
- **Groq**: High-speed Whisper implementation for low-latency turns.
- **Qwen ASR**: Optimized for Chinese language processing.

### Text-to-Speech (TTS)
Agents can emit audio responses using the `TextToSpeech` interface. Recent updates also allow agents to explicitly trigger TTS output during a session [changelogs/v1.3.3-beta.5.md:14]().
- **OpenAI TTS**: High-fidelity voices (Alloy, Echo, etc.).
- **MiniMax TTS**: Low-latency streaming audio generation [changelogs/v1.3.3.md:5-6]().
- **Qwen TTS**: Native support for Alibaba's speech synthesis models.

### Native Media Support
Beyond transcription, platforms like Feishu now support native audio and video media attachments, allowing agents to process or send media files directly [changelogs/v1.3.3.md:103]().

**Voice and Media Pipeline:**

```mermaid
graph LR
    subgraph "Platform Layer"
        VoiceIn["Voice Message / Media"]
        AudioOut["Platform.SendAudio()"]
    end

    subgraph "Core Processing"
        FFmpeg["ffmpeg Conversion"]
        STT["core.SpeechToText"]
        TTS["core.TextToSpeech"]
    end

    subgraph "Agent Entity"
        Agent["core.AgentSession"]
    end

    VoiceIn --> FFmpeg
    FFmpeg --> STT
    STT --> Agent
    Agent --> TTS
    TTS --> FFmpeg
    FFmpeg --> AudioOut
```

Sources: [changelogs/v1.3.3.md:20-25](), [changelogs/v1.3.3-beta.5.md:14-33]()

---

## Streaming Preview

Streaming preview provides a real-time "typing" experience, updating the message in the IM client as the agent generates code or explanations. This is critical for long-running turns typical of coding agents.

### Behavior and Optimization
- **Throttling**: To avoid platform rate limits, updates are batched and throttled based on configurable intervals and character deltas.
- **Progress Styles**: Supports different visualization modes. Platforms like Telegram and Discord now default to a `compact` style for cleaner streaming [changelogs/v1.3.3.md:48-50]().
- **Graceful Degradation**: If a platform does not support message editing (e.g., some webhook-only platforms), the system falls back to a single final response.

### Turn Hardening
To prevent sessions from hanging during long operations (like running a large test suite), cc-connect implements `max_turn_time_mins`. This provides a wall-clock cap with a two-phase shutdown: a soft grace period followed by a force-kill and auto-resume on the next user message [changelogs/v1.3.3.md:123-124]().

For details, see [Streaming Preview](#6.2).

Sources: [changelogs/v1.3.3.md:26-28](), [changelogs/v1.3.3.md:48-50]()

---

## Rate Limiting and Security

cc-connect includes multi-layered security to protect the local environment and manage access to the AI agent.

### Access Control and Permissions
- **Allowlists**: Access is restricted via `allow_from` and `admin_from` settings in the configuration [docs/usage.md:100]().
- **Permission Modes**: Agents support runtime mode switching (e.g., `default`, `yolo`, `plan`) via the `/mode` command [docs/usage.md:73-120]().
- **@Mention Tolerance**: Security keywords and slash commands (like `/permit`) are now @mention-tolerant, ensuring they work even when the bot is tagged in a group chat [changelogs/v1.3.3.md:61-64]().

### Content Safety and Integrity
- **Banned Words**: The engine can filter outbound content based on forbidden patterns.
- **Deduplication**: A message cache prevents the engine from processing the same event multiple times due to platform retries.
- **Sanitization**: Outbound Markdown is sanitized and converted to platform-specific safe HTML to prevent rendering issues or injection [changelogs/v1.3.3-beta.5.md:66]().

**Inbound Request Security Bridge:**

```mermaid
graph TD
    subgraph "Inbound Security (core/engine.go)"
        Cache["messageCache (Deduplication)"]
        ACL["Access Control (allow_from)"]
        Mention["Mention Resolution"]
    end

    subgraph "Agent Processing"
        Perms["Permission Mode Check"]
        Agent["Agent Process (exec)"]
    end

    subgraph "Outbound Security"
        Sanitize["Markdown Sanitization"]
        Limit["Rate Limiting / Throttling"]
    end

    PlatformIn --> Cache
    Cache --> ACL
    ACL --> Mention
    Mention --> Perms
    Perms --> Agent
    Agent --> Sanitize
    Sanitize --> Limit
    Limit --> PlatformOut
```

For details, see [Rate Limiting and Security](#6.3).

Sources: [changelogs/v1.3.3.md:29-31](), [docs/usage.md:73-120](), [changelogs/v1.3.3-beta.5.md:38-41]()

---

