<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 2 CLI Reference · fetched 2026-11-13 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/modlens/references/cli.md](skills/modlens/references/cli.md)
- [src/config.ts](src/config.ts)
- [src/main.ts](src/main.ts)

</details>



The `modlens` CLI is a structured vision tool designed for text-only LLM agents. It converts images (local paths or remote URLs) into a standardized JSON evidence format, allowing agents to "see" UI layouts, OCR text, and visual semantics.

The CLI follows a layered configuration model where flags override environment variables, which in turn override the `~/.modlens/config.json` file [src/config.ts:6-6]().

## Command Overview

The CLI is built using the `commander` library [src/main.ts:20-20]() and exposes four primary command groups.

### Primary Commands

| Command | Purpose | Detail Link |
| :--- | :--- | :--- |
| `analyze` | The default command. Takes an image and returns structured JSON. | [analyze Command](#2.1) |
| `recover-paste` | Extracts images from AI agent harness internal transcripts (Claude Code, Pi, OpenCode). | [recover-paste Command](#2.2) |
| `doctor` | Diagnoses environment readiness, provider availability, and routing logic. | [doctor & config Commands](#2.3) |
| `config` | Manages local provider settings, API keys, and defaults. | [doctor & config Commands](#2.3) |

### System Relationship Diagram

The following diagram illustrates how the CLI commands interact with the core logic and external entities.

"CLI Command to Code Entity Mapping"
```mermaid
graph TD
    User["User/Agent"] -- "modlens analyze" --> Main["src/main.ts"]
    User -- "modlens recover-paste" --> Main
    
    subgraph "Core Orchestration"
        Main -- "calls" --> AnalyzeImage["analyzer.ts:analyzeImage()"]
        Main -- "calls" --> RecoverPaste["recoverPaste/index.ts:recoverPastedImages()"]
        Main -- "calls" --> Doctor["doctor.ts:buildDoctorReport()"]
    end

    subgraph "External Providers"
        AnalyzeImage --> Ag["antigravity-cli"]
        AnalyzeImage --> API["Inline APIs (Gemini, OpenAI, Anthropic)"]
    end

    subgraph "Harness Transcripts"
        RecoverPaste --> CC["Claude Code (~/.claude/transcripts/)"]
        RecoverPaste --> OC["OpenCode (SQLite DB)"]
        RecoverPaste --> PI["Pi Agent (JSONL)"]
    end
```
Sources: [src/main.ts:28-110](), [src/analyzer.ts:8-8](), [src/recoverPaste/index.ts:18-18](), [src/doctor.ts:16-16]()

---

## Command Groups

### analyze Command (Default)
The `analyze` command is the core of ModLens. It handles image ingestion, provider failover, and schema validation. It supports local file paths and `https://` URLs [src/main.ts:30-30](). By default, it uses the `antigravity-cli` provider unless configured otherwise [src/config.ts:56-58]().

For detailed flag definitions and output schema, see **[analyze Command (#2.1)]()**.

### recover-paste Command
Because many AI agent harnesses (like Claude Code) store pasted images in internal transcripts rather than writing them to disk, `modlens recover-paste` provides a mechanism to "extract" these images for analysis [src/main.ts:73-76](). It automatically detects the active harness by walking the process ancestry tree [src/main.ts:86-87]().

For harness-specific recovery details, see **[recover-paste Command (#2.2)]()**.

### doctor & config Commands
The `doctor` command provides a "dry-run" diagnostic. It reports which providers are available on the `PATH`, verifies API keys, and explains the failover chain without spending any token quota or hitting the network [src/main.ts:113-116](). The `config` command provides subcommands (`init`, `set`, `show`) to manage the `~/.modlens/config.json` file [src/main.ts:139-141]().

For configuration precedence and diagnostic fields, see **[doctor & config Commands (#2.3)]()**.

---

## Global Runtime Behavior

### Provider Selection Logic
ModLens uses a failover chain. If the preferred provider fails (timeout, auth error, or schema violation), the CLI automatically attempts the next available provider in the chain [CHANGELOG.md:5-5]().

"Provider Selection Flow"
```mermaid
flowchart TD
    Start["CLI Start"] --> FlagCheck{"-p provider flag?"}
    FlagCheck -- "Yes" --> Pin["Pin to specific provider"]
    FlagCheck -- "No" --> ConfigCheck{"config.provider set?"}
    
    ConfigCheck -- "Yes" --> Preference["Move preferred to front of chain"]
    ConfigCheck -- "No" --> Default["Use default chain (agy first)"]
    
    Pin --> Exec["Execute Provider"]
    Preference --> Chain["Execute Chain (Failover enabled)"]
    Default --> Chain
    
    Chain -- "Success" --> Output["Return JSON"]
    Chain -- "Error" --> Next["Try Next Provider"]
    Next -- "None Left" --> FinalError["Exit 1"]
```
Sources: [src/config.ts:56-58](), [CHANGELOG.md:5-6](), [src/main.ts:38-70]()

### Exit Codes
*   `0`: Success. Structured JSON emitted to `stdout`.
*   `1`: General failure (image not found, all providers failed, invalid flags) [src/main.ts:68-68]().
*   `78`: (Launcher only) Configuration error or no compatible runtime found [CHANGELOG.md:25-25]().

Sources: [src/main.ts:1-212](), [src/config.ts:1-185](), [CHANGELOG.md:1-30](), [skills/modlens/references/cli.md:1-78]()

---

