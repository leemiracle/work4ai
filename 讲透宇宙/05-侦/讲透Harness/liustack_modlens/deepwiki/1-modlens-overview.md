<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 1 ModLens Overview · fetched 2026-11-13 -->

# ModLens Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/demo-codex-app.png](assets/demo-codex-app.png)
- [package.json](package.json)

</details>



ModLens is a plug-in vision engine designed to provide visual capabilities to text-only Large Language Models (LLMs), such as DeepSeek-V4-Flash [README.md:24-24](). It allows AI agents to process images and screenshots directly from chat interfaces without requiring the user to save files manually [README.md:24-24]().

ModLens operates on a "skill" architecture, where a lightweight interface definition allows AI harnesses (like Claude Code or Codex) to trigger a specialized CLI that orchestrates image analysis through various vision providers [README.md:30-30](), [README.md:49-51]().

## Key Subsystems

The ModLens architecture is divided into four major functional areas:

### 1. Skill & Harness Integration
ModLens acts as a "skill" that bridges the gap between the AI agent's environment (the **Harness**) and the vision logic. It supports automatic recovery of images pasted into chat sessions for supported harnesses [README.md:69-71]().
*   **Supported Harnesses:** Claude Code, Codex, Pi, and OpenCode [README.md:30-30]().
*   **Launcher:** Uses `run.sh` (macOS/Linux) or `run.ps1` (Windows) to resolve the correct runtime environment [CHANGELOG.md:25-25]().
*   **Interface:** Defined in `SKILL.md` for agent discovery and execution [CHANGELOG.md:26-26]().

### 2. Image Ingestion & Security
Before analysis, ModLens processes inputs (local paths or remote URLs) with strict security boundaries.
*   **SSRF Protection:** Remote URLs undergo DNS pinning and private IP rejection to prevent Server-Side Request Forgery [CHANGELOG.md:17-17]().
*   **Workdir Isolation:** Every run occurs in a temporary, isolated directory with `0600` permissions to protect user data [CHANGELOG.md:16-16]().
*   **Validation:** Includes magic-byte sniffing to verify image integrity and a 25 MB size cap [CHANGELOG.md:5-5]().

### 3. Analysis Pipeline & Providers
The core logic resides in a provider-agnostic pipeline that attempts to extract "evidence" rather than just "impressions" [README.md:29-29]().
*   **Failover Chain:** ModLens automatically tries multiple providers in sequence (e.g., `antigravity-cli` → `gemini-api` → `openai`) until a valid result is produced [CHANGELOG.md:5-5]().
*   **Providers:** Includes local wrappers like `antigravity-cli` and direct API integrations for Gemini, OpenAI, and Anthropic [CHANGELOG.md:5-5]().

### 4. Output Contract
Results are returned in a structured JSON format defined by the `VISION_RESULT_SCHEMA` [CHANGELOG.md:18-18](). This schema includes:
*   **Transcription:** Full OCR text.
*   **Layout:** Reading-order regions.
*   **Semantics:** Identified entities and visual relationships.

## System Architecture

The following diagram illustrates how natural language requests from a user are translated into code-level executions within the ModLens ecosystem.

### Bridging Natural Language to Code Entities

```mermaid
graph TD
    User["User pastes image in Chat"] --> Harness["AI Harness (e.g., Claude Code)"]
    Harness --> SkillMD["SKILL.md (Interface Definition)"]
    SkillMD --> Launcher["run.sh / run.ps1 (Launcher)"]
    
    subgraph "Code Entity Space: Orchestration"
        Launcher --> CLI["modlens analyze (Commander CLI)"]
        CLI --> Pipeline["analyzeImage (Orchestrator)"]
    end

    subgraph "Code Entity Space: Providers"
        Pipeline --> Chain["Provider Chain (Failover Logic)"]
        Chain --> AGY["antigravity-cli (agy)"]
        Chain --> Gemini["gemini-api"]
        Chain --> OpenAI["openai-compat"]
    end

    subgraph "Code Entity Space: Data Handling"
        Pipeline --> Ingest["fetchRemoteImageBase64 / readLocalImageBase64"]
        Ingest --> Security["SSRF Guards / undici Agent"]
        Pipeline --> Schema["VISION_RESULT_SCHEMA (Validation)"]
    end
```
**Sources:** [package.json:6-8](), [package.json:57-58](), [CHANGELOG.md:5-5](), [CHANGELOG.md:17-18](), [CHANGELOG.md:25-26]()

### Data Flow: From Paste to Analysis

```mermaid
graph LR
    subgraph "Input Resolution"
        Paste["Pasted Image Buffer"] --> Recov["recover-paste Command"]
        Recov --> Adapter["Harness Adapter (e.g., node:sqlite for OpenCode)"]
    end

    subgraph "Processing"
        Adapter --> TempDir["Isolated Workdir (mkdtemp)"]
        TempDir --> Provider["VisionProvider Interface"]
    end

    subgraph "Output"
        Provider --> JSON["JSON Envelope (meta + data)"]
        JSON --> Agent["DeepSeek / Text-only LLM"]
    end
```
**Sources:** [README.md:69-71](), [CHANGELOG.md:16-16](), [CHANGELOG.md:19-19](), [CHANGELOG.md:5-5]()

## Detailed Documentation Sections

For more specific information, please refer to the following child pages:

*   **[Getting Started & Installation](#1.1)**: How to set up a vision engine (like a free Gemini key) and install the skill into your preferred agent harness.
*   **[Core Concepts & Design Philosophy](#1.2)**: Understanding the "Evidence vs. Impression" approach and the provider-agnostic architecture.

---
**Sources:**
- `README.md`: [1-121]()
- `CHANGELOG.md`: [1-30]()
- `package.json`: [1-68]()

---

