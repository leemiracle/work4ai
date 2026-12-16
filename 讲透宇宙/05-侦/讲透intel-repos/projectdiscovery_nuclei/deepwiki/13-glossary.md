<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_ES.md](README_ES.md)
- [README_ID.md](README_ID.md)
- [README_JP.md](README_JP.md)
- [README_KR.md](README_KR.md)
- [README_PT-BR.md](README_PT-BR.md)
- [README_TR.md](README_TR.md)
- [SYNTAX-REFERENCE.md](SYNTAX-REFERENCE.md)
- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [internal/tests/integration/fuzz_test.go](internal/tests/integration/fuzz_test.go)
- [internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml](internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml)
- [lib/config.go](lib/config.go)
- [lib/config_test.go](lib/config_test.go)
- [lib/example_test.go](lib/example_test.go)
- [lib/internal_test.go](lib/internal_test.go)
- [lib/multi.go](lib/multi.go)
- [lib/sdk.go](lib/sdk.go)
- [lib/sdk_private.go](lib/sdk_private.go)
- [nuclei-jsonschema.json](nuclei-jsonschema.json)
- [pkg/catalog/loader/loader.go](pkg/catalog/loader/loader.go)
- [pkg/catalog/loader/loader_test.go](pkg/catalog/loader/loader_test.go)
- [pkg/input/README.md](pkg/input/README.md)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/dns/dns.go](pkg/protocols/dns/dns.go)
- [pkg/protocols/dns/dns_test.go](pkg/protocols/dns/dns_test.go)
- [pkg/protocols/dns/dns_types.go](pkg/protocols/dns/dns_types.go)
- [pkg/protocols/dns/dns_types_test.go](pkg/protocols/dns/dns_types_test.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/compile.go](pkg/templates/compile.go)
- [pkg/templates/compile_test.go](pkg/templates/compile_test.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)
- [pkg/templates/parser.go](pkg/templates/parser.go)
- [pkg/templates/parser_test.go](pkg/templates/parser_test.go)
- [pkg/templates/signer/tmpl_signer.go](pkg/templates/signer/tmpl_signer.go)
- [pkg/templates/signer/tmpl_signer_test.go](pkg/templates/signer/tmpl_signer_test.go)
- [pkg/templates/templates.go](pkg/templates/templates.go)
- [pkg/templates/templates_doc.go](pkg/templates/templates_doc.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Nuclei project. It is intended to help onboarding engineers navigate the logic and data structures of the scanner.

## Core Concepts

### Runner
The central orchestrator of the Nuclei execution process. It handles the lifecycle of a scan, including option parsing, template loading, target provider initialization, and result reporting.
*   **Implementation**: `Runner` struct in [internal/runner/runner.go:83-111]().
*   **Key Functions**: `New` [internal/runner/runner.go:114-181]() initializes the environment; `Execute` starts the scanning process.
*   **CLI Entrypoint**: The `main` function in [cmd/nuclei/main.go:57-230]() configures global state and invokes the `Runner`.

### Template
A YAML file that defines the vulnerability detection logic. It contains metadata (`info`), the execution strategy (`flow` or `requests`), and detection criteria (`matchers`).
*   **Implementation**: `Template` struct in [pkg/templates/templates_doc.go:11-37]().
*   **Schema**: Defined in [nuclei-jsonschema.json:4-5]().
*   **Syntax**: Detailed in [SYNTAX-REFERENCE.md:5-43]().

### Protocol
The communication layer used to interact with targets. Nuclei supports multiple protocols including HTTP, DNS, TCP (Network), SSL, Javascript, and Code.
*   **Interface**: `Request` interface in [pkg/protocols/protocols.go:52-70]().
*   **Registry**: Protocols are identified by `ProtocolType` constants in [pkg/templates/types/types.go:21-46]().
*   **Protocol Definitions**: JSON schema definitions for various protocols like `code.Request` [nuclei-jsonschema.json:22-93]() and `dns.Request` [nuclei-jsonschema.json:135-225]().

### ExecutorOptions
A dependency injection container passed to every protocol executor. It provides access to shared resources like the template catalog, output writers, rate limiters, and the Interactsh client.
*   **Implementation**: `ExecutorOptions` struct in [pkg/protocols/protocols.go:146-215]().
*   **Sources**: [pkg/protocols/protocols.go:146-215](), [internal/runner/runner.go:83-111]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSL** | Domain Specific Language used for complex matching logic and variable evaluation. | [pkg/operators/common/dsl/dsl.go]() |
| **OAST** | Out-of-Band Application Security Testing. Handled via the Interactsh integration. | [pkg/protocols/common/interactsh/interactsh.go]() |
| **SPM** | Stop-at-First-Match. An optimization that halts a template's execution on a target once a finding is confirmed. | [pkg/templates/templates_doc.go:363-370]() |
| **PDCP** | ProjectDiscovery Cloud Platform. Integration for uploading results and managing templates. | [internal/pdcp/pdcp.go]() |
| **DAST** | Dynamic Application Security Testing. Refers to the server mode that receives external traffic for fuzzing. | [internal/runner/runner.go:110]() |
| **LFA** | Local File Access. A security setting governing whether templates can access the local filesystem. | [pkg/protocols/common/protocolstate/state.go:66-70]() |

**Sources**: [pkg/types/types.go:132-159](), [internal/runner/runner.go:108-111](), [pkg/protocols/common/protocolstate/state.go:56-71]().

---

## Data Flow Diagrams

### Natural Language to Code: Template Execution
This diagram bridges the conceptual "Scan Request" to the specific Go entities that process it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs 'nuclei -u target -t cve.yaml'"]
        Logic["Vulnerability Logic"]
    end

    subgraph "Code Entity Space"
        Runner["Runner (internal/runner/runner.go)"]
        Store["loader.Store (pkg/catalog/loader/loader.go)"]
        Exec["protocols.Executer (pkg/protocols/protocols.go)"]
        Template["templates.Template (pkg/templates/templates_doc.go)"]
        
        User -->|Initializes| Runner
        Runner -->|Loads via| Store
        Store -->|Parses into| Template
        Template -->|Compiled to| Exec
        Exec -->|Executes against| Target["contextargs.Context (pkg/protocols/common/contextargs/contextargs.go)"]
    end
```
**Sources**: [internal/runner/runner.go:114-181](), [pkg/catalog/loader/loader.go:82-112](), [pkg/templates/templates_doc.go:11-37]().

### Natural Language to Code: Protocol State & Dialing
This diagram maps the concept of "Making a Network Connection" to the underlying code structures that enforce security and reuse connections.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Conn["'Connect to Target'"]
        Policy["'Block Local IPs'"]
    end

    subgraph "Code Entity Space"
        Init["protocolstate.Init (pkg/protocols/common/protocolstate/state.go)"]
        Dialers["protocolstate.Dialers (pkg/protocols/common/protocolstate/state.go)"]
        FastDialer["fastdialer.Dialer (github.com/projectdiscovery/fastdialer)"]
        NetPolicy["networkpolicy.Options (pkg/protocols/common/protocolstate/state.go)"]

        Conn -->|Managed by| Dialers
        Dialers -->|Uses| FastDialer
        Policy -->|Configured in| NetPolicy
        NetPolicy -->|Applied to| FastDialer
        Init -->|Constructs| Dialers
    end
```
**Sources**: [pkg/protocols/common/protocolstate/state.go:56-101](), [pkg/protocols/common/protocolstate/state.go:195-200]().

---

## Domain Concepts

### Host Errors Cache
A mechanism to track failures per host. If a host exceeds the `MaxHostError` threshold, it is skipped to improve scan performance and avoid hitting dead targets.
*   **Implementation**: `CacheInterface` in [pkg/protocols/common/hosterrorscache/cache.go]().
*   **Configuration**: `MaxHostError` and `NoHostErrors` in [pkg/types/types.go:131-136]().

### Interactsh
The client for ProjectDiscovery's OAST (Out-of-Band) server. It generates unique URLs (e.g., `c2m...oast.me`) and polls the server to see if the target triggered a DNS/HTTP interaction.
*   **Implementation**: `Client` in [pkg/protocols/common/interactsh/interactsh.go]().
*   **Usage in Options**: [pkg/types/types.go:85-88]().

### Template Catalog
The abstraction layer for finding and reading template files from various sources (local disk, GitHub, S3, Azure, GitLab).
*   **Interface**: `Catalog` in [pkg/catalog/catalog.go]().
*   **Disk Implementation**: [pkg/catalog/disk/disk.go]().
*   **Custom Providers**: Defined in the template loading logic [pkg/catalog/loader/loader.go:115-142]().

### Protocol State
Global state shared across the application, primarily the `Dialer` and network policy configurations.
*   **Implementation**: `protocolstate` package in [pkg/protocols/common/protocolstate/state.go]().
*   **Network Policy**: Used to prevent SSRF by restricting access to local/private IP ranges [pkg/protocols/common/protocolstate/state.go:94-101]().
*   **HTTP Client Pool**: Transports are evicted after 90 seconds of inactivity to clean up connections [pkg/protocols/common/protocolstate/state.go:193-194]().

### Memory Guardian
A background process that monitors memory usage and dynamically adjusts the number of concurrent threads or pauses execution to prevent OOM (Out of Memory) crashes.
*   **Implementation**: `ActiveMemGuardian` in [pkg/protocols/common/protocolstate/state.go:225]().

---

## File System Constants
Nuclei uses several hidden files for configuration and template management, defined in [pkg/catalog/config/constants.go]().

| File/Directory | Purpose |
| :--- | :--- |
| `.templates-config.json` | Stores template version and path metadata. |
| `nuclei-templates` | Default directory name for official templates. |
| `.nuclei-ignore` | List of templates or tags to exclude globally. |
| `.checksum` | Verification hashes for official templates. |
| `.templates-index` | Contains index of official nuclei templates. |
| `config.yaml` | Main CLI configuration file. |

**Sources**: [pkg/catalog/config/constants.go:23-44]().