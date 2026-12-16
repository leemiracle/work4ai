<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/drama-skills · page 3 Media Production & Delivery · fetched 2026-11-12 -->

# Media Production & Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/short-drama-produce/SKILL.md
- skills/short-drama-produce/references/adapter-contract.md
- skills/short-drama-produce/references/providers/seedance.md
- skills/short-drama-produce/scripts/fixture_adapter.py
- skills/short-drama-produce/scripts/production_tool.py
- skills/short-drama-produce/scripts/selftest.py
- skills/short-drama/scripts/creator_markdown_check.py
- tests/test_confirmed_production.py
- tests/test_creator_first_golden.py

</details>



This section provides an overview of the production execution layer. It details how the system transitions from confirmed creator documents to physical media assets (images, videos, audio) using external AI providers. The architecture emphasizes a "fail-closed" safety model where every paid generation must pass through explicit creator confirmation gates and isolated adapter boundaries.

### Production Workflow & Safety Gates

The production layer is governed by a strict four-step state machine to prevent unintended costs or generation errors [skills/short-drama-produce/SKILL.md:30-40](). This process ensures that what the creator sees in the Markdown documents is exactly what is sent to the AI providers.

1.  **Prepare**: The system extracts prompts and reference bindings from the canonical Markdown files and generates a job preview [skills/short-drama-produce/SKILL.md:32-35]().
2.  **Confirm**: The creator must provide a specific confirmation token derived from the job's unique fingerprint [skills/short-drama-produce/scripts/production_tool.py:68-69]().
3.  **Run**: The execution consumes the confirmation and invokes the external adapter [skills/short-drama-produce/SKILL.md:38-39]().
4.  **Audit**: The system verifies the output files against the requested targets and updates the project's internal ledger [skills/short-drama-produce/SKILL.md:70-72]().

#### Natural Language to Job Entity Mapping
The following diagram illustrates how natural language declarations in Creator Documents are transformed into structured code entities for the production engine.

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["## MOTION-EP001-001"] -- "Section ID" --> B["视频提示词.md"]
        C["- 输入参考图: REF-HERO"] -- "Reference Syntax" --> B
        D["> The woman turns..."] -- "Blockquote Prompt" --> B
    end

    subgraph "Code Entity Space (production_tool.py)"
        E["Job Object"]
        E --> F["job_id: 'EP001-MOTION001'"]
        E --> G["source_entry: 'MOTION-EP001-001'"]
        E --> H["reference_bindings: [Slot, Order, Path]"]
        E --> I["prompt: 'The woman turns...'"]
    end

    B -- "prepare_job()" --> E
    H -- "Validation" --> C
    I -- "Equality Check" --> D
```
**Sources:** [skills/short-drama-produce/scripts/production_tool.py:120-128](), [skills/short-drama/scripts/creator_markdown_check.py:30-37](), [skills/short-drama-produce/references/adapter-contract.md:3-30]()

### The Production Tool & Job Lifecycle
The `production_tool.py` script serves as the central orchestrator. It manages job fingerprinting, ensuring that if a prompt or reference image changes, the previous confirmation is immediately invalidated [skills/short-drama-produce/SKILL.md:41-42](). It handles atomic output ingestion, moving generated files from temporary staging areas into the project's `制作成果/` (production) directory [skills/short-drama-produce/scripts/production_tool.py:94-96]().

For details, see [Production Tool & Job Lifecycle](#3.1).

### Provider Adapters
The system communicates with external AI services (like Seedance, MiniMax, or GPT) through an adapter layer. These adapters are the **exclusive** outbound network gateway for the repository [skills/short-drama-produce/SKILL.md:89-93](). To maintain security, credentials never enter the project files; they are managed via environment variables or external configuration files [skills/short-drama-produce/references/adapter-contract.md:83-85]().

#### Adapter Execution Flow
This diagram shows how `production_tool.py` interacts with the adapter scripts to bridge the local project environment with external AI services.

```mermaid
sequenceDiagram
    participant P as production_tool.py
    participant A as provider_adapters.py
    participant S as External API (e.g., Seedance)

    P->>A: JSON Job via stdin (run_id, project_root, output_root)
    Note over A: compile_payload()
    A->>S: HTTPS Request (Prompt + References)
    S-->>A: Task ID / Async Response
    loop Polling
        A->>S: GET Task Status
    end
    S-->>A: Media URL / Binary
    A->>A: Save to output_root
    A->>P: JSON Response via stdout (targets, sources)
    P->>P: Atomic Copy to Project
```
**Sources:** [skills/short-drama-produce/references/adapter-contract.md:86-112](), [skills/short-drama-produce/references/providers/seedance.md:37-38](), [skills/short-drama-produce/scripts/production_tool.py:94-96]()

For details, see [Provider Adapters](#3.2).

### Project Lifecycle Management
Production is one phase of the broader project lifecycle managed by `project_tool.py`. This includes initializing the project structure, managing artifact states (e.g., `draft` vs `accepted`), and packaging the final drama for export [tests/test_confirmed_production.py:38-46](). The production outputs are eventually linked back to the `short-drama.json` manifest which tracks the authority and versioning of every asset.

For details, see [Project Lifecycle Management](#3.3).

### Summary of Modalities
The production system supports four primary media types, each with specific validation rules:

| Modality | Source Document | Validation Target | Output Extension |
| :--- | :--- | :--- | :--- |
| **Image** | `图片提示词.md` | `IMG-*` entries | `.png`, `.jpg`, `.webp` |
| **Video** | `视频提示词.md` | `MOTION-*` + `分镜.md` | `.mp4`, `.mov` |
| **TTS** | `剧本.md` | Dialogue lines | `.wav`, `.mp3` |
| **Music** | `视频提示词.md` | Timeline music sections | `.wav`, `.flac` |

**Sources:** [skills/short-drama-produce/SKILL.md:74-85](), [skills/short-drama-produce/scripts/production_tool.py:94-99]()

---

