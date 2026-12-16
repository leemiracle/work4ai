<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-2.1 · page 2 Prompt Rewriting Subsystem · fetched 2026-11-18 -->

# Prompt Rewriting Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/README.md](prompt_rewrite/README.md)
- [prompt_rewrite/pe_core.py](prompt_rewrite/pe_core.py)

</details>



The prompt rewriting subsystem (`prompt_rewrite/`) provides prompt expansion for text-to-image (t2i) and instruction rewriting for image editing (edit) tasks using fine-tuned Qwen3.5-VL 9B checkpoints `[prompt_rewrite/README.md:1-15]`. It translates rough user inputs into structured, actionable prompts and canvas parameters (`wh_ratio`, `ratio_follow`) consumed by downstream diffusion pipelines `[prompt_rewrite/README.md:7-119]`.

For detailed specifications, see the child pages linked throughout this document.

---

## Overview of Tasks and Architecture

The subsystem splits execution across two primary task profiles (`t2i` and `edit`) governed by a shared core library (`pe_core.py`) and multiple execution entrypoints (`run_vllm.py`, `run_transformers.py`, `serve.sh`, and `client.py`) `[prompt_rewrite/README.md:26-38]`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["RoughTextPrompt"]
        NL2["UserTextAndSourceImages"]
    end

    subgraph "CodeEntitySpace"
        PC["prompt_rewrite/pe_core.py:load_cases()"]
        PR["prompt_rewrite/pe_core.py:Profile"]
        RV["prompt_rewrite/run_vllm.py"]
        RT["prompt_rewrite/run_transformers.py"]
        SV["prompt_rewrite/serve.sh"]
        CL["prompt_rewrite/client.py"]
    end

    NL1 -->|t2i| PC
    NL2 -->|edit| PC
    PC --> PR
    PR --> RV
    PR --> RT
    PR --> SV
    SV --> CL
```

Sources: `[prompt_rewrite/README.md:26-38]`, `[prompt_rewrite/pe_core.py:1-106]()`

---

## 2.1. pe_core: Profiles, Messages, and Records

The `pe_core.py` module defines the shared state, dataclasses, input loaders, and output formatters used across all execution modes `[prompt_rewrite/pe_core.py:1-24]`. It establishes the `Profile` dataclass containing execution parameters like `temperature`, `top_p`, `max_new_tokens`, and `presence_penalty` (`1.5` for t2i, `0.0` for edit) `[prompt_rewrite/pe_core.py:46-98]`.

For deep technical details on profile configurations, system prompt resolution via `load_system_prompt()`, case ingestion via `load_cases()`, image resolution rules, thinking block parsing, and the output record schema (`positive_prompt`, `wh_ratio`, `ratio_follow`, `parse_ok`), see [pe_core: Profiles, Messages, and Records](#2.1).

Sources: `[prompt_rewrite/pe_core.py:1-170]()`

---

## 2.2. Execution Modes

The subsystem supports both offline batch inference and online serving architectures, ensuring that prompt generation outputs remain identical regardless of the chosen runtime pathway `[prompt_rewrite/README.md:36-38]`.

```mermaid
graph TD
    subgraph "ExecutionModes"
        Offline["Offline Batch Processing"]
        Online["Online Serving Stack"]
    end

    subgraph "CodeEntities"
        RV["prompt_rewrite/run_vllm.py"]
        RT["prompt_rewrite/run_transformers.py"]
        SV["prompt_rewrite/serve.sh"]
        CL["prompt_rewrite/client.py"]
    end

    Offline --> RV
    Offline --> RT
    Online --> SV
    Online --> CL
```

For comprehensive guides on setup, command-line flags, HuggingFace integration, vLLM engine initialization, and OpenAI-compatible client wrappers, see [Execution Modes](#2.2).

Sources: `[prompt_rewrite/README.md:28-38]()`, `[prompt_rewrite/pe_core.py:1-24]()`

---

## 2.3. System Prompts (t2i and edit)

Each task uses a dedicated system prompt file (`system_prompt_t2i.txt` or `system_prompt_edit.txt`) stored within the respective checkpoint directories `[prompt_rewrite/README.md:16-20]`. These prompts enforce strict JSON output contracts, govern aspect ratio determination (`wh_ratio`), dictate attribute disentanglement, and manage image tag indexing (`<image1>`, `<image2>`) `[prompt_rewrite/README.md:67-75]`.

For the complete text rules, structural constraints, and schema expectations of both system prompts, see [System Prompts (t2i and edit)](#2.3).

Sources: `[prompt_rewrite/README.md:16-25]()`, `[prompt_rewrite/pe_core.py:111-135]()`

---

## 2.4. Example Data and Assets

Validating and testing the subsystem relies on structured input data formats and reference media assets `[prompt_rewrite/README.md:58-88]`. Inputs are supplied as JSONL files containing task records, optional multi-image paths, and user prompts `[prompt_rewrite/README.md:60-88]`.

For sample JSONL layouts, multi-image reference handling, and expected output row schemas, see [Example Data and Assets](#2.4).

Sources: `[prompt_rewrite/README.md:58-131]()`

---

