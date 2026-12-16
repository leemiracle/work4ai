<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · page 5 AI Provider & Model Layer · fetched 2026-11-12 -->

# AI Provider & Model Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/provider-gateway.md

</details>



The AI Provider & Model Layer serves as the unified abstraction for interacting with heterogeneous AI services. It decouples the business logic of the novel-to-video pipeline from specific API implementations, providing a consistent interface for Large Language Models (LLMs), image generators, video synthesis engines, and voice providers. This layer is critical for ensuring flexibility, maintainability, and consistent behavior across various AI models and providers.

## Core Abstraction Architecture

The system manages multi-provider complexity through a centralized gateway and a set of JSON-based catalogs that define what each model can do and how much it costs. This ensures that the application can switch between providers (e.g., OpenAI, OpenRouter, Fal, Google, ElevenLabs, Seedance) without modifying the core workflow logic. The architecture enforces strict invariants to prevent implicit behavior, such as automatic model downgrades or unverified parameter changes, ensuring that user selections and billing are transparent and predictable [docs/architecture/modules/provider-gateway.md:17-20]().

### AI Entity Relationship
The following diagram illustrates how the system bridges the gap between high-level AI capabilities and the underlying code entities.

**AI Provider & Capability Mapping**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'High Quality Video'"]
    B["'Reasoning LLM'"]
    C["'Bilingual Prompts'"]
  end

  subgraph "Code Entity Space"
    D["ai-exec/resolveModelGatewayRoute"]
    E["standards/capabilities/image-video.catalog.json"]
    F["standards/pricing/image-video.pricing.json"]
    G["src/lib/ai-exec"]
    H["src/lib/ai-prompts"]
  end

  A -- "Validated by" --> E
  B -- "Routed via" --> D
  C -- "Managed by" --> H
  D -- "Located in" --> G
  E -- "Costed by" --> F
```
**Sources:** [src/lib/ai-exec/index.ts:1-50](), [standards/capabilities/image-video.catalog.json:1-20](), [standards/pricing/image-video.pricing.json:1-20]()

---

## Provider Gateway & Execution (ai-exec)
The `ai-exec` module provides a unified execution boundary for all AI model invocations [docs/architecture/modules/provider-gateway.md:104](). It handles the complexities of different provider protocols, offering a consistent interface for various AI tasks. This layer is responsible for managing asynchronous polling, enforcing timeouts (e.g., `PROVIDER_GENERATION_TIMEOUT_MS`, `PROVIDER_QUEUE_TIMEOUT_MS`), and ensuring that all outbound requests adhere to an allowlist of hosts. It also integrates with `llm-observe` for comprehensive instrumentation and logging of AI interactions. The gateway ensures that business logic does not directly interact with provider SDKs, maintaining strict isolation [docs/architecture/modules/provider-gateway.md:30-32]().

For details, see [Provider Gateway & Execution (ai-exec)](#5.1).

**Sources:** [docs/architecture/modules/provider-gateway.md:30-32](), [docs/architecture/modules/provider-gateway.md:104]()

---

## Provider Implementations
The `src/lib/ai-providers` directory contains the concrete implementations for various AI providers, such as OpenAI, OpenRouter, Fal, Google, ElevenLabs, and Seedance. Each provider's specific logic, constants, and options are encapsulated within its own directory [docs/architecture/modules/provider-gateway.md:33-34](). This modular approach ensures that provider-specific details do not leak into the core execution layer. Shared helper functions and a robust failure normalization mechanism are also part of this layer, ensuring consistent error handling across different providers. Provider contract tests, located in `tests/integration/provider`, validate the adherence of each implementation to the defined contracts.

For details, see [Provider Implementations](#5.2).

**Sources:** [docs/architecture/modules/provider-gateway.md:33-34]()

---

## AI Registry: Capabilities & Pricing
The `src/lib/ai-registry` module, along with `standards/capabilities` and `standards/pricing`, forms the central registry for AI models. This registry declares model capabilities, retail pricing, and supports coverage checks to ensure that requested models and features are available and correctly priced [docs/architecture/modules/provider-gateway.md:105](). It also defines platform default models and includes a conformance test suite to validate the integrity and consistency of the model declarations. This system prevents "provider guessing" and ensures that the application only presents options that the backend can actually fulfill [docs/architecture/modules/provider-gateway.md:17-20]().

For details, see [AI Registry: Capabilities & Pricing](#5.3).

**Sources:** [docs/architecture/modules/provider-gateway.md:17-20](), [docs/architecture/modules/provider-gateway.md:105]()

---

## User Credentials & Model Access
This layer manages how users access and configure AI models, including credential management and model preferences. It supports different `PROVIDER_CREDENTIAL_MODE` settings (e.g., `user-key` vs. `platform`), allowing for flexible API key storage and usage. User-provided API keys are stored securely through encryption. The `src/lib/user-api`, `model-access`, `platform-models`, and `config-service` modules collectively handle user model preferences and the API configuration UI, ensuring that model access is governed by both platform settings and user choices [docs/architecture/modules/provider-gateway.md:64-67]().

For details, see [User Credentials & Model Access](#5.4).

**Sources:** [docs/architecture/modules/provider-gateway.md:64-67]()

---

## Provider Interaction Flow
This diagram shows how a request moves from a high-level worker task through the abstraction layer to an external provider.

**Request Flow through Gateway**
```mermaid
sequenceDiagram
  participant W as Worker (e.g. analyze-novel)
  participant G as ai-exec (Gateway)
  participant R as ai-registry (Capabilities & Pricing)
  participant P as External Provider (OpenAI/Fal/Ark)

  W->>G: Request Completion (modelId, prompt)
  G->>R: Validate Capabilities & Pricing
  R-->>G: OK (resolution/tokens valid)
  G->>P: Provider-specific API Call
  P-->>G: Raw Response
  G->>G: Normalize Response
  G-->>W: Unified AI Result
```
**Sources:** [src/lib/ai-exec/index.ts:10-80](), [standards/capabilities/image-video.catalog.json:1-10]()

---

