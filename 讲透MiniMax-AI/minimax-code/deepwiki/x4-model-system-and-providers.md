<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · extra page Model System and Providers · fetched 2026-12-14 -->

# Model System and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitleaks.toml](.gitleaks.toml)
- [docs/examples.md](docs/examples.md)
- [packages/agent-core/src/pi-turn-runner/tools.ts](packages/agent-core/src/pi-turn-runner/tools.ts)
- [packages/agent-modules/context-manager/src/count-tokens-body.ts](packages/agent-modules/context-manager/src/count-tokens-body.ts)
- [packages/agent-tools/src/shared/read-guards.ts](packages/agent-tools/src/shared/read-guards.ts)
- [packages/config/src/config.ts](packages/config/src/config.ts)
- [packages/config/src/index.ts](packages/config/src/index.ts)
- [packages/config/src/local-model-provider-write.ts](packages/config/src/local-model-provider-write.ts)
- [packages/config/src/minimax-model-catalog.ts](packages/config/src/minimax-model-catalog.ts)
- [packages/config/src/skills-config.ts](packages/config/src/skills-config.ts)
- [packages/config/src/telemetry-policy.ts](packages/config/src/telemetry-policy.ts)
- [packages/config/test/builtin-model-fallback.test.ts](packages/config/test/builtin-model-fallback.test.ts)
- [packages/config/test/managed-preset-sync.test.ts](packages/config/test/managed-preset-sync.test.ts)
- [packages/local-runtime-v2/src/application/session/model-provider-application.ts](packages/local-runtime-v2/src/application/session/model-provider-application.ts)
- [packages/local-runtime-v2/src/application/session/process-local-application.test.ts](packages/local-runtime-v2/src/application/session/process-local-application.test.ts)
- [packages/local-runtime-v2/src/application/session/runtime-prompt-support.ts](packages/local-runtime-v2/src/application/session/runtime-prompt-support.ts)
- [packages/local-runtime-v2/src/service/agent/prompt-snapshot-source.ts](packages/local-runtime-v2/src/service/agent/prompt-snapshot-source.ts)
- [packages/local-runtime-v2/src/service/model-system/README.md](packages/local-runtime-v2/src/service/model-system/README.md)
- [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts](packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/model-selection.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/model-selection.test.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/model-selection.ts](packages/local-runtime-v2/src/service/model-system/catalog/model-selection.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/provider-presets/provider-presets.service.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/provider-presets/provider-presets.service.test.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/provider-presets/provider-presets.service.ts](packages/local-runtime-v2/src/service/model-system/catalog/provider-presets/provider-presets.service.ts)
- [packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts](packages/local-runtime-v2/src/service/model-system/codex-oauth.test.ts)
- [packages/local-runtime-v2/src/service/model-system/codex-oauth.ts](packages/local-runtime-v2/src/service/model-system/codex-oauth.ts)
- [packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts](packages/local-runtime-v2/src/service/model-system/connectivity/codex-model-discovery.ts)
- [packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.test.ts](packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.test.ts)
- [packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.ts](packages/local-runtime-v2/src/service/model-system/connectivity/test-connection.ts)
- [packages/local-runtime-v2/src/service/model-system/identity.ts](packages/local-runtime-v2/src/service/model-system/identity.ts)
- [packages/local-runtime-v2/src/service/model-system/management/service.test.ts](packages/local-runtime-v2/src/service/model-system/management/service.test.ts)
- [packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts](packages/local-runtime-v2/src/service/model-system/resolution/model-ref.ts)
- [packages/local-runtime-v2/src/service/prompt-config/contracts.ts](packages/local-runtime-v2/src/service/prompt-config/contracts.ts)
- [packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts](packages/local-runtime-v2/src/service/sandbox/backend/srt-macos.test.ts)
- [packages/local-runtime-v2/src/service/turn-system/agent-host/preparation/session-model-selection.ts](packages/local-runtime-v2/src/service/turn-system/agent-host/preparation/session-model-selection.ts)
- [packages/shared/src/opencode-go-headers.ts](packages/shared/src/opencode-go-headers.ts)
- [packages/tui/src/provider/contract.ts](packages/tui/src/provider/contract.ts)
- [packages/tui/src/tui/features/provider/onboarding.ts](packages/tui/src/tui/features/provider/onboarding.ts)
- [packages/tui/test/unit/tui-provider-onboarding.test.ts](packages/tui/test/unit/tui-provider-onboarding.test.ts)
- [test/byok.test.mjs](test/byok.test.mjs)

</details>



The Model System serves as the centralized model catalog, ownership, and resolution engine for Local Runtime v2 (`packages/local-runtime-v2/src/service/model-system/README.md`) [packages/local-runtime-v2/src/service/model-system/README.md:1-12](). It manages model definitions, credential resolution, Bring-Your-Own-Key (BYOK) configurations, third-party provider integrations, Codex OAuth discovery, and request-level provider budgets.

---

## 1. Model Catalog and Resolution Architecture

The Model System manages two core capabilities: **Resolution** (transforming process configuration, authentication context, and agent model references into valid `LLMModelConfig` structures) and **Provider Management** (cataloging, connection testing, caching, and OAuth state tracking) [packages/local-runtime-v2/src/service/model-system/README.md:3-9]().

```mermaid
graph TD
  sub5["NaturalLanguageSpace"]
  sub6["CodeEntitySpace"]

  NL1["UserSelectsModelOrCliFlag"] --> CE1["resolveEffectiveAgentModelSelection()"]
  NL2["AgentTurnExecutionRequest"] --> CE2["resolveAgentModelSelection()"]

  sub5 --- sub6

  CE1 --> CE3["MINIMAX_MODELS Catalog Lookup"]
  CE2 --> CE4["modelConfigForRef()"]
  CE3 --> CE5["ResolvedAgentModelSelection"]
  CE4 --> CE5
  CE5 --> CE6["resolveModelAvailability()"]
```
*Sources: `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts`, `packages/config/src/minimax-model-catalog.ts` [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:106-141](), [packages/config/src/config.ts:21-21]()*

### Key Classes and Functions
- `resolveAgentModelSelection`: Defined in `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts` [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:10-11](). Validates user or agent model selections against available catalog options, clamping unsupported context windows or emitting diagnostics (`context_window_clamped`) [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:76-95]().
- `resolveEffectiveAgentModelSelection`: Defined in `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts` [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:106-114](). Handles runtime default inheritance and retires legacy official models safely during execution reads [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:115-141]().
- `MINIMAX_MODELS`: Defined in `packages/config/src/minimax-model-catalog.ts` and loaded via `packages/config/src/config.ts` [packages/config/src/config.ts:21-21](). Provides bundled model configurations including context limits, modality constraints, and thinking effort options (`default`, `low`, `medium`, `high`, `xhigh`, `max`) [packages/config/test/builtin-model-fallback.test.ts:33-60]().

*Sources: `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts`, `packages/config/src/config.ts`, `packages/config/test/builtin-model-fallback.test.ts` [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.ts:1-177](), [packages/config/src/config.ts:21-21](), [packages/config/test/builtin-model-fallback.test.ts:33-60]()*

---

## 2. BYOK and Third-Party Provider Integration

Bring-Your-Own-Key (BYOK) and custom endpoints are configured under the `custom_provider` or `minimax_api` roots within profile `config.yaml` files [packages/config/src/local-model-provider-write.ts:23-31]().

```mermaid
graph TD
  sub1["NaturalLanguageSpace"]
  sub2["CodeEntitySpace"]

  NL3["UserAddsCustomProviderCLI"] --> CE7["updateLocalByokConfig()"]
  NL4["TUIOnboardingSaveCandidate"] --> CE8["LocalModelProviderService.saveCandidate()"]

  sub1 --- sub2

  CE7 --> CE9["Proper-Lockfile File Write"]
  CE8 --> CE9
  CE9 --> CE10["config.yaml Persistence (0600)"]
  CE10 --> CE11["replaceRetiredDefaultModels()"]
```
*Sources: `packages/config/src/local-model-provider-write.ts`, `packages/local-runtime-v2/src/service/model-system/management/service.test.ts` [packages/config/src/local-model-provider-write.ts:50-90](), [packages/config/src/local-model-provider-write.ts:172-185]()*

### Supported API Formats and Authentication
The TUI onboarding and provider services support four primary API formats (`packages/tui/src/provider/contract.ts`) [packages/tui/src/provider/contract.ts:3-9]():
- `openai-completions` (maps to `/chat/completions`, sends `Authorization: Bearer <key>`) [docs/examples.md:93-94]()
- `openai-responses` (maps to `/responses`) [packages/tui/src/provider/contract.ts:6-6]()
- `anthropic-messages` (maps to `/v1/messages`, sends key via `x-api-key`) [docs/examples.md:93-94]()
- `google-generative-ai` (uses Pi's native Google adapter, sending `x-goog-api-key`) [docs/examples.md:82-91]()

### Safe Configuration Persistence
Secret-bearing updates to BYOK trees are guarded by `updateLocalByokConfig` in `packages/config/src/local-model-provider-write.ts` [packages/config/src/local-model-provider-write.ts:172-185](). File operations use proper file locking (`proper-lockfile`) and ensure strict file permission modes (`0o600`) on POSIX filesystems to safeguard plaintext credentials [docs/examples.md:76-76](), [packages/config/src/local-model-provider-write.ts:6-6]().

*Sources: `docs/examples.md`, `packages/config/src/local-model-provider-write.ts`, `packages/tui/src/provider/contract.ts` [docs/examples.md:78-94](), [packages/config/src/local-model-provider-write.ts:1-185](), [packages/tui/src/provider/contract.ts:3-9]()*

---

## 3. Codex OAuth Discovery and Management

OpenAI Codex integration is managed via `CodexOAuthManager` and related discovery modules (`packages/local-runtime-v2/src/service/model-system/codex-oauth.ts` and connectivity clients) [packages/local-runtime-v2/src/service/model-system/README.md:43-55]().

- **Status Tracking**: Tracks login lifecycles through states (`hidden`, `disconnected`, `pending`, `connected`, `failed`) (`packages/tui/src/provider/contract.ts`) [packages/tui/src/provider/contract.ts:106-106]().
- **Catalog Filtering**: Discovered models filter visibility against expected criteria and merge dynamically with profile configurations [packages/local-runtime-v2/src/service/model-system/README.md:43-86]().

*Sources: `packages/local-runtime-v2/src/service/model-system/README.md`, `packages/tui/src/provider/contract.ts` [packages/local-runtime-v2/src/service/model-system/README.md:43-86](), [packages/tui/src/provider/contract.ts:106-124]()*

---

## 4. Connectivity Tests and Onboarding

Interactive validation and provider creation flows are driven by `TuiProviderOnboarding` (`packages/tui/src/tui/features/provider/onboarding.ts`) [packages/tui/src/tui/features/provider/onboarding.ts:78-111]() and `LocalModelProviderService` (`packages/local-runtime-v2/src/service/model-system/management/service.test.ts`) [packages/local-runtime-v2/src/service/model-system/management/service.test.ts:18-19]().

1. **Candidate Validation**: Before saving any custom provider configuration, connectivity tests check authentication against the configured base URL. If a connection test fails, changes are rejected, and the draft remains available for editing in the TUI without altering active configurations [docs/examples.md:30-34]().
2. **Model Import**: Users can trigger model discovery (`/models` endpoints) to automatically populate valid model selections [docs/examples.md:34-35]().

*Sources: `docs/examples.md`, `packages/tui/src/tui/features/provider/onboarding.ts`, `packages/local-runtime-v2/src/service/model-system/management/service.test.ts` [docs/examples.md:30-35](), [packages/tui/src/tui/features/provider/onboarding.ts:78-111](), [packages/local-runtime-v2/src/service/model-system/management/service.test.ts:18-19]()*

---

## 5. Provider Budgets and Turn Payload Management

Request payloads are transformed and validated against provider token constraints and thinking effort capabilities.

- **Thinking Effort Mapping**: Normalizes user-selected thinking levels (`low`, `medium`, `high`, `xhigh`, `max`) into model-specific configuration structures (`output_config.effort` or adaptive model variants) [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts:63-68]().
- **Context Limits & Budgets**: Enforces context limits and maximum output token restrictions derived from either official metadata catalogs or explicit user overrides (`--context-limit`, `--output-limit`) [docs/examples.md:70-74]().

*Sources: `docs/examples.md`, `packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts` [docs/examples.md:70-74](), [packages/local-runtime-v2/src/service/model-system/catalog/agent-model-selection.test.ts:63-68]()

---

