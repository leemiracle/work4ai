<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Supported AI Providers · fetched 2026-11-19 -->

# Supported AI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_model.go](api/handler_ai_model.go)
- [mcp/client.go](mcp/client.go)
- [mcp/config.go](mcp/config.go)
- [mcp/context_guard.go](mcp/context_guard.go)
- [mcp/context_guard_test.go](mcp/context_guard_test.go)
- [mcp/logger.go](mcp/logger.go)
- [mcp/options.go](mcp/options.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [mcp/provider/minimax.go](mcp/provider/minimax.go)
- [mcp/providers.go](mcp/providers.go)
- [store/ai_charge.go](store/ai_charge.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)

</details>



## Purpose and Scope

This page documents the AI providers and models supported by NOFX, including DeepSeek, OpenAI, Claude, Qwen, Gemini, Grok, Kimi, MiniMax, and custom endpoints. It covers provider registration within the `mcp/provider` package, the underlying Model Context Protocol (`mcp`) architecture, and decentralized pay-as-you-go inference via the `claw402` and `x402` payment protocols.

---

## Provider Architecture & Registration

NOFX abstracts AI interactions through the `mcp` package and delegates provider implementations to the `mcp/provider` package [mcp/payment/claw402.go:11-12](), [mcp/provider/gemini.go:1-6](). Providers register themselves using an initialization pattern (`init()`) that maps provider keys to client option constructors.

**Diagram: Provider Registration and Client Initialization Topology**

```mermaid
graph TB
    subgraph "Registry_Space"
        Register["mcp.RegisterProvider<br/>(mcp/providers.go)"]
        ClawInit["init() in claw402.go<br/>(mcp/payment/claw402.go)"]
        GeminiInit["init() in gemini.go<br/>(mcp/provider/gemini.go)"]
    end

    subgraph "Execution_Space"
        NewClient["mcp.NewClient()<br/>(mcp/client.go)"]
        Config["mcp.Config<br/>(mcp/config.go)"]
        ClientStruct["mcp.Client<br/>(mcp/client.go)"]
        Hooks["mcp.ClientHooks Interface<br/>(mcp/client.go)"]
    end

    ClawInit -->|"Registers claw402"| Register
    GeminiInit -->|"Registers gemini"| Register
    NewClient -->|"Reads"| Config
    NewClient -->|"Instantiates"| ClientStruct
    ClientStruct -->|"Binds Hooks"| Hooks
```

**Sources:** [mcp/client.go:69-157](), [mcp/payment/claw402.go:76-80](), [mcp/provider/gemini.go:14-18](), [mcp/config.go:13-38]()

---

## Supported Standard Providers & Models

Standard providers adhere to OpenAI-compatible chat completion formats and accept static API keys configured via the frontend [web/src/components/trader/ModelConfigModal.tsx:33-100]() or backend configuration [api/handler_ai_model.go:121-180]().

| Provider Name | Default Model | Base URL / Endpoint Reference |
|---------------|---------------|-------------------------------|
| **DeepSeek** | `deepseek-chat` | `https://api.deepseek.com` |
| **Qwen** | `qwen3-max` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| **OpenAI** | `gpt-5.2` | `https://api.openai.com/v1` |
| **Claude** | `claude-opus-4-6` | `https://api.anthropic.com/v1` |
| **Gemini** | `gemini-3.1-pro` | `https://generativelanguage.googleapis.com/v1beta/openai` [mcp/provider/gemini.go:10-11]() |
| **Grok** | `grok-beta` | `https://api.x.ai/v1` |
| **Kimi** | `kimi-k1.5` | `https://api.moonshot.cn/v1` |
| **MiniMax** | `MiniMax-M2.7` | `https://api.minimax.io/v1` |

**Sources:** [mcp/provider/gemini.go:9-12](), [web/src/components/trader/ModelConfigModal.tsx:33-100](), [web/src/components/common/ModelIcons.tsx:8-19]()

---

## Claw402 & x402 Metered Payments

For pay-as-you-go inference without static subscription keys, NOFX integrates with `claw402` using the `x402` v2 USDC payment protocol on Base [mcp/payment/claw402.go:82-89](), [mcp/payment/x402.go:131-137](). The client signs an EIP-712 `TransferWithAuthorization` payload using an agent EVM private key [mcp/payment/x402.go:182-204]().

**Diagram: AI Decision Cycle & x402 Execution Flow**

```mermaid
sequenceDiagram
    participant AutoTrader as AutoTrader<br/>(trader/auto_trader_loop.go)
    participant Kernel as kernel.GetFullDecisionWithStrategy<br/>(kernel/)
    participant Client as mcp.Client<br/>(mcp/client.go)
    participant ClawClient as Claw402Client<br/>(mcp/payment/claw402.go)
    participant Gateway as x402 Payment Gateway

    AutoTrader->>Kernel: Request AI Analysis (ctx)
    Kernel->>Client: CallWithMessages()
    Client->>ClawClient: Call()
    ClawClient->>ClawClient: preflightBalance()
    ClawClient->>Gateway: Initial HTTP POST /api/v1/ai/...
    Gateway-->>ClawClient: 402 Payment Required + Header
    ClawClient->>ClawClient: signPayment() [EIP-712]
    ClawClient->>Gateway: Request + Authorization Header
    Gateway-->>ClawClient: AI Response Stream (SSE)
    ClawClient-->>Client: Result string & usage metrics
    Client-->>AutoTrader: Parsed AI Decision
```

**Key Execution Mechanics:**
- **Preflight Validation:** Before initiating calls, `preflightBalance()` verifies that the configured wallet holds sufficient USDC to cover estimated tokens, applying a safety multiplier (e.g., `4.0x` for reasoner models) [mcp/payment/claw402.go:17-33](), [mcp/payment/claw402.go:185-189]().
- **Cost Accounting:** Token usage is tracked via `TokenUsage` callbacks and recorded in the database through `store.AIChargeStore` [mcp/client.go:44-66](), [store/ai_charge.go:109-125]().

**Sources:** [trader/auto_trader_loop.go:111-158](), [mcp/payment/claw402.go:17-197](), [mcp/payment/x402.go:131-204](), [store/ai_charge.go:109-125]()

---

## Custom Endpoints & Client Configuration

Users can connect to self-hosted models (such as local vLLM, Ollama, or private OpenAI-compatible gateways) by configuring a custom provider [mcp/client.go:16-16]().

### Configuration Parameters
- **API Key:** Passed via Bearer authentication headers [mcp/client.go:223-225]().
- **Base URL:** The target API URL. If the URL string terminates with a `#` character, the client disables automatic appending of `/chat/completions` and submits requests directly to the full URL (`UseFullURL = true`) [mcp/client.go:164-171]().
- **Model Name:** The arbitrary string identifier expected by the upstream server [mcp/client.go:173-174]().

**Sources:** [mcp/client.go:16-19](), [mcp/client.go:159-174](), [mcp/client.go:223-225]()

---

## Security, Encryption, and Safe Model Retrieval

Model configurations—particularly API keys and EVM private keys—undergo strict cryptographic handling:
- **Transport Encryption:** When `TransportEncryption` is active, payloads sent to `handleUpdateModelConfigs` must be encrypted as an RSA-wrapped `EncryptedPayload` [api/handler_ai_model.go:144-179]().
- **Safe Retrieval:** The backend exposes model settings through `SafeModelConfig`, which redacts plaintext secrets while exposing boolean flags (`has_api_key`) and derived balances for Web3 wallets (`BalanceUSDC`) [api/handler_ai_model.go:28-40](), [api/handler_ai_model.go:80-107]().

**Sources:** [api/handler_ai_model.go:28-119](), [api/handler_ai_model.go:144-179]()

---

