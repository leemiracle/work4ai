<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 3 Template System · fetched 2026-11-19 -->

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SYNTAX-REFERENCE.md](SYNTAX-REFERENCE.md)
- [nuclei-jsonschema.json](nuclei-jsonschema.json)
- [pkg/catalog/loader/loader.go](pkg/catalog/loader/loader.go)
- [pkg/catalog/loader/loader_test.go](pkg/catalog/loader/loader_test.go)
- [pkg/protocols/dns/dns.go](pkg/protocols/dns/dns.go)
- [pkg/protocols/dns/dns_test.go](pkg/protocols/dns/dns_test.go)
- [pkg/protocols/dns/dns_types.go](pkg/protocols/dns/dns_types.go)
- [pkg/protocols/dns/dns_types_test.go](pkg/protocols/dns/dns_types_test.go)
- [pkg/templates/compile.go](pkg/templates/compile.go)
- [pkg/templates/compile_test.go](pkg/templates/compile_test.go)
- [pkg/templates/parser.go](pkg/templates/parser.go)
- [pkg/templates/parser_stats.go](pkg/templates/parser_stats.go)
- [pkg/templates/parser_test.go](pkg/templates/parser_test.go)
- [pkg/templates/signer/tmpl_signer.go](pkg/templates/signer/tmpl_signer.go)
- [pkg/templates/signer/tmpl_signer_test.go](pkg/templates/signer/tmpl_signer_test.go)
- [pkg/templates/stats.go](pkg/templates/stats.go)
- [pkg/templates/templates.go](pkg/templates/templates.go)
- [pkg/templates/templates_doc.go](pkg/templates/templates_doc.go)
- [pkg/templates/templates_utils.go](pkg/templates/templates_utils.go)
- [pkg/templates/workflows.go](pkg/templates/workflows.go)

</details>



The Template System is the core mechanism in Nuclei that defines vulnerability checks through declarative YAML/JSON files. This document covers template structure, lifecycle, parsing, compilation, and validation. For information about template execution strategies and protocol-specific request handling, see [Protocol Handlers](#4). For information about template installation and updates from the nuclei-templates repository, see [Template Management](#3.3).

## Overview

Templates are declarative configuration files that specify what to test and how to test it. Each template contains:

- **Unique identifier** and metadata describing what it detects.
- **One or more protocol requests** (HTTP, DNS, Network, SSL, etc.).
- **Matchers and extractors** to identify vulnerabilities and extract data from responses.
- **Optional variables, constants, and flow control** for complex detection logic.

Templates follow a standardized YAML/JSON schema defined in [nuclei-jsonschema.json:1-1979]() and documented in [SYNTAX-REFERENCE.md:1-4714](). The template system transforms these declarative definitions into executable protocol handlers through a three-phase pipeline: **loading → parsing → compilation**.

Title: Template Processing Pipeline
```mermaid
graph LR
    YAMLFile["YAML Template File"] --> Parser["Parser<br/>pkg/templates/parser.go"]
    Parser --> ParsedTemplate["Parsed Template<br/>templates.Template struct"]
    ParsedTemplate --> Compiler["Compiler<br/>pkg/templates/compile.go"]
    Compiler --> Executer["Protocol Executer<br/>protocols.Executer"]
    Executer --> Execution["Template Execution"]
    
    Cache1["parsedTemplatesCache"] -.cached.-> Parser
    Cache2["compiledTemplatesCache"] -.cached.-> Compiler
```
Sources: [pkg/templates/compile.go:106-173](), [pkg/templates/parser.go:20-36](), [SYNTAX-REFERENCE.md:5-7]()

## Template Structure

### Basic Template Schema

Every template consists of three mandatory sections: `id`, `info`, and at least one protocol request type.

```yaml
id: example-template-id
info:
  name: Example Template Name
  author: pdteam
  severity: high
  description: Template description
  
http:
  - method: GET
    path:
      - "{{BaseURL}}/vulnerable-path"
    matchers:
      - type: word
        words:
          - "vulnerability indicator"
```

The `Template` struct is defined in [pkg/templates/templates.go:36-164]():

| Field | Type | Description |
|-------|------|-------------|
| `ID` | `string` | Unique identifier matching pattern `^([a-zA-Z0-9]+[-_])*[a-zA-Z0-9]+$` [pkg/templates/templates.go:49]() |
| `Info` | `model.Info` | Metadata block with name, author, severity, tags, etc. [pkg/templates/templates.go:54]() |
| `Flow` | `string` | Optional JavaScript code defining execution flow [pkg/templates/templates.go:66]() |
| `RequestsHTTP` | `[]*http.Request` | HTTP protocol requests [pkg/templates/templates.go:72]() |
| `RequestsDNS` | `[]*dns.Request` | DNS protocol requests [pkg/templates/templates.go:84]() |
| `RequestsNetwork` | `[]*network.Request` | TCP/Network protocol requests [pkg/templates/templates.go:95]() |
| `RequestsFile` | `[]*file.Request` | File system protocol requests [pkg/templates/templates.go:89]() |
| `RequestsHeadless` | `[]*headless.Request` | Browser automation requests [pkg/templates/templates.go:105]() |
| `RequestsSSL` | `[]*ssl.Request` | SSL/TLS protocol requests [pkg/templates/templates.go:108]() |
| `RequestsWebsocket` | `[]*websocket.Request` | WebSocket protocol requests [pkg/templates/templates.go:111]() |
| `RequestsWHOIS` | `[]*whois.Request` | WHOIS protocol requests [pkg/templates/templates.go:114]() |
| `RequestsCode` | `[]*code.Request` | Code execution protocol requests [pkg/templates/templates.go:117]() |
| `RequestsJavascript` | `[]*javascript.Request` | JavaScript protocol requests [pkg/templates/templates.go:120]() |
| `Variables` | `variables.Variable` | Template-scoped variables [pkg/templates/templates.go:143]() |
| `Constants` | `map[string]interface{}` | Template-scoped constants [pkg/templates/templates.go:147]() |
| `SelfContained` | `bool` | Marks template as self-contained [pkg/templates/templates.go:129]() |
| `StopAtFirstMatch` | `bool` | Stop execution on first successful match [pkg/templates/templates.go:133]() |

Sources: [pkg/templates/templates.go:36-164](), [SYNTAX-REFERENCE.md:18-364]()

### Info Block Metadata

The `Info` block contains template metadata used for filtering, classification, and reporting:

Title: Info Metadata Structure
```mermaid
graph TD
    Info["model.Info"] --> Name["name: string<br/>Short descriptive name"]
    Info --> Author["author: StringSlice<br/>Template authors"]
    Info --> Severity["severity: Holder<br/>info/low/medium/high/critical"]
    Info --> Tags["tags: StringSlice<br/>Filterable tags"]
    Info --> Description["description: string<br/>Detailed description"]
    Info --> Reference["reference: RawStringSlice<br/>Related URLs"]
    Info --> Classification["classification: Classification<br/>CVE, CWE, CVSS data"]
    Info --> Metadata["metadata: map[string]interface{}<br/>Custom key-value pairs"]
```
Sources: [pkg/templates/templates_doc.go:59-65](), [SYNTAX-REFERENCE.md:49-71]()

## Template Lifecycle

### Loading and Parsing Pipeline

Templates progress through a multi-stage pipeline from raw YAML/JSON files to executable protocol handlers. The `loader.Store` orchestrates the discovery and high-level filtering of templates [pkg/catalog/loader/loader.go:82-112]().

Title: Template Loading Sequence
```mermaid
sequenceDiagram
    participant File as Template File
    participant Parser as templates.Parser
    participant Cache1 as parsedTemplatesCache
    participant Compiler as templates.compile.go
    participant Cache2 as compiledTemplatesCache
    
    File->>Parser: ParseTemplate(path)
    Parser->>Cache1: Check Cache
    
    alt Cache Hit
        Cache1-->>Parser: Return Template
    else Cache Miss
        Parser->>Parser: yamlutil.Unmarshal
        Parser->>Cache1: Store Template
    end
    
    Parser->>Compiler: Parse(path, options)
    Compiler->>Cache2: Check Cache
    
    alt Cache Hit
        Cache2-->>Compiler: Return Compiled Template
    else Cache Miss
        Compiler->>Compiler: ParseTemplateFromReader
        Compiler->>Compiler: updateRequestOptions
        Compiler->>Cache2: Store Compiled Template
    end
```
Sources: [pkg/templates/compile.go:106-204](), [pkg/templates/parser.go:138-199](), [pkg/catalog/loader/loader.go:145-201]()

### Parser Implementation

The `Parser` struct in [pkg/templates/parser.go:20-36]() maintains two separate caches:

- **parsedTemplatesCache**: Stores lightweight parsed structures used for validation and filtering [pkg/templates/parser.go:27]().
- **compiledTemplatesCache**: Stores fully compiled templates with protocol requests and executors [pkg/templates/parser.go:33]().

The parsing logic in [pkg/templates/parser.go:138-199]() handles both YAML and JSON formats. It supports a `NoStrictSyntax` mode which allows unknown fields in the input [pkg/templates/parser.go:174-184]().

### Workflows

Workflows orchestrate the execution of *multiple* template files. They allow for complex chaining where the output of one template triggers a set of sub-templates. The logic for compiling these is found in [pkg/templates/workflows.go:15-22]().

Title: Workflow Recursive Compilation
```mermaid
graph TD
    Workflow["workflows.Workflow"] --> ParseW["parseWorkflow"]
    ParseW --> SubT["Subtemplates"]
    ParseW --> Matchers["Matchers"]
    Matchers --> SubT2["Subtemplates"]
    SubT --> ParseW
    SubT2 --> ParseW
    ParseW --> ExecuterPair["ProtocolExecuterPair"]
```
Sources: [pkg/templates/workflows.go:24-57](), [pkg/templates/templates.go:124-125]()

## Child Pages
- [Template Structure and Syntax](#3.1) — Detailed documentation of every YAML field and JSON schema.
- [Template Loading and Compilation](#3.2) — Deep dive into the `Parser` and `Compiler` internals.
- [Template Management](#3.3) — Documentation for `TemplateManager` and template providers.
- [Variables, Constants, and DSL](#3.5) — Reference for helper functions and expression evaluation.
- [Workflows](#3.6) — Guide to multi-template orchestration.
- [Flow Orchestration](#3.7) — JavaScript-based logic within a single template.

Sources: [pkg/templates/templates.go:1-164](), [pkg/templates/compile.go:1-229](), [pkg/templates/parser.go:1-222](), [pkg/templates/workflows.go:1-148](), [SYNTAX-REFERENCE.md:1-364]()

---

