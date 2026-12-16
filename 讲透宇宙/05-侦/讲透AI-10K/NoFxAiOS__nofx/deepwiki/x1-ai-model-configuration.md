<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page AI Model Configuration · fetched 2026-11-19 -->

# AI Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_model.go](api/handler_ai_model.go)
- [mcp/client.go](mcp/client.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [provider/nofxos/ai500.go](provider/nofxos/ai500.go)
- [provider/nofxos/netflow.go](provider/nofxos/netflow.go)
- [store/ai_charge.go](store/ai_charge.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [trader/kucoin/trader.go](trader/kucoin/trader.go)
- [web/public/icons/claude.svg](web/public/icons/claude.svg)
- [web/public/icons/minimax.svg](web/public/icons/minimax.svg)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)

</details>



This document describes the AI model configuration system in the NOFX platform, covering the frontend user interface for provider management, model constants, icon mappings, provider API keys, custom endpoints, and the Claw402 metered wallet option.

## Overview

The AI Model Configuration system enables users to manage multiple AI providers (DeepSeek, OpenAI, Anthropic, Z.ai, etc.) and model-specific execution parameters. It supports two primary configuration paths:
1. **Standard API Providers**: Users configure their own API keys for providers like DeepSeek or custom OpenAI-compatible base URLs `[mcp/client.go:16-19]`, `[mcp/client.go:159-174]()`.
2. **Claw402 Protocol**: A pay-per-call metered AI integration using an EVM wallet (USDC on Base network) that signs requests via the `x402` payment protocol `[mcp/payment/claw402.go:82-90]`, `[mcp/payment/x402.go:184-204]()`.

Sources: `mcp/client.go:16-19]`, `mcp/payment/claw402.go:82-90]`, `mcp/payment/x402.go:184-204]()`

## System Architecture & Data Flow

The configuration subsystem bridges the React frontend interface with Go backend API handlers, safe credential filtering, and database persistence layers.

### Diagram: Frontend to Backend Data Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI_Modal["ModelConfigModal UI"]
        UserAction["User Configures API Key or Wallet"]
    end

    subgraph "CodeEntitySpace"
        MCM["web/src/components/trader/ModelConfigModal.tsx"]
        API_H["api/handler_ai_model.go handleUpdateModelConfigs"]
        REQ_STRUCT["api/handler_ai_model.go ModelConfigUpdate"]
        DB_STORE["store/AIModelStore"]
        DB_TABLE[("Database Table: ai_model_configs")]
    end

    UserAction --> UI_Modal
    UI_Modal --> MCM
    MCM -- "PUT /api/models" --> API_H
    API_H --> REQ_STRUCT
    REQ_STRUCT -- "Parsed Payload" --> DB_STORE
    DB_STORE -- "Encrypted Persistence" --> DB_TABLE
```

Sources: `web/src/components/trader/ModelConfigModal.tsx:33-100]`, `api/handler_ai_model.go:45-54]`, `api/handler_ai_model.go:121-125]`

## Model Constants, Icons & Catalog

Frontend components reference provider catalogues and brand assets defined in constants and icon modules. The `CLAW402_MODELS` array defines available pay-as-you-go models along with their input/output token pricing per 1 million tokens `[web/src/components/trader/model-constants.ts:46-130]()`.

### Supported Claw402 Catalog
| Model ID | Friendly Name | Provider | Pricing (In/Out per 1M tokens) |
| :--- | :--- | :--- | :--- |
| `gpt-6` | GPT-6 Astra | OpenAI | $12.50 / $50.00 `[web/src/components/trader/model-constants.ts:47-56]()` |
| `gpt-5.6` | GPT-5.6 Sol | OpenAI | $5.00 / $30.00 `[web/src/components/trader/model-constants.ts:57-65]()` |
| `claude-fable` | Claude Fable 5 | Anthropic | $10.00 / $50.00 `[web/src/components/trader/model-constants.ts:85-92]()` |
| `deepseek-v4-flash`| DeepSeek-V4 Flash| DeepSeek | $0.14 / $0.28 `[web/src/components/trader/model-constants.ts:103-110]()` |
| `glm-5` | GLM-5 | Z.ai | $0.60 / $2.00 `[web/src/components/trader/model-constants.ts:121-129]()` |

Brand icon assets and fallback colors are resolved dynamically via `getModelIcon` and `getModelColor` utilities `[web/src/components/common/ModelIcons.tsx:21-75]()`.

Sources: `web/src/components/trader/model-constants.ts:46-130]`, `web/src/components/common/ModelIcons.tsx:21-75]`

## Backend API & Storage Implementation

Model configurations are managed via HTTP endpoints in `api/handler_ai_model.go`. 

- `handleGetModelConfigs`: Lists configured models for a user `[api/handler_ai_model.go:57-65]`, mapping raw entries into `SafeModelConfig` structs which redact plaintext API keys and expose `has_api_key` flags along with Claw402 USDC wallet balances `[api/handler_ai_model.go:29-39]`, `[api/handler_ai_model.go:85-107]()`.
- `handleUpdateModelConfigs`: Handles multi-model updates `[api/handler_ai_model.go:121-125]`. If transport encryption is enabled via system flags (`config.Get().TransportEncryption`), payloads must arrive as wrapped AES payloads requiring server-side decryption `[api/handler_ai_model.go:135-179]()`.

Sources: `api/handler_ai_model.go:29-107]`, `api/handler_ai_model.go:121-179]`

## Claw402 Wallet Option & x402 Protocol

For users opting into the Claw402 protocol, AI inference calls are paid per-request using USDC on the Base network. 

### Diagram: Claw402 Payment & Cost Accounting Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ReqAI["Trader Requests AI Decision"]
        PayUSDC["USDC Metered Payment Execution"]
    end

    subgraph "CodeEntitySpace"
        AT_LOOP["trader/auto_trader_loop.go runCycle"]
        CLAW_CLI["mcp/payment/claw402.go Claw402Client.Call"]
        X402_SIGN["mcp/payment/x402.go SignBasePaymentHeader"]
        AI_STORE["store/ai_charge.go AIChargeStore.RecordWithCost"]
    end

    ReqAI --> AT_LOOP
    AT_LOOP -- "Calls AI Client" --> CLAW_CLI
    CLAW_CLI -- "EIP-712 Signature" --> X402_SIGN
    CLAW_CLI -- "Settled Cost USD" --> AI_STORE
```

Sources: `trader/auto_trader_loop.go:111-158]`, `mcp/payment/claw402.go:184-196]`, `mcp/payment/x402.go:184-204]`, `store/ai_charge.go:117-125]`

The `Claw402Client` validates wallet balances via `preflightBalance()` and signs EIP-712 authorization headers using `SignBasePaymentHeader` `[mcp/payment/claw402.go:184-189]`, `[mcp/payment/x402.go:184-204]()`. Actual incurred costs are recorded via `AIChargeStore` using either gateway-reported settled amounts (`X-Claw402-Settled-Usd`) or programmatic token cost estimations (`ComputeUsageCost`) `[store/ai_charge.go:76-93]`, `[store/ai_charge.go:117-125]()`.

Sources: `mcp/payment/claw402.go:184-196]`, `mcp/payment/x402.go:184-204]`, `store/ai_charge.go:76-93]`, `store/ai_charge.go:117-125]`

## Frontend Configuration UI (`ModelConfigModal`)

The `ModelConfigModal` component governs interactive creation and editing of AI models `[web/src/components/trader/ModelConfigModal.tsx:33-42]()`.

- **Step 0 (Model Selection)**: Presents available models categorized by provider `[web/src/components/trader/ModelConfigModal.tsx:183-191]()`.
- **Step 1 (Credential & Endpoint Configuration)**: Provides custom form inputs for standard API keys, base URLs, and custom model naming or specific Claw402 EVM private key inputs with live balance tracking `[web/src/components/trader/ModelConfigModal.tsx:193-205]()`.
- **Submission**: Validates and dispatches configuration payloads through `onSave` callbacks back up to the parent view `[web/src/components/trader/ModelConfigModal.tsx:88-100]()`.

Sources: `web/src/components/trader/ModelConfigModal.tsx:33-100]`, `web/src/components/trader/ModelConfigModal.tsx:183-205]`

---

