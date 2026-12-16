<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · extra page OpenAI Gateway Translation & Build · fetched 2026-12-01 -->

# OpenAI Gateway Translation & Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gateway-tool-message-compat.md](docs/gateway-tool-message-compat.md)
- [docs/plans/2026-10-25-issue-474-tool-args-classification.md](docs/plans/2026-10-25-issue-474-tool-args-classification.md)
- [docs/verification/2026-10-25-issue-474-tool-args-classification.md](docs/verification/2026-10-25-issue-474-tool-args-classification.md)
- [packages/standalone/channels/contracts.mjs](packages/standalone/channels/contracts.mjs)
- [scripts/build-channel-pack.mjs](scripts/build-channel-pack.mjs)
- [scripts/channel-pack-gate-test.mjs](scripts/channel-pack-gate-test.mjs)
- [scripts/gateway-source-test.mjs](scripts/gateway-source-test.mjs)
- [scripts/lib/channel-pack-gate.mjs](scripts/lib/channel-pack-gate.mjs)
- [scripts/lib/channel-pack-kernel.mjs](scripts/lib/channel-pack-kernel.mjs)
- [scripts/standalone-channels-test.mjs](scripts/standalone-channels-test.mjs)
- [scripts/standalone-package-design.md](scripts/standalone-package-design.md)
- [scripts/standalone-third-party.txt](scripts/standalone-third-party.txt)
- [vendor/channel-pack/NOTICE.md](vendor/channel-pack/NOTICE.md)
- [vendor/channel-pack/src/openai-gateway/messages.ts](vendor/channel-pack/src/openai-gateway/messages.ts)
- [vendor/channel-pack/src/openai-gateway/responses.ts](vendor/channel-pack/src/openai-gateway/responses.ts)
- [vendor/channel-pack/src/sse.ts](vendor/channel-pack/src/sse.ts)

</details>



This page covers the technical architecture of the `vendor/channel-pack` OpenAI gateway translation layer, wire protocol converters (`messages.ts`, `responses.ts`, `stream.ts`, `sse.ts`), tool-argument classification, the esbuild build pipeline (`scripts/build-channel-pack.mjs`), regression safety gates (`scripts/lib/channel-pack-gate.mjs`), and upstream attribution/licensing notices.

---

## 1. OpenAI Gateway Translation & Wire Shapes

The channel pack exposes an OpenAI-compatible translation boundary allowing clients expecting standard OpenAI APIs to invoke diverse LLM providers managed by the account pool. Request translation is partitioned into Chat Completions (`/v1/chat/completions`) and Responses API (`/v1/responses`) endpoints.

### Request Parsing and Normalization

Incoming requests are parsed against strict typing contracts (`OpenAiChatRequest` and `OpenAiResponsesRequest`). 
- `OpenAiChatRequest` processes standard OpenAI payload attributes including `messages`, `tools`, `temperature`, and `reasoning_effort` [vendor/channel-pack/src/openai-gateway/messages.ts:57-68]().
- `OpenAiResponsesRequest` maps alternative fields such as `input`, `instructions`, and `max_output_tokens` [vendor/channel-pack/src/openai-gateway/responses.ts:67-87]().

Reasoning effort normalization [vendor/channel-pack/src/openai-gateway/messages.ts:118-152]() returns a tri-state value:
1. `string`: An exact or mapped provider-supported effort identifier.
2. `undefined`: The user omitted the parameter entirely.
3. `null`: The user requested reasoning, but the target model lacks support, signaling the gateway to omit the parameter rather than fail the request.

Image contents and multi-modal attachments are translated uniformly via `partsFromContent`, converting `image_url` blocks into internal `ImageBlock` structures using an injected attachment bridge [vendor/channel-pack/src/openai-gateway/messages.ts:165-199]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["UserPromptWithImageAndReasoningHigh"]
    B["ClientChatRequestPayload"]
  end
  subgraph "CodeEntitySpace"
    C["OpenAiChatRequest"]
    D["normalizeReasoningEffort"]
    E["partsFromContent"]
    F["GenerateOptions"]
  end
  A --> B
  B --> C
  C --> D
  C --> E
  D --> F
  E --> F
```

Sources: [vendor/channel-pack/src/openai-gateway/messages.ts:57-199](), [vendor/channel-pack/src/openai-gateway/responses.ts:67-87]()

---

## 2. Stream Parsing & Tool-Argument Classification

Streaming responses from heterogeneous provider endpoints are parsed via `sse.ts` and translated into OpenAI Server-Sent Events (SSE) via `toOpenAiSse` in `stream.ts`. 

### Tool-Argument Classification
Tool calls often stream arguments across multiple delta chunks as fragmented JSON strings. The gateway classifies tool arguments by tracking index-based accumulation states:
- Initial chunks establish tool call metadata (`id`, `type`, function name).
- Subsequent chunks accumulate raw argument string segments.
- Complete arguments are parsed and validated against `ToolSchema` definitions before downstream execution or forwarding.

Sources: [vendor/channel-pack/src/openai-gateway/messages.ts:1-23](), [vendor/channel-pack/src/openai-gateway/responses.ts:1-65]()

---

## 3. Build Pipeline & Regression Gates

Because shipping a large source tree of ~360 individual files would exceed the release manifest limit (capped at 80 files to protect against unbounded upgrade downloads), the entire `vendor/channel-pack/src` tree is bundled into a single self-contained artifact: `vendor/channel-pack/pack.js` [vendor/channel-pack/NOTICE.md:1-22](), [scripts/build-channel-pack.mjs:1-27]().

### Build Execution and Staging
The build script (`scripts/build-channel-pack.mjs`) invokes `esbuild` with specific rules:
- **External modules**: Host-provided kernel modules (`@deepseek-ai/*`) and platform builtins (`node:*`) remain external to prevent identity mismatches with Cordis contexts and the live LLM registry [scripts/build-channel-pack.mjs:66-77]().
- **Inlined dependencies**: Package-internal dependencies such as `undici` are inlined to keep the channel pack self-contained [scripts/build-channel-pack.mjs:13-20]().
- **Staging workflow**: The bundle is written to a temporary staging file (`pack.js.build-<pid>`) and is only moved into place via `renameSync` after passing validation and regression gates [scripts/build-channel-pack.mjs:28-38](), [scripts/build-channel-pack.mjs:134-136]().

### Regression Gate (`channel-pack-gate.mjs`)
To prevent silent logic drops caused by building from a stale source tree (Issue #572), `scripts/lib/channel-pack-gate.mjs` inspects the shipped bundle against a list of mandatory durable markers (`PACK_MARKERS`) [scripts/lib/channel-pack-gate.mjs:1-32](). If a rebuild drops any required code marker count, the build aborts with an error [scripts/build-channel-pack.mjs:111-123]().

```mermaid
graph TD
  subgraph "BuildPipeline"
    A["vendor_channel_pack_src"] --> B["esbuild_build"]
    B --> C["staging_bundle"]
    C --> D["markerRegressions"]
    D --> E["pack_js_outfile"]
  end
  subgraph "GateChecks"
    F["PACK_MARKERS"] --> D
    G["issue_572_guard"] --> D
  end
```

Sources: [scripts/build-channel-pack.mjs:1-139](), [scripts/lib/channel-pack-gate.mjs:1-63](), [scripts/channel-pack-gate-test.mjs:1-88]()

---

## 4. Notices, Provenance, & Third-Party

The vendored channel pack originates from the MIT-licensed upstream implementation by Jet (`iJetLi`), adapted and integrated into the host environment [vendor/channel-pack/NOTICE.md:1-12]().

### OFM Local Modifications
- `src/index.ts` accepts an optional `disableOpencode` mounting configuration, bypassing redundant OpenCode adapters while preserving custom credential storage.
- Browser UI code is excluded from the vendor pack; management operations are exposed via host RPC endpoints (`/api/channel-pack`) [vendor/channel-pack/NOTICE.md:41-51]().

### Third-Party Dependencies
Standalone and channel pack distributions include external runtimes and libraries under permitted licenses (such as React 19 and Undici 8) documented within `scripts/standalone-third-party.txt` [scripts/standalone-third-party.txt:1-55]().

Sources: [vendor/channel-pack/NOTICE.md:1-51](), [scripts/standalone-third-party.txt:1-55]()

---

