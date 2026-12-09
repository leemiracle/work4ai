<!-- source: DeepWiki mcp.deepwiki.com · repo c2pa-org/specifications · page 3 C2PA Technical Specifications · fetched 2026-11-28 -->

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

