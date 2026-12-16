<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · extra page Account Pool, RPC & Credits · fetched 2026-12-01 -->

# Account Pool, RPC & Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/standalone/channels/business.mjs](packages/standalone/channels/business.mjs)
- [scripts/_render-probe.mjs](scripts/_render-probe.mjs)
- [scripts/auto-checkin-tick-test.mjs](scripts/auto-checkin-tick-test.mjs)
- [scripts/channel-credits-rpc-test.mjs](scripts/channel-credits-rpc-test.mjs)
- [scripts/channel-credits-ui-test.mjs](scripts/channel-credits-ui-test.mjs)
- [scripts/channel-model-actions-test.mjs](scripts/channel-model-actions-test.mjs)
- [scripts/channel-pack-test.mjs](scripts/channel-pack-test.mjs)
- [scripts/channel-pr-fixes-test.mjs](scripts/channel-pr-fixes-test.mjs)
- [scripts/channel-storage-compat-test.mjs](scripts/channel-storage-compat-test.mjs)
- [scripts/qoder-effort-order-test.mjs](scripts/qoder-effort-order-test.mjs)
- [vendor/channel-pack/pack.js](vendor/channel-pack/pack.js)
- [vendor/channel-pack/src/account-pool.ts](vendor/channel-pack/src/account-pool.ts)
- [vendor/channel-pack/src/account-probe.ts](vendor/channel-pack/src/account-probe.ts)
- [vendor/channel-pack/src/auto-checkin.ts](vendor/channel-pack/src/auto-checkin.ts)
- [vendor/channel-pack/src/backup.ts](vendor/channel-pack/src/backup.ts)
- [vendor/channel-pack/src/badge-subscription.ts](vendor/channel-pack/src/badge-subscription.ts)
- [vendor/channel-pack/src/channel-pack-rpc.ts](vendor/channel-pack/src/channel-pack-rpc.ts)
- [vendor/channel-pack/src/channel-pack-store.ts](vendor/channel-pack/src/channel-pack-store.ts)
- [vendor/channel-pack/src/cline-auth.ts](vendor/channel-pack/src/cline-auth.ts)
- [vendor/channel-pack/src/index.ts](vendor/channel-pack/src/index.ts)
- [vendor/channel-pack/src/openai-gateway/stream.ts](vendor/channel-pack/src/openai-gateway/stream.ts)
- [vendor/channel-pack/src/qoder-adapter.ts](vendor/channel-pack/src/qoder-adapter.ts)
- [vendor/channel-pack/src/types.ts](vendor/channel-pack/src/types.ts)

</details>



## Purpose and Scope

This section covers the core runtime management layers of the vendored Channel Pack plugin within the `dsh-our-free-model` architecture (`vendor/channel-pack/src/`) [vendor/channel-pack/src/index.ts:1-75](). Specifically, it details the `/api/channel-pack` Remote Procedure Call (RPC) surface, the `AccountPool` multi-account rotation engine, credential reference binding, token ledger accounting, automated daily check-ins, credit balance aggregation, and supporting infrastructure like backup/export and captcha carriers.

---

## 1. Channel Pack RPC Architecture & Methods

The Channel Pack exposes an HTTP management API mounted at `/api/channel-pack` using DSH's connection routing mechanism (`connection.fetch.register`) [vendor/channel-pack/src/channel-pack-rpc.ts:1-17](). The dispatcher routes requests based on method strings covering account management, credits, model configurations, backups, and captcha supply.

### Core RPC Method Dispatch Table

| Method Namespace | Handled Actions | Code Implementation Reference |
|------------------|-----------------|-------------------------------|
| `account.*` | `account.list`, `account.create`, `account.update`, `account.delete`, `account.reorder`, `account.refresh`, `account.retest`, `account.test`, `account.reset` | [vendor/channel-pack/src/channel-pack-rpc.ts:1-180]() |
| `credits.*` | `credits.status`, `credits.claimAll`, `credits.balances` | [vendor/channel-pack/src/channel-pack-rpc.ts:1-170]() |
| `model.*` | `model.list`, `model.setDisabled`, `model.setAllDisabled` | [vendor/channel-pack/src/channel-pack-rpc.ts:1-180]() |
| `backup.*` | `backup.export`, `backup.import`, `backup.status` | [vendor/channel-pack/src/channel-pack-rpc.ts:1-130]() |
| `captcha.*` | `captcha.demand`, `captcha.carrierUrl`, `captcha.contribute` | [vendor/channel-pack/src/channel-pack-rpc.ts:100-105]() |

```mermaid
graph TD
  Client["Client UI (client.js)"] -->|POST /api/channel-pack| Dispatcher["registerChannelPackRpc (channel-pack-rpc.ts)"]
  Dispatcher -->|Account Actions| AP["AccountPool"]
  Dispatcher -->|Credit / Claim| Credits["credits.ts & Provider Check-in"]
  Dispatcher -->|Backup / Restore| Backup["backup.ts"]
  Dispatcher -->|Captcha Supply| Captcha["captcha-supply.ts"]
```
*Sources: [vendor/channel-pack/src/channel-pack-rpc.ts:1-17](), [vendor/channel-pack/src/index.ts:25-35]()*

---

## 2. Account Pool & Credential References

The `AccountPool` manages lifecycle state, priorities, and rotation policies across multi-account provider endpoints.

### Credential Binding Architecture

Accounts are stored as lightweight index entries within state files (`channel-pack/state.json`) via `ProviderAccountEntry`, while sensitive secrets are decoupled and resolved dynamically through the host credential subsystem (`ctx.credentials`) [vendor/channel-pack/src/types.ts:20-79]().

```typescript
export interface ProviderAccountEntry {
  id: string
  provider: string
  nickname: string
  enabled: boolean
  credentialRef: string
  createdAt: number
  expiresAt?: number
  refreshable: boolean
  modelRateLimits?: Record<string, number>
}
```
*Sources: [vendor/channel-pack/src/types.ts:20-38]()*

```mermaid
graph LR
  PAE["ProviderAccountEntry (state.json)"] -->|credentialRef| Creds["ctx.credentials.resolve()"]
  Creds -->|Secret Payload| Upstream["Provider Upstream API"]
  PAE -->|enabled: true| Pool["AccountPool Candidate Queue"]
```
*Sources: [vendor/channel-pack/src/types.ts:20-38](), [scripts/channel-credits-rpc-test.mjs:8-12]()*

*Sources: [vendor/channel-pack/src/types.ts:20-79](), [scripts/channel-credits-rpc-test.mjs:8-12]()*

---

## 3. Token Ledger & Usage Metrics

Usage and token consumption metrics are tracked through the token ledger persistence layer [vendor/channel-pack/src/token-ledger.ts:1-90]().

- **Ledger Storage**: Tracks daily token usage stats across model rows and historical windows (`readTokenLedger`, `readTokenLedgerDayMap`, `TOKEN_LEDGER_HISTORY_MAX_DAYS`) [vendor/channel-pack/src/token-ledger.ts:87-90]().
- **Integration**: The runtime attaches a token ledger store during initialization via `attachTokenLedgerStore` and records active metrics through `reportLedgerAccount` [vendor/channel-pack/src/index.ts:33-36]().

*Sources: [vendor/channel-pack/src/index.ts:32-36](), [vendor/channel-pack/src/token-ledger.ts:87-90]()*

---

## 4. Auto Check-In & Credit Balances

### Automated Check-In Mechanism

The automated check-in service (`vendor/channel-pack/src/auto-checkin.ts`) periodically triggers claims for providers supporting point accumulation or daily login bonuses.

- **Delay & Timing**: Defaults to a 30-second post-startup delay (`AUTO_CHECKIN_DELAY_MS`) to prevent resource contention during initialization and allow credential refresh loops to settle [vendor/channel-pack/src/auto-checkin.ts:16-28]().
- **Timezone Safety**: Dates are evaluated using UTC+8 arithmetic mapping (`utc8DateString`) to prevent drift across local system timezone changes [vendor/channel-pack/src/auto-checkin.ts:159-168]().
- **State Persistence**: Stored independently in `auto-checkin.json` to prevent state loss during shared multi-profile workspace switches [vendor/channel-pack/src/auto-checkin.ts:38-43]().

### Credit Balance Aggregation

The `credits.balances` RPC endpoint collects credit health across all configured accounts by querying provider-specific modules (e.g., Qoder, Trae, Loomy, Minimax, LobsterAI, ZCode, Gemini) [scripts/channel-credits-rpc-test.mjs:6-54](). Failed or missing credentials yield explicit error descriptions per account rather than zero-balance fabrications [scripts/channel-credits-rpc-test.mjs:57-60]().

```mermaid
sequenceDiagram
  participant Client as Client UI
  participant RPC as channel-pack-rpc.ts
  participant Creds as ctx.credentials
  participant Upstream as Provider API

  Client->>RPC: POST /api/channel-pack {method: "credits.balances"}
  RPC->>Creds: resolve(credentialRef)
  Creds-->>RPC: Token / Secrets
  RPC->>Upstream: Fetch Credit Balance / Quota
  Upstream-->>RPC: Raw Balance Payload
  RPC-->>Client: RpcCreditsBalancesResponse
```
*Sources: [vendor/channel-pack/src/channel-pack-rpc.ts:1-170](), [scripts/channel-credits-rpc-test.mjs:48-54]()*

*Sources: [vendor/channel-pack/src/auto-checkin.ts:1-168](), [scripts/channel-credits-rpc-test.mjs:4-70]()*

---

## 5. Backup, Export & Captcha Supply

- **Backup and Export**: Handled via `exportBackup` and `importBackup` implementations in `backup.ts`, allowing users to serialize and restore account pools, state configs, and credentials safely [vendor/channel-pack/src/backup.ts:1-125]().
- **Captcha Carrier**: Facilitates verification flows (such as ZCode login steps requiring external carrier pages) via `captchaDemand`, `putSuppliedParam`, and internal carrier server routes (`src/zcode-carrier-page.ts`, `src/captcha-carrier-server.ts`) [vendor/channel-pack/src/channel-pack-rpc.ts:12-16](), [vendor/channel-pack/src/captcha-supply.ts:1-105]().

*Sources: [vendor/channel-pack/src/channel-pack-rpc.ts:10-16](), [vendor/channel-pack/src/captcha-supply.ts:1-105](), [vendor/channel-pack/src/backup.ts:1-125]()*

---

