<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 3 AI Gateway & Media Generation · fetched 2026-11-19 -->

# AI Gateway & Media Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/intelligence/sif_agents.py](backend/services/intelligence/sif_agents.py)
- [backend/services/intelligence/sif_singleton_cleanup.py](backend/services/intelligence/sif_singleton_cleanup.py)
- [backend/services/intelligence/txtai_service.py](backend/services/intelligence/txtai_service.py)
- [backend/services/llm_providers/huggingface_provider.py](backend/services/llm_providers/huggingface_provider.py)
- [backend/services/llm_providers/huggingface_provider_clean.py](backend/services/llm_providers/huggingface_provider_clean.py)
- [backend/services/llm_providers/main_text_generation.py](backend/services/llm_providers/main_text_generation.py)
- [backend/services/llm_providers/routing_policy.py](backend/services/llm_providers/routing_policy.py)
- [backend/services/llm_providers/tenant_provider_config.py](backend/services/llm_providers/tenant_provider_config.py)
- [backend/services/product_marketing/personalization_service.py](backend/services/product_marketing/personalization_service.py)
- [backend/tests/test_sif_singleton_cleanup.py](backend/tests/test_sif_singleton_cleanup.py)
- [backend/utils/logger_utils.py](backend/utils/logger_utils.py)
- [frontend/src/services/contentPlanningOrchestrator.ts](frontend/src/services/contentPlanningOrchestrator.ts)

</details>



## Purpose and Scope

The AI Gateway & Media Generation module abstracts all Large Language Model (LLM), image, video, and audio generation across multiple external AI providers (such as Google Gemini, Hugging Face Inference Providers, and Wavespeed). It handles tenant-specific provider configuration, fallback sequences, structured JSON validation, and error classification. 

This is a **parent page**. Detailed technical implementations are delegated to the following child pages:
- [Text Generation & Provider Routing](#3.1) — Covers `llm_text_gen`, provider integrations, tenant configuration, routing policies, and circuit breakers.
- [Image Generation & Image Studio](#3.2) — Covers image providers, studios, transformations, and the asset library.
- [Video, Audio & Dubbing Pipelines](#3.3) — Covers Wavespeed media generation, video handlers, translation/dubbing services, and storage paths.

---

### Architecture Overview: Gateway to Code Entities

The diagram below maps high-level user content requests ("Natural Language Space") to the corresponding backend routing and provider code entities ("Code Entity Space").

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TextContentGeneration"]
        B["ImagePhotoshootRequest"]
        C["VideoSpeechGeneration"]
    end

    subgraph "CodeEntitySpace"
        D["llm_text_gen\nbackend/services/llm_providers/main_text_generation.py"]
        E["TenantProviderConfigResolver\nbackend/services/llm_providers/tenant_provider_config.py"]
        F["huggingface_text_response\nbackend/services/llm_providers/huggingface_provider.py"]
        G["RoutingPolicy\nbackend/services/llm_providers/routing_policy.py"]
    end

    A --> D
    D --> E
    E --> G
    D --> F

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Natural Language requests mapped to ALwrity AI gateway code entities.*

Sources: `backend/services/llm_providers/main_text_generation.py:40-150` [backend/services/llm_providers/main_text_generation.py:40-150](), `backend/services/llm_providers/tenant_provider_config.py:20-86` [backend/services/llm_providers/tenant_provider_config.py:20-86](), `backend/services/llm_providers/huggingface_provider.py:168-195` [backend/services/llm_providers/huggingface_provider.py:168-195](), `backend/services/llm_providers/routing_policy.py:1-30` [backend/services/llm_providers/routing_policy.py:1-30]().

---

## 3.1 Text Generation & Provider Routing

The text generation gateway coordinates prompt execution, model parameter configuration (temperature, max tokens, top-p), and multi-provider fallbacks. The primary entrypoint function `llm_text_gen` inspects environment variables (`GPT_PROVIDER`, `TEXTGEN_AI_MODELS`) or invokes the tenant provider configuration resolver to select the appropriate model and upstream API [backend/services/llm_providers/main_text_generation.py:40-145]().

For deep dives into model mappings, structured JSON schemas, retry logic, and strict-mode circuit breakers, see **[Text Generation & Provider Routing](#3.1)**.

Sources: `backend/services/llm_providers/main_text_generation.py:40-157` [backend/services/llm_providers/main_text_generation.py:40-157](), `backend/services/llm_providers/huggingface_provider.py:163-195` [backend/services/llm_providers/huggingface_provider.py:163-195]().

---

## 3.2 Image Generation & Image Studio

Image generation leverages dedicated provider integrations (such as Stability, Wavespeed, and FLUX variants) to support workflows like product photoshoots, image editing, upscaling, face swapping, and visual style transformations. The personalization service (`PersonalizationService`) bridges onboarding user data and brand colors to automatically supply default prompt knobs for studio requests [backend/services/product_marketing/personalization_service.py:109-136]().

For detailed service structures, route handlers, and asset library management, see **[Image Generation & Image Studio](#3.2)**.

Sources: `backend/services/product_marketing/personalization_service.py:109-151` [backend/services/product_marketing/personalization_service.py:109-151](), `backend/services/llm_providers/tenant_provider_config.py:51-60` [backend/services/llm_providers/tenant_provider_config.py:51-60]().

---

## 3.3 Video, Audio & Dubbing Pipelines

Multimedia rendering handles speech generation, avatar video creation, translation, and audio dubbing. These handlers rely on Wavespeed and Hugging Face pipelines (such as `tencent/HunyuanVideo` or `minimax-speech-02-hd`) configured through the provider resolver to output high-resolution media artifacts [backend/services/llm_providers/tenant_provider_config.py:56-59]().

For background rendering queues, file storage structures, and studio handlers, see **[Video, Audio & Dubbing Pipelines](#3.3)**.

Sources: `backend/services/llm_providers/tenant_provider_config.py:56-59` [backend/services/llm_providers/tenant_provider_config.py:56-59]().

---

## Provider Abstraction & Multi-Tenant Resolution

The AI Gateway decouples business logic from specific API credentials through `TenantProviderConfigResolver` [backend/services/llm_providers/tenant_provider_config.py:20-24](). When a generation task is invoked, the resolver queries tenant-specific API keys stored in the database, falling back to global environment defaults if no tenant key is found [backend/services/llm_providers/tenant_provider_config.py:88-99]().

```mermaid
graph TD
    subgraph "ResolutionProcess"
        H["resolve(modality, user_id)\nbackend/services/llm_providers/tenant_provider_config.py"]
        I["_get_tenant_key_from_db"]
        J["_get_key_from_env"]
        K["TenantProviderConfig"]
    end

    H --> I
    I -->|Found| K
    I -->|Not Found| J
    J --> K

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Tenant provider configuration resolution flow.*

Sources: `backend/services/llm_providers/tenant_provider_config.py:61-100` [backend/services/llm_providers/tenant_provider_config.py:61-100]().

---

