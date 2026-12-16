<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 4 Models: LLM & Embeddings · fetched 2026-11-24 -->

# Models: LLM & Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs.yml](fern/docs.yml)
- [fern/docs/pages/providers/api-route.mdx](fern/docs/pages/providers/api-route.mdx)
- [fern/docs/pages/providers/cheaperinference.mdx](fern/docs/pages/providers/cheaperinference.mdx)
- [fern/docs/pages/providers/daoxe.mdx](fern/docs/pages/providers/daoxe.mdx)
- [fern/docs/pages/providers/opper.mdx](fern/docs/pages/providers/opper.mdx)
- [fern/docs/pages/providers/orcarouter.mdx](fern/docs/pages/providers/orcarouter.mdx)
- [fern/docs/pages/providers/overview.mdx](fern/docs/pages/providers/overview.mdx)
- [private_gpt/components/embedding/embedding_component.py](private_gpt/components/embedding/embedding_component.py)
- [private_gpt/components/llm/llm_component.py](private_gpt/components/llm/llm_component.py)
- [private_gpt/settings/settings.py](private_gpt/settings/settings.py)
- [settings.yaml](settings.yaml)

</details>



The models subsystem in PrivateGPT provides a unified abstraction layer over local inference binaries, self-hosted servers, and cloud-hosted AI gateways. It handles runtime component initialization, dynamic model discovery, factory routing, and lifecycle management for both Large Language Models (LLMs) and vector embedding models.

---

## 4.1. LLM Components & Providers

The LLM subsystem centers around `LLMComponent`, a singleton service responsible for discovering, instantiating, and managing language model instances [private_gpt/components/llm/llm_component.py:29-45](). It leverages a factory registry pattern (`LLMFactoryRegistry`) to instantiate specific underlying clients—such as custom OpenAI-compatible clients, response parsers, or cloud gateway handlers—based on configuration flags and model modes defined in `settings.yaml` [settings.yaml:118-123](). 

```mermaid
graph TD
    subgraph "Natural Language Space: Model Initialization"
      A["LLM Configuration & Settings"] --> B["LLMComponent Singleton"]
      B --> C["LLMFactoryRegistry"]
      C --> D["Custom OpenAI / Sagemaker Clients"]
    end
    subgraph "Code Entity Space"
      A_code["private_gpt/settings/settings.py:Settings"] --> B_code["private_gpt/components/llm/llm_component.py:LLMComponent"]
      B_code --> C_code["private_gpt/components/llm/factories/registry.py:LLMFactoryRegistry"]
      C_code --> D_code["private_gpt/components/llm/custom/base.py:ZylonLLM"]
    end
    A -.-> A_code
    B -.-> B_code
    C -.-> C_code
    D -.-> D_code
```
**Sources:** `private_gpt/components/llm/llm_component.py:29-45`, `settings.yaml:118-123`

For technical details on model configurations, custom provider clients, reasoning budget decorators, and prompt styles, see [LLM Components & Providers](#4.1).

---

## 4.2. Embeddings & Model Discovery

Parallel to the LLM layer, `EmbeddingComponent` manages vector embedding models via `EmbeddingRegistry` [private_gpt/components/embedding/embedding_component.py:16-30](). When auto-discovery is active, the system queries the configured endpoint's `/v1/models` route to dynamically register available embedding and completion models [private_gpt/components/embedding/embedding_component.py:32-47](). This allows PrivateGPT to automatically align vector dimensions and handle context window metadata without manual intervention.

```mermaid
graph TD
    subgraph "Natural Language Space: Embedding Discovery"
      W["OpenAI Compatible API Base"] --> X["EmbeddingComponent Auto-Discovery"]
      X --> Y["EmbeddingFactoryRegistry"]
      Y --> Z["BaseEmbedding LlamaIndex Instance"]
    end
    subgraph "Code Entity Space"
      W_code["private_gpt/settings/settings.py:openai"] --> X_code["private_gpt/components/embedding/embedding_component.py:EmbeddingComponent"]
      X_code --> Y_code["private_gpt/components/embedding/factories/factory.py:EmbeddingFactoryRegistry"]
      Y_code --> Z_code["llama_index.core.embeddings.BaseEmbedding"]
    end
    W -.-> W_code
    X -.-> X_code
    Y -.-> Y_code
    Z -.-> Z_code
```
**Sources:** `private_gpt/components/embedding/embedding_component.py:16-47`, `settings.yaml:125-129`

For technical details on embedding factories, factory registry lookups, and auto-discovery fallback behaviors, see [Embeddings & Model Discovery](#4.2).

---

## 4.3. Tokenizers & Prompt Budgeting

Prompt budgeting and token calculation rely on modular tokenizer interfaces (`TokenizerBase` and `AsyncTokenizerBase`) [private_gpt/components/llm/tokenizers/tokenizer_base.py:1-22](). When an inference server lacks a dedicated `/tokenize` endpoint (such as standard Ollama instances), PrivateGPT falls back to character-based token estimation heuristics [fern/docs/pages/providers/overview.mdx:72-80](). The prompt helper manages sliding windows, history truncation, and system prompt space reservation.

For technical implementation specifics regarding token counting fallbacks, tokenizer base classes, and prompt context window management, see [Tokenizers & Prompt Budgeting](#4.3).

---

## 4.4. Inference Provider Guides

PrivateGPT interacts natively with any OpenAI-compatible server through the `OPENAI_API_BASE` configuration variable [fern/docs/pages/providers/overview.mdx:6-10](). Supported local inference binaries and runtimes include Ollama, LM Studio, LlamaCPP Server, and vLLM [fern/docs/pages/providers/overview.mdx:16-34](). Additionally, cloud gateways such as Opper, OrcaRouter, DaoXE, and Cheaper Inference are supported out-of-the-box [fern/docs/pages/providers/overview.mdx:35-54](). Configurations also support split-server topologies where chat completions and embedding generation route to separate backend endpoints.

For step-by-step connection guides, feature compatibility matrices, and specialized gateway configuration profiles, see [Inference Provider Guides](#4.4).

---

