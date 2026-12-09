# Page: C2PA Specifications Repository Overview

# C2PA Specifications Repository Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [build/site/index.html](build/site/index.html)
- [build/site/sitemap.xml](build/site/sitemap.xml)
- [docs/antora.yml](docs/antora.yml)
- [docs/modules/ROOT/pages/index.adoc](docs/modules/ROOT/pages/index.adoc)
- [docs/modules/nav.adoc](docs/modules/nav.adoc)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the C2PA Specifications Repository, which serves as the authoritative source for technical standards related to content provenance and authenticity. The repository contains the complete specification ecosystem for implementing C2PA (Coalition for Content Provenance and Authenticity) technology, including core technical specifications, implementation guidance, security considerations, and user experience recommendations.

For details about the documentation build system and publishing workflow, see [Documentation System Architecture](#2). For specific technical implementation details, see [C2PA Technical Specifications](#3).

## What is C2PA and Content Credentials

The Coalition for Content Provenance and Authenticity (C2PA) is a Joint Development Foundation project that addresses the prevalence of misleading information online through technical standards for certifying the source and history (provenance) of media content. C2PA specifications define how to create cryptographically verifiable "Content Credentials" that travel with digital media to establish trust and transparency.

Content Credentials are tamper-evident records that contain information about:
- The origin and creation details of digital content
- Editing history and transformations applied
- Identity verification of content creators and editors
- Technical metadata about capture devices and software tools

Sources: [docs/modules/ROOT/pages/index.adoc:1-6]()

## Repository Architecture

The C2PA Specifications Repository follows a multi-layered architecture designed to support versioned documentation generation and multi-format publishing.

### High-Level Repository Structure

```mermaid
graph TD
    subgraph "Source_Content"
        ADOC["AsciiDoc Source Files<br/>docs/modules/"]
        ANTORA_YML["antora.yml<br/>Component Configuration"]
        NAV["nav.adoc<br/>Navigation Structure"]
    end
    
    subgraph "Build_System"
        ANTORA_ENGINE["Antora Documentation Generator"]
        PLAYBOOK["antora-playbook.yml<br/>Site Configuration"]
        BUILD_OUTPUT["build/site/<br/>Generated HTML"]
    end
    
    subgraph "Published_Site"
        SITEMAP["sitemap.xml<br/>Search Engine Index"]
        VERSIONED_SPECS["specifications/{version}/<br/>Versioned Documentation"]
        WEB_ENDPOINT["c2pa.org/specifications"]
    end
    
    ADOC --> ANTORA_ENGINE
    ANTORA_YML --> ANTORA_ENGINE
    NAV --> ANTORA_ENGINE
    PLAYBOOK --> ANTORA_ENGINE
    
    ANTORA_ENGINE --> BUILD_OUTPUT
    BUILD_OUTPUT --> SITEMAP
    BUILD_OUTPUT --> VERSIONED_SPECS
    VERSIONED_SPECS --> WEB_ENDPOINT
```

Sources: [docs/antora.yml:1-7](), [docs/modules/nav.adoc:1-12](), [build/site/sitemap.xml:1-183]()

### Specification Version Management

The repository maintains multiple concurrent versions of C2PA specifications, enabling backward compatibility and gradual adoption of new features.

```mermaid
graph LR
    V10["Version 1.0<br/>Foundation Release"]
    V11["Version 1.1<br/>Incremental Updates"]
    V12["Version 1.2<br/>Explainer + Guidance"]
    V13["Version 1.3<br/>AI/ML Integration"]
    V14["Version 1.4<br/>Attestations + Decoupling"]
    V20["Version 2.0<br/>Security Focus"]
    V21["Version 2.1<br/>Content Credentials"]
    V22["Version 2.2<br/>Current Release"]
    
    V10 --> V11 --> V12 --> V13 --> V14 --> V20 --> V21 --> V22
    
    subgraph "Document_Types"
        CORE_SPEC["C2PA_Specification.html"]
        CONTENT_CREDS["ContentCredentials.html"]
        SECURITY["Security_Considerations.html"]
        UX_GUIDE["UX_Recommendations.html"]
        GUIDANCE["Guidance.html"]
        AIML["ai_ml.html"]
        ATTESTATION["attestation.html"]
        DECOUPLED["Decoupled.html"]
    end
    
    V22 -.-> CORE_SPEC
    V22 -.-> CONTENT_CREDS
    V20 -.-> SECURITY
    V20 -.-> UX_GUIDE
    V22 -.-> GUIDANCE
    V22 -.-> AIML
    V14 -.-> ATTESTATION
    V22 -.-> DECOUPLED
```

Sources: [build/site/sitemap.xml:4-182](), [docs/modules/nav.adoc:1-12]()

## Document Taxonomy and Relationships

The repository organizes specifications into distinct categories serving different implementation needs and audiences.

### Document Type Classification

| Document Type | Purpose | Current Version | Target Audience |
|---------------|---------|-----------------|-----------------|
| Technical Specifications | Core standards and protocols | 2.2 | Software developers, implementers |
| Implementation Guidance | Practical development support | 2.2 | Development teams, integrators |
| Security Framework | Risk assessment and mitigation | 2.0 | Security architects, analysts |
| User Experience | Interface design guidelines | 2.0 | UX designers, product managers |
| Specialized Applications | Domain-specific implementations | 1.4-2.2 | AI/ML engineers, hardware developers |

Sources: [docs/modules/ROOT/pages/index.adoc:7-19](), [docs/modules/nav.adoc:1-11]()

### Core Specification Dependencies

```mermaid
graph TD
    subgraph "Core_Standards"
        C2PA_SPEC["C2PA_Specification.adoc<br/>Primary Technical Standard"]
        CONTENT_CREDS["ContentCredentials.html<br/>Credential Format Definition"]
    end
    
    subgraph "Implementation_Support"
        EXPLAINER["Explainer.adoc<br/>High-Level Overview"]
        GUIDANCE["Guidance.adoc<br/>Developer Implementation Guide"]
    end
    
    subgraph "Security_Layer"
        SECURITY["Security_Considerations.adoc<br/>Security Framework"]
        HARMS["Harms_Modelling.adoc<br/>Threat Assessment"]
    end
    
    subgraph "User_Interface"
        UX_RECS["UX_Recommendations.adoc<br/>Interface Design Guidelines"]
    end
    
    subgraph "Specialized_Features"
        AIML["ai_ml.adoc<br/>AI/ML Integration"]
        ATTESTATION["attestation.adoc<br/>Hardware Attestation"]
        SOFT_BINDING["Decoupled.adoc<br/>External Storage API"]
    end
    
    C2PA_SPEC --> EXPLAINER
    C2PA_SPEC --> GUIDANCE
    C2PA_SPEC --> SECURITY
    C2PA_SPEC --> UX_RECS
    
    CONTENT_CREDS --> SOFT_BINDING
    SECURITY --> HARMS
    C2PA_SPEC --> AIML
    C2PA_SPEC --> ATTESTATION
```

Sources: [docs/modules/ROOT/pages/index.adoc:8-18](), [docs/modules/nav.adoc:2-11]()

## Build System and Publishing Pipeline

The repository uses Antora as its documentation generation engine, converting AsciiDoc source files into multi-format web documentation.

### Antora Configuration Structure

The build system is configured through several key files:

- **Component Definition**: [docs/antora.yml:1-7]() defines the `specifications` component with version `2.2` and `index.adoc` as the start page
- **Navigation Structure**: [docs/modules/nav.adoc:1-12]() defines the site navigation hierarchy using AsciiDoc cross-references
- **Build Configuration**: `antora-playbook.yml` orchestrates the site generation process
- **Output Generation**: [build/site/sitemap.xml:1-183]() demonstrates the final published structure

### Content Organization Pattern

```mermaid
graph TD
    subgraph "Source_Structure"
        MODULES["docs/modules/"]
        ROOT_PAGES["ROOT/pages/"]
        INDEX_ADOC["index.adoc<br/>Landing Page"]
        NAV_ADOC["nav.adoc<br/>Site Navigation"]
    end
    
    subgraph "Cross_References"
        SPECS_REF["xref:specs:C2PA_Specification.adoc"]
        GUIDANCE_REF["xref:2.2@guidance:Guidance.adoc"]
        SECURITY_REF["xref:2.0@security:Security_Considerations.adoc"]
        AIML_REF["xref:2.2@ai-ml:ai_ml.adoc"]
    end
    
    subgraph "Generated_Output"
        HTML_PAGES["HTML Documentation Pages"]
        PDF_DOWNLOADS["PDF Format Downloads"]
        SITE_STRUCTURE["Hierarchical URL Structure"]
    end
    
    ROOT_PAGES --> INDEX_ADOC
    ROOT_PAGES --> NAV_ADOC
    
    INDEX_ADOC --> SPECS_REF
    INDEX_ADOC --> GUIDANCE_REF
    INDEX_ADOC --> SECURITY_REF
    INDEX_ADOC --> AIML_REF
    
    NAV_ADOC --> SPECS_REF
    NAV_ADOC --> GUIDANCE_REF
    
    SPECS_REF --> HTML_PAGES
    GUIDANCE_REF --> HTML_PAGES
    SECURITY_REF --> HTML_PAGES
    AIML_REF --> HTML_PAGES
    
    HTML_PAGES --> PDF_DOWNLOADS
    HTML_PAGES --> SITE_STRUCTURE
```

Sources: [docs/antora.yml:1-7](), [docs/modules/nav.adoc:1-12](), [docs/modules/ROOT/pages/index.adoc:8-18]()

## Published Documentation Structure

The build process generates a comprehensive documentation website with versioned specifications accessible at `c2pa.org/specifications`.

### URL Structure and Content Mapping

The published site follows a consistent URL pattern: `specifications/{version}/{category}/{document}.html`

**Current Version (2.2) Documents**:
- Core Specification: `specifications/2.2/specs/C2PA_Specification.html`
- Content Credentials: `specifications/2.2/specs/ContentCredentials.html`
- Implementation Guidance: `specifications/2.2/guidance/Guidance.html`
- AI/ML Integration: `specifications/2.2/ai-ml/ai_ml.html`
- Soft Binding API: `specifications/2.2/softbinding/Decoupled.html`

**Security Framework (2.0)**:
- Security Considerations: `specifications/2.0/security/Security_Considerations.html`
- Harms Modeling: `specifications/2.0/security/Harms_Modelling.html`
- UX Recommendations: `specifications/2.0/ux/UX_Recommendations.html`

The repository also provides PDF versions of all documents accessible via download buttons in the page headers.

Sources: [build/site/sitemap.xml:4-182](), [docs/modules/ROOT/pages/index.adoc:21](), [build/site/index.html:3-9]()

## License and Distribution

The C2PA specifications are distributed under the Creative Commons Attribution 4.0 International License, ensuring broad accessibility while maintaining attribution requirements. This licensing framework supports the C2PA's mission of establishing open standards for content provenance and authenticity.

Sources: [LICENSE:1-396](), [README.md:1-6]()

---

# Page: Documentation System Architecture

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

# Page: C2PA Technical Specifications

# C2PA Technical Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/404.html](build/site/404.html)
- [build/site/specifications/1.0/index.html](build/site/specifications/1.0/index.html)
- [build/site/specifications/1.0/specs/C2PA_Specification.html](build/site/specifications/1.0/specs/C2PA_Specification.html)
- [build/site/specifications/2.1/specs/C2PA_Specification.html](build/site/specifications/2.1/specs/C2PA_Specification.html)
- [build/site/specifications/2.1/specs/ContentCredentials.html](build/site/specifications/2.1/specs/ContentCredentials.html)
- [build/site/specifications/2.2/index.html](build/site/specifications/2.2/index.html)
- [build/site/specifications/2.2/specs/C2PA_Specification.html](build/site/specifications/2.2/specs/C2PA_Specification.html)
- [build/site/specifications/2.2/specs/ContentCredentials.html](build/site/specifications/2.2/specs/ContentCredentials.html)
- [build/site/specifications/2.2/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/2.2/specs/_attachments/C2PA_Specification.pdf)

</details>



## Purpose and Scope

This document covers the core C2PA (Coalition for Content Provenance and Authenticity) technical specifications that define the cryptographic framework for establishing digital media provenance. The specifications provide technical standards for creating, embedding, and validating tamper-evident provenance records called **C2PA Manifests** within digital assets.

The C2PA Technical Specifications encompass the foundational architecture including manifest structure, cryptographic signatures, content bindings, and validation procedures. For implementation guidance and best practices, see [Implementation Guidance](#5). For user interface design recommendations, see [User Experience Recommendations](#5.2). For security analysis and threat modeling, see [Security and Trust Framework](#4).

## Core Architecture Overview

The C2PA technical architecture centers around cryptographically signed provenance records that can be embedded in or linked to digital assets. The system uses established standards like JUMBF, COSE, and X.509 certificates to ensure interoperability and security.

### C2PA Manifest Structure

```mermaid
graph TB
    subgraph "C2PA Manifest"
        CLAIM["Claim<br/>(COSE_Sign1)"]
        ASSERTIONS["Assertions Store<br/>(JUMBF boxes)"]
        SIGNATURE["Claim Signature<br/>(COSE signature)"]
    end
    
    subgraph "Claim Contents"
        ASSET_HASH["c2pa.hash.data"]
        ASSERTIONS_REF["assertions reference"]
        MANIFEST_ID["manifest identifier"]
        CLAIM_GEN["claim_generator"]
    end
    
    subgraph "Standard Assertions"
        ACTIONS["c2pa.actions"]
        INGREDIENTS["c2pa.ingredient"]
        THUMBNAIL["c2pa.thumbnail"]
        METADATA["c2pa.metadata"]
        SOFT_BINDING["c2pa.soft_binding"]
    end
    
    CLAIM --> ASSET_HASH
    CLAIM --> ASSERTIONS_REF
    CLAIM --> MANIFEST_ID
    CLAIM --> CLAIM_GEN
    
    ASSERTIONS --> ACTIONS
    ASSERTIONS --> INGREDIENTS
    ASSERTIONS --> THUMBNAIL
    ASSERTIONS --> METADATA
    ASSERTIONS --> SOFT_BINDING
    
    SIGNATURE --> CLAIM
```

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:286-304](), [build/site/specifications/2.1/specs/C2PA_Specification.html:283-290]()

### Manifest Embedding and Storage Mechanisms

```mermaid
graph LR
    subgraph "Asset Types"
        JPEG["JPEG Files"]
        PNG["PNG Files"]
        PDF["PDF Documents"]
        MP4["MP4 Video"]
        ZIP["ZIP Archives"]
    end
    
    subgraph "Embedding Methods"
        JUMBF_EMBED["JUMBF Embedding<br/>(c2pa box)"]
        XMP_REF["XMP Reference<br/>(dcterms:source)"]
        EXTERNAL_STORE["External Storage<br/>(manifest repositories)"]
    end
    
    subgraph "Content Binding"
        HARD_BIND["Hard Binding<br/>(embedded manifest)"]
        SOFT_BIND["Soft Binding<br/>(external reference)"]
    end
    
    JPEG --> JUMBF_EMBED
    PNG --> XMP_REF
    PDF --> JUMBF_EMBED
    MP4 --> JUMBF_EMBED
    ZIP --> JUMBF_EMBED
    
    JUMBF_EMBED --> HARD_BIND
    XMP_REF --> SOFT_BIND
    EXTERNAL_STORE --> SOFT_BIND
```

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:295-302](), [build/site/specifications/2.2/specs/C2PA_Specification.html:377-386]()

## Key Technical Components

### Manifests and Claims

A **C2PA Manifest** is the fundamental unit containing provenance data for a digital asset. Each manifest contains a **Claim** - a COSE_Sign1 structure that cryptographically binds assertions to the asset content.

| Component | Technical Implementation | Purpose |
|-----------|-------------------------|---------|
| `Claim` | COSE_Sign1 with CBOR payload | Contains asset hash and assertion references |
| `claim_signature` | COSE signature with X.509 certificate | Provides cryptographic integrity |
| `assertions` | JUMBF assertion store | Holds structured metadata about the asset |
| `manifest identifier` | UUID-based unique identifier | Enables manifest versioning and references |

### Standard Assertion Types

The specifications define standardized assertion formats for common provenance scenarios:

```mermaid
graph TD
    subgraph "Core Assertions"
        DATA_HASH["c2pa.hash.data<br/>(SHA-256/384/512)"]
        BMFF_HASH["c2pa.hash.bmff<br/>(MP4 box hashing)"]
        ACTIONS["c2pa.actions<br/>(creation/editing)"]
        INGREDIENTS["c2pa.ingredient<br/>(source assets)"]
    end
    
    subgraph "Metadata Assertions"
        THUMBNAIL["c2pa.thumbnail<br/>(JPEG/PNG preview)"]
        METADATA["c2pa.metadata<br/>(EXIF/XMP/IPTC)"]
        CLOUD_DATA["c2pa.cloud_data<br/>(external references)"]
    end
    
    subgraph "Binding Assertions"
        SOFT_BINDING["c2pa.soft_binding<br/>(external manifest link)"]
        ASSET_REF["c2pa.asset_reference<br/>(multi-asset collections)"]
    end
    
    DATA_HASH --> ACTIONS
    BMFF_HASH --> INGREDIENTS
    ACTIONS --> THUMBNAIL
    INGREDIENTS --> METADATA
```

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:350-375](), [build/site/specifications/2.1/specs/C2PA_Specification.html:346-366]()

### Cryptographic Framework

The C2PA specifications rely on established cryptographic standards for security:

- **Digital Signatures**: COSE (RFC 8152) with support for RSA-PSS, ECDSA, and EdDSA algorithms
- **Hashing**: SHA-256, SHA-384, and SHA-512 for content integrity
- **Certificates**: X.509 PKI with specific EKU (Extended Key Usage) requirements
- **Timestamping**: RFC 3161 timestamp tokens for temporal validation

## Data Formats and Serialization

### JUMBF Container Structure

C2PA manifests are stored in JUMBF (JPEG Universal Metadata Box Format) containers, enabling consistent embedding across multiple media formats.

```mermaid
graph TB
    subgraph "JUMBF Structure"
        C2PA_BOX["c2pa JUMBF box<br/>(type: 'c2pa')"]
        MANIFEST_BOX["Manifest box<br/>(UUID-based label)"]
        CLAIM_BOX["Claim box<br/>(CBOR + COSE)"]
        ASSERTION_STORE["Assertion Store<br/>(multiple JUMBF boxes)"]
    end
    
    subgraph "Assertion Box Types"
        CBOR_BOX["CBOR assertion<br/>(binary data)"]
        JSON_BOX["JSON assertion<br/>(structured metadata)"]
        BINARY_BOX["Binary assertion<br/>(thumbnails, etc.)"]
    end
    
    C2PA_BOX --> MANIFEST_BOX
    MANIFEST_BOX --> CLAIM_BOX
    MANIFEST_BOX --> ASSERTION_STORE
    
    ASSERTION_STORE --> CBOR_BOX
    ASSERTION_STORE --> JSON_BOX
    ASSERTION_STORE --> BINARY_BOX
```

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:295-298](), [build/site/specifications/1.0/specs/C2PA_Specification.html:268-275]()

### Content Binding Mechanisms

```mermaid
graph LR
    subgraph "Hard Binding"
        EMBEDDED["Manifest embedded<br/>in asset file"]
        DIRECT_HASH["Direct content hash<br/>(c2pa.hash.data)"]
        INTEGRITY["Tamper detection<br/>via hash validation"]
    end
    
    subgraph "Soft Binding"
        EXTERNAL["External manifest<br/>storage"]
        SOFT_ASSERTION["c2pa.soft_binding<br/>assertion"]
        API_RESOLUTION["Manifest resolution<br/>API"]
    end
    
    EMBEDDED --> DIRECT_HASH
    DIRECT_HASH --> INTEGRITY
    
    EXTERNAL --> SOFT_ASSERTION
    SOFT_ASSERTION --> API_RESOLUTION
```

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:280-285](), [build/site/specifications/2.1/specs/C2PA_Specification.html:276-281]()

## Version Evolution and Compatibility

The C2PA specifications have evolved across multiple versions with structured compatibility requirements:

| Version | Key Features | Compatibility Notes |
|---------|-------------|-------------------|
| 1.0 | Foundation: manifests, claims, basic assertions | Base specification |
| 1.1-1.2 | Incremental updates, explainer documents | Backward compatible |
| 1.3 | AI/ML guidance introduction | Extended assertion types |
| 1.4 | Hardware attestations, decoupled APIs | New assertion schemas |
| 2.0-2.1 | Content Credentials branding, soft binding | Major revision with new features |
| 2.2 | Current version with enhanced multi-asset support | Latest stable release |

### Version Compatibility Matrix

```mermaid
graph TD
    subgraph "Specification Versions"
        V10["Version 1.0<br/>(Foundation)"]
        V14["Version 1.4<br/>(Attestations)"]
        V21["Version 2.1<br/>(Content Credentials)"]
        V22["Version 2.2<br/>(Current)"]
    end
    
    subgraph "Compatibility Rules"
        FORWARD["Forward Compatibility<br/>(unknown assertions ignored)"]
        BACKWARD["Backward Compatibility<br/>(core assertions preserved)"]
        VALIDATION["Validation Requirements<br/>(version-specific rules)"]
    end
    
    V10 --> V14
    V14 --> V21
    V21 --> V22
    
    V10 --> FORWARD
    V22 --> BACKWARD
    V21 --> VALIDATION
```

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:247-252](), [build/site/specifications/1.0/specs/C2PA_Specification.html:227-236]()

## Validation and Trust Model

### Validation Process Flow

The C2PA validation process follows a structured sequence to verify manifest integrity and authenticity:

```mermaid
graph TD
    LOCATE["Locate Active Manifest<br/>(JUMBF parsing)"]
    EXTRACT["Extract Claim<br/>(COSE_Sign1)"]
    VERIFY_SIG["Verify Signature<br/>(X.509 + COSE)"]
    CHECK_CERT["Validate Certificate<br/>(chain + revocation)"]
    VERIFY_HASH["Verify Content Hash<br/>(c2pa.hash.data)"]
    VALIDATE_ASSERTIONS["Validate Assertions<br/>(schema compliance)"]
    CHECK_INGREDIENTS["Recursive Validation<br/>(ingredient manifests)"]
    
    LOCATE --> EXTRACT
    EXTRACT --> VERIFY_SIG
    VERIFY_SIG --> CHECK_CERT
    CHECK_CERT --> VERIFY_HASH
    VERIFY_HASH --> VALIDATE_ASSERTIONS
    VALIDATE_ASSERTIONS --> CHECK_INGREDIENTS
```

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:320-334](), [build/site/specifications/2.1/specs/C2PA_Specification.html:316-330]()

### Trust Infrastructure

The C2PA trust model is built on X.509 PKI with specific requirements for content signing certificates:

- **Certificate Authorities**: Must be included in C2PA trust lists
- **Extended Key Usage**: Document signing EKU (RFC 9336) required
- **Revocation Checking**: OCSP or CRL validation mandatory
- **Temporal Validation**: RFC 3161 timestamps ensure long-term validity

## Implementation Considerations

### File Format Support

The specifications define embedding methods for major media formats:

| Format | Embedding Method | Technical Details |
|--------|-----------------|------------------|
| JPEG | JUMBF APP11 segment | `c2pa` box in application data |
| PNG | XMP metadata chunk | `dcterms:source` reference to manifest |
| PDF | Embedded file stream | JUMBF container as attachment |
| MP4/MOV | BMFF `c2pa` box | ISO base media file format |
| ZIP | Central directory entry | Manifest as compressed file |

### Schema Definitions

C2PA assertions use CDDL (Concise Data Definition Language) schemas for validation:

- **Core schemas**: Define basic assertion structure and validation rules
- **Extension schemas**: Allow custom assertion types for specific use cases
- **JSON Schema**: Alternative validation for JSON-based assertions

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:377-386](), [build/site/specifications/2.1/specs/C2PA_Specification.html:369-377](), [build/site/specifications/1.0/specs/C2PA_Specification.html:272-275]()

---

# Page: Core Architecture and Concepts

# Core Architecture and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/404.html](build/site/404.html)
- [build/site/specifications/1.0/index.html](build/site/specifications/1.0/index.html)
- [build/site/specifications/1.0/specs/C2PA_Specification.html](build/site/specifications/1.0/specs/C2PA_Specification.html)
- [build/site/specifications/2.1/specs/C2PA_Specification.html](build/site/specifications/2.1/specs/C2PA_Specification.html)
- [build/site/specifications/2.1/specs/ContentCredentials.html](build/site/specifications/2.1/specs/ContentCredentials.html)

</details>



This document provides a detailed explanation of the fundamental C2PA architectural concepts including manifests, claims, assertions, content bindings, and the trust model. It covers the core technical components that enable cryptographically verifiable content provenance and authenticity.

For information about specific C2PA specification versions and their evolution, see [Specification Evolution (v1.0 to v2.2)](#3.2). For practical implementation guidance, see [Implementation Guidance](#5). For security considerations, see [Security and Trust Framework](#4).

## C2PA Architecture Overview

The C2PA (Coalition for Content Provenance and Authenticity) architecture provides a standardized framework for embedding cryptographically verifiable provenance information into digital assets. The system creates an immutable chain of trust that allows verification of content authenticity and history.

```mermaid
graph TB
    subgraph "Digital Asset"
        CONTENT["Digital Content<br/>(pixels, audio, etc.)"]
        METADATA["Asset Metadata<br/>(EXIF, XMP, etc.)"]
        MANIFESTSTORE["C2PA Manifest Store<br/>(JUMBF container)"]
    end
    
    subgraph "C2PA Manifest Store"
        MANIFEST1["C2PA Manifest 1"]
        MANIFEST2["C2PA Manifest 2"]
        ACTIVEMANIFEST["Active Manifest<br/>(latest/current)"]
    end
    
    subgraph "C2PA Manifest Components"
        CLAIM["Claim<br/>(signed data structure)"]
        ASSERTIONS["Assertions<br/>(provenance statements)"]
        CLAIMSIG["Claim Signature<br/>(COSE signature)"]
    end
    
    subgraph "Trust Infrastructure"
        SIGNER["Signer Identity<br/>(X.509 certificate)"]
        TRUSTLIST["Trust Lists<br/>(certificate authorities)"]
        TIMESTAMP["Time Stamps<br/>(RFC 3161)"]
    end
    
    MANIFESTSTORE --> MANIFEST1
    MANIFESTSTORE --> MANIFEST2
    MANIFESTSTORE --> ACTIVEMANIFEST
    
    ACTIVEMANIFEST --> CLAIM
    ACTIVEMANIFEST --> ASSERTIONS
    ACTIVEMANIFEST --> CLAIMSIG
    
    CLAIMSIG --> SIGNER
    SIGNER --> TRUSTLIST
    CLAIMSIG --> TIMESTAMP
    
    ASSERTIONS -.-> CONTENT
    CLAIM -.-> CONTENT
```

**C2PA System Architecture**

The architecture consists of several key layers:

| Component | Purpose | Technical Implementation |
|-----------|---------|-------------------------|
| **Digital Asset** | Container for content and provenance | File with embedded JUMBF containers |
| **C2PA Manifest Store** | Collection of provenance records | JUMBF-based storage structure |
| **C2PA Manifest** | Individual provenance record | Combination of claims, assertions, signatures |
| **Claims** | Signed provenance statements | CBOR-encoded, COSE-signed data |
| **Assertions** | Specific provenance facts | JSON/CBOR data structures |
| **Content Bindings** | Links manifest to content | Cryptographic hashes or watermarks |

Sources: [build/site/specifications/2.1/specs/C2PA_Specification.html:472-483](), [build/site/specifications/2.1/specs/ContentCredentials.html:618-634]()

## Fundamental Components

### Claims and Claim Signatures

A `claim` is the core signed data structure in C2PA that establishes the authenticity and integrity of provenance information. Each claim is digitally signed to create a `claim signature` using COSE (CBOR Object Signing and Encryption) standards.

```mermaid
graph LR
    subgraph "Claim Generation Process"
        CLAIMGEN["claim_generator"]
        ASSERTIONS["assertion_store"]
        CONTENTBIND["content_binding"]
        CLAIM["claim"]
        COSESIG["claim_signature<br/>(COSE)"]
    end
    
    subgraph "Signing Process"
        PRIVATEKEY["signer_private_key"]
        CERT["X509_certificate"]
        TIMESTAMP["rfc3161_timestamp"]
    end
    
    CLAIMGEN --> ASSERTIONS
    CLAIMGEN --> CONTENTBIND
    ASSERTIONS --> CLAIM
    CONTENTBIND --> CLAIM
    
    CLAIM --> COSESIG
    PRIVATEKEY --> COSESIG
    CERT --> COSESIG
    TIMESTAMP --> COSESIG
```

**Claim Structure and Signing**

Key technical specifications:
- Claims are encoded using CBOR (Concise Binary Object Representation)
- Digital signatures use COSE format as defined in RFC 8152
- Timestamps follow RFC 3161 protocol for trusted timestamping
- Each claim references a set of `assertions` and `content_binding` information

Sources: [build/site/specifications/2.1/specs/C2PA_Specification.html:654-657](), [build/site/specifications/2.1/specs/ContentCredentials.html:606-609]()

### Assertions and Assertion Store

Assertions are individual provenance statements that make up the content of a manifest. They are stored in an `assertion_store` structure and can include various types of metadata and provenance information.

| Assertion Type | Technical Label | Purpose |
|----------------|-----------------|---------|
| **Data Hash** | `c2pa.hash.data` | Cryptographic binding to content |
| **Actions** | `c2pa.actions` | Record of operations performed |
| **Ingredients** | `c2pa.ingredient` | References to source materials |
| **Thumbnail** | `c2pa.thumbnail` | Visual representation |
| **Metadata** | `c2pa.metadata` | Technical and descriptive metadata |
| **Soft Binding** | `c2pa.hash.soft` | Watermark or fingerprint binding |

The assertion store supports both embedded and externally-stored data, allowing for flexible deployment scenarios while maintaining cryptographic integrity.

Sources: [build/site/specifications/2.1/specs/C2PA_Specification.html:250-260](), [build/site/specifications/1.0/specs/C2PA_Specification.html:322-338]()

### Manifests and Manifest Store

A `C2PA_Manifest` combines assertions, claims, and signatures into a verifiable unit. Multiple manifests are stored in a `C2PA_Manifest_Store`, with the `active_manifest` being the most recent and currently valid manifest.

```mermaid
graph TB
    subgraph "C2PA Manifest Store Structure"
        STORE["c2pa_manifest_store<br/>(JUMBF container)"]
        MANIFEST1["manifest_1<br/>(creation)"]
        MANIFEST2["manifest_2<br/>(edit)"]
        MANIFEST3["active_manifest<br/>(current)"]
    end
    
    subgraph "Active Manifest Contents"
        CLAIM["claim<br/>(CBOR structure)"]
        ASSERTIONS["assertions[]<br/>(multiple statements)"]
        SIGNATURE["claim_signature<br/>(COSE signature)"]
        BINDINGS["content_bindings[]<br/>(hash/watermark)"]
    end
    
    subgraph "JUMBF Technical Implementation"
        JUMBFBOX["JUMBF_box<br/>(ISO/IEC 19566-5)"]
        CBOR["CBOR_encoding<br/>(RFC 8949)"]
        COSE["COSE_signature<br/>(RFC 8152)"]
    end
    
    STORE --> MANIFEST1
    STORE --> MANIFEST2  
    STORE --> MANIFEST3
    
    MANIFEST3 --> CLAIM
    MANIFEST3 --> ASSERTIONS
    MANIFEST3 --> SIGNATURE
    MANIFEST3 --> BINDINGS
    
    STORE --> JUMBFBOX
    CLAIM --> CBOR
    SIGNATURE --> COSE
```

**Manifest Store and JUMBF Implementation**

The manifest store uses JUMBF (JPEG Universal Metadata Box Format) containers for standardized embedding across multiple file formats. The `active_manifest` concept ensures that validation can determine which manifest contains the current content bindings.

Sources: [build/site/specifications/2.1/specs/C2PA_Specification.html:291-298](), [build/site/specifications/2.1/specs/ContentCredentials.html:635-640]()

## Content Binding Mechanisms

Content binding establishes the cryptographic relationship between a C2PA manifest and the digital content it describes. C2PA supports two primary binding mechanisms: hard bindings and soft bindings.

### Hard Bindings

Hard bindings use cryptographic hashes to create statistically unique identifiers for content. These provide strong cryptographic guarantees but require exact content matching.

```mermaid
graph LR
    subgraph "Hard Binding Types"
        DATAHASH["c2pa.hash.data<br/>(SHA-256/SHA-512)"]
        BMFFHASH["c2pa.hash.bmff<br/>(BMFF structure hash)"]
        BOXHASH["c2pa.hash.boxes<br/>(specific box hash)"]
    end
    
    subgraph "Content Processing"
        CONTENT["digital_content"]
        PREPROCESSING["content_preprocessing"]
        HASHALG["hash_algorithm<br/>(SHA-256)"]
        HASHVALUE["content_hash"]
    end
    
    subgraph "Validation Process"
        VALIDATOR["manifest_consumer"]
        RECOMPUTE["recompute_hash"]
        COMPARE["hash_comparison"]
        RESULT["validation_result"]
    end
    
    CONTENT --> PREPROCESSING
    PREPROCESSING --> HASHALG
    HASHALG --> HASHVALUE
    HASHVALUE --> DATAHASH
    
    VALIDATOR --> RECOMPUTE
    RECOMPUTE --> COMPARE
    DATAHASH --> COMPARE
    COMPARE --> RESULT
```

**Hard Binding Implementation**

Hard bindings ensure tamper evidence by making any content modification detectable through hash mismatches. The system supports multiple hash algorithms and content-specific hashing methods.

Sources: [build/site/specifications/2.1/specs/C2PA_Specification.html:277-281](), [build/site/specifications/1.0/specs/C2PA_Specification.html:254-258]()

### Soft Bindings

Soft bindings provide content association mechanisms that can survive certain content transformations, using techniques like watermarking or content fingerprinting.

| Soft Binding Type | Technical Implementation | Use Case |
|-------------------|-------------------------|-----------|
| **Invisible Watermark** | `watermark_embedding` | Survives compression, format conversion |
| **Content Fingerprint** | `perceptual_hash` | Identifies similar/derived content |
| **Soft Binding Assertion** | `c2pa.hash.soft` | External manifest recovery |

Soft bindings enable scenarios where manifests become separated from content but can be recovered through external manifest stores or watermark detection.

Sources: [build/site/specifications/2.1/specs/C2PA_Specification.html:280-281](), [build/site/specifications/2.1/specs/ContentCredentials.html:708-711]()

## Trust Model Foundations

The C2PA trust model establishes the cryptographic and organizational framework for validating provenance claims. Trust decisions are based on the identity of signers and the integrity of the cryptographic signatures.

### Trust Infrastructure Components

```mermaid
graph TB
    subgraph "Certificate Authority Infrastructure"
        ROOTCA["root_ca<br/>(certificate authority)"]
        INTERMEDIATECA["intermediate_ca"]
        TRUSTLIST["trust_list<br/>(approved CAs)"]
    end
    
    subgraph "Signer Identity"
        SIGNCERT["signer_certificate<br/>(X.509)"]
        PRIVATEKEY["private_key"]
        PUBLICKEY["public_key"]
        IDENTITY["signer_identity<br/>(subject DN)"]
    end
    
    subgraph "Validation Process"
        VALIDATOR["manifest_validator"]
        CERTCHAIN["certificate_chain_validation"]
        REVOCATION["revocation_checking<br/>(OCSP/CRL)"]
        TIMESTAMP["timestamp_validation<br/>(RFC 3161)"]
        TRUSTEVAL["trust_evaluation"]
    end
    
    ROOTCA --> INTERMEDIATECA
    INTERMEDIATECA --> SIGNCERT
    SIGNCERT --> IDENTITY
    SIGNCERT --> PUBLICKEY
    PRIVATEKEY -.-> PUBLICKEY
    
    VALIDATOR --> CERTCHAIN
    VALIDATOR --> REVOCATION
    VALIDATOR --> TIMESTAMP
    CERTCHAIN --> TRUSTEVAL
    REVOCATION --> TRUSTEVAL
    TIMESTAMP --> TRUSTEVAL
    
    TRUSTLIST --> TRUSTEVAL
```

**Trust Model Architecture**

### Validation States and Trust Evaluation

The system defines specific validation states that help manifest consumers assess trustworthiness:

| Validation State | Technical Condition | Trust Implication |
|------------------|-------------------|-------------------|
| **Valid** | All cryptographic checks pass | High trust |
| **Valid with Warnings** | Signature valid, minor issues | Moderate trust |
| **Invalid** | Cryptographic failure | No trust |
| **Unknown** | Cannot validate (missing info) | Uncertain trust |

The validation process includes:
- `certificate_chain_validation` against trusted certificate authorities
- `revocation_checking` using OCSP or CRL mechanisms  
- `timestamp_validation` to ensure signing occurred while certificates were valid
- `content_binding_validation` to verify manifest-to-content relationships

Sources: [build/site/specifications/2.1/specs/C2PA_Specification.html:307-315](), [build/site/specifications/1.0/specs/C2PA_Specification.html:284-292]()

## Technical Implementation Details

### Actor Roles and Responsibilities

The C2PA ecosystem defines specific technical roles that correspond to different system components:

| Actor Type | Technical Role | Implementation |
|------------|---------------|----------------|
| **Claim Generator** | `claim_generator` | Hardware/software that creates manifests |
| **Signer** | `credential_holder` | Entity with signing private key |
| **Manifest Consumer** | `manifest_validator` | Software that processes/validates manifests |
| **Validator** | `validation_engine` | Specialized consumer for cryptographic validation |

### JUMBF Container Structure

C2PA uses JUMBF (JPEG Universal Metadata Box Format) as defined in ISO/IEC 19566-5 for embedding manifests across different file formats:

```mermaid
graph LR
    subgraph "JUMBF Structure"
        SUPERBOX["c2pa_superbox<br/>(type: 'c2pa')"]
        MANIFESTBOX["manifest_box<br/>(CBOR data)"]
        ASSERTIONBOX["assertion_box<br/>(individual assertions)"]
        SIGNATUREBOX["signature_box<br/>(COSE signature)"]
    end
    
    subgraph "File Format Integration"
        JPEG["JPEG<br/>(APP11 segment)"]
        PNG["PNG<br/>(eXIf chunk)"]
        BMFF["BMFF<br/>(uuid box)"]
        PDF["PDF<br/>(metadata stream)"]
    end
    
    SUPERBOX --> MANIFESTBOX
    SUPERBOX --> ASSERTIONBOX
    SUPERBOX --> SIGNATUREBOX
    
    SUPERBOX --> JPEG
    SUPERBOX --> PNG
    SUPERBOX --> BMFF
    SUPERBOX --> PDF
```

**JUMBF Integration Across File Formats**

This standardized container approach enables consistent C2PA implementation across diverse media formats while maintaining format-specific embedding requirements.

Sources: [build/site/specifications/2.1/specs/C2PA_Specification.html:291-298](), [build/site/specifications/1.0/specs/C2PA_Specification.html:268-276]()

---

# Page: Specification Evolution (v1.0 to v2.2)

# Specification Evolution (v1.0 to v2.2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.1/index.html](build/site/specifications/1.1/index.html)
- [build/site/specifications/1.2/index.html](build/site/specifications/1.2/index.html)
- [build/site/specifications/1.2/specs/C2PA_Specification.html](build/site/specifications/1.2/specs/C2PA_Specification.html)
- [build/site/specifications/1.3/ai-ml/ai_ml.html](build/site/specifications/1.3/ai-ml/ai_ml.html)
- [build/site/specifications/1.3/explainer/Explainer.html](build/site/specifications/1.3/explainer/Explainer.html)
- [build/site/specifications/1.3/guidance/Guidance.html](build/site/specifications/1.3/guidance/Guidance.html)
- [build/site/specifications/1.3/index.html](build/site/specifications/1.3/index.html)
- [build/site/specifications/1.3/specs/C2PA_Specification.html](build/site/specifications/1.3/specs/C2PA_Specification.html)
- [build/site/specifications/1.4/attestations/attestation.html](build/site/specifications/1.4/attestations/attestation.html)
- [build/site/specifications/1.4/decoupled/Decoupled.html](build/site/specifications/1.4/decoupled/Decoupled.html)
- [build/site/specifications/1.4/specs/C2PA_Specification.html](build/site/specifications/1.4/specs/C2PA_Specification.html)
- [build/site/specifications/1.4/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/1.4/specs/_attachments/C2PA_Specification.pdf)
- [build/site/specifications/2.0/index.html](build/site/specifications/2.0/index.html)
- [build/site/specifications/2.0/specs/C2PA_Specification.html](build/site/specifications/2.0/specs/C2PA_Specification.html)
- [build/site/specifications/2.0/specs/ContentCredentials.html](build/site/specifications/2.0/specs/ContentCredentials.html)
- [build/site/specifications/2.1/index.html](build/site/specifications/2.1/index.html)

</details>



This document traces the evolution of C2PA technical specifications from the initial 1.0 release through the current 2.2 version, highlighting major architectural changes, new features, and documentation restructuring across each release. It focuses on specification-level changes rather than implementation details.

For information about the current specification features, see [Current Specification (v2.2)](#3.3). For core architectural concepts that remain consistent across versions, see [Core Architecture and Concepts](#3.1).

## Version Release Timeline

The C2PA specifications have evolved through eight major versions, each introducing significant enhancements to the content provenance framework:

```mermaid
timeline
    title "C2PA Specification Evolution Timeline"
    
    section Foundation Era
        v1.0 : "Core C2PA Framework"
             : "Basic Manifests & Claims"
             : "Digital Signatures"
             : "JUMBF Embedding"
    
    section Enhancement Era  
        v1.1 : "UX Recommendations"
             : "Incremental Updates"
        
        v1.2 : "Explainer Document"
             : "Implementation Guidance"
             
        v1.3 : "AI/ML Integration"
             : "Data Poisoning Protection"
             : "Model Credentials"
    
    section Advanced Features Era
        v1.4 : "Hardware Attestations"
             : "Decoupled API"
             : "Technical Specifications Category"
             
        v2.0 : "Major Architecture Revision"
             : "Enhanced Security Framework"
             : "Content Credentials Branding"
             
        v2.1 : "Soft Binding Enhancements"
             : "External Manifest Support"
             
        v2.2 : "Latest Features"
             : "Current Production Version"
```

**Sources:** [build/site/specifications/1.4/specs/C2PA_Specification.html:154-178](), [build/site/specifications/2.0/index.html:153-178](), [build/site/specifications/2.1/index.html:135-161]()

## Document Structure Evolution

The organization and categorization of C2PA documents has evolved significantly, reflecting the growing complexity and specialization of the specification ecosystem:

```mermaid
graph TD
    subgraph "v1.0-v1.2 Structure"
        V1_SPEC["C2PA_Specification.html"]
        V1_EXPLAINER["Explainer.html<br/>(v1.2+)"]
        V1_GUIDANCE["Guidance.html<br/>(v1.2+)"]
        V1_UX["UX_Recommendations.html"]
        V1_SECURITY["Security_Considerations.html"]
        V1_HARMS["Harms_Modelling.html"]
    end
    
    subgraph "v1.3 AI/ML Addition"
        V13_SPEC["C2PA_Specification.html"]
        V13_AIML["ai_ml.html<br/>NEW"]
        V13_OTHER["Other Documents"]
    end
    
    subgraph "v1.4+ Categorized Structure"
        V14_TECH["Technical Specifications"]
        V14_INFO["Informative Documents"]
        
        V14_TECH --> V14_CREDENTIALS["Content Credentials"]
        V14_TECH --> V14_ATTEST["Attestations<br/>NEW"]
        
        V14_INFO --> V14_EXPLAINER["Explainer"]
        V14_INFO --> V14_GUIDANCE["Guidance for Implementers"]
        V14_INFO --> V14_UX_REC["User Experience Guidance"]
        V14_INFO --> V14_SEC["Security Considerations"]
        V14_INFO --> V14_HARMS_MOD["Harms Modelling"]
        V14_INFO --> V14_AIML_GUIDE["AI/ML Guidance"]
    end
    
    subgraph "v2.0+ Content Credentials Era"
        V20_TECH["Technical Specifications"]
        V20_GUID["Guidance & Informative Documents"]
        
        V20_TECH --> V20_CC["Content Credentials"]
        V20_TECH --> V20_ATTEST["Attestations"]
        
        V20_GUID --> V20_DOCS["Various Guidance Documents"]
    end
```

**Sources:** [build/site/specifications/1.2/index.html:73-91](), [build/site/specifications/1.4/index.html:73-108](), [build/site/specifications/2.0/index.html:73-108]()

## Major Version Changes

### Version 1.0: Foundation Release

The initial C2PA specification established the core framework for content provenance:

| Component | Description |
|-----------|-------------|
| **Manifests** | Core data structure for provenance information |
| **Claims** | Digitally signed statements about assets |
| **Assertions** | Individual provenance statements within claims |
| **JUMBF Embedding** | Standard method for embedding manifests in media files |
| **Trust Model** | X.509 certificate-based identity framework |

Key architectural decisions made in v1.0 that persist through v2.2:
- JUMBF (JPEG Universal Metadata Box Format) as the container format
- COSE (CBOR Object Signing and Encryption) for digital signatures
- Modular assertion system for extensibility

**Sources:** [build/site/specifications/1.0/specs/C2PA_Specification.html]()

### Version 1.1: User Experience Focus

Version 1.1 introduced the first major expansion beyond core technical specifications:

- **User Experience Recommendations**: Formal guidance for implementing C2PA-aware user interfaces
- **Disclosure Levels**: Structured approach to presenting provenance information to users
- Incremental technical updates to the core specification

**Sources:** [build/site/specifications/1.1/index.html:83]()

### Version 1.2: Implementation Support

Version 1.2 marked the beginning of comprehensive implementation support documentation:

- **Explainer Document**: High-level overview for non-technical stakeholders
- **Implementation Guidance**: Detailed technical guidance for developers
- Enhanced documentation organization

The addition of these documents reflected the specification's maturation from a pure technical standard to a comprehensive framework supporting real-world deployment.

**Sources:** [build/site/specifications/1.2/index.html:77-80]()

### Version 1.3: AI/ML Integration

Version 1.3 introduced the first major domain-specific extension:

```mermaid
graph LR
    subgraph "AI/ML Threat Model"
        DATA_POISON["Data Poisoning<br/>Protection"]
        SOFTWARE_POISON["Software Poisoning<br/>Prevention"]
        MODEL_POISON["Model Poisoning<br/>Detection"]
    end
    
    subgraph "C2PA Protection Mechanisms"
        DATASET_CC["Dataset Content<br/>Credentials"]
        SBOM_SIGN["Signed Software<br/>Bill of Materials"]
        MODEL_CC["Model Content<br/>Credentials"]
    end
    
    DATA_POISON --> DATASET_CC
    SOFTWARE_POISON --> SBOM_SIGN
    MODEL_POISON --> MODEL_CC
    
    DATASET_CC --> SIDECAR["Sidecar Files<br/>for Non-Media Data"]
    SBOM_SIGN --> SPDX["Enhanced SPDX<br/>Integration"]
    MODEL_CC --> COMPRESSION["Compressed Model<br/>Handling"]
```

Key innovations in v1.3:
- **AI/ML Content Credentials**: Framework for protecting training data, software, and models
- **Sidecar File Support**: Content Credentials for non-embeddable file formats
- **SPDX Integration**: Enhanced software bill of materials with C2PA signatures

**Sources:** [build/site/specifications/1.3/ai-ml/ai_ml.html:235-270]()

### Version 1.4: Hardware Attestation and Decoupling

Version 1.4 introduced two major architectural enhancements:

#### Hardware Attestation Framework

```mermaid
graph TD
    subgraph "Attestation Types"
        IMPLICIT["Implicit Attestation<br/>Device-Level Trust"]
        EXPLICIT["Explicit Attestation<br/>Application-Level Trust"]
    end
    
    subgraph "Hardware Platforms"
        ANDROID["Android Key<br/>Attestation"]
        SGX["Intel SGX<br/>Enclaves"]
        TPM["TPM 2.0<br/>Hardware"]
        RATS["IETF RATS<br/>Framework"]
    end
    
    subgraph "Trust Integration"
        IA_KEYS["IA-Key Certificates"]
        CLAIM_SIG["Enhanced Claim<br/>Signatures"]
        VALIDATION["Hardware-Backed<br/>Validation"]
    end
    
    IMPLICIT --> ANDROID
    IMPLICIT --> SGX
    IMPLICIT --> TPM
    EXPLICIT --> RATS
    
    ANDROID --> IA_KEYS
    SGX --> IA_KEYS
    TPM --> IA_KEYS
    RATS --> CLAIM_SIG
    
    IA_KEYS --> VALIDATION
    CLAIM_SIG --> VALIDATION
```

#### Decoupled API for External Storage

The introduction of soft binding capabilities allowed C2PA manifests to be stored separately from the assets they protect, enabling new deployment scenarios.

**Sources:** [build/site/specifications/1.4/attestations/attestation.html:225-280](), [build/site/specifications/1.4/decoupled/Decoupled.html]()

### Version 2.0: Major Architecture Revision

Version 2.0 represented the largest architectural shift since the initial release:

#### Rebranding to Content Credentials

The specification was rebranded from "C2PA Technical Specification" to "Content Credentials : C2PA Technical Specification", reflecting the product-focused evolution of the standard.

#### Enhanced Security Framework

- **Refined Trust Model**: Streamlined approaches to establishing trust relationships
- **Improved Validation Procedures**: More robust validation algorithms
- **Security-First Design**: Enhanced focus on security considerations throughout

#### Document Restructuring

The document organization was refined into clearer categories:
- **Technical Specifications**: Core normative standards
- **Guidance & Informative Documents**: Implementation support materials

**Sources:** [build/site/specifications/2.0/specs/C2PA_Specification.html:6](), [build/site/specifications/2.0/index.html:224-267]()

### Version 2.1: Soft Binding Enhancements

Version 2.1 focused on expanding the soft binding capabilities introduced in v1.4:

- **Enhanced External Manifest Support**: Improved mechanisms for storing manifests separately from assets
- **Robust Soft Binding Resolution**: More reliable linking between assets and external manifests
- **Content Credential Maturation**: Further refinement of the Content Credentials concept

**Sources:** [build/site/specifications/2.1/index.html]()

### Version 2.2: Current Production Version

Version 2.2 represents the current state of the specification, incorporating lessons learned from real-world deployments and continuing the evolution toward a production-ready standard.

## Feature Addition Timeline

The following table summarizes when major features were introduced across versions:

| Feature Category | Version | Specific Features |
|------------------|---------|-------------------|
| **Core Framework** | v1.0 | Manifests, Claims, Assertions, JUMBF embedding |
| **User Experience** | v1.1 | Disclosure levels, UX recommendations |
| **Developer Support** | v1.2 | Explainer, Implementation guidance |
| **AI/ML Integration** | v1.3 | Model credentials, Data poisoning protection |
| **Hardware Trust** | v1.4 | Attestations, Hardware-backed signing |
| **External Storage** | v1.4 | Soft binding, Decoupled API |
| **Security Enhancement** | v2.0 | Refined trust model, Enhanced validation |
| **Content Credentials** | v2.0+ | Product branding, Market positioning |
| **Production Readiness** | v2.1-v2.2 | Real-world deployment optimizations |

## Specification File Structure

The file organization within each version follows a consistent pattern:

```mermaid
graph LR
    subgraph "Version Directory"
        VERSION_ROOT["/specifications/X.Y/"]
        
        VERSION_ROOT --> SPECS_DIR["specs/"]
        VERSION_ROOT --> EXPLAINER_DIR["explainer/"]
        VERSION_ROOT --> GUIDANCE_DIR["guidance/"]
        VERSION_ROOT --> UX_DIR["ux/"]
        VERSION_ROOT --> SECURITY_DIR["security/"]
        VERSION_ROOT --> AIML_DIR["ai-ml/<br/>(v1.3+)"]
        VERSION_ROOT --> ATTEST_DIR["attestations/<br/>(v1.4+)"]
        VERSION_ROOT --> DECOUPLE_DIR["decoupled/<br/>(v1.4+)"]
    end
    
    subgraph "Core Documents"
        SPECS_DIR --> MAIN_SPEC["C2PA_Specification.html"]
        SPECS_DIR --> ATTACHMENTS["_attachments/<br/>PDFs, Schemas"]
        
        EXPLAINER_DIR --> EXPLAINER_HTML["Explainer.html"]
        GUIDANCE_DIR --> GUIDANCE_HTML["Guidance.html"]
        UX_DIR --> UX_HTML["UX_Recommendations.html"]
        SECURITY_DIR --> SEC_HTML["Security_Considerations.html"]
        SECURITY_DIR --> HARMS_HTML["Harms_Modelling.html"]
    end
```

**Sources:** [build/site/specifications/1.4/specs/C2PA_Specification.html:1-8](), [build/site/specifications/2.0/specs/C2PA_Specification.html:1-8]()

This evolution reflects the C2PA specification's growth from a focused technical standard to a comprehensive framework supporting diverse deployment scenarios while maintaining backward compatibility and architectural coherence.

---

# Page: Current Specification (v2.2)

# Current Specification (v2.2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/2.2/index.html](build/site/specifications/2.2/index.html)
- [build/site/specifications/2.2/specs/C2PA_Specification.html](build/site/specifications/2.2/specs/C2PA_Specification.html)
- [build/site/specifications/2.2/specs/ContentCredentials.html](build/site/specifications/2.2/specs/ContentCredentials.html)
- [build/site/specifications/2.2/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/2.2/specs/_attachments/C2PA_Specification.pdf)

</details>



This document covers the current C2PA technical specification version 2.2, focusing on Content Credentials as the primary implementation of content provenance and authenticity standards. This represents the latest stable release with mature technical features and implementation guidance.

For information about the evolution from earlier versions, see [Specification Evolution (v1.0 to v2.2)](#3.2). For foundational architectural concepts that span all versions, see [Core Architecture and Concepts](#3.1).

## Content Credentials Overview

Version 2.2 establishes **Content Credentials** as the preferred consumer-facing term for C2PA technology, while maintaining **C2PA Manifest** as the technical specification name. This version represents a mature implementation with comprehensive support for digital asset provenance across multiple media types.

### Key Features in v2.2

| Feature | Description | Implementation Status |
|---------|-------------|----------------------|
| Content Credentials | Consumer-friendly branding for C2PA technology | Primary terminology |
| Soft Binding API | External manifest storage and retrieval | Fully specified |
| Enhanced Validation | Comprehensive validation framework | Complete |
| Multi-format Support | JPEG, PNG, PDF, video, audio formats | Production ready |
| Trust Model | X.509 certificate-based identity verification | Mature |
| AI/ML Integration | Specific guidance for AI-generated content | Documented |

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:1-600](), [build/site/specifications/2.2/specs/ContentCredentials.html:1-400]()

## Technical Architecture Overview

```mermaid
graph TB
    subgraph "Content Creation Layer"
        CAMERA["Camera/Device"]
        EDITOR["Editing Software"]
        AI_TOOL["AI Generation Tool"]
    end
    
    subgraph "C2PA Core Components"
        CLAIM_GEN["Claim Generator"]
        ASSERTIONS["Assertions Store"]
        CLAIM["Claim Structure"]
        SIGNATURE["Claim Signature"]
    end
    
    subgraph "Storage & Binding"
        HARD_BIND["Hard Bindings\n(Cryptographic Hashes)"]
        SOFT_BIND["Soft Bindings\n(Fingerprints/Watermarks)"]
        EMBEDDED["Embedded Manifests\n(JUMBF Containers)"]
        EXTERNAL["External Repositories\n(Manifest Stores)"]
    end
    
    subgraph "Validation & Trust"
        VALIDATOR["Manifest Validator"]
        CERT_CHAIN["X.509 Certificate Chain"]
        TRUST_LIST["C2PA Trust List"]
        TIMESTAMP["RFC 3161 Timestamps"]
    end
    
    subgraph "Consumer Applications"
        UX_L1["UX Level 1\n(Basic Indicators)"]
        UX_L2["UX Level 2\n(Detailed Info)"]
        UX_L3["UX Level 3\n(Technical Details)"]
        UX_L4["UX Level 4\n(Full Provenance)"]
    end
    
    CAMERA --> CLAIM_GEN
    EDITOR --> CLAIM_GEN
    AI_TOOL --> CLAIM_GEN
    
    CLAIM_GEN --> ASSERTIONS
    CLAIM_GEN --> CLAIM
    CLAIM_GEN --> SIGNATURE
    
    CLAIM --> HARD_BIND
    CLAIM --> SOFT_BIND
    ASSERTIONS --> EMBEDDED
    ASSERTIONS --> EXTERNAL
    
    EMBEDDED --> VALIDATOR
    EXTERNAL --> VALIDATOR
    VALIDATOR --> CERT_CHAIN
    CERT_CHAIN --> TRUST_LIST
    VALIDATOR --> TIMESTAMP
    
    VALIDATOR --> UX_L1
    VALIDATOR --> UX_L2
    VALIDATOR --> UX_L3
    VALIDATOR --> UX_L4
```

This architecture diagram shows the complete v2.2 implementation flow from content creation through validation to consumer presentation.

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:480-593](), [build/site/specifications/2.2/specs/C2PA_Specification.html:2850-3350]()

## Core Data Structures and Components

### C2PA Manifest Structure

```mermaid
graph LR
    subgraph "C2PA_Manifest"
        CLAIM_CBOR["claim\n(CBOR-encoded)"]
        SIGNATURE_COSE["signature\n(COSE structure)"]
        ASSERTIONS_JUMBF["assertions\n(JUMBF containers)"]
    end
    
    subgraph "Claim_Structure"
        CLAIM_UUID["dc:instanceID\n(UUID)"]
        CLAIM_FORMAT["dc:format\n(MIME type)"]
        HARD_BINDINGS["c2pa.hash.*\n(Content hashes)"]
        SOFT_BINDINGS["c2pa.soft_binding\n(Recovery info)"]
        ASSERTION_REFS["c2pa.assertions\n(Reference list)"]
    end
    
    subgraph "Assertion_Types"
        ACTIONS["c2pa.actions"]
        METADATA["c2pa.metadata"]
        THUMBNAIL["c2pa.thumbnail"]
        INGREDIENT["c2pa.ingredient"]
        TIMESTAMP["c2pa.timestamp"]
    end
    
    CLAIM_CBOR --> CLAIM_UUID
    CLAIM_CBOR --> CLAIM_FORMAT
    CLAIM_CBOR --> HARD_BINDINGS
    CLAIM_CBOR --> SOFT_BINDINGS
    CLAIM_CBOR --> ASSERTION_REFS
    
    ASSERTIONS_JUMBF --> ACTIONS
    ASSERTIONS_JUMBF --> METADATA
    ASSERTIONS_JUMBF --> THUMBNAIL
    ASSERTIONS_JUMBF --> INGREDIENT
    ASSERTIONS_JUMBF --> TIMESTAMP
```

### Standard Assertion Labels

| Assertion Label | Purpose | Data Format |
|----------------|---------|-------------|
| `c2pa.hash.data` | Primary content hash | CBOR hash structure |
| `c2pa.hash.bmff` | BMFF-based video hash | Box-specific hashing |
| `c2pa.actions` | Edit/creation history | JSON action sequence |
| `c2pa.ingredient` | Referenced source materials | CBOR ingredient data |
| `c2pa.metadata` | Asset metadata | JSON/XMP serialization |
| `c2pa.thumbnail` | Preview image | JPEG/PNG binary data |
| `c2pa.soft_binding` | Recovery mechanisms | JSON binding info |

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:8500-9500](), [build/site/specifications/2.2/specs/C2PA_Specification.html:10000-12000]()

## Validation Process Flow

```mermaid
flowchart TD
    START["Asset with Manifest"] --> LOCATE["Locate Active Manifest"]
    LOCATE --> PARSE["Parse JUMBF Structure"]
    PARSE --> EXTRACT["Extract Claim & Signature"]
    
    EXTRACT --> VERIFY_SIG["Verify Claim Signature\n(COSE validation)"]
    VERIFY_SIG --> CHECK_CERT["Validate Certificate Chain"]
    CHECK_CERT --> CHECK_TRUST["Check Trust List"]
    CHECK_TRUST --> TIMESTAMP_VAL["Validate Timestamps\n(RFC 3161)"]
    
    TIMESTAMP_VAL --> HASH_VAL["Validate Content Hashes"]
    HASH_VAL --> ASSERTION_VAL["Validate Assertions"]
    ASSERTION_VAL --> INGREDIENT_VAL["Validate Ingredients"]
    
    INGREDIENT_VAL --> SUCCESS["Validation Success"]
    
    VERIFY_SIG -->|"Signature Invalid"| FAIL_SIG["Validation Failure:\nSignature Error"]
    CHECK_CERT -->|"Certificate Invalid"| FAIL_CERT["Validation Failure:\nCertificate Error"]
    CHECK_TRUST -->|"Untrusted Signer"| FAIL_TRUST["Validation Failure:\nTrust Error"]
    HASH_VAL -->|"Hash Mismatch"| FAIL_HASH["Validation Failure:\nContent Modified"]
    
    FAIL_SIG --> REPORT["Generate Validation Report"]
    FAIL_CERT --> REPORT
    FAIL_TRUST --> REPORT
    FAIL_HASH --> REPORT
    SUCCESS --> REPORT
```

The validation process follows the sequence defined in section 15 of the specification, with specific error handling for each validation step.

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:6500-8000]()

## Cryptographic Implementation

### Supported Algorithms

| Component | Algorithm | Standard | Usage |
|-----------|-----------|----------|-------|
| Digital Signatures | ECDSA P-256 | RFC 5758 | Primary signing |
| Digital Signatures | ECDSA P-384 | RFC 5758 | High security |
| Digital Signatures | EdDSA | RFC 8032 | Modern curves |
| Digital Signatures | RSA PSS | RFC 8017 | Legacy support |
| Content Hashing | SHA-256 | RFC 6234 | Standard hashing |
| Content Hashing | SHA-384 | RFC 6234 | Enhanced security |
| Content Hashing | SHA-512 | RFC 6234 | Maximum security |
| Signature Format | COSE | RFC 8152 | Signature container |
| Timestamp Format | RFC 3161 | RFC 3161 | Time attestation |

### Certificate Requirements

```mermaid
graph TB
    subgraph "Certificate_Chain"
        ROOT_CA["Root CA\n(Trust Anchor)"]
        INTER_CA["Intermediate CA\n(Optional)"]
        END_CERT["End Entity Certificate\n(Signer Identity)"]
    end
    
    subgraph "Certificate_Extensions"
        KEY_USAGE["Key Usage:\ndigitalSignature"]
        EXT_KEY_USAGE["Extended Key Usage:\ndocumentSigning"]
        SAN["Subject Alternative Name\n(Optional)"]
        LOGO["Logotype Extension\n(RFC 9399)"]
    end
    
    subgraph "Validation_Requirements"
        OCSP["OCSP Validation\n(RFC 6960)"]
        CRL["CRL Checking\n(RFC 5280)"]
        PATH_VAL["Path Validation\n(RFC 5280)"]
    end
    
    ROOT_CA --> INTER_CA
    INTER_CA --> END_CERT
    
    END_CERT --> KEY_USAGE
    END_CERT --> EXT_KEY_USAGE
    END_CERT --> SAN
    END_CERT --> LOGO
    
    END_CERT --> OCSP
    END_CERT --> CRL
    END_CERT --> PATH_VAL
```

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:4000-4500](), [build/site/specifications/2.2/specs/C2PA_Specification.html:4800-5300]()

## Content Binding Mechanisms

### Hard Binding Implementation

Hard bindings use cryptographic hashes to create tamper-evident content associations:

```mermaid
graph LR
    subgraph "Content_Types"
        IMAGE["Image Content\n(Pixel Data)"]
        VIDEO["Video Content\n(Frame Data)"]
        AUDIO["Audio Content\n(Sample Data)"]
        DOCUMENT["Document Content\n(Text/Layout)"]
    end
    
    subgraph "Hash_Assertions"
        DATA_HASH["c2pa.hash.data\n(Full content hash)"]
        BMFF_HASH["c2pa.hash.bmff\n(Container-specific)"]
        BOX_HASH["c2pa.hash.boxes\n(Selective boxes)"]
        COLLECTION_HASH["c2pa.hash.collection\n(Multi-asset)"]
    end
    
    subgraph "Hash_Algorithms"
        SHA256["SHA-256"]
        SHA384["SHA-384"]
        SHA512["SHA-512"]
    end
    
    IMAGE --> DATA_HASH
    VIDEO --> BMFF_HASH
    AUDIO --> DATA_HASH
    DOCUMENT --> DATA_HASH
    
    VIDEO --> BOX_HASH
    DOCUMENT --> COLLECTION_HASH
    
    DATA_HASH --> SHA256
    BMFF_HASH --> SHA256
    BOX_HASH --> SHA384
    COLLECTION_HASH --> SHA512
```

### Soft Binding for External Storage

Soft bindings enable manifest recovery when hard bindings are unavailable:

| Binding Type | Technology | Use Case | Recovery Method |
|--------------|------------|----------|-----------------|
| Fingerprint | Perceptual hashing | Content similarity matching | Database lookup |
| Invisible Watermark | Steganographic embedding | Robust to modifications | Extraction algorithm |
| Visible Watermark | Human-readable overlay | Social media scenarios | QR code/URL |
| Metadata Embedding | Standards-based metadata | Professional workflows | XMP/EXIF parsing |

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:2500-3500](), [build/site/specifications/2.2/specs/C2PA_Specification.html:6000-6500]()

## File Format Integration

### Embedding Specifications

```mermaid
graph TB
    subgraph "Media_Formats"
        JPEG["JPEG\n(.jpg, .jpeg)"]
        PNG["PNG\n(.png)"]
        HEIF["HEIF\n(.heic, .heif)"]
        MP4["MP4\n(.mp4, .m4v)"]
        PDF["PDF\n(.pdf)"]
        TIFF["TIFF\n(.tif, .tiff)"]
    end
    
    subgraph "Embedding_Methods"
        JUMBF_APP11["JUMBF in APP11\n(JPEG)"]
        JUMBF_CHUNK["JUMBF Chunk\n(PNG)"]
        JUMBF_BOX["JUMBF Box\n(BMFF formats)"]
        PDF_OBJECT["PDF Object\n(Attachment)"]
        TIFF_TAG["TIFF Tag\n(Custom field)"]
    end
    
    subgraph "Container_Structure"
        SUPERBOX["c2pa Superbox\n(Type: 'c2pa')"]
        MANIFEST_BOX["Manifest Box\n(CBOR data)"]
        ASSERTION_BOX["Assertion Box\n(Binary data)"]
    end
    
    JPEG --> JUMBF_APP11
    PNG --> JUMBF_CHUNK
    HEIF --> JUMBF_BOX
    MP4 --> JUMBF_BOX
    PDF --> PDF_OBJECT
    TIFF --> TIFF_TAG
    
    JUMBF_APP11 --> SUPERBOX
    JUMBF_CHUNK --> SUPERBOX
    JUMBF_BOX --> SUPERBOX
    
    SUPERBOX --> MANIFEST_BOX
    SUPERBOX --> ASSERTION_BOX
```

### Format-Specific Considerations

| Format | Embedding Location | Size Limitations | Compatibility Notes |
|--------|-------------------|------------------|-------------------|
| JPEG | APP11 segment | 65KB per segment | Multiple segments supported |
| PNG | Ancillary chunk | 2GB theoretical | Follows PNG spec |
| HEIF | Meta box | No practical limit | ISO BMFF structure |
| MP4 | UUID box | No practical limit | Compatible with players |
| PDF | File attachment | No practical limit | PDF 1.7+ required |

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:12000-15000](), [build/site/specifications/2.2/index.html:230-242]()

## Advanced Features in v2.2

### Soft Binding API Specification

The Soft Binding API enables manifest recovery through external repositories:

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant REPO as "Manifest Repository"
    participant VALIDATOR as "Validator"
    
    APP->>VALIDATOR: Validate Asset
    VALIDATOR->>VALIDATOR: Check for Embedded Manifest
    VALIDATOR->>VALIDATOR: Extract Soft Binding Info
    VALIDATOR->>REPO: Query by Fingerprint/Watermark
    REPO->>VALIDATOR: Return Manifest
    VALIDATOR->>VALIDATOR: Validate Retrieved Manifest
    VALIDATOR->>APP: Return Validation Result
```

### AI/ML Integration Points

Version 2.2 provides specific guidance for AI and machine learning workflows:

| Integration Point | Specification | Implementation |
|------------------|---------------|----------------|
| Training Data Provenance | `c2pa.training.dataset` assertion | JSON metadata |
| Model Information | `c2pa.ai.model` assertion | Model fingerprinting |
| Generation Parameters | `c2pa.ai.generation` assertion | Parameter serialization |
| Human Review | `c2pa.ai.review` assertion | Review attestation |

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html](), [build/site/specifications/2.2/ai-ml/ai_ml.html]()

## Implementation Standards and Best Practices

### Required Implementation Features

For v2.2 compliance, implementations must support:

1. **Core Manifest Processing**
   - JUMBF container parsing
   - CBOR claim deserialization
   - COSE signature verification

2. **Validation Framework**
   - Certificate chain validation
   - Timestamp verification
   - Content hash validation

3. **Standard Assertions**
   - `c2pa.hash.data` processing
   - `c2pa.actions` interpretation
   - `c2pa.ingredient` handling

4. **Trust Model**
   - X.509 certificate processing
   - Trust list integration
   - Revocation checking

### Optional Advanced Features

1. **Soft Binding Support**
   - External manifest retrieval
   - Fingerprint matching
   - Watermark extraction

2. **Enhanced Validation**
   - Ingredient validation
   - Redaction handling
   - Multi-step processing

Sources: [build/site/specifications/2.2/specs/C2PA_Specification.html:15000-18000](), [build/site/specifications/2.2/guidance/Guidance.html]()

---

# Page: Security and Trust Framework

# Security and Trust Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.0/explainer/_attachments/Explainer.pdf](build/site/specifications/1.0/explainer/_attachments/Explainer.pdf)
- [build/site/specifications/1.0/guidance/_attachments/Guidance.pdf](build/site/specifications/1.0/guidance/_attachments/Guidance.pdf)
- [build/site/specifications/1.0/security/Harms_Modelling.html](build/site/specifications/1.0/security/Harms_Modelling.html)
- [build/site/specifications/1.0/security/Security_Considerations.html](build/site/specifications/1.0/security/Security_Considerations.html)
- [build/site/specifications/1.0/security/_attachments/Harms_Modelling.pdf](build/site/specifications/1.0/security/_attachments/Harms_Modelling.pdf)
- [build/site/specifications/1.0/security/_attachments/Security_Considerations.pdf](build/site/specifications/1.0/security/_attachments/Security_Considerations.pdf)
- [build/site/specifications/1.0/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/1.0/specs/_attachments/C2PA_Specification.pdf)
- [build/site/specifications/1.0/ux/UX_Recommendations.html](build/site/specifications/1.0/ux/UX_Recommendations.html)
- [build/site/specifications/1.0/ux/_attachments/UX_Recommendations.pdf](build/site/specifications/1.0/ux/_attachments/UX_Recommendations.pdf)

</details>



This document covers the security architecture, trust infrastructure, and risk assessment frameworks that underpin the C2PA specifications. It encompasses cryptographic mechanisms, threat modeling methodologies, harms assessment processes, and validation procedures that ensure the integrity and trustworthiness of content provenance data.

For implementation-specific security guidance, see [Implementation Guidance](#5). For user-facing security disclosure recommendations, see [User Experience Recommendations](#5.2).

## Security Architecture Overview

The C2PA security framework is built on a multi-layered architecture that provides cryptographic integrity, identity verification, and tamper detection for digital content provenance.

```mermaid
graph TB
    subgraph "Content Layer"
        Asset["Digital Asset<br/>(Image/Video/Audio)"]
        ManifestStore["C2PA Manifest Store<br/>(JUMBF Container)"]
    end
    
    subgraph "Provenance Layer"
        ActiveManifest["Active Manifest"]
        IngredientManifests["Ingredient Manifests"]
        Claims["Claims"]
        Assertions["Assertions"]
    end
    
    subgraph "Cryptographic Layer"
        ClaimSignatures["Claim Signatures<br/>(COSE/JOSE)"]
        ContentBindings["Content Bindings<br/>(Hard/Soft)"]
        Certificates["X.509 Certificates"]
        Timestamps["RFC 3161 Timestamps"]
    end
    
    subgraph "Trust Layer"
        TrustLists["Trust Lists"]
        CertificateAuthorities["Certificate Authorities"]
        RevocationStatus["Revocation Status"]
        IdentityValidation["Identity Validation"]
    end
    
    Asset --> ManifestStore
    ManifestStore --> ActiveManifest
    ManifestStore --> IngredientManifests
    ActiveManifest --> Claims
    ActiveManifest --> Assertions
    Claims --> ClaimSignatures
    Claims --> ContentBindings
    ClaimSignatures --> Certificates
    ClaimSignatures --> Timestamps
    Certificates --> TrustLists
    Certificates --> CertificateAuthorities
    Certificates --> RevocationStatus
    TrustLists --> IdentityValidation
```

**Sources:** [build/site/specifications/1.0/security/Security_Considerations.html:354-519](), [build/site/specifications/1.0/security/Security_Considerations.html:240-280]()

## Core Security Components

### Trust Model Implementation

The C2PA trust model centers on cryptographic identity verification of content signers, with support for both human and service identities.

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| **Signing Identity** | Entity responsible for content claims | X.509 certificates, pseudonymous/anonymous signing |
| **Claim Signatures** | Cryptographic proof of claim integrity | COSE/JOSE signature formats |
| **Trusted Timestamping** | Temporal integrity and revocation handling | RFC 3161 timestamp tokens |
| **Trust Lists** | Authorized certificate authorities | Configurable CA validation chains |

```mermaid
graph LR
    subgraph "Identity Framework"
        SigningKey["Signing Key<br/>(Private)"]
        Certificate["X.509 Certificate<br/>(Public Identity)"]
        CA["Certificate Authority"]
        TrustList["Trust List"]
    end
    
    subgraph "Claim Generation"
        ClaimData["Claim Data"]
        ClaimSignature["Claim Signature<br/>(COSE/JOSE)"]
        Timestamp["Timestamp Token<br/>(RFC 3161)"]
    end
    
    subgraph "Validation Process"
        CertValidation["Certificate Validation"]
        SignatureVerification["Signature Verification"]
        RevocationCheck["Revocation Check"]
        TimestampValidation["Timestamp Validation"]
    end
    
    SigningKey --> ClaimSignature
    Certificate --> ClaimSignature
    CA --> Certificate
    TrustList --> CA
    
    ClaimData --> ClaimSignature
    ClaimSignature --> Timestamp
    
    Certificate --> CertValidation
    ClaimSignature --> SignatureVerification
    Certificate --> RevocationCheck
    Timestamp --> TimestampValidation
```

**Sources:** [build/site/specifications/1.0/security/Security_Considerations.html:456-463](), [build/site/specifications/1.0/security/Security_Considerations.html:465-475]()

### Content Binding Mechanisms

C2PA provides two types of content bindings to associate provenance data with digital assets:

**Hard Bindings:**
- Strict cryptographic association between manifest and asset
- Hash-based content integrity verification
- Embedded manifest stores within asset containers

**Soft Bindings:**
- Flexible association supporting external manifest storage
- Multiple assets per manifest or multiple manifests per asset
- Repository-based manifest retrieval

```mermaid
graph TB
    subgraph "Hard Binding"
        EmbeddedAsset["Asset with Embedded<br/>Manifest Store"]
        HashBinding["Content Hash<br/>Binding"]
        IntegrityCheck["Integrity Verification"]
    end
    
    subgraph "Soft Binding"
        ExternalAsset["Asset"]
        ManifestRepository["External Manifest<br/>Repository"]
        SoftBindingAPI["Soft Binding<br/>Resolution API"]
    end
    
    subgraph "Validation Layer"
        HardValidation["Hard Binding<br/>Validation"]
        SoftValidation["Soft Binding<br/>Validation"]
        ValidationResult["Validation Result<br/>(Valid/Invalid/Incomplete)"]
    end
    
    EmbeddedAsset --> HashBinding
    HashBinding --> IntegrityCheck
    IntegrityCheck --> HardValidation
    
    ExternalAsset --> SoftBindingAPI
    ManifestRepository --> SoftBindingAPI
    SoftBindingAPI --> SoftValidation
    
    HardValidation --> ValidationResult
    SoftValidation --> ValidationResult
```

**Sources:** [build/site/specifications/1.0/security/Security_Considerations.html:477-487](), [build/site/specifications/1.0/security/Security_Considerations.html:489-493]()

## Threat Model and Security Considerations

### Security Principles

The C2PA security model enforces three core principles:

| Principle | Implementation | Detection Method |
|-----------|---------------|------------------|
| **Integrity** | Cryptographic signatures on all provenance data | Signature validation, hash verification |
| **Availability** | Distributed manifest storage, optional network dependencies | Soft binding repositories, offline validation |
| **Confidentiality** | Assertion redaction, anonymous signing, encryption support | W3C Verifiable Credentials, custom assertion formats |

### Threat Categories and Countermeasures

```mermaid
graph TD
    subgraph "Asset Threats"
        T1["Manifest Stripping"]
        T2["Asset Tampering"]
        T3["Content Substitution"]
    end
    
    subgraph "Provenance Threats"
        T4["Manifest Tampering"]
        T5["Signature Forgery"]
        T6["Identity Spoofing"]
    end
    
    subgraph "Infrastructure Threats"
        T7["CA Compromise"]
        T8["Repository Attacks"]
        T9["Network Interference"]
    end
    
    subgraph "Countermeasures"
        C1["Soft Binding<br/>Repositories"]
        C2["Content Hash<br/>Verification"]
        C3["Certificate<br/>Validation"]
        C4["Tamper Detection<br/>Algorithms"]
        C5["Trust List<br/>Management"]
        C6["Offline Validation<br/>Support"]
    end
    
    T1 --> C1
    T2 --> C2
    T3 --> C2
    T4 --> C4
    T5 --> C3
    T6 --> C3
    T7 --> C5
    T8 --> C6
    T9 --> C6
```

**Sources:** [build/site/specifications/1.0/security/Security_Considerations.html:522-600](), [build/site/specifications/1.0/security/Security_Considerations.html:294-318]()

## Harms Modeling Framework

### Three-Phase Assessment Methodology

The C2PA employs a systematic harms modeling approach adapted from Microsoft's Harms Modeling Framework and BSR's Human Rights Due Diligence Assessment.

```mermaid
graph LR
    subgraph "Phase I: Scoping"
        P1_Purposes["Purposes<br/>Definition"]
        P1_UseCases["Use Cases<br/>Analysis"]
        P1_Users["User Groups<br/>Identification"]
        P1_Stakeholders["Stakeholder<br/>Mapping"]
    end
    
    subgraph "Phase II: Assessment"
        P2_Taxonomy["Harm Taxonomy<br/>Development"]
        P2_Scenarios["Temporal Scenarios<br/>(Initial/Wide/Maintenance)"]
        P2_Evaluation["Severity/Scale/Likelihood<br/>Evaluation"]
        P2_Impact["Disproportionate Impact<br/>Analysis"]
    end
    
    subgraph "Phase III: Mitigation"
        P3_Specifications["Specification<br/>Modifications"]
        P3_Documentation["Documentation<br/>Updates"]
        P3_Governance["Governance<br/>Recommendations"]
        P3_Monitoring["Continuous<br/>Monitoring"]
    end
    
    P1_Purposes --> P2_Taxonomy
    P1_UseCases --> P2_Scenarios
    P1_Users --> P2_Impact
    P1_Stakeholders --> P2_Impact
    
    P2_Taxonomy --> P3_Specifications
    P2_Scenarios --> P3_Documentation
    P2_Evaluation --> P3_Governance
    P2_Impact --> P3_Monitoring
```

### Harm Categories and Temporal Scenarios

The framework evaluates potential harms across three temporal scenarios:

| Scenario | Scope | Key Considerations |
|----------|-------|-------------------|
| **Initial Adoption** | Limited deployment by C2PA members | Industry influence, early adopter impact |
| **Wide Adoption** | Global scale deployment | Legislative impact, diverse user groups, exclusion risks |
| **Ongoing Maintenance** | Continuous operation | Threat landscape evolution, specification updates |

**Sources:** [build/site/specifications/1.0/security/Harms_Modelling.html:235-281](), [build/site/specifications/1.0/security/Harms_Modelling.html:405-421]()

## Validation Architecture

### Multi-Level Validation Process

```mermaid
graph TB
    subgraph "Validation Input"
        ManifestStore_V["C2PA Manifest Store"]
        Asset_V["Digital Asset"]
        TrustConfig["Trust Configuration"]
    end
    
    subgraph "Cryptographic Validation"
        SignatureValidation["Signature Validation<br/>(COSE/JOSE)"]
        CertificateChain["Certificate Chain<br/>Validation"]
        TimestampVerification["Timestamp<br/>Verification"]
        ContentBinding_V["Content Binding<br/>Validation"]
    end
    
    subgraph "Trust Validation"
        CAValidation["Certificate Authority<br/>Validation"]
        RevocationChecking["Revocation Status<br/>Checking"]
        TrustListVerification["Trust List<br/>Verification"]
        IdentityAssessment["Identity<br/>Assessment"]
    end
    
    subgraph "Validation Results"
        ValidResult["Valid<br/>(All checks pass)"]
        IncompleteResult["Incomplete<br/>(Unexplained changes)"]
        InvalidResult["Invalid<br/>(Tampering detected)"]
    end
    
    ManifestStore_V --> SignatureValidation
    Asset_V --> ContentBinding_V
    TrustConfig --> CAValidation
    
    SignatureValidation --> CertificateChain
    CertificateChain --> TimestampVerification
    TimestampVerification --> CAValidation
    
    CAValidation --> RevocationChecking
    RevocationChecking --> TrustListVerification
    TrustListVerification --> IdentityAssessment
    
    ContentBinding_V --> ValidResult
    IdentityAssessment --> ValidResult
    ContentBinding_V --> IncompleteResult
    IdentityAssessment --> IncompleteResult
    SignatureValidation --> InvalidResult
    CertificateChain --> InvalidResult
```

### Validation State Management

The validation process produces three distinct states that guide user experience and trust decisions:

| State | Meaning | UX Implications |
|-------|---------|-----------------|
| **Valid** | All cryptographic and trust validations pass | Display trust indicators, full provenance disclosure |
| **Incomplete** | Content modified without updating credentials | Caution indicators, partial trust signals |
| **Invalid** | Tampering or forgery detected | Warning indicators, distrust signals |

**Sources:** [build/site/specifications/1.0/security/Security_Considerations.html:489-493](), [build/site/specifications/1.0/ux/UX_Recommendations.html:398-408]()

## Privacy and Confidentiality Features

### Personal Information Protection

```mermaid
graph LR
    subgraph "Privacy Mechanisms"
        AnonymousSignature["Anonymous<br/>Signing"]
        PseudonymousIdentity["Pseudonymous<br/>Identity"]
        AssertionRedaction["Assertion<br/>Redaction"]
        EncryptedAssertions["Encrypted<br/>Assertions"]
    end
    
    subgraph "Implementation"
        W3CCredentials["W3C Verifiable<br/>Credentials"]
        CustomAssertions["Custom Assertion<br/>Formats"]
        RedactionProtocol["Redaction<br/>Protocol"]
        E2EEncryption["End-to-End<br/>Encryption"]
    end
    
    subgraph "Use Cases"
        JournalistProtection["Journalist<br/>Protection"]
        SourceConfidentiality["Source<br/>Confidentiality"]
        GDPR_Compliance["GDPR<br/>Compliance"]
        DataMinimization["Data<br/>Minimization"]
    end
    
    AnonymousSignature --> W3CCredentials
    PseudonymousIdentity --> CustomAssertions
    AssertionRedaction --> RedactionProtocol
    EncryptedAssertions --> E2EEncryption
    
    W3CCredentials --> JournalistProtection
    CustomAssertions --> SourceConfidentiality
    RedactionProtocol --> GDPR_Compliance
    E2EEncryption --> DataMinimization
```

**Sources:** [build/site/specifications/1.0/security/Security_Considerations.html:495-518](), [build/site/specifications/1.0/security/Harms_Modelling.html:516-517]()

## Implementation Security Guidelines

### Due Diligence Actions

The security framework mandates three levels of due diligence:

1. **Specification Development**: Integration of security considerations into core C2PA specifications
2. **Documentation**: Security guidance across implementation, UX, and explanatory materials  
3. **Ecosystem Actions**: Multilateral cooperation, compliance mechanisms, and continuous monitoring

### Continuous Security Assessment

```mermaid
graph TB
    subgraph "Assessment Inputs"
        ThreatLandscape["Evolving Threat<br/>Landscape"]
        ImplementationFeedback["Implementation<br/>Feedback"]
        PublicReview["Public Review<br/>Process"]
        CommunityInput["Community<br/>Input"]
    end
    
    subgraph "Assessment Process"
        ThreatModeling["Threat Model<br/>Updates"]
        HarmsReassessment["Harms<br/>Reassessment"]
        SecurityReview["Security<br/>Review"]
        RiskAnalysis["Risk<br/>Analysis"]
    end
    
    subgraph "Assessment Outputs"
        SpecificationUpdates["Specification<br/>Updates"]
        ImplementationGuidance["Implementation<br/>Guidance"]
        GovernanceRecommendations["Governance<br/>Recommendations"]
        EcosystemActions["Ecosystem<br/>Actions"]
    end
    
    ThreatLandscape --> ThreatModeling
    ImplementationFeedback --> SecurityReview
    PublicReview --> HarmsReassessment
    CommunityInput --> RiskAnalysis
    
    ThreatModeling --> SpecificationUpdates
    HarmsReassessment --> ImplementationGuidance
    SecurityReview --> GovernanceRecommendations
    RiskAnalysis --> EcosystemActions
```

**Sources:** [build/site/specifications/1.0/security/Harms_Modelling.html:438-489](), [build/site/specifications/1.0/security/Harms_Modelling.html:501-516]()

---

# Page: Implementation Guidance

# Implementation Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.0/explainer/Explainer.html](build/site/specifications/1.0/explainer/Explainer.html)
- [build/site/specifications/1.0/guidance/Guidance.html](build/site/specifications/1.0/guidance/Guidance.html)
- [build/site/specifications/1.1/ux/UX_Recommendations.html](build/site/specifications/1.1/ux/UX_Recommendations.html)
- [build/site/specifications/1.2/explainer/Explainer.html](build/site/specifications/1.2/explainer/Explainer.html)
- [build/site/specifications/1.2/guidance/Guidance.html](build/site/specifications/1.2/guidance/Guidance.html)

</details>



This document provides practical technical guidance for developers and organizations implementing C2PA (Coalition for Content Provenance and Authenticity) specifications. It covers architectural considerations, best practices, and common implementation patterns for building C2PA-enabled applications.

The guidance is non-normative and focuses on implementation decisions not fully specified in the core technical standard. For the normative C2PA technical specification, see [C2PA Technical Specifications](#3). For user experience design patterns, see [User Experience Recommendations](#5.2). For AI/ML-specific implementations, see [AI and Machine Learning Integration](#5.1).

## C2PA Architecture Overview

The C2PA system revolves around creating cryptographically signed manifests that establish tamper-evident provenance chains for digital assets.

### Core Components Interaction

```mermaid
graph TB
    subgraph "Digital Asset"
        ASSET["Digital Asset<br/>(Image, Video, Audio, Document)"]
        MANIFEST_STORE["Manifest Store<br/>(JUMBF Container)"]
    end
    
    subgraph "C2PA Manifest"
        CLAIM["Claim<br/>(Signed Container)"]
        ASSERTIONS["Assertions<br/>(Provenance Data)"]
        INGREDIENTS["Ingredients<br/>(Source Assets)"]
        HARD_BINDING["Hard Binding<br/>(Cryptographic Hash)"]
    end
    
    subgraph "Trust Infrastructure"
        SIGNING_KEY["Signing Credentials<br/>(X.509 Certificates)"]
        TIMESTAMP["Timestamp Authority<br/>(RFC 3161)"]
        CA["Certificate Authority<br/>(Trust Lists)"]
    end
    
    subgraph "External Storage"
        MANIFEST_REPO["Manifest Repository<br/>(External Store)"]
        SOFT_BINDING["Soft Bindings<br/>(Perceptual Hashes)"]
    end
    
    ASSET --> MANIFEST_STORE
    MANIFEST_STORE --> CLAIM
    CLAIM --> ASSERTIONS
    CLAIM --> INGREDIENTS
    CLAIM --> HARD_BINDING
    HARD_BINDING --> ASSET
    
    CLAIM --> SIGNING_KEY
    CLAIM --> TIMESTAMP
    SIGNING_KEY --> CA
    
    MANIFEST_STORE --> MANIFEST_REPO
    MANIFEST_REPO --> SOFT_BINDING
    SOFT_BINDING --> ASSET
```

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:298-453](), [build/site/specifications/1.2/guidance/Guidance.html:298-453]()

### Implementation Architecture Pattern

```mermaid
graph LR
    subgraph "Claim Generator"
        CREATE_MANIFEST["createManifest()"]
        ADD_ASSERTIONS["addAssertions()"]
        SIGN_CLAIM["signClaim()"]
        EMBED_STORE["embedManifestStore()"]
    end
    
    subgraph "Manifest Validator"
        EXTRACT_MANIFEST["extractManifest()"]
        VERIFY_SIGNATURE["verifySignature()"]
        VALIDATE_BINDINGS["validateBindings()"]
        CHECK_TRUST["checkTrustList()"]
    end
    
    subgraph "Content Binding Handler"
        COMPUTE_HASH["computeHash()"]
        BYTE_RANGE_BINDING["byteRangeBinding()"]
        ISO_BMFF_BINDING["isoBmffBinding()"]
        SOFT_BINDING["softBinding()"]
    end
    
    subgraph "Trust Manager"
        CERT_VALIDATION["validateCertificate()"]
        TIMESTAMP_CHECK["verifyTimestamp()"]
        REVOCATION_CHECK["checkRevocation()"]
        TRUST_LIST_LOOKUP["lookupTrustList()"]
    end
    
    CREATE_MANIFEST --> ADD_ASSERTIONS
    ADD_ASSERTIONS --> COMPUTE_HASH
    COMPUTE_HASH --> SIGN_CLAIM
    SIGN_CLAIM --> EMBED_STORE
    
    EXTRACT_MANIFEST --> VERIFY_SIGNATURE
    VERIFY_SIGNATURE --> VALIDATE_BINDINGS
    VALIDATE_BINDINGS --> CHECK_TRUST
    
    VERIFY_SIGNATURE --> CERT_VALIDATION
    CERT_VALIDATION --> TIMESTAMP_CHECK
    TIMESTAMP_CHECK --> REVOCATION_CHECK
    REVOCATION_CHECK --> TRUST_LIST_LOOKUP
```

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:354-453](), [build/site/specifications/1.2/guidance/Guidance.html:354-453]()

## Assertions and Claims Implementation

### Assertion Types and Labels

Assertions are labeled data structures representing statements about assets. Each assertion has a unique label defined either by the C2PA specification or external entities.

**Standard C2PA Assertion Labels:**
- `c2pa.actions` - Actions performed on the asset
- `c2pa.hash.data` - Hard binding assertions
- `stds.exif` - EXIF metadata
- `stds.schema-org.CreativeWork` - Creative work information
- `c2pa.thumbnail.claim.jpeg` - Thumbnail images

**Custom Assertion Labels:**
Custom assertions must use reverse domain notation (e.g., `com.company.custom-assertion`).

```mermaid
graph TD
    subgraph "Assertion Structure"
        LABEL["Assertion Label<br/>(URI identifier)"]
        DATA["Assertion Data<br/>(CBOR/JSON-LD)"]
        METADATA["Assertion Metadata<br/>(Optional)"]
    end
    
    subgraph "Standard Assertions"
        ACTIONS["c2pa.actions"]
        HASH_DATA["c2pa.hash.data"]
        EXIF["stds.exif"]
        CREATIVE_WORK["stds.schema-org.CreativeWork"]
        THUMBNAIL["c2pa.thumbnail.claim.jpeg"]
    end
    
    subgraph "Custom Assertions"
        CUSTOM_1["com.company.assertion"]
        ENCRYPTED["com.company.encrypted-data"]
    end
    
    LABEL --> ACTIONS
    LABEL --> HASH_DATA
    LABEL --> EXIF
    LABEL --> CREATIVE_WORK
    LABEL --> THUMBNAIL
    LABEL --> CUSTOM_1
    LABEL --> ENCRYPTED
    
    DATA --> LABEL
    METADATA --> LABEL
```

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:302-336](), [build/site/specifications/1.2/guidance/Guidance.html:302-336]()

### Encrypted Assertions

For privacy protection, assertions can be encrypted by creating new labels with encrypted payloads:

```mermaid
graph LR
    subgraph "Original Assertion"
        ORIG_LABEL["stds.exif"]
        ORIG_DATA["EXIF Data<br/>(plaintext)"]
    end
    
    subgraph "Encrypted Variant"
        ENC_LABEL["com.litware.encrypted-exif"]
        ENC_DATA["Encrypted Data<br/>(ciphertext)"]
        KEY_INFO["Key Information<br/>(metadata)"]
    end
    
    ORIG_LABEL --> ENC_LABEL
    ORIG_DATA --> ENC_DATA
    ENC_DATA --> KEY_INFO
```

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:310-335](), [build/site/specifications/1.2/guidance/Guidance.html:310-335]()

## Manifest Lifecycle Management

### Manifest Creation Frequency

Manifests should be created at significant lifecycle events to balance security with performance:

**Recommended Creation Points:**
- Initial asset creation/capture
- Export operations from editing tools
- Publishing workflows
- Rights transfers

**Avoid Creating Manifests For:**
- Every minor edit operation
- Temporary saves during editing
- Automated processing steps

### Standard vs Update Manifests

```mermaid
graph TD
    subgraph "Standard Manifest Workflow"
        ASSET_CHANGE["Asset Content Changed"]
        CREATE_STANDARD["Create Standard Manifest"]
        NEW_HARD_BINDING["Generate New Hard Binding"]
        SIGN_STANDARD["Sign with New Credentials"]
    end
    
    subgraph "Update Manifest Workflow"
        METADATA_CHANGE["Metadata/Assertions Changed"]
        CREATE_UPDATE["Create Update Manifest"]
        REFERENCE_ORIGINAL["Reference Original Manifest"]
        SIGN_UPDATE["Sign Update Only"]
    end
    
    ASSET_CHANGE --> CREATE_STANDARD
    CREATE_STANDARD --> NEW_HARD_BINDING
    NEW_HARD_BINDING --> SIGN_STANDARD
    
    METADATA_CHANGE --> CREATE_UPDATE
    CREATE_UPDATE --> REFERENCE_ORIGINAL
    REFERENCE_ORIGINAL --> SIGN_UPDATE
```

**Update Manifest Use Cases:**
- Adding new assertions without content changes
- Redacting sensitive information
- Correcting metadata errors

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:362-372](), [build/site/specifications/1.2/guidance/Guidance.html:362-372]()

### Manifest Repositories

External manifest storage provides flexibility for file formats that don't support embedding or workflow optimization:

```mermaid
graph TB
    subgraph "Embedded Storage"
        ASSET_EMBEDDED["Asset File"]
        MANIFEST_EMBEDDED["Embedded Manifest Store<br/>(JUMBF)"]
        ASSET_EMBEDDED --> MANIFEST_EMBEDDED
    end
    
    subgraph "External Storage"
        ASSET_EXTERNAL["Asset File"]
        LINK_HEADER["HTTP Link Header<br/>or URI Reference"]
        MANIFEST_REPO["Manifest Repository<br/>(Cloud Service)"]
        SOFT_BINDINGS["Soft Binding Index<br/>(Search/Recovery)"]
        
        ASSET_EXTERNAL --> LINK_HEADER
        LINK_HEADER --> MANIFEST_REPO
        MANIFEST_REPO --> SOFT_BINDINGS
    end
    
    subgraph "Hybrid Approach"
        ASSET_HYBRID["Asset File"]
        MANIFEST_LOCAL["Local Manifest Copy"]
        MANIFEST_REMOTE["Remote Manifest Copy"]
        
        ASSET_HYBRID --> MANIFEST_LOCAL
        MANIFEST_LOCAL --> MANIFEST_REMOTE
    end
```

**Best Practices for External Storage:**
- Same-origin hosting reduces CORS requirements
- Content creator control over redaction/removal
- Privacy considerations for public repositories

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:374-384](), [build/site/specifications/1.2/guidance/Guidance.html:374-384]()

## Content Binding Strategies

Content bindings cryptographically link manifests to assets. C2PA supports both hard bindings (required) and soft bindings (optional).

### Hard Binding Implementation

```mermaid
graph TD
    subgraph "Hard Binding Types"
        BYTE_RANGE["Byte Range Binding<br/>(Exclusion Lists)"]
        ISO_BMFF["ISO BMFF Binding<br/>(Box-Aware Hashing)"]
        CUSTOM["Custom Binding<br/>(Application-Specific)"]
    end
    
    subgraph "Hashing Process"
        SELECT_ALGORITHM["Select Hash Algorithm<br/>(Default: SHA-256)"]
        DEFINE_EXCLUSIONS["Define Exclusion Lists"]
        COMPUTE_HASH["Compute Hash Value"]
        EMBED_BINDING["Embed in Claim"]
    end
    
    subgraph "Validation Process"
        EXTRACT_BINDING["Extract Binding"]
        RECOMPUTE_HASH["Recompute Hash"]
        COMPARE_VALUES["Compare Values"]
        VALIDATE_RESULT["Validation Result"]
    end
    
    BYTE_RANGE --> SELECT_ALGORITHM
    ISO_BMFF --> SELECT_ALGORITHM
    CUSTOM --> SELECT_ALGORITHM
    
    SELECT_ALGORITHM --> DEFINE_EXCLUSIONS
    DEFINE_EXCLUSIONS --> COMPUTE_HASH
    COMPUTE_HASH --> EMBED_BINDING
    
    EXTRACT_BINDING --> RECOMPUTE_HASH
    RECOMPUTE_HASH --> COMPARE_VALUES
    COMPARE_VALUES --> VALIDATE_RESULT
```

**Hash Algorithm Recommendations:**
- **Default:** SHA-256 (recommended for most use cases)
- **High Security:** SHA-384 or SHA-512
- **Legacy Support:** SHA-1 (not recommended for new implementations)

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:458-508](), [build/site/specifications/1.2/guidance/Guidance.html:458-508]()

### Soft Binding for Manifest Recovery

Soft bindings enable manifest recovery when hard bindings fail due to content modifications:

```mermaid
graph LR
    subgraph "Soft Binding Types"
        PERCEPTUAL_HASH["Perceptual Hash<br/>(Content Fingerprint)"]
        WATERMARK["Digital Watermark<br/>(Embedded Identifier)"]
        METADATA_HASH["Metadata Hash<br/>(Content-Derived)"]
    end
    
    subgraph "Recovery Workflow"
        STRIPPED_ASSET["Asset with Stripped Manifest"]
        COMPUTE_SOFT["Compute Soft Binding"]
        QUERY_REPO["Query Manifest Repository"]
        MATCH_RESULTS["Return Matching Manifests"]
        HUMAN_VERIFY["Human Verification Required"]
    end
    
    subgraph "Repository Implementation"
        INGEST_MANIFEST["Ingest Manifest"]
        INDEX_SOFT_BINDINGS["Index Soft Bindings"]
        SEARCH_API["Search API"]
        PRIVACY_CONTROLS["Privacy Controls"]
    end
    
    PERCEPTUAL_HASH --> COMPUTE_SOFT
    WATERMARK --> COMPUTE_SOFT
    METADATA_HASH --> COMPUTE_SOFT
    
    STRIPPED_ASSET --> COMPUTE_SOFT
    COMPUTE_SOFT --> QUERY_REPO
    QUERY_REPO --> MATCH_RESULTS
    MATCH_RESULTS --> HUMAN_VERIFY
    
    INGEST_MANIFEST --> INDEX_SOFT_BINDINGS
    INDEX_SOFT_BINDINGS --> SEARCH_API
    SEARCH_API --> PRIVACY_CONTROLS
```

**Implementation Guidelines:**
1. Soft bindings must not replace hard bindings for claim validation
2. Always require human verification of soft binding matches
3. Compute soft bindings client-side to preserve privacy
4. Support multiple soft binding types for redundancy

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:511-618](), [build/site/specifications/1.2/guidance/Guidance.html:511-618]()

## Cryptographic Implementation

### Recommended Cryptographic Algorithms

```mermaid
graph TD
    subgraph "Hashing Algorithms"
        HASH_PREF["SHA2-256<br/>(Recommended)"]
        HASH_ALT["SHA2-384/512<br/>(High Security)"]
        HASH_LEGACY["SHA-1<br/>(Legacy Only)"]
    end
    
    subgraph "Key Generation"
        ECC_PREF["P-256 Elliptic Curve<br/>(Recommended)"]
        ECC_ALT["X25519 Curve<br/>(Alternative)"]
        RSA_ALT["RSA 2048-bit<br/>(Fallback)"]
    end
    
    subgraph "Signature Algorithms"
        SIG_ECC["ES256 (ECDSA + SHA-256)<br/>For P-256/P-384/P-521"]
        SIG_ED["EdDSA (Ed25519)<br/>For X25519"]
        SIG_RSA["PS256 (RSASSA-PSS)<br/>For RSA keys"]
    end
    
    ECC_PREF --> SIG_ECC
    ECC_ALT --> SIG_ED
    RSA_ALT --> SIG_RSA
```

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:625-642](), [build/site/specifications/1.2/guidance/Guidance.html:625-642]()

### Digital Signature Best Practices

**Timestamp and Revocation Handling:**
- Always attach RFC 3161 timestamps at signing time
- Include OCSP responses for certificate freshness
- Embed revocation information in COSE signatures
- Enable offline validation of signatures

**Key Protection Strategies:**
- Use hardware security modules (HSMs) for high-value keys
- Implement key rotation policies
- Separate signing keys from transport keys
- Apply principle of least privilege for key access

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:644-700](), [build/site/specifications/1.2/guidance/Guidance.html:644-700]()

## Validation Implementation Patterns

### Manifest Validation Workflow

```mermaid
graph TD
    subgraph "Validation Pipeline"
        EXTRACT["Extract Manifest Store"]
        PARSE["Parse Claim Structure"]
        VERIFY_SIG["Verify Digital Signature"]
        CHECK_CERT["Validate Certificate Chain"]
        VERIFY_BINDING["Verify Content Binding"]
        CHECK_TRUST["Check Trust Lists"]
        VALIDATE_INGREDIENTS["Validate Ingredient Manifests"]
        RETURN_STATUS["Return Validation Status"]
    end
    
    subgraph "Error Handling"
        INVALID_FORMAT["Invalid Format"]
        SIGNATURE_FAIL["Signature Verification Failed"]
        CERT_INVALID["Certificate Invalid/Expired"]
        BINDING_MISMATCH["Content Binding Mismatch"]
        TRUST_FAIL["Trust Validation Failed"]
        INGREDIENT_FAIL["Ingredient Validation Failed"]
    end
    
    EXTRACT --> PARSE
    PARSE --> VERIFY_SIG
    VERIFY_SIG --> CHECK_CERT
    CHECK_CERT --> VERIFY_BINDING
    VERIFY_BINDING --> CHECK_TRUST
    CHECK_TRUST --> VALIDATE_INGREDIENTS
    VALIDATE_INGREDIENTS --> RETURN_STATUS
    
    PARSE --> INVALID_FORMAT
    VERIFY_SIG --> SIGNATURE_FAIL
    CHECK_CERT --> CERT_INVALID
    VERIFY_BINDING --> BINDING_MISMATCH
    CHECK_TRUST --> TRUST_FAIL
    VALIDATE_INGREDIENTS --> INGREDIENT_FAIL
```

**Validation Status Types:**
- **Valid:** All checks passed
- **Valid with Warnings:** Minor issues (e.g., certificate near expiry)
- **Invalid:** Critical failures (signature, binding, or trust issues)
- **Incomplete:** Missing data or broken provenance chain

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:700-750](), [build/site/specifications/1.2/guidance/Guidance.html:700-750]()

### Security Validation Practices

**Input Sanitization:**
- Validate all assertion data against schemas
- Implement size limits for assertion payloads
- Sanitize user-provided metadata
- Prevent XXE and injection attacks on XML/JSON data

**Resource Protection:**
- Implement timeouts for external service calls
- Limit memory usage during manifest processing
- Rate limit validation requests
- Cache validation results appropriately

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:700-733](), [build/site/specifications/1.2/guidance/Guidance.html:700-733]()

## Integration Scenarios

### Social Media Platform Integration

C2PA implementation for social media platforms must handle metadata stripping and content transformations:

```mermaid
graph LR
    subgraph "Upload Process"
        ORIGINAL["Original Asset<br/>with C2PA Manifest"]
        PLATFORM_INGEST["Platform Ingestion"]
        CONTENT_TRANSFORM["Content Transformation<br/>(Resize, Transcode)"]
        STRIPPED_ASSET["Transformed Asset<br/>(Manifest Stripped)"]
    end
    
    subgraph "Manifest Preservation"
        EXTRACT_MANIFEST["Extract Original Manifest"]
        STORE_EXTERNAL["Store in External Repository"]
        ADD_SOFT_BINDING["Add Soft Binding"]
        LINK_ASSET["Link to Transformed Asset"]
    end
    
    subgraph "Consumer Experience"
        VIEW_CONTENT["User Views Content"]
        DETECT_TRANSFORMATION["Detect Missing Manifest"]
        QUERY_REPOSITORY["Query External Repository"]
        RECOVER_PROVENANCE["Recover Provenance"]
        DISPLAY_CREDENTIALS["Display Content Credentials"]
    end
    
    ORIGINAL --> PLATFORM_INGEST
    PLATFORM_INGEST --> CONTENT_TRANSFORM
    CONTENT_TRANSFORM --> STRIPPED_ASSET
    
    PLATFORM_INGEST --> EXTRACT_MANIFEST
    EXTRACT_MANIFEST --> STORE_EXTERNAL
    STORE_EXTERNAL --> ADD_SOFT_BINDING
    ADD_SOFT_BINDING --> LINK_ASSET
    
    VIEW_CONTENT --> DETECT_TRANSFORMATION
    DETECT_TRANSFORMATION --> QUERY_REPOSITORY
    QUERY_REPOSITORY --> RECOVER_PROVENANCE
    RECOVER_PROVENANCE --> DISPLAY_CREDENTIALS
```

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:750-800](), [build/site/specifications/1.2/guidance/Guidance.html:750-800]()

### Content Management System Integration

For CMS implementations, C2PA provides enhanced content tracking and attribution:

**Implementation Considerations:**
- Integrate manifest validation into upload workflows
- Provide content creator controls for assertion inclusion
- Support batch processing for legacy content
- Implement search and filtering based on provenance data

### Video Streaming and Playback

Video content requires special handling due to temporal nature and file size considerations:

**Playback Verification Strategies:**
- Validate manifests before stream initialization
- Display provenance information in player UI
- Handle multi-resolution streaming with consistent provenance
- Support time-based assertion display during playback

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:750-850](), [build/site/specifications/1.2/guidance/Guidance.html:750-850]()

## Privacy and GDPR Compliance

### Data Minimization Strategies

C2PA implementations must balance transparency with privacy protection:

**Assertion Control:**
- Provide granular controls for assertion inclusion
- Support anonymous/pseudonymous content creation
- Implement assertion redaction workflows
- Enable selective disclosure based on audience

**Personal Data Handling:**
- Identify personal data within assertions (EXIF GPS, creator names)
- Implement consent mechanisms for personal data inclusion
- Support right to erasure through manifest updates
- Provide data portability for provenance records

### Cross-Border Considerations

For international deployments, consider jurisdiction-specific requirements:

**Technical Implementation:**
- Support region-specific trust lists
- Implement jurisdiction-aware assertion filtering
- Provide localized privacy controls
- Support data residency requirements for manifest repositories

**Sources:** [build/site/specifications/1.0/guidance/Guidance.html:800-850](), [build/site/specifications/1.2/guidance/Guidance.html:800-850]()

---

# Page: AI and Machine Learning Integration

# AI and Machine Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.1/index.html](build/site/specifications/1.1/index.html)
- [build/site/specifications/1.2/index.html](build/site/specifications/1.2/index.html)
- [build/site/specifications/1.2/specs/C2PA_Specification.html](build/site/specifications/1.2/specs/C2PA_Specification.html)
- [build/site/specifications/1.3/ai-ml/ai_ml.html](build/site/specifications/1.3/ai-ml/ai_ml.html)
- [build/site/specifications/1.3/explainer/Explainer.html](build/site/specifications/1.3/explainer/Explainer.html)
- [build/site/specifications/1.3/guidance/Guidance.html](build/site/specifications/1.3/guidance/Guidance.html)
- [build/site/specifications/1.3/index.html](build/site/specifications/1.3/index.html)
- [build/site/specifications/1.3/specs/C2PA_Specification.html](build/site/specifications/1.3/specs/C2PA_Specification.html)
- [build/site/specifications/1.4/ai-ml/ai_ml.html](build/site/specifications/1.4/ai-ml/ai_ml.html)
- [build/site/specifications/1.4/guidance/Guidance.html](build/site/specifications/1.4/guidance/Guidance.html)
- [build/site/specifications/1.4/index.html](build/site/specifications/1.4/index.html)
- [build/site/specifications/2.0/ux/UX_Recommendations.html](build/site/specifications/2.0/ux/UX_Recommendations.html)

</details>



This document provides specific guidance for implementing C2PA Content Credentials within AI/ML workflows, including model provenance, training data integrity, and generated content marking. It covers technical patterns for protecting against poisoning attacks and establishing trust chains from training data through model deployment to output generation.

For broader implementation guidance beyond AI/ML contexts, see [Implementation Guidance](#5). For user experience considerations when displaying AI-generated content credentials, see [User Experience Recommendations](#5.2).

## Overview

C2PA Content Credentials can be applied to AI/ML systems to establish provenance and detect tampering across three critical components: training data, software/models, and generated outputs. This integration addresses the growing security concerns around AI systems while providing transparency about content generation processes.

The framework protects against three primary attack vectors:
- **Data poisoning attacks** - malicious modification of training or inference data
- **Software poisoning attacks** - tampering with ML frameworks, libraries, or model files  
- **Model poisoning attacks** - direct modification of trained model parameters or architecture

**AI/ML Content Credentials Flow**
```mermaid
graph TB
    subgraph "Training Phase"
        TrainingData["Training Dataset<br/>Asset Type: c2pa.types.dataset"]
        Software["ML Software/Libraries<br/>SBOM Protection"]
        Model["Trained Model<br/>Asset Type: c2pa.types.model"]
    end
    
    subgraph "Inference Phase"  
        InputData["Input Data<br/>Content Credential"]
        ModelDeploy["Deployed Model<br/>Content Credential"]
        Output["Generated Output<br/>Asset Type: trainedAlgorithmicMedia"]
    end
    
    TrainingData --> Model
    Software --> Model
    InputData --> Output
    ModelDeploy --> Output
    
    Model --> ModelDeploy
```

Sources: [build/site/specifications/1.3/ai-ml/ai_ml.html:232-441](), [build/site/specifications/1.4/ai-ml/ai_ml.html:250-441]()

## Data Poisoning Protection

Training datasets and inference inputs can be protected using Content Credentials that cryptographically bind hash values to detect unauthorized modifications. For large datasets split across multiple files, a top-level Content Credential includes individual files as ingredients.

**Dataset Protection Architecture**
```mermaid
graph TB
    subgraph "Single File Dataset"
        Dataset1["dataset.zip<br/>c2pa.types.dataset"]
        Credential1["Content Credential<br/>data_hash assertion"]
        Dataset1 --> Credential1
    end
    
    subgraph "Multi-File Dataset"  
        TopLevel["Top-level Credential<br/>ingredients assertion"]
        File1["image1.jpg<br/>embedded manifest"]
        File2["image2.jpg<br/>embedded manifest"] 
        File3["labels.json<br/>sidecar manifest"]
        
        File1 --> TopLevel
        File2 --> TopLevel
        File3 --> TopLevel
    end
    
    subgraph "Streaming Data"
        Stream["Data Stream<br/>chunked validation"]
        SidecarManifest["Sidecar Manifest<br/>asset_reference assertion"]
        Stream --> SidecarManifest
    end
```

For media files like images and videos, manifests can be embedded directly. Text and binary datasets require external sidecar files containing the Content Credential, linked via `asset_reference` assertions providing URIs to the dataset files.

Sources: [build/site/specifications/1.3/ai-ml/ai_ml.html:243-257](), [build/site/specifications/1.4/ai-ml/ai_ml.html:261-276]()

## Software Supply Chain Protection

ML software components are protected using Software Bill of Materials (SBOM) standards like SPDX, enhanced with C2PA signatures to prevent tampering of dependency information.

```mermaid
graph LR
    subgraph "ML Software Stack"
        Framework["ML Framework<br/>tensorflow.whl"]
        Libraries["Dependencies<br/>numpy, scipy"]
        Custom["Custom Code<br/>training.py"]
    end
    
    subgraph "SBOM Protection"
        SPDX["SPDX File<br/>software_bom.spdx"]
        C2PASign["C2PA Signature<br/>prevents SPDX tampering"]
        FileHash["FileChecksum<br/>integrity verification"]
    end
    
    Framework --> SPDX
    Libraries --> SPDX
    Custom --> SPDX
    SPDX --> C2PASign
    SPDX --> FileHash
```

This addresses regulatory requirements like the US Cybersecurity Executive Order mandating SBOMs for federal software procurement, while improving upon unsigned SPDX v2.3 files that can be modified by attackers.

Sources: [build/site/specifications/1.3/ai-ml/ai_ml.html:260-271](), [build/site/specifications/1.4/ai-ml/ai_ml.html:278-291]()

## AI/ML Model Content Credentials

Model Content Credentials provide provenance information enabling consumers to assess trustworthiness based on model type, training data, and creation environment. The credential structure supports multiple levels of detail depending on risk requirements.

**Model Credential Structure**
```mermaid
graph TB
    subgraph "Basic Model Info"
        AssetType["asset_type assertion<br/>c2pa.types.model.openvino"]
        AssetRef["asset_reference assertion<br/>hashed-ext-uri-map"]
    end
    
    subgraph "Model Files"
        Topology["Topology File<br/>model.xml<br/>c2pa.types.model.openvino.topology"]
        Parameters["Parameters File<br/>model.bin<br/>c2pa.types.model.openvino.parameter"]
    end
    
    subgraph "Training Data"
        TrainingSet["Training Dataset<br/>ingredients assertion<br/>c2pa.types.dataset.openvino"]
    end
    
    subgraph "Usage Rights"
        DataMining["data_mining assertion<br/>allowed|constrained|notAllowed"]
    end
    
    AssetType --> Topology
    AssetType --> Parameters  
    AssetRef --> TrainingSet
    AssetRef --> DataMining
```

### Asset Type Assertions

Model types are identified using structured `asset_type` assertions that specify the ML framework and version:

```json
{
  "types": [
    {
      "type": "c2pa.types.model.openvino", 
      "version": "2.11.0"
    }
  ]
}
```

### Model Component Ingredients

Complex models with multiple files use ingredient assertions to reference each component:

```json
{
  "dc:title": "brain-tumor-segmentation-0001",
  "dc:format": "application/octet-stream", 
  "relationship": "componentOf",
  "data": {
    "url": "https://storage.openvinotoolkit.org/repositories/open_model_zoo/public/2022.1/brain-tumor-segmentation-0001/brain-tumor-segmentation-0001-0000.bin",
    "alg": "sha256",
    "hash": "b64'Auxjtmax46cC2N3Y9aFmBO9Jfay8LEwJWzBUtZ0sUM8gA='",
    "data_types": ["c2pa.types.model.openvino.topology"]
  }
}
```

Sources: [build/site/specifications/1.3/ai-ml/ai_ml.html:300-407](), [build/site/specifications/1.4/ai-ml/ai_ml.html:318-425]()

## AI/ML Output Content Credentials  

Generated content requires Content Credentials that identify the digital source type and provide links to the generating model's provenance information.

**Output Content Credential Flow**
```mermaid
graph TB
    subgraph "Input Processing"
        Prompt["User Prompt<br/>generative input"]
        InputData["Input Assets<br/>with credentials"]
    end
    
    subgraph "Generation Process"
        Model["AI Model<br/>model credential reference"]
        Environment["Runtime Environment<br/>security attestation"]
        Timestamp["Generation Timestamp<br/>rfc3161 timestamping"]
    end
    
    subgraph "Output Credential"
        SourceType["digital_source_type<br/>trainedAlgorithmicMedia"]
        ModelRef["Model Reference<br/>ingredient assertion"]
        PromptData["Prompt Assertion<br/>generation input"]
        DataMiningRights["data_mining assertion<br/>usage rights"]
    end
    
    Prompt --> SourceType
    InputData --> ModelRef
    Model --> ModelRef
    Environment --> SourceType
    Timestamp --> SourceType
    
    SourceType --> PromptData
    ModelRef --> DataMiningRights
```

For non-media outputs, the designation `c2pa.trainedAlgorithmicData` is used instead of `trainedAlgorithmicMedia`. Additional metadata can include explainability information, runtime environment details, and usage rights assertions.

Sources: [build/site/specifications/1.3/ai-ml/ai_ml.html:432-441](), [build/site/specifications/1.4/ai-ml/ai_ml.html:450-459]()

## Training Data Provenance

Training datasets can be included as ingredients in model Content Credentials, establishing a complete provenance chain from raw data through trained model to generated outputs.

```mermaid
graph TB
    subgraph "Data Collection"
        RawData["Raw Dataset<br/>original sources"]
        DataProcessing["Data Processing<br/>cleaning, augmentation"]
        ProcessedData["Processed Dataset<br/>training ready"]
    end
    
    subgraph "Training Provenance"
        TrainingConfig["Training Configuration<br/>hyperparameters, environment"]
        TrainingProcess["Training Process<br/>framework, hardware"]
        ModelArtifact["Trained Model<br/>final weights"]
    end
    
    subgraph "Provenance Chain"
        DataCredential["Dataset Credential<br/>c2pa.types.dataset"]
        ModelCredential["Model Credential<br/>includes training data"]
        OutputCredential["Output Credential<br/>references model"]
    end
    
    RawData --> ProcessedData
    DataProcessing --> ProcessedData
    ProcessedData --> DataCredential
    
    TrainingConfig --> ModelCredential
    TrainingProcess --> ModelCredential  
    ModelArtifact --> ModelCredential
    DataCredential --> ModelCredential
    
    ModelCredential --> OutputCredential
```

This enables consumers to trace generated content back to its training data sources, supporting transparency requirements and rights management for datasets.

Sources: [build/site/specifications/1.3/ai-ml/ai_ml.html:387-407](), [build/site/specifications/1.4/ai-ml/ai_ml.html:405-425]()

## Attestation Integration

Hardware attestation can be integrated with AI/ML Content Credentials to provide additional trust signals about the model creation and inference environment.

**Attestation Architecture**  
```mermaid
graph TB
    subgraph "Trusted Hardware"
        TPM["TPM/HSM<br/>hardware root of trust"]
        SecureEnclave["Secure Enclave<br/>isolated execution"]
        Attestation["attestation assertion<br/>hardware verification"]
    end
    
    subgraph "ML Environment"
        TrainingEnv["Training Environment<br/>attested hardware"]
        ModelStorage["Model Storage<br/>secure key management"]
        InferenceEnv["Inference Environment<br/>runtime attestation"] 
    end
    
    subgraph "Content Credentials"
        ModelCred["Model Credential<br/>includes attestation"]
        OutputCred["Output Credential<br/>runtime attestation"]
    end
    
    TPM --> Attestation
    SecureEnclave --> Attestation
    
    TrainingEnv --> ModelCred
    ModelStorage --> ModelCred
    Attestation --> ModelCred
    
    InferenceEnv --> OutputCred
    Attestation --> OutputCred
```

For detailed attestation specifications, see [Hardware Attestations](#6.2).

Sources: [build/site/specifications/1.4/ai-ml/ai_ml.html:443-449]()

## Compressed Dataset Handling

Large datasets are often compressed for storage efficiency. Content Credentials can establish provenance chains from compressed archives to extracted training data using ingredient relationships.

The manifest of the final uncompressed dataset includes the compressed source as an ingredient. For lossless compression algorithms, this ensures the uncompressed files derive from trusted compressed assets.

Sources: [build/site/specifications/1.3/ai-ml/ai_ml.html:293-299](), [build/site/specifications/1.4/ai-ml/ai_ml.html:311-317]()

## Implementation Patterns

### External Manifest Storage

Since binary ML datasets cannot embed JUMBF containers, Content Credentials are stored in separate sidecar files linked via `asset_reference` assertions containing URIs and hash bindings.

### Soft Binding Integration  

For models and datasets stored in external repositories, soft binding mechanisms can recover Content Credentials even when files are distributed separately from their manifests.

### Validation Workflows

AI/ML Content Credential validation follows the standard C2PA validation process with additional checks for:
- Model file integrity against asset references
- Training data ingredient validation
- Software component SBOM verification
- Attestation claim validation

For comprehensive validation procedures, see [Validation](#7) in the core implementation guidance.

Sources: [build/site/specifications/1.3/ai-ml/ai_ml.html:254-257](), [build/site/specifications/1.4/ai-ml/ai_ml.html:272-276]()

---

# Page: User Experience Recommendations

# User Experience Recommendations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.0/security/Harms_Modelling.html](build/site/specifications/1.0/security/Harms_Modelling.html)
- [build/site/specifications/1.0/security/Security_Considerations.html](build/site/specifications/1.0/security/Security_Considerations.html)
- [build/site/specifications/1.0/ux/UX_Recommendations.html](build/site/specifications/1.0/ux/UX_Recommendations.html)
- [build/site/specifications/1.1/ux/UX_Recommendations.html](build/site/specifications/1.1/ux/UX_Recommendations.html)
- [build/site/specifications/1.2/explainer/Explainer.html](build/site/specifications/1.2/explainer/Explainer.html)
- [build/site/specifications/1.2/guidance/Guidance.html](build/site/specifications/1.2/guidance/Guidance.html)

</details>



This document provides technical guidance for implementing user interfaces that display C2PA provenance data to end users. It covers the standardized disclosure levels, validation state handling, creator experience workflows, and interface language specifications that enable consistent presentation of content credentials across different applications and platforms.

For technical implementation details of the underlying C2PA data structures, see [Core Architecture and Concepts](#3.1). For security considerations that affect UX design decisions, see [Security and Trust Framework](#4).

## UX Disclosure Levels Architecture

The C2PA UX framework defines four progressive disclosure levels that map directly to different aspects of the C2PA manifest data structure. Each level provides increasingly detailed access to provenance information while maintaining usability.

### Level Mapping to C2PA Components

```mermaid
graph TB
    subgraph "UX Disclosure Levels"
        L1["L1 - Content Credentials Indicator"]
        L2["L2 - Provenance Summary"]
        L3["L3 - Detailed Manifest View"]
        L4["L4 - Forensic Analysis"]
    end
    
    subgraph "C2PA Technical Components"
        MS["C2PA Manifest Store"]
        CM["C2PA Manifest"]
        CL["Claim + Signature"]
        AS["Assertion Store"]
        CB["Content Bindings"]
        VC["Validation Results"]
    end
    
    L1 --> VC
    L1 --> CB
    L2 --> CM
    L2 --> AS
    L3 --> MS
    L3 --> CL
    L4 --> MS
    L4 --> CL
    L4 --> CB
```

Sources: [build/site/specifications/1.0/ux/UX_Recommendations.html:340-387]()

### L1 Indicator Technical Implementation

L1 indicators provide the entry point for C2PA-enabled content discovery. The technical implementation maps validation states to specific UI presentations:

| Validation State | Technical Condition | UI Presentation |
|------------------|-------------------|-----------------|
| Valid | All signatures verify, content binding intact | Standard icon/badge |
| Incomplete | Content modified without manifest update | Warning state |
| Invalid | Signature verification failed or tampered data | Error state |

The L1 validation logic connects directly to the C2PA validation algorithm output, requiring implementations to handle the validation status enumeration defined in the core specification.

Sources: [build/site/specifications/1.0/ux/UX_Recommendations.html:399-427](), [build/site/specifications/1.0/security/Security_Considerations.html:489-493]()

### L2 Provenance Summary Data Flow

L2 displays synthesize information from multiple C2PA manifest components to present contextual provenance summaries:

```mermaid
graph LR
    subgraph "C2PA Data Sources"
        AM["Active Manifest"]
        IM["Ingredient Manifests"]
        AS["Assertion Store"]
        SIG["Claim Signatures"]
    end
    
    subgraph "L2 Processing"
        MVP["Minimum Viable Provenance"]
        DvB["Depth vs Breadth Logic"]
        CS["Combinatory Summaries"]
    end
    
    subgraph "L2 UI Components"
        SE["Signing Entity Display"]
        TH["Thumbnail Grid"]
        AL["Actions List"]
        VS["Validation Status"]
    end
    
    AM --> MVP
    IM --> DvB
    AS --> CS
    SIG --> SE
    
    MVP --> SE
    DvB --> TH
    CS --> AL
    AM --> VS
```

Sources: [build/site/specifications/1.0/ux/UX_Recommendations.html:468-538]()

## Validation State Handling

The UX framework defines specific presentation patterns for different C2PA validation outcomes, mapping technical validation results to user-comprehensible states.

### Validation State Technical Mapping

```mermaid
graph TD
    subgraph "Validation Algorithm Output"
        VR["ValidationResult"]
        VS["ValidationStatus"]
        VE["ValidationErrors[]"]
    end
    
    subgraph "UX State Determination"
        SH["StateHandler"]
        IC["IncompleteCheck"]
        IV["InvalidCheck"]
        TR["TrustCheck"]
    end
    
    subgraph "UI Presentation"
        VP["Valid Presentation"]
        IP["Incomplete Presentation"]
        INV["Invalid Presentation"]
        UN["Untrusted Presentation"]
    end
    
    VR --> SH
    VS --> IC
    VE --> IV
    
    SH --> VP
    IC --> IP
    IV --> INV
    TR --> UN
```

### Error State Classifications

The implementation must handle specific validation error types and map them to appropriate UI states:

- **Incomplete State**: Content hash mismatch indicating post-signing modifications
- **Invalid State**: Cryptographic signature verification failure
- **Untrusted State**: Valid signature from untrusted certificate authority
- **Expired State**: Valid signature from expired certificate

Sources: [build/site/specifications/1.0/ux/UX_Recommendations.html:540-586](), [build/site/specifications/1.0/security/Security_Considerations.html:603-692]()

## Creator Experience Technical Workflows

The creator experience maps user actions to specific C2PA manifest generation and management operations.

### Manifest Creation Workflow

```mermaid
sequenceDiagram
    participant U as "User Interface"
    participant CM as "Creator Module"
    participant MG as "Manifest Generator"
    participant AS as "Assertion Store"
    participant CS as "Claim Signer"
    
    U->>CM: Configure Assertions
    CM->>AS: Add Identity Assertions
    CM->>AS: Add Action Assertions
    CM->>AS: Add Creative Work Assertions
    U->>CM: Set Signing Credentials
    CM->>MG: Generate Manifest
    MG->>CS: Sign Claim
    CS->>MG: Return Signed Claim
    MG->>U: Manifest Preview
    U->>CM: Confirm Export
    CM->>MG: Embed in Asset
```

### Assertion Configuration Interface

Creator interfaces must provide controls for managing different assertion types based on the C2PA standard assertion labels:

| Assertion Category | Standard Labels | Creator Control |
|-------------------|----------------|-----------------|
| Identity | `stds.schema-org.Person`, `stds.schema-org.Organization` | Toggleable, editable |
| Actions | `c2pa.actions.v1` | Granularity settings |
| Creative Work | `stds.schema-org.CreativeWork` | Field-level control |
| Metadata | `stds.exif`, `stds.iptc` | Include/exclude toggle |

Sources: [build/site/specifications/1.0/ux/UX_Recommendations.html:701-786](), [build/site/specifications/1.2/guidance/Guidance.html:302-336]()

## Interface Language Standards

The UX specification defines standardized terminology to ensure consistent user comprehension across implementations.

### Core Terminology Mapping

```mermaid
graph LR
    subgraph "Technical Terms"
        CC["C2PA Manifest"]
        AS["Assertion Store"]
        CL["Claim"]
        CB["Content Binding"]
        VS["Validation Status"]
    end
    
    subgraph "User-Facing Terms"
        CD["Content Credentials"]
        PI["Provenance Information"]
        SG["Signature"]
        AU["Authenticity"]
        TR["Trust Status"]
    end
    
    CC --> CD
    AS --> PI
    CL --> SG
    CB --> AU
    VS --> TR
```

### L1 Interface Language Standards

| Technical Concept | User-Facing Term | Usage Context |
|------------------|------------------|---------------|
| `C2PA Manifest Store` | "Content credentials" | L1 indicator labels |
| `Validation failure` | "Invalid" | Error state description |
| `Content binding mismatch` | "Incomplete" | Warning state description |
| `Certificate verification` | "Trust verification" | Security status display |

### L2/L3 Language Specifications

For detailed provenance displays, specific terminology ensures technical accuracy while maintaining accessibility:

- **Signing Entity**: Display certificate subject name rather than technical certificate details
- **Claim Generator**: Present as "Created with [application name]" rather than technical generator strings
- **Action Assertions**: Use human-readable action descriptions derived from `c2pa.actions.v1` data
- **Ingredient References**: Present as "Based on" or "Includes" rather than technical ingredient terminology

Sources: [build/site/specifications/1.0/ux/UX_Recommendations.html:411-461](), [build/site/specifications/1.1/ux/UX_Recommendations.html:751-840]()

## Implementation Architecture Patterns

### Component Integration Model

```mermaid
graph TB
    subgraph "Application Layer"
        UI["UI Components"]
        UXC["UX Controller"]
        VH["Validation Handler"]
    end
    
    subgraph "C2PA Integration Layer"
        VP["Validation Processor"]
        MP["Manifest Parser"]
        DM["Display Mapper"]
    end
    
    subgraph "C2PA Core"
        MS["Manifest Store"]
        VA["Validation Algorithm"]
        AS["Assertion Store"]
    end
    
    UI --> UXC
    UXC --> VH
    VH --> VP
    VP --> VA
    UXC --> MP
    MP --> MS
    MP --> AS
    UXC --> DM
```

### Validation State Processing

Implementations must process validation results and map them to appropriate UI states:

1. **Primary Validation**: Execute C2PA validation algorithm on manifest store
2. **Trust Evaluation**: Check signing certificate against configured trust lists
3. **State Classification**: Map validation results to UX state categories
4. **UI Rendering**: Apply appropriate visual indicators and user messaging

The validation processing connects directly to the core C2PA validation mechanisms while abstracting technical details for user presentation.

Sources: [build/site/specifications/1.0/ux/UX_Recommendations.html:275-337](), [build/site/specifications/1.0/security/Security_Considerations.html:522-601]()

## Media Format Considerations

Different media types require specialized UX approaches while maintaining consistent C2PA provenance presentation:

### Video-Specific Implementation

For video assets, L1 indicators require integration with video player controls and timeline scrubbing. The technical implementation must handle:

- **Player Integration**: Overlay positioning that doesn't interfere with video controls
- **Timeline Mapping**: If temporal assertions exist, correlate with video timestamps
- **Performance**: Minimal impact on video playback performance

### Thumbnail Generation

L2 and L3 displays require thumbnail generation from C2PA manifest thumbnail assertions (`c2pa.thumbnail.claim.jpeg`, `c2pa.thumbnail.ingredient.jpeg`). Implementations should:

1. Extract thumbnail from appropriate assertion
2. Validate thumbnail integrity if content binding exists
3. Provide fallback thumbnail generation if assertion missing
4. Handle different aspect ratios and media types consistently

Sources: [build/site/specifications/1.0/ux/UX_Recommendations.html:230-252](), [build/site/specifications/1.1/ux/UX_Recommendations.html:799-840]()

---

# Page: Advanced Features and APIs

# Advanced Features and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.4/attestations/attestation.html](build/site/specifications/1.4/attestations/attestation.html)
- [build/site/specifications/1.4/decoupled/Decoupled.html](build/site/specifications/1.4/decoupled/Decoupled.html)
- [build/site/specifications/1.4/specs/C2PA_Specification.html](build/site/specifications/1.4/specs/C2PA_Specification.html)
- [build/site/specifications/1.4/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/1.4/specs/_attachments/C2PA_Specification.pdf)
- [build/site/specifications/2.2/explainer/Explainer.html](build/site/specifications/2.2/explainer/Explainer.html)
- [build/site/specifications/2.2/guidance/Guidance.html](build/site/specifications/2.2/guidance/Guidance.html)
- [build/site/specifications/2.2/softbinding/Decoupled.html](build/site/specifications/2.2/softbinding/Decoupled.html)

</details>



This document covers advanced C2PA features that extend beyond basic content credentials functionality. These features enable sophisticated workflows including manifest recovery, external storage systems, and hardware-based trust mechanisms.

For basic C2PA concepts and standard implementation patterns, see [Core Architecture and Concepts](#3.1). For security considerations related to these advanced features, see [Security and Trust Framework](#4).

## Overview of Advanced Features

C2PA's advanced feature set addresses complex deployment scenarios where standard embedded manifests may be insufficient or impractical. These features fall into three primary categories:

| Feature Category | Purpose | Primary Use Cases |
|-----------------|---------|-------------------|
| **Soft Binding Systems** | Manifest recovery when C2PA metadata is stripped | Social media distribution, legacy tool chains |
| **External Storage** | Decoupled manifest storage and retrieval | Content management systems, bandwidth optimization |
| **Hardware Attestation** | Enhanced trust through hardware-backed signatures | Secure capture devices, AI/ML model verification |

### Advanced Feature Architecture

```mermaid
graph TB
    subgraph "Standard C2PA"
        Asset["Digital Asset"]
        EmbeddedManifest["Embedded C2PA Manifest"]
        Asset --> EmbeddedManifest
    end
    
    subgraph "Soft Binding Recovery"
        Watermark["Watermark/Fingerprint"]
        SoftBindingAPI["Soft Binding Resolution API"]
        AlgorithmList["Soft Binding Algorithm List"]
        
        Asset --> Watermark
        Watermark --> SoftBindingAPI
        SoftBindingAPI --> AlgorithmList
    end
    
    subgraph "External Storage"
        ManifestRepo["Manifest Repository"]
        ExternalRef["External Reference"]
        LinkHeader["HTTP Link Header"]
        
        Asset --> ExternalRef
        ExternalRef --> LinkHeader
        LinkHeader --> ManifestRepo
    end
    
    subgraph "Hardware Attestation"
        HardwareRoT["Hardware Root of Trust"]
        ImplicitAttest["Implicit Attestation Keys"]
        ExplicitAttest["Explicit Attestation Evidence"]
        
        HardwareRoT --> ImplicitAttest
        HardwareRoT --> ExplicitAttest
    end
    
    SoftBindingAPI --> ManifestRepo
    ImplicitAttest --> EmbeddedManifest
    ExplicitAttest --> EmbeddedManifest
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:255-272](), [build/site/specifications/1.4/attestations/attestation.html:300-316]()

## Soft Binding Resolution API

The Soft Binding Resolution API enables recovery of C2PA manifests when they become decoupled from their associated assets. This system uses embedded watermarks or content fingerprints to locate manifests in external repositories.

### Core Components

The soft binding system consists of two primary components working in conjunction:

```mermaid
graph LR
    subgraph "Algorithm Registry"
        SBAList["softbinding-algorithm-list"]
        WatermarkAlg["Watermark Algorithms"]
        FingerprintAlg["Fingerprint Algorithms"]
        
        SBAList --> WatermarkAlg
        SBAList --> FingerprintAlg
    end
    
    subgraph "Resolution Service"
        SBRAPI["Soft Binding Resolution API"]
        QueryByBinding["/matches/byBinding"]
        QueryByAsset["/matches/byAsset"]
        QueryByManifest["/matches/byManifest"]
        
        SBRAPI --> QueryByBinding
        SBRAPI --> QueryByAsset
        SBRAPI --> QueryByManifest
    end
    
    WatermarkAlg --> QueryByBinding
    FingerprintAlg --> QueryByBinding
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:418-425](), [build/site/specifications/2.2/softbinding/Decoupled.html:427-433]()

### API Specification

The Soft Binding Resolution API follows OpenAPI 3.0.3 specification with the following key endpoints:

| Endpoint | Method | Purpose | Parameters |
|----------|--------|---------|------------|
| `/matches/byBinding` | GET/POST | Find manifests by soft binding value | `value`, `alg` |
| `/matches/byAsset` | POST | Find manifests by asset upload | Asset file, `alg` |
| `/matches/byManifest` | GET | Find manifests by manifest ID | `manifestId` |

#### Query by Binding Example

```mermaid
sequenceDiagram
    participant Client
    participant SBR_API as "Soft Binding Resolution API"
    participant ManifestRepo as "Manifest Repository"
    
    Client->>SBR_API: GET /matches/byBinding?value=<base64>&alg=<algorithm>
    SBR_API->>ManifestRepo: Query manifest store
    ManifestRepo-->>SBR_API: Matching manifest IDs
    SBR_API-->>Client: JSON response with manifest references
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:454-477]()

### Recovery Workflows

#### Watermark-Based Recovery

Watermark-based recovery embeds imperceptible identifiers in digital content that survive content transformations:

```mermaid
graph TD
    StrippedAsset["Asset with Stripped Manifest"]
    WatermarkDetect["Watermark Detection"]
    WatermarkValue["Extract Watermark Value"]
    APIQuery["Query Soft Binding API"]
    ManifestRecover["Recovered Manifest"]
    
    StrippedAsset --> WatermarkDetect
    WatermarkDetect --> WatermarkValue
    WatermarkValue --> APIQuery
    APIQuery --> ManifestRecover
    
    Note1["UC1: Social Media Distribution"]
    Note2["UC6: AI-Generated Content Marking"]
    
    StrippedAsset -.-> Note1
    StrippedAsset -.-> Note2
```

#### Fingerprint-Based Recovery

Fingerprint-based recovery uses content-derived identifiers that are computed from the asset itself:

```mermaid
graph TD
    QueryAsset["Query Asset"]
    FingerprintCalc["Calculate Fingerprint"]
    FingerprintValue["Fingerprint Value"]
    APIQuery["Query Soft Binding API"]
    ManifestMatch["Matched Manifest"]
    
    QueryAsset --> FingerprintCalc
    FingerprintCalc --> FingerprintValue
    FingerprintValue --> APIQuery
    APIQuery --> ManifestMatch
    
    CrossCheck["Cross-check with Asset"]
    ManifestMatch --> CrossCheck
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:342-370](), [build/site/specifications/2.2/softbinding/Decoupled.html:361-370]()

### Use Case Scenarios

The specification defines six primary use cases for soft binding recovery:

| Use Case | Scenario | Technical Approach |
|----------|----------|-------------------|
| **UC1** | Metadata stripping by platforms | Watermark persistence through social media |
| **UC2** | Malicious manifest substitution | Golden source comparison via watermark |
| **UC3** | Complete manifest replacement | Watermark substitution detection |
| **UC4** | Federated manifest lookup | Distributed resolution services |
| **UC5** | Non-C2PA toolchain bridging | Internal workflow continuity |
| **UC6** | AI content identification | Regulatory compliance marking |

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:274-337]()

## External Storage Systems

External storage systems allow C2PA manifests to be stored separately from their associated assets, enabling more flexible deployment architectures and improved performance characteristics.

### Manifest Repository Architecture

```mermaid
graph TB
    subgraph "Asset Distribution"
        WebAsset["Web-delivered Asset"]
        LinkHeader["Link: <manifest-url>; rel=C2PA-Manifest"]
        ExternalRef["External Reference"]
        
        WebAsset --> LinkHeader
        WebAsset --> ExternalRef
    end
    
    subgraph "Repository Services"
        ManifestStore["Manifest Repository"]
        CloudStorage["Cloud Storage Service"]
        CORS["CORS Configuration"]
        
        ManifestStore --> CloudStorage
        ManifestStore --> CORS
    end
    
    subgraph "Retrieval Flow"
        Consumer["Manifest Consumer"]
        HTTPGet["HTTP GET Request"]
        ManifestData["C2PA Manifest Store"]
        
        Consumer --> HTTPGet
        HTTPGet --> ManifestData
    end
    
    LinkHeader --> HTTPGet
    ExternalRef --> HTTPGet
    CloudStorage --> ManifestData
```

### Repository Implementation Patterns

#### Same-Origin Deployment

For optimal performance and simplified CORS handling, manifest repositories should be deployed at the same origin as asset distribution:

```mermaid
graph LR
    subgraph "example.com"
        AssetEndpoint["/assets/image.jpg"]
        ManifestEndpoint["/manifests/abc123.c2pa"]
        
        AssetEndpoint -.->|"Link header"| ManifestEndpoint
    end
    
    Client["Client Application"]
    Client --> AssetEndpoint
    Client --> ManifestEndpoint
```

#### Cross-Origin Deployment

When cross-origin deployment is necessary, proper CORS configuration is required:

| CORS Header | Required Value | Purpose |
|-------------|----------------|---------|
| `Access-Control-Allow-Origin` | `*` or specific domains | Enable cross-origin requests |
| `Access-Control-Allow-Methods` | `GET, HEAD, OPTIONS` | Permitted HTTP methods |
| `Access-Control-Allow-Headers` | `Content-Type, Authorization` | Custom headers support |

Sources: [build/site/specifications/2.2/guidance/Guidance.html:408-417]()

### Manifest Externalization

Existing embedded manifests can be externalized through the following process:

```mermaid
graph TD
    EmbeddedAsset["Asset with Embedded Manifest"]
    ExtractManifest["Extract C2PA Manifest Store"]
    StoreExternal["Store in Repository"]
    UpdateAsset["Update Asset with External Reference"]
    ExternalizedAsset["Asset with External Reference"]
    
    EmbeddedAsset --> ExtractManifest
    ExtractManifest --> StoreExternal
    ExtractManifest --> UpdateAsset
    UpdateAsset --> ExternalizedAsset
    
    SizeOptim["Size Optimization"]
    SearchIndex["Searchable Metadata"]
    
    StoreExternal -.-> SizeOptim
    StoreExternal -.-> SearchIndex
```

Sources: [build/site/specifications/2.2/guidance/Guidance.html:420-422]()

## Hardware Attestation

Hardware attestation extends the C2PA trust model to provide cryptographic evidence about the devices and software involved in content creation and processing.

### Attestation Architecture Overview

```mermaid
graph TB
    subgraph "Hardware Layer"
        RootOfTrust["Hardware Root of Trust"]
        TPM["TPM 2.0"]
        SGX["Intel SGX"]
        AndroidKey["Android Key Attestation"]
        
        RootOfTrust --> TPM
        RootOfTrust --> SGX  
        RootOfTrust --> AndroidKey
    end
    
    subgraph "Attestation Types"
        ImplicitAttest["Implicit Attestation"]
        ExplicitAttest["Explicit Attestation"]
        
        IAKey["IA-Key Certificates"]
        Quote["Hardware Quote"]
        
        ImplicitAttest --> IAKey
        ExplicitAttest --> Quote
    end
    
    subgraph "C2PA Integration"
        ClaimSig["Claim Signature"]
        AttestAssertion["Attestation Assertion"]
        
        IAKey --> ClaimSig
        Quote --> AttestAssertion
    end
    
    TPM --> ImplicitAttest
    SGX --> ExplicitAttest
    AndroidKey --> ImplicitAttest
```

Sources: [build/site/specifications/1.4/attestations/attestation.html:427-434]()

### Implicit Attestation

Implicit attestation uses cryptographic keys that are only accessible to trusted hardware and software. The presence of a valid signature using these keys implicitly attests to the trustworthiness of the signing environment.

#### Key Provisioning Timeline

```mermaid
gantt
    title Implicit Attestation Key Lifecycle
    dateFormat X
    axisFormat %s
    
    section Manufacturing
    Hardware Root Provisioning: 0, 1
    
    section Deployment  
    Key Generation Request: 2, 3
    Attestation Evidence: 3, 4
    IA-Key Certificate Issuance: 4, 5
    
    section Operation
    Content Signing: 6, 7
    Claim Generation: 7, 8
    
    section Validation
    Certificate Verification: 9, 10
    Trust Decision: 10, 11
```

#### IA-Key Certificate Structure

IA-Key certificates contain both standard X.509 fields and attestation-specific extensions:

| Certificate Field | Purpose | Source |
|-------------------|---------|--------|
| Subject | Device/Application Identity | Certificate Authority |
| Subject Public Key | Signing Key for C2PA Claims | Hardware-generated |
| Attestation Extension | Hardware/Software Measurements | Root of Trust |
| Trust Anchor | CA Certificate Chain | Trust List |

Sources: [build/site/specifications/1.4/attestations/attestation.html:240-245]()

### Explicit Attestation

Explicit attestation provides detailed evidence about the platform state at the time of content processing, embedded directly within C2PA manifests.

#### Attestation Evidence Structure

```mermaid
graph TD
    subgraph "Evidence Generation"
        UserData["C2PA Claim Hash"]
        PlatformMeas["Platform Measurements"]
        AttestProvider["Attestation Provider"]
        
        UserData --> AttestProvider
        PlatformMeas --> AttestProvider
    end
    
    subgraph "Evidence Format"
        Quote["Hardware Quote"]
        EAT["Entity Attestation Token"]
        RATS["RATS Evidence"]
        
        AttestProvider --> Quote
        AttestProvider --> EAT
        AttestProvider --> RATS
    end
    
    subgraph "C2PA Integration"
        AttestAssertion["Attestation Assertion"]
        Manifest["C2PA Manifest"]
        
        Quote --> AttestAssertion
        EAT --> AttestAssertion
        RATS --> AttestAssertion
        AttestAssertion --> Manifest
    end
```

#### Multi-Step Processing with Attestation

For workflows involving multiple processing steps, attestation can be preserved through data hash assertions:

```mermaid
sequenceDiagram
    participant Step1 as "Processing Step 1"
    participant Step2 as "Processing Step 2"
    participant Attester as "Attestation Provider"
    
    Step1->>Attester: Generate quote for asset hash
    Attester-->>Step1: Explicit attestation evidence
    Step1->>Step1: Create manifest with attestation
    
    Step1->>Step2: Transfer asset + manifest
    Step2->>Step2: Extract data hash assertion
    Step2->>Attester: Generate quote for data hash
    Attester-->>Step2: New attestation evidence
    Step2->>Step2: Create updated manifest
```

Sources: [build/site/specifications/1.4/attestations/attestation.html:266-268]()

### Supported Attestation Technologies

#### TPM 2.0 Integration

TPM 2.0 provides both implicit and explicit attestation capabilities:

```mermaid
graph LR
    subgraph "TPM Operations"
        PCR["Platform Configuration Registers"]
        EK["Endorsement Key"]
        AK["Attestation Key"]
        Quote["TPM Quote"]
        
        PCR --> Quote
        AK --> Quote
        EK -.-> AK
    end
    
    subgraph "C2PA Usage"
        ClaimHash["C2PA Claim Hash"]
        QuoteData["Quote with Claim Hash"]
        AttestAssertion["Attestation Assertion"]
        
        ClaimHash --> QuoteData
        Quote --> QuoteData
        QuoteData --> AttestAssertion
    end
```

#### Intel SGX Integration

SGX enclaves provide isolated execution environments with attestation capabilities:

| SGX Component | C2PA Usage | Trust Benefit |
|---------------|------------|---------------|
| **Enclave Identity** | Application verification | Software integrity |
| **Measurement** | Code/data attestation | Execution environment |
| **Quote Generation** | Evidence creation | Remote verification |
| **Sealing** | Key protection | Persistent security |

Sources: [build/site/specifications/1.4/attestations/attestation.html:271-277]()

### Trust Broker Integration

Trust brokers simplify attestation verification by providing standardized interfaces to complex attestation ecosystems:

```mermaid
graph TB
    subgraph "Attestation Ecosystem"
        TPMEvidence["TPM Evidence"]
        SGXEvidence["SGX Evidence"]
        AndroidEvidence["Android Evidence"]
    end
    
    subgraph "Trust Broker Service"
        RATSVerifier["RATS Verifier"]
        PolicyEngine["Policy Engine"]
        TrustAnchor["Trust Anchors"]
        
        RATSVerifier --> PolicyEngine
        PolicyEngine --> TrustAnchor
    end
    
    subgraph "C2PA Validator"
        ManifestConsumer["Manifest Consumer"]
        AttestVerdict["Attestation Verdict"]
        TrustDecision["Trust Decision"]
        
        AttestVerdict --> TrustDecision
        ManifestConsumer --> TrustDecision
    end
    
    TPMEvidence --> RATSVerifier
    SGXEvidence --> RATSVerifier
    AndroidEvidence --> RATSVerifier
    
    RATSVerifier --> AttestVerdict
```

Sources: [build/site/specifications/1.4/attestations/attestation.html:227-228](), [build/site/specifications/1.4/attestations/attestation.html:404-407]()

---

# Page: Soft Binding and External Storage

# Soft Binding and External Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/2.2/explainer/Explainer.html](build/site/specifications/2.2/explainer/Explainer.html)
- [build/site/specifications/2.2/guidance/Guidance.html](build/site/specifications/2.2/guidance/Guidance.html)
- [build/site/specifications/2.2/softbinding/Decoupled.html](build/site/specifications/2.2/softbinding/Decoupled.html)

</details>



## Purpose and Scope

This document covers the C2PA soft binding resolution system and external manifest storage mechanisms that enable recovery of C2PA manifests when they become decoupled from their associated digital assets. This includes the soft binding resolution API, manifest repositories, watermarking and fingerprinting algorithms, and federated lookup systems using distributed ledger technology.

For information about content bindings in general (including hard bindings), see [4](#4). For security considerations related to soft bindings, see [4](#4).

## Overview

Soft binding provides a mechanism for recovering C2PA manifests when metadata containing the manifest has been stripped or when manifests are stored externally from assets. The system uses two primary approaches: invisible watermarks embedded in digital content and content fingerprints computed from the digital content.

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:257-261]()

## Core Components

### Soft Binding Algorithm List

The soft binding algorithm list is an authoritative registry of C2PA-supported soft binding algorithms maintained at the C2PA organization. This list enables interoperability by providing standardized identifiers for watermarking and fingerprinting technologies.

```mermaid
graph TB
    SBAL["Soft Binding Algorithm List<br/>(GitHub Repository)"]
    WatermarkAlgs["Watermark Algorithms<br/>foo.bar.watermark.1"]
    FingerprintAlgs["Fingerprint Algorithms<br/>foo.bar.fingerprint.1"]
    SoftBindingAssertion["c2pa.soft_binding assertion<br/>alg field"]
    
    SBAL --> WatermarkAlgs
    SBAL --> FingerprintAlgs
    WatermarkAlgs --> SoftBindingAssertion
    FingerprintAlgs --> SoftBindingAssertion
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:420-425]()

### Soft Binding Resolution API

The soft binding resolution API provides a standardized RESTful interface for querying manifest repositories using soft binding values. The API specification is defined using OpenAPI 3.0.3.

#### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/matches/byBinding` | GET/POST | Query manifests by soft binding value |
| `/matches/byContent` | POST | Query manifests by uploading digital asset |
| `/manifests/{manifestId}` | GET | Retrieve manifest by identifier |
| `/services/supportedAlgorithms` | GET | List supported algorithms |

```mermaid
graph LR
    Client["Manifest Consumer"]
    API["Soft Binding Resolution API<br/>c2pa.example.org/v1"]
    Repository["Manifest Repository"]
    
    Client --> API
    API --> Repository
    
    subgraph "API Operations"
        ByBinding["/matches/byBinding<br/>queryByBinding"]
        ByContent["/matches/byContent<br/>uploadFile"]
        GetManifest["/manifests/{id}<br/>getManifestById"]
        SupportedAlgs["/services/supportedAlgorithms<br/>getSupportedBindings"]
    end
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:430-433](), [build/site/specifications/2.2/softbinding/Decoupled.html:454-785]()

## Use Cases and Workflows

### Recovery from Metadata Stripping

When C2PA metadata is stripped during distribution (common on social media platforms), soft bindings enable manifest recovery:

```mermaid
sequenceDiagram
    participant Alice as "Content Creator<br/>(Alice)"
    participant Repository as "Manifest Repository"
    participant Platform as "Social Media Platform"
    participant Bob as "Content Consumer<br/>(Bob)"
    
    Alice->>Alice: "Add watermark to photo"
    Alice->>Repository: "Store manifest with soft binding"
    Alice->>Platform: "Publish photo"
    Platform->>Platform: "Strip C2PA metadata"
    Bob->>Platform: "View photo (no manifest)"
    Bob->>Bob: "Detect watermark"
    Bob->>Repository: "Query by soft binding"
    Repository->>Bob: "Return manifest"
    Bob->>Bob: "Verify and view provenance"
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:279-288]()

### Manifest Substitution Detection

Soft bindings help detect when manifests have been maliciously replaced:

```mermaid
graph TB
    OriginalAsset["Original Asset<br/>with watermark + manifest"]
    MaliciousAsset["Modified Asset<br/>watermark + fake manifest"]
    Repository["Manifest Repository<br/>stores original manifest"]
    Consumer["Manifest Consumer"]
    
    OriginalAsset --> Repository
    MaliciousAsset --> Consumer
    Consumer --> Repository
    Repository --> Consumer
    
    Consumer --> Comparison["Compare manifests:<br/>- Original from repository<br/>- Fake from asset<br/>- Make trust decision"]
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:291-298]()

## Technical Implementation

### Watermarking Workflow

The watermarking approach embeds unique identifiers in digital content:

```mermaid
flowchart TD
    Asset["Digital Asset"]
    WatermarkEmbedding["Watermark Embedding<br/>c2pa.watermarked action"]
    ManifestCreation["Manifest Creation<br/>c2pa.soft_binding assertion"]
    Repository["Manifest Repository"]
    
    Asset --> WatermarkEmbedding
    WatermarkEmbedding --> ManifestCreation
    ManifestCreation --> Repository
    
    subgraph "Soft Binding Assertion Fields"
        AlgField["alg: algorithm identifier"]
        ValueField["value: base64 watermark data"]
        HashField["hash: content fingerprint"]
    end
    
    ManifestCreation --> AlgField
    ManifestCreation --> ValueField
    ManifestCreation --> HashField
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:587-593](), [build/site/specifications/2.2/guidance/Guidance.html:684-690]()

### Fingerprinting Workflow

Content fingerprinting provides fallback discovery when watermarks are unavailable:

```mermaid
flowchart TD
    QueryAsset["Query Asset<br/>(no watermark)"]
    FingerprintComputation["Compute Fingerprint<br/>perceptual hash"]
    APIQuery["API Query<br/>/matches/byContent"]
    Repository["Manifest Repository"]
    Results["Fingerprint Matches<br/>similarity scores"]
    ManualReview["Manual Review<br/>visual verification"]
    
    QueryAsset --> FingerprintComputation
    FingerprintComputation --> APIQuery
    APIQuery --> Repository
    Repository --> Results
    Results --> ManualReview
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:608-611]()

## Data Structures

### Soft Binding Query Schema

```json
{
  "alg": "foo.bar.watermark.1",
  "value": "base64-encoded-soft-binding-value"
}
```

### Query Result Schema

```json
{
  "matches": [
    {
      "manifestId": "unique-manifest-identifier",
      "endpoint": "optional-api-endpoint",
      "similarityScore": 85
    }
  ]
}
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:838-884]()

## Federated Lookup System

### Decentralized Key-Value Store

The federated lookup system uses distributed ledger technology to create a decentralized mapping from soft binding values to manifest repository endpoints:

```mermaid
graph TB
    DLT["Distributed Ledger<br/>Key-Value Store"]
    SmartContract["Smart Contract<br/>querySmartContract"]
    EventLog["Event Log<br/>DLT state"]
    
    subgraph "Resolution Methods"
        Method1["smartContract<br/>byBindingFunctionName"]
        Method2["eventLog<br/>event parsing"]
    end
    
    DLT --> SmartContract
    DLT --> EventLog
    SmartContract --> Method1
    EventLog --> Method2
    
    subgraph "Access via SBAL"
        SBAL["Soft Binding Algorithm List"]
        SoftBindingResolutionApis["softBindingResolutionApis field"]
        ContractAddresses["Smart Contract addresses"]
    end
    
    SBAL --> SoftBindingResolutionApis
    SoftBindingResolutionApis --> ContractAddresses
    ContractAddresses --> SmartContract
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:1277-1328]()

### Federated Query Process

```mermaid
sequenceDiagram
    participant Consumer as "Manifest Consumer"
    participant KVStore as "Decentralized K-V Store"
    participant Repository as "Manifest Repository"
    
    Consumer->>Consumer: "Compute soft binding from asset"
    Consumer->>KVStore: "Query K-V store with soft binding"
    KVStore->>Consumer: "Return repository endpoint URI"
    Consumer->>Repository: "Query /matches/byBinding"
    Repository->>Consumer: "Return manifest identifier"
    Consumer->>Repository: "Query /manifests/{id}"
    Repository->>Consumer: "Return C2PA Manifest Store"
    Consumer->>Consumer: "Validate and process manifest"
```

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:1284-1303]()

## Security and Privacy Considerations

### Implementation Guidelines

1. **Soft bindings must not substitute for hard bindings** in manifest content binding
2. **Matches require verification** through human-in-the-loop or automated fingerprint checking
3. **Client-side computation** of soft bindings to preserve privacy and bandwidth
4. **Opt-in querying** to inform users of manifest repository access

### Trust Model

Trust in the soft binding system derives from:
- **Algorithm standardization** through the C2PA Soft Binding Algorithm List
- **Repository integrity** potentially backed by distributed ledger technology  
- **Manifest cryptographic signatures** using standard X.509 credentials
- **User consent** for external manifest queries

Sources: [build/site/specifications/2.2/guidance/Guidance.html:693-711]()

## OpenAPI Specification Details

The complete API specification includes:

- **Authentication**: OAuth2 with `fetch:manifests` scope
- **Content types**: Support for `image/*`, `audio/*`, `video/*`, `application/*`, `model/*`, `text/*`
- **Error handling**: Standard HTTP status codes (400, 404, 414, 415, 500)
- **Response format**: JSON with `application/c2pa` for manifest data

Sources: [build/site/specifications/2.2/softbinding/Decoupled.html:516-900]()

---

# Page: Hardware Attestations

# Hardware Attestations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.4/attestations/attestation.html](build/site/specifications/1.4/attestations/attestation.html)
- [build/site/specifications/1.4/decoupled/Decoupled.html](build/site/specifications/1.4/decoupled/Decoupled.html)
- [build/site/specifications/1.4/specs/C2PA_Specification.html](build/site/specifications/1.4/specs/C2PA_Specification.html)
- [build/site/specifications/1.4/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/1.4/specs/_attachments/C2PA_Specification.pdf)

</details>



## Purpose and Scope

This document covers hardware-based attestation mechanisms within the C2PA framework, which extend the traditional trust model to enable verification of the software and hardware environment where content credentials are created. Hardware attestations provide cryptographic proof about the identity, integrity, and security characteristics of devices and applications involved in digital asset creation and processing.

For information about the broader C2PA trust model and digital signatures, see [Core Architecture and Concepts](#3.1). For implementation guidance on content credentials, see [Implementation Guidance](#5).

## Overview

Hardware attestation is a platform security feature that allows software to prove its identity and the security characteristics of the device or platform on which it is running. In the C2PA context, attestations supplement or replace person/organization-based trust signals with device and application-based trust signals.

```mermaid
graph TB
    subgraph "Traditional C2PA Trust"
        PersonOrg["Person/Organization"] --> ClaimSigner["Claim Signer"]
        ClaimSigner --> Signature["Digital Signature"]
    end
    
    subgraph "Hardware Attestation Enhanced"
        Device["Hardware Device"] --> AttestationProvider["Attestation Provider"]
        App["Trusted Application"] --> AttestationProvider
        AttestationProvider --> AttestationEvidence["Attestation Evidence"]
        AttestationEvidence --> EnhancedSignature["Attested Signature"]
    end
    
    EnhancedSignature --> C2PAManifest["C2PA Manifest"]
    Signature --> C2PAManifest
```

**Trust Enhancement Through Hardware Attestations**

Sources: [build/site/specifications/1.4/attestations/attestation.html:300-316]()

## Attestation Architecture

The C2PA attestation framework supports two distinct approaches for incorporating hardware-based trust signals:

### Implicit Attestation

Implicit attestation uses signing keys (`IA-keys`) that can only be accessed by authorized applications running on authorized devices. The presence of a well-formed signature using such a key implies that the authorized application created the signature.

```mermaid
graph LR
    subgraph "Key Provisioning"
        PlatformKey["Platform Key"] --> ProvisioningProtocol["Provisioning Protocol"]
        TrustedService["Trusted Service"] --> ProvisioningProtocol
        ProvisioningProtocol --> IAKey["IA-Key Certificate"]
    end
    
    subgraph "Claim Signing"
        ClaimGenerator["Claim Generator"] --> IAKey
        IAKey --> ClaimSignature["Claim Signature"]
        ClaimSignature --> C2PAManifest["C2PA Manifest"]
    end
    
    subgraph "Validation"
        Validator["C2PA Validator"] --> IAKey
        IAKey --> TrustRoots["Trust Roots"]
    end
```

**Implicit Attestation Key Lifecycle**

### Explicit Attestation

Explicit attestation uses specialized attestation keys that create signatures over both user-supplied data and platform measurements. These signatures, called "quotes," contain evidence about the security state of the platform and application.

```mermaid
graph TB
    subgraph "Attestation Generation"
        UserData["User Data (Claim Hash)"] --> AttestationEngine["Attestation Engine"]
        PlatformMeasurements["Platform Measurements"] --> AttestationEngine
        AttestationEngine --> Quote["Quote/Attestation Evidence"]
    end
    
    subgraph "Trust Broker Processing"
        Quote --> TrustBroker["Trust Broker/RATS Verifier"]
        TrustBroker --> AttestationVerdict["Attestation Verdict"]
    end
    
    subgraph "C2PA Integration"
        AttestationVerdict --> AttestationAssertion["Attestation Assertion"]
        AttestationAssertion --> C2PAManifest["C2PA Manifest"]
    end
```

**Explicit Attestation Flow**

Sources: [build/site/specifications/1.4/attestations/attestation.html:692-732]()

## Supported Attestation Technologies

### Hardware Platforms

| Technology | Type | Description | Key Features |
|------------|------|-------------|--------------|
| **TPM 2.0** | Hardware/Firmware | Trusted Platform Module | Platform Configuration Registers (PCRs), Quote operations |
| **Intel SGX** | Hardware Enclave | Software Guard Extensions | Code measurement, Enclave reporting |
| **ARM PSA** | Hardware | Platform Security Architecture | Security claims, Attestation tokens |
| **Android Key Attestation** | Platform Service | Android hardware-backed keys | Device identity, Security level verification |

### Trust Broker Services

```mermaid
graph LR
    subgraph "Local Attestation Providers"
        TPM["TPM 2.0"] --> AttestationEvidence["Attestation Evidence"]
        SGX["Intel SGX"] --> AttestationEvidence
        AndroidKeystore["Android Keystore"] --> AttestationEvidence
    end
    
    subgraph "Trust Brokers"
        AttestationEvidence --> RATSVerifier["RATS Verifier"]
        AttestationEvidence --> PlayIntegrity["Google Play Integrity"]
        AttestationEvidence --> CustomVerifier["Custom Verifier"]
    end
    
    subgraph "Attestation Results"
        RATSVerifier --> AttestationVerdict["Attestation Verdict"]
        PlayIntegrity --> AttestationVerdict
        CustomVerifier --> AttestationVerdict
    end
```

**Trust Broker Architecture**

Sources: [build/site/specifications/1.4/attestations/attestation.html:509-521]()

## Implementation Patterns

### Claim Generation with Implicit Attestation

For implicit attestation, the `IA-key` is used directly as the claim signing key:

```mermaid
sequenceDiagram
    participant App as "Claim Generator"
    participant IA as "IA-Key"
    participant Store as "Sealed Storage"
    participant Manifest as "C2PA Manifest"
    
    App->>Store: Retrieve IA-Key
    Store->>App: IA Private Key
    App->>IA: Sign Claim
    IA->>App: Claim Signature
    App->>Manifest: Embed Signature + Certificate
```

**Implicit Attestation Claim Generation**

### Claim Generation with Explicit Attestation

For explicit attestation, the attestation evidence is embedded as an assertion:

```mermaid
sequenceDiagram
    participant App as "Claim Generator"
    participant Platform as "Attestation Platform"
    participant Broker as "Trust Broker"
    participant Manifest as "C2PA Manifest"
    
    App->>Platform: Request Quote(Claim Hash)
    Platform->>App: Attestation Evidence
    App->>Broker: Submit Evidence
    Broker->>App: Attestation Verdict
    App->>Manifest: Embed as Attestation Assertion
```

**Explicit Attestation Claim Generation**

Sources: [build/site/specifications/1.4/attestations/attestation.html:720-732]()

## Security Considerations

### Key Protection Mechanisms

Hardware attestation relies on secure key management through platform-specific protection mechanisms:

- **Sealing**: Keys are cryptographically bound to specific applications and platform states
- **Hardware Security Modules**: Keys stored in tamper-resistant hardware
- **Secure Enclaves**: Isolated execution environments for key operations

### Binding Attestation to Claims

To prevent independent replacement of attestations and claim signatures, the specification requires:

1. **Attestation-first ordering**: Attestation over partial claim, then claim signature over complete claim
2. **Key binding**: Attestation optionally includes the public key of the subsequent claim signer

```mermaid
graph LR
    PartialClaim["Partial C2PA Claim"] --> AttestationSignature["Attestation Signature"]
    AttestationSignature --> CompleteClaim["Complete C2PA Claim"]
    CompleteClaim --> ClaimSignature["Claim Signature"]
    ClaimSignature --> ValidatedManifest["Tamper-Evident Manifest"]
```

**Cryptographic Binding Between Attestation and Claim**

Sources: [build/site/specifications/1.4/attestations/attestation.html:720-732]()

## Use Case Scenarios

### Trusted Camera Application

A camera application on Android can use hardware attestation to prove:
- The specific application that captured the image
- The image was obtained directly from the camera sensor
- The device operating system is up-to-date and secure
- The device model and security characteristics

### AI/ML Model Execution

Machine learning models running in secure environments can use attestation to demonstrate:
- The specific model version and training data provenance
- Execution within a verified secure enclave
- Isolation from potentially compromised host systems
- Integrity of the inference process

Sources: [build/site/specifications/1.4/attestations/attestation.html:531-578]()

## Trust Root Infrastructure

Hardware attestation requires specialized trust roots beyond traditional X.509 PKI:

| Attestation Type | Trust Root | Validation Process |
|------------------|------------|-------------------|
| **TPM-based** | TPM manufacturer certificates | PCR validation, Quote verification |
| **SGX-based** | Intel Attestation Service | Enclave measurement verification |
| **Android** | Google Play certificate chain | Hardware attestation verification |
| **RATS** | RATS Verifier certificates | Evidence appraisal and verdict validation |

The trust roots must be maintained separately from general-purpose certificate authorities to ensure proper attestation validation.

Sources: [build/site/specifications/1.4/attestations/attestation.html:258-268](), [build/site/specifications/1.4/attestations/attestation.html:509-521]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf)
- [build/site/specifications/1.3/specs/_images/Example_Manifest.png](build/site/specifications/1.3/specs/_images/Example_Manifest.png)
- [build/site/specifications/1.3/specs/_images/Example_Manifest.svg](build/site/specifications/1.3/specs/_images/Example_Manifest.svg)
- [build/site/specifications/1.3/specs/_images/ManifestStore.png](build/site/specifications/1.3/specs/_images/ManifestStore.png)
- [build/site/specifications/1.3/specs/_images/ManifestStore_Credential.png](build/site/specifications/1.3/specs/_images/ManifestStore_Credential.png)
- [build/site/specifications/1.3/specs/_images/ManifestStore_DataBoxes.png](build/site/specifications/1.3/specs/_images/ManifestStore_DataBoxes.png)
- [build/site/specifications/1.3/specs/_images/ManifestStore_DataBoxes.svg](build/site/specifications/1.3/specs/_images/ManifestStore_DataBoxes.svg)
- [build/site/specifications/1.3/specs/_images/ManifestStore_Ingredient.png](build/site/specifications/1.3/specs/_images/ManifestStore_Ingredient.png)
- [build/site/specifications/1.3/specs/_images/Photo_Manifest.png](build/site/specifications/1.3/specs/_images/Photo_Manifest.png)
- [build/site/specifications/2.1/specs/_images/Claim_Validation.png](build/site/specifications/2.1/specs/_images/Claim_Validation.png)
- [build/site/specifications/2.1/specs/_images/Claim_Validation.svg](build/site/specifications/2.1/specs/_images/Claim_Validation.svg)
- [build/site/specifications/2.1/specs/_images/Multiple_Claims.png](build/site/specifications/2.1/specs/_images/Multiple_Claims.png)
- [build/site/specifications/2.1/specs/_images/Multiple_Claims.svg](build/site/specifications/2.1/specs/_images/Multiple_Claims.svg)
- [build/site/specifications/2.1/specs/_images/Single_Claim.png](build/site/specifications/2.1/specs/_images/Single_Claim.png)
- [build/site/specifications/2.1/specs/_images/Single_Claim.svg](build/site/specifications/2.1/specs/_images/Single_Claim.svg)
- [build/site/specifications/2.1/specs/_images/brob_box.drawio.png](build/site/specifications/2.1/specs/_images/brob_box.drawio.png)

</details>



## Purpose and Scope

This section provides comprehensive technical documentation for C2PA implementation, covering low-level data formats, cryptographic specifications, and validation procedures. The content is designed for developers implementing C2PA libraries, validators, and related tools.

For higher-level implementation guidance, see [Implementation Guidance](#5). For security considerations, see [Security and Trust Framework](#4). For advanced features like soft binding, see [Advanced Features and APIs](#6).

## Core Technical Architecture

C2PA's technical foundation consists of several key components that work together to provide content provenance and authenticity verification.

```mermaid
graph TD
    Asset["Digital Asset"] --> JUMBF["JUMBF Container"]
    JUMBF --> JDesc["JUMBF Description Box"]
    JUMBF --> JContent["JUMBF Content Box"]
    
    JDesc --> TypeField["TYPE: c2cm"]
    JDesc --> Toggles["TOGGLES: 00010011"]
    JDesc --> Label["LABEL: urn:c2pa:..."]
    JDesc --> Private["PRIVATE: salt data"]
    
    JContent --> Manifest["C2PA Manifest"]
    Manifest --> Claims["Claims Structure"]
    Claims --> Assertions["Assertions"]
    Claims --> Signature["Cryptographic Signature"]
    
    Assertions --> Actions["Actions Assertion"]
    Assertions --> Thumbnail["Thumbnail Assertion"]
    Assertions --> Creative["Creative Work Assertion"]
    Assertions --> Ingredients["Ingredients Assertion"]
    
    Signature --> COSE["COSE Signature"]
    Signature --> Certs["X.509 Certificates"]
    Signature --> Timestamp["RFC 3161 Timestamp"]
```

Sources: [build/site/specifications/2.1/specs/_images/brob_box.drawio.png](), [build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf]()

## Data Structure Hierarchy

The C2PA specification defines a hierarchical data structure built on JUMBF (JPEG Universal Metadata Box Format) containers.

```mermaid
graph LR
    subgraph "JUMBF_Container" ["JUMBF Superbox (jumb)"]
        subgraph "Description" ["JUMBF Description Box (jumd)"]
            TYPE["TYPE: c2cm"]
            TOGGLES["TOGGLES"]
            LABEL["LABEL"]
            PRIVATE["PRIVATE"]
        end
        
        subgraph "Content" ["JUMBF Content Box (brob)"]
            Manifest["C2PA Manifest<br/>(JUMBF Superbox)"]
        end
    end
```

Sources: [build/site/specifications/2.1/specs/_images/brob_box.drawio.png]()

## Claim Structure and Validation

C2PA implements a claim-based architecture where each claim contains assertions about the digital asset and is cryptographically signed.

### Single Claim Architecture

```mermaid
graph TD
    Claim["Claim"] --> ClaimGen["Claim Generator"]
    Claim --> Assertions["Assertions"]
    Claim --> Signature["Signature"]
    
    ClaimGen --> Software["Software Info"]
    ClaimGen --> Hardware["Hardware Info"]
    
    Assertions --> Actions["c2pa.actions"]
    Assertions --> Creative["c2pa.creative.work"]
    Assertions --> Thumbnail["c2pa.thumbnail"]
    Assertions --> Hash["c2pa.hash.data"]
    
    Signature --> Protected["Protected Header"]
    Signature --> Payload["Payload"]
    Signature --> Certs["Certificate Chain"]
    Signature --> TSA["Timestamp Authority"]
```

Sources: [build/site/specifications/2.1/specs/_images/Single_Claim.svg](), [build/site/specifications/2.1/specs/_images/Single_Claim.png]()

### Multiple Claims Chain

```mermaid
graph LR
    Asset1["Original Asset"] --> Claim1["Claim 1<br/>Creation"]
    Claim1 --> Asset2["Modified Asset"]
    Asset2 --> Claim2["Claim 2<br/>Edit Action"]
    Claim2 --> Asset3["Final Asset"]
    Asset3 --> Claim3["Claim 3<br/>Export Action"]
    
    Claim2 --> Ingredients1["Ingredient:<br/>Asset1 + Claim1"]
    Claim3 --> Ingredients2["Ingredient:<br/>Asset2 + Claim2"]
```

Sources: [build/site/specifications/2.1/specs/_images/Multiple_Claims.svg](), [build/site/specifications/2.1/specs/_images/Multiple_Claims.png]()

## Validation Process Flow

The C2PA validation process follows a structured approach to verify the authenticity and integrity of claims.

```mermaid
flowchart TD
    Start["Start Validation"] --> ParseJUMBF["Parse JUMBF Container"]
    ParseJUMBF --> ExtractManifest["Extract C2PA Manifest"]
    ExtractManifest --> ValidateStructure["Validate Structure"]
    
    ValidateStructure --> VerifySignature["Verify Claim Signature"]
    VerifySignature --> CheckCerts["Verify Certificate Chain"]
    CheckCerts --> ValidateTimestamp["Validate Timestamp"]
    
    ValidateTimestamp --> ValidateAssertions["Validate Assertions"]
    ValidateAssertions --> CheckHash["Verify Hash Assertions"]
    CheckHash --> ValidateIngredients["Validate Ingredients"]
    
    ValidateIngredients --> Success["Validation Success"]
    
    VerifySignature --> SigFail["Signature Validation Failed"]
    CheckCerts --> CertFail["Certificate Validation Failed"]
    ValidateTimestamp --> TimeFail["Timestamp Validation Failed"]
    CheckHash --> HashFail["Hash Validation Failed"]
```

Sources: [build/site/specifications/2.1/specs/_images/Claim_Validation.svg](), [build/site/specifications/2.1/specs/_images/Claim_Validation.png]()

## Key Technical Components

### JUMBF Container Format

The JUMBF container serves as the fundamental packaging format for C2PA data:

| Component | Purpose | Required |
|-----------|---------|----------|
| `LBox` | Length field (4 bytes) | Yes |
| `TBox` | Type field (`c2sh`) | Yes |
| `TYPE` | Content type (`c2cm`) | Yes |
| `TOGGLES` | Feature flags | Yes |
| `LABEL` | URN identifier | Yes |
| `PRIVATE` | Salt data (16-32 bytes) | Yes |

### Assertion Types

C2PA defines several standard assertion types:

| Assertion | Label | Purpose |
|-----------|-------|---------|
| Actions | `c2pa.actions` | Describes actions taken on content |
| Creative Work | `c2pa.creative.work` | Metadata about creative work |
| Hash Data | `c2pa.hash.data` | Content hash for integrity |
| Thumbnail | `c2pa.thumbnail` | Preview image |
| Ingredients | `c2pa.ingredients` | References to source content |

Sources: [build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf]()

## Manifest Store Integration

C2PA supports external manifest storage for scenarios where embedding manifests directly in assets is not feasible.

```mermaid
graph TD
    Asset["Asset"] --> SoftBinding["Soft Binding"]
    SoftBinding --> ManifestStore["Manifest Store"]
    
    ManifestStore --> Credentials["Store Credentials"]
    ManifestStore --> Ingredients["Store Ingredients"]
    
    Resolver["Manifest Resolver"] --> Query["Query by Asset Hash"]
    Query --> Retrieve["Retrieve Manifest"]
    Retrieve --> Validate["Validate Retrieved Manifest"]
```

Sources: [build/site/specifications/1.3/specs/_images/ManifestStore.png](), [build/site/specifications/1.3/specs/_images/ManifestStore_Credential.png](), [build/site/specifications/1.3/specs/_images/ManifestStore_Ingredient.png]()

## Implementation Reference

### Core Data Types

The technical implementation relies on several fundamental data structures:

- **JUMBF Superbox**: Container format based on ISO base media file format
- **Claim Structure**: JSON-based claim definition with cryptographic signatures
- **Assertion Schema**: Structured assertion definitions using JSON Schema
- **COSE Signatures**: RFC 8152 compliant signature format
- **Certificate Chains**: X.509 certificate validation chains

### Validation Algorithms

Key validation procedures include:

1. **Structural Validation**: Parse and validate JUMBF container structure
2. **Signature Verification**: COSE signature validation against certificate chain
3. **Certificate Path Validation**: X.509 certificate chain verification
4. **Timestamp Validation**: RFC 3161 timestamp verification
5. **Hash Verification**: Content hash validation against assertions
6. **Ingredient Validation**: Recursive validation of referenced content

For detailed information about data structures and formats, see [Data Structures and Formats](#7.1). For cryptographic implementation details, see [Cryptographic Implementation](#7.2).

Sources: [build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf](), [build/site/specifications/1.3/specs/_images/Example_Manifest.svg]()

---

# Page: Data Structures and Formats

# Data Structures and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf)
- [build/site/specifications/1.3/specs/_images/Example_Manifest.png](build/site/specifications/1.3/specs/_images/Example_Manifest.png)
- [build/site/specifications/1.3/specs/_images/Example_Manifest.svg](build/site/specifications/1.3/specs/_images/Example_Manifest.svg)
- [build/site/specifications/1.3/specs/_images/ManifestStore.png](build/site/specifications/1.3/specs/_images/ManifestStore.png)
- [build/site/specifications/1.3/specs/_images/ManifestStore_Credential.png](build/site/specifications/1.3/specs/_images/ManifestStore_Credential.png)
- [build/site/specifications/1.3/specs/_images/ManifestStore_DataBoxes.png](build/site/specifications/1.3/specs/_images/ManifestStore_DataBoxes.png)
- [build/site/specifications/1.3/specs/_images/ManifestStore_DataBoxes.svg](build/site/specifications/1.3/specs/_images/ManifestStore_DataBoxes.svg)
- [build/site/specifications/1.3/specs/_images/ManifestStore_Ingredient.png](build/site/specifications/1.3/specs/_images/ManifestStore_Ingredient.png)
- [build/site/specifications/1.3/specs/_images/Photo_Manifest.png](build/site/specifications/1.3/specs/_images/Photo_Manifest.png)
- [build/site/specifications/2.1/specs/_images/Claim_Validation.png](build/site/specifications/2.1/specs/_images/Claim_Validation.png)
- [build/site/specifications/2.1/specs/_images/Claim_Validation.svg](build/site/specifications/2.1/specs/_images/Claim_Validation.svg)
- [build/site/specifications/2.1/specs/_images/Multiple_Claims.png](build/site/specifications/2.1/specs/_images/Multiple_Claims.png)
- [build/site/specifications/2.1/specs/_images/Multiple_Claims.svg](build/site/specifications/2.1/specs/_images/Multiple_Claims.svg)
- [build/site/specifications/2.1/specs/_images/Single_Claim.png](build/site/specifications/2.1/specs/_images/Single_Claim.png)
- [build/site/specifications/2.1/specs/_images/Single_Claim.svg](build/site/specifications/2.1/specs/_images/Single_Claim.svg)
- [build/site/specifications/2.1/specs/_images/brob_box.drawio.png](build/site/specifications/2.1/specs/_images/brob_box.drawio.png)

</details>



This document provides detailed technical documentation of C2PA's core data structures, container formats, and serialization mechanisms. It covers the low-level format specifications that developers need to understand when working with C2PA manifests, claims, and assertions.

For higher-level architectural concepts and implementation guidance, see [Core Architecture and Concepts](#3.1). For cryptographic implementation details, see [Cryptographic Implementation](#7.2). For validation procedures and algorithms, see [Security and Trust Framework](#4).

## JUMBF Container Structure

C2PA uses JUMBF (JSON Universal Multimedia Box Format) as its primary container format for embedding manifests within digital assets. The JUMBF structure provides a standardized way to store structured data within multimedia files.

### JUMBF Superbox Layout

```mermaid
graph TB
    subgraph JUMBF["JUMBF Superbox ('jumb')"]
        subgraph DESC["JUMBF Description Box ('jumd')"]
            TYPE["TYPE: c2cm"]
            TOGGLES["TOGGLES: 00010011"]
            LABEL["LABEL: urn:c2pa:..."]
        end
        
        subgraph PRIVATE["PRIVATE"]
            LBOX["LBox (4 bytes)"]
            TBOX["TBox (c2sh)"]
            SALT["Salt (16 or 32 bytes)"]
        end
        
        subgraph CONTENT["JUMBF Content Box ('brob')"]
            MANIFEST["C2PA Manifest (JUMBF Superbox)"]
        end
    end
```

The JUMBF container consists of three main components:
- **Description Box (`jumd`)**: Contains metadata about the content type and labeling
- **Private Box**: Contains cryptographic salt for integrity verification
- **Content Box (`brob`)**: Contains the actual C2PA manifest data

Sources: [build/site/specifications/2.1/specs/_images/brob_box.drawio.png](), [build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf:1-50]()

### Box Type Hierarchy

```mermaid
graph TD
    JUMBF_SUPER["jumb (JUMBF Superbox)"]
    JUMD["jumd (Description Box)"]
    BROB["brob (Content Box)"]
    C2CM["c2cm (C2PA Manifest)"]
    C2CS["c2cs (C2PA Signature)"]
    C2CL["c2cl (C2PA Claim)"]
    C2AS["c2as (C2PA Assertion)"]
    
    JUMBF_SUPER --> JUMD
    JUMBF_SUPER --> BROB
    BROB --> C2CM
    C2CM --> C2CS
    C2CM --> C2CL
    C2CL --> C2AS
```

Sources: [build/site/specifications/2.1/specs/_images/brob_box.drawio.png]()

## Claim Data Structures

Claims are the fundamental units of provenance information in C2PA. Each claim contains assertions about the digital asset and its processing history.

### Single Claim Structure

```mermaid
graph TB
    subgraph CLAIM["C2PA Claim"]
        subgraph HEADER["Claim Header"]
            UUID["Claim UUID"]
            VENDOR["Vendor ID"]
            DC["Dublin Core Metadata"]
        end
        
        subgraph ASSERTIONS["Assertions"]
            CREATIVE["Creative Work Assertion"]
            HASH["Hash Assertion"] 
            ACTIONS["Actions Assertion"]
            METADATA["Metadata Assertion"]
        end
        
        subgraph INGREDIENTS["Ingredients"]
            PARENT_CLAIMS["Parent Claim References"]
            THUMBNAILS["Thumbnail Assertions"]
            VALIDATION_STATUS["Validation Status"]
        end
    end
    
    HEADER --> ASSERTIONS
    ASSERTIONS --> INGREDIENTS
```

Sources: [build/site/specifications/2.1/specs/_images/Single_Claim.svg](), [build/site/specifications/2.1/specs/_images/Single_Claim.png]()

### Multiple Claims Relationship

```mermaid
graph LR
    subgraph MANIFEST["C2PA Manifest"]
        CLAIM1["Claim 1 (Active)"]
        CLAIM2["Claim 2"]
        CLAIM3["Claim 3"]
        
        CLAIM1 --> CLAIM2
        CLAIM2 --> CLAIM3
    end
    
    subgraph INGREDIENT_REFS["Ingredient References"]
        PARENT1["Parent Manifest 1"]
        PARENT2["Parent Manifest 2"]
    end
    
    CLAIM3 --> PARENT1
    CLAIM3 --> PARENT2
```

The active claim (most recent) references previous claims in the chain, creating a complete provenance history. Each claim can reference multiple ingredient sources.

Sources: [build/site/specifications/2.1/specs/_images/Multiple_Claims.svg](), [build/site/specifications/2.1/specs/_images/Multiple_Claims.png]()

## Manifest Data Structures

### Manifest Store Integration

```mermaid
graph TB
    subgraph EMBEDDED["Embedded Manifests"]
        ASSET["Digital Asset"]
        JUMBF_EMB["JUMBF Container"]
        MANIFEST_EMB["C2PA Manifest"]
        
        ASSET --> JUMBF_EMB
        JUMBF_EMB --> MANIFEST_EMB
    end
    
    subgraph EXTERNAL["External Manifest Store"]
        STORE_API["Manifest Store API"]
        STORE_DB["Manifest Database"]
        SOFT_BINDING["Soft Binding Resolution"]
        
        STORE_API --> STORE_DB
        STORE_API --> SOFT_BINDING
    end
    
    subgraph RETRIEVAL["Manifest Retrieval"]
        RESOLVER["manifest_resolver"]
        CACHE["manifest_cache"]
        VALIDATOR["manifest_validator"]
        
        RESOLVER --> CACHE
        RESOLVER --> VALIDATOR
    end
    
    EMBEDDED -.-> RETRIEVAL
    EXTERNAL --> RETRIEVAL
```

Sources: [build/site/specifications/1.3/specs/_images/ManifestStore.png](), [build/site/specifications/1.3/specs/_images/ManifestStore_Credential.png](), [build/site/specifications/1.3/specs/_images/ManifestStore_Ingredient.png]()

### Assertion Type Registry

| Assertion Type | Purpose | Data Format |
|---|---|---|
| `c2pa.hash.data` | Asset integrity verification | Hash values and algorithms |
| `c2pa.actions` | Processing history | Ordered list of actions |
| `c2pa.creative_work` | Authorship and copyright | Dublin Core metadata |
| `c2pa.training_mining` | AI/ML training restrictions | Usage policies |
| `c2pa.thumbnail` | Visual representation | Embedded image data |
| `c2pa.ingredient` | Source material references | Manifest and hash references |

Sources: [build/site/specifications/1.3/specs/_images/Example_Manifest.svg]()

## Validation Data Flows

### Claim Validation Process

```mermaid
flowchart TD
    START["Manifest Input"]
    PARSE["parse_manifest()"]
    VERIFY_SIG["verify_signature()"]
    CHECK_CERT["check_certificate_chain()"]
    VALIDATE_CLAIMS["validate_claims()"]
    VERIFY_HASHES["verify_hash_assertions()"]
    CHECK_INGREDIENTS["check_ingredient_refs()"]
    
    RESULT_VALID["ValidationResult.VALID"]
    RESULT_INVALID["ValidationResult.INVALID"]
    RESULT_WARNING["ValidationResult.WARNING"]
    
    START --> PARSE
    PARSE --> VERIFY_SIG
    VERIFY_SIG --> CHECK_CERT
    CHECK_CERT --> VALIDATE_CLAIMS
    VALIDATE_CLAIMS --> VERIFY_HASHES
    VERIFY_HASHES --> CHECK_INGREDIENTS
    
    CHECK_INGREDIENTS --> RESULT_VALID
    CHECK_INGREDIENTS --> RESULT_INVALID
    CHECK_INGREDIENTS --> RESULT_WARNING
    
    VERIFY_SIG -.->|"Signature Invalid"| RESULT_INVALID
    CHECK_CERT -.->|"Cert Chain Broken"| RESULT_INVALID
    VERIFY_HASHES -.->|"Hash Mismatch"| RESULT_INVALID
```

Sources: [build/site/specifications/2.1/specs/_images/Claim_Validation.svg](), [build/site/specifications/2.1/specs/_images/Claim_Validation.png]()

### Trust Validation Chain

```mermaid
graph TB
    subgraph TRUST_ANCHOR["Trust Anchor"]
        ROOT_CA["Root Certificate Authority"]
        TRUST_LIST["trust_list.json"]
    end
    
    subgraph CERT_CHAIN["Certificate Chain"]
        INTERMEDIATE["Intermediate CA"]
        SIGNING_CERT["Signing Certificate"]
        cert_validator["cert_validator.validate_chain()"]
    end
    
    subgraph SIGNATURE["Signature Verification"]
        COSE_SIG["COSE Signature"]
        sig_verifier["signature_verifier.verify()"]
        MANIFEST_HASH["Manifest Hash"]
    end
    
    ROOT_CA --> INTERMEDIATE
    INTERMEDIATE --> SIGNING_CERT
    SIGNING_CERT --> cert_validator
    cert_validator --> sig_verifier
    COSE_SIG --> sig_verifier
    sig_verifier --> MANIFEST_HASH
```

Sources: [build/site/specifications/2.1/specs/_images/Claim_Validation.svg]()

## Serialization and Encoding

### Data Format Specifications

C2PA uses multiple serialization formats depending on the data type and use case:

| Format | Usage | Implementation |
|---|---|---|
| **CBOR** | Claim and assertion data | RFC 8949 compliant |
| **COSE** | Cryptographic signatures | RFC 8152 compliant |
| **JSON** | External API responses | Standard JSON with schema validation |
| **CDDL** | Schema definitions | Concise Data Definition Language |
| **JUMBF** | Container format | ISO 23000-19 compliant |

### CBOR Encoding Structure

```mermaid
graph LR
    subgraph CBOR_STRUCTURE["CBOR Encoded Data"]
        MAP["CBOR Map"]
        KEYS["String Keys"]
        VALUES["Typed Values"]
        ARRAYS["CBOR Arrays"]
        BINARY["Binary Data"]
        
        MAP --> KEYS
        MAP --> VALUES
        VALUES --> ARRAYS
        VALUES --> BINARY
    end
    
    subgraph CLAIM_ENCODING["Claim CBOR"]
        claim_generator["claim_generator.encode_cbor()"]
        cbor_decoder["cbor_decoder.decode()"]
        validation_schema["validation_schema.cddl"]
        
        claim_generator --> cbor_decoder
        cbor_decoder --> validation_schema
    end
    
    CBOR_STRUCTURE --> CLAIM_ENCODING
```

### COSE Signature Format

```mermaid
graph TB
    subgraph COSE_SIGN1["COSE_Sign1 Structure"]
        PROTECTED["Protected Headers"]
        UNPROTECTED["Unprotected Headers"]
        PAYLOAD["Payload (Manifest Hash)"]
        SIGNATURE["Signature Bytes"]
    end
    
    subgraph HEADER_PARAMS["Header Parameters"]
        ALG["alg: Algorithm ID"]
        KID["kid: Key ID"]
        X5C["x5c: Certificate Chain"]
        CONTENT_TYPE["content-type: application/cbor"]
    end
    
    PROTECTED --> HEADER_PARAMS
    UNPROTECTED --> HEADER_PARAMS
```

Sources: [build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf:1-50]()

## Data Integrity Mechanisms

### Hash Chain Verification

```mermaid
graph TD
    subgraph ASSET_HASH["Asset Hash Calculation"]
        ASSET_DATA["Asset Binary Data"]
        hash_calculator["hash_calculator.compute()"]
        EXCLUSION_RANGES["Exclusion Ranges"]
        COMPUTED_HASH["Computed Hash"]
        
        ASSET_DATA --> hash_calculator
        EXCLUSION_RANGES --> hash_calculator
        hash_calculator --> COMPUTED_HASH
    end
    
    subgraph ASSERTION_HASH["Hash Assertion"]
        STORED_HASH["Stored Hash Value"]
        HASH_ALGORITHM["Algorithm Identifier"]
        hash_verifier["hash_verifier.verify()"]
        
        STORED_HASH --> hash_verifier
        HASH_ALGORITHM --> hash_verifier
    end
    
    subgraph VALIDATION_RESULT["Validation"]
        MATCH["Hash Match"]
        MISMATCH["Hash Mismatch"]
        TAMPER_DETECTED["Tampering Detected"]
        
        hash_verifier --> MATCH
        hash_verifier --> MISMATCH
        MISMATCH --> TAMPER_DETECTED
    end
    
    COMPUTED_HASH --> hash_verifier
```

### Exclusion Range Processing

Exclusion ranges allow C2PA manifests to be embedded within assets without breaking hash calculations. The hash is computed over the asset data excluding the JUMBF container regions.

```mermaid
graph LR
    subgraph FILE_STRUCTURE["Asset File Structure"]
        HEADER["File Header"]
        DATA1["Data Block 1"]
        JUMBF_REGION["JUMBF Container (Excluded)"]
        DATA2["Data Block 2"]
        FOOTER["File Footer"]
    end
    
    subgraph HASH_CALC["Hash Calculation"]
        exclusion_processor["exclusion_processor.process()"]
        HASH_INPUT["Hash Input Stream"]
        sha256_hasher["sha256_hasher.update()"]
        
        exclusion_processor --> HASH_INPUT
        HASH_INPUT --> sha256_hasher
    end
    
    HEADER --> exclusion_processor
    DATA1 --> exclusion_processor
    DATA2 --> exclusion_processor
    FOOTER --> exclusion_processor
    
    JUMBF_REGION -.->|"Excluded"| exclusion_processor
```

Sources: [build/site/specifications/2.1/specs/_images/Claim_Validation.png](), [build/site/specifications/1.3/specs/_attachments/C2PA_Specification.pdf:1-50]()

---

# Page: Cryptographic Implementation

# Cryptographic Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.1/specs/C2PA_Specification.html](build/site/specifications/1.1/specs/C2PA_Specification.html)
- [build/site/specifications/1.1/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/1.1/specs/_attachments/C2PA_Specification.pdf)
- [build/site/specifications/2.0/index.html](build/site/specifications/2.0/index.html)
- [build/site/specifications/2.0/specs/C2PA_Specification.html](build/site/specifications/2.0/specs/C2PA_Specification.html)
- [build/site/specifications/2.0/specs/ContentCredentials.html](build/site/specifications/2.0/specs/ContentCredentials.html)
- [build/site/specifications/2.1/index.html](build/site/specifications/2.1/index.html)

</details>



This document provides detailed technical information about the cryptographic framework underlying C2PA Content Credentials, including digital signature formats, supported algorithms, certificate handling, and validation procedures. 

For higher-level cryptographic concepts and trust models, see [Security and Trust Framework](#4). For data structure details of manifests and claims, see [Data Structures and Formats](#7.1).

## Overview

The C2PA cryptographic implementation is built on established standards to ensure interoperability and security. The framework uses COSE (CBOR Object Signing and Encryption) as the primary signature format, supports multiple cryptographic algorithms, and implements a comprehensive X.509-based trust infrastructure.

```mermaid
graph TB
    subgraph "Digital Content"
        ASSET["Digital Asset"]
        MANIFEST["C2PA Manifest"]
    end
    
    subgraph "Cryptographic Layer"
        CLAIM["Claim Structure"]
        HASH["Content Hash"]
        SIGNATURE["COSE Signature"]
    end
    
    subgraph "Trust Infrastructure"
        CERT["X.509 Certificate"]
        CA["Certificate Authority"]
        TIMESTAMP["RFC 3161 Timestamp"]
        OCSP["OCSP Validation"]
    end
    
    ASSET --> HASH
    HASH --> CLAIM
    CLAIM --> SIGNATURE
    SIGNATURE --> CERT
    CERT --> CA
    SIGNATURE --> TIMESTAMP
    CERT --> OCSP
    SIGNATURE --> MANIFEST
    MANIFEST --> ASSET
```

**Cryptographic Framework Overview**

Sources: [build/site/specifications/2.0/specs/C2PA_Specification.html:296-301](), [build/site/specifications/1.1/specs/C2PA_Specification.html:280-285]()

## Digital Signature Implementation

### COSE Signature Format

C2PA uses COSE (CBOR Object Signing and Encryption) as defined in RFC 8152 for all digital signatures. The signature structure encapsulates the claim and provides cryptographic integrity protection.

```mermaid
graph LR
    subgraph "COSE_Sign1 Structure"
        PROTECTED["Protected Headers"]
        UNPROTECTED["Unprotected Headers"] 
        PAYLOAD["Claim Payload"]
        SIG["Signature Value"]
    end
    
    subgraph "Protected Headers"
        ALG["Algorithm (alg)"]
        KID["Key ID (kid)"]
        X5C["X.509 Chain (x5c)"]
        TSA["Timestamp Authority"]
    end
    
    PROTECTED --> ALG
    PROTECTED --> KID
    PROTECTED --> X5C
    PROTECTED --> TSA
    
    PAYLOAD --> CLAIM_DATA["Serialized Claim"]
    SIG --> CRYPTO_SIG["Digital Signature"]
```

**COSE Signature Structure**

The COSE signature implementation supports both embedded certificates (x5c) and certificate references, enabling flexible deployment models for different trust scenarios.

Sources: [build/site/specifications/2.0/specs/C2PA_Specification.html:372-376](), [build/site/specifications/2.0/specs/ContentCredentials.html:372-376]()

### Signature Algorithms

C2PA supports multiple cryptographic algorithms to accommodate different security requirements and implementation constraints:

| Algorithm Family | Specific Algorithms | Key Sizes | Standards Reference |
|------------------|-------------------|-----------|-------------------|
| RSA | RSA-PSS, RSASSA-PKCS1-v1_5 | 2048, 3072, 4096 bits | RFC 8017, RFC 8230 |
| ECDSA | P-256, P-384, P-521 | 256, 384, 521 bits | RFC 5480, RFC 5758 |
| EdDSA | Ed25519, Ed448 | Fixed curve sizes | RFC 8032, RFC 8410 |

```mermaid
flowchart TD
    subgraph "Algorithm Selection"
        REQ["Signature Requirement"]
        PROFILE["Implementation Profile"]
        COMPAT["Compatibility Needs"]
    end
    
    subgraph "RSA Family"
        RSA_PSS["RSA-PSS"]
        RSA_PKCS["RSASSA-PKCS1-v1_5"]
    end
    
    subgraph "Elliptic Curve"
        ECDSA_P256["ECDSA P-256"]
        ECDSA_P384["ECDSA P-384"] 
        ECDSA_P521["ECDSA P-521"]
    end
    
    subgraph "Edwards Curve"
        ED25519["Ed25519"]
        ED448["Ed448"]
    end
    
    REQ --> PROFILE
    PROFILE --> COMPAT
    COMPAT --> RSA_PSS
    COMPAT --> RSA_PKCS
    COMPAT --> ECDSA_P256
    COMPAT --> ECDSA_P384
    COMPAT --> ECDSA_P521
    COMPAT --> ED25519
    COMPAT --> ED448
```

**Supported Cryptographic Algorithms**

Sources: [build/site/specifications/2.0/specs/ContentCredentials.html:360-370](), [build/site/specifications/2.0/specs/ContentCredentials.html:375-385]()

## Hashing Implementation

### Content Binding Hashes

C2PA uses cryptographic hashes to create tamper-evident bindings between manifests and digital content. Multiple hash algorithms are supported based on security requirements:

| Hash Algorithm | Output Size | Security Level | Primary Use |
|----------------|-------------|----------------|-------------|
| SHA-256 | 256 bits | 128-bit security | Standard content binding |
| SHA-384 | 384 bits | 192-bit security | High security applications |
| SHA-512 | 512 bits | 256-bit security | Maximum security |

### Hash Calculation Process

```mermaid
sequenceDiagram
    participant CG as "Claim Generator"
    participant HA as "Hash Algorithm"
    participant CB as "Content Binding"
    participant CLAIM as "Claim Structure"
    
    CG->>HA: Select hash algorithm
    CG->>HA: Process asset content
    HA->>CB: Generate content hash
    CB->>CLAIM: Include hash in assertion
    CLAIM->>CG: Bind hash to manifest
    CG->>CG: Sign complete claim
```

**Content Hash Generation Flow**

The hashing process creates cryptographic links between the manifest and the actual asset content, enabling detection of any modifications to the protected content.

Sources: [build/site/specifications/2.0/specs/C2PA_Specification.html:298-300](), [build/site/specifications/1.1/specs/C2PA_Specification.html:282-284]()

## Certificate Infrastructure

### X.509 Certificate Requirements

C2PA implements a comprehensive X.509-based PKI infrastructure with specific requirements for certificate profiles and validation:

```mermaid
graph TB
    subgraph "Certificate Hierarchy"
        ROOT_CA["Root Certificate Authority"]
        INT_CA["Intermediate CA"]
        END_CERT["End Entity Certificate"]
    end
    
    subgraph "Certificate Extensions"
        KEY_USAGE["Key Usage"]
        EXT_KEY_USAGE["Extended Key Usage"]
        BASIC_CONST["Basic Constraints"]
        CRL_DP["CRL Distribution Points"]
        AIA["Authority Info Access"]
    end
    
    subgraph "C2PA Specific"
        DOC_SIGN["Document Signing EKU"]
        LOGOTYPE["Certificate Logotype"]
        SUBJECT_ALT["Subject Alternative Name"]
    end
    
    ROOT_CA --> INT_CA
    INT_CA --> END_CERT
    
    END_CERT --> KEY_USAGE
    END_CERT --> EXT_KEY_USAGE
    END_CERT --> BASIC_CONST
    END_CERT --> CRL_DP
    END_CERT --> AIA
    
    EXT_KEY_USAGE --> DOC_SIGN
    END_CERT --> LOGOTYPE
    END_CERT --> SUBJECT_ALT
```

**X.509 Certificate Structure for C2PA**

### Certificate Validation Chain

The certificate validation process follows RFC 5280 with C2PA-specific extensions:

1. **Path Validation**: Verify certificate chain from end entity to trusted root
2. **Revocation Checking**: OCSP and CRL validation per RFC 6960
3. **Extended Key Usage**: Verify document signing capability per RFC 9336
4. **Time Constraints**: Validate certificate validity periods
5. **Algorithm Verification**: Ensure supported cryptographic algorithms

Sources: [build/site/specifications/2.0/specs/C2PA_Specification.html:309-310](), [build/site/specifications/2.0/specs/ContentCredentials.html:394-401]()

## Timestamp Integration

### RFC 3161 Timestamp Protocol

C2PA integrates RFC 3161 timestamping to provide temporal integrity and enable long-term validation:

```mermaid
sequenceDiagram
    participant CG as "Claim Generator"
    participant TSA as "Timestamp Authority"
    participant VALIDATOR as "Validator"
    
    CG->>CG: Create claim signature
    CG->>TSA: Request timestamp (TSRequest)
    TSA->>TSA: Validate request
    TSA->>TSA: Apply timestamp
    TSA->>CG: Return timestamp (TSResponse)
    CG->>CG: Embed timestamp in manifest
    
    Note over VALIDATOR: Later validation
    VALIDATOR->>VALIDATOR: Verify timestamp signature
    VALIDATOR->>VALIDATOR: Check timestamp authority trust
    VALIDATOR->>VALIDATOR: Validate temporal constraints
```

**Timestamp Integration Flow**

The timestamp mechanism ensures that signatures remain verifiable even after the signing certificates expire, supporting long-term archival and compliance requirements.

Sources: [build/site/specifications/2.0/specs/C2PA_Specification.html:318-319](), [build/site/specifications/2.0/specs/ContentCredentials.html:327-328]()

## Signature Validation Procedures

### Validation Algorithm Implementation

The signature validation process implements a comprehensive algorithm that verifies all cryptographic components:

```mermaid
flowchart TD
    START["Start Validation"]
    
    subgraph "Signature Verification"
        PARSE_COSE["Parse COSE Structure"]
        VERIFY_SIG["Verify Digital Signature"]
        CHECK_ALG["Validate Algorithm"]
    end
    
    subgraph "Certificate Validation"
        PARSE_CERT["Parse X.509 Certificate"]
        CHECK_CHAIN["Verify Certificate Chain"]
        CHECK_REVOC["Check Revocation Status"]
        VERIFY_EKU["Verify Extended Key Usage"]
    end
    
    subgraph "Temporal Validation"
        CHECK_TS["Verify Timestamp"]
        CHECK_VALID["Check Validity Periods"]
        CHECK_TSA["Validate TSA Certificate"]
    end
    
    subgraph "Content Validation"
        VERIFY_HASH["Verify Content Hashes"]
        CHECK_BINDING["Validate Content Binding"]
    end
    
    START --> PARSE_COSE
    PARSE_COSE --> VERIFY_SIG
    VERIFY_SIG --> CHECK_ALG
    CHECK_ALG --> PARSE_CERT
    
    PARSE_CERT --> CHECK_CHAIN
    CHECK_CHAIN --> CHECK_REVOC
    CHECK_REVOC --> VERIFY_EKU
    
    VERIFY_EKU --> CHECK_TS
    CHECK_TS --> CHECK_VALID
    CHECK_VALID --> CHECK_TSA
    
    CHECK_TSA --> VERIFY_HASH
    VERIFY_HASH --> CHECK_BINDING
    
    CHECK_BINDING --> RESULT["Validation Result"]
```

**Complete Signature Validation Flow**

### Error Handling and Status Codes

The validation implementation provides detailed status codes for different failure scenarios:

| Status Category | Specific Codes | Description |
|----------------|----------------|-------------|
| Signature Issues | `SIGNATURE_INVALID`, `ALGORITHM_UNSUPPORTED` | Cryptographic signature problems |
| Certificate Issues | `CERT_EXPIRED`, `CERT_REVOKED`, `CERT_UNTRUSTED` | PKI-related failures |
| Timestamp Issues | `TIMESTAMP_INVALID`, `TSA_UNTRUSTED` | Temporal validation problems |
| Content Issues | `HASH_MISMATCH`, `BINDING_INVALID` | Content integrity failures |

Sources: [build/site/specifications/2.0/specs/C2PA_Specification.html:314-324](), [build/site/specifications/1.1/specs/C2PA_Specification.html:297-311]()

## Implementation Considerations

### Performance Optimization

Cryptographic operations require careful performance consideration, especially for high-volume applications:

1. **Algorithm Selection**: Balance security requirements with computational cost
2. **Certificate Caching**: Implement efficient certificate chain caching
3. **Revocation Checking**: Use OCSP stapling where possible
4. **Hash Algorithm**: Choose appropriate hash strength for use case

### Security Hardening

The cryptographic implementation includes several security hardening measures:

1. **Secure Random Generation**: Use cryptographically secure random number generators
2. **Constant-Time Operations**: Implement timing attack resistant comparisons
3. **Memory Management**: Secure handling of cryptographic key material
4. **Algorithm Deprecation**: Plan for cryptographic algorithm lifecycle management

Sources: [build/site/specifications/2.0/specs/C2PA_Specification.html:532-534](), [build/site/specifications/2.0/specs/ContentCredentials.html:395-400]()

---

# Page: Appendices

# Appendices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/site/specifications/1.0/explainer/_attachments/Explainer.pdf](build/site/specifications/1.0/explainer/_attachments/Explainer.pdf)
- [build/site/specifications/1.0/guidance/_attachments/Guidance.pdf](build/site/specifications/1.0/guidance/_attachments/Guidance.pdf)
- [build/site/specifications/1.0/security/_attachments/Harms_Modelling.pdf](build/site/specifications/1.0/security/_attachments/Harms_Modelling.pdf)
- [build/site/specifications/1.0/security/_attachments/Security_Considerations.pdf](build/site/specifications/1.0/security/_attachments/Security_Considerations.pdf)
- [build/site/specifications/1.0/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/1.0/specs/_attachments/C2PA_Specification.pdf)
- [build/site/specifications/1.0/ux/_attachments/UX_Recommendations.pdf](build/site/specifications/1.0/ux/_attachments/UX_Recommendations.pdf)
- [build/site/specifications/2.1/specs/_attachments/C2PA_Specification.pdf](build/site/specifications/2.1/specs/_attachments/C2PA_Specification.pdf)
- [build/site/specifications/2.1/specs/_images/C2PA_Entity_Diagram.png](build/site/specifications/2.1/specs/_images/C2PA_Entity_Diagram.png)

</details>



## Purpose and Scope

This section provides comprehensive information about supplementary materials, downloadable resources, and visual assets that accompany the C2PA specifications. The appendices include PDF documentation, reference diagrams, and additional materials that support implementation and understanding of the C2PA standard.

For detailed technical specifications, see [C2PA Technical Specifications](#3). For implementation guidance, see [Implementation Guidance](#5). For security considerations, see [Security and Trust Framework](#4).

## PDF Documentation Resources

The C2PA specifications are available as downloadable PDF documents generated from the source AsciiDoc files. These PDFs provide offline access and are optimized for printing and distribution.

### Available PDF Documents

| Document Type | Versions Available | File Pattern |
|---------------|-------------------|--------------|
| Core Specification | 1.0, 2.1+ | `C2PA_Specification.pdf` |
| Security Considerations | 1.0+ | `Security_Considerations.pdf` |
| Harms Modelling | 1.0+ | `Harms_Modelling.pdf` |
| UX Recommendations | 1.0+ | `UX_Recommendations.pdf` |
| Implementation Guidance | 1.0+ | `Guidance.pdf` |
| Explainer | 1.0+ | `Explainer.pdf` |

### PDF Generation Architecture

```mermaid
graph TB
    subgraph "Source Content"
        ADOC["AsciiDoc Files<br/>docs/modules/"]
        ASSETS["Images & Assets<br/>Diagrams, References"]
    end
    
    subgraph "Build Process"
        ANTORA["Antora Generator"]
        ASCIIDOCTOR["Asciidoctor PDF"]
        DOCKER["Docker Environment"]
    end
    
    subgraph "Generated PDFs"
        CORE_PDF["C2PA_Specification.pdf"]
        SEC_PDF["Security_Considerations.pdf"]
        HARMS_PDF["Harms_Modelling.pdf"]
        UX_PDF["UX_Recommendations.pdf"]
        GUIDE_PDF["Guidance.pdf"]
        EXPL_PDF["Explainer.pdf"]
    end
    
    subgraph "Distribution Paths"
        ATTACHMENTS["_attachments/ directories"]
        DOWNLOAD["Download Links"]
        ARCHIVE["Version Archives"]
    end
    
    ADOC --> ANTORA
    ASSETS --> ANTORA
    ANTORA --> ASCIIDOCTOR
    ASCIIDOCTOR --> CORE_PDF
    ASCIIDOCTOR --> SEC_PDF
    ASCIIDOCTOR --> HARMS_PDF
    ASCIIDOCTOR --> UX_PDF
    ASCIIDOCTOR --> GUIDE_PDF
    ASCIIDOCTOR --> EXPL_PDF
    
    CORE_PDF --> ATTACHMENTS
    SEC_PDF --> ATTACHMENTS
    HARMS_PDF --> ATTACHMENTS
    UX_PDF --> ATTACHMENTS
    GUIDE_PDF --> ATTACHMENTS
    EXPL_PDF --> ATTACHMENTS
    
    ATTACHMENTS --> DOWNLOAD
    ATTACHMENTS --> ARCHIVE
```

**Sources:** [build/site/specifications/2.1/specs/_attachments/C2PA_Specification.pdf:1-10](), [build/site/specifications/1.0/security/_attachments/Security_Considerations.pdf:1-10](), [build/site/specifications/1.0/security/_attachments/Harms_Modelling.pdf:1-10]()

## Resource Organization Structure

### File System Layout

```mermaid
graph TD
    subgraph "build/site/specifications/"
        V10["1.0/"]
        V11["1.1/"]
        V12["1.2/"]
        V21["2.1/"]
        V22["2.2/"]
    end
    
    subgraph "Version Directory Structure"
        SPECS["specs/_attachments/"]
        SECURITY["security/_attachments/"]
        UX["ux/_attachments/"]
        GUIDANCE["guidance/_attachments/"]
        EXPLAINER["explainer/_attachments/"]
    end
    
    subgraph "PDF Assets"
        CORE_DOC["C2PA_Specification.pdf"]
        SEC_DOC["Security_Considerations.pdf"]
        HARM_DOC["Harms_Modelling.pdf"]
        UX_DOC["UX_Recommendations.pdf"]
        GUID_DOC["Guidance.pdf"]
        EXPL_DOC["Explainer.pdf"]
    end
    
    V10 --> SPECS
    V10 --> SECURITY
    V10 --> UX
    V10 --> GUIDANCE
    V10 --> EXPLAINER
    
    SPECS --> CORE_DOC
    SECURITY --> SEC_DOC
    SECURITY --> HARM_DOC
    UX --> UX_DOC
    GUIDANCE --> GUID_DOC
    EXPLAINER --> EXPL_DOC
```

**Sources:** [build/site/specifications/1.0/specs/_attachments/C2PA_Specification.pdf:1-5](), [build/site/specifications/1.0/security/_attachments/Security_Considerations.pdf:1-5](), [build/site/specifications/1.0/ux/_attachments/UX_Recommendations.pdf:1-5]()

## PDF Generation Metadata

### Document Properties and Creation

The generated PDFs include comprehensive metadata for document management and version tracking:

| Property | Purpose | Example Values |
|----------|---------|----------------|
| `Title` | Document identification | "Content Credentials : C2PA Technical Specification" |
| `Creator` | Generation tool | "Asciidoctor PDF 2.3.17, based on Prawn 2.4.0" |
| `Producer` | PDF processor | "Asciidoctor PDF 2.3.17, based on Prawn 2.4.0" |
| `ModDate` | Last modification | "D:20240920143203+00'00'" |
| `CreationDate` | Document creation | "D:20240920143236+00'00'" |

### Page Structure and Navigation

```mermaid
graph LR
    subgraph "PDF Structure"
        CATALOG["PDF Catalog<br/>Type: /Catalog"]
        PAGES["Pages Tree<br/>Page Count Metadata"]
        OUTLINES["Document Outlines<br/>Navigation Tree"]
        LABELS["Page Labels<br/>Section Numbering"]
    end
    
    subgraph "Navigation Features"
        TOC["Table of Contents"]
        BOOKMARKS["PDF Bookmarks"]
        XREF["Cross References"]
        SEARCH["Full Text Search"]
    end
    
    CATALOG --> PAGES
    CATALOG --> OUTLINES
    CATALOG --> LABELS
    
    OUTLINES --> TOC
    OUTLINES --> BOOKMARKS
    PAGES --> XREF
    PAGES --> SEARCH
```

**Sources:** [build/site/specifications/2.1/specs/_attachments/C2PA_Specification.pdf:12-22](), [build/site/specifications/1.0/security/_attachments/Security_Considerations.pdf:12-22]()

## Visual Assets and Diagrams

### Embedded Graphics and Logos

The PDFs include the official C2PA Coalition branding and visual elements:

```mermaid
graph TB
    subgraph "Visual Elements"
        LOGO["C2PA Logo<br/>Coalition Branding"]
        GRAPHICS["Technical Diagrams<br/>Architecture Illustrations"]
        CHARTS["Process Flows<br/>Data Structure Charts"]
    end
    
    subgraph "Rendering Pipeline"
        VECTOR["Vector Graphics<br/>DeviceRGB Color Space"]
        FONTS["Typography<br/>SourceSans3 Font Family"]
        LAYOUT["Page Layout<br/>612x792 MediaBox"]
    end
    
    subgraph "Output Formats"
        PRINT["Print-Optimized<br/>High Resolution"]
        SCREEN["Screen Display<br/>Accessibility Features"]
        ARCHIVE["Long-term Preservation<br/>PDF/A Compliance"]
    end
    
    LOGO --> VECTOR
    GRAPHICS --> VECTOR
    CHARTS --> VECTOR
    
    VECTOR --> FONTS
    FONTS --> LAYOUT
    
    LAYOUT --> PRINT
    LAYOUT --> SCREEN
    LAYOUT --> ARCHIVE
```

**Sources:** [build/site/specifications/2.1/specs/_attachments/C2PA_Specification.pdf:54-100](), [build/site/specifications/1.0/specs/_attachments/C2PA_Specification.pdf:54-100]()

## Access and Distribution

### Download Mechanisms

PDFs are accessible through multiple channels in the published specification site:

| Access Method | Description | Target Audience |
|---------------|-------------|----------------|
| Direct Links | Individual document downloads | Implementers, Developers |
| Version Archives | Complete specification packages | Organizations, Standards Bodies |
| API Endpoints | Programmatic access | Automated Tools, CI/CD |
| Mirror Sites | Distributed availability | Global Access |

### Version Management

```mermaid
graph TD
    subgraph "Version Control"
        LATEST["Latest Release<br/>Current Specification"]
        STABLE["Stable Versions<br/>Production Ready"]
        ARCHIVE["Historical Versions<br/>Backward Compatibility"]
        DRAFT["Draft Versions<br/>Development Preview"]
    end
    
    subgraph "Distribution Strategy"
        CDN["Content Delivery Network<br/>Global Distribution"]
        CACHE["Caching Strategy<br/>Performance Optimization"]
        REDIRECT["URL Redirection<br/>Version Resolution"]
        CHECKSUM["Integrity Verification<br/>SHA-256 Checksums"]
    end
    
    LATEST --> CDN
    STABLE --> CDN
    ARCHIVE --> CDN
    DRAFT --> CDN
    
    CDN --> CACHE
    CDN --> REDIRECT
    CDN --> CHECKSUM
```

**Sources:** [build/site/specifications/2.1/specs/_attachments/C2PA_Specification.pdf:1-10](), [build/site/specifications/1.0/specs/_attachments/C2PA_Specification.pdf:1-10]()

## Technical Implementation Details

### Font and Typography System

The PDFs utilize a comprehensive font system for optimal readability and international support:

| Font Family | Usage | Character Support |
|-------------|-------|------------------|
| `SourceSans3-Regular` | Body text, general content | Latin, Extended Latin |
| `SourceSans3-BoldIt` | Headings, emphasis | Bold italic styling |
| Unicode Support | International content | UTF-8 encoding |

### Page Layout and Structure

Standard page dimensions and layout properties:

- **MediaBox**: `[0 0 612 792]` (8.5" x 11" US Letter)
- **CropBox**: Identical to MediaBox for full-page content
- **BleedBox**: Print production margin handling
- **TrimBox**: Final document boundaries
- **ArtBox**: Content positioning guidelines

**Sources:** [build/site/specifications/2.1/specs/_attachments/C2PA_Specification.pdf:1108-1142](), [build/site/specifications/1.0/specs/_attachments/C2PA_Specification.pdf:38-49]()