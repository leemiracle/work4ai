<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · extra page AI Framework Integration Packages · fetched 2026-11-19 -->

# AI Framework Integration Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/helm_chart/opik/Chart.yaml](deployment/helm_chart/opik/Chart.yaml)
- [sdks/typescript/package-lock.json](sdks/typescript/package-lock.json)
- [sdks/typescript/package.json](sdks/typescript/package.json)
- [sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json](sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-gemini/package.json](sdks/typescript/src/opik/integrations/opik-gemini/package.json)
- [sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json](sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-langchain/package.json](sdks/typescript/src/opik/integrations/opik-langchain/package.json)
- [sdks/typescript/src/opik/integrations/opik-openai/package-lock.json](sdks/typescript/src/opik/integrations/opik-openai/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-openai/package.json](sdks/typescript/src/opik/integrations/opik-openai/package.json)
- [sdks/typescript/src/opik/integrations/opik-otel/package-lock.json](sdks/typescript/src/opik/integrations/opik-otel/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-otel/package.json](sdks/typescript/src/opik/integrations/opik-otel/package.json)
- [sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json](sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-vercel/package.json](sdks/typescript/src/opik/integrations/opik-vercel/package.json)
- [version.txt](version.txt)

</details>



## Purpose and Scope

This document describes the TypeScript integration packages that extend the core Opik SDK to support specific AI frameworks and model providers. These packages provide instrumentation and tracing capabilities for LangChain, OpenAI, Google Gemini, Vercel AI SDK, and OpenTelemetry. Each integration is distributed as a separate npm package with peer dependencies on both the core `opik` package and the target framework.

For information about the core TypeScript SDK package structure and build system, see page 5.1.1. For details on version management across all packages, see page 5.1.3.

Sources: [sdks/typescript/package.json:1-121](), [sdks/typescript/src/opik/integrations/opik-langchain/package.json:1-73]()

## Package Architecture

The TypeScript SDK uses a modular architecture where each AI framework integration is published as a separate npm package. This approach provides several benefits:

- **Optional dependencies**: Users only install integrations they need.
- **Independent versioning**: Integration packages can evolve with their target frameworks.
- **Smaller bundle sizes**: Applications don't include unused integration code.
- **Clear separation of concerns**: Each package focuses on a single framework.

All integration packages share a common structure and follow consistent patterns for configuration, exports, and peer dependencies.

**Package Organization and Code Entities**

```mermaid
graph TB
    subgraph "Core Package"
        CoreOpik["opik package<br/>sdks/typescript/"]
    end
    
    subgraph "Integration Packages"
        LangChain["opik-langchain<br/>sdks/typescript/src/opik/integrations/opik-langchain"]
        OpenAI["opik-openai<br/>sdks/typescript/src/opik/integrations/opik-openai"]
        Gemini["opik-gemini<br/>sdks/typescript/src/opik/integrations/opik-gemini"]
        Vercel["opik-vercel<br/>sdks/typescript/src/opik/integrations/opik-vercel"]
        OTel["opik-otel<br/>sdks/typescript/src/opik/integrations/opik-otel"]
    end
    
    subgraph "Target Frameworks"
        LC["@langchain/core"]
        OAI["openai"]
        GEM["@google/genai"]
        AI["Vercel AI SDK<br/>@opentelemetry/sdk-node"]
        OTEL_API["@opentelemetry/api"]
    end
    
    LangChain -->|peer dependency| CoreOpik
    OpenAI -->|peer dependency| CoreOpik
    Gemini -->|peer dependency| CoreOpik
    Vercel -->|peer dependency| CoreOpik
    OTel -->|peer dependency| CoreOpik
    
    LangChain -->|peer dependency| LC
    OpenAI -->|peer dependency| OAI
    Gemini -->|peer dependency| GEM
    Vercel -->|peer dependency| AI
    OTel -->|peer dependency| OTEL_API
```

Sources: [sdks/typescript/package.json:1-119](), [sdks/typescript/src/opik/integrations/opik-langchain/package.json:1-73](), [sdks/typescript/src/opik/integrations/opik-openai/package.json:1-73](), [sdks/typescript/src/opik/integrations/opik-gemini/package.json:1-79](), [sdks/typescript/src/opik/integrations/opik-vercel/package.json:1-81]()

## Integration Package Details

### opik-langchain

**Location**: [sdks/typescript/src/opik/integrations/opik-langchain/]()

The `opik-langchain` package provides integration with LangChain.js, enabling automatic tracing of LangChain chains, agents, and tool calls.

**Package Configuration**:

| Property | Value |
|----------|-------|
| Package Name | `opik-langchain` |
| Version | 2.2.113 |
| Main Entry | `dist/index.cjs` |
| Module Entry | `dist/index.js` |
| Types | `dist/index.d.ts` |
| License | Apache-2.0 |

**Peer Dependencies**:
- `@langchain/core`: ^0.3.78 || ^1.0.0 [sdks/typescript/src/opik/integrations/opik-langchain/package.json:60-60]()
- `opik`: ^1.8.75 [sdks/typescript/src/opik/integrations/opik-langchain/package.json:61-61]()

Sources: [sdks/typescript/src/opik/integrations/opik-langchain/package.json:1-73](), [version.txt:1-1]()

### opik-openai

**Location**: [sdks/typescript/src/opik/integrations/opik-openai/]()

The `opik-openai` package provides integration with the official OpenAI JavaScript SDK, wrapping OpenAI API calls to automatically capture traces, tokens, and costs.

**Package Configuration**:

| Property | Value |
|----------|-------|
| Package Name | `opik-openai` |
| Version | 2.2.113 |
| Main Entry | `dist/index.cjs` |
| Module Entry | `dist/index.js` |
| Types | `dist/index.d.ts` |
| License | Apache-2.0 |

**Peer Dependencies**:
- `openai`: ^6.0.1 || ^7.0.0 [sdks/typescript/src/opik/integrations/opik-openai/package.json:60-60]()
- `opik`: ^1.8.61 [sdks/typescript/src/opik/integrations/opik-openai/package.json:61-61]()

Sources: [sdks/typescript/src/opik/integrations/opik-openai/package.json:1-73](), [version.txt:1-1]()

### opik-gemini

**Location**: [sdks/typescript/src/opik/integrations/opik-gemini/]()

The `opik-gemini` package provides integration with Google's Gemini AI SDK (`@google/genai`), enabling tracing of Gemini model invocations.

**Package Configuration**:

| Property | Value |
|----------|-------|
| Package Name | `opik-gemini` |
| Version | 2.2.113 |
| Main Entry | `dist/index.cjs` |
| Module Entry | `dist/index.js` |
| Types | `dist/index.d.ts` |
| License | Apache-2.0 |

**Peer Dependencies**:
- `@google/genai`: >=1.0.0 [sdks/typescript/src/opik/integrations/opik-gemini/package.json:66-66]()
- `opik`: ^1.7.25 [sdks/typescript/src/opik/integrations/opik-gemini/package.json:67-67]()

Sources: [sdks/typescript/src/opik/integrations/opik-gemini/package.json:1-79](), [version.txt:1-1]()

### opik-vercel

**Location**: [sdks/typescript/src/opik/integrations/opik-vercel/]()

The `opik-vercel` package provides integration with Vercel AI SDK, utilizing OpenTelemetry instrumentation to trace AI SDK operations.

**Implementation Detail**:
This package implements an exporter module that converts OpenTelemetry spans generated by the Vercel AI SDK into Opik spans, handling attribute mappings for prompt tokens, completion tokens, and model names.

**Peer Dependencies**:
- `opik`: ^1.8.75 [sdks/typescript/src/opik/integrations/opik-vercel/package.json:61-61]()
- `@opentelemetry/api`: ^1.0.0 [sdks/typescript/src/opik/integrations/opik-vercel/package.json:62-62]()
- `@opentelemetry/core`: ^2.0.0 [sdks/typescript/src/opik/integrations/opik-vercel/package.json:63-63]()
- `@opentelemetry/sdk-node`: >=0.56.0 [sdks/typescript/src/opik/integrations/opik-vercel/package.json:64-64]()

Sources: [sdks/typescript/src/opik/integrations/opik-vercel/package.json:1-81]()

### opik-otel

**Location**: [sdks/typescript/src/opik/integrations/opik-otel/]()

The `opik-otel` package provides a generic OpenTelemetry exporter for the Opik platform. It allows any application already instrumented with OpenTelemetry to send its traces to Opik by adding the Opik exporter to the OTel SDK configuration.

Sources: [sdks/typescript/src/opik/integrations/opik-otel/package.json:1-30]()

## Peer Dependency Pattern

All integration packages follow a consistent peer dependency pattern that ensures compatibility and minimizes bundle size duplication.

**Natural Language to Code Entity Mapping for Integration Subsystems**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserApp["User AI Application"]
        CoreLib["Core Observability Engine"]
        TargetFramework["Third-Party AI Framework"]
    end
    
    subgraph "CodeEntitySpace"
        AppCode["src/opik/client/Client"]
        IntegrationPkg["sdks/typescript/src/opik/integrations/"]
        PeerDep["package.json peerDependencies"]
    end
    
    UserApp -->|builds with| AppCode
    CoreLib -->|packaged via| IntegrationPkg
    TargetFramework -->|constrained by| PeerDep
```

**Required Peer Dependencies**: The core `opik` package declares `zod` as a required peer dependency using `peerDependenciesMeta` [sdks/typescript/package.json:82-89](). This ensures that the validation logic used throughout the SDK has a consistent schema provider available.

Sources: [sdks/typescript/package.json:82-89](), [sdks/typescript/src/opik/integrations/opik-langchain/package.json:59-62]()

## Build System Configuration

All integration packages use `tsup` for bundling with dual-format output (CommonJS and ES Modules).

**Common Build Scripts** [sdks/typescript/src/opik/integrations/opik-langchain/package.json:47-54]():

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `tsup` | Build production bundles (ESM/CJS). |
| `watch` | `tsup --watch` | Rebuild on file changes. |
| `test` | `vitest run` | Run unit tests using Vitest. |

**Export Resolution**: The `exports` field in `package.json` determines how module resolution works for different environments [sdks/typescript/src/opik/integrations/opik-langchain/package.json:35-42]():

```json
"exports": {
  "./package.json": "./package.json",
  ".": {
    "types": "./dist/index.d.ts",
    "import": "./dist/index.js",
    "require": "./dist/index.cjs"
  }
}
```

Sources: [sdks/typescript/src/opik/integrations/opik-langchain/package.json:35-54]()

## Version Synchronization

All integration packages maintain version synchronization with the core `opik` package and the Helm chart. The single source of truth for the platform version is `version.txt` [version.txt:1-1]().

**Current Synchronization State**:
- Platform Version: `2.2.114` [version.txt:1-1]()
- Published SDK Packages: `2.2.113` [sdks/typescript/package.json:4-4](), [sdks/typescript/src/opik/integrations/opik-langchain/package.json:4-4]()
- Helm Chart Version: `2.2.113` [deployment/helm_chart/opik/Chart.yaml:24-29]()

Sources: [version.txt:1-1](), [sdks/typescript/package.json:4-4](), [deployment/helm_chart/opik/Chart.yaml:24-29]()

---

