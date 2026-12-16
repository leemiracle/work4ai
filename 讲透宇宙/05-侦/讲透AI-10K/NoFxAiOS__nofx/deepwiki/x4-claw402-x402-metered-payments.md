<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Claw402 & x402 Metered Payments · fetched 2026-11-19 -->

# Claw402 & x402 Metered Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_ai_cost.go](api/handler_ai_cost.go)
- [api/handler_ai_model.go](api/handler_ai_model.go)
- [api/handler_wallet.go](api/handler_wallet.go)
- [mcp/client.go](mcp/client.go)
- [mcp/client_test.go](mcp/client_test.go)
- [mcp/payment/claw402.go](mcp/payment/claw402.go)
- [mcp/payment/claw402_test.go](mcp/payment/claw402_test.go)
- [mcp/payment/x402.go](mcp/payment/x402.go)
- [mcp/provider/gemini.go](mcp/provider/gemini.go)
- [mcp/request_builder_test.go](mcp/request_builder_test.go)
- [provider/nofxos/claw402.go](provider/nofxos/claw402.go)
- [provider/nofxos/client.go](provider/nofxos/client.go)
- [store/ai_charge.go](store/ai_charge.go)
- [store/ai_charge_test.go](store/ai_charge_test.go)
- [trader/auto_trader_loop.go](trader/auto_trader_loop.go)
- [wallet/balance_cache.go](wallet/balance_cache.go)
- [wallet/usdc.go](wallet/usdc.go)
- [web/src/components/common/ModelIcons.tsx](web/src/components/common/ModelIcons.tsx)
- [web/src/components/trader/ModelConfigModal.tsx](web/src/components/trader/ModelConfigModal.tsx)
- [web/src/components/trader/model-constants.ts](web/src/components/trader/model-constants.ts)

</details>



This page details the implementation of Claw402 and the x402 metered payment protocol in NOFX. This subsystem enables pay-as-you-go AI inference using USDC on the Base chain, handling EIP-712 signing, HTTP 402 Payment Required interception, on-chain wallet balance checks, and `ai_charge` accounting.

## Purpose and Scope

NOFX allows traders to consume high-performance LLMs (such as GPT-6, Claude Fable, DeepSeek-V4 Pro, and GLM-5) without managing traditional API accounts or monthly subscription keys. Instead, inference is billed per token via the **x402 v2 protocol** routed through `claw402.ai`. 

The scope of this document covers:
- EIP-712 payment authorization and signing (`mcp/payment/x402.go`, `mcp/payment/claw402.go`)
- HTTP 402 interception and retry state machines (`mcp/payment/x402.go`)
- Base chain USDC balance checks and low-balance event triggers (`wallet/usdc.go`, `trader/auto_trader_loop.go`)
- Cost tracking, token-usage calculations, and database accounting (`store/ai_charge.go`)

---

## Architectural Overview & Data Flow

When an auto-trader executes a decision cycle, the model request is intercepted by the payment layer if configured for Claw402.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Trading Decision Space"]
        AT[trader.AutoTrader.runCycle] -->|Builds Prompt| KE[kernel.GetFullDecisionWithStrategy]
    end

    subgraph CodeEntitySpace["Code Entity Space (mcp/payment)"]
        KE -->|Invokes AI Client| C402[payment.Claw402Client.Call]
        C402 -->|Preflight Check| BCheck[wallet.QueryUSDCBalance]
        C402 -->|HTTP Request| HTTPReq[net/http Client.Do]
        HTTPReq -->|Returns 402 Payment Required| Intercept[payment.DoX402Request]
        Intercept -->|EIP-712 Sign| Sign[payment.SignBasePaymentHeader]
        Sign -->|Sends with Authorization Header| PaidReq[Authenticated HTTP Request]
        PaidReq -->|Success Response + Settled Header| CostExtract[Claw402Client.LastCallCostUSD]
    end

    subgraph PersistenceSpace["Database Persistence Space"]
        CostExtract -->|Record Cost| ACS[store.AIChargeStore.RecordWithCost]
        ACS -->|Persists row| DB[(ai_charges table)]
    end

    style AT fill:#fff,stroke:#000,stroke-width:1px
    style C402 fill:#fff,stroke:#000,stroke-width:1px
    style ACS fill:#fff,stroke:#000,stroke-width:1px
    style DB fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `mcp/payment/claw402.go`, `mcp/payment/x402.go`, `trader/auto_trader_loop.go`, `store/ai_charge.go`*

---

## 1. EIP-712 Payment Authorization & Signing

Payment authorization relies on cryptographic signing of the `TransferWithAuthorization` EIP-712 standard for USDC on Base (`0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`).

When a request receives an HTTP `402 Payment Required` status, the header contains a Base64-encoded `X402v2PaymentRequired` JSON structure specifying the destination (`payTo`), token asset, required amount, and validity limits (`mcp/payment/x402.go`).

```mermaid
sequenceDiagram
    participant AT as AutoTrader
    participant C as Claw402Client
    participant GW as Claw402 Gateway
    participant BC as Base Chain (USDC)

    AT->>C: Call(systemPrompt, userPrompt)
    C->>BC: preflightBalance()
    BC-->>C: Returns USDC Balance
    C->>GW: HTTP POST /api/v1/ai/...
    GW-->>C: HTTP 402 Payment Required (X402v2PaymentRequired)
    C->>C: SignBasePaymentHeader (EIP-712)
    C->>GW: HTTP POST with X-402-Payment Header
    GW-->>C: HTTP 200 OK (with X-Claw402-Settled-Usd)
    C-->>AT: Returns LLM Response String
```
*Sources: `mcp/payment/claw402.go`, `mcp/payment/x402.go`, `wallet/usdc.go`*

The client decodes the header and signs the payment payload using the trader's configured EVM private key:
- File & Line References: `mcp/payment/x402.go`, `mcp/payment/claw402.go`
- Key Functions: `SignBasePaymentHeader`, `MakeClaw402SignFunc`, `SignX402Payment`

---

## 2. 402 Interception & Retry State Machine

The x402 transport layer manages automatic retries upon receiving payment challenges or transient gateway errors (`mcp/payment/x402.go`).

| Parameter / Constant | Value | Description |
| :--- | :--- | :--- |
| `X402MaxPaymentRetries` | `5` | Maximum payment/request retry attempts |
| `X402RetryBaseWait` | `3 * time.Second` | Base backoff duration between retry cycles |
| `X402Timeout` | `5 * time.Minute` | HTTP client timeout for large inference responses |
| `X402SettledUSDHeader` | `"X-Claw402-Settled-Usd"` | Response header carrying the final settled cost |

- File & Line References: `mcp/payment/x402.go`
- Key Functions: `doInitialX402Request`, `isRetryableInitialX402Status`, `X402DecodeHeader`

---

## 3. Wallet Balance Checks & Preflight Safety

Before firing inference requests, `Claw402Client` performs a preflight balance check against the Base RPC endpoint (`https://mainnet.base.org`) via raw JSON-RPC `eth_call` for `balanceOf` (`wallet/usdc.go`).

```mermaid
graph TD
    Start([Preflight Check]) --> Query[wallet.QueryUSDCBalance]
    Query --> CheckRPC{RPC Success?}
    CheckRPC -->|No| Err[Return Balance Query Error]
    CheckRPC -->|Yes| Compare{Balance >= Estimated Cost?}
    Compare -->|No| Insufficient[Raise payment.ErrInsufficientFunds]
    Compare -->|Yes| Proceed([Proceed with AI Call])

    style Start fill:#fff,stroke:#000,stroke-width:1px
    style Proceed fill:#fff,stroke:#000,stroke-width:1px
    style Insufficient fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `wallet/usdc.go`, `mcp/payment/claw402.go`*

- **Safety Multipliers**: Reasoner models (e.g., `deepseek-reasoner`) utilize a `preflightReasonerSafetyMultiplier` of `4.0` compared to standard models (`1.5`) due to extended chain-of-thought token generation (`mcp/payment/claw402.go`).
- **Insufficient Funds Handling**: If the wallet balance falls below the threshold, `ErrInsufficientFunds` is raised, triggering safe mode or marking the AI wallet empty in the auto-trader loop (`trader/auto_trader_loop.go`).

---

## 4. `ai_charge` Accounting & Cost Resolution

Every completed AI inference cycle is recorded in the database via `AIChargeStore` (`store/ai_charge.go`).

### Cost Calculation Strategy
1. **Gateway Settled Header**: Non-streaming responses return `X-Claw402-Settled-Usd`.
2. **Token Usage Estimation**: On SSE (Server-Sent Events) streaming responses where headers flush before token counts are finalized, cost is computed via `ComputeUsageCost` using gateway pricing constants (input/output cost per 1M tokens with `uptoSafetyMargin` of `1.15`) (`store/ai_charge.go`).
3. **Fallback Price Catalog**: If neither is present, fallback lookup uses `GetModelPrice` (`store/ai_charge.go`).

- File & Line References: `store/ai_charge.go`, `trader/auto_trader_loop.go`
- Key Structs: `AICharge`, `AIChargeStore`, `TokenUsage` (`mcp/client.go`)

---

## Sources

- `mcp/client.go`
- `mcp/payment/claw402.go`
- `mcp/payment/x402.go`
- `web/src/components/trader/ModelConfigModal.tsx`
- `trader/auto_trader_loop.go`
- `web/src/components/trader/model-constants.ts`
- `store/ai_charge.go`
- `api/handler_ai_model.go`
- `wallet/usdc.go`
- `provider/nofxos/claw402.go`

---

