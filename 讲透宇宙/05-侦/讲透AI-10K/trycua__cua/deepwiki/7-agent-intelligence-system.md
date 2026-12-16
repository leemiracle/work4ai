<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 7 Agent Intelligence System · fetched 2026-11-19 -->

# Agent Intelligence System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.prettierignore](.prettierignore)
- [.prettierrc.yaml](.prettierrc.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/libs-ts.code-workspace](.vscode/libs-ts.code-workspace)
- [.vscode/settings.json](.vscode/settings.json)
- [libs/python/agent/README.md](libs/python/agent/README.md)
- [libs/python/agent/pyproject.toml](libs/python/agent/pyproject.toml)
- [libs/python/core/README.md](libs/python/core/README.md)
- [libs/python/core/pyproject.toml](libs/python/core/pyproject.toml)
- [libs/python/som/CHANGELOG.md](libs/python/som/CHANGELOG.md)
- [libs/python/som/README.md](libs/python/som/README.md)
- [libs/python/som/pyproject.toml](libs/python/som/pyproject.toml)
- [libs/typescript/.gitignore](libs/typescript/.gitignore)
- [libs/typescript/README.md](libs/typescript/README.md)
- [libs/typescript/core/README.md](libs/typescript/core/README.md)
- [libs/typescript/core/package.json](libs/typescript/core/package.json)
- [libs/typescript/package.json](libs/typescript/package.json)
- [libs/typescript/pnpm-lock.yaml](libs/typescript/pnpm-lock.yaml)
- [libs/typescript/pnpm-workspace.yaml](libs/typescript/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pyproject.toml](pyproject.toml)

</details>



The Agent Intelligence System serves as the model integration and execution layer of the Cua platform. It enables `ComputerAgent` to coordinate with diverse vision-language models (VLMs), large language models (LLMs), and specialized grounding models. The architecture centers around modular agent loops that abstract provider-specific API interactions, manage message format translations, and process multimodal inputs to drive desktop control tasks.

This document provides a high-level parent overview of the agent intelligence system. For in-depth technical specifications, refer to the child pages:
- For loop registration, priorities, and capabilities, see [Agent Loop Architecture](#7.1).
- For all-in-one provider models, see [Native Computer-Use Models](#7.2).
- For multi-stage planning and grounding pipelines, see [Composed and Grounding Models](#7.3).
- For local adapters (`HuggingFaceLocalAdapter`, `MLXVLM`) and message conversions, see [Local Model Adapters and Message Format](#7.4).
- For System-1 specialist models and training pipelines, see [CUA-S1 Specialist Models](#7.5).

---

## Architecture Overview

The intelligence pipeline bridges high-level agent tasks to concrete model execution routines using modular configuration classes, decorators, and conversion utilities.

### System Architecture & Code Entity Bridge

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserReq["User Agent Request"]
        ModelSelection["Model Selection Strategy"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CA["ComputerAgent() [libs/python/agent/pyproject.toml:6-7]()"]
        Registry["@register_agent [libs/python/agent/pyproject.toml:31-76]()"]
        Config["AsyncAgentConfig Protocol"]
        Conv["responses.py [libs/python/agent/pyproject.toml:25-27]()"]
    end

    UserReq -->|"Initializes"| CA
    CA -->|"Query Registry"| Registry
    Registry -->|"Matches Model String"| Config
    Config -->|"Transforms Messages"| Conv

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `libs/python/agent/pyproject.toml:1-136`, `pyproject.toml:1-70`

### Intelligence Request Execution Flow

```mermaid
flowchart LR
    subgraph Execution ["Execution Flow"]
        Input["predict_step()"] --> Select["_select_agent_config()"]
        Select --> Format["convert_responses_items_to_completion_messages()"]
        Format --> API["LiteLLM / Provider API"]
        API --> Output["convert_completion_messages_to_responses_items()"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `libs/python/agent/pyproject.toml:15-27`

---

## 7.1 Agent Loop Architecture

Agent loops define how a model parses instructions, interacts with tools, and yields subsequent steps. The framework uses an asynchronous configuration pattern managed via the `@register_agent` decorator and priority-based selection logic.

For complete details on registration mechanisms, priority resolution, and execution capabilities, see [Agent Loop Architecture](#7.1).

Sources: `libs/python/agent/pyproject.toml:1-136`

---

## 7.2 Native Computer-Use Models

Cua natively supports out-of-the-box computer-use integrations with leading proprietary and open-weight models including Claude, OpenAI computer-use previews, Gemini, UI-TARS, Qwen-VL, GLM, InternVL, Fara, Holo, and Yutori. These models handle multi-modal screenshot inputs and native desktop action outputs directly.

For details on provider-specific integrations and capabilities, see [Native Computer-Use Models](#7.2).

Sources: `libs/python/agent/pyproject.toml:31-90`

---

## 7.3 Composed and Grounding Models

When deploying powerful reasoning models that lack native coordinate prediction, Cua utilizes a two-stage composed architecture (`model1+model2`). High-level semantic actions or element descriptions are generated by a planner model and subsequently mapped to exact `(x, y)` screen coordinates using dedicated grounding models like OmniParser or GTA1 variants.

For details on `desc2xy` mapping and grounding setups, see [Composed and Grounding Models](#7.3).

Sources: `libs/python/agent/pyproject.toml:41-43`

---

## 7.4 Local Model Adapters and Message Format

To support local inference, the system provides specialized adapters (`HuggingFaceLocalAdapter`, `MLXVLM`, and human-in-the-loop adapters) configured via optional library extras in `libs/python/agent/pyproject.toml`. These components handle tensor conversions, image resizing (`smart_resize`), coordinate normalization, and translation between the internal Responses API items and LiteLLM completion structures.

For details on local runtimes and message schemas, see [Local Model Adapters and Message Format](#7.4).

Sources: `libs/python/agent/pyproject.toml:31-76`, `libs/python/agent/pyproject.toml:103-126`

---

## 7.5 CUA-S1 Specialist Models

The `cua_s1` package provides specialized System-1 GUI decision models optimized for rapid, low-latency execution. This subsystem incorporates synthetic data generation pipelines, fine-tuning scripts, evaluation harnesses, and strict model card guidance.

For details on training workflows and model specifications, see [CUA-S1 Specialist Models](#7.5).

Sources: `libs/python/agent/pyproject.toml:1-136`

---

