<!-- source: DeepWiki mcp.deepwiki.com · repo c2pa-org/specifications · page 1 C2PA Specifications Repository Overview · fetched 2026-11-28 -->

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

