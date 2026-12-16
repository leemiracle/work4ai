<!-- source: DeepWiki mcp.deepwiki.com · repo Panniantong/Agent-Reach · page 4 Channels · fetched 2026-11-19 -->

# Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent_reach/channels/__init__.py](agent_reach/channels/__init__.py)
- [agent_reach/channels/xueqiu.py](agent_reach/channels/xueqiu.py)
- [tests/test_channel_contracts.py](tests/test_channel_contracts.py)
- [tests/test_channels.py](tests/test_channels.py)
- [tests/test_native_access_errors.py](tests/test_native_access_errors.py)
- [tests/test_xueqiu_channel.py](tests/test_xueqiu_channel.py)

</details>



This page provides a high-level overview of the channel system in Agent Reach: what a channel is, the default, optional, and experimental tier levels, the registry in `agent_reach/channels/__init__.py`, unified actions, and the complete list of supported platforms. For detailed implementations and per-channel mechanics, consult the child pages linked below.

---

## What Is a Channel?

A **channel** is a modular integration in `agent_reach/channels/` that wraps an external CLI tool, API, or browser automation routine to expose standardized, unified operations (`Action`s) to AI agents. Every channel inherits from the `Channel` abstract base class defined in `agent_reach/channels/base.py`.

Key responsibilities of a channel include:
- **URL Routing (`can_handle`)**: Determining whether a given target URL belongs to the platform [tests/test_channels.py:33-47]().
- **Ordered Backends**: Selecting between native APIs, CLI wrappers (e.g., `gh` or `bili-cli`), or public fallback mechanisms.
- **Metadata and Lifecycle**: Declaring required tools, prerequisites, session requirements, and handling setup or teardown hooks (`on_add`, `on_remove`) [agent_reach/channels/base.py]().

For deep technical details on the `Channel` ABC, `Action`/`Param` dataclasses, and contract tests, see [Channel Architecture](#4.1).

Sources: [agent_reach/channels/base.py:1-60](), [tests/test_channels.py:33-47]()

---

## Channel Registry and Levels

All available channels are registered in `agent_reach/channels/__init__.py` within the `ALL_CHANNELS` list [agent_reach/channels/__init__.py:24-39](). The order in this list dictates fallback routing priority when processing raw URLs via `agent-reach read <url>`.

Channels are categorized into three operational levels (`Channel.level`):
- **`default`**: Zero-config channels that work immediately out of the box using public APIs or standard tools (e.g., GitHub, V2EX, YouTube, Bilibili, Web).
- **`optional`**: Channels that require specific API keys, setup commands, or authenticated sessions (e.g., Xueqiu, Boss Zhipin, Xiaohongshu, Xiaoyuzhou, Reddit, LinkedIn).
- **`experimental`**: Channels subject to high platform anti-bot volatility or requiring browser session reuse (e.g., Twitter, Facebook, Instagram).

### URL Routing & Named Lookup

**Figure 1: Natural Language Space to Code Entity Space (URL Routing)**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        URL[""https://xueqiu.com/S/SH600519""]
    end

    subgraph "Code Entity Space (agent_reach/channels/__init__.py)"
        INIT["ALL_CHANNELS"]
        GH["GitHubChannel.can_handle(url)"]
        XQ["XueqiuChannel.can_handle(url)"]
        WEB["WebChannel.can_handle(url)"]
    end

    URL --> INIT
    INIT -->|"iterates"| GH
    GH -->|"returns False"| XQ
    XQ -->|"returns True"| MATCH["XueqiuChannel Selected"]
    GH -.->|"if false"| WEB
```
Sources: [agent_reach/channels/__init__.py:24-39](), [agent_reach/channels/xueqiu.py:60-67]()

**Figure 2: Named Channel Lookup for CLI Dispatches**

```mermaid
flowchart LR
    subgraph "CLI/Agent Request"
        REQ["agent-reach xueqiu quote SH600519"]
    end

    subgraph "agent_reach/channels/__init__.py"
        GC["get_channel('xueqiu')"]
        AC["ALL_CHANNELS"]
    end

    subgraph "agent_reach/channels/xueqiu.py"
        XQ["XueqiuChannel"]
    end

    REQ --> GC
    GC --> AC
    AC -->|"find ch.name == 'xueqiu'"| XQ
```
Sources: [agent_reach/channels/__init__.py:42-47](), [agent_reach/channels/xueqiu.py:1-22]()

---

## Complete Platform List

The following table summarizes all supported platforms, their corresponding Python classes, channel registry names, deployment levels, and primary backend engines:

| Platform | Channel Class | Channel Name | Level | Primary Backend(s) |
|----------|--------------|--------------|-------|-----------------|
| 📦 GitHub | `GitHubChannel` | `github` | default | `gh` CLI, GitHub Public API [tests/test_native_access_errors.py:13-22]() |
| 🟢 V2EX | `V2EXChannel` | `v2ex` | default | Public JSON API [tests/test_channels.py:50-57]() |
| 📺 YouTube | `YouTubeChannel` | `youtube` | default | `yt-dlp` |
| 📺 Bilibili | `BilibiliChannel` | `bilibili` | default | `bili-cli`, Public Search API |
| 🌐 Web | `WebChannel` | `web` | default | Public Web Reader / Jina Reader |
| 📕 Xiaohongshu | `XiaoHongShuChannel` | `xiaohongshu` | optional | Browser Session, MCP / OpenCLI |
| 📈 Xueqiu | `XueqiuChannel` | `xueqiu` | optional | Tencent Quote APIs, Xueqiu JSON APIs [agent_reach/channels/xueqiu.py:1-120]() |
| 💼 Boss Zhipin | `BossChannel` | `boss` | optional | `backends/boss_native.py`, CDP wt2 Cookie |
| 🎙️ Xiaoyuzhou | `XiaoyuzhouChannel` | `xiaoyuzhou` | optional | Podcast RSS, Groq/OpenAI Whisper |
| 💼 LinkedIn | `LinkedInChannel` | `linkedin` | optional | Browser Session, Public Fallback |
| 📖 Reddit | `RedditChannel` | `reddit` | optional | Proxy APIs, Recursive Comment Extraction |
| 🐦 Twitter/X | `TwitterChannel` | `twitter` | experimental | Login-based Read/Search/Timeline |
| 👥 Facebook | `FacebookChannel` | `facebook` | experimental | `_opencli_site.py`, OpenCLI Browser Session [tests/test_channels.py:32-40]() |
| 📸 Instagram | `InstagramChannel` | `instagram` | experimental | `_opencli_site.py`, OpenCLI Browser Session [tests/test_channels.py:41-47]() |

Sources: [agent_reach/channels/__init__.py:24-39](), [agent_reach/channels/base.py:1-60]()

---

## Detailed Channel Documentation

For comprehensive technical specifications, refer to the child pages:
- [Channel Architecture](#4.1) — Base ABC, Action/Param dataclasses, ordered backends, and test harnesses.
- [Web, GitHub, and V2EX Channels](#4.2) — Zero-config default channels and catch-all URL handling.
- [YouTube and Bilibili Channels](#4.3) — Video metadata, subtitle extraction, proxy handling, and transcription hand-off.
- [Xiaohongshu Channel](#4.4) — Search, read, comment extraction, and `xsec_token` handling.
- [Twitter, Reddit, and LinkedIn Channels](#4.5) — Experimental timelines, proxy requirements, and recursive comments.
- [Facebook and Instagram Channels](#4.6) — OpenCLI browser-session channels and anti-bot volatility.
- [Xueqiu and Boss Zhipin Channels](#4.7) — Financial quote endpoints, cookie jars, and CDP login verification.
- [Xiaoyuzhou Channel and Transcription](#4.8) — Podcast episodes, `ffmpeg` requirements, and Groq/OpenAI transcription pipelines.

---

