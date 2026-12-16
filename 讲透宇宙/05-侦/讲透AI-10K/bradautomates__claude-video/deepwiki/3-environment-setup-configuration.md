<!-- source: DeepWiki mcp.deepwiki.com · repo bradautomates/claude-video · page 3 Environment Setup & Configuration · fetched 2026-11-19 -->

# Environment Setup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [hooks/hooks.json](hooks/hooks.json)
- [skills/watch/scripts/config.py](skills/watch/scripts/config.py)
- [skills/watch/scripts/setup.py](skills/watch/scripts/setup.py)

</details>



The `claude-video` (/watch) system relies on a robust preflight and configuration subsystem designed to ensure that all binary dependencies and API credentials are in place before video processing begins. This subsystem is built on three core principles: silent success to minimize LLM noise, idempotency for safe re-runs, and secure-by-default file permissions for sensitive API keys [skills/watch/scripts/setup.py:9-18]().

The configuration is primarily managed through a central environment file located at `~/.config/watch/.env` [skills/watch/scripts/config.py:9-10](). This file stores API keys, detail preferences, and the `SETUP_COMPLETE` flag, which distinguishes between a fresh installation and a configured environment [skills/watch/scripts/setup.py:124-127]().

## Configuration Architecture

The setup ecosystem bridges the gap between the user's local shell environment and the Claude-facing tools. It consists of a Python-based installer/checker and a shell-based session hook.

### Setup Entity Mapping
The following diagram illustrates how natural language configuration concepts map to specific code entities and file paths.

**Configuration Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Preflight Check'"]
        B["'API Key Storage'"]
        C["'Installation Wizard'"]
        D["'Session Greeting'"]
    end

    subgraph "Code Entity Space"
        A1["scripts/setup.py --check"]
        B1["~/.config/watch/.env"]
        C1["scripts/setup.py (no flags)"]
        D1["hooks/scripts/check-setup.sh"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"reads"| B1
    C1 -->|"writes"| B1
    D1 -->|"validates"| B1
```
Sources: [skills/watch/scripts/setup.py:4-15](), [hooks/hooks.json:1-16]()

## Core Components

### Preflight System: `setup.py`
The `skills/watch/scripts/setup.py` script is the primary engine for environment management. It operates in several modes to support both human users and automated LLM interactions:
- **Check Mode (`--check`)**: Returns a specific exit code (0 for ready, 2-4 for specific failures) without stdout noise [skills/watch/scripts/setup.py:5]().
- **JSON Mode (`--json`)**: Emits a machine-readable state machine snapshot for the LLM to parse [skills/watch/scripts/setup.py:6]().
- **Installer Mode**: Interactively installs `ffmpeg`, `ffprobe`, and `yt-dlp` using platform-specific managers like Homebrew (macOS) or providing hints for Linux/Windows [skills/watch/scripts/setup.py:180-216]().

For a deep dive into the state machine and installer logic, see [Preflight System: setup.py](#3.1).

### Session-Start Hook
The system integrates with the Claude Code lifecycle via a `SessionStart` hook defined in `hooks/hooks.json` [hooks/hooks.json:3-15](). This hook triggers a lightweight bash script, `hooks/scripts/check-setup.sh`, every time a new session begins [hooks/hooks.json:9]().

Its purpose is to provide a non-intrusive status update. If the environment is fully configured, it remains silent. If dependencies are missing or permissions are insecure (e.g., `.env` is world-readable), it emits a warning and a corrective action hint.

For details on the hook implementation and binary checks, see [Session-Start Hook](#3.2).

## Dependency & Key Management

The system requires three external binaries and optionally one of two API keys for transcription fallback. Configuration is parsed by `scripts/config.py`, which handles `.env` reading and default detail levels [skills/watch/scripts/config.py:17-45]().

| Category | Requirement | Source / Provider |
| :--- | :--- | :--- |
| **Binaries** | `ffmpeg`, `ffprobe` | Media processing [skills/watch/scripts/setup.py:35]() |
| **Binaries** | `yt-dlp` | Video/Metadata download [skills/watch/scripts/setup.py:35]() |
| **API Keys** | `GROQ_API_KEY` | Preferred Whisper v3 provider [skills/watch/scripts/setup.py:52]() |
| **API Keys** | `OPENAI_API_KEY` | Fallback Whisper provider [skills/watch/scripts/setup.py:53]() |

### State Transition Logic
The system uses a `_status()` internal logic to determine the environment's readiness, which informs both the CLI exit codes and the UI hints.

**Preflight State Machine**
```mermaid
stateDiagram-v2
    [*] --> check_binaries
    check_binaries --> check_keys : binaries_found
    check_binaries --> needs_install : binaries_missing
    
    check_keys --> ready : key_found
    check_keys --> needs_key : key_missing
    
    needs_install --> needs_install_and_key : key_missing
    needs_install --> needs_install : key_found
    
    ready --> [*]
    needs_install_and_key --> [*]
```
Sources: [skills/watch/scripts/setup.py:116-127](), [skills/watch/scripts/setup.py:66-68]()

## File Security
The Python setup script performs security audits on the configuration directory. If `~/.config/watch/.env` is found to have permissions other than `600` (owner read/write only), a warning is issued to `stderr` to prevent accidental exposure of API keys [skills/watch/scripts/setup.py:73-89](). The installer automatically attempts to set these restrictive permissions during scaffolding [skills/watch/scripts/setup.py:135-139]().

Sources: [skills/watch/scripts/setup.py:73-89](), [skills/watch/scripts/setup.py:135-139](), [skills/watch/scripts/config.py:9-10]()

---

