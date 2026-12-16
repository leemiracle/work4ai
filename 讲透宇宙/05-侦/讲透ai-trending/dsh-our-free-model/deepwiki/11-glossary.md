<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 11 Glossary · fetched 2026-12-01 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [catalog/dsh-plugin.json](catalog/dsh-plugin.json)
- [catalog/integrity.json](catalog/integrity.json)
- [catalog/provenance.json](catalog/provenance.json)
- [docs/issue-12-recovery.md](docs/issue-12-recovery.md)
- [feed/announcements.json](feed/announcements.json)
- [feed/manifest.json](feed/manifest.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/standalone/channels/business.mjs](packages/standalone/channels/business.mjs)
- [scripts/channel-credits-rpc-test.mjs](scripts/channel-credits-rpc-test.mjs)
- [scripts/channel-pack-test.mjs](scripts/channel-pack-test.mjs)
- [scripts/qoder-effort-order-test.mjs](scripts/qoder-effort-order-test.mjs)
- [scripts/recovery-test.mjs](scripts/recovery-test.mjs)
- [src/adapter.js](src/adapter.js)
- [src/recovery.js](src/recovery.js)
- [src/stream.js](src/stream.js)
- [vendor/channel-pack/pack.js](vendor/channel-pack/pack.js)
- [vendor/channel-pack/src/channel-pack-rpc.ts](vendor/channel-pack/src/channel-pack-rpc.ts)
- [vendor/channel-pack/src/index.ts](vendor/channel-pack/src/index.ts)
- [vendor/channel-pack/src/openai-gateway/stream.ts](vendor/channel-pack/src/openai-gateway/stream.ts)
- [vendor/channel-pack/src/qoder-adapter.ts](vendor/channel-pack/src/qoder-adapter.ts)

</details>



This page provides definitions for codebase-specific terms used within the `dsh-our-free-model` plugin repository (`https://github.com/Ebony-Vinyl/dsh-our-free-model`). Each definition includes an explanation of its purpose, technical implementation details, code pointers, and sources.

---

## dsh

`dsh` (DeepSeek Harness) is the host application platform for this plugin, designed to integrate and manage various LLM adapters and extension modules. The `dsh-our-free-model` plugin extends `dsh` by registering as a host plugin through its manifest configuration and host entry point [catalog/dsh-plugin.json:1-24]().

Sources:
* [catalog/dsh-plugin.json:1-24]()
* [README.md:21-27]()

## OFM

OFM stands for "Our Free Model" (`dsh-our-free-model`), the self-contained plugin and standalone product suite providing keyless access to frontier LLMs through free lanes, Kilo, EAC co-paid lanes, channel-pack accounts, and 76 aggregate providers [README.md:1-76]().

Sources:
* [README.md:1-76]()
* [package.json:1-6]()

## LlmAdapter

`LlmAdapter` is a duck-typed contract within the `dsh` harness that defines how plugins interact with LLMs. The plugin implements this interface via the `FreeModelAdapter` class in `src/adapter.js`, which handles model listing, request resolution, payload preparation, and streaming [src/adapter.js:94-110]().

Sources:
* [src/adapter.js:94-110]()

## Zen Gateway

The Zen Gateway, hosted at `https://opencode.ai`, is the primary upstream source for the anonymous free lane models provided by the plugin [README.md:41](). It acts as a direct proxy to frontier LLMs without requiring third-party relays.

Sources:
* [README.md:41]()

## free lane

The free lane refers to the keyless anonymous access tier routed through the Zen Gateway, subject to upstream usage thresholds and quota breakers handled locally by `src/kilo.js` and `src/http.js` [README.md:75]().

Sources:
* [README.md:75]()
* [src/kilo.js:1-30]()

## Kilo channel

The Kilo channel is a built-in free model pool powered by Kilo AI's public gateway (`https://kilo.ai`), providing keyless access to models decorated with Kilo badges and uniform reasoning parameters [README.md:66]().

Sources:
* [README.md:66]()
* [src/kilo.js:1-50]()

## EAC co-paid lane

The EAC (Ebony-Vinyl Access Channel) co-paid lane is a secure, credential-sealed channel exclusively available in approved desktop environments (such as DeepSeek Harness desktop or DSHEAC AIO) [README.md:51](). It unlocks models prefixed with `EAC` backed by server-side GitHub authorization [README.md:51]().

Sources:
* [README.md:51]()
* [src/eac.js:1-40]()

## seal/shard

A "seal" represents an encrypted payload containing sensitive credentials or endpoint metadata for the EAC co-paid lane. "Shards" are cryptographic key components used during the decryption process managed by `src/vault.js` [scripts/vault-test.mjs:49-65]().

Sources:
* [scripts/vault-test.mjs:49-65]()
* [src/vault.js:1-50]()

## detectSealedHost

`detectSealedHost` is a validation function inside `src/vault.js` that inspects environment variables, executable paths, and host profiles to determine if the running instance is an authorized desktop shell capable of unlocking the EAC co-paid lane [scripts/vault-test.mjs:66-83]().

Sources:
* [scripts/vault-test.mjs:66-83]()
* [src/vault.js:10-45]()

## StreamChunk

`StreamChunk` is the flat, indexed block data structure defined by the `dsh` harness for streaming LLM responses, where blocks start with `block-start`, receive content deltas, and close with `block-end` [src/stream.js:1-15]().

Sources:
* [src/stream.js:1-15]()

## DSML

DSML (DeepSeek Markup Language) refers to internal control markup tokens (`<｜DSML｜…>`) occasionally leaked by upstream models into text streams [src/stream.js:22-27](). The `src/stream.js` module scrubs these fragments to ensure clean user-facing outputs [src/stream.js:34-57]().

Sources:
* [src/stream.js:22-27]()
* [src/stream.js:34-57]()

## wire formats

Wire formats describe the underlying protocol shapes (such as OpenAI chat completions, Anthropic messages, or flat response structures) translated and normalized by `src/upstream.js`, `src/anthropic.js`, and `src/stream.js` [src/upstream.js:1-30]() [src/stream.js:1-10]().

Sources:
* [src/upstream.js:1-30]()
* [src/stream.js:1-10]()

## egress outlet

An egress outlet represents the network interface, proxy configuration, or mihomo subscription route through which outbound HTTP requests are dispatched to upstream gateways [README.md:71]() [src/egress.js:1-30]().

Sources:
* [README.md:71]()
* [src/egress.js:1-30]()

## forward port

The forward port is a local OpenAI-compatible HTTP server started by `src/forward.js` that exposes all model lanes to external local tools via standard endpoints like `/v1/chat/completions` and `/v1/models` [README.md:50,163-167]() [src/forward.js:1-50]().

Sources:
* [README.md:50,163-167]()
* [src/forward.js:1-50]()

## LAN key

A LAN key is an automatically generated API token associated with the local forward port, allowing trusted local network clients to authenticate against the plugin's forward server [README.md:161]() [src/forward.js:20-60]().

Sources:
* [README.md:161]()
* [src/forward.js:20-60]()

## region-limited

Region-limited refers to models that are declared in upstream rosters but blocked by geographical egress filters [README.md:60]() [src/http.js:67-69](). These models are automatically isolated into a separate group by `src/probe.js` and `src/adapter.js` [src/adapter.js:78-85]().

Sources:
* [README.md:60]()
* [src/http.js:67-69]()
* [src/adapter.js:78-85]()

## thinking intensity

Thinking intensity controls the reasoning token budget allocated for capable models (either via direct level menus or budget ladders implemented in `src/effort.js`) [README.md:47,63]() [src/effort.js:1-35]().

Sources:
* [README.md:47,63]()
* [src/effort.js:1-35]()

## RTK / token savers

RTK (Response Token Kompactor) and token savers apply pre-flight payload compaction (such as stripping redundant `git diff`, logs, or grep output) to minimize token consumption before requests hit upstream APIs [README.md:68]() [src/token-saver.js:1-40]().

Sources:
* [README.md:68]()
* [src/token-saver.js:1-40]()

## combo chain

A combo chain (`combo:<name>`) aggregates multiple model lanes into a fallback or round-robin routing sequence managed by `src/combos.js`, automatically advancing to secondary models upon pre-commit failures [README.md:69]() [src/combos.js:1-40]().

Sources:
* [README.md:69]()
* [src/combos.js:1-40]()

## AccountPool

`AccountPool` manages multi-account channel-pack sessions, credential references, automatic check-ins, and RPC dispatch across ten integrated provider adapters [README.md:72]() [vendor/channel-pack/pack.js:1-50]().

Sources:
* [README.md:72]()
* [vendor/channel-pack/pack.js:1-50]()

## credential ref

A credential ref is a string identifier (e.g., `OPENCODE_ACCOUNT_EXISTING`) used by the host credential store to securely look up secrets without exposing plaintext credentials to client UI scopes [scripts/channel-pack-test.mjs:88-96]().

Sources:
* [scripts/channel-pack-test.mjs:88-96]()

## token ledger

The token ledger records cumulative consumption statistics, token heatmaps, speed metrics, and per-model usage records stored locally via `src/store.js` [README.md:63]() [src/store.js:1-30]().

Sources:
* [README.md:63]()
* [src/store.js:1-30]()

## magpie engine

The magpie engine refers to the embedded binary execution supervisor and policy gater (`src/magpie-engine.js` and `vendor/magpie/engine.json`) that powers advanced workspace interactions and TUI tool flows [README.md:74]() [src/magpie-engine.js:1-30]().

Sources:
* [README.md:74]()
* [src/magpie-engine.js:1-30]()

## manifest / integrity

The manifest (`catalog/dsh-plugin.json`) describes plugin metadata for the host [catalog/dsh-plugin.json:1-24](), while integrity records (`catalog/integrity.json` and `feed/manifest.json`) enforce SHA-256 digest validation over LF-normalized file contents [catalog/provenance.json:34-39]().

Sources:
* [catalog/dsh-plugin.json:1-24]()
* [catalog/provenance.json:34-39]()
* [catalog/integrity.json:1-15]()

## managed distribution

Managed distribution is a configuration mode (`distribution=managed`) that disables self-updating loops, announcement polling, and hot reloading when the plugin is managed by an outer host bundle [catalog/dsh-plugin.json:18-20]() [catalog/provenance.json:29-33]().

Sources:
* [catalog/dsh-plugin.json:18-20]()
* [catalog/provenance.json:29-33]()

## ModuleLoader

`ModuleLoader` is the host client runtime subsystem responsible for registering, loading, and mounting browser-side UI components and page bundles [client.js:1-20]().

Sources:
* [client.js:1-20]()

## probes

Probes are automated test routines located in `src/probe.js` and `scripts/probes/` that evaluate live upstream model availability, tool compatibility, token budgets, and egress connectivity [README.md:75]() [src/probe.js:1-30]().

Sources:
* [README.md:75]()
* [src/probe.js:1-30]()

## trust fence

The trust fence (`src/trust.js`) implements security checks and authorization barriers that enforce connection policies and restrict unauthorized endpoint invocations across plugin routes [README.md:71]() [src/trust.js:1-25]().

Sources:
* [README.md:71]()
* [src/trust.js:1-25]()

---

### Terminology Mapping Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["FreeLane"] --> T2["ZenGateway"]
        T3["CoPaidLane"] --> T4["SealedVault"]
        T5["ForwardPort"] --> T6["LocalClient"]
    end
    subgraph "CodeEntitySpace"
        T2 --> E1["src/kilo.js"]
        T4 --> E2["src/vault.js"]
        T6 --> E3["src/forward.js"]
        E4["src/adapter.js"] --> E5["FreeModelAdapter"]
    end
    T1 -.-> E4
```
Sources:
* [src/kilo.js:1-30]()
* [src/vault.js:1-50]()
* [src/forward.js:1-50]()
* [src/adapter.js:94-110]()