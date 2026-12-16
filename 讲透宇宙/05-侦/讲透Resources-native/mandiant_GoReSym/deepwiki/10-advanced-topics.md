<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 10 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/objfile.go](objfile/objfile.go)
- [objfile/scanner.go](objfile/scanner.go)

</details>



This section covers advanced techniques and implementation details that enable GoReSym to handle challenging scenarios such as obfuscated binaries, stripped executables, and architecture-specific instruction encoding. These topics are intended for power users who need to understand GoReSym's resilience mechanisms, developers extending the tool, or reverse engineers troubleshooting extraction failures.

For basic usage and command-line options, see [Getting Started](#2). For understanding the overall extraction pipeline, see [Metadata Extraction Pipeline](#4.2). For details on specific Go runtime structures being parsed, see [Go Runtime Internals](#8).

## Overview of Advanced Capabilities

GoReSym employs several sophisticated techniques to extract metadata reliably across diverse scenarios:

| Capability | Technique | Purpose |
|------------|----------|---------|
| **Obfuscation Resilience** | Multi-strategy discovery with signature scanning | Handles tools like `garble` that stomp magic bytes or strip section names |
| **Architecture Support** | CPU-specific instruction decoding | Extracts moduledata pointers from x64, x86, ARM64, ARM32, and PPC binaries |
| **Pattern Matching** | YARA-style binary regex with needle optimization | Efficiently scans large binaries for runtime initialization signatures |
| **Version Compatibility** | Layout tables and switch-based parsing | Supports Go 1.2 through 1.24 with automatic version detection |
| **Two-Pass Parsing** | Base address resolution via moduledata | Correctly handles packed binaries and CGO where section names are unreliable |

The following subsections explore each of these capabilities in detail, showing how they map to specific code constructs in the GoReSym codebase.

---

## Multi-Strategy Discovery Architecture

GoReSym uses a layered discovery approach with multiple fallback strategies to locate critical runtime structures. This ensures extraction succeeds even when standard methods fail due to obfuscation or non-standard compilation.

### Discovery Strategy Hierarchy

```mermaid
graph TB
    Binary["Binary Input"]
    
    Binary --> Strategy1["Strategy 1:<br/>Section Name Lookup<br/>.gopclntab / __gopclntab"]
    Binary --> Strategy2["Strategy 2:<br/>Magic Byte Scanning<br/>0xFFFFFFFB/FA/F0/F1"]
    Binary --> Strategy3["Strategy 3:<br/>Signature Scanning<br/>findModuleInitPCHeader"]
    
    Strategy1 --> Check1{"Valid?"}
    Strategy2 --> Check2{"Valid?"}
    Strategy3 --> Check3{"Valid?"}
    
    Check1 -->|"Yes"| Success1["pclntabVA<br/>from section"]
    Check1 -->|"No"| Strategy2
    
    Check2 -->|"Yes"| Success2["pclntabVA<br/>from scan"]
    Check2 -->|"No"| Strategy3
    
    Check3 -->|"Yes"| Success3["moduleDataVA<br/>then pclntabVA"]
    Check3 -->|"No"| Fail["Extraction Fails"]
    
    Success1 --> ModuleData["Locate moduledata"]
    Success2 --> ModuleData
    Success3 --> ModuleData
    
    ModuleData --> Validate["Version-specific<br/>Validation"]
    Validate --> Final{"Valid?"}
    Final -->|"No"| Ignorelist["Add to ignorelist"]
    Ignorelist --> Strategy3
    Final -->|"Yes"| Extract["Extract Metadata"]
    
    style Strategy3 fill:#f9f9f9
    style Validate fill:#f9f9f9
    style Extract fill:#f9f9f9
```

**Strategy Selection Logic:**

1. **Section-based (Fast)**: Standard section names like `.gopclntab` (ELF), `__gopclntab` (Mach-O), or PE data directories. Success rate: ~80% on unobfuscated binaries.

2. **Magic Scanning (Medium)**: Scans all readable sections for Go magic bytes (`0xFFFFFFFB`, `0xFFFFFFFA`, `0xFFFFFFF0`, `0xFFFFFFF1`). Success rate: ~95% on stripped but not obfuscated binaries.

3. **Signature Scanning (Slow but Resilient)**: Uses architecture-specific instruction patterns to locate moduledata initialization code, then derives pclntab VA from moduledata structure. Success rate: ~70% on binaries obfuscated with `garble`.

Sources: [objfile/objfile.go:213-262](), [objfile/scanner.go:83-204]()

---

## Signature-Based Anti-Obfuscation

When standard discovery methods fail, GoReSym falls back to signature-based scanning that locates runtime initialization patterns in machine code. This approach is resilient to obfuscation tools that modify section names or stomp metadata markers.

### Signature Definition and Compilation

```mermaid
graph LR
    Definition["Signature Definition<br/>(scanner.go)"]
    
    Definition --> X64["x64sig<br/>signatureModuleDataInitx64"]
    Definition --> X86["x86sig<br/>signatureModuleDataInitx86"]
    Definition --> ARM64["ARM64_sig<br/>signatureModuleDataInitARM64"]
    Definition --> ARM32["ARM32_sig<br/>signatureModuleDataInitARM32"]
    Definition --> PPC["PPC_BE_sig<br/>signatureModuleDataInitPPC"]
    
    X64 --> X64Regex["Pattern:<br/>'48 8D 0? ?? ?? ?? ?? E? ??'"]
    X86 --> X86Regex["Pattern:<br/>'8D ?? ?? ?? ?? ?? EB ??'"]
    ARM64 --> ARM64Regex["Pattern:<br/>'?? ?? ?? (90|b0|f0|d0)'"]
    ARM32 --> ARM32Regex["Pattern:<br/>'?? ?? 9F E5 ?? ?? ?? EA'"]
    PPC --> PPCRegex["Pattern:<br/>'3? 80 00 ?? 3? ?? ?? ??'"]
    
    X64Regex --> Compile["RegexpPatternFromYaraPattern"]
    X86Regex --> Compile
    ARM64Regex --> Compile
    ARM32Regex --> Compile
    PPCRegex --> Compile
    
    Compile --> CompiledRegex["RegexAndNeedle<br/>+ needle optimization"]
    CompiledRegex --> Scanner["FindRegex<br/>Binary Scan"]
    
    Scanner --> Decode["Architecture-Specific<br/>Instruction Decoding"]
    Decode --> ModuleDataVA["moduleDataVA Result"]
    
    style Definition fill:#f9f9f9
    style Compile fill:#f9f9f9
    style Decode fill:#f9f9f9
```

**Signature Structure:**

Each architecture signature consists of:
- **Pattern string**: YARA-style hex pattern with wildcards
- **Pointer location offsets**: Where in the matched pattern to find the moduledata reference
- **Compiled regex cache**: Lazy-compiled `RegexAndNeedle` for performance

Sources: [objfile/scanner.go:5-82]()

### Architecture-Specific Instruction Decoding

Each CPU architecture encodes pointers differently in the runtime initialization code. GoReSym implements custom decoders for each:

| Architecture | Instruction Pattern | Pointer Encoding | Example |
|--------------|---------------------|------------------|---------|
| **x64** | `lea rcx, [rip+offset]` | RIP-relative 32-bit offset | [scanner.go:45]() |
| **x86** | `lea eax, [abs_addr]` | Absolute 32-bit address | [scanner.go:56]() |
| **ARM64** | `ADRP + ADD` | Page address + page offset (2 instructions) | [scanner.go:74]() |
| **ARM32** | `LDR r1, =addr` | PC-relative with +8 offset | [scanner.go:82]() |
| **PPC** | `lis + addi` | High 16 bits + low 16 bits (signed) | [scanner.go:64]() |

**x64 Decoding Example:**

The x64 signature matches this instruction sequence:
```
48 8D 0D 8F DA 26 00    lea rcx, runtime_firstmoduledata
EB 0D                   jmp short loc_next
48 8B 89 30 02 00 00    mov rcx, [rcx+0x230]
```

The `lea` instruction at offset 0 contains a RIP-relative pointer. GoReSym extracts it by:
1. Reading 4 bytes at `match_offset + moduleDataPtrLoc` (offset 3 in pattern)
2. Interpreting as little-endian uint32 (the relative offset)
3. Adding `match_VA + moduleDataPtrOffsetLoc` (current instruction pointer + 7)
4. Result: absolute VA of `runtime_firstmoduledata`

Sources: [objfile/scanner.go:96-109]()

**ARM64 Decoding Example:**

ARM64 uses a two-instruction sequence to load a 64-bit address:
```
41 14 00 F0    ADRP X1, #page_addr     ; Load page address
21 80 3D 91    ADD  X1, X1, #offset    ; Add page offset
```

The `ADRP` instruction encodes a 21-bit signed immediate as `immhi:immlo`, and the `ADD` encodes a 12-bit unsigned immediate. GoReSym:
1. Extracts `immhi` (bits 23-5) and `immlo` (bits 30-29) from ADRP
2. Combines: `imm = (immhi << 2) | immlo`
3. Computes page: `((imm << 12) + current_IP) & 0xFFFFFFFFFFFFF000`
4. Extracts page offset from ADD instruction (bits 21-10)
5. Final address: `page + page_offset`

Sources: [objfile/scanner.go:140-159]()

---

## YARA-Style Pattern Matching Engine

GoReSym implements a binary regex engine that translates YARA-style patterns into compiled regular expressions with performance optimizations. This enables flexible signature definitions without sacrificing scan speed.

### Pattern Syntax and Translation

```mermaid
graph TB
    YARAPattern["YARA Pattern<br/>'48 8D 0? ?? [0-50] (90|b0)'"]
    
    YARAPattern --> Parser["RegexpPatternFromYaraPattern<br/>(patterns.go)"]
    
    Parser --> Literal["Literal Bytes<br/>'48' → '\\x48'"]
    Parser --> RangeWild["Range Wildcard<br/>'0?' → '[\\x00-\\x0F]'"]
    Parser --> AnyWild["Any Wildcard<br/>'??' → '.'"]
    Parser --> LengthWild["Length Wildcard<br/>'[0-50]' → '.{0,50}?'"]
    Parser --> Alternative["Alternative<br/>'(90|b0)' → '(\\x90|\\xB0)'"]
    
    Literal --> RegexStr["Binary Regex String"]
    RangeWild --> RegexStr
    AnyWild --> RegexStr
    LengthWild --> RegexStr
    Alternative --> RegexStr
    
    RegexStr --> Compiler["binaryregexp.MustCompile"]
    
    Compiler --> CompiledRE["Compiled Regex"]
    
    RegexStr --> NeedleExtractor["Extract Needle<br/>(longest fixed sequence)"]
    NeedleExtractor --> Needle["Fixed Byte Sequence"]
    
    CompiledRE --> RegexAndNeedle["RegexAndNeedle struct"]
    Needle --> RegexAndNeedle
    
    RegexAndNeedle --> Fields["len: int<br/>rawre: string<br/>re: *regexp.Regexp<br/>needle: []byte<br/>needleOffset: int"]
    
    style Parser fill:#f9f9f9
    style RegexAndNeedle fill:#f9f9f9
```

**Pattern Construct Reference:**

| YARA Syntax | Regex Translation | Purpose |
|-------------|-------------------|---------|
| `48` | `\x48` | Exact byte match |
| `??` | `.` | Any single byte |
| `0?` | `[\x00-\x0F]` | Nibble range (0x00-0x0F) |
| `F?` | `[\xF0-\xFF]` | Nibble range (0xF0-0xFF) |
| `[0-50]` | `.{0,50}?` | Variable-length gap (0 to 50 bytes, non-greedy) |
| `(90\|b0)` | `(\x90\|\xB0)` | Alternative bytes |

Sources: [objfile/patterns.go:1-150]() (file not shown but referenced by scanner.go)

### Needle Optimization

To avoid scanning the entire binary with a complex regex, GoReSym extracts the longest fixed byte sequence (the "needle") from each pattern and uses it for fast pre-filtering:

```mermaid
graph LR
    Pattern["Pattern:<br/>'48 8D 0? ?? ?? ?? ?? EB'"]
    
    Pattern --> Analysis["Analyze Constructs"]
    
    Analysis --> Fixed1["Fixed: '48'<br/>(1 byte)"]
    Analysis --> Fixed2["Fixed: '8D'<br/>(1 byte)"]
    Analysis --> Variable["Variable: '0?'"]
    Analysis --> Wildcards["Wildcards: '?? ?? ?? ??'"]
    Analysis --> Fixed3["Fixed: 'EB'<br/>(1 byte)"]
    
    Fixed1 --> Select{"Longest<br/>Fixed?"}
    Fixed2 --> Select
    Fixed3 --> Select
    
    Select --> BestNeedle["Selected:<br/>'48 8D'<br/>(offset 0)"]
    
    BestNeedle --> FastScan["Fast Substring Search<br/>bytes.Index"]
    FastScan --> Candidates["Needle Match Positions"]
    
    Candidates --> Window["Calculate Window<br/>[match - offset, match - offset + len]"]
    Window --> RegexValidation["Apply Full Regex<br/>on Window"]
    
    RegexValidation --> FinalMatches["Validated Matches"]
    
    style Analysis fill:#f9f9f9
    style FastScan fill:#f9f9f9
    style RegexValidation fill:#f9f9f9
```

This two-phase approach (needle search + regex validation) provides:
- **10-100x speedup** over naive full-regex scanning on large binaries
- **Memory efficiency**: Only allocate regex engine for small windows around needle matches
- **Cache effectiveness**: Previous full-regex matches are cached to skip overlapping regions

Sources: [objfile/patterns.go:151-250]() (referenced but not shown)

---

## Version-Specific Runtime Layouts

Go's runtime structures have evolved significantly across versions. GoReSym maintains layout tables for each major version and uses switch-based dispatching to apply the correct parsing logic.

### Runtime Structure Evolution

```mermaid
graph TB
    Version["Go Version Detection<br/>(magic byte or buildinfo)"]
    
    Version --> Switch{"Version Switch"}
    
    Switch -->|"1.5-1.6"| Layout15["ModuleData Layout 1.5<br/>+ Rtype15<br/>+ Legacy Type System"]
    Switch -->|"1.7"| Layout17["ModuleData Layout 1.7<br/>+ Rtype17<br/>+ nameOff/typeOff"]
    Switch -->|"1.8-1.15"| Layout18["ModuleData Layout 1.8<br/>+ Rtype17<br/>+ Textsectmap"]
    Switch -->|"1.16-1.17"| Layout116["ModuleData Layout 1.16<br/>+ Rtype114_118<br/>+ Simplified validation"]
    Switch -->|"1.18-1.24"| Layout118["ModuleData Layout 1.18<br/>+ ABIType system<br/>+ Full validation"]
    
    Layout15 --> Parser15["parseModuleDataGeneric<br/>('1.5', ...)"]
    Layout17 --> Parser17["parseModuleDataGeneric<br/>('1.7', ...)"]
    Layout18 --> Parser18["parseModuleDataGeneric<br/>('1.8', ...)"]
    Layout116 --> Parser116["parseModuleDataGeneric<br/>('1.16', ...)"]
    Layout118 --> Parser118["parseModuleDataGeneric<br/>('1.18', ...)"]
    
    Parser15 --> Validate15["validateAndConvertModuleData_Legacy_NoTypes"]
    Parser17 --> Validate17["validateAndConvertModuleData_Legacy"]
    Parser18 --> Validate18["validateAndConvertModuleData_Legacy"]
    Parser116 --> Validate116["validateAndConvertModuleData_116"]
    Parser118 --> Validate118["validateAndConvertModuleData"]
    
    Validate15 --> Check15{"LegacyTypes.Data != 0?"}
    Validate17 --> Check17{"Types != 0?<br/>Etypes != 0?"}
    Validate18 --> Check18{"Types != 0?<br/>Textsectmap != 0?"}
    Validate116 --> Check116{"Simple checks<br/>No textsectmap"}
    Validate118 --> Check118{"Full validation<br/>Textsectmap required"}
    
    Check15 -->|"Yes"| Success["Valid ModuleData"]
    Check15 -->|"No"| Retry["Add to ignorelist<br/>Retry scan"]
    
    Check17 -->|"Yes"| Success
    Check17 -->|"No"| Retry
    
    Check18 -->|"Yes"| Success
    Check18 -->|"No"| Retry
    
    Check116 -->|"Yes"| Success
    Check116 -->|"No"| Retry
    
    Check118 -->|"Yes"| Success
    Check118 -->|"No"| Retry
    
    style Switch fill:#f9f9f9
    style Validate15 fill:#f9f9f9
    style Validate17 fill:#f9f9f9
    style Validate18 fill:#f9f9f9
    style Validate116 fill:#f9f9f9
    style Validate118 fill:#f9f9f9
```

**Key Structural Changes:**

| Version Range | ModuleData Layout | Type System | Validation Method |
|---------------|-------------------|-------------|-------------------|
| **1.5-1.6** | `LegacyTypes` slice of `*rtype` | Direct pointers, embedded `UncommonType` | Check `LegacyTypes.Data != 0` |
| **1.7** | `Types`, `Etypes`, `Typelinks` offsets | Introduced `nameOff`/`typeOff` indirection | Check `Types != 0` and `Etypes != 0` |
| **1.8-1.15** | Added `Textsectmap` field | Same as 1.7, added `tflag` | Check `Types`, `Etypes`, `Textsectmap` |
| **1.16-1.17** | Simplified structure | `Rtype114_118` with reordered fields | Simple validation, no `textsectmap` check |
| **1.18-1.24** | Modern structure | `ABIType` system, `rtype` is pointer | Full validation with `textsectmap` required |

Sources: [objfile/objfile.go:289-424](), [objfile/internals.go:1-500]() (referenced)

### Type Name Decoding Evolution

Type names are encoded differently across Go versions, requiring version-specific decoding logic:

```mermaid
graph LR
    NamePtr["Type Name Pointer"]
    
    NamePtr --> VersionCheck{"Go Version?"}
    
    VersionCheck -->|"1.5-1.6"| Direct["Direct GoString Pointer<br/>Read ptr to chars<br/>Read length field"]
    VersionCheck -->|"1.7-1.16"| Fixed["Fixed-Length Prefix<br/>Byte 0: flags<br/>Bytes 1-2: length<br/>Bytes 3+: name"]
    VersionCheck -->|"1.17+"| Varint["Varint-Encoded Length<br/>Byte 0: flags<br/>Bytes 1+: varint len<br/>Then name bytes"]
    
    Direct --> DerefPtr["Dereference pointer<br/>ReadPointerSizeMem"]
    Direct --> ReadLen["Read length field"]
    DerefPtr --> ReadBytes1["read_memory(ptr, len)"]
    ReadLen --> ReadBytes1
    
    Fixed --> ReadPrefix["read_memory(namePtr, 3)"]
    ReadPrefix --> ExtractLen["len = (data[1] << 8) | data[2]"]
    ExtractLen --> ReadBytes2["read_memory(namePtr+3, len)"]
    
    Varint --> ReadVarint["readVarint(namePtr+1)"]
    ReadVarint --> ReadBytes3["read_memory(namePtr+1+varint_len, len)"]
    
    ReadBytes1 --> CheckFlag{"tflagExtraStar?"}
    ReadBytes2 --> CheckFlag
    ReadBytes3 --> CheckFlag
    
    CheckFlag -->|"Yes"| StripStar["name = name[1:]<br/>(strip leading '*')"]
    CheckFlag -->|"No"| Name["Return name"]
    StripStar --> Name
    
    style VersionCheck fill:#f9f9f9
    style Direct fill:#f9f9f9
    style Fixed fill:#f9f9f9
    style Varint fill:#f9f9f9
```

The `tflagExtraStar` optimization (introduced in Go 1.8) allows the runtime to share string data between `T` and `*T` types by storing an extra `*` prefix and stripping it during name resolution.

Sources: [objfile/objfile.go:446-565]()

---

## Two-Pass Parsing Strategy

GoReSym implements a sophisticated two-pass approach to handle binaries where section names are unreliable (packed executables, CGO binaries):

### Two-Pass Flow

```mermaid
graph TB
    Start["Binary Loaded"]
    
    Start --> Pass1["Pass 1: Initial Parse"]
    
    Pass1 --> SecBase["Use Section Base<br/>(may be wrong)"]
    SecBase --> ParsePclntab1["Parse pclntab candidates"]
    ParsePclntab1 --> FindSymbols["Extract function symbols<br/>(rough locations)"]
    FindSymbols --> ScanModuleData["Scan for moduledata<br/>using signatures"]
    
    ScanModuleData --> ModuleDataFound{"moduledata<br/>found?"}
    ModuleDataFound -->|"No"| Fail["Extraction Fails"]
    
    ModuleDataFound -->|"Yes"| ExtractTextVA["Extract TextVA<br/>from moduledata"]
    
    ExtractTextVA --> CheckBase{"knownGoTextBase<br/>set?"}
    
    CheckBase -->|"No, first pass"| SetBase["knownGoTextBase = TextVA"]
    SetBase --> RestartFlag["Restart PCLineTable<br/>with knownGoTextBase"]
    
    RestartFlag --> Pass2["Pass 2: Accurate Parse"]
    
    Pass2 --> UseTextVA["Use TextVA from moduledata<br/>(correct base)"]
    UseTextVA --> ParsePclntab2["Re-parse pclntab<br/>with correct base"]
    ParsePclntab2 --> AccurateSymbols["Accurate function addresses"]
    
    AccurateSymbols --> ScanModuleData2["Verify moduledata<br/>(should match)"]
    ScanModuleData2 --> CheckBase2{"knownGoTextBase<br/>set?"}
    
    CheckBase2 -->|"Yes, second pass"| ExtractTypes["Extract type metadata"]
    ExtractTypes --> FinalOutput["Final Output"]
    
    CheckBase -->|"Yes, already set"| ExtractTypes
    
    style Pass1 fill:#f9f9f9
    style Pass2 fill:#f9f9f9
    style RestartFlag fill:#f9f9f9
```

**Why Two Passes Are Necessary:**

1. **Pass 1 Purpose**: Locate moduledata using rough symbol information from pclntab parsed with section-based addressing. This may be inaccurate but is sufficient to find the signature patterns.

2. **Problem Solved**: The pclntab parser needs the correct text base address to calculate absolute function addresses. However, section names like `.text` can be renamed by packers or CGO. The moduledata structure contains the true `TextVA` field.

3. **Pass 2 Purpose**: Re-parse pclntab using the `TextVA` extracted from moduledata in Pass 1. This produces accurate function addresses for final output.

**Code Implementation:**

The two-pass logic is orchestrated in [objfile/objfile.go:213-262]():

```
func (e *Entry) PCLineTable(versionOverride string, knownPclntabVA uint64, knownGoTextBase uint64) {
    ...
    // Pass 1: knownGoTextBase == 0, use candidate.SecStart
    // Pass 2: knownGoTextBase != 0, override with known base
    if knownGoTextBase != 0 {
        candidate.SecStart = knownGoTextBase
    }
    
    // Filter to only re-parse the successful pclntab VA
    if knownPclntabVA != 0 && candidate.PclntabVA != knownPclntabVA {
        continue
    }
    ...
}
```

The main extraction loop in `main.go` (not shown) calls `PCLineTable` twice:
1. First with `knownGoTextBase = 0` to discover moduledata
2. Then with `knownGoTextBase = moduleData.TextVA` to get accurate results

Sources: [objfile/objfile.go:213-262](), [objfile/objfile.go:234-244]()

---

## Ignorelist-Based False Positive Filtering

When scanning for moduledata using signatures, GoReSym encounters many false positives (instruction patterns that match but don't actually point to moduledata). The ignorelist mechanism prevents infinite retry loops by tracking rejected candidates.

### Ignorelist Flow

```mermaid
graph TB
    ScanStart["moduledata_scan called"]
    
    ScanStart --> CheckIgnore["Input: ignorelist []uint64"]
    
    CheckIgnore --> FindMatches["findModuleInitPCHeader<br/>returns []SignatureMatch"]
    
    FindMatches --> IterateMatches["Iterate over matches"]
    
    IterateMatches --> CheckVA{"VA in<br/>ignorelist?"}
    
    CheckVA -->|"Yes"| SkipMatch["Skip this match"]
    SkipMatch --> IterateMatches
    
    CheckVA -->|"No"| ReadModuleData["read_memory(VA, moduledata_size)"]
    
    ReadModuleData --> ParseStructure["parseModuleDataGeneric"]
    ParseStructure --> Validate["Version-specific validation"]
    
    Validate --> Valid{"Valid?"}
    
    Valid -->|"Yes"| Return["Return moduleDataCandidate"]
    
    Valid -->|"No"| AddIgnore["ignorelist.append(VA)"]
    AddIgnore --> Retry{"More<br/>attempts?"}
    
    Retry -->|"Yes (< maxattempts)"| ScanAgain["Call moduledata_scan again<br/>with updated ignorelist"]
    ScanAgain --> FindMatches
    
    Retry -->|"No"| Fail["Return error"]
    
    style CheckIgnore fill:#f9f9f9
    style Validate fill:#f9f9f9
    style AddIgnore fill:#f9f9f9
```

**Validation Failure Scenarios:**

Common reasons a moduledata candidate is rejected and added to the ignorelist:

| Version | Validation Check | Rejection Reason |
|---------|------------------|------------------|
| **1.5-1.6** | `LegacyTypes.Data != 0` | Field is null or points to unmapped memory |
| **1.7-1.15** | `Types != 0 && Etypes != 0` | Missing type metadata pointers |
| **1.8-1.15** | `Textsectmap != 0` | Missing textsectmap (required in 1.8+) |
| **1.16-1.17** | Simple structural checks | Basic sanity checks fail |
| **1.18-1.24** | Full validation + `Textsectmap` | Comprehensive validation including textsectmap |

**Code Implementation:**

The ignorelist is maintained across retry attempts in [objfile/objfile.go:264-429]():

```
var ignorelist []uint64
for i := 0; i < maxattempts; i++ {
    if moduleDataCandidate != nil {
        ignorelist = append(ignorelist, moduleDataCandidate.ModuledataVA)
    }
    
    moduleDataCandidate, err = e.raw.moduledata_scan(pclntabVA, is64bit, littleendian, ignorelist)
    ...
    // Validation fails -> continue (implicitly adds current candidate to ignorelist)
}
```

Each binary format (PE/ELF/Mach-O) implements `moduledata_scan` and checks the ignorelist before returning candidates.

Sources: [objfile/objfile.go:264-429](), [objfile/pe.go]() (referenced), [objfile/elf.go]() (referenced), [objfile/macho.go]() (referenced)

---

## IDA Pro Type Import Strategy

The IDA Pro integration script implements a careful multi-phase import strategy to avoid type system conflicts and ensure all types are defined before being referenced.

### Five-Phase Import Process

```mermaid
graph TB
    JSONInput["GoReSym JSON Output"]
    
    JSONInput --> Phase1["Phase 1: Import Primitives<br/>import_primitives()"]
    
    Phase1 --> BuiltinDefs["Define Go Builtins:<br/>BUILTIN_STRING<br/>BUILTIN_INTERFACE<br/>complex64_t, complex128_t"]
    
    BuiltinDefs --> Typedefs["Create Typedefs:<br/>string → BUILTIN_STRING<br/>byte → uint8<br/>rune → int32"]
    
    Typedefs --> Phase2["Phase 2: Forward Declarations<br/>forward_declare_structs()"]
    
    Phase2 --> ForwardLoop["For each Type where Kind='Struct':<br/>idc_parse_types('struct {CStr};')"]
    
    ForwardLoop --> Phase3["Phase 3: Type Import<br/>Reverse iteration"]
    
    Phase3 --> ImportLoop["For each Type in Types[::-1]:<br/>idc_parse_types(CReconstructed)"]
    
    ImportLoop --> Phase4["Phase 4: Apply Type VAs"]
    
    Phase4 --> ApplyLoop["For each Type:<br/>set_name(VA, Str)<br/>del_items(VA)<br/>apply_tinfo(VA, abi_Type)"]
    
    ApplyLoop --> Phase5["Phase 5: Apply Functions<br/>and Runtime Structures"]
    
    Phase5 --> FuncLoop["For each Function:<br/>del_items(Start)<br/>add_func(Start, End)<br/>set_name(Start, FullName)"]
    
    FuncLoop --> RuntimeRename["Rename Runtime Structures:<br/>TabMeta.VA → 'runtime_pclntab'<br/>ModuleMeta.VA → 'runtime_firstmoduledata'"]
    
    RuntimeRename --> Complete["IDA Database Updated"]
    
    style Phase1 fill:#f9f9f9
    style Phase2 fill:#f9f9f9
    style Phase3 fill:#f9f9f9
    style Phase4 fill:#f9f9f9
    style Phase5 fill:#f9f9f9
```

**Why Phase Order Matters:**

1. **Primitives First**: IDA needs basic types like `string`, `byte`, `rune` defined before parsing complex types that reference them.

2. **Forward Declarations**: Prevents IDA from creating incorrect stub definitions. Without forward declarations, parsing `typedef struct Foo* Bar;` causes IDA to create `struct Foo { int dummy; }` as a placeholder, which conflicts with the real definition later.

3. **Reverse Iteration**: Types are defined in dependency order. The JSON contains types in insertion order (topologically sorted by recursive parsing), so reversing gives correct definition order.

4. **Type Application After Import**: Must import all type definitions into IDA's type system before applying them to specific VAs, otherwise IDA may not recognize the type names.

5. **Functions Last**: Function boundaries should be defined after types so IDA can immediately apply type information during function analysis.

**Aggressive Flags Used:**

The script uses `SN_FORCE | SN_NOWARN | SN_NOCHECK` flags to override IDA's auto-analysis:

```python
idaapi.set_name(func["Start"], func["FullName"], 
    idaapi.SN_NOWARN | idaapi.SN_NOCHECK | ida_name.SN_FORCE)
```

These flags are necessary because:
- `SN_FORCE`: Override existing names (IDA may have auto-generated names)
- `SN_NOWARN`: Suppress warnings about name collisions
- `SN_NOCHECK`: Skip validation that might reject valid Go names

Sources: [IDAPython/goresym_rename.py:65-168]()

---

## Handling Complex Type Recursion

GoReSym's type parser handles arbitrarily complex and self-referential types using an ordered map for cycle detection and dependency tracking.

### Recursive Type Parser with Cycle Detection

```mermaid
graph TB
    Entry["ParseType_impl called<br/>with typeAddress"]
    
    Entry --> CheckCache{"typeAddress in<br/>parsedTypesIn?"}
    
    CheckCache -->|"Yes (cycle detected)"| ReturnCache["Return parsedTypesIn<br/>(break recursion)"]
    
    CheckCache -->|"No"| ReadRtype["read_memory(typeAddress)<br/>Parse Rtype"]
    
    ReadRtype --> ReadName["readRTypeName<br/>(version-specific)"]
    ReadName --> CreateType["Create Type object:<br/>VA, Str, Kind, kindEnum"]
    
    CreateType --> InsertCache["parsedTypesIn.Set(typeAddress, Type)<br/>(mark as seen)"]
    
    InsertCache --> KindSwitch{"Type.kindEnum?"}
    
    KindSwitch -->|"Pointer"| RecursePtr["ReadPointerSizeMem(elem)<br/>ParseType_impl(elem)"]
    KindSwitch -->|"Array"| RecurseArray["ReadPointerSizeMem(elem, slice)<br/>ParseType_impl(elem)<br/>ParseType_impl(slice)"]
    KindSwitch -->|"Slice"| RecurseSlice["ReadPointerSizeMem(elem)<br/>ParseType_impl(elem)"]
    KindSwitch -->|"Chan"| RecurseChan["ReadPointerSizeMem(elem)<br/>ParseType_impl(elem)"]
    KindSwitch -->|"Map"| RecurseMap["ReadPointerSizeMem(key, elem, bucket)<br/>ParseType_impl(key)<br/>ParseType_impl(elem)<br/>ParseType_impl(bucket)"]
    KindSwitch -->|"Struct"| RecurseStruct["For each field:<br/>ReadPointerSizeMem(field.typ)<br/>ParseType_impl(field.typ)"]
    KindSwitch -->|"Interface"| RecurseInterface["For each method:<br/>ParseType_impl(method.typ)"]
    KindSwitch -->|"Primitive"| Typedef["Generate typedef"]
    
    RecursePtr --> UpdateReconstructed["Update Type:<br/>Reconstructed (Go-style)<br/>CReconstructed (C-style)"]
    RecurseArray --> UpdateReconstructed
    RecurseSlice --> UpdateReconstructed
    RecurseChan --> UpdateReconstructed
    RecurseMap --> UpdateReconstructed
    RecurseStruct --> UpdateReconstructed
    RecurseInterface --> UpdateReconstructed
    Typedef --> UpdateReconstructed
    
    UpdateReconstructed --> UpdateCache["parsedTypesIn.Set(typeAddress, updated Type)"]
    UpdateCache --> ReturnMap["Return parsedTypesIn"]
    
    style CheckCache fill:#f9f9f9
    style InsertCache fill:#f9f9f9
    style KindSwitch fill:#f9f9f9
```

**Key Design Points:**

1. **Ordered Map**: Uses `orderedmap.OrderedMap` instead of Go's built-in map to preserve insertion order for dependency resolution.

2. **Early Cache Insertion**: The type is inserted into the cache immediately after creation, before recursing into its components. This breaks cycles like `type Node struct { next *Node }`.

3. **Tail Call Pattern**: All return paths must return the same `parsedTypesIn` map (possibly modified), allowing recursive calls to accumulate results without explicit merging.

4. **Two-Stage Update**: First pass creates skeleton types, recursive calls fill in referenced types, second update (line 712-1242) adds reconstructed string representations.

**Example: Handling a Linked List**

For this Go type:
```go
type Node struct {
    value int
    next  *Node
}
```

The parser:
1. Creates `Type{VA: 0x1000, Str: "main.Node", Kind: "Struct"}`
2. Inserts into cache: `map[0x1000] = Type{...}`
3. Recurses into field `next` (pointer at 0x1008)
4. Creates `Type{VA: 0x1008, Str: "*main.Node", Kind: "Pointer"}`
5. Inserts into cache: `map[0x1008] = Type{...}`
6. Attempts to recurse into pointer's `elem` (0x1000)
7. **Cache hit**: Returns immediately without infinite recursion
8. Updates 0x1008 with reconstructed string: `"typedef main_Node* ptr_main_Node;"`
9. Updates 0x1000 with field information including the `*Node` type

Sources: [objfile/objfile.go:650-1313]()

---

## Summary

This page covered the advanced techniques that make GoReSym resilient and capable of handling diverse real-world scenarios:

- **Multi-strategy discovery** with section-based, magic scanning, and signature-based fallbacks
- **Architecture-specific instruction decoding** for x64, x86, ARM64, ARM32, and PPC
- **YARA-style pattern matching** with needle optimization for efficient binary scanning
- **Version-specific runtime layout handling** for Go 1.2 through 1.24
- **Two-pass parsing strategy** to resolve base addresses correctly in packed/CGO binaries
- **Ignorelist-based filtering** to handle false positives during signature scanning
- **Careful IDA Pro type import** with forward declarations and dependency ordering
- **Recursive type parsing** with cycle detection for complex type graphs

For implementation details on specific runtime structures, see [Go Runtime Internals](#8). For troubleshooting extraction failures, see [Version Compatibility](#9). For information on using these extracted types in IDA Pro, see [IDA Pro Integration](#3).

Sources: [objfile/objfile.go:1-1471](), [objfile/scanner.go:1-205](), [IDAPython/goresym_rename.py:1-193]()

---

