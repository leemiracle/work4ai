<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · page 6 Client Libraries and CLI · fetched 2026-11-13 -->

# Client Libraries and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/main.ts](cli/src/main.ts)
- [typescript-client/jsr.json](typescript-client/jsr.json)

</details>



## Purpose and Scope

This document provides a high-level overview of Windmill's official client libraries, SDKs, and the `wmill` CLI. These tools enable programmatic interaction with the Windmill API, local development workflows, code synchronization, and frontend embedding. 

For deep technical details, implementation specifics, and advanced usage, refer to the following child pages:
- [TypeScript Client](#6.1)
- [Python Clients](#6.2)
- [PowerShell, Go and Rust Clients](#6.3)
- [wmill CLI](#6.4)
- [Chat SDK and Embedding](#6.5)

---

## SDK Ecosystem Overview

Windmill provides a robust multi-language SDK ecosystem allowing developers to integrate workflows, execute scripts, and manage resources natively within their preferred technology stacks. All client libraries authenticate via API tokens or cookies and target the OpenAPI-defined REST API.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["wmill CLI"]
        TSClient["TypeScript SDK"]
        PyClient["Python SDK"]
        PsClient["PowerShell Module"]
    end
    
    subgraph "CodeEntitySpace"
        MainTS["cli/src/main.ts"]
        JSRConfig["typescript-client/jsr.json"]
        WmillPy["wmill / wmill_pg"]
        WindmillClientPS["WindmillClient"]
    end
    
    CLI --> MainTS
    TSClient --> JSRConfig
    PyClient --> WmillPy
    PsClient --> WindmillClientPS
```

Sources: [cli/src/main.ts:1-60](), [typescript-client/jsr.json:1-9]()

---

## Client Libraries

The official SDKs cover multiple runtime environments, ensuring type-safe access to scripts, flows, variables, and resources:

- **TypeScript Client**: Published to npm and JSR (`@windmill/windmill`), supporting dual-format exports (ESM/CJS) for browser, Node.js, Deno, and Bun environments. For details, see [TypeScript Client](#6.1).
- **Python Clients**: Includes `wmill` for general API operations and `wmill_pg` for runtime helpers (`get_variable`, `get_state`, `S3Object`) and Pandas integrations. For details, see [Python Clients](#6.2).
- **PowerShell, Go, and Rust Clients**: Cmdlets for Windows automation via `WindmillClient`, alongside dedicated Go and Rust SDKs. For details, see [PowerShell, Go and Rust Clients](#6.3).

Sources: [typescript-client/jsr.json:1-9]()

---

## wmill CLI

The `wmill` CLI serves as the primary developer tool for managing Windmill instances, synchronizing local codebases with remote workspaces, and performing local testing and bootstrapping. 

The command router is initialized in `cli/src/main.ts`, mapping subcommands such as `script`, `flow`, `app`, `workspace`, `sync`, and `dev` to their respective execution logic.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CommandRouter["CLI Command Router"]
        SyncEngine["Sync & Push/Pull"]
        DevServer["Local Development"]
    end
    
    subgraph "CodeEntitySpace"
        MainTS["cli/src/main.ts"]
        SyncModule["sync.ts"]
        DevModule["dev.ts"]
    end
    
    CommandRouter --> MainTS
    SyncEngine --> SyncModule
    DevServer --> DevModule
```

For details on configuration options, push/pull mechanics, metadata generation, and Git sync integration, see [wmill CLI](#6.4).

Sources: [cli/src/main.ts:1-60]()

---

## Chat SDK and Embedding

Windmill provides specialized SDKs for building AI-driven conversational interfaces and embedding workflows into external applications:
- **Chat SDK (`chat-sdk`)**: Integrates with `ai-sdk` and `assistant-ui` adapters, providing streaming, history management, attachment handling, and React bindings.
- **React SDK (`react-sdk`)**: Enables embedding full Windmill flows and apps as interactive chat applications.

For details, see [Chat SDK and Embedding](#6.5).

---

