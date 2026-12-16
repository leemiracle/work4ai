<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · page 2 Agent Runtime Architecture · fetched 2026-11-13 -->

# Agent Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/runtime.md](docs/runtime.md)
- [evaluation_kit/dataset/README.md](evaluation_kit/dataset/README.md)
- [openvlharness/agent/agent.py](openvlharness/agent/agent.py)
- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_capabilities.py](tests/test_capabilities.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)

</details>



## Purpose and Scope

OpenVLHarness provides a training-free, evidence-based agent runtime that equips Multimodal Large Language Models (MLLMs) with visual tool-use and persistent multimodal memory [README.md:34-40](). For each evaluation question, the runtime orchestrates interaction between the core reasoning engine (`MainAgent`), persistent per-question memory (`MemoryStore`), a set of task-level capabilities, and backend services via a tool router [docs/runtime.md:1-24](). 

This page provides a high-level parent overview of the agent runtime architecture. Detailed technical mechanics for each subsystem are documented in their respective child pages:
- [Bootstrap and Agent Loop](#2.1)
- [Multimodal Memory](#2.2)
- [Capability Layer](#2.3)
- [Model Services and Adapters](#2.4)

Title: "Agent Runtime Entity Mapping"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Agent Configuration YAML"]
        B["Main Agent Loop"]
        C["Multimodal Memory Store"]
        D["Capability Abstractions"]
        E["Tool Router & Services"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        F["openvlharness/bootstrap.py:load_agent_config"]
        G["openvlharness/agent/agent.py:MainAgent"]
        H["openvlharness/memory/store.py:MemoryStore"]
        I["openvlharness/capabilities/"]
        J["openvlharness/services/server.py:create_app"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: `openvlharness/bootstrap.py:63-81]`, `openvlharness/agent/agent.py:24-30]`, `docs/runtime.md:1-17]`, `openvlharness/services/server.py:76-94]`

---

## 2.1. Bootstrap and Agent Loop

The bootstrap subsystem resolves system configuration files, validates schemas, and instantiates runtime dependencies without dynamic backend discovery during inference [docs/runtime.md:3-5](). The `MainAgent` class coordinates the iteration loop, turn ordering, tool selection, and stopping conditions [docs/runtime.md:19](). 

For full technical details on YAML resolution, the `MainAgent` iteration loop, turn ordering rules, stopping conditions, and `VirtualCall` records, see [Bootstrap and Agent Loop](#2.1).

Sources: `openvlharness/bootstrap.py:63-81]`, `openvlharness/agent/agent.py:24-117]`, `docs/runtime.md:1-19]`

---

## 2.2. Multimodal Memory

The multimodal memory subsystem isolates state per question, ensuring each query begins with a fresh memory context [README.md:71](). `MemoryStore` manages image registries, data binding descriptors, URL references, and Environment Update blocks that append observations back into the conversation context [docs/runtime.md:22-23]().

For deep technical coverage on handle naming rules (`input_image_N`, `tool_generated_image_N`), run states, image/url/binding registries, and Environment Update insertion policies, see [Multimodal Memory](#2.2).

Sources: `openvlharness/memory/store.py]`, `docs/runtime.md:32-69]`, `tests/test_capabilities.py:105-115]`

---

## 2.3. Capability Layer

The capability layer bridges raw backend tool outputs and model-facing evidence. Nine distinct task-level interfaces handle argument translation, artifact registration, and response rendering [README.md:68-70](). Capabilities ensure that backend-specific structures (such as bounding boxes, RLE masks, depth float arrays, and OCR text) are converted into standardized, typed canonical outputs.

For detailed specifications on the nine capabilities, rendering logic, public schemas, and schema stability fixtures, see [Capability Layer](#2.3).

Sources: `README.md:79-90]`, `docs/runtime.md:20-31]`, `tests/test_capabilities.py:30-36]`

---

## 2.4. Model Services and Adapters

Model integration relies on `ModelAdapter` and `AuxiliaryModel` classes defined in the services layer [openvlharness/services/models.py](). These adapters abstract provider-specific payload formatting (such as OpenAI Chat Completions vs. Responses API), handle context compaction, normalize tool calls, and manage raw trace exports [docs/runtime.md:70-78]().

For detailed coverage on model protocols, `model_registry.yaml`, request retries, context policies, and raw trace capture, see [Model Services and Adapters](#2.4).

Sources: `openvlharness/services/models.py]`, `docs/runtime.md:70-100]`, `openvlharness/bootstrap.py:13-14]`

---

## Subsystem Interaction Flow

Title: "Per-Question Execution Flow"
```mermaid
sequenceDiagram
    participant User as "User Query"
    participant Boot as "bootstrap.py:load_agent_config"
    participant Agent as "agent.py:MainAgent"
    participant Mem as "MemoryStore"
    participant Adapter as "ModelAdapter"
    participant Client as "ToolClient"

    User->>Boot: "Load Agent YAML"
    Boot->>Agent: "Build MainAgent & Capabilities"
    Agent->>Mem: "MemoryStore()"
    Agent->>Mem: "memory.start(question)"
    loop Max Iterations
        Agent->>Adapter: "generate_text / chat completion"
        Adapter-->>Agent: "Tool Call / Final Answer"
        alt Tool Execution
            Agent->>Client: "client.execute(tool_name, args)"
            Client-->>Agent: "CapabilityResult & Evidence"
            Agent->>Mem: "Register images & bindings"
            Mem-->>Agent: "Environment Update block"
        end
    end
    Agent-->>User: "Prediction & Trajectory"
```
Sources: `openvlharness/bootstrap.py:63-96]`, `openvlharness/agent/agent.py:62-117]`, `openvlharness/memory/store.py]`, `openvlharness/services/client.py]`

---

