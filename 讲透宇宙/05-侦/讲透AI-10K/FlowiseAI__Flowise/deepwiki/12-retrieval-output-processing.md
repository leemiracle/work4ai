<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 12 Retrieval & Output Processing · fetched 2026-11-19 -->

# Retrieval & Output Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/retrievers/CohereRerankRetriever/Cohere.svg](packages/components/nodes/retrievers/CohereRerankRetriever/Cohere.svg)
- [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts](packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts)
- [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts](packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts)
- [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts](packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts)
- [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/compressionRetriever.svg](packages/components/nodes/retrievers/EmbeddingsFilterRetriever/compressionRetriever.svg)
- [packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts](packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts)
- [packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts](packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts)
- [packages/components/nodes/retrievers/LLMFilterRetriever/llmFilterRetriever.svg](packages/components/nodes/retrievers/LLMFilterRetriever/llmFilterRetriever.svg)
- [packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts](packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts)
- [packages/components/nodes/retrievers/MultiQueryRetriever/multiQueryRetriever.svg](packages/components/nodes/retrievers/MultiQueryRetriever/multiQueryRetriever.svg)
- [packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts](packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts)
- [packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts](packages/components/nodes/retrievers/RRFRetriever/ReciprocalRankFusion.ts)
- [packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts](packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts)
- [packages/components/nodes/vectorstores/VectorStoreUtils.ts](packages/components/nodes/vectorstores/VectorStoreUtils.ts)

</details>



The **Retrieval & Output Processing** layer in Flowise manages how data is fetched from external sources (Retrieval Augmented Generation) and how LLM responses are formatted, validated, and secured before reaching the end user. This system bridges the gap between raw vector data and structured, usable application outputs.

### System Overview

The pipeline typically follows a flow from a user query through a retriever, into a prompt template, and finally through an output parser.

```mermaid
graph TD
    subgraph "Retrieval_Phase"
    A["User Input"] --> B["Retriever Node"]
    B --> C["VectorStore / External Source"]
    C --> D["Relevant Documents"]
    end

    subgraph "Processing_Phase"
    D --> E["Prompt Template"]
    E --> F["LLM / Chat Model"]
    F --> G["Output Parser"]
    G --> H["Structured JSON / List / Text"]
    end

    subgraph "Infrastructure"
    F -.-> I["Cache (Redis/InMemory)"]
    A -.-> J["Moderation (OpenAI/Simple)"]
    end
```
**Sources:** [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:112-144](), [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:70-97]()

---

## 12.1 Retrievers & RAG Pipeline

Retrievers are responsible for finding relevant information to provide context to the LLM. Flowise implements various advanced RAG (Retrieval Augmented Generation) patterns beyond simple similarity search.

### Key Retriever Types
*   **Re-ranking:** Nodes like `CohereRerankRetriever_Retrievers` use the `CohereRerank` compressor to re-order initial search results based on semantic relevance [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:8-30]().
*   **Query Transformation:** `HydeRetriever_Retrievers` (Hypothetical Document Embeddings) generates a "fake" answer to improve vector search [packages/components/nodes/retrievers/HydeRetriever/HydeRetriever.ts:8-27](), while `RRFRetriever_Retrievers` uses `ReciprocalRankFusion` to combine results from multiple generated queries [packages/components/nodes/retrievers/RRFRetriever/RRFRetriever.ts:9-29]().
*   **Filtering:** `LLMFilterCompressionRetriever_Retrievers` uses `LLMChainExtractor` to prune irrelevant content from retrieved documents [packages/components/nodes/retrievers/LLMFilterRetriever/LLMFilterCompressionRetriever.ts:8-29]().
*   **Thresholding:** `SimilarityThresholdRetriever_Retrievers` filters results based on a minimum similarity score using `ScoreThresholdRetriever` [packages/components/nodes/retrievers/SimilarityThresholdRetriever/SimilarityThresholdRetriever.ts:6-26]().
*   **Embeddings Filter:** `EmbeddingsFilterRetriever_Retrievers` uses a document compressor (`EmbeddingsFilter`) to drop documents unrelated to the query based on a `similarityThreshold` [packages/components/nodes/retrievers/EmbeddingsFilterRetriever/EmbeddingsFilterRetriever.ts:8-28]().

### Code-to-System Mapping: Retrieval Logic
This diagram maps the internal class implementations to the logical RAG pipeline.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
    Input[""How do I reset my password?""]
    end

    subgraph "Code_Entity_Space"
    Retriever["CohereRerankRetriever_Retrievers"]
    Compressor["CohereRerank"]
    BaseRetriever["VectorStoreRetriever"]
    Utils["resolveVectorStoreOrRetriever"]
    
    Retriever -->|init| Compressor
    Retriever -->|wraps| BaseRetriever
    BaseRetriever -->|configures| Utils
    Compressor -->|calls| API["axios.post(COHERE_API_URL)"]
    end

    Input --> Retriever
```
**Sources:** [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerankRetriever.ts:8-110](), [packages/components/nodes/retrievers/CohereRerankRetriever/CohereRerank.ts:6-56](), [packages/components/nodes/vectorstores/VectorStoreUtils.ts:4-51]()

For details on specific implementations and vector store utilities, see **[Retrievers & RAG Pipeline](#12.1)**.

---

## 12.2 Output Parsers & Prompt Templates

Output parsers ensure that LLM responses adhere to specific formats, such as JSON or CSV, making them suitable for programmatic consumption or UI rendering.

### Structured Output Parsing
Flowise provides several ways to handle structured data:
1.  **Standard Parser:** The `StructuredOutputParser` class uses a `datagrid` UI to define properties and types, utilizing `jsonrepair` to handle malformed LLM outputs [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:8-84]().
2.  **List Parsers:** `CustomListOutputParser` and `CSVListOutputParser` for handling arrays of strings or comma-separated values.

### Prompt Templates
Prompt templates act as the blueprint for instructions. For instance, the `MultiQueryRetriever_Retrievers` uses a specific `defaultPrompt` to instruct the LLM to generate 3 alternative versions of a user question to overcome similarity search limitations [packages/components/nodes/retrievers/MultiQueryRetriever/MultiQueryRetriever.ts:5-20]().

For details on schema definitions and text splitting strategies, see **[Output Parsers & Prompt Templates](#12.2)**.

---

## 12.3 Caching & Moderation

Caching and Moderation nodes act as middleware for the LLM execution process to improve performance and ensure safety.

### LLM Caching
Flowise supports several caching backends to store LLM responses, reducing latency and costs:
*   **In-Memory:** `InMemoryCache` for ephemeral storage.
*   **Distributed:** Backends like Redis and Upstash are supported for persistent, shared caching. Upstash integration is represented by its branding assets in the codebase [packages/components/nodes/memory/UpstashRedisBackedChatMemory/upstash.svg:1-31]().

### Moderation
Moderation nodes intercept inputs and outputs to prevent harmful content.
*   **SimplePromptModeration:** Checks for blacklisted keywords or patterns.
*   **OpenAIModeration:** Leverages OpenAI's moderation endpoint to flag categories like hate speech or self-harm.

### Code-to-System Mapping: Output & Safety
This diagram shows how output processing and safety nodes relate to the core interfaces.

```mermaid
graph TD
    subgraph "Execution_Context"
    INode["INode Interface"]
    end

    subgraph "Processing_Nodes"
    Parser["StructuredOutputParser"]
    Repair["jsonrepair"]
    Zod["z.object(convertSchemaToZod)"]
    
    INode -->|init| Parser
    Parser -->|uses| Zod
    Parser -->|cleans output| Repair
    end
```
**Sources:** [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:8-28](), [packages/components/nodes/outputparsers/StructuredOutputParser/StructuredOutputParser.ts:75-84]()

For details on cache configuration and moderation categories, see **[Caching & Moderation](#12.3)**.

---

