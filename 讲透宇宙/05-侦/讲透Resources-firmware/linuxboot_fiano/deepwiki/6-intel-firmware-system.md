<!-- source: DeepWiki mcp.deepwiki.com · repo linuxboot/fiano · page 6 Intel Firmware System · fetched 2026-11-16 -->

# Intel Firmware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [pkg/cbfs/file.go](pkg/cbfs/file.go)
- [pkg/cbfs/image.go](pkg/cbfs/image.go)
- [pkg/cbfs/image_test.go](pkg/cbfs/image_test.go)
- [pkg/cbfs/payload.go](pkg/cbfs/payload.go)
- [pkg/cbfs/stage.go](pkg/cbfs/stage.go)
- [pkg/cbfs/testdata/coreboot.rom](pkg/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/types.go](pkg/cbfs/types.go)
- [pkg/intel/metadata/bg/key_signature.go](pkg/intel/metadata/bg/key_signature.go)
- [pkg/intel/metadata/fit/calc_offset.go](pkg/intel/metadata/fit/calc_offset.go)
- [pkg/intel/metadata/fit/check/bounds.go](pkg/intel/metadata/fit/check/bounds.go)
- [pkg/intel/metadata/fit/check/errors.go](pkg/intel/metadata/fit/check/errors.go)
- [pkg/intel/metadata/fit/entry.go](pkg/intel/metadata/fit/entry.go)
- [pkg/intel/metadata/fit/entry_headers.go](pkg/intel/metadata/fit/entry_headers.go)
- [pkg/intel/metadata/fit/entry_type.go](pkg/intel/metadata/fit/entry_type.go)
- [pkg/intel/metadata/fit/get_entries.go](pkg/intel/metadata/fit/get_entries.go)
- [pkg/intel/metadata/fit/table.go](pkg/intel/metadata/fit/table.go)
- [pkg/intel/microcode/microcode.go](pkg/intel/microcode/microcode.go)
- [pkg/intel/microcode/microcode_test.go](pkg/intel/microcode/microcode_test.go)

</details>



## Purpose and Scope

The Intel Firmware System provides parsing, validation, and manipulation capabilities for Intel-specific firmware components. This includes the **Firmware Interface Table (FIT)**, **Intel microcode updates**, and **Boot Guard** security components. These components are embedded within UEFI firmware images and provide CPU initialization, security attestation, and platform boot configuration.

For UEFI firmware structure and parsing, see [UEFI Firmware System](#3). For Coreboot firmware, see [Coreboot Firmware System](#7).

Sources: [pkg/intel/metadata/fit/entry.go:1-305](), [pkg/intel/metadata/fit/table.go:1-273](), [pkg/intel/microcode/microcode.go:1-168]()

---

## Firmware Interface Table (FIT)

### Overview

The Firmware Interface Table (FIT) is Intel's standardized table-based mechanism for discovering and locating firmware components within a flash image. The FIT contains metadata entries (headers) that point to various firmware components such as microcode updates, Authenticated Code Modules (ACMs), policy records, and boot manifests.

The FIT is located via a **FIT pointer** stored at a fixed offset from the end of the firmware image. Each entry in the FIT describes a component's type, location (physical address), size, version, and checksum.

Sources: [pkg/intel/metadata/fit/table.go:19-273](), [pkg/intel/metadata/fit/entry.go:19-304]()

### FIT Location and Pointer Structure

```mermaid
graph TB
    subgraph "Firmware Image Layout"
        START["Image Start<br/>(Offset 0x00)"]
        DATA["Firmware Data<br/>(UEFI/BIOS regions)"]
        FIT_TABLE["FIT Table<br/>(Headers only)"]
        MORE_DATA["More Firmware Data"]
        FIT_PTR["FIT Pointer<br/>(8 bytes at -0x40)"]
        IMAGE_END["Image End"]
    end
    
    START --> DATA
    DATA --> FIT_TABLE
    FIT_TABLE --> MORE_DATA
    MORE_DATA --> FIT_PTR
    FIT_PTR --> IMAGE_END
    
    FIT_PTR -.points to.-> FIT_TABLE
    
    subgraph "FIT Table Structure"
        HDR_ENTRY["EntryHeaders[0]<br/>FIT Header Entry<br/>Magic: '_FIT_   '"]
        ENTRY1["EntryHeaders[1]<br/>Microcode Entry"]
        ENTRY2["EntryHeaders[2]<br/>SACM Entry"]
        ENTRYN["EntryHeaders[n]<br/>..."]
    end
    
    FIT_TABLE -.contains.-> HDR_ENTRY
    HDR_ENTRY --> ENTRY1
    ENTRY1 --> ENTRY2
    ENTRY2 --> ENTRYN
```

**FIT Pointer Location**: The FIT pointer is located at offset `-0x40` (64 bytes) from the end of the firmware image. It is an 8-byte value containing the **physical address** of the FIT table.

**Physical Address Mapping**: Intel firmware uses physical addresses (mapped from SPI flash) rather than file offsets. The base physical address is `0x100000000`. To convert between physical addresses and file offsets:

```
PhysicalAddress = 0x100000000 - ImageSize + FileOffset
FileOffset = PhysicalAddress - (0x100000000 - ImageSize)
```

Sources: [pkg/intel/metadata/fit/table.go:132-247](), [pkg/intel/metadata/fit/calc_offset.go:1-46](), [pkg/intel/metadata/fit/consts/consts.go]() (referenced)

### FIT Entry Structure

```mermaid
graph LR
    subgraph "EntryHeaders (16 bytes)"
        ADDR["Address<br/>(uint64)<br/>Physical address"]
        SIZE["Size<br/>(Uint24)<br/>Size in multiples of 16"]
        RSVD["Reserved<br/>(uint8)"]
        VER["Version<br/>(uint16)<br/>BCD format"]
        TYPE["Type & CV Bit<br/>(uint8)"]
        CHKSUM["Checksum<br/>(uint8)"]
    end
    
    ADDR --> SIZE
    SIZE --> RSVD
    RSVD --> VER
    VER --> TYPE
    TYPE --> CHKSUM
    
    subgraph "Entry (Full)"
        ENTRY_HDR["EntryHeaders"]
        ENTRY_DATA["DataSegmentBytes<br/>([]byte)<br/>Referenced data"]
    end
    
    ENTRY_HDR --> ENTRY_DATA
```

The `EntryHeaders` structure contains the metadata for each FIT entry:

- **Address** (`Address64`): Physical address pointing to the component's data segment
- **Size** (`Uint24`): Size of the data segment in multiples of 16 bytes (must be left-shifted by 4)
- **Version** (`EntryVersion`): BCD-encoded version (major.minor)
- **Type & C_V bit** (`TypeAndIsChecksumValid`): 7-bit entry type + 1-bit checksum valid flag
- **Checksum** (`uint8`): Calculated checksum of the entry headers

Sources: [pkg/intel/metadata/fit/entry_headers.go:17-387]()

### Entry Types and Registry

The FIT supports multiple entry types identified by 7-bit type codes:

| Type Code | Entry Type | Description |
|-----------|------------|-------------|
| `0x00` | FIT Header Entry | First entry describing the table itself |
| `0x01` | Microcode Update Entry | Intel CPU microcode updates |
| `0x02` | Startup AC Module | Startup Authenticated Code Module (ACM) |
| `0x03` | Diagnostic AC Module | Diagnostic ACM for platform validation |
| `0x07` | BIOS Startup Module | Initial BIOS code executed at reset |
| `0x08` | TPM Policy Record | Trusted Platform Module policy |
| `0x09` | BIOS Policy Record | BIOS configuration policy |
| `0x0A` | TXT Policy Record | Intel Trusted Execution Technology policy |
| `0x0B` | Key Manifest Record | Boot Guard key manifest |
| `0x0C` | Boot Policy Manifest | Boot Guard boot policy manifest |
| `0x10` | CSE Secure Boot | Converged Security Engine secure boot |
| `0x2D` | Feature Policy Delivery | Feature configuration policy |
| `0x2F` | JMP Debug Policy | Joint JTAG/Debug policy |
| `0x7F` | Skip | Unused/skip entry |

Entry types are registered using the `RegisterEntryType` function, which maps type codes to Go types implementing the `Entry` interface.

Sources: [pkg/intel/metadata/fit/entry_type.go:1-115]()

### Parsing FIT Tables

```mermaid
graph TB
    FIRMWARE["Firmware Image<br/>([]byte or io.ReadSeeker)"]
    
    GET_TABLE["GetTableFrom()<br/>pkg/intel/metadata/fit/table.go"]
    FIND_PTR["GetHeadersTableRangeFrom()<br/>Find FIT pointer at -0x40"]
    READ_PTR["Read 8-byte pointer value"]
    CALC_OFFSET["CalculateTailOffsetFromPhysAddr()<br/>Convert physaddr to offset"]
    READ_HDR0["Read first EntryHeaders<br/>Validate '_FIT_   ' magic"]
    CALC_SIZE["Get table size from first entry"]
    READ_TABLE["Read all EntryHeaders<br/>(size * 16 bytes)"]
    PARSE["ParseTable()<br/>Create Table"]
    
    GET_ENTRIES["GetEntriesFrom()<br/>pkg/intel/metadata/fit/get_entries.go"]
    NEW_ENTRY["NewEntry()<br/>For each EntryHeaders"]
    READ_DATA["entryInitDataSegmentBytes()<br/>Read data segment"]
    ENTRIES["Entries<br/>([]Entry)"]
    
    FIRMWARE --> GET_TABLE
    GET_TABLE --> FIND_PTR
    FIND_PTR --> READ_PTR
    READ_PTR --> CALC_OFFSET
    CALC_OFFSET --> READ_HDR0
    READ_HDR0 --> CALC_SIZE
    CALC_SIZE --> READ_TABLE
    READ_TABLE --> PARSE
    
    PARSE --> GET_ENTRIES
    GET_ENTRIES --> NEW_ENTRY
    NEW_ENTRY --> READ_DATA
    READ_DATA --> ENTRIES
```

**Key Functions**:

- `GetTableFrom(io.ReadSeeker)` - Returns the FIT headers table ([pkg/intel/metadata/fit/table.go:255-272]())
- `GetHeadersTableRangeFrom(io.ReadSeeker)` - Locates the FIT table boundaries ([pkg/intel/metadata/fit/table.go:141-247]())
- `GetEntriesFrom(io.ReadSeeker)` - Returns fully parsed FIT entries with data ([pkg/intel/metadata/fit/get_entries.go:19-27]())
- `NewEntry(*EntryHeaders, io.ReadSeeker)` - Creates a full Entry from headers ([pkg/intel/metadata/fit/entry.go:290-304]())

The parsing process:
1. Locate FIT pointer at offset `-0x40` from image end
2. Read the 8-byte physical address pointer
3. Convert physical address to file offset using `CalculateTailOffsetFromPhysAddr`
4. Read first `EntryHeaders` and validate `_FIT_   ` magic in the Address field
5. Extract table size (number of entries) from first entry's Size field
6. Read all entry headers (16 bytes each)
7. For each entry, read the associated data segment from the address specified in the headers

Sources: [pkg/intel/metadata/fit/table.go:255-272](), [pkg/intel/metadata/fit/get_entries.go:14-27](), [pkg/intel/metadata/fit/entry.go:269-304]()

### Injecting and Modifying FIT

The `Entries` type provides methods for recalculating metadata and injecting modified FIT tables back into firmware images:

**Workflow**:
```mermaid
graph LR
    ENTRIES["Entries<br/>(modified entries)"]
    RECALC["RecalculateHeaders()<br/>Fix checksums, sizes"]
    INJECT["InjectTo(io.WriteSeeker)<br/>Write to firmware"]
    
    subgraph "Injection Steps"
        PTR["Write FIT pointer<br/>at -0x40 offset"]
        HDRS["Write all EntryHeaders<br/>at specified offset"]
        DATA["Write data segments<br/>at Address locations"]
    end
    
    ENTRIES --> RECALC
    RECALC --> INJECT
    INJECT --> PTR
    PTR --> HDRS
    HDRS --> DATA
```

**Key Functions**:
- `RecalculateHeaders()` - Updates checksums, sizes, and entry counts ([pkg/intel/metadata/fit/entry.go:91-112]())
- `Inject([]byte, uint64)` - Writes FIT to byte slice ([pkg/intel/metadata/fit/entry.go:155-157]())
- `InjectTo(io.WriteSeeker, uint64)` - Writes FIT to WriteSeeker ([pkg/intel/metadata/fit/entry.go:160-202]())

The injection process writes:
1. The FIT pointer at `-consts.FITPointerOffset` from the end
2. The entry headers table at the specified `headersOffset`
3. Each entry's data segment at the offset corresponding to its Address field

Sources: [pkg/intel/metadata/fit/entry.go:91-202]()

---

## Intel Microcode Updates

### Overview

Intel microcode updates are binary patches loaded by the BIOS/firmware to update the CPU's internal microcode. These updates fix CPU errata, add new features, and address security vulnerabilities. Microcode updates are typically stored as FIT entries (type `0x01`) or embedded directly in UEFI firmware volumes.

Sources: [pkg/intel/microcode/microcode.go:1-168]()

### Microcode Structure

```mermaid
graph TB
    subgraph "Microcode Binary Layout"
        HDR["Header<br/>(48 bytes)"]
        DATA["Data<br/>(variable size)"]
        EXT_HDR["ExtendedSigTable<br/>(optional, 20 bytes)"]
        EXT_SIG["ExtendedSignatures[]<br/>(optional, 12 bytes each)"]
    end
    
    HDR --> DATA
    DATA --> EXT_HDR
    EXT_HDR --> EXT_SIG
    
    subgraph "Header Fields"
        VER["Version (0x1)"]
        REV["Revision"]
        DATE["Date (BCD: MMDDYYYY)"]
        PSIG["ProcessorSignature"]
        CHKSUM["Checksum"]
        LREV["LoaderRevision (0x1)"]
        PFLAGS["ProcessorFlags"]
        DSIZE["DataSize (0=2000)"]
        TSIZE["TotalSize (0=2048)"]
    end
    
    subgraph "ExtendedSignature Fields"
        ESIG["Signature"]
        EPFLAGS["ProcessorFlags"]
        ECHKSUM["Checksum"]
    end
```

**Microcode Structure**:
- `Header` (48 bytes): Metadata including version, revision, date, processor signature, and sizes
- `Data` (variable): Actual microcode binary data (default 2000 bytes if DataSize=0)
- `ExtendedSigTable` (20 bytes, optional): Header for extended signatures
- `ExtendedSignatures` (12 bytes each, optional): Additional processor signatures this update applies to

**Header Fields**:
- **HeaderVersion**: Must be `0x1`
- **HeaderRevision**: Microcode revision number
- **HeaderDate**: BCD-encoded date (MMDDYYYY format)
- **HeaderProcessorSignature**: CPUID signature (family/model/stepping)
- **HeaderProcessorFlags**: Platform ID bits
- **HeaderDataSize**: Size of data section (0 means 2000 bytes)
- **HeaderTotalSize**: Total update size (0 means 2048 bytes)

**Extended Signatures**: Allow a single microcode update to apply to multiple processor models with different CPUID signatures but requiring the same patch.

Sources: [pkg/intel/microcode/microcode.go:19-82]()

### Parsing Microcode

```mermaid
graph TB
    READER["io.Reader<br/>(microcode binary)"]
    PARSE["ParseIntelMicrocode()"]
    
    READ_HDR["Read Header<br/>(48 bytes)"]
    VALIDATE["Validate version,<br/>sizes, alignment"]
    READ_DATA["Read Data<br/>(DataSize bytes)"]
    CALC_CHKSUM1["Calculate checksum<br/>(header + data)"]
    CHECK_EXT["Check if<br/>ExtendedSigTable present"]
    READ_EXT_HDR["Read ExtendedSigTable<br/>(20 bytes)"]
    READ_EXT_SIGS["Read ExtendedSignatures[]<br/>(Count * 12 bytes)"]
    CALC_CHKSUM2["Calculate checksum<br/>(ext table + sigs)"]
    RESULT["*Microcode"]
    
    READER --> PARSE
    PARSE --> READ_HDR
    READ_HDR --> VALIDATE
    VALIDATE --> READ_DATA
    READ_DATA --> CALC_CHKSUM1
    CALC_CHKSUM1 --> CHECK_EXT
    CHECK_EXT -->|"TotalSize > DataSize+48"| READ_EXT_HDR
    CHECK_EXT -->|"No ext table"| RESULT
    READ_EXT_HDR --> READ_EXT_SIGS
    READ_EXT_SIGS --> CALC_CHKSUM2
    CALC_CHKSUM2 --> RESULT
```

**Parsing Function**: `ParseIntelMicrocode(io.Reader)` ([pkg/intel/microcode/microcode.go:85-167]())

**Parsing Steps**:
1. Read 48-byte header using `binary.Read`
2. Validate header fields:
   - Version and LoaderRevision must be `0x1`
   - TotalSize >= DataSize + 48
   - DataSize and TotalSize must be 4-byte aligned
3. Read data section (DataSize bytes, default 2000 if 0)
4. Calculate and verify checksum (sum of all uint32 values must be 0)
5. If TotalSize indicates extended signatures exist:
   - Read ExtendedSigTable (20 bytes)
   - Read ExtendedSignatures (Count * 12 bytes)
   - Calculate and verify extended table checksum

**Checksum Calculation**: Sum all uint32 values in little-endian format. Valid microcode has checksum = 0.

Sources: [pkg/intel/microcode/microcode.go:85-167](), [pkg/intel/microcode/microcode_test.go:12-168]()

### Microcode Update Identification

```go
// Example: Identifying applicable microcode
// HeaderProcessorSignature format: 0xFFFFFF
//   Family = (sig >> 8) & 0xF
//   Model = (sig >> 4) & 0xF  (extended model in bits 19:16)
//   Stepping = sig & 0xF
//
// HeaderProcessorFlags: Bitmap of platform IDs (bit 0-7)
```

The microcode update applies to a CPU if:
1. The CPU's CPUID signature matches `HeaderProcessorSignature` OR one of the `ExtendedSignatures[i].Signature` values
2. The platform ID bit is set in the corresponding `ProcessorFlags` field

Sources: [pkg/intel/microcode/microcode.go:26-60]()

---

## Boot Guard

### Overview

Intel Boot Guard is a hardware-based security technology that verifies the integrity of the BIOS/firmware during boot using cryptographic signatures. Boot Guard uses FIT entries to store key manifests and boot policy manifests, which contain public keys and signed measurements of firmware components.

The `KeySignature` structure in the Boot Guard package provides signature generation and verification functionality.

Sources: [pkg/intel/metadata/bg/key_signature.go:1-82]()

### Key Signature Structure

```mermaid
graph LR
    subgraph "KeySignature"
        VER["Version<br/>(0x10)"]
        KEY["Key<br/>(public key)"]
        SIG["Signature<br/>(cryptographic signature)"]
    end
    
    VER --> KEY
    KEY --> SIG
    
    subgraph "Verification Flow"
        SIGNED_DATA["Signed Data<br/>(firmware component)"]
        EXTRACT_SIG["SignatureData()"]
        EXTRACT_KEY["PubKey()"]
        VERIFY["Verify(pubKey, signedData)"]
        RESULT["Success/Error"]
    end
    
    SIG --> EXTRACT_SIG
    KEY --> EXTRACT_KEY
    SIGNED_DATA --> VERIFY
    EXTRACT_SIG --> VERIFY
    EXTRACT_KEY --> VERIFY
    VERIFY --> RESULT
```

**KeySignature Components**:
- **Version**: Always `0x10` for current Boot Guard specification
- **Key**: Public key (RSA or ECDSA) used for verification
- **Signature**: Cryptographic signature over the signed data

**Key Operations**:
- `Verify(signedData []byte)` - Verifies the signature against signed data ([pkg/intel/metadata/bg/key_signature.go:22-36]())
- `SetSignature(signAlgo, privKey, signedData)` - Generates and sets a signature ([pkg/intel/metadata/bg/key_signature.go:43-51]())
- `SetSignatureAuto(privKey, signedData)` - Auto-detects algorithm from key type ([pkg/intel/metadata/bg/key_signature.go:58-66]())

The verification process:
1. Extract signature data using `Signature.SignatureData()`
2. Extract public key using `Key.PubKey()`
3. Call `Verify()` on the signature with the public key and signed data
4. Returns error if verification fails

Sources: [pkg/intel/metadata/bg/key_signature.go:1-82]()

---

## Address Translation and Physical Mapping

### Physical Address Calculation

Intel firmware uses **physical addresses** rather than file offsets. These addresses represent the memory-mapped location of the SPI flash chip in the CPU's address space. The standard base physical address is `0x100000000` (4GB).

```mermaid
graph TB
    subgraph "Address Space Mapping"
        BASE["BasePhysAddr<br/>0x100000000<br/>(4 GB)"]
        START_ADDR["Firmware Start Address<br/>BasePhysAddr - ImageSize"]
        PHYS_ADDR["Component Physical Address<br/>StartAddr + FileOffset"]
    end
    
    BASE --> START_ADDR
    START_ADDR --> PHYS_ADDR
    
    subgraph "Conversion Functions"
        F1["CalculatePhysAddrFromOffset()<br/>offset, imageSize → physAddr"]
        F2["CalculateOffsetFromPhysAddr()<br/>physAddr, imageSize → offset"]
        F3["CalculateTailOffsetFromPhysAddr()<br/>physAddr → offset from end"]
    end
```

**Address Conversion Functions**:

| Function | Input | Output | Formula |
|----------|-------|--------|---------|
| `CalculatePhysAddrFromOffset` | offset, imageSize | physAddr | `(0x100000000 - imageSize) + offset` |
| `CalculateOffsetFromPhysAddr` | physAddr, imageSize | offset | `physAddr - (0x100000000 - imageSize)` |
| `CalculateTailOffsetFromPhysAddr` | physAddr | offset from end | `0x100000000 - physAddr` |

**Example** (2MB image):
```
ImageSize = 0x200000 (2MB)
StartAddr = 0x100000000 - 0x200000 = 0xFFE00000

Component at file offset 0x1BB0000:
PhysAddr = 0xFFE00000 + 0x1BB0000 = 0xFFBB0000

FIT pointer value 0xFFBB0000:
Offset from end = 0x100000000 - 0xFFBB0000 = 0x450000
File offset = 0x200000 - 0x450000 = 0x1BB0000
```

Sources: [pkg/intel/metadata/fit/calc_offset.go:1-46](), [pkg/intel/metadata/fit/entry_headers.go:148-170]()

### Bounds Checking

The `check` package provides boundary validation for address ranges:

**Error Types**:
- `ErrStartLessThanZero` - Start index is negative
- `ErrEndLessThanStart` - End index is less than start index
- `ErrEndGreaterThanLength` - End index exceeds data length

**Function**: `BytesRange(length, startIdx, endIdx)` validates that `0 <= startIdx <= endIdx < length`

Sources: [pkg/intel/metadata/fit/check/bounds.go:1-34](), [pkg/intel/metadata/fit/check/errors.go:1-41]()

---

## Integration with UEFI Firmware

Intel FIT entries and microcode updates can be embedded within UEFI firmware images:

1. **Microcode in Sections**: Intel microcode updates may be stored as RAW sections within UEFI FFS files ([Diagram 1, "UEFI Integration" box]())
2. **FIT Pointer in Flash**: The FIT pointer is written to the flash descriptor region at a fixed offset ([Diagram 1, "Flash Image Integration" box]())
3. **ACM in BIOS Region**: Authenticated Code Modules referenced by FIT are typically stored in the BIOS region

For details on UEFI firmware structure and how Intel components integrate with firmware volumes, see [UEFI Firmware System](#3).

Sources: High-level architecture diagrams (Diagram 4)

---

