<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 3 Lanes & Providers · fetched 2026-12-01 -->

# Lanes & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [feed/announcements.json](feed/announcements.json)
- [package.json](package.json)
- [scripts/aggregate-wiring-test.mjs](scripts/aggregate-wiring-test.mjs)
- [scripts/lib/fake-kernel.mjs](scripts/lib/fake-kernel.mjs)
- [scripts/registry-test.mjs](scripts/registry-test.mjs)
- [src/aggregate.js](src/aggregate.js)
- [src/core.js](src/core.js)
- [src/kilo.js](src/kilo.js)
- [src/providers/registry.json](src/providers/registry.json)

</details>



This page provides a high-level overview of the model lanes and provider registries bridged by `dsh-our-free-model`. The plugin integrates multiple decoupled transport channels—ranging from anonymous free gateways and keyless public pools to sealed co-paid enterprise channels, vendored multi-account channel packs, and an aggregate registry of 76 third-party API providers. 

For implementation details, see the child pages:
- [Free Lane & Kilo Channel](#3.1)
- [Aggregate Provider Registry](#3.2)
- [Co-Paid Lane (EAC) & Vault](#3.3)
- [Channel Pack (vendor/channel-pack)](#3.4)

Sources: [README.md:54-72](), [package.json:1-21]()

---

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AnonymousFreeLane"]
        B["KiloPublicGateway"]
        C["CoPaidEACLane"]
        D["AggregateRegistry76Providers"]
        E["ChannelPackAccounts"]
    end

    subgraph "CodeEntitySpace"
        F["src/upstream.js"]
        G["src/kilo.js"]
        H["src/eac.js"]
        I["src/aggregate.js"]
        J["vendor/channel-pack/pack.js"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: [src/aggregate.js:1-50](), [src/kilo.js:1-20]()

---

## 3.1. Free Lane & Kilo Channel

The anonymous free lane and Kilo channel provide access to frontier models without requiring user credentials, login sessions, or pre-registered API keys. The free lane connects to OpenCode's Zen gateway, featuring a built-in quota breaker and error classification logic, while the Kilo channel interacts with Kilo AI's public gateway (`src/kilo.js`) utilizing real upstream reasoning parameters and `isFree` model rosters.

For deep technical details, see [Free Lane & Kilo Channel](#3.1).

Sources: [README.md:66-75](), [src/kilo.js:1-35]()

---

## 3.2. Aggregate Provider Registry

The aggregate lane (`src/aggregate.js`) allows users to plug in their own credentials for 76 third-party providers cataloged in `src/providers/registry.json`. It maps provider/model composite IDs, handles format translations (`openai-chat`, `openai-responses`, and native `anthropic-messages` via `src/o2a.js`), and supports native Gemini integration (`src/gemini.js`).

For deep technical details, see [Aggregate Provider Registry](#3.2).

Sources: [src/aggregate.js:1-50](), [src/providers/registry.json:1-30]()

---

```mermaid
graph TD
    subgraph "RoutingAndResolution"
        K["resolveProvider"] --> L["effectiveBaseUrl"]
        L --> M["effectiveChatUrl"]
        M --> N["postAggregateStreamed"]
        N --> O["readSse"]
    end
```
Sources: [src/aggregate.js:140-160]()

---

## 3.3. Co-Paid Lane (EAC) & Vault

The EAC co-paid lane is a desktop-exclusive channel unlocked in environments that satisfy trust fence requirements (`src/trust.js`). It relies on credential sealing (`src/vault.js`), host gating, signed gateway requests (`src/eac.js`), and server-side GitHub device/star authorization handoffs (`src/eac-login.js`).

For deep technical details, see [Co-Paid Lane (EAC) & Vault](#3.3).

Sources: [README.md:65-65](), [package.json:85-97]()

---

## 3.4. Channel Pack (vendor/channel-pack)

The vendored multi-account channel pack (`vendor/channel-pack/`) integrates ten distinct provider account pools (including Qoder, Trae, Cline, Loomy, Raccoon, MiniMax, Gemini, ZCode, and LobsterAI). It manages credential references, token ledgers, auto check-ins, queue rotation policies, and OpenAI gateway translation layers.

For deep technical details, see [Channel Pack (vendor/channel-pack)](#3.4).

Sources: [README.md:72-72](), [package.json:104-106]()

---

