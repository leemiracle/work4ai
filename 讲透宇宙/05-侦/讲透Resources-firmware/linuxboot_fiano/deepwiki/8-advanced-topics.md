<!-- source: DeepWiki mcp.deepwiki.com · repo linuxboot/fiano · page 8 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/amd/psb/biosentries.go](pkg/amd/psb/biosentries.go)
- [pkg/amd/psb/entries.go](pkg/amd/psb/entries.go)
- [pkg/amd/psb/errors.go](pkg/amd/psb/errors.go)
- [pkg/amd/psb/keys.go](pkg/amd/psb/keys.go)
- [pkg/amd/psb/keys_test.go](pkg/amd/psb/keys_test.go)
- [pkg/amd/psb/keyset.go](pkg/amd/psb/keyset.go)
- [pkg/amd/psb/psbbinary.go](pkg/amd/psb/psbbinary.go)
- [pkg/amd/psb/psbbinary_test.go](pkg/amd/psb/psbbinary_test.go)
- [pkg/amd/psb/pspbinary_artifacts_test.go](pkg/amd/psb/pspbinary_artifacts_test.go)
- [pkg/amd/psb/pspentries.go](pkg/amd/psb/pspentries.go)
- [pkg/amd/psb/signature.go](pkg/amd/psb/signature.go)
- [pkg/amd/psb/util.go](pkg/amd/psb/util.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)

</details>



This page covers advanced implementation details and techniques used throughout the fiano codebase. It provides an overview of four key areas: cryptographic verification for firmware authentication, binary parsing patterns for handling diverse firmware formats, testing and validation infrastructure, and development practices. For introductory material, see [Overview](#1).

The fiano project handles complex firmware formats from multiple vendors (AMD, Intel, UEFI) and must ensure correctness through cryptographic validation, robust parsing, and comprehensive testing. These advanced topics are essential for contributors who need to understand the internal architecture or extend fiano to support new firmware types.

**Sub-topics:**
- [Cryptographic Verification](#8.1) - RSA-PSS signature validation, key management, and certificate chains
- [Binary Parsing Techniques](#8.2) - Low-level parsing patterns, address translation, and error handling
- [Testing and Validation](#8.3) - Test infrastructure, fuzzing, and validation patterns
- [Contributing and Development](#8.4) - Code style, CI/CD, and development workflow

## Cryptographic Architecture Overview

The cryptographic subsystem is primarily implemented for AMD Platform Security Processor (PSP) firmware validation, representing the most complex signature verification in the codebase. The system validates firmware authenticity through a hierarchical key structure and RSA-PSS signature verification.

### Key Management System

```mermaid
graph TB
    subgraph "Key Hierarchy"
        AMDRoot["AMD Root Key<br/>(NewRootKey)"]
        KeyDB["Key Database<br/>(KeyDatabaseEntry 0x50)"]
        TokenKeys["Token Keys<br/>(NewTokenKey)"]
        OEMKey["OEM Signing Key<br/>(OEMSigningKeyEntry 0x05)"]
    end
    
    subgraph "Key Storage"
        KeySet["KeySet<br/>(keys.go:31-37)"]
        KeyData["KeyData<br/>(keys.go:81-91)"]
        KeyID["KeyID (Buf16B)<br/>(keys.go:26)"]
    end
    
    subgraph "Signature Validation"
        SignedBlob["SignedBlob<br/>(signature.go:17-30)"]
        RSAVerify["rsa.VerifyPSS<br/>(signature.go:60)"]
        HashCalc["SHA256/SHA384<br/>(signature.go:43-55)"]
    end
    
    AMDRoot -->|"self-signed"| KeySet
    KeyDB -->|"parseKeyDatabase"| KeySet
    TokenKeys -->|"validated by"| AMDRoot
    OEMKey -->|"validated by"| AMDRoot
    
    KeySet -->|"GetKey(KeyID)"| SignedBlob
    SignedBlob -->|"uses"| KeyData
    SignedBlob -->|"calls"| RSAVerify
    SignedBlob -->|"computes"| HashCalc
    
    KeyData -->|"identified by"| KeyID
```

**Key Types and Validation Flow**

Sources: [pkg/amd/psb/keys.go:1-511](), [pkg/amd/psb/keyset.go:1-215](), [pkg/amd/psb/signature.go:1-148]()

The key management system supports three key creation paths:

1. **Root Keys** - Self-signed AMD root keys loaded via `NewRootKey` [pkg/amd/psb/keys.go:267-278](). These keys have `KeyID == CertifyingKeyID` and are trusted by external validation (e.g., hash comparison with hardware-burned values).

2. **Token Keys** - Signed by another key (typically the root key), validated via `NewTokenKey` [pkg/amd/psb/keys.go:281-325](). The signature is checked during parsing.

3. **Database Keys** - Stored in the Key Database (PSP entry 0x50), parsed via `NewKeyFromDatabase` [pkg/amd/psb/keys.go:328-397](). The entire database is signed by the AMD root key.

The `KeySet` structure [pkg/amd/psb/keyset.go:32-37]() manages all keys using a map indexed by `KeyID`, enabling efficient lookup during signature validation.

### Signature Verification Process

```mermaid
graph LR
    subgraph "PSP Binary Structure"
        PSPHdr["PSPHeader<br/>(psbbinary.go:20-50)"]
        SignedData["Signed Data<br/>(header + payload)"]
        Signature["RSA Signature<br/>(at end of binary)"]
    end
    
    subgraph "Validation Process"
        ExtractSig["Extract Signature<br/>(psbbinary.go:153)"]
        ExtractData["Extract Signed Data<br/>(psbbinary.go:155)"]
        LookupKey["Lookup Signing Key<br/>(SignatureParameters)"]
        ComputeHash["Compute Hash<br/>(SHA256/SHA384)"]
        VerifyRSA["rsa.VerifyPSS<br/>(signature.go:60)"]
    end
    
    subgraph "Result"
        ValidBlob["SignedBlob<br/>(validated)"]
        SigError["SignatureCheckError<br/>(errors.go:15-36)"]
    end
    
    PSPHdr -->|"SignatureParameters"| LookupKey
    PSPHdr -->|"SizeSigned"| ExtractData
    PSPHdr -->|"SizeImage"| ExtractSig
    
    Signature --> ExtractSig
    SignedData --> ExtractData
    
    ExtractSig --> VerifyRSA
    ExtractData --> ComputeHash
    LookupKey --> VerifyRSA
    ComputeHash --> VerifyRSA
    
    VerifyRSA -->|"success"| ValidBlob
    VerifyRSA -->|"failure"| SigError
```

**Signature Validation Implementation**

Sources: [pkg/amd/psb/signature.go:1-148](), [pkg/amd/psb/psbbinary.go:1-180](), [pkg/amd/psb/errors.go:1-195]()

The signature validation process follows these steps:

1. **PSP Binary Parsing** - `newPSPBinary` [pkg/amd/psb/psbbinary.go:163-179]() parses the PSP header to extract metadata including signature location and size.

2. **Key Lookup** - The `SignatureParameters` field (offset 56 in header) contains the `KeyID` [pkg/amd/psb/psbbinary.go:105-109](). The signing key is retrieved from the `KeySet`.

3. **Data Extraction** - Based on `SizeSigned` and `SizeImage` fields, the signed data and signature are extracted [pkg/amd/psb/psbbinary.go:122-159]().

4. **Hash Computation** - Hash algorithm is selected based on key size: SHA384 for 4096-bit keys, SHA256 for 2048-bit keys [pkg/amd/psb/signature.go:45-55]().

5. **RSA-PSS Verification** - `rsa.VerifyPSS` validates the signature using the public key and computed hash [pkg/amd/psb/signature.go:60]().

If validation fails, a `SignatureCheckError` [pkg/amd/psb/errors.go:15-36]() is returned, preserving both the signing key and error context for debugging.

## Binary Parsing Architecture

Fiano implements multiple binary parsers for different firmware formats (UEFI, AMD PSP, Intel FIT, Coreboot). These parsers share common patterns for handling variable-length structures, alignment requirements, and nested hierarchies.

### Hierarchical Parsing Pattern

```mermaid
graph TB
    subgraph "UEFI Firmware Hierarchy"
        FlashImage["FlashImage<br/>(flashimage.go)"]
        BIOSRegion["BIOSRegion<br/>(biosregion.go)"]
        FirmwareVolume["FirmwareVolume<br/>(firmwarevolume.go:88-105)"]
        File["File<br/>(file.go:268-280)"]
        Section["Section<br/>(section.go:188-214)"]
    end
    
    subgraph "Parsing Functions"
        NewFV["NewFirmwareVolume<br/>(firmwarevolume.go:196-296)"]
        NewFile["NewFile<br/>(file.go:431-509)"]
        NewSection["NewSection<br/>(section.go:358-482)"]
    end
    
    subgraph "Common Patterns"
        BufRead["bytes.NewReader<br/>(binary reading)"]
        HeaderParse["binary.Read<br/>(fixed header)"]
        SizeCalc["Read3Size/ExtendedSize<br/>(size handling)"]
        BoundCheck["Boundary Validation<br/>(buffer checks)"]
        Recursion["Recursive Parsing<br/>(encapsulated)"]
    end
    
    FlashImage --> BIOSRegion
    BIOSRegion --> FirmwareVolume
    FirmwareVolume --> File
    File --> Section
    Section -->|"encapsulated"| Section
    
    NewFV --> BufRead
    NewFile --> BufRead
    NewSection --> BufRead
    
    NewFV --> HeaderParse
    NewFile --> HeaderParse
    NewSection --> HeaderParse
    
    NewFV --> SizeCalc
    NewFile --> SizeCalc
    NewSection --> SizeCalc
    
    NewFV --> BoundCheck
    NewFile --> BoundCheck
    NewSection --> BoundCheck
    
    NewSection --> Recursion
```

**Common Parsing Patterns**

Sources: [pkg/uefi/firmwarevolume.go:1-297](), [pkg/uefi/file.go:1-510](), [pkg/uefi/section.go:1-510]()

All UEFI parsers follow a consistent pattern:

1. **Fixed Header Parsing** - Use `binary.Read` to parse fixed-size headers [pkg/uefi/firmwarevolume.go:206-208](), [pkg/uefi/file.go:436-438](), [pkg/uefi/section.go:362-364]().

2. **Size Calculation** - Handle 3-byte size fields with `Read3Size` or extended 8-byte sizes [pkg/uefi/file.go:459](), [pkg/uefi/section.go:387]().

3. **Boundary Validation** - Verify buffer lengths before accessing data [pkg/uefi/firmwarevolume.go:230-233](), [pkg/uefi/file.go:462-465]().

4. **Buffer Management** - Copy buffers (unless `ReadOnly` mode) to avoid aliasing [pkg/uefi/firmwarevolume.go:256-263](), [pkg/uefi/file.go:467-474]().

5. **Recursive Parsing** - Parse child elements in loops with alignment [pkg/uefi/firmwarevolume.go:275-294](), [pkg/uefi/section.go:436-446]().

### Address Translation and Alignment

```mermaid
graph LR
    subgraph "Alignment Functions"
        Align4["Align4(offset)<br/>(uint64 → uint64)"]
        Align8["Align8(offset)<br/>(uint64 → uint64)"]
        AlignBase["Align(offset, base)<br/>(general alignment)"]
    end
    
    subgraph "Size Handling"
        Read3["Read3Size([3]uint8)<br/>(ThreeUint8 → uint64)"]
        Write3["Write3Size(uint64)<br/>(uint64 → [3]uint8)"]
        ExtSize["ExtendedSize<br/>(when size >= 0xFFFFFF)"]
    end
    
    subgraph "Address Types"
        PhysAddr["Physical Address<br/>(from firmware tables)"]
        Offset["Buffer Offset<br/>(zero-based index)"]
        Range["bytes.Range<br/>(Offset + Length)"]
    end
    
    subgraph "Boundary Checking"
        CheckBound["checkBoundaries<br/>(util.go:25-36)"]
        GetRange["GetRangeBytes<br/>(entries.go:273-279)"]
    end
    
    Align4 -.->|"section alignment"| Offset
    Align8 -.->|"file alignment"| Offset
    AlignBase -.->|"custom alignment"| Offset
    
    Read3 --> ExtSize
    Write3 --> ExtSize
    
    PhysAddr -->|"AMD PSP tables"| Range
    Range --> GetRange
    GetRange --> CheckBound
    CheckBound --> Offset
```

**Alignment and Address Translation**

Sources: [pkg/amd/psb/util.go:1-37](), [pkg/amd/psb/entries.go:273-279]()

Firmware formats require careful handling of alignment and addresses:

- **Alignment Requirements** - UEFI files use 8-byte alignment [pkg/visitors/assemble.go:88](), while sections use 4-byte alignment [pkg/visitors/assemble.go:211](). The `file.Header.Attributes.GetAlignment()` method [pkg/uefi/file.go:208-212]() returns custom alignment requirements.

- **Size Field Encoding** - Many UEFI structures use 3-byte size fields (max 16MB). When size exceeds this, extended 8-byte fields are used [pkg/uefi/file.go:445-460](), [pkg/uefi/section.go:375-388]().

- **Boundary Validation** - The `checkBoundaries` function [pkg/amd/psb/util.go:25-36]() ensures all data access is within valid ranges, preventing panics from malformed firmware.

## Error Handling Patterns

Fiano uses typed errors to provide rich context about parsing and validation failures, enabling callers to make informed decisions about error recovery.

### Structured Error Types

```mermaid
graph TB
    subgraph "Base Error Interface"
        GoError["error<br/>(Go standard)"]
    end
    
    subgraph "PSB Error Types"
        SigCheckErr["SignatureCheckError<br/>(errors.go:15-36)"]
        UnknownKeyErr["UnknownSigningKeyError<br/>(errors.go:44-60)"]
        NotFoundErr["ErrNotFound<br/>(errors.go:107-128)"]
        InvalidFmtErr["ErrInvalidFormat<br/>(errors.go:131-155)"]
    end
    
    subgraph "Error Context"
        FirmwareItem["FirmwareItem<br/>(interface{})"]
        SigningKey["signingKey *Key"]
        KeyID["keyID KeyID"]
        WrappedErr["err error<br/>(wrapped)"]
    end
    
    subgraph "Error Enhancement"
        AddItem["addFirmwareItemToError<br/>(errors.go:157-194)"]
        Unwrap["Unwrap() error<br/>(error chain)"]
    end
    
    GoError --> SigCheckErr
    GoError --> UnknownKeyErr
    GoError --> NotFoundErr
    GoError --> InvalidFmtErr
    
    SigCheckErr --> SigningKey
    SigCheckErr --> FirmwareItem
    SigCheckErr --> WrappedErr
    
    UnknownKeyErr --> KeyID
    UnknownKeyErr --> FirmwareItem
    
    NotFoundErr --> FirmwareItem
    
    InvalidFmtErr --> FirmwareItem
    InvalidFmtErr --> WrappedErr
    
    AddItem -->|"enriches"| SigCheckErr
    AddItem -->|"enriches"| UnknownKeyErr
    WrappedErr --> Unwrap
```

**Error Type Design**

Sources: [pkg/amd/psb/errors.go:1-195]()

Fiano's error types follow a consistent pattern:

1. **Context Preservation** - Each error type carries context about what failed:
   - `SignatureCheckError` includes the signing key and signed element [pkg/amd/psb/errors.go:15-36]()
   - `UnknownSigningKeyError` includes the unknown key ID [pkg/amd/psb/errors.go:44-60]()
   - `ErrNotFound` includes the missing firmware item [pkg/amd/psb/errors.go:107-128]()
   - `ErrInvalidFormat` includes the malformed item and underlying error [pkg/amd/psb/errors.go:131-155]()

2. **Error Wrapping** - Errors implement `Unwrap()` for error chain inspection [pkg/amd/psb/errors.go:29-31](), [pkg/amd/psb/errors.go:145-147]().

3. **Context Enhancement** - `addFirmwareItemToError` [pkg/amd/psb/errors.go:157-194]() enriches errors with firmware location context as they propagate up the call stack.

4. **Type Assertions** - Callers use `errors.As()` to check error types and extract context [pkg/amd/psb/psbbinary_test.go:171-172]().

**Firmware Item Tracking**

The `FirmwareItem` interface represents a location within firmware:
- `DirectoryType` - References PSP/BIOS directory tables [pkg/amd/psb/entries.go:18-75]()
- `PSPDirectoryEntryItem` - Specific PSP directory entry [pkg/amd/psb/errors.go:90-104]()
- `BIOSDirectoryEntryItem` - Specific BIOS directory entry with instance [pkg/amd/psb/errors.go:71-87]()

This enables error messages like "entry '0x12' (SMU_OFF_CHIP_FIRMWARE) of psp directory level 2" [pkg/amd/psb/errors.go:96]().

## Assembly and Reconstruction

The assembly system reconstructs firmware images from in-memory structures, handling alignment, padding, checksumming, and size calculations.

### Assembly Visitor Pattern

```mermaid
graph TB
    subgraph "Assembly Process"
        AssembleV["Assemble Visitor<br/>(assemble.go:21-29)"]
        ApplyChild["ApplyChildren<br/>(recursive assembly)"]
        VisitNode["Visit(firmware)<br/>(type switch)"]
    end
    
    subgraph "FirmwareVolume Assembly"
        FVAssemble["FV Assembly<br/>(assemble.go:56-179)"]
        FileLoop["Iterate Files"]
        CalcAlign["Calculate Alignment<br/>(file.go:208-212)"]
        InsertPad["Insert Pad Files<br/>(file.go:380-426)"]
        UpdateHdr["Update FV Header<br/>(length, checksum)"]
    end
    
    subgraph "File Assembly"
        FileAssemble["File Assembly<br/>(assemble.go:180-236)"]
        SectionLoop["Iterate Sections"]
        CalcSize["Calculate Size<br/>(SetSize)"]
        ChecksumFile["Checksum File<br/>(file.go:338-377)"]
    end
    
    subgraph "Section Assembly"
        SectAssemble["Section Assembly<br/>(assemble.go:238-332)"]
        GenHeader["Generate Header<br/>(section.go:305-344)"]
        Compress["Compress Data<br/>(if GUID-defined)"]
    end
    
    AssembleV --> ApplyChild
    ApplyChild --> VisitNode
    
    VisitNode -->|"FirmwareVolume"| FVAssemble
    VisitNode -->|"File"| FileAssemble
    VisitNode -->|"Section"| SectAssemble
    
    FVAssemble --> FileLoop
    FileLoop --> CalcAlign
    CalcAlign --> InsertPad
    InsertPad --> UpdateHdr
    
    FileAssemble --> SectionLoop
    SectionLoop --> CalcSize
    CalcSize --> ChecksumFile
    
    SectAssemble --> GenHeader
    SectAssemble --> Compress
```

**Assembly Implementation Details**

Sources: [pkg/visitors/assemble.go:1-502]()

The `Assemble` visitor reconstructs firmware through bottom-up traversal:

1. **Recursive Assembly** - Children are assembled first [pkg/visitors/assemble.go:50-52](). Sections are assembled before files, files before volumes.

2. **Size Calculation** - Each node computes its size including headers:
   - Sections use `GenSecHeader` [pkg/uefi/section.go:305-344]()
   - Files use `SetSize` [pkg/uefi/file.go:318-335]()
   - Firmware volumes update the `Length` field [pkg/visitors/assemble.go:151]()

3. **Alignment and Padding** - Files are aligned based on `Attributes.GetAlignment()` [pkg/visitors/assemble.go:90-113](). Gap padding uses `CreatePadFile` [pkg/uefi/file.go:380-426]().

4. **Checksum Updates** - File checksums are recalculated [pkg/uefi/file.go:338-377](), and firmware volume checksums are updated [pkg/visitors/assemble.go:166-175]().

5. **FFS Version Selection** - If any file or section exceeds 16MB, the firmware volume switches to FFS3 format [pkg/visitors/assemble.go:156-162]().

## Testing Infrastructure Overview

Fiano's test suite validates parsing, signature verification, and assembly through unit tests, integration tests, and example firmware samples.

### Test Structure

```mermaid
graph LR
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>(*_test.go)"]
        Integration["Integration Tests<br/>(full firmware)"]
        Examples["Example Data<br/>(embedded samples)"]
    end
    
    subgraph "PSB Test Suite"
        KeyTests["Key Tests<br/>(keys_test.go)"]
        BinaryTests["Binary Tests<br/>(psbbinary_test.go)"]
        SigTests["Signature Tests<br/>(validation)"]
    end
    
    subgraph "Test Data"
        CompressedFW["Compressed Firmware<br/>(zstd compressed)"]
        SampleKeys["Sample Keys<br/>(root, OEM, DB)"]
        Signatures["Sample Signatures"]
    end
    
    subgraph "Validation Patterns"
        ValidatePos["Positive Validation<br/>(correct signatures)"]
        ValidateNeg["Negative Validation<br/>(corrupted data)"]
        ErrorCheck["Error Type Checks<br/>(errors.As)"]
    end
    
    UnitTests --> KeyTests
    UnitTests --> BinaryTests
    
    Integration --> BinaryTests
    
    KeyTests --> SampleKeys
    BinaryTests --> CompressedFW
    SigTests --> Signatures
    
    BinaryTests --> ValidatePos
    BinaryTests --> ValidateNeg
    ValidateNeg --> ErrorCheck
```

**Testing Patterns**

Sources: [pkg/amd/psb/keys_test.go:1-150](), [pkg/amd/psb/psbbinary_test.go:1-299]()

Key testing patterns include:

1. **Embedded Test Data** - Sample firmware is compressed with zstd and embedded in test files [pkg/amd/psb/psbbinary_test.go:42-52](). This enables reproducible tests without external dependencies.

2. **Signature Validation Tests**:
   - **Positive Tests** - Validate correct signatures [pkg/amd/psb/psbbinary_test.go:122-142]()
   - **Negative Tests** - Corrupt data and verify error detection [pkg/amd/psb/psbbinary_test.go:144-177]()
   - **Unknown Key Tests** - Modify key IDs to test error handling [pkg/amd/psb/psbbinary_test.go:179-214]()

3. **Error Type Assertions** - Tests use `errors.As()` to verify correct error types are returned [pkg/amd/psb/psbbinary_test.go:171-172]().

4. **Hash Verification** - Expected SHA256 hashes validate extracted data [pkg/amd/psb/psbbinary_test.go:25-32](), [pkg/amd/psb/psbbinary_test.go:111-112]().

## Development Patterns Summary

Key development patterns used throughout fiano:

1. **Visitor Pattern** - All firmware manipulation uses the visitor pattern [pkg/visitors/assemble.go:21-34](). This enables modular operations without modifying firmware structures.

2. **Buffer Management** - Each firmware node maintains its own buffer via `Buf()` and `SetBuf()` methods [pkg/uefi/firmwarevolume.go:107-117](). This supports both read-only and mutable modes.

3. **Type-Safe Enums** - Firmware types use typed constants with string mappings [pkg/uefi/section.go:28-75](). This provides type safety and human-readable output.

4. **Progressive Parsing** - Parsers validate data incrementally, stopping at the first error. This prevents cascading failures from malformed firmware.

5. **Context-Rich Errors** - All errors include context about what failed and where [pkg/amd/psb/errors.go:1-195](). This supports debugging without reproducing failures.

For implementation details of each area, see the sub-pages:
- [Cryptographic Verification](#8.1) - Complete signature validation implementation
- [Binary Parsing Techniques](#8.2) - Detailed parsing patterns and utilities
- [Testing and Validation](#8.3) - Comprehensive test infrastructure
- [Contributing and Development](#8.4) - Development workflow and guidelines

---

