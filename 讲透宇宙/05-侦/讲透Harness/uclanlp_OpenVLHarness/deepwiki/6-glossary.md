<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/models.md](docs/models.md)
- [docs/runtime.md](docs/runtime.md)
- [evaluation_kit/dataset/README.md](evaluation_kit/dataset/README.md)
- [evaluation_kit/dataset/image_shortqa.py](evaluation_kit/dataset/image_shortqa.py)
- [evaluation_kit/dataset/simplevqa.py](evaluation_kit/dataset/simplevqa.py)
- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/model_registry.yaml](openvlharness/services/model_registry.yaml)
- [openvlharness/services/models.py](openvlharness/services/models.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [tests/evaluation/test_judge_precheck.py](tests/evaluation/test_judge_precheck.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural abstractions, evaluation protocols, and service components used throughout OpenVLHarness. Each term references its primary implementation files and classes to assist developers and researchers navigating the repository.

Sources: [`README.md:1-60](), [`docs/runtime.md:1-32]()

---

## Core Agent and Runtime Terms

### MainAgent
The central agent implementation (`MainAgent`) that owns the turn-ordering loop, one-call enforcement per turn, stopping conditions, and final reporting. It coordinates between the model adapter, the multimodal memory store, and the capability layer.
- **Code Pointer:** [`docs/runtime.md:3-19]()

### VirtualCall
A record representing a single native tool invocation containing the model's call ID, selected tool name, and arguments. It tracks success/error states, canonical data, model-facing evidence, and artifact references.
- **Code Pointer:** [`docs/runtime.md:25-30]()

### Environment Update
A structured textual block appended to the conversation history after tool execution. It lists newly registered images, data bindings, and webpages in a fixed order following a preamble, implementing either an `always` or `on_change` context policy.
- **Code Pointer:** [`docs/runtime.md:38-69]()

### Capability vs. Tool
- **Capability:** A public, task-level interface (e.g., visual grounding, OCR, depth estimation) that defines input schemas, translation logic, and how raw tool outputs are rendered into human- and model-readable evidence.
- **Tool:** The concrete execution backend implementing the capability (e.g., `SAM3`, `PaddleOCR-VL`, `Depth Anything 3`).
- **Code Pointer:** [`docs/runtime.md:20-24](), [`openvlharness/bootstrap.py:16-22]()

### Context Policy
Rules governing how context windows, token budgets, and historical state are managed. It enforces maximum input/output constraints, such as ensuring `agent.max_context_length` exceeds the orchestrator's effective token budget plus a margin.
- **Code Pointer:** [`docs/models.md:65-76]()

### Prompt Bundle
A packaged set of system prompts, user message prefixes, and formatting templates defined within model profiles or runner modules (e.g., Qwen's `v8_instruct` prompt).
- **Code Pointer:** [`docs/runtime.md:72-78](), [`docs/models.md:1-12]()

---

### Diagram: Runtime Bootstrap and Agent Execution Mapping
```mermaid
flowchart TD
    subcode["Natural Language Space"]
        N1["Agent Bootstrap Configuration"]
        N2["Agent Loop & Turn Ordering"]
        N3["Model Service Interaction"]
    end
    subcode["Code Entity Space"]
        C1["load_agent_config in bootstrap.py"]
        C2["MainAgent iteration loop"]
        C3["ModelAdapter and AuxiliaryModel in models.py"]
    end
    N1 --> C1
    N2 --> C2
    N3 --> C3
    C1 --> C2
    C2 --> C3
```
Sources: [`docs/runtime.md:3-19](), [`openvlharness/bootstrap.py:63-90](), [`openvlharness/services/models.py:75-145]()

---

## Services and Infrastructure Terms

### Backend Group
Logical categorization of concrete execution backends used for rate-limiting, concurrency control, and semaphore allocation inside the FastAPI tool router.
- **Code Pointer:** [`openvlharness/services/server.py:22-30]()

### Degradation Counter
Process-local, monotonic metrics tracking silent fallbacks where a tool succeeds despite a dependent component failure (e.g., summarizer timing out, falling back to raw search results). Exposed via `/backend-status`.
- **Code Pointer:** [`openvlharness/services/degradation.py:1-43]()

### Raw Trace
An optional diagnostic export mode (`--save-raw-trace`) supported exclusively by the `qwen3-vl-8b-instruct` profile. It records token IDs (`prompt_token_ids` and response tokens) to reconstruct ChatML trajectories and exact image alignments.
- **Code Pointer:** [`docs/models.md:78-114]()

### Serper Lens
A multimodal reverse image search capability utilizing Serper combined with Qwen auxiliary reasoning to find visual matches and perform multimodal reranking.
- **Code Pointer:** [`README.md:87-93]()

### Image Host
A FastAPI-backed service component or provider (`upload_image_bytes`) responsible for hosting intermediate images, content-hash deduplication, and validating public URL reachability.
- **Code Pointer:** [`README.md:115-136]()

---

### Diagram: Tool Execution and Service Routing Mapping
```mermaid
flowchart TD
    subcode["Natural Language Space"]
        N4["Tool Router Application"]
        N5["Backend Concurrency Control"]
        N6["Silent Component Degradation"]
    end
    subcode["Code Entity Space"]
        C4["create_app in server.py"]
        C5["BACKEND_GROUPS and semaphores in server.py"]
        C6["record and snapshot in degradation.py"]
    end
    N4 --> C4
    N5 --> C5
    N6 --> C6
    C4 --> C5
    C5 --> C6
```
Sources: [`openvlharness/services/server.py:22-130](), [`openvlharness/services/degradation.py:1-43]()

---

## Evaluation Kit and Judge Terms

### LMUData
The environment variable pointing to the root directory containing evaluation benchmark TSVs and dataset assets (e.g., images and annotations).
- **Code Pointer:** [`evaluation_kit/dataset/README.md:3-7]()

### Judge Protocols
Standardized evaluation strategies used by LLM judges to score model predictions:
- **`HLE`:** Binary judge utilizing a shared HLE prompt and JSON extraction parser.
- **`Judge_RS`:** Two-role auxiliary evaluation prompt parser.
- **`Judge_VDR`:** Contains-based plain-text judge used as the default for benchmark evaluation splits.
- **Code Pointer:** [`evaluation_kit/dataset/image_shortqa.py:58-143]()

### `REQUIRES_LLM_JUDGE`
A dataset class attribute and pre-check flag (`cli._check_judge`) ensuring that benchmarks requiring LLM evaluation fail before inference if no valid judge configuration is provided.
- **Code Pointer:** [`tests/evaluation/test_judge_precheck.py:33-40]()

### Run Manifest
Saved metadata records containing resolved profiles for every configured model service (including auxiliaries), SHA-256 hashes of bundled system prompts, and shared user prefixes used for resume identification.
- **Code Pointer:** [`docs/runtime.md:101-111]()

### Kept Indices
Configured limits on the number of search or retrieval results retained in memory or context per turn (e.g., `keep_k: 3` for text search) to prevent context window saturation.
- **Code Pointer:** [`openvlharness/services/server.py:146-152]()

Sources: [`evaluation_kit/dataset/README.md:1-10](), [`evaluation_kit/dataset/image_shortqa.py:50-145](), [`tests/evaluation/test_judge_precheck.py:30-40]()