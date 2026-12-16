<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 6 Configuration & Rules · fetched 2026-11-12 -->

# Configuration & Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/cli-integration.test.ts
- packages/cli/src/__tests__/doctor.test.ts
- packages/cli/src/commands/config.ts
- packages/cli/src/commands/doctor.ts
- packages/core/src/__tests__/config-loader.test.ts
- packages/core/src/__tests__/provider.test.ts
- packages/core/src/__tests__/service-resolver.test.ts
- packages/core/src/llm/provider.ts
- packages/core/src/llm/service-presets.ts
- packages/core/src/llm/service-resolver.ts
- packages/core/src/models/project.ts
- packages/core/src/utils/config-loader.ts

</details>



This page provides a high-level overview of the InkOS configuration and rule systems. InkOS uses a multi-layered approach to manage everything from LLM API credentials to fine-grained narrative constraints, ensuring that agents produce consistent, genre-appropriate, and high-quality content.

For detailed information about specific subsystems, see the following child pages:
- **[Configuration System](#6.1)** — Detailed mechanics of `inkos.json`, `.env` files, and the `loadProjectConfig` resolution lifecycle.
- **[Genre Profiles](#6.2)** — Documentation of the 15 built-in genres, audit dimensions, and customization of genre-specific logic.
- **[Universal Writing Rules](#6.3)** — The "Iron Laws" of de-AI-ification, character craft, and narrative technique applied to all books.
- **[Book Rules & Story Bible](#6.4)** — Managing `book_rules.md`, `story_bible.md`, and the `RuleStack` priority layers (L1-L4).

---

## Configuration Architecture

InkOS configuration is resolved through a cascading system that merges global defaults, project settings, and runtime environment variables. The system distinguishes between project metadata (stored in `inkos.json`) and sensitive credentials (stored in `.env` or `secrets.json`).

### Configuration Precedence and Resolution
The `loadProjectConfig` function in `@actalk/inkos-core` implements the resolution logic [packages/core/src/utils/config-loader.ts:12-29](). It follows a strict hierarchy of layers [packages/core/src/utils/config-loader.ts:20-27]():

1.  **Environment Variables (`INKOS_LLM_*`)**: Highest priority for runtime overrides [packages/core/src/__tests__/config-loader.test.ts:7-19]().
2.  **Project `.env`**: Overrides global settings for a specific project [packages/cli/src/__tests__/cli-integration.test.ts:108-111]().
3.  **Global `.env` (`~/.inkos/.env`)**: System-wide defaults for API keys and providers [packages/cli/src/commands/config.ts:91-125]().
4.  **`inkos.json`**: Project-level structure and non-sensitive defaults [packages/core/src/models/project.ts:127-176]().

### LLM Service and Secret Management
InkOS supports a "Service" abstraction where users can define multiple LLM endpoints. The system handles standard presets like `openai`, `anthropic`, `deepseek`, and `minimax` [packages/core/src/llm/service-presets.ts:19-51](). API keys are resolved via `getServiceApiKey`, which checks both `.inkos/secrets.json` and environment variables [packages/core/src/llm/service-resolver.ts:63-68]().

**Configuration Data Flow**

```mermaid
graph TD
    subgraph "Storage Layer"
        GlobalEnv["~/.inkos/.env"]
        ProjectEnv["<project>/.env"]
        InkosJSON["inkos.json"]
        Secrets["secrets.json"]
    end

    subgraph "Code Entity Space"
        Loader["loadProjectConfig()<br/>config-loader.ts"]
        Resolve["resolveEffectiveLLMConfig()<br/>effective-llm-config.ts"]
        EnvLayers["loadLLMEnvLayers()<br/>llm-env.ts"]
        Resolver["resolveServiceModel()<br/>service-resolver.ts"]
    end

    GlobalEnv --> EnvLayers
    ProjectEnv --> EnvLayers
    EnvLayers --> Resolve
    InkosJSON --> Resolve
    Secrets --> Resolver
    
    Resolve --> Loader
    Loader -->|returns| ProjectConfig["ProjectConfig Object"]
    Resolver -->|returns| ResolvedModel["ResolvedModel Interface"]
```
Sources: [packages/core/src/utils/config-loader.ts:12-29](), [packages/core/src/llm/service-resolver.ts:28-91](), [packages/core/src/__tests__/config-loader.test.ts:103-118]()

---

## The Rule System (RuleStack)

InkOS enforces narrative quality through a multi-layer **RuleStack**. This stack is compiled and injected into the pipeline to guide generation and auditing.

### The Four Layers
1.  **L1: Universal Rules**: Hardcoded narrative principles and de-AI-ification laws applied to all books regardless of genre.
2.  **L2: Genre Rules**: Rules defined in genre profiles including fatigue words and specific narrative iron laws.
3.  **L3: Book Rules**: Custom constraints in `book_rules.md` such as protagonist locks and custom prohibitions.
4.  **L4: Style Fingerprint**: Statistical targets derived from style analysis to mimic specific authorial voices.

### Rule Application in Code
The `LLMClient` handles technical constraints like `thinkingBudget` for models that support reasoning [packages/core/src/llm/provider.ts:194-201](). Specific writing rules are enforced by the `WriterAgent` and `AuditorAgent`. The system also supports `inputGovernanceMode` (v2) to manage how context and rules are fed into the agents [packages/core/src/models/project.ts:142-142]().

**Rule to Agent Association**

```mermaid
graph LR
    subgraph "Rule Space"
        UR["Universal Rules"]
        GP["GenreProfile"]
        BR["BookRules<br/>(book_rules.md)"]
        LLMC["LLMConfig<br/>(temperature, thinkingBudget)"]
    end

    subgraph "Agent Space"
        Planner["PlannerAgent"]
        Writer["WriterAgent"]
        Auditor["AuditorAgent"]
        Client["LLMClient<br/>provider.ts"]
    end

    GP --> Planner
    GP --> Auditor
    GP --> Writer
    
    BR --> Writer
    BR --> Auditor

    LLMC --> Client
    Client --> Writer
```
Sources: [packages/core/src/llm/provider.ts:146-203](), [packages/core/src/models/project.ts:21-38](), [packages/cli/src/commands/config.ts:25-35]()

---

## Diagnostic and Repair Tools

InkOS provides a `doctor` command to verify the integrity of the configuration and environment [packages/cli/src/commands/doctor.ts:94-96]().

### Key Health Checks
- **Node Runtime**: Ensures Node.js version is >= 20 and checks for SQLite memory support (Node 22+) [packages/cli/src/commands/doctor.ts:112-123]().
- **Configuration Integrity**: Validates `inkos.json`, `.env`, and global config existence [packages/cli/src/commands/doctor.ts:129-157]().
- **LLM Connectivity**: Probes API endpoints with various formats (`chat` vs `responses`) and streaming options to find a working combination [packages/cli/src/commands/doctor.ts:15-37]().
- **Model Discovery**: Attempts to list available models from the provider's `/models` endpoint to suggest candidates for the `inkos.json` configuration [packages/cli/src/commands/doctor.ts:75-92]().

Sources: [packages/cli/src/commands/doctor.ts:94-192](), [packages/cli/src/__tests__/doctor.test.ts:4-16]()

---

