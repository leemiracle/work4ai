<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 3 Vision Providers · fetched 2026-11-13 -->

# Vision Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/modlens/references/configure.md](skills/modlens/references/configure.md)
- [src/doctor.ts](src/doctor.ts)
- [src/providers/anthropicApi.ts](src/providers/anthropicApi.ts)
- [src/providers/antigravity.ts](src/providers/antigravity.ts)
- [src/providers/availability.test.ts](src/providers/availability.test.ts)
- [src/providers/availability.ts](src/providers/availability.ts)
- [src/providers/claudeCli.ts](src/providers/claudeCli.ts)
- [src/providers/geminiApi.ts](src/providers/geminiApi.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/openaiCompat.ts](src/providers/openaiCompat.ts)
- [src/util/json.test.ts](src/util/json.test.ts)
- [src/util/json.ts](src/util/json.ts)

</details>



The Vision Provider system is a pluggable architecture that allows ModLens to orchestrate image analysis across multiple local tools and remote APIs. It abstracts the differences between subprocess-based agents (like `antigravity-cli`) and direct HTTP-based providers (like `gemini-api`) through a unified interface.

### The VisionProvider Interface

All providers implement the `VisionProvider` interface, which defines how to construct a request, parse the result, and handle failures. Providers are categorized into two execution styles:
1.  **Subprocess Providers**: Implement `buildInvocation` and `parseOutput` to interact with external CLI tools [src/providers/index.ts:48-49]().
2.  **API Providers**: Implement a direct `execute` method using `fetch` [src/providers/index.ts:50]().

The system uses a central `PROVIDERS` registry to map canonical names and aliases to their respective implementations [src/providers/index.ts:64-76]().

Vision Provider Registry Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Aliases)"
        A["'agy' / 'antigravity'"]
        B["'gemini'"]
        C["'openai-compat'"]
        D["'claude'"]
        E["'claude-code'"]
    end

    subgraph "Code Entity Space (PROVIDERS Registry)"
        direction LR
        Registry["PROVIDERS Record"]
        P1["antigravityCliProvider"]
        P2["geminiApiProvider"]
        P3["openaiCompatProvider"]
        P4["anthropicApiProvider"]
        P5["claudeCliProvider"]
    end

    A --> P1
    B --> P2
    C --> P3
    D --> P4
    E --> P5
    Registry -.-> P1
    Registry -.-> P2
    Registry -.-> P3
    Registry -.-> P4
    Registry -.-> P5
```
Sources: [src/providers/index.ts:43-76](), [src/providers/index.ts:96-100]()

### Provider Types

ModLens currently supports five canonical providers, each suited for different environments and cost profiles.

| Provider | Type | Primary Logic Entity | Key Characteristic |
| :--- | :--- | :--- | :--- |
| `antigravity-cli` | Subprocess | `buildAntigravityInvocation` | Default, zero-config, uses `agy` CLI. |
| `gemini-api` | API | `executeGeminiApi` | Fastest free route, enforced JSON schema. |
| `openai` | API | `executeOpenaiCompat` | Compatible with any OpenAI-style VLM endpoint. |
| `anthropic` | API | `executeAnthropicApi` | Uses forced tool calls for schema enforcement. |
| `claude-cli` | Subprocess | `buildClaudeCliInvocation` | Rides existing `claude` login; local files only. |

For implementation details on the CLI-based provider, see [antigravity-cli Provider](#3.1). For details on the network-based providers, see [API Providers (gemini-api, openai, anthropic, claude-cli)](#3.2).

Sources: [src/providers/antigravity.ts:27-66](), [src/providers/geminiApi.ts:16-94](), [src/providers/openaiCompat.ts:15-104](), [src/providers/anthropicApi.ts:17-105](), [src/providers/claudeCli.ts:28-61]()

### Availability and Failover Logic

A provider is considered "available" if its prerequisites are met: subprocess binaries must be found on the system `PATH`, and API providers must have their required settings (like `apiKey`) present in the config or environment [src/providers/availability.ts:85-99]().

ModLens constructs a `providerChain` based on the input type:
*   **Local Images**: Prioritize agents (`antigravity-cli`) to avoid network egress [src/providers/availability.ts:107-113]().
*   **Remote URLs**: Prioritize API providers (`gemini-api`) to utilize server-side fetching and SSRF guards [src/providers/availability.ts:114-115]().

Provider Availability and Selection Flow
```mermaid
graph TD
    Start(["Input Image"]) --> Kind{Input Kind?}
    Kind -- "Local Path" --> LocalChain["LOCAL_FAILOVER_ORDER"]
    Kind -- "Remote URL" --> RemoteChain["REMOTE_FAILOVER_ORDER"]
    
    LocalChain --> Filter["providerAvailable() Check"]
    RemoteChain --> Filter
    
    Filter --> ConfigCheck{"config.provider set?"}
    ConfigCheck -- "Yes" --> Reorder["Move preferred to front"]
    ConfigCheck -- "No" --> FinalChain["Final Provider List"]
    Reorder --> FinalChain
    
    FinalChain --> Exec["analyzeImage Orchestrator"]
```

For a deep dive into how the chain is built and prioritized, see [Provider Availability & Failover Chain](#3.3).

Sources: [src/providers/availability.ts:1-7](), [src/providers/availability.ts:101-122](), [src/doctor.ts:110-149]()

### Diagnostic Visibility

The `modlens doctor` command provides a detailed view of the provider system state. It inspects:
*   **Binary Resolution**: Locates binaries like `agy` or `claude` on the `PATH` [src/doctor.ts:116-126]().
*   **Setting Provenance**: Tracks whether an API key came from an environment variable (e.g., `GEMINI_API_KEY`) or the `config.json` file [src/doctor.ts:130-135]().
*   **Chain Reporting**: Displays the exact failover sequence for both local and remote inputs [src/doctor.ts:50-51]().

Sources: [src/doctor.ts:28-38](), [src/doctor.ts:110-149](), [skills/modlens/references/configure.md:48-50]()

---

