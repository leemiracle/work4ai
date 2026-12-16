<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Intern-S1 · page 8 Reference · fetched 2026-11-22 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/modelscope_logo.png](assets/modelscope_logo.png)
- [assets/title.png](assets/title.png)
- [assets/title_zh.jpg](assets/title_zh.jpg)

</details>



This page provides reference materials for the Intern-S1 project, including licensing information, legal terms, and project assets. This documentation covers the legal framework governing use and distribution of the codebase, as well as visual assets used in project branding and documentation.

For technical implementation details, see [Model Architecture](#2). For deployment configuration, see [Deployment Options](#4).

## Licensing Framework

The Intern-S1 project is distributed under the Apache License, Version 2.0, which governs all source code, documentation, and associated materials in the repository.

### License Structure

```mermaid
graph TB
    subgraph "Legal Framework"
        LICENSE["LICENSE"]
        APACHE["Apache License 2.0"]
        TERMS["Terms and Conditions"]
    end
    
    subgraph "License Scope"
        SOURCE["Source Code"]
        DOCS["Documentation"]
        ASSETS["Project Assets"]
        DERIVATIVES["Derivative Works"]
    end
    
    subgraph "User Rights"
        USE["Use Rights"]
        MODIFY["Modification Rights"]
        DISTRIBUTE["Distribution Rights"]
        PATENT["Patent Grant"]
    end
    
    subgraph "User Obligations"
        NOTICE["License Notice"]
        ATTRIBUTION["Attribution"]
        CHANGES["Change Documentation"]
        WARRANTY["Warranty Disclaimer"]
    end
    
    LICENSE --> APACHE
    APACHE --> TERMS
    
    TERMS --> SOURCE
    TERMS --> DOCS
    TERMS --> ASSETS
    TERMS --> DERIVATIVES
    
    APACHE --> USE
    APACHE --> MODIFY
    APACHE --> DISTRIBUTE
    APACHE --> PATENT
    
    APACHE --> NOTICE
    APACHE --> ATTRIBUTION
    APACHE --> CHANGES
    APACHE --> WARRANTY
```

Sources: [LICENSE:1-202]()

### Key License Terms

The Apache 2.0 license provides the following permissions and requirements:

| Permission | Description | Requirements |
|------------|-------------|--------------|
| **Commercial Use** | Use in commercial applications | Include license notice |
| **Modification** | Modify source code and create derivatives | Document changes made |
| **Distribution** | Distribute copies and derivatives | Include original license |
| **Patent Grant** | Protection from patent litigation | Maintain attribution notices |

### License Definitions

The license defines key terms that govern usage:

- **License**: Terms and conditions defined in [LICENSE:9-10]()
- **Licensor**: Copyright owner granting the license [LICENSE:12-13]()
- **Legal Entity**: Individual or entity exercising permissions [LICENSE:23-24]()
- **Source Form**: Preferred form for modifications [LICENSE:26-28]()
- **Object Form**: Compiled or transformed versions [LICENSE:30-33]()
- **Work**: Original work under license [LICENSE:35-38]()
- **Derivative Works**: Modified or derived works [LICENSE:40-46]()
- **Contribution**: Submitted modifications [LICENSE:48-60]()

Sources: [LICENSE:7-64]()

### Grant of Rights

The license provides two primary grants:

#### Copyright License

The license grants a perpetual, worldwide, non-exclusive, royalty-free copyright license to:
- Reproduce the work
- Prepare derivative works
- Publicly display and perform
- Sublicense and distribute

As specified in [LICENSE:66-71]().

#### Patent License

Contributors grant patent licenses for claims necessarily infringed by their contributions, with termination provisions for patent litigation as defined in [LICENSE:73-87]().

Sources: [LICENSE:66-87]()

### Distribution Requirements

When redistributing the work or derivative works, the following conditions must be met:

1. **License Distribution**: Include copy of license [LICENSE:94-95]()
2. **Change Notices**: Document modifications [LICENSE:97-98]()
3. **Attribution Retention**: Preserve copyright and attribution notices [LICENSE:100-104]()
4. **Notice File**: Include readable copy if NOTICE file exists [LICENSE:106-121]()

Sources: [LICENSE:89-128]()

## Project Assets

The project includes visual assets for branding and documentation purposes, organized within the assets directory structure.

### Asset Organization

```mermaid
graph LR
    subgraph "Asset Structure"
        ASSETS["assets/"]
        LOGOS["Logo Assets"]
        BRANDING["Branding Materials"]
    end
    
    subgraph "Asset Types"
        PNG["PNG Images"]
        VECTOR["Vector Graphics"]
        DOCS_ASSETS["Documentation Assets"]
    end
    
    subgraph "Usage Context"
        README["README Documentation"]
        DEPLOY["Deployment Guides"]
        EXTERNAL["External Platforms"]
    end
    
    ASSETS --> LOGOS
    ASSETS --> BRANDING
    
    LOGOS --> PNG
    BRANDING --> VECTOR
    BRANDING --> DOCS_ASSETS
    
    PNG --> README
    VECTOR --> DEPLOY
    DOCS_ASSETS --> EXTERNAL
    
    MODELSCOPE["modelscope_logo.png"]
    PNG --> MODELSCOPE
```

Sources: [assets/modelscope_logo.png:1]()

### Visual Asset Specifications

The project includes standardized visual assets for consistent branding across platforms:

| Asset | Type | Usage | License Coverage |
|-------|------|-------|------------------|
| ModelScope Logo | PNG | Platform integration | Apache 2.0 |
| Project Logos | Various | Documentation | Apache 2.0 |
| Brand Assets | Multiple formats | External distribution | Apache 2.0 |

### Asset Usage Guidelines

All project assets are subject to the same Apache 2.0 license terms as the source code:

- **Attribution Required**: Maintain original attribution when using assets
- **Modification Permitted**: Assets may be modified under license terms
- **Distribution Allowed**: Can be distributed with proper license notice
- **Commercial Use**: Permitted under license conditions

The trademark provisions in [LICENSE:138-141]() specify that the license does not grant permission to use trade names or trademarks except for reasonable and customary use in describing the work's origin.

Sources: [LICENSE:138-141](), [assets/modelscope_logo.png:1]()

### Reference Implementation

Asset usage in the codebase follows consistent patterns for documentation and platform integration. The ModelScope logo asset demonstrates the standard approach for external platform branding within the project's visual identity system.

Sources: [assets/modelscope_logo.png:1]()

---

