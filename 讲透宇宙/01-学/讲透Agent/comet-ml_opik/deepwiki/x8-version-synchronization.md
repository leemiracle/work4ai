<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · extra page Version Synchronization · fetched 2026-11-13 -->

# Version Synchronization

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
- [sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json](sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json)
- [sdks/typescript/src/opik/integrations/opik-vercel/package.json](sdks/typescript/src/opik/integrations/opik-vercel/package.json)
- [version.txt](version.txt)

</details>



This document describes how version numbers are synchronized across the TypeScript SDK and its integration packages. The Opik codebase uses a centralized version tracking system with `version.txt` as the source of truth for coordinating releases across multiple npm packages and the Helm chart.

For release automation processes, see page 11.3. For SDK build configuration, see pages 5.1.1 and 5.1.2.

## Version Synchronization Architecture

The TypeScript SDK uses a centralized version coordination system where `version.txt` serves as the authoritative version source [version.txt:1-1](). All npm packages (`opik`, `opik-langchain`, `opik-openai`, `opik-gemini`, `opik-vercel`) maintain synchronized version numbers that track with the release lifecycle.

**Title: Version Coordination Flow from Source to Code Entities**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace["Source of Truth"]"
        VersionTxt["version.txt"]
    end
    
    subgraph "CodeEntitySpace["TypeScript SDK Packages & Helm Chart"]"
        CorePkg["sdks/typescript/package.json"]
        CoreLock["sdks/typescript/package-lock.json"]
        
        subgraph "IntegrationPackages["Integration Packages"]"
            LangChain["sdks/typescript/src/opik/integrations/opik-langchain/package.json"]
            OpenAI["sdks/typescript/src/opik/integrations/opik-openai/package.json"]
            Gemini["sdks/typescript/src/opik/integrations/opik-gemini/package.json"]
            Vercel["sdks/typescript/src/opik/integrations/opik-vercel/package.json"]
        end
        
        HelmChart["deployment/helm_chart/opik/Chart.yaml"]
    end
    
    VersionTxt -.->|"Drives release version"| CorePkg
    CorePkg --> CoreLock
    CorePkg -->|"Synchronizes"| LangChain
    CorePkg -->|"Synchronizes"| OpenAI
    CorePkg -->|"Synchronizes"| Gemini
    CorePkg -->|"Synchronizes"| Vercel
    CorePkg -.->|"Coordinated appVersion"| HelmChart
```

**Sources:**
- [version.txt:1-1]()
- [sdks/typescript/package.json:2-4]()
- [sdks/typescript/package-lock.json:2-3]()
- [sdks/typescript/src/opik/integrations/opik-langchain/package.json:2-4]()
- [sdks/typescript/src/opik/integrations/opik-openai/package.json:2-4]()
- [sdks/typescript/src/opik/integrations/opik-gemini/package.json:2-4]()
- [sdks/typescript/src/opik/integrations/opik-vercel/package.json:2-4]()
- [deployment/helm_chart/opik/Chart.yaml:24-29]()

## Version.txt as Source of Truth

The file `version.txt` at the repository root serves as the canonical version source [version.txt:1-1](). This single-line file contains the next version to be released and is updated ahead of package releases.

**Version.txt Content**

The file contains a single semantic version number:

```
2.2.114
```

During the release process, automation workflows read this version to update all package files. The `version.txt` file is typically one version ahead of or synchronized with the currently published packages, indicating the version targeted in the next release pipeline.

**Sources:**
- [version.txt:1-1]()

## Package Version Structure

All TypeScript SDK packages maintain synchronized version numbers across their `package.json` and `package-lock.json` files.

**Title: Code Entity Mapping for Monorepo Packages**
```mermaid
graph TB
    subgraph "CorePackageSpace["Core Package Directory"]"
        CoreDir["sdks/typescript/"]
        CorePkgJson["package.json"]
        CorePkgLock["package-lock.json"]
        
        CoreDir --> CorePkgJson
        CoreDir --> CorePkgLock
    end
    
    subgraph "IntegrationPackageSpace["Integration Packages Directory"]"
        IntegDir["sdks/typescript/src/opik/integrations/"]
        
        LCDir["opik-langchain/"]
        LCPkgJson["package.json"]
        
        OADir["opik-openai/"]
        OAPkgJson["package.json"]
        
        GemDir["opik-gemini/"]
        GemPkgJson["package.json"]
        
        VerDir["opik-vercel/"]
        VerPkgJson["package.json"]
        
        IntegDir --> LCDir
        IntegDir --> OADir
        IntegDir --> GemDir
        IntegDir --> VerDir
        
        LCDir --> LCPkgJson
        OADir --> OAPkgJson
        GemDir --> GemPkgJson
        VerDir --> VerPkgJson
    end
```

**Package Version Summary**

| Package Name | Directory | Version | `package.json` | `package-lock.json` |
|--------------|-----------|---------|----------------|---------------------|
| `opik` | `sdks/typescript/` | `2.2.113` | [sdks/typescript/package.json:4-4]() | [sdks/typescript/package-lock.json:3-3]() |
| `opik-langchain` | `sdks/typescript/src/opik/integrations/opik-langchain/` | `2.2.113` | [sdks/typescript/src/opik/integrations/opik-langchain/package.json:4-4]() | [sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json:3-3]() |
| `opik-openai` | `sdks/typescript/src/opik/integrations/opik-openai/` | `2.2.113` | [sdks/typescript/src/opik/integrations/opik-openai/package.json:4-4]() | [sdks/typescript/src/opik/integrations/opik-openai/package-lock.json:3-3]() |
| `opik-gemini` | `sdks/typescript/src/opik/integrations/opik-gemini/` | `2.2.113` | [sdks/typescript/src/opik/integrations/opik-gemini/package.json:4-4]() | [sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json:3-3]() |
| `opik-vercel` | `sdks/typescript/src/opik/integrations/opik-vercel/` | `2.2.113` | [sdks/typescript/src/opik/integrations/opik-vercel/package.json:4-4]() | [sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json:3-3]() |

**Sources:**
- [sdks/typescript/package.json:2-4]()
- [sdks/typescript/package-lock.json:2-3]()
- [sdks/typescript/src/opik/integrations/opik-langchain/package.json:2-4]()
- [sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json:2-3]()
- [sdks/typescript/src/opik/integrations/opik-openai/package.json:2-4]()
- [sdks/typescript/src/opik/integrations/opik-openai/package-lock.json:2-3]()
- [sdks/typescript/src/opik/integrations/opik-gemini/package.json:2-4]()
- [sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json:2-3]()
- [sdks/typescript/src/opik/integrations/opik-vercel/package.json:2-4]()
- [sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json:2-3]()

## Peer Dependency Management

Integration packages declare the core `opik` package as a peer dependency rather than a direct dependency. This allows users to control which version of the core package is installed while ensuring runtime compatibility.

**Peer Dependency Ranges by Package**

| Integration Package | Current Version | Minimum Core Version | `peerDependencies` Declaration |
|---------------------|-----------------|---------------------|--------------------------------|
| `opik-langchain` | `2.2.113` | `1.8.75` | [sdks/typescript/src/opik/integrations/opik-langchain/package.json:61-61]() |
| `opik-openai` | `2.2.113` | `1.8.61` | [sdks/typescript/src/opik/integrations/opik-openai/package.json:61-61]() |
| `opik-gemini` | `2.2.113` | `1.7.25` | [sdks/typescript/src/opik/integrations/opik-gemini/package.json:67-67]() |
| `opik-vercel` | `2.2.113` | `1.8.75` | [sdks/typescript/src/opik/integrations/opik-vercel/package.json:61-61]() |

The caret (`^`) range specifier allows minor and patch version updates while blocking breaking major changes. Integration packages maintain backward compatibility within these specified version bounds.

**Additional Peer Dependencies**

The `opik-vercel` integration also declares peer dependencies on OpenTelemetry packages:

| Peer Dependency | Version Range |
|-----------------|---------------|
| `@opentelemetry/api` | [sdks/typescript/src/opik/integrations/opik-vercel/package.json:62-62]() |
| `@opentelemetry/core` | [sdks/typescript/src/opik/integrations/opik-vercel/package.json:63-63]() |
| `@opentelemetry/sdk-node` | [sdks/typescript/src/opik/integrations/opik-vercel/package.json:64-64]() |

**Sources:**
- [sdks/typescript/src/opik/integrations/opik-langchain/package.json:59-62]()
- [sdks/typescript/src/opik/integrations/opik-openai/package.json:59-62]()
- [sdks/typescript/src/opik/integrations/opik-gemini/package.json:65-68]()
- [sdks/typescript/src/opik/integrations/opik-vercel/package.json:60-65]()

## Files Requiring Version Updates

When a new version is released, version numbers must be updated across multiple configuration files to maintain synchronization.

**Version-Bearing Files Master List**

| File Path | Line | Field / Type | Current Value |
|-----------|------|--------------|---------------|
| `version.txt` | 1 | Single-line version string | `2.2.114` [version.txt:1-1]() |
| `sdks/typescript/package.json` | 4 | `version` | `2.2.113` [sdks/typescript/package.json:4-4]() |
| `sdks/typescript/package-lock.json` | 3 | `version` | `2.2.113` [sdks/typescript/package-lock.json:3-3]() |
| `sdks/typescript/src/opik/integrations/opik-langchain/package.json` | 4 | `version` | `2.2.113` [sdks/typescript/src/opik/integrations/opik-langchain/package.json:4-4]() |
| `sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json` | 3 | `version` | `2.2.113` [sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json:3-3]() |
| `sdks/typescript/src/opik/integrations/opik-openai/package.json` | 4 | `version` | `2.2.113` [sdks/typescript/src/opik/integrations/opik-openai/package.json:4-4]() |
| `sdks/typescript/src/opik/integrations/opik-openai/package-lock.json` | 3 | `version` | `2.2.113` [sdks/typescript/src/opik/integrations/opik-openai/package-lock.json:3-3]() |
| `sdks/typescript/src/opik/integrations/opik-gemini/package.json` | 4 | `version` | `2.2.113` [sdks/typescript/src/opik/integrations/opik-gemini/package.json:4-4]() |
| `sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json` | 3 | `version` | `2.2.113` [sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json:3-3]() |
| `sdks/typescript/src/opik/integrations/opik-vercel/package.json` | 4 | `version` | `2.2.113` [sdks/typescript/src/opik/integrations/opik-vercel/package.json:4-4]() |
| `sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json` | 3 | `version` | `2.2.113` [sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json:3-3]() |
| `deployment/helm_chart/opik/Chart.yaml` | 24 | `version` | `2.2.113` [deployment/helm_chart/opik/Chart.yaml:24-24]() |
| `deployment/helm_chart/opik/Chart.yaml` | 29 | `appVersion` | `2.2.113` [deployment/helm_chart/opik/Chart.yaml:29-29]() |

**Sources:**
- [version.txt:1-1]()
- [sdks/typescript/package.json:4-4]()
- [sdks/typescript/package-lock.json:3-3]()
- [sdks/typescript/src/opik/integrations/opik-langchain/package.json:4-4]()
- [sdks/typescript/src/opik/integrations/opik-langchain/package-lock.json:3-3]()
- [sdks/typescript/src/opik/integrations/opik-openai/package.json:4-4]()
- [sdks/typescript/src/opik/integrations/opik-openai/package-lock.json:3-3]()
- [sdks/typescript/src/opik/integrations/opik-gemini/package.json:4-4]()
- [sdks/typescript/src/opik/integrations/opik-gemini/package-lock.json:3-3]()
- [sdks/typescript/src/opik/integrations/opik-vercel/package.json:4-4]()
- [sdks/typescript/src/opik/integrations/opik-vercel/package-lock.json:3-3]()
- [deployment/helm_chart/opik/Chart.yaml:24-29]()

## Helm Chart Coordination

The Helm chart version is synchronized with the TypeScript SDK versions to maintain platform deployment consistency.

The Helm chart maintains two distinct version fields in `deployment/helm_chart/opik/Chart.yaml`:
- **`version`**: The chart package version itself, following semantic versioning [deployment/helm_chart/opik/Chart.yaml:24-24]().
- **`appVersion`**: The application release version deployed by the chart templates [deployment/helm_chart/opik/Chart.yaml:29-29]().

Both fields align with the latest released SDK versions.

**Sources:**
- [deployment/helm_chart/opik/Chart.yaml:21-30]()

## Package Metadata Consistency

All TypeScript packages share common metadata configurations across the repository:

| Field | Value / Configuration |
|-------|-----------------------|
| Repository URL | `git+https://github.com/comet-ml/opik.git` [sdks/typescript/package.json:6-8]() |
| License | `Apache-2.0` [sdks/typescript/package.json:20-20]() |
| Homepage | `https://www.comet.com/docs/opik/` [sdks/typescript/package.json:10-10]() |
| Minimum Node Engine | `>=18` [sdks/typescript/package.json:82-84]() |

Integration packages specify their monorepo path via the `directory` metadata property.

**Sources:**
- [sdks/typescript/package.json:5-20,82-84]()
- [sdks/typescript/src/opik/integrations/opik-langchain/package.json:8-23,5-7]()
- [sdks/typescript/src/opik/integrations/opik-openai/package.json:8-23,5-7]()
- [sdks/typescript/src/opik/integrations/opik-gemini/package.json:8-23,5-7]()
- [sdks/typescript/src/opik/integrations/opik-vercel/package.json:8-23,5-7]()

---

