<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 3 Script and Prompt Pipeline · fetched 2026-11-12 -->

# Script and Prompt Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0041-script-pipeline-script-plan-prompt-authoring-review-gate.md
- docs/adr/0080-review-confirm-materializes-script-prompt-authoring-fills-pending.md
- server/draft_workflow.py
- server/text_generation.py
- tests/integration/server/agent_runtime/sdk_tools/sdk_tools_support.py
- tests/integration/server/agent_runtime/sdk_tools/test_draft_tools.py
- tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py
- tests/integration/server/agent_runtime/sdk_tools/test_split_narration_segments.py
- tests/integration/server/agent_runtime/sdk_tools/test_split_reference_video_units.py
- tests/integration/server/agent_runtime/sdk_tools/test_text_generation.py

</details>



## Purpose and Scope

The Script and Prompt Pipeline manages the transformation of raw source material—such as novels, scripts, or product briefs—into structured, validated, and executable video scripts with rendered AI prompts. This subsystem bridges textual narratives and media generation engines by applying rigid schema validations, multi-stage draft workflows, quarantine mechanisms for malformed outputs, and a template rendering engine. 

For deep technical details, see the child pages:
- [Script Plan and Review Gate](#3.1)
- [Drafts, Quarantine, and Prompt Authoring](#3.2)
- [Prompt Template Engine](#3.3)
- [Reference Video Units](#3.4)

***

## Pipeline Architecture Overview

The transformation pipeline coordinates several domain modules across `lib/script/`, `lib/prompts/`, and `server/`. Requests are structured via `TextGenerationRequest` [server/text_generation.py:105-133]() and processed through specialized generation handlers that enforce schema compliance before committing artifacts to disk.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Novel / Script Source Text"] --> B["Script Plan Generation"]
        B --> C["Review Gate & Materialization"]
        C --> D["Prompt Authoring & Visual Layer"]
    end

    subgraph "Code Entity Space"
        E["server/text_generation.py:TextGenerationRequest"] --> F["lib/script/script_generator.py:ScriptGenerator"]
        F --> G["server/draft_workflow.py:revalidate_reference_script_plan_draft"]
        G --> H["lib/artifacts/formal_write.py:formal_write_transaction"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources: [server/text_generation.py:105-133](), [server/draft_workflow.py:148-195]()

***

## 3.1 Script Plan and Review Gate

The first phase of script processing normalizes raw source texts into structured intermediate representations known as script plans. This tier involves source loading, script generation via Large Language Models, structural validation, and review gates [docs/adr/0041-script-pipeline-script-plan-prompt-authoring-review-gate.md:1-27](). Once reviewed, the script plan materializes into the formal project script [docs/adr/0080-review-confirm-materializes-script-prompt-authoring-fills-pending.md:1-31]().

For detailed implementations involving `source_loader`, `script_generator`, `script_structure_validator`, and the frontend `ScriptReviewGate`, see [Script Plan and Review Gate](#3.1).

Sources: [docs/adr/0041-script-pipeline-script-plan-prompt-authoring-review-gate.md:1-27](), [docs/adr/0080-review-confirm-materializes-script-prompt-authoring-fills-pending.md:1-31]()

***

## 3.2 Drafts, Quarantine, and Prompt Authoring

When edits or automated generations fail schema validation or contain structural violations, the pipeline diverts payloads into a quarantine workflow. The draft subsystem manages open, patch, discard, and promotion operations while isolating invalid outputs into `.invalid.json` quarantine envelopes [tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py:82-117]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent/User Draft Edit"] --> B["Draft Validation & Schema Check"]
        B -- "Valid" --> C["Promote to Formal Script"]
        B -- "Violation Detected" --> D["Quarantine Envelope (.invalid.json)"]
        D --> E["Manual or Agent Repair"]
        E --> B
    end

    subgraph "Code Entity Space"
        F["server/draft_workflow.py:PatchDraftRequest"] --> G["lib/script/draft_violation.py:collect_violations"]
        G --> H["lib/script/draft_quarantine.py:quarantine_and_report"]
        H --> I["server/draft_workflow.py:PromoteDraftRequest"]
    end

    A -.-> F
    B -.-> G
    D -.-> H
    C -.-> I
```

Sources: [server/draft_workflow.py:92-118](), [lib/script/draft_quarantine.py:1-60](), [tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py:82-117]()

For detailed documentation on revision conflict handling and `ShotDetail` prompt editors, see [Drafts, Quarantine, and Prompt Authoring](#3.2).

Sources: [server/draft_workflow.py:92-118](), [tests/integration/server/agent_runtime/sdk_tools/test_promote_draft.py:82-117]()

***

## 3.3 Prompt Template Engine

The prompt template engine, located within `lib/prompts/`, is responsible for assembling prompts using structured templates, variable binding, and variant partials. It supports distinct generation modes (storyboard, narration, drama, and reference video) through a unified rendering architecture.

For full coverage of prompt forms, built-in templates, and the prompt template settings API, see [Prompt Template Engine](#3.3).

Sources: [server/text_generation.py:45-46]()

***

## 3.4 Reference Video Units

The `reference_video` generation mode introduces specialised unit-splitting agents, duration prechecks, and speech-rate-driven validation [tests/integration/server/agent_runtime/sdk_tools/test_split_reference_video_units.py:48-89](). This pipeline handles batch admissions and ensures generated video units conform to model capability constraints.

For end-to-end details on unit splitting, the `reference_videos` router, and validation rules, see [Reference Video Units](#3.4).

Sources: [tests/integration/server/agent_runtime/sdk_tools/test_split_reference_video_units.py:48-89]()

---

