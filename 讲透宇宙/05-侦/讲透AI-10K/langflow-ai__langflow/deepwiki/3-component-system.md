<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 3 Component System · fetched 2026-11-19 -->

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/tests/unit/base/tools/test_run_flow.py](src/backend/tests/unit/base/tools/test_run_flow.py)
- [src/backend/tests/unit/base/tools/test_run_flow_nested_component_policy.py](src/backend/tests/unit/base/tools/test_run_flow_nested_component_policy.py)
- [src/backend/tests/unit/helpers/test_nested_flow_component_policy.py](src/backend/tests/unit/helpers/test_nested_flow_component_policy.py)
- [src/bundles/google/tests/test_google_embeddings_provider_policy.py](src/bundles/google/tests/test_google_embeddings_provider_policy.py)
- [src/bundles/openai/tests/test_openai_model_policy.py](src/bundles/openai/tests/test_openai_model_policy.py)
- [src/frontend/src/components/core/chatComponents/ToolOutputDisplay.tsx](src/frontend/src/components/core/chatComponents/ToolOutputDisplay.tsx)
- [src/frontend/src/components/core/chatComponents/__tests__/ContentDisplay.test.tsx](src/frontend/src/components/core/chatComponents/__tests__/ContentDisplay.test.tsx)
- [src/lfx/src/lfx/base/agents/agent.py](src/lfx/src/lfx/base/agents/agent.py)
- [src/lfx/src/lfx/base/agents/utils.py](src/lfx/src/lfx/base/agents/utils.py)
- [src/lfx/src/lfx/base/models/model.py](src/lfx/src/lfx/base/models/model.py)
- [src/lfx/src/lfx/base/tools/component_tool.py](src/lfx/src/lfx/base/tools/component_tool.py)
- [src/lfx/src/lfx/base/tools/run_flow.py](src/lfx/src/lfx/base/tools/run_flow.py)
- [src/lfx/src/lfx/custom/custom_component/component.py](src/lfx/src/lfx/custom/custom_component/component.py)
- [src/lfx/src/lfx/graph/vertex/base.py](src/lfx/src/lfx/graph/vertex/base.py)
- [src/lfx/src/lfx/utils/image.py](src/lfx/src/lfx/utils/image.py)
- [src/lfx/tests/unit/base/tools/test_duplicate_tool_names.py](src/lfx/tests/unit/base/tools/test_duplicate_tool_names.py)
- [src/lfx/tests/unit/base/tools/test_run_flow.py](src/lfx/tests/unit/base/tools/test_run_flow.py)
- [src/lfx/tests/unit/custom/component/test_concurrent_tool_invocation.py](src/lfx/tests/unit/custom/component/test_concurrent_tool_invocation.py)
- [src/lfx/tests/unit/custom/component/test_tool_dataframe_return.py](src/lfx/tests/unit/custom/component/test_tool_dataframe_return.py)
- [src/lfx/tests/unit/services/model_provider_policy/test_standalone_model_policy.py](src/lfx/tests/unit/services/model_provider_policy/test_standalone_model_policy.py)

</details>



## Purpose and Scope

The component system defines how Langflow represents workflow nodes, their inputs and outputs, and the runtime objects that participate in graph execution. This page summarizes the connections between component definitions, graph vertices, and typed results; the child pages cover registry, lifecycle, types, starter projects, bundles, and model providers in detail. [src/lfx/src/lfx/graph/vertex/base.py:50-103]()

Sources: [src/lfx/src/lfx/graph/vertex/base.py:50-103]()

---

## Component Architecture

A component is the unit of reusable behavior in a flow. The LFX `Component` base is used by specialized components such as `LCModelComponent` and `LCAgentComponent`; components declare inputs and outputs, while a graph `Vertex` holds a component instance and runtime execution state. [src/lfx/src/lfx/base/models/model.py:51-88]() [src/lfx/src/lfx/base/agents/agent.py:38-85]() [src/lfx/src/lfx/graph/vertex/base.py:50-103]()

### Base Classes and Inheritance

The diagram connects user-facing concepts to code entities: component inputs and outputs are declared on component classes, and graph vertices attach the component instance used at runtime. [src/lfx/src/lfx/base/models/model.py:51-88]() [src/lfx/src/lfx/base/agents/agent.py:38-85]() [src/lfx/src/lfx/graph/vertex/base.py:50-145]()

Title: "Component Declarations and Runtime Vertex"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Inputs["Component inputs"]
        Outputs["Component outputs"]
        Node["Workflow node"]
    end
    subgraph "Code Entity Space"
        Component["lfx.custom.custom_component.component.Component"]
        LCModel["LCModelComponent"]
        LCAgent["LCAgentComponent"]
        Vertex["lfx.graph.vertex.base.Vertex"]
        AddInstance["Vertex.add_component_instance"]
    end
    Inputs --> LCModel
    Outputs --> LCModel
    Inputs --> LCAgent
    Outputs --> LCAgent
    LCModel --> Component
    LCAgent --> Component
    Node --> Vertex
    Vertex --> AddInstance
    AddInstance --> Component
```

Sources: [src/lfx/src/lfx/base/models/model.py:51-88]() [src/lfx/src/lfx/base/agents/agent.py:38-85]() [src/lfx/src/lfx/graph/vertex/base.py:50-145]()

### Component Definition Attributes

Component classes declare input definitions and output specifications. An output associates a name with a method; for example, `LCModelComponent` declares `text_output` and `model_output`, mapped to `text_response` and `build_model`. [src/lfx/src/lfx/base/models/model.py:74-88]() `LCAgentComponent` similarly declares inputs and outputs for its agent behavior. [src/lfx/src/lfx/base/agents/agent.py:38-85]()

| Definition | Role |
|---|---|
| `_base_inputs` / `inputs` | Declare values and configuration accepted by the component. [src/lfx/src/lfx/base/models/model.py:74-83]() |
| `outputs` | Declare named results and the methods that produce them. [src/lfx/src/lfx/base/models/model.py:85-88]() |
| Output validation | Component subclasses can verify required output names and methods. [src/lfx/src/lfx/base/models/model.py:107-117]() |

Sources: [src/lfx/src/lfx/base/models/model.py:74-117]() [src/lfx/src/lfx/base/agents/agent.py:38-115]()

---

## Component Registry

The registry is the cataloging and discovery topic for available components. Its index and hash-history files, and how catalog entries relate to component definitions, are covered in [Component Registry](#3.1).

Sources: [src/lfx/src/lfx/custom/custom_component/component.py:47-53]()

---

## Component Discovery and Lifecycle

At runtime, a graph `Vertex` stores node data, tracks build state and results, and can attach a component instance through `add_component_instance`. [src/lfx/src/lfx/graph/vertex/base.py:50-103]() [src/lfx/src/lfx/graph/vertex/base.py:134-148]() Component execution and output processing are handled through the component and vertex layers; see [Component Lifecycle](#3.2) for instantiation, `build()` execution, validation, and artifact details. [src/lfx/src/lfx/custom/custom_component/component.py:47-53]() [src/lfx/src/lfx/graph/vertex/base.py:85-103]()

Sources: [src/lfx/src/lfx/graph/vertex/base.py:50-103]() [src/lfx/src/lfx/graph/vertex/base.py:134-148]() [src/lfx/src/lfx/custom/custom_component/component.py:47-53]()

---

## Input and Output Type System

Inputs and outputs provide the contract for component configuration and results. Input declarations include types and UI/runtime flags; outputs map result names to methods, while graph vertices retain output names, results, and artifacts. [src/lfx/src/lfx/base/models/model.py:74-88]() [src/lfx/src/lfx/graph/vertex/base.py:83-103]() See [Input Type System](#3.3) and [Output Types and Data Flow](#3.4) for the type rules and graph data propagation.

Sources: [src/lfx/src/lfx/base/models/model.py:74-88]() [src/lfx/src/lfx/graph/vertex/base.py:83-103]()

### Input Types Overview

Component input declarations are built from input definitions such as `MessageInput`, `BoolInput`, and `MultilineInput`. [src/lfx/src/lfx/base/models/model.py:74-83]() Agent components also use input definitions such as `MessageInput`, `BoolInput`, `IntInput`, and `HandleInput`. [src/lfx/src/lfx/base/agents/agent.py:38-80]() For type validation and input flow between components, see [Input Type System](#3.3).

Sources: [src/lfx/src/lfx/base/models/model.py:74-83]() [src/lfx/src/lfx/base/agents/agent.py:38-80]()

### Output Types and Data Flow

Outputs identify named component results and their producing methods. The model component declares both a `Message` response path and a model-building path; graph vertices record built results and artifacts during execution. [src/lfx/src/lfx/base/models/model.py:85-88]() [src/lfx/src/lfx/graph/vertex/base.py:85-103]() For supported output types and edge data flow, see [Output Types and Data Flow](#3.4).

Sources: [src/lfx/src/lfx/base/models/model.py:85-88]() [src/lfx/src/lfx/graph/vertex/base.py:85-103]()

---

## Starter Projects

Starter projects are a separate part of the component-system documentation, focused on pre-built flows and their initialization. For details, see [Starter Projects](#3.5).

Sources: [src/lfx/src/lfx/graph/vertex/base.py:50-103]()

---

## Component Bundles

Provider-specific bundles and their integration conventions are covered separately from the shared component and graph runtime. For details, see [Component Bundles](#3.6).

Sources: [src/lfx/src/lfx/custom/custom_component/component.py:47-53]()

---

## Unified Model Catalog and Provider Credentials

Model components build on the common component contract: `LCModelComponent` declares inputs and outputs and provides model-response behavior. [src/lfx/src/lfx/base/models/model.py:51-88]() It also declares a model-provider policy mode, while the component implementation includes policy checks for model use. [src/lfx/src/lfx/base/models/model.py:51-58]() [src/lfx/src/lfx/custom/custom_component/component.py:130-158]() The unified catalog, `ModelInput`, credential validation, and frontend provider-selection flow are covered in [Unified Model Catalog and Provider Credentials](#3.7).

Sources: [src/lfx/src/lfx/base/models/model.py:51-88]() [src/lfx/src/lfx/custom/custom_component/component.py:130-158]()

---

## Child Pages

- [Component Registry](#3.1) — `component_index.json`, `stable_hash_history.json`, and component cataloging.
- [Component Lifecycle](#3.2) — Component instantiation, `build()` execution, validation, and artifact generation.
- [Input Type System](#3.3) — Input definitions, validation, and how values move between components.
- [Output Types and Data Flow](#3.4) — Output types and data propagation through a graph.
- [Starter Projects](#3.5) — Pre-built projects and initialization into the database.
- [Component Bundles](#3.6) — Provider bundles, manifests, profiles, and integration patterns.
- [Unified Model Catalog and Provider Credentials](#3.7) — LFX model catalog, `ModelInput`, provider credentials, and frontend selection flow.

Sources: [src/lfx/src/lfx/base/models/model.py:51-88]() [src/lfx/src/lfx/graph/vertex/base.py:50-103]()

---

## Diagrams Bridging Natural Language to Code Entities

Title: "Component Inputs to Runtime Values"
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserConfig["Component configuration"]
        InputContract["Declared input fields"]
        RuntimeInput["Runtime input values"]
    end
    subgraph "Code Entity Space"
        ModelInputs["LCModelComponent._base_inputs"]
        AgentInputs["LCAgentComponent._base_inputs"]
        SetInput["Vertex.set_input_value"]
        ComponentInput["Component.set_input_value"]
    end
    UserConfig --> InputContract
    InputContract --> ModelInputs
    InputContract --> AgentInputs
    RuntimeInput --> SetInput
    SetInput --> ComponentInput
```

Sources: [src/lfx/src/lfx/base/models/model.py:74-83]() [src/lfx/src/lfx/base/agents/agent.py:38-80]() [src/lfx/src/lfx/graph/vertex/base.py:134-138]()

Title: "Component Output Methods to Graph Results"
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Output["Workflow output"]
        Result["Built result"]
        Artifact["Generated artifact"]
    end
    subgraph "Code Entity Space"
        ModelOutputs["LCModelComponent.outputs"]
        TextResponse["LCModelComponent.text_response"]
        VertexResults["Vertex.results"]
        VertexArtifacts["Vertex.artifacts"]
    end
    Output --> ModelOutputs
    ModelOutputs --> TextResponse
    TextResponse --> Result
    Result --> VertexResults
    Result --> VertexArtifacts
```

Sources: [src/lfx/src/lfx/base/models/model.py:85-125]() [src/lfx/src/lfx/graph/vertex/base.py:85-103]()

---

