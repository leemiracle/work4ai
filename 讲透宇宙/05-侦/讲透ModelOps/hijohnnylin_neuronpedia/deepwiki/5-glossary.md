<!-- source: DeepWiki mcp.deepwiki.com · repo hijohnnylin/neuronpedia · page 5 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/inference/neuronpedia_inference/endpoints/activation/all.py](apps/inference/neuronpedia_inference/endpoints/activation/all.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/attention.py](apps/inference/neuronpedia_inference/endpoints/activation/attention.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/single.py](apps/inference/neuronpedia_inference/endpoints/activation/single.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/topk_by_token.py](apps/inference/neuronpedia_inference/endpoints/activation/topk_by_token.py)
- [apps/inference/neuronpedia_inference/endpoints/steer/completion.py](apps/inference/neuronpedia_inference/endpoints/steer/completion.py)
- [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py](apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py)
- [apps/inference/neuronpedia_inference/endpoints/util/sae_topk_by_decoder_cossim.py](apps/inference/neuronpedia_inference/endpoints/util/sae_topk_by_decoder_cossim.py)
- [apps/inference/neuronpedia_inference/inference_utils/steering.py](apps/inference/neuronpedia_inference/inference_utils/steering.py)
- [apps/inference/neuronpedia_inference/server.py](apps/inference/neuronpedia_inference/server.py)
- [apps/inference/neuronpedia_inference/utils.py](apps/inference/neuronpedia_inference/utils.py)
- [apps/inference/tests/unit/test_orthogonal_projector.py](apps/inference/tests/unit/test_orthogonal_projector.py)
- [apps/webapp/.npmrc](apps/webapp/.npmrc)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/[modelId]/graph/feature-detail.tsx](apps/webapp/app/[modelId]/graph/feature-detail.tsx)
- [apps/webapp/app/[modelId]/graph/graph-controls.tsx](apps/webapp/app/[modelId]/graph/graph-controls.tsx)
- [apps/webapp/app/[modelId]/graph/link-graph.tsx](apps/webapp/app/[modelId]/graph/link-graph.tsx)
- [apps/webapp/app/[modelId]/graph/node-connections.tsx](apps/webapp/app/[modelId]/graph/node-connections.tsx)
- [apps/webapp/app/[modelId]/graph/np-feature-link.tsx](apps/webapp/app/[modelId]/graph/np-feature-link.tsx)
- [apps/webapp/app/[modelId]/graph/page.tsx](apps/webapp/app/[modelId]/graph/page.tsx)
- [apps/webapp/app/[modelId]/graph/subgraph.tsx](apps/webapp/app/[modelId]/graph/subgraph.tsx)
- [apps/webapp/app/[modelId]/graph/utils.ts](apps/webapp/app/[modelId]/graph/utils.ts)
- [apps/webapp/app/[modelId]/nla/nla-details-column.tsx](apps/webapp/app/[modelId]/nla/nla-details-column.tsx)
- [apps/webapp/app/[modelId]/nla/nla-explainer.tsx](apps/webapp/app/[modelId]/nla/nla-explainer.tsx)
- [apps/webapp/app/[modelId]/nla/nla-input-chat.tsx](apps/webapp/app/[modelId]/nla/nla-input-chat.tsx)
- [apps/webapp/app/[modelId]/nla/share-modal.tsx](apps/webapp/app/[modelId]/nla/share-modal.tsx)
- [apps/webapp/app/api/nla/sources/route.ts](apps/webapp/app/api/nla/sources/route.ts)
- [apps/webapp/app/beta/circuit/clt/page.tsx](apps/webapp/app/beta/circuit/clt/page.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/app/globals.css](apps/webapp/app/globals.css)
- [apps/webapp/app/graph/page.tsx](apps/webapp/app/graph/page.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/components/provider/graph-provider.tsx](apps/webapp/components/provider/graph-provider.tsx)
- [apps/webapp/components/provider/nla-provider.tsx](apps/webapp/components/provider/nla-provider.tsx)
- [apps/webapp/lib/nla-chat-template.ts](apps/webapp/lib/nla-chat-template.ts)
- [apps/webapp/lib/nla-constants.ts](apps/webapp/lib/nla-constants.ts)
- [apps/webapp/package-lock.json](apps/webapp/package-lock.json)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/prisma/generated/zod/index.ts](apps/webapp/prisma/generated/zod/index.ts)
- [apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql](apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql)
- [apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql](apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql)
- [apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql](apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql)
- [apps/webapp/prisma/schema.prisma](apps/webapp/prisma/schema.prisma)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



This glossary provides definitions for mechanistic interpretability terms, Neuronpedia-specific domain concepts, and technical infrastructure jargon used throughout the codebase.

## 1. Interpretability Concepts

Core concepts related to the study of neural network internals.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **SAE (Sparse Autoencoder)** | A model trained to decompose neural activations into a sparse set of interpretable features. | [apps/webapp/prisma/schema.prisma:97-122]() |
| **Feature** | A single unit of meaning extracted by an SAE. Often corresponds to a specific concept (e.g., "legal text"). | [apps/webapp/prisma/schema.prisma:207-234]() |
| **Activation** | The numerical value output by a neuron or SAE feature for a given input token. | [apps/webapp/prisma/schema.prisma:264-282]() |
| **Steering** | The process of modifying model activations during inference to influence its behavior/output. | [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:159-161]() |
| **Jacobian Lens** | A technique for visualizing how specific input tokens contribute to the log-probability of output tokens. | [apps/webapp/prisma/schema.prisma:69-71]() |
| **Auto-Interpretation** | Using an LLM to generate natural language explanations for what a feature represents. | [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:1-10]() |

**Sources:** [apps/webapp/prisma/schema.prisma:97-282](), [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:159-161](), [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:1-10]()

---

## 2. Neuronpedia-Specific Domain Terms

Terms unique to the Neuronpedia platform and its data model.

### 2.1 Graph & Circuit Visualization
Neuronpedia uses "Causal Language Tracing" (CLT) to visualize circuits.

*   **CLT (Causal Language Tracing):** The primary visualization framework for attribution graphs.
*   **Clerp (Circuit Label):** A human-readable label or auto-generated explanation assigned to a specific node in an attribution graph.
    *   `clerpUUID`: A unique identifier for these labels, often prefixed with a robot emoji for auto-generated ones. [apps/webapp/app/[modelId]/graph/link-graph.tsx:49-51]()
*   **Supernode:** A logical grouping of multiple features/neurons into a single visual entity in the graph. [apps/webapp/app/[modelId]/graph/utils.ts:14-15]()
*   **Subgraph:** A saved configuration of a graph including pinned nodes, thresholds, and custom labels. [apps/webapp/prisma/schema.prisma:145-165]()
*   **Attribution Graph:** A JSON structure defining nodes (features) and weighted links (causal influence). [apps/webapp/app/[modelId]/graph/utils.ts:1-10]()

### 2.2 Model & Data Organization
*   **SourceSet:** A collection of SAEs or feature sets (e.g., "Gemma Scope") associated with a specific model. [apps/webapp/prisma/schema.prisma:199-223]()
*   **Source:** A specific SAE or layer within a SourceSet. [apps/webapp/prisma/schema.prisma:225-251]()
*   **Assistant Axis:** A specialized steering interface for monitoring persona projections and multi-turn chat behavior. [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:182-186]()

**Sources:** [apps/webapp/app/[modelId]/graph/link-graph.tsx:49-51](), [apps/webapp/app/[modelId]/graph/utils.ts:1-15](), [apps/webapp/prisma/schema.prisma:145-223](), [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:182-186]()

---

## 3. Infrastructure & Implementation Terms

### 3.1 Code Entity Mapping: Data Flow
This diagram bridges the natural language concepts of "Graphs" and "Steering" to their specific implementations in the webapp and inference services.

**Graph and Steering Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        G[Attribution Graph]
        S[Model Steering]
        SB[Subgraph]
    end

    subgraph "Code Entity Space (webapp)"
        G_UTIL["utils.ts: CLTGraph"]
        G_PROV["graph-provider.tsx: GraphContext"]
        SG_COMP["subgraph.tsx: Subgraph()"]
        PRISMA_G["schema.prisma: model GraphMetadata"]
    end

    subgraph "Code Entity Space (inference)"
        S_END["completion_chat.py: completion_chat()"]
        S_UTIL["steering.py: apply_generic_chat_template"]
    end

    G --> G_UTIL
    G_UTIL --> G_PROV
    SB --> SG_COMP
    SG_COMP --> PRISMA_G
    S --> S_END
    S_END --> S_UTIL
```
**Sources:** [apps/webapp/app/[modelId]/graph/utils.ts:8-10](), [apps/webapp/components/provider/graph-provider.tsx:56-117](), [apps/webapp/app/[modelId]/graph/subgraph.tsx:100-113](), [apps/webapp/prisma/schema.prisma:167-196](), [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:159-181]()

### 3.2 Visualization Engine
Neuronpedia uses a hybrid rendering approach for complex graphs.

| Component | Technology | Role | Code Reference |
| :--- | :--- | :--- | :--- |
| **LinkGraph** | D3.js + Canvas | High-performance rendering of thousands of causal links between features. | [apps/webapp/app/[modelId]/graph/link-graph.tsx:113-135]() |
| **Subgraph** | D3 Force + SVG/Div | Interactive force-directed layout for inspecting specific nodes and clusters. | [apps/webapp/app/[modelId]/graph/subgraph.tsx:100-132]() |
| **Score Worker** | Web Worker | Offloads heavy computation of completeness and replacement scores to a background thread. | [apps/webapp/app/[modelId]/graph/subgraph.tsx:27-34]() |
| **Virtuoso** | React Virtuoso | Virtualized lists for displaying large sets of feature connections. | [apps/webapp/app/[modelId]/graph/node-connections.tsx:130-135]() |

**Sources:** [apps/webapp/app/[modelId]/graph/link-graph.tsx:113-135](), [apps/webapp/app/[modelId]/graph/subgraph.tsx:27-132](), [apps/webapp/app/[modelId]/graph/node-connections.tsx:130-135]()

### 3.3 Database & State Mapping
This diagram shows how interpretability data structures are persisted and managed.

**State and Persistence Mapping**
```mermaid
graph LR
    subgraph "Persistence (PostgreSQL/Prisma)"
        USER["model User"]
        FEAT["model Neuron (Feature)"]
        ACT["model Activation"]
        EXP["model Explanation"]
    end

    subgraph "Global State (React Context)"
        G_CTX["global-provider.tsx: GlobalContext"]
        GR_CTX["graph-provider.tsx: GraphContext"]
        ST_CTX["graph-state-provider.tsx: GraphStateContext"]
    end

    USER -- "owns" --> EXP
    FEAT -- "has many" --> ACT
    EXP -- "explains" --> FEAT
    
    G_CTX -- "manages" --> USER
    GR_CTX -- "loads" --> FEAT
    ST_CTX -- "tracks" --> ACT
```
**Sources:** [apps/webapp/prisma/schema.prisma:81-143](), [apps/webapp/prisma/schema.prisma:207-282](), [apps/webapp/components/provider/graph-provider.tsx:147-200]()

---

## 4. Technical Abbreviations

*   **NLA:** Natural Language Autoencoder. Used in the context of the Auto-Interpretation service. [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:1-5]()
*   **CLT:** Causal Language Tracing. The underlying algorithm/methodology for Neuronpedia's circuit graphs. [apps/webapp/app/[modelId]/graph/utils.ts:8-10]()
*   **SSE:** Server-Sent Events. Used for streaming responses in steering and inference. [apps/inference/neuronpedia_inference/inference_utils/steering.py:48-50]()
*   **Cantor Value:** A unique integer generated via the Cantor pairing function used to map `(layer, index)` to a single ID in specific graph schemas. [apps/webapp/app/[modelId]/graph/utils.ts:153-157]()

**Sources:** [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:1-5](), [apps/webapp/app/[modelId]/graph/utils.ts:8-157](), [apps/inference/neuronpedia_inference/inference_utils/steering.py:48-50]()