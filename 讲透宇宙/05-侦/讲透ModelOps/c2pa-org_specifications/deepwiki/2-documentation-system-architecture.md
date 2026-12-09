<!-- source: DeepWiki mcp.deepwiki.com · repo c2pa-org/specifications · page 2 Documentation System Architecture · fetched 2026-11-28 -->

# Documentation System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [UsingAntora.adoc](UsingAntora.adoc)
- [antora-playbook-local.yml](antora-playbook-local.yml)
- [antora-playbook.yml](antora-playbook.yml)
- [build/site/index.html](build/site/index.html)
- [build/site/specifications/1.4/.DS_Store](build/site/specifications/1.4/.DS_Store)
- [build/site/specifications/2.0/.DS_Store](build/site/specifications/2.0/.DS_Store)
- [build/site/specifications/2.0/ux/_attachments/UX_Recommendations.pdf](build/site/specifications/2.0/ux/_attachments/UX_Recommendations.pdf)
- [docs/antora.yml](docs/antora.yml)
- [docs/modules/ROOT/pages/index.adoc](docs/modules/ROOT/pages/index.adoc)
- [docs/modules/nav.adoc](docs/modules/nav.adoc)
- [makeAntoraPresentation.sh](makeAntoraPresentation.sh)
- [output/UsingAntora.html](output/UsingAntora.html)
- [output/antora-layout.png](output/antora-layout.png)

</details>



## Purpose and Scope

This document describes the technical architecture of the C2PA specifications documentation system, which uses Antora to generate a unified, versioned website from multiple source repositories. The system transforms AsciiDoc source files into HTML and PDF documentation, supporting cross-document linking and multi-version publishing.

For information about the C2PA technical specifications themselves, see [C2PA Technical Specifications](#3). For details about specific implementation guidance, see [Implementation Guidance](#5).

## System Overview

The documentation system follows a distributed architecture where multiple Git repositories contribute content to a single consolidated website. Antora serves as the documentation site generator, pulling content from various repositories and assembling them into a cohesive documentation site.

```mermaid
graph TB
    subgraph "Source Repositories"
        SPECS["specifications<br/>(Main)"]
        CORE["specs-core"]
        ATTEST["attestations"] 
        THREATS["threats-harms"]
        UX["ux"]
        DOCS["documentation"]
    end
    
    subgraph "Build System"
        ANTORA["Antora Site Generator"]
        DOCKER["Docker Environment"]
        KROKI["asciidoctor-kroki<br/>(Diagram Support)"]
    end
    
    subgraph "Configuration"
        PLAYBOOK["antora-playbook.yml"]
        LOCAL["antora-playbook-local.yml"]
        UI["c2pa-docs-ui"]
    end
    
    subgraph "Output"
        SITE["build/site/"]
        HTML["HTML Pages"]
        PDF["PDF Downloads"]
        GHPAGES["GitHub Pages<br/>c2pa.org/specifications"]
    end
    
    SPECS --> ANTORA
    CORE --> ANTORA
    ATTEST --> ANTORA
    THREATS --> ANTORA
    UX --> ANTORA
    DOCS --> ANTORA
    
    PLAYBOOK --> ANTORA
    LOCAL --> ANTORA
    UI --> ANTORA
    
    ANTORA --> DOCKER
    KROKI --> ANTORA
    
    ANTORA --> SITE
    SITE --> HTML
    SITE --> PDF
    SITE --> GHPAGES
```

**Sources:** [antora-playbook.yml:1-37](), [antora-playbook-local.yml:1-37](), [docs/antora.yml:1-7]()

## Repository Architecture

The system consists of a primary repository (`specifications`) that orchestrates content from multiple specialized repositories. Each repository follows the Antora module structure with standardized directory layouts.

```mermaid
graph TD
    subgraph "specifications (Primary)"
        SPEC_DOCS["docs/"]
        SPEC_MOD["modules/ROOT/"]
        SPEC_PAGES["pages/index.adoc"]
        SPEC_NAV["nav.adoc"]
    end
    
    subgraph "specs-core"
        CORE_DOCS["docs/"]
        CORE_ANTORA["antora.yml<br/>name: specs"]
        CORE_PAGES["modules/ROOT/pages/<br/>C2PA_Specification.adoc"]
    end
    
    subgraph "attestations" 
        ATT_DOCS["docs/"]
        ATT_ANTORA["antora.yml<br/>version: 1.4"]
        ATT_PAGES["modules/ROOT/pages/<br/>attestation.adoc"]
    end
    
    subgraph "threats-harms"
        THREAT_DOCS["docs/"]
        THREAT_ANTORA["antora.yml<br/>name: security"]
        THREAT_PAGES["modules/ROOT/pages/<br/>Security_Considerations.adoc<br/>Harms_Modelling.adoc"]
    end
    
    subgraph "Build Output Structure"
        BUILD_SITE["build/site/"]
        SPECS_DIR["specifications/2.2/"]
        VERSION_DIRS["specifications/1.0/<br/>specifications/1.1/<br/>.../<br/>specifications/2.2/"]
    end
    
    SPEC_DOCS --> BUILD_SITE
    CORE_DOCS --> BUILD_SITE
    ATT_DOCS --> BUILD_SITE
    THREAT_DOCS --> BUILD_SITE
    
    BUILD_SITE --> SPECS_DIR
    BUILD_SITE --> VERSION_DIRS
```

**Sources:** [docs/antora.yml:1-7](), [antora-playbook.yml:6-24](), [docs/modules/nav.adoc:1-12]()

## Content Sources Configuration

The Antora playbook defines how content is sourced from multiple repositories. The system supports both production builds (from GitHub) and local development builds (from filesystem).

| Repository | Antora Name | Version | Primary Content |
|------------|-------------|---------|-----------------|
| `specifications` | `specifications` | 2.2 | Index, navigation |
| `specs-core` | `specs` | latest | Core C2PA specification |
| `attestations` | `attestations` | 1.4 | Hardware attestation specs |
| `threats-harms` | `security` | 2.0 | Security considerations |
| `ux` | `ux` | 2.0 | User experience guidance |
| `documentation` | `documentation` | latest | Additional documentation |

**Production Configuration:**
```yaml
content:
  sources:
  - url: https://github.com/c2pa-org/specifications
    branches: [antora-*]
    start_path: docs
  - url: https://github.com/c2pa-org/specs-core
    branches: [antora-*]
    start_path: docs
```

**Local Development Configuration:**
```yaml
content:
  sources:
  - url: ./
    branches: [antora-*]
    start_path: docs
  - url: ./../specs-core
    branches: [antora-*]
    start_path: docs
```

**Sources:** [antora-playbook.yml:5-24](), [antora-playbook-local.yml:5-24]()

## Build Pipeline

The build process uses GitHub Actions to automatically generate and deploy the documentation website whenever changes are pushed to the main branch.

```mermaid
graph LR
    subgraph "Trigger"
        PUSH["git push to main"]
    end
    
    subgraph "GitHub Actions"
        WORKFLOW[".github/workflows/publish.yml"]
        CHECKOUT["actions/checkout@v2"]
        ANTORA_ACTION["kameshsampath/antora-site-action"]
    end
    
    subgraph "Build Process"
        DOCKER_ANTORA["Docker: asciidoctor/docker-asciidoctor"]
        SITE_GEN["Antora Site Generator"]
        KROKI_EXT["asciidoctor-kroki extension"]
    end
    
    subgraph "Deployment"
        BUILD_DIR["build/site/"]
        GH_PAGES["GitHub Pages"]
        LIVE_SITE["c2pa.org/specifications"]
    end
    
    PUSH --> WORKFLOW
    WORKFLOW --> CHECKOUT
    CHECKOUT --> ANTORA_ACTION
    ANTORA_ACTION --> DOCKER_ANTORA
    DOCKER_ANTORA --> SITE_GEN
    SITE_GEN --> KROKI_EXT
    SITE_GEN --> BUILD_DIR
    BUILD_DIR --> GH_PAGES
    GH_PAGES --> LIVE_SITE
```

**Sources:** [.github/workflows/publish.yml:1-31](), [makeAntoraPresentation.sh:31-42]()

## Cross-Document Linking System

The documentation system uses Antora's xref syntax to create links between documents across different repositories and versions. This enables a seamless navigation experience despite the distributed source architecture.

### Link Syntax Patterns

| Link Type | Syntax | Example |
|-----------|--------|---------|
| Internal section | `xref:_section_name[Link Text]` | `xref:_principles[Principles]` |
| External module | `xref:MODULE:document.adoc[Link Text]` | `xref:specs:C2PA_Specification.adoc[Core Spec]` |
| Versioned content | `xref:VERSION@MODULE:document.adoc[Link Text]` | `xref:2.2@softbinding:Decoupled.adoc[Soft Binding API]` |
| Partial includes | `xref:MODULE:../partials/document.adoc[Link Text]` | Cross-repository partials |

### Navigation Structure

The main navigation is defined in `docs/modules/nav.adoc` and references content from all contributing repositories:

```adoc
* Technical Specifications
** xref:specs:C2PA_Specification.adoc[Content Credentials]
** xref:1.4@attestations:attestation.adoc[Attestations]
** xref:2.2@softbinding:Decoupled.adoc[Soft Binding API]
* Informative Documents
** xref:2.2@explainer:Explainer.adoc[Explainer]
** xref:2.0@security:Security_Considerations.adoc[]
```

**Sources:** [docs/modules/nav.adoc:1-12](), [docs/modules/ROOT/pages/index.adoc:7-18](), [UsingAntora.adoc:35-38]()

## Version Management

The system maintains multiple specification versions simultaneously, allowing users to access historical versions while highlighting the current release.

```mermaid
graph TD
    subgraph "Version Strategy"
        BRANCHES["antora-* branches"]
        VERSIONS["Antora version field"]
        LATEST["Latest: 2.2"]
    end
    
    subgraph "Site Structure"
        ROOT["build/site/"]
        V10["specifications/1.0/"]
        V11["specifications/1.1/"]
        V12["specifications/1.2/"]
        V22["specifications/2.2/"]
        REDIRECT["index.html<br/>(redirects to latest)"]
    end
    
    subgraph "Content Versioning"
        CORE_22["Core Spec v2.2"]
        UX_20["UX Guidance v2.0"]
        ATT_14["Attestations v1.4"]
        SEC_20["Security v2.0"]
    end
    
    BRANCHES --> VERSIONS
    VERSIONS --> LATEST
    
    ROOT --> V10
    ROOT --> V11  
    ROOT --> V12
    ROOT --> V22
    ROOT --> REDIRECT
    
    V22 --> CORE_22
    V22 --> UX_20
    V22 --> ATT_14
    V22 --> SEC_20
```

The redirect mechanism ensures users always land on the latest version:
```html
<script>location="specifications/2.2/index.html"</script>
<meta http-equiv="refresh" content="0; url=specifications/2.1/index.html">
```

**Sources:** [build/site/index.html:3-6](), [docs/antora.yml:3]()

## Output Formats and Assets

The system generates multiple output formats to serve different consumption needs:

### HTML Website
- Responsive web interface with navigation
- Cross-reference linking between documents  
- Search functionality (via Lunr.js integration)
- PDF download links in page headers

### PDF Generation
- Individual PDF files for each major specification
- Generated via Asciidoctor PDF processor
- Available in `_attachments/` directories
- Example: `build/site/specifications/2.0/ux/_attachments/UX_Recommendations.pdf`

### Static Assets
- Diagram rendering via `asciidoctor-kroki` extension
- Images stored in `modules/ROOT/images/` directories
- Supplemental files like `.nojekyll` for GitHub Pages compatibility

**UI Bundle Configuration:**
```yaml
ui:
  bundle:
    url: https://github.com/c2pa-org/c2pa-docs-ui/raw/main/build/ui-bundle.zip
    snapshot: true
  supplemental_files:
  - path: ui.yml
    contents: |
      static_files: [ .nojekyll ]
  - path: .nojekyll
```

**Sources:** [antora-playbook.yml:25-33](), [build/site/specifications/2.0/ux/_attachments/UX_Recommendations.pdf:1-10](), [antora-playbook.yml:34-36]()

---

