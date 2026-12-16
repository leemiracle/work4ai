<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 9 Version Compatibility · fetched 2026-11-16 -->

# Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main_test.go](main_test.go)
- [objfile/internals.go](objfile/internals.go)

</details>



This page documents GoReSym's support across different Go compiler versions, from Go 1.2 through Go 1.24. It explains what metadata can be extracted from each version, how version detection works, and the structural changes in Go runtime internals that require version-specific parsing logic. For information about specific runtime structure definitions, see [Runtime Structure Definitions](#8.1). For details on pclntab format changes, see [pclntab Format Evolution](#8.2).

## Supported Version Range

GoReSym supports Go binaries compiled with versions **1.2 through 1.24**, with varying levels of metadata extraction capability depending on the Go version used to compile the binary.

```mermaid
graph LR
    subgraph "Full Support: Go 1.7+"
        V17["Go 1.7-1.15"]
        V116["Go 1.16-1.17"]
        V118["Go 1.18-1.19"]
        V120["Go 1.20"]
        V121["Go 1.21+"]
        V124["Go 1.24"]
    end
    
    subgraph "Partial Support: Go 1.2-1.6"
        V12["Go 1.2-1.4<br/>pclntab only"]
        V15["Go 1.5-1.6<br/>No interfaces"]
    end
    
    V12 --> V15
    V15 --> V17
    V17 --> V116
    V116 --> V118
    V118 --> V120
    V120 --> V121
    V121 --> V124
    
    Unsupported["Go < 1.2<br/>Not Supported"]
    
    Unsupported -.->|"Type extraction<br/>impossible"| V12
```

**Sources:** [README.md:83-93](), [main_test.go:14]()

## Feature Availability by Version

The following table shows what metadata GoReSym can extract from binaries compiled with different Go versions:

| Go Version | pclntab Parsing | moduledata Location | Type Extraction | Interface Recovery | Notes |
|------------|----------------|---------------------|-----------------|-------------------|-------|
| < 1.2 | ❌ | ❌ | ❌ | ❌ | Not supported |
| 1.2 - 1.4 | ✅ | ✅ | ❌ | ❌ | Functions and files only |
| 1.5 - 1.6 | ✅ | ✅ | ✅ | ❌ | Types available, no interfaces |
| 1.7 - 1.15 | ✅ | ✅ | ✅ | ✅ | Full metadata support |
| 1.16 - 1.17 | ✅ | ✅ | ✅ | ✅ | New moduledata layout |
| 1.18 - 1.19 | ✅ | ✅ | ✅ | ✅ | New pclntab magic, 32-bit offsets |
| 1.20 | ✅ | ✅ | ✅ | ✅ | New pclntab magic, ABIType |
| 1.21+ | ✅ | ✅ | ✅ | ✅ | InitTasks field added |
| 1.24 | ✅ | ✅ | ✅ | ✅ | Latest supported version |

The limitation for Go 1.2-1.4 exists because the `moduledata` structure did not include type information (`Types`, `Etypes`, `Typelinks` fields) until Go 1.5. For Go 1.5-1.6, the `Itablinks` field was not yet present, preventing interface metadata recovery.

**Sources:** [README.md:83-93](), [main_test.go:50-85](), [objfile/internals.go:134-221]()

## pclntab Magic Byte Evolution

The PC-line table (`pclntab`) begins with a magic number that identifies its format version. GoReSym detects the Go version by examining this magic:

```mermaid
graph TB
    Binary["Binary Loaded"]
    
    Binary --> MagicRead["Read Magic Bytes<br/>at pclntab start"]
    
    MagicRead --> Magic12{Magic Value?}
    
    Magic12 -->|"0xFFFFFFFB"| Go12["Go 1.2 - 1.15<br/>pclntab 1.2 format"]
    Magic12 -->|"0xFFFFFFFA"| Go116["Go 1.16 - 1.17<br/>pclntab 1.16 format"]
    Magic12 -->|"0xFFFFFFF0"| Go118["Go 1.18 - 1.19<br/>pclntab 1.18 format"]
    Magic12 -->|"0xFFFFFFF1"| Go120["Go 1.20+<br/>pclntab 1.20 format"]
    
    Go12 --> Struct12["Use ModuleData12 variants<br/>FuncTab12_116<br/>Rtype15/16/17"]
    Go116 --> Struct116["Use ModuleData116<br/>FuncTab12_116<br/>Rtype114_115_116_117_118"]
    Go118 --> Struct118["Use ModuleData118<br/>FuncTab118<br/>Rtype114_115_116_117_118"]
    Go120 --> Struct120["Use ModuleData120/121<br/>FuncTab118<br/>ABIType"]
```

**Magic Value Mapping:**
- `0xFFFFFFFB`: Go 1.2 through 1.15 (pclntab version 1.2)
- `0xFFFFFFFA`: Go 1.16 through 1.17 (pclntab version 1.16)
- `0xFFFFFFF0`: Go 1.18 through 1.19 (pclntab version 1.18)
- `0xFFFFFFF1`: Go 1.20 through 1.24 (pclntab version 1.20)

**Sources:** [README.md:93](), [README.md:108]()

## ModuleData Structure Evolution

The `moduledata` structure has evolved significantly across Go versions. GoReSym maintains separate structure definitions for each major variant:

```mermaid
graph TB
    subgraph "Go 1.5-1.6: ModuleData12_r15_r16"
        MD15["No Types/Etypes fields<br/>No Itablinks<br/>LegacyTypes slice only"]
    end
    
    subgraph "Go 1.7: ModuleData12_r17"
        MD17["Types/Etypes added<br/>Itablinks added<br/>Typemap added"]
    end
    
    subgraph "Go 1.8-1.15: ModuleData12"
        MD18["Textsectmap added<br/>Ptab added<br/>Hasmain/Badload added"]
    end
    
    subgraph "Go 1.16-1.17: ModuleData116"
        MD116["PcHeader field added<br/>Funcnametab/Cutab added<br/>Pctab slice added"]
    end
    
    subgraph "Go 1.18-1.19: ModuleData118"
        MD118["Rodata field added<br/>Gofunc field added"]
    end
    
    subgraph "Go 1.20: ModuleData120"
        MD120["Covctrs/Ecovctrs added<br/>Coverage support"]
    end
    
    subgraph "Go 1.21+: ModuleData121"
        MD121["InitTasks slice added"]
    end
    
    MD15 --> MD17
    MD17 --> MD18
    MD18 --> MD116
    MD116 --> MD118
    MD118 --> MD120
    MD120 --> MD121
```

**Key Structure Definitions:**

| Structure | Go Versions | Key Fields | Purpose |
|-----------|-------------|-----------|---------|
| `ModuleData12_r15_r16_{64,32}` | 1.5-1.6 | No Types/Etypes, no Itablinks | Legacy type storage via slice |
| `ModuleData12_r17_{64,32}` | 1.7 | Types, Etypes, Itablinks, Typemap | Modern type storage introduced |
| `ModuleData12_{64,32}` | 1.8-1.15 | + Textsectmap, Ptab, Hasmain | Multi-text-section support |
| `ModuleData116_{64,32}` | 1.16-1.17 | + PcHeader, Funcnametab, Cutab | Separate pclntab header |
| `ModuleData118_{64,32}` | 1.18-1.19 | + Rodata, Gofunc | Additional section tracking |
| `ModuleData120_{64,32}` | 1.20 | + Covctrs, Ecovctrs | Code coverage support |
| `ModuleData121_{64,32}` | 1.21+ | + InitTasks | Initialization task tracking |

Each structure has both 64-bit and 32-bit variants to support different pointer sizes.

**Sources:** [objfile/internals.go:134-886]()

## Type System (Rtype) Evolution

The `rtype` structure (runtime type descriptor) has undergone several significant changes:

```mermaid
graph TB
    subgraph "Go 1.5: Rtype15"
        R15["Direct pointer fields<br/>UncommonType embedded<br/>Zero field present<br/>Str is pointer"]
    end
    
    subgraph "Go 1.6: Rtype16"
        R16["Zero field removed<br/>Still uses pointers<br/>Pre-nameOff era"]
    end
    
    subgraph "Go 1.7-1.13: Rtype17_18_19_110_111_112_113"
        R17["nameOff/typeOff introduced<br/>Tflag field added<br/>Str is offset not pointer<br/>Alg field retained"]
    end
    
    subgraph "Go 1.14-1.18: Rtype114_115_116_117_118"
        R114["Equal function pointer added<br/>Alg field removed<br/>Field reordering"]
    end
    
    subgraph "Go 1.20+: ABIType"
        R120["Mirrors internal/abi.Type<br/>rtype is pointer to ABIType<br/>Unified with internal ABI"]
    end
    
    R15 --> R16
    R16 --> R17
    R17 --> R114
    R114 --> R120
```

**Rtype Structure Variants:**

| Structure | Go Versions | Str Field Type | Key Changes |
|-----------|-------------|----------------|-------------|
| `Rtype15_{64,32}` | 1.5 | `pvoid` (pointer) | Direct pointers, UncommonType embedded |
| `Rtype16_{64,32}` | 1.6 | `pvoid` (pointer) | Zero field removed |
| `Rtype17_18_19_110_111_112_113_{64,32}` | 1.7-1.13 | `nameOff` (offset) | Offset-based addressing, tflag added |
| `Rtype114_115_116_117_118_{64,32}` | 1.14-1.18 | `nameOff` (offset) | Equal function pointer replaces Alg |
| `ABIType{64,32}` | 1.20+ | `nameOff` (offset) | Mirrors internal/abi.Type exactly |

The transition from direct pointers to offset-based addressing (`nameOff`, `typeOff`) in Go 1.7 was a major change that affects how type names and related types are resolved. The introduction of `ABIType` in Go 1.20 represents a unification with Go's internal ABI structures.

**Sources:** [objfile/internals.go:1056-1422]()

## FuncTab Structure Changes

The function table (`ftab`) structure changed in Go 1.18 to use 32-bit offsets:

```mermaid
graph LR
    subgraph "Go 1.2-1.16: FuncTab12_116"
        FT12["Entryoffset: pvoid64/32<br/>Funcoffset: pvoid64/32<br/>Pointer-sized fields"]
    end
    
    subgraph "Go 1.18+: FuncTab118"
        FT118["Entryoffset: uint32<br/>Funcoffset: uint32<br/>Fixed 32-bit offsets"]
    end
    
    FT12 --> FT118
```

**Impact:** In Go 1.18+, function table entries always use 32-bit offsets regardless of pointer size, reducing memory overhead on 64-bit systems.

**Sources:** [objfile/internals.go:79-131]()

## Version Detection Mechanism

GoReSym uses a multi-step process to detect the Go version:

```mermaid
graph TB
    Start["Binary Loaded"]
    
    Start --> Override{"-v flag<br/>provided?"}
    
    Override -->|Yes| UseOverride["Use provided<br/>version string"]
    Override -->|No| FindPclntab["Locate pclntab"]
    
    FindPclntab --> ReadMagic["Read magic bytes<br/>at pclntab start"]
    
    ReadMagic --> DecodeMagic{Decode Magic}
    
    DecodeMagic -->|"0xFFFFFFFB"| Ver12["Version: 1.2"]
    DecodeMagic -->|"0xFFFFFFFA"| Ver116["Version: 1.16"]
    DecodeMagic -->|"0xFFFFFFF0"| Ver118["Version: 1.18"]
    DecodeMagic -->|"0xFFFFFFF1"| Ver120["Version: 1.20"]
    
    Ver12 --> CheckBuildInfo
    Ver116 --> CheckBuildInfo
    Ver118 --> CheckBuildInfo
    Ver120 --> CheckBuildInfo
    UseOverride --> CheckBuildInfo
    
    CheckBuildInfo["Attempt to read<br/>BuildInfo for<br/>exact version"]
    
    CheckBuildInfo --> SelectStructures["Select appropriate<br/>ModuleData/Rtype variants"]
```

**Version Override Flag:**

The `-v` flag allows manual version specification when automatic detection fails (e.g., in stripped or obfuscated binaries):

```bash
GoReSym -v "1.18" -t -d /path/to/binary
```

**Warning:** Type parsing will fail if the provided version does not match the actual Go version used to compile the binary.

**Sources:** [README.md:77](), [README.md:93]()

## Version-Specific Parsing Logic

GoReSym selects the appropriate structure definitions and parsing logic based on detected version:

```mermaid
graph TB
    VersionDetected["Version Detected"]
    
    VersionDetected --> SelectModule{Select ModuleData}
    
    SelectModule -->|"1.5-1.6"| Use15["ModuleData12_r15_r16<br/>Parse LegacyTypes slice<br/>No interface support"]
    SelectModule -->|"1.7"| Use17["ModuleData12_r17<br/>Parse Types/Typelinks<br/>Parse Itablinks"]
    SelectModule -->|"1.8-1.15"| Use18["ModuleData12<br/>Include Textsectmap<br/>Full type support"]
    SelectModule -->|"1.16-1.17"| Use116["ModuleData116<br/>Use PcHeader<br/>Parse separate tables"]
    SelectModule -->|"1.18-1.19"| Use118["ModuleData118<br/>32-bit FuncTab<br/>Include Rodata"]
    SelectModule -->|"1.20"| Use120["ModuleData120<br/>Include coverage fields"]
    SelectModule -->|"1.21+"| Use121["ModuleData121<br/>Include InitTasks"]
    
    Use15 --> SelectRtype{Select Rtype}
    Use17 --> SelectRtype
    Use18 --> SelectRtype
    Use116 --> SelectRtype
    Use118 --> SelectRtype
    Use120 --> SelectRtype
    Use121 --> SelectRtype
    
    SelectRtype -->|"1.5"| Rtype15["Rtype15<br/>Direct pointers"]
    SelectRtype -->|"1.6"| Rtype16["Rtype16<br/>No Zero field"]
    SelectRtype -->|"1.7-1.13"| Rtype17["Rtype17_18_19_110_111_112_113<br/>nameOff/typeOff"]
    SelectRtype -->|"1.14-1.18"| Rtype114["Rtype114_115_116_117_118<br/>Equal function"]
    SelectRtype -->|"1.20+"| RtypeABI["ABIType<br/>internal/abi mirror"]
```

**Sources:** [objfile/internals.go:134-1422]()

## Known Limitations

### Type Extraction Before Go 1.5

**Issue:** Cannot extract type information from binaries compiled with Go versions earlier than 1.5.

**Reason:** The `moduledata` structure in Go 1.2-1.4 does not include the `Types`, `Etypes`, or `Typelinks` fields required for type recovery. The type system metadata simply does not exist in the binary format.

**Workaround:** None. Function names, file paths, and pclntab information can still be extracted.

### Interface Recovery in Go 1.5-1.6

**Issue:** Interface types cannot be recovered from Go 1.5-1.6 binaries.

**Reason:** The `Itablinks` field was added to `moduledata` in Go 1.7. Without this field, there is no reliable way to enumerate interface types.

**Test Evidence:** The test suite explicitly skips interface checks for versions 1.5 and 1.6:

```
if v != "15" && v != "16" {
    if len(data.Interfaces) == 0 {
        t.Errorf("Go %s interface parsing failed on %s: %s", v, file, err)
    }
}
```

**Sources:** [main_test.go:50-85]()

### Stripped Binaries and Version Detection

**Issue:** Version detection may fail in stripped binaries where the pclntab magic has been obfuscated.

**Workaround:** Use the `-v` flag to manually specify the Go version:

```bash
GoReSym -v "1.18" -t -d /path/to/stripped_binary
```

The version string must match the exact Go version (major.minor) used to compile the binary for accurate type parsing.

**Sources:** [README.md:77](), [README.md:117]()

## Architecture and Platform Compatibility

GoReSym supports all combinations of:

- **Architectures:** x86 (32-bit), x64 (64-bit), ARM32, ARM64, PPC
- **Binary Formats:** PE (Windows), ELF (Linux/Unix), Mach-O (macOS)
- **Endianness:** Little-endian and Big-endian

Each `ModuleData` and `Rtype` variant has separate 32-bit and 64-bit structure definitions (e.g., `ModuleData12_64` and `ModuleData12_32`) to accommodate different pointer sizes.

**Example Structure Pairs:**
- `ModuleData12_64` / `ModuleData12_32`
- `Rtype17_18_19_110_111_112_113_64` / `Rtype17_18_19_110_111_112_113_32`
- `ABIType64` / `ABIType32`

**Sources:** [README.md:86](), [objfile/internals.go:134-1422]()

## Version Compatibility Testing

The test suite validates GoReSym against multiple Go versions:

**Tested Versions:** 1.5, 1.6, 1.7, 1.8, 1.9, 1.10, 1.11, 1.12, 1.13, 1.14, 1.15, 1.16, 1.17

**Test Coverage:**
- Linux (ELF): stripped and non-stripped, 32-bit and 64-bit
- Windows (PE): stripped and non-stripped, 32-bit and 64-bit
- macOS (Mach-O): stripped and non-stripped

**Per-Version Checks:**
- pclntab location (`TabMeta.VA != 0`)
- moduledata location (`ModuleMeta.VA != 0`)
- Type extraction (`len(Types) > 0`)
- Interface extraction (`len(Interfaces) > 0`, except 1.5-1.6)
- Standard function extraction (`len(StdFunctions) > 0`)
- User function extraction (`len(UserFunctions) > 0`)
- File path extraction (`len(Files) > 0`)
- Version detection (`Version != ""`)
- OS detection (`OS != ""`)
- Architecture detection (`Arch != ""`)

**Sources:** [main_test.go:14-113]()

---

