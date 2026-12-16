<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 6 AI Model Integrations · fetched 2026-11-19 -->

# AI Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0/configs/embeddings/base.py](mem0/configs/embeddings/base.py)
- [mem0/configs/llms/azure.py](mem0/configs/llms/azure.py)
- [mem0/configs/llms/base.py](mem0/configs/llms/base.py)
- [mem0/configs/llms/openai.py](mem0/configs/llms/openai.py)
- [mem0/embeddings/aws_bedrock.py](mem0/embeddings/aws_bedrock.py)
- [mem0/embeddings/azure_openai.py](mem0/embeddings/azure_openai.py)
- [mem0/embeddings/base.py](mem0/embeddings/base.py)
- [mem0/embeddings/openai.py](mem0/embeddings/openai.py)
- [mem0/llms/azure_openai.py](mem0/llms/azure_openai.py)
- [mem0/llms/azure_openai_structured.py](mem0/llms/azure_openai_structured.py)
- [mem0/llms/base.py](mem0/llms/base.py)
- [mem0/llms/openai.py](mem0/llms/openai.py)
- [tests/embeddings/test_aws_bedrock_embeddings.py](tests/embeddings/test_aws_bedrock_embeddings.py)
- [tests/embeddings/test_azure_openai_embeddings.py](tests/embeddings/test_azure_openai_embeddings.py)
- [tests/embeddings/test_openai_embeddings.py](tests/embeddings/test_openai_embeddings.py)
- [tests/llms/test_azure_openai.py](tests/llms/test_azure_openai.py)
- [tests/llms/test_azure_openai_structured.py](tests/llms/test_azure_openai_structured.py)
- [tests/llms/test_openai.py](tests/llms/test_openai.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the AI model integration layer in `mem0`, which encompasses Large Language Models (LLMs), embedding providers, and rerankers. These integrations power core memory functions such as fact extraction, conflict resolution, entity linking, and semantic search. 

For detailed provider breakdowns, configuration parameters, and implementation specifics, refer to the child pages:
- [LLM Providers](#6.1) — Covers 18+ LLM providers including OpenAI, Anthropic, AWS Bedrock, Ollama, and LiteLLM.
- [LLM Configuration](#6.2) — Explains `BaseLlmConfig` [mem0/configs/llms/base.py:7-29](), `LlmConfig`, tool calling, structured outputs, and parameter mapping for reasoning models [mem0/llms/base.py:109-126]().
- [Embedding Providers](#6.3) — Covers embedding providers such as OpenAI, HuggingFace, Gemini, FastEmbed, AWS Bedrock [mem0/embeddings/aws_bedrock.py:16-53](), and LM Studio.
- [Embeddings Configuration](#6.4) — Explains `BaseEmbedderConfig` [mem0/configs/embeddings/base.py:9-43](), `EmbedderConfig`, dimensions, and task-specific configurations.
- [Reranking](#6.5) — Documents reranker providers like Cohere, Zero Entropy, and transformer-based models.

Sources: `[mem0/configs/llms/base.py:7-29]`, `[mem0/llms/base.py:109-126]`, `[mem0/configs/embeddings/base.py:9-43]`, `[mem0/embeddings/aws_bedrock.py:16-53]()`

## LLM Integrations

The LLM layer handles natural language generation tasks for memory operations, such as extracting memories from conversational turns, summarizing facts, and resolving conflicts. Providers are validated and instantiated dynamically via configuration objects, with special handling for reasoning models (e.g., OpenAI o1/o3/GPT-5 series) that manage parameters like `reasoning_effort` and `max_completion_tokens` [mem0/llms/base.py:38-95]().

### LLM Integration Pipeline
Title: LLM Integration Pipeline Bridging Configuration to Implementation
```mermaid
graph TB
    UserConfig["User Config Dictionary"] --> LlmConfigClass["LlmConfig (mem0/configs/llms/base.py)"]
    LlmConfigClass --> ValidateFunc["_validate_config (mem0/llms/base.py)"]
    ValidateFunc --> BaseLlmConfigClass["BaseLlmConfig (mem0/configs/llms/base.py)"]
    BaseLlmConfigClass --> LLMBaseClass["LLMBase (Abstract) (mem0/llms/base.py)"]
    LLMBaseClass --> OpenAILLMClass["OpenAILLM (mem0/llms/openai.py)"]
    LLMBaseClass --> AzureOpenAILLMClass["AzureOpenAILLM (mem0/llms/azure_openai.py)"]
    LLMBaseClass --> AzureOpenAIStructuredLLMClass["AzureOpenAIStructuredLLM (mem0/llms/azure_openai_structured.py)"]
```
Sources: `[mem0/configs/llms/base.py:7-29]`, `[mem0/llms/base.py:7-37]`, `[mem0/llms/openai.py:14-38]`, `[mem0/llms/azure_openai.py:17-40]`, `[mem0/llms/azure_openai_structured.py:16-18]`

For full provider listings, capability matrices, and advanced tool-calling behavior, see [LLM Providers](#6.1). For configuration dictionaries and parameter precedence rules, see [LLM Configuration](#6.2).

Sources: `[mem0/llms/openai.py:55-150]`, `[mem0/llms/azure_openai.py:123-166]()`

## Embedding Integrations

Embedding providers convert raw textual memories and queries into dense vector representations suitable for vector similarity search. The embedding subsystem supports local execution via Ollama/FastEmbed/LM Studio as well as cloud providers like OpenAI `[mem0/embeddings/openai.py:11-36]()`, Azure `[mem0/embeddings/azure_openai.py:13-43]()`, and AWS Bedrock `[mem0/embeddings/aws_bedrock.py:16-53]()`.

### Embedding Integration Pipeline
Title: Embedding Integration Pipeline Bridging Configuration to Implementation
```mermaid
graph TB
    UserEmbedConfig["User Embedder Dictionary"] --> EmbedderConfigClass["BaseEmbedderConfig (mem0/configs/embeddings/base.py)"]
    EmbedderConfigClass --> EmbeddingBaseClass["EmbeddingBase (Abstract)"]
    EmbeddingBaseClass --> OpenAIEmbedClass["OpenAIEmbedding (mem0/embeddings/openai.py)"]
    EmbeddingBaseClass --> AzureOpenAIEmbedClass["AzureOpenAIEmbedding (mem0/embeddings/azure_openai.py)"]
    EmbeddingBaseClass --> AWSBedrockEmbedClass["AWSBedrockEmbedding (mem0/embeddings/aws_bedrock.py)"]
```
Sources: `[mem0/configs/embeddings/base.py:9-43]`, `[mem0/embeddings/openai.py:11-36]`, `[mem0/embeddings/azure_openai.py:13-43]`, `[mem0/embeddings/aws_bedrock.py:16-53]()`

For comprehensive lists of supported embedders across Python and TypeScript, see [Embedding Providers](#6.3). For model-specific parameters like `embedding_dims`, task types, and custom endpoints, see [Embeddings Configuration](#6.4).

Sources: `[mem0/embeddings/openai.py:37-81]`, `[mem0/embeddings/aws_bedrock.py:60-110]()`

## Reranking

Reranking models refine the initial candidate set returned by vector or keyword searches before returning results to the client. This ensures that the most contextually relevant memories take precedence.

For documentation on available reranking providers (such as Cohere and Zero Entropy), custom prompts, and fallback `top_k` behaviour, see [Reranking](#6.5).

Sources: `[mem0/configs/llms/base.py:7-29]`

---

