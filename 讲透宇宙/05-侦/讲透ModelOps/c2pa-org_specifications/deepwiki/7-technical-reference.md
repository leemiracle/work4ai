<!-- source: DeepWiki mcp.deepwiki.com · repo c2pa-org/specifications · page 7 Technical Reference · fetched 2026-11-28 -->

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

