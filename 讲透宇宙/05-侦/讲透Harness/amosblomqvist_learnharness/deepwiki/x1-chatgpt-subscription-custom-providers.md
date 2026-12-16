<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · extra page ChatGPT Subscription & Custom Providers · fetched 2026-11-13 -->

# ChatGPT Subscription & Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/custom-provider/route.ts](app/api/custom-provider/route.ts)
- [components/settings/chatgpt-connection.tsx](components/settings/chatgpt-connection.tsx)
- [components/settings/connection-controls.tsx](components/settings/connection-controls.tsx)
- [components/settings/keys-section.tsx](components/settings/keys-section.tsx)
- [components/settings/subscription-connections.tsx](components/settings/subscription-connections.tsx)
- [electron/chatgpt-ipc.cjs](electron/chatgpt-ipc.cjs)
- [electron/chatgpt.cjs](electron/chatgpt.cjs)
- [src/agent/chatgpt-bridge.ts](src/agent/chatgpt-bridge.ts)
- [src/agent/chatgpt-stream.ts](src/agent/chatgpt-stream.ts)
- [src/core/contracts/chatgpt.ts](src/core/contracts/chatgpt.ts)
- [src/server/custom-provider.ts](src/server/custom-provider.ts)
- [tests/chatgpt-auth.test.ts](tests/chatgpt-auth.test.ts)
- [tests/chatgpt-background.test.ts](tests/chatgpt-background.test.ts)
- [tests/chatgpt-catalog.test.ts](tests/chatgpt-catalog.test.ts)
- [tests/chatgpt-connection-ui.test.tsx](tests/chatgpt-connection-ui.test.tsx)
- [tests/chatgpt-dev-ipc.test.ts](tests/chatgpt-dev-ipc.test.ts)
- [tests/chatgpt-request-cycle.test.ts](tests/chatgpt-request-cycle.test.ts)
- [tests/chatgpt-stream.test.ts](tests/chatgpt-stream.test.ts)
- [tests/chatgpt-ui.test.tsx](tests/chatgpt-ui.test.tsx)
- [tests/completion.test.ts](tests/completion.test.ts)
- [tests/completion.ts](tests/completion.ts)
- [tests/custom-endpoint.test.ts](tests/custom-endpoint.test.ts)
- [tests/custom-provider-route.test.ts](tests/custom-provider-route.test.ts)
- [tests/subscription-connection-ui.test.tsx](tests/subscription-connection-ui.test.tsx)

</details>



This page documents the technical implementation of LearnHarness's non-API-key provider backends, focusing on the ChatGPT subscription integration via an Electron OAuth/IPC bridge (`chatgpt-stream`/`bridge`), subscription management UI components, and the custom OpenAI-compatible provider endpoints and boundaries.

---

## 1. ChatGPT OAuth & IPC Bridge Architecture

LearnHarness integrates direct ChatGPT subscription access through a dedicated main-process module running within the Electron host shell (`electron/chatgpt.cjs`). Rather than exposing raw OAuth tokens or credentials to the renderer, communication occurs over an isolated IPC bridge (`electron/chatgpt-ipc.cjs`).

The authentication flow utilizes PKCE (Proof Key for Code Exchange) with a local loopback listener on `127.0.0.1`. State validation ensures strict schema compliance and shields against credential exfiltration:

```mermaid
title "ChatGPT OAuth & IPC Architecture Flow"
graph TD
    UI["ChatGPTUIProvider<br/>components/settings/chatgpt-connection.tsx"] -->|invoke| IPC["chatGPTControl<br/>electron/chatgpt-ipc.cjs"]
    IPC -->|dispatch| Service["createChatGPT<br/>electron/chatgpt.cjs"]
    Service -->|openExternal| Browser["System Browser<br/>auth.openai.com"]
    Browser -->|callback loopback| LocalServer["127.0.0.1 Loopback Server"]
    LocalServer -->|exchange code| TokenEndpoint["https://auth.openai.com/api/accounts/oauth/token"]
    TokenEndpoint -->|tokens| Store["fileStore<br/>electron/chatgpt.cjs"]
    Store -->|writes validated state| Disk["Private JSON File"]
```
Sources: `electron/chatgpt.cjs`, `electron/chatgpt-ipc.cjs`, `components/settings/chatgpt-connection.tsx`

The client-safe status contracts are defined in `src/core/contracts/chatgpt.ts`, ensuring that OAuth tokens, refresh tokens, and raw keys never cross the IPC boundary into the renderer process:

- `ChatGPTStatus`: Exposes availability, pending states, background consent settings (`allowBackgroundUse`), active account metadata, and account list schemas [src/core/contracts/chatgpt.ts:2-16]().
- `ChatGPTControlBridge`: Exposes methods for `status()`, `login()`, `cancel()`, `select()`, `disconnect()`, `logout()`, `consent()`, and `onChange()` listeners [src/core/contracts/chatgpt.ts:17-27]().

Sources: `src/core/contracts/chatgpt.ts`

---

## 2. ChatGPT Streaming, Model Bridge & Background Work

Once authenticated, LearnHarness bridges ChatGPT subscription models into the core agent streaming pipeline via `src/agent/chatgpt-stream.ts` and `src/agent/chatgpt-bridge.ts`. 

The bridge converts standard agent execution contexts into the OpenAI-native Responses API payload structure (`chatGPTPayload` and `chatGPTHistory`), handling developer/user message roles, native reasoning blocks, image attachments, and tool declarations without relying on plain API keys.

```mermaid
title "Model Translation & Streaming Pipeline"
graph TD
    Agent["pi-agent-core Agent"] -->|streamFn| Engine["piEngineForSpec<br/>src/agent/models.ts"]
    Engine -->|chatGPTPayload| StreamMod["chatgpt-stream.ts"]
    StreamMod -->|POST /v1/responses| API["OpenAI Responses API"]
    API -->|SSE stream events| StreamMod
    StreamMod -->|normalized chunks| Engine
    Engine -->|AssistantMessage| Agent
```
Sources: `src/agent/chatgpt-stream.ts`, `src/agent/chatgpt-bridge.ts`

Background work execution respects global learner consent (`allowBackgroundUse`). When background tasks or subagent steer events trigger while background use is disabled, results remain deferred until explicit user consent or foreground interaction occurs, preventing unexpected token usage against subscription caps [tests/chatgpt-background.test.ts:39-94]().

Sources: `src/agent/chatgpt-stream.ts`, `src/agent/chatgpt-bridge.ts`, `tests/chatgpt-background.test.ts`

---

## 3. Subscription Connections UI & State Management

The subscription connection settings interface is managed by `ChatGPTUIProvider` and `ChatGPTConnection` (`components/settings/chatgpt-connection.tsx` and `components/settings/subscription-connections.tsx`). 

The UI manages distinct lifecycle states:
- **Connection Dialogs (`ConnectionDialog`)**: Handles account connection, account selection, and destructive disconnection confirmations (`CHATGPT_DISCONNECT_COPY`) [components/settings/chatgpt-connection.tsx:15-18]().
- **Background Use Toggles**: Controls global background access settings (`allowBackgroundUse`), alerting users that background execution counts toward their ChatGPT plan limits (`CHATGPT_BACKGROUND_HINT`) [components/settings/chatgpt-connection.tsx:12-13]().
- **Error Guardrails**: Displays clear notices regarding local storage rules and data transmission policies (`CHATGPT_NOTICE`) [components/settings/chatgpt-connection.tsx:10-11]().

Sources: `components/settings/chatgpt-connection.tsx`, `components/settings/subscription-connections.tsx`, `components/settings/connection-controls.tsx`

---

## 4. Custom OpenAI-Compatible Providers

In addition to managed subscriptions, LearnHarness supports arbitrary OpenAI-compatible custom endpoints via `src/server/custom-provider.ts`. This module maps user-configured base URLs and discovered models into a valid `pi-ai` provider instance.

```mermaid
title "Custom Provider Configuration & Model Registration"
graph TD
    UserSettings["User Settings<br/>store/settings.ts"] -->|customProvider config| CustomMod["custom-provider.ts"]
    CustomMod -->|normalizeBaseUrl| ValidURL["Normalized Base URL"]
    CustomMod -->|discoverModels GET /models| Endpoint["Custom OpenAI-Compatible API"]
    Endpoint -->|model list json| CustomMod
    CustomMod -->|toPiModel + pins| PiAi["piModels()<br/>pi-ai Provider Registry"]
    PiAi -->|models available in picker| ModelPicker["Model Selection UI"]
```
Sources: `src/server/custom-provider.ts`, `src/core/settings.ts`

Key functions within the custom provider layer include:
- `normalizeBaseUrl(baseUrl)`: Strips trailing slashes, trims whitespace, and rejects non-http/https URL schemes [src/server/custom-provider.ts:130-131]().
- `discoverModels(baseUrl, apiKey)`: Probes `{baseUrl}/models` with a 15-second timeout and bounded JSON body consumption (8MB limit) to fetch available model IDs securely [src/server/custom-provider.ts:129-152]().
- `buildOpenAiCompatibleProvider(input)`: Constructs a fully compliant `pi-ai` provider supporting custom authentication headers, model capabilities (image inputs, reasoning/thinking efforts), and context/max token sizing rules [src/server/custom-provider.ts:91-111]().

Sources: `src/server/custom-provider.ts`, `src/core/settings.ts`

---

## 5. Custom Provider Endpoints & Boundaries

HTTP routing for custom provider management is centralized under `app/api/custom-provider/route.ts`, which maps GET, POST, PATCH, and DELETE verbs to the underlying server controller functions (`customProviderGet` and `customProviderMutation`) [app/api/custom-provider/route.ts:1-9]().

- **Security & Validation Boundaries**: The endpoints enforce request body size boundaries, strict schema validation for model overrides (`sanitizeCustomModelOverrides`, `parseCustomModelOverridesBody`), and proper handling of keyless vs API-key auth modes [tests/custom-endpoint.test.ts:130-158]().
- **Settings Integration**: Settings mutations update durable records through the settings store, triggering immediate re-sync of active model providers without restarting the server [src/server/custom-provider.ts:113-117]().

Sources: `app/api/custom-provider/route.ts`, `src/server/custom-provider.ts`, `tests/custom-endpoint.test.ts`

---

