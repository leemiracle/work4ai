<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 4 AI Model Integration · fetched 2026-11-19 -->

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/credentials/GroqApi.credential.ts](packages/components/credentials/GroqApi.credential.ts)
- [packages/components/models.json](packages/components/models.json)
- [packages/components/nodes/chatmodels/ChatMistral/ChatMistral_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatMistral/ChatMistral_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/ChatTogetherAI/ChatTogether_LlamaIndex.ts](packages/components/nodes/chatmodels/ChatTogetherAI/ChatTogether_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/Groq/ChatGroq_LlamaIndex.ts](packages/components/nodes/chatmodels/Groq/ChatGroq_LlamaIndex.ts)
- [packages/components/nodes/chatmodels/Groq/Groq.ts](packages/components/nodes/chatmodels/Groq/Groq.ts)
- [packages/components/nodes/chatmodels/Groq/groq.png](packages/components/nodes/chatmodels/Groq/groq.png)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.test.ts](packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.test.ts)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts](packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts)
- [packages/components/nodes/embeddings/BaiduQianfanEmbedding/baiduwenxin.svg](packages/components/nodes/embeddings/BaiduQianfanEmbedding/baiduwenxin.svg)

</details>



## Purpose and Scope

This page documents how Flowise integrates with AI/ML model providers (OpenAI, Azure OpenAI, Anthropic, Google Vertex AI, AWS Bedrock, HuggingFace, Groq, Baidu Qianfan, etc.) and manages model configurations. It provides a high-level overview of the model registry system, chat and embedding model implementations, and credential management specific to AI models.

**Child Pages:**
- [Model Registry & Configuration](#4.1) — Explain `models.json` structure, `getModels()`, dynamic model loading, cost tracking per token, region configuration, and `modelLoader.ts`.
- [Chat Model Implementations](#4.2) — Document chat model nodes (`ChatOpenAI`, `AzureChatOpenAI`, `ChatAnthropic`, Google GenAI/VertexAI, `AWSBedrock`, `Mistral`, `Ollama`, `HuggingFace`, `Cerebras`, `OpenRouter`, `Groq`) with parameter handling and multi-modal support.
- [Embedding Models](#4.3) — Cover embedding model implementations (OpenAI, Azure, Cohere, Google Vertex AI, AWS Bedrock, HuggingFace, Ollama, Baidu Qianfan, etc.) and their configuration patterns.
- [Credential Management](#4.4) — Explain credential storage, encryption (AES-256), AWS Secrets Manager integration, `getCredentialData` utility, and the credential entity lifecycle.

---

## Model Registry System

### models.json Structure

Flowise maintains a centralized model registry at `packages/components/models.json` that defines supported models across providers [packages/components/models.json:1-142](). The registry structure organizes models by category and includes pricing information for cost tracking.

**Structure:**

```mermaid
graph TB
    subgraph "models.json Registry"
        [Root] --> [Chat]
        [Root] --> [Embedding]
        [Root] --> [LLM]
    end
    
    subgraph "Provider Entry"
        [Chat] --> [ProviderObject]
        [ProviderObject] --> [ProviderName]
        [ProviderObject] --> [ModelsArray]
        [ProviderObject] --> [RegionsArray]
    end
    
    subgraph "Model Definition"
        [ModelsArray] --> [ModelObject]
        [ModelObject] --> [Label]
        [ModelObject] --> [Name]
        [ModelObject] --> [InputCost]
        [ModelObject] --> [OutputCost]
        [ModelObject] --> [Geos]
    end
    
    [ProviderName] -- "e.g. 'awsChatBedrock'"
    [Label] -- "e.g. 'Claude 4.5 Sonnet'"
    [InputCost] -- "input_cost: 0.000003"
    [Geos] -- "inference_profile_geos: ['us', 'eu']"
```

**Supported Model Categories:**
- **chat**: Chat models (`ChatOpenAI`, `ChatAnthropic`, `Groq`, etc.) [packages/components/models.json:2-142]()
- **embeddings**: Embedding models (`BaiduQianfanEmbedding`, OpenAI, etc.) [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]()

For complete details on model loading and configuration, see [Model Registry & Configuration](#4.1).

Sources: [packages/components/models.json:1-142](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]()

---

### Dynamic Model Loading with getModels()

Model nodes use the `getModels()` function from the model loader utility to populate dropdown options dynamically in the UI. For instance, the Groq chat node loads models via `getModels(MODEL_TYPE.CHAT, 'groqChat')` [packages/components/nodes/chatmodels/Groq/Groq.ts:76-80](). Similarly, embedding nodes load their models dynamically [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]().

```mermaid
sequenceDiagram
    participant UI as "UI Canvas (ReactFlow)"
    participant Node as "Groq.ts"
    participant Loader as "modelLoader.ts::getModels"
    participant JSON as "models.json"
    
    UI->>Node: Trigger "loadMethod: listModels"
    Node->>Loader: getModels(MODEL_TYPE.CHAT, 'groqChat')
    Loader->>JSON: Read provider models
    JSON-->>Loader: Filtered list with costs
    Loader-->>Node: Array of INodeOptionsValue
    Node-->>UI: Populate Select Component
```

Sources: [packages/components/nodes/chatmodels/Groq/Groq.ts:76-80](), [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]()

---

### Cost Tracking and Pricing Information

Each model definition in `models.json` includes `input_cost` and `output_cost` fields measured in dollars per token [packages/components/models.json:1-142](). This enables accurate token and cost tracking during execution. For details, see [Model Registry & Configuration](#4.1).

Sources: [packages/components/models.json:1-142]()

---

## Chat Model Node Architecture

### INode Interface for Model Nodes

All chat model nodes implement the `INode` interface, defining metadata, credential requirements, and the `init` lifecycle method. For example, `Groq_ChatModels` defines its inputs (`modelName`, `temperature`, `maxTokens`, `streaming`) and connects to `groqApi` credentials [packages/components/nodes/chatmodels/Groq/Groq.ts:7-73]().

For deep dives into specific chat implementations, see [Chat Model Implementations](#4.2).

Sources: [packages/components/nodes/chatmodels/Groq/Groq.ts:7-73]()

---

## Embedding Model Implementations

Embedding nodes focus on text vectorization for RAG workflows. They require a `modelName` and provide provider-specific options such as batch sizing and stripping new lines. For example, `BaiduQianfanEmbedding_Embeddings` loads model options via `getModels(MODEL_TYPE.EMBEDDING, 'baiduQianfanEmbeddings')` [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-85]() and initializes `BaiduQianfanEmbeddings` [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:87-113]().

For details on all embedding integrations, see [Embedding Models](#4.3).

Sources: [packages/components/nodes/embeddings/BaiduQianfanEmbedding/BaiduQianfanEmbedding.ts:81-113]()

---

## Credential Management for AI Models

AI models rely on secure credential retrieval via `getCredentialData` and `getCredentialParam` [packages/components/nodes/chatmodels/Groq/Groq.ts:89-90](). Credentials are mapped to specific node parameters (e.g., `groqApiKey` from `GroqApi` credentials) [packages/components/credentials/GroqApi.credential.ts:1-23]().

```mermaid
graph LR
    [initMethod] --> [getCredentialData]
    [getCredentialData] --> [getCredentialParam]
    [getCredentialParam] -- 1 --> [NodeDataInputs]
    [getCredentialParam] -- 2 --> [DecryptedDBSecret]
    [getCredentialParam] -- 3 --> [process.env.FALLBACK]
```

For complete coverage of encryption, storage, and AWS Secrets Manager integration, see [Credential Management](#4.4).

Sources: [packages/components/nodes/chatmodels/Groq/Groq.ts:89-90](), [packages/components/credentials/GroqApi.credential.ts:1-23]()

---

