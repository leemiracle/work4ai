<!-- source: DeepWiki mcp.deepwiki.com · repo c2pa-org/specifications · page 8 Appendices · fetched 2026-11-28 -->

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