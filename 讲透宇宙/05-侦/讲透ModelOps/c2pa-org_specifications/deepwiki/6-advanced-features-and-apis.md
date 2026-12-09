<!-- source: DeepWiki mcp.deepwiki.com · repo c2pa-org/specifications · page 6 Advanced Features and APIs · fetched 2026-11-28 -->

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

