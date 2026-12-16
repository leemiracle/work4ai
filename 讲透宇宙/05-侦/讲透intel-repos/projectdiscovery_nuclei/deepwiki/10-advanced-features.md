<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 10 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/fuzz/execute.go](pkg/fuzz/execute.go)
- [pkg/fuzz/fuzz.go](pkg/fuzz/fuzz.go)
- [pkg/fuzz/fuzz_test.go](pkg/fuzz/fuzz_test.go)
- [pkg/fuzz/parts.go](pkg/fuzz/parts.go)
- [pkg/fuzz/parts_frequency_test.go](pkg/fuzz/parts_frequency_test.go)
- [pkg/protocols/common/honeypotdetector/honeypotdetector.go](pkg/protocols/common/honeypotdetector/honeypotdetector.go)
- [pkg/protocols/common/honeypotdetector/honeypotdetector_test.go](pkg/protocols/common/honeypotdetector/honeypotdetector_test.go)
- [pkg/protocols/common/interactsh/const.go](pkg/protocols/common/interactsh/const.go)
- [pkg/protocols/common/interactsh/interactsh.go](pkg/protocols/common/interactsh/interactsh.go)
- [pkg/protocols/common/interactsh/interactsh_test.go](pkg/protocols/common/interactsh/interactsh_test.go)
- [pkg/protocols/http/request_fuzz.go](pkg/protocols/http/request_fuzz.go)

</details>



Nuclei includes advanced capabilities that extend beyond basic template execution to enable complex vulnerability detection scenarios. These features provide out-of-band testing, intelligent fuzzing, sophisticated payload strategies, and security boundary enforcement.

## Overview

Advanced features integrate with Nuclei's core architecture through the `protocols.ExecutorOptions` dependency injection pattern. The Runner initializes shared resources during startup, which are then made available to all protocol executors.

### Feature Categories

| Feature | Component | Documentation |
|---------|-----------|---------------|
| **OAST Testing** | `interactsh.Client` | See [Interactsh Integration (OAST)](#10.1) |
| **Fuzzing** | `fuzz.Rule`, `fuzz.GeneratedRequest` | See [Fuzzing and DAST Mode](#10.2) |
| **Network Security** | `protocolstate`, `honeypotdetector.Detector` | See [Network Policies and Security](#10.4) |
| **Input Management** | `InputProvider` interface | See [Input Formats and Target Providers](#10.5) |

**Sources:** [pkg/protocols/protocols.go:67-152](), [pkg/fuzz/execute.go:44-62](), [pkg/protocols/common/honeypotdetector/honeypotdetector.go:13-16]()

---

## System Architecture

The following diagram shows how advanced features integrate with Nuclei's execution pipeline, bridging CLI options to internal code entities:

### Advanced Feature Integration Map

```mermaid
graph TB
    subgraph "Initialization [internal/runner]"
        Options["types.Options<br/>(CLI/Config)"]
        RunnerNew["runner.New()"]
    end
    
    subgraph "Shared Resources [pkg/protocols]"
        Interactsh["interactsh.Client<br/>(OAST detection)"]
        RateLimiter["ratelimit.Limiter<br/>(Request throttling)"]
        Honeypot["honeypotdetector.Detector<br/>(Honeypot detection)"]
        FuzzStats["fuzz.stats.DB<br/>(Fuzzing metrics)"]
        HostErrors["hosterrorscache.CacheInterface<br/>(Error tracking)"]
    end
    
    subgraph "Dependency Injection"
        ExecutorOptions["protocols.ExecutorOptions"]
    end
    
    subgraph "Protocol Execution [pkg/protocols/*]"
        HTTPProtocol["HTTP Protocol<br/>(executeFuzzingRule)"]
        DNSProtocol["DNS Protocol"]
        NetworkProtocol["Network Protocol"]
        JSProtocol["JavaScript Protocol"]
    end
    
    Options --> RunnerNew
    RunnerNew --> Interactsh
    RunnerNew --> RateLimiter
    RunnerNew --> Honeypot
    RunnerNew --> FuzzStats
    RunnerNew --> HostErrors
    
    Interactsh --> ExecutorOptions
    RateLimiter --> ExecutorOptions
    Honeypot --> ExecutorOptions
    FuzzStats --> ExecutorOptions
    HostErrors --> ExecutorOptions
    
    ExecutorOptions --> HTTPProtocol
    ExecutorOptions --> DNSProtocol
    ExecutorOptions --> NetworkProtocol
    ExecutorOptions --> JSProtocol
```

**Sources:** [pkg/protocols/protocols.go:67-152](), [pkg/protocols/http/request_fuzz.go:37-52](), [pkg/fuzz/execute.go:130-139]()

---

## Component Initialization

Advanced features are initialized in the runner with configuration from `types.Options`. The initialization sequence provides dependencies to the `ExecutorOptions` struct [pkg/protocols/protocols.go:67-152]().

### Interactsh Client
The OAST client manages unique URL generation, background polling, and LRU caching of interactions [pkg/protocols/common/interactsh/interactsh.go:30-56](). It uses `gcache` for `requests` (interactsh-url to event) and `interactions` (unique-id to server interactions) [pkg/protocols/common/interactsh/interactsh.go:39-41]().

### Fuzzing Components
Fuzzing utilizes `fuzz.Rule` for defining mutations [pkg/fuzz/fuzz.go:12-103](). It integrates with `fuzz.stats.DB` to record component events like URL, component type, and name [pkg/fuzz/execute.go:130-139](). Parameter deduplication is handled via `FuzzParamsFrequency` (a `frequency.Tracker`) to skip redundant fuzzing of frequent parameters [pkg/fuzz/parts.go:182-190]().

### Honeypot Detection
The `honeypotdetector.Detector` tracks likelihood by counting distinct template matches per normalized host via `RecordMatch` [pkg/protocols/common/honeypotdetector/honeypotdetector.go:45-77](). Once a threshold is crossed, the host is flagged via `hostState.flagged` [pkg/protocols/common/honeypotdetector/honeypotdetector.go:21-22]().

**Sources:** [pkg/protocols/common/interactsh/interactsh.go:30-56](), [pkg/fuzz/fuzz.go:12-103](), [pkg/fuzz/execute.go:130-139](), [pkg/protocols/common/honeypotdetector/honeypotdetector.go:13-22]()

---

## Interactsh Integration (OAST)

Interactsh provides out-of-band application security testing (OAST) capabilities, enabling detection of vulnerabilities like blind SSRF or blind XXE.

### OAST Lifecycle

```mermaid
graph LR
    Template["Template Variable<br/>'{{interactsh-url}}'"] --> Register["interactsh.Client.poll()<br/>Background Polling"]
    Register --> Request["Protocol Executor<br/>executeFuzzingRule"]
    Request --> Interaction["Target Interaction<br/>(DNS/HTTP/SMTP)"]
    Interaction --> Process["processInteractionForRequest()<br/>Correlate Interaction"]
    Process --> Matcher["operators.Operators.Execute()<br/>Match OAST Data"]
```

The `interactsh.Client` polls the server [pkg/protocols/common/interactsh/interactsh.go:78-134]() and correlates incoming interactions with original requests using a `UniqueID` [pkg/protocols/common/interactsh/interactsh.go:103-128](). It also supports a `stop-at-first-match` attribute to optimize execution [pkg/protocols/common/interactsh/interactsh.go:121-126]().

For detailed information on OAST template patterns, see [Interactsh Integration (OAST)](#10.1).

**Sources:** [pkg/protocols/common/interactsh/interactsh.go:78-134](), [pkg/protocols/common/interactsh/interactsh.go:154-189]()

---

## Fuzzing and DAST Mode

Nuclei provides sophisticated fuzzing through rule-based parameter mutation and a DAST (Dynamic Application Security Testing) mode.

### Fuzzing Execution Logic
The HTTP protocol uses `executeFuzzingRule` to determine if a target should be fuzzed [pkg/protocols/http/request_fuzz.go:37-52](). It then calls `executeAllFuzzingRules`, which iterates through `Fuzzing` rules defined in the template [pkg/protocols/http/request_fuzz.go:124-175]().

### Fuzzing Rule Structure
A `fuzz.Rule` defines:
*   **Part**: Which section to fuzz (query, header, path, body, cookie, or full request) [pkg/fuzz/fuzz.go:34]().
*   **Type**: Mutation strategy (replace, prefix, postfix, infix, or replace-regex) [pkg/fuzz/fuzz.go:23]().
*   **Mode**: Execution strategy (single vs multiple values) [pkg/fuzz/fuzz.go:55]().

For comprehensive fuzzing rule syntax and DAST server configuration, see [Fuzzing and DAST Mode](#10.2).

**Sources:** [pkg/protocols/http/request_fuzz.go:37-175](), [pkg/fuzz/fuzz.go:12-103](), [pkg/fuzz/execute.go:92-150]()

---

## Network Policies and Security

Nuclei implements access controls to prevent unauthorized scanning and enforce security boundaries.

### Security Enforcement Layers

1.  **Honeypot Detection**: The `honeypotdetector.Detector` identifies security traps. It uses `normalizeHostKey` to ensure different input formats (e.g., scheme variations, trailing slashes) map to the same host identity [pkg/protocols/common/honeypotdetector/honeypotdetector.go:126-175]().
2.  **Host Errors Cache**: The `HostErrorsCache` tracks unresponsive hosts and automatically skips them during fuzzing if the host is marked as error-prone [pkg/protocols/http/request_fuzz.go:181-183]().
3.  **Frequency Tracking**: The `FuzzParamsFrequency` tracker prevents scanning of highly repetitive parameters to avoid WAF triggers or redundant processing [pkg/fuzz/parts.go:182-190]().

For detailed network policy configuration, see [Network Policies and Security](#10.4).

**Sources:** [pkg/protocols/common/honeypotdetector/honeypotdetector.go:126-175](), [pkg/protocols/http/request_fuzz.go:181-183](), [pkg/fuzz/parts.go:182-190]()

---

## Input Formats and Target Providers

Nuclei supports diverse input formats beyond simple URL lists, allowing integration with modern development and security workflows.

### Supported Providers

*   **Input Context**: Fuzzing rules operate on `contextargs.Context`, which wraps the target input and optional request/response pairs [pkg/fuzz/execute.go:44-46]().
*   **Dynamic Discovery**: Target components are parsed dynamically via `component.Parse(input.BaseRequest)` to identify fuzzable points in queries, headers, and bodies [pkg/fuzz/execute.go:107-112]().

For detailed target provider implementation, see [Input Formats and Target Providers](#10.5).

**Sources:** [pkg/fuzz/execute.go:44-46](), [pkg/fuzz/execute.go:107-112]()

---

