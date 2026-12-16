<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/agents.json](agents/agents.json)
- [agents/profiles/claude.json](agents/profiles/claude.json)
- [agents/profiles/codex.json](agents/profiles/codex.json)
- [agents/profiles/gemini.json](agents/profiles/gemini.json)
- [agents/profiles/hermes.json](agents/profiles/hermes.json)
- [agents/profiles/kilo.json](agents/profiles/kilo.json)
- [agents/profiles/openclaw.json](agents/profiles/openclaw.json)
- [agents/profiles/opencode.json](agents/profiles/opencode.json)
- [agents/profiles/pi.json](agents/profiles/pi.json)
- [agents/profiles/qwen.json](agents/profiles/qwen.json)
- [docs/technical/engine.md](docs/technical/engine.md)
- [engine/CLAUDE.md](engine/CLAUDE.md)
- [engine/compressors/capabilities_test.go](engine/compressors/capabilities_test.go)
- [engine/compressors/compressor.go](engine/compressors/compressor.go)
- [engine/compressors/testreport.go](engine/compressors/testreport.go)
- [engine/compressors/testreport_test.go](engine/compressors/testreport_test.go)
- [engine/detect.go](engine/detect.go)
- [engine/detect_html_test.go](engine/detect_html_test.go)
- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [packages/cli/src/agents.generated.ts](packages/cli/src/agents.generated.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/modules/apply.ts](packages/cli/src/modules/apply.ts)
- [packages/cli/src/modules/cloud.ts](packages/cli/src/modules/cloud.ts)
- [packages/cli/src/modules/onboard.ts](packages/cli/src/modules/onboard.ts)
- [packages/cli/src/modules/registry.ts](packages/cli/src/modules/registry.ts)
- [packages/cli/src/modules/status.ts](packages/cli/src/modules/status.ts)
- [packages/cli/tests/agent-shortcut.runtime.mjs](packages/cli/tests/agent-shortcut.runtime.mjs)
- [packages/cli/tests/agent-traffic.runtime.mjs](packages/cli/tests/agent-traffic.runtime.mjs)
- [packages/cli/tests/hooks.runtime.mjs](packages/cli/tests/hooks.runtime.mjs)
- [packages/cli/tests/login.runtime.mjs](packages/cli/tests/login.runtime.mjs)
- [packages/cli/tests/modules-apply.runtime.mjs](packages/cli/tests/modules-apply.runtime.mjs)
- [packages/cli/tests/native-enable.runtime.mjs](packages/cli/tests/native-enable.runtime.mjs)
- [packages/cli/tests/onboard-agent-door.runtime.mjs](packages/cli/tests/onboard-agent-door.runtime.mjs)
- [packages/cli/tests/onboard-interactive.runtime.mjs](packages/cli/tests/onboard-interactive.runtime.mjs)
- [packages/cli/tests/onboard-setup.runtime.mjs](packages/cli/tests/onboard-setup.runtime.mjs)
- [packages/cli/tests/opencode-wrap.runtime.mjs](packages/cli/tests/opencode-wrap.runtime.mjs)
- [packages/cli/tests/routing.runtime.mjs](packages/cli/tests/routing.runtime.mjs)
- [packages/cli/tests/setup-from-runner.runtime.mjs](packages/cli/tests/setup-from-runner.runtime.mjs)
- [packages/cli/tests/wrap.runtime.mjs](packages/cli/tests/wrap.runtime.mjs)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [proxy/AGENTS.md](proxy/AGENTS.md)
- [proxy/CLAUDE.md](proxy/CLAUDE.md)
- [proxy/internal/cloudlink/e2e_test.go](proxy/internal/cloudlink/e2e_test.go)
- [proxy/internal/cloudlink/events.go](proxy/internal/cloudlink/events.go)
- [proxy/internal/cloudlink/link.go](proxy/internal/cloudlink/link.go)
- [proxy/internal/cloudlink/link_test.go](proxy/internal/cloudlink/link_test.go)
- [proxy/internal/cloudlink/pool_test.go](proxy/internal/cloudlink/pool_test.go)
- [proxy/internal/gateway/proxy.go](proxy/internal/gateway/proxy.go)
- [proxy/internal/gateway/route.go](proxy/internal/gateway/route.go)
- [proxy/internal/gateway/route_cache.go](proxy/internal/gateway/route_cache.go)
- [proxy/internal/gateway/route_cache_test.go](proxy/internal/gateway/route_cache_test.go)
- [proxy/internal/gateway/route_effort_responses_test.go](proxy/internal/gateway/route_effort_responses_test.go)
- [proxy/internal/gateway/route_effort_test.go](proxy/internal/gateway/route_effort_test.go)
- [proxy/internal/gateway/route_pool.go](proxy/internal/gateway/route_pool.go)
- [proxy/internal/gateway/route_pool_test.go](proxy/internal/gateway/route_pool_test.go)
- [proxy/internal/gateway/route_test.go](proxy/internal/gateway/route_test.go)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)

</details>



## Purpose and Scope

This wiki page defines caveman-specific terms, abbreviations, and architectural concepts across the monorepo. It serves as a technical reference linking high-level natural language concepts and operational states to their underlying code implementations, database schemas, and protocol definitions.

---

## 1. Linguistic & Behavioral Modes

*   **caveman / ultracave / megacave modes**: Distinct tiers of linguistic token compression driven by prompt instructions in `skills/caveman/SKILL.md` [skills/caveman/SKILL.md:1-89]() and companion skill files. `caveman` (full mode) strips articles and fillers while keeping technical terms [skills/caveman/SKILL.md:45-47](); `ultracave` maximizes compression by removing conjunctions [skills/caveman/SKILL.md:46](); `megacave` (wenyan) applies classical Chinese structural compression [skills/caveman/SKILL.md:47-49]().
*   **Payload**: The immutable technical substance that must never be altered or compressed: code blocks, file paths, commands, API names, numbers, error messages, and existing code comments [skills/caveman/SKILL.md:56-59]().
*   **Auto-Clarity**: A safety override mechanism instructing the agent to abandon compression and revert to standard prose during high-risk conditions, such as security warnings, irreversible actions, ambiguous sequences, or explicit user confusion [skills/caveman/SKILL.md:68-83]().
*   **Auto model (`caveman-auto`)**: A virtual model routing configuration handled by the proxy and cloud infrastructure to dynamically select the optimal upstream inference model based on prompt complexity and budget constraints [packages/cli/src/index.ts:81-81]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    [NL_CAV] ["caveman mode"]
    [NL_ULTRA] ["ultracave mode"]
    [NL_MEGA] ["megacave mode"]
    [NL_CLARITY] ["Auto-Clarity override"]
  end

  subgraph "CodeEntitySpace"
    [SK_SKILL] ["skills/caveman/SKILL.md"]
    [SK_META] ["packages/cli/src/agent-skills.generated.ts"]
    [REG_AUTO] ["MODULES / AUTO_MODEL in packages/cli/src/modules/registry.ts"]
  end

  [NL_CAV] --> [SK_SKILL]
  [NL_ULTRA] --> [SK_SKILL]
  [NL_MEGA] --> [SK_SKILL]
  [NL_CLARITY] --> [SK_SKILL]
  [SK_SKILL] --> [SK_META]
  [NL_CAV] --> [REG_AUTO]
```
Sources: [skills/caveman/SKILL.md:1-89](), [packages/cli/src/agent-skills.generated.ts:1-61](), [packages/cli/src/modules/registry.ts:81-81]()

---

## 2. Engine & Storage Architecture

*   **CCR (Content-Addressed Recovery)**: A local SQLite-backed store (`engine/ccr` / `proxy/internal/store/`) that commits original bytes replaced by lossy compression, issuing handles (e.g., `ccr://...`) so agents can perform byte-exact rollbacks via `caveman_retrieve` [packages/cli/tests/native-enable.runtime.mjs:29-41](), [proxy/CLAUDE.md:1-70]().
*   **Pixel Mode**: An engine optimization that renders dense logs, text files, or terminal outputs into grayscale PNG images sent to vision-capable models, reducing token overhead on large text blocks [packages/cli/src/index.ts:1-170]().
*   **TOON**: A structural JSON re-encoder used by the engine to compress structured API schemas and tabular data into a denser custom text representation when it produces fewer tokens than standard JSON [packages/cli/src/index.ts:1-169]().
*   **Blocks**: Distributed storage blocks and binary distribution payloads managed via `BLOCKS_RELEASE` pins and Supabase backend migrations [packages/cli/src/index.ts:1-50]().
*   **Token Sink**: Diagnostic detectors in the proxy store tracking specialized resource consumption, such as subagent overuse or inefficient prompt structure, identifying areas for token savings [proxy/AGENTS.md:66-70]().

Sources: [packages/cli/tests/native-enable.runtime.mjs:29-41](), [proxy/CLAUDE.md:1-70](), [proxy/AGENTS.md:66-70]()

---

## 3. Proxy, Routing & Reliability

*   **BYOK (Bring Your Own Key)**: Single-operator standalone proxy operation where users supply their own provider API keys with zero cloud dependencies [proxy/CLAUDE.md:1-70]().
*   **Byte-Safe**: The operational invariant where transformation errors or failures never corrupt output; the system falls back to forwarding original bytes unmodified (HTTP 200 fail-open) [proxy/AGENTS.md:63-63]().
*   **Fail-Open**: The architectural design in `cloudlink` and gateway routing where network failures, timeouts, or 401/403 responses from Caveman Cloud gracefully fall back to default request execution without blocking inference [proxy/internal/cloudlink/link.go:1-178]().
*   **RouteAsk / RouteAnswer**: The JSON request and response contracts (`route-ask-v1`) exchanged between the local runtime and Caveman Cloud via `POST /v1/route`, transmitting prompt text tails, signals, and selected model targets [proxy/internal/cloudlink/link.go:1-178](), [packages/cli/src/index.ts:75-75]().
*   **Live-Zone Compression**: Context management guards that compress active conversation turns while protecting pinned or cached instruction regions from cache invalidation [proxy/CLAUDE.md:1-70]().
*   **Prefix Cache**: Provider-side caching mechanisms (e.g., Anthropic prompt caching, Bedrock cache points) managed via cache prefix monitoring and breakpoint planning to maximize hit rates [proxy/CLAUDE.md:1-70]().
*   **Wire Protocol**: The underlying API grammar of an agent connection (e.g., `anthropic-messages`, `openai-chat`, `openai-responses`, `gemini-generatecontent`) mapped in agent profile specifications [packages/cli/src/agents.generated.ts:1-11]().
*   **Soft Provider**: Integrated third-party or experimental provider adapters mapped in routing catalogs with graceful degradation paths [packages/cli/src/index.ts:1-100]().

```mermaid
sequenceDiagram
    participant AG as "Agent Client"
    participant PX as "caveman-proxy (gateway/proxy.go)"
    participant CL as "CloudLink (cloudlink/link.go)"
    participant CC as "Caveman Cloud (/v1/route)"
    participant UP as "LLM Provider Upstream"

    AG->>PX: POST /v1/messages (RouteAsk)
    PX->>CL: Evaluate RouteAsk (route-ask-v1)
    alt Cloud Available & Signed In
        CL->>CC: POST /v1/route (signals, text tail)
        CC-->>CL: RouteAnswer (selected model/effort)
    else Cloud Unavailable / Timeout
        CL-->>PX: Fail-open default routing
    end
    PX->>UP: Forward transformed request (Byte-Safe)
    UP-->>PX: Stream / Response
    PX-->>AG: Return response & record stats
```
Sources: [packages/cli/src/index.ts:75-75](), [proxy/internal/cloudlink/link.go:1-178](), [proxy/CLAUDE.md:1-70]()

---

## 4. CLI, Installation & Integrations

*   **Injection Completeness**: A profile metric (`declarative`, `builder-assisted`, `code-only`) describing how fully an agent profile integrates environment variables and configuration overrides [packages/cli/src/agents.generated.ts:43-43]().
*   **Ownership Journal**: Install metadata tracking files maintained by `installer/lib/owned-install.js` that record files written during agent wrapping to ensure clean uninstalls and safe settings merging [packages/cli/src/index.ts:1-100]().
*   **Pinned Ref**: Specific git commit hashes or release tags pinned in scripts (`BINARY_RELEASE`, `BLOCKS_RELEASE`) ensuring reproducible builds and binary downloads [packages/cli/src/index.ts:43-46]().
*   **Wedge Installer**: CLI installation logic that modifies agent configuration files and inserts proxy redirection hooks [packages/cli/src/index.ts:1-100]().
*   **Modules**: Configurable CLI capability groups (e.g., `output`, `input`, `routing`, `scripts`, `browse`) managed via `packages/cli/src/modules/registry.ts` [packages/cli/src/modules/registry.ts:1-85]().
*   **Capability**: Multi-layered configuration values resolved across defaults, global settings, project files, and environment variables [packages/cli/src/modules/apply.ts:35-44]().
*   **Drift Probe**: Automated CI verification workflows that detect version drift between installed agent binaries and expected wrapper behaviors [packages/cli/src/index.ts:1-100]().
*   **Trusted Publishing**: Secure CI artifact release mechanisms utilizing signed checksums and OIDC provider verification [packages/cli/src/index.ts:1-50]().

Sources: [packages/cli/src/agents.generated.ts:1-48](), [packages/cli/src/modules/registry.ts:81-85](), [packages/cli/src/modules/apply.ts:35-44]()

---

## 5. Ecosystem & Companion Tools

*   **cavemem**: Durable BM25 memory and knowledge store (`mem/`) offering CLI, JavaScript, Python clients, and MCP integration [packages/cli/src/index.ts:1-100]().
*   **cavecrew**: Multi-agent orchestration framework (`skills/cavecrew/`) providing specialized subagent roles (investigator, builder, reviewer) and model overrides [packages/cli/src/index.ts:1-100]().
*   **Cave Score**: Quantitative metric calculated by the learn subsystem (`packages/cli/src/learn-autopilot.ts`) evaluating token savings, cache hygiene, and prompt optimization efficiency [packages/cli/src/index.ts:41-41]().

Sources: [packages/cli/src/index.ts:41-41]()