<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 5 Language-Specific Extraction · fetched 2026-11-16 -->

# Language-Specific Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/mypy/mypy.ini](.github/mypy/mypy.ini)
- [floss/language/go/coverage.py](floss/language/go/coverage.py)
- [floss/language/go/extract.py](floss/language/go/extract.py)
- [floss/language/identify.py](floss/language/identify.py)
- [floss/language/rust/coverage.py](floss/language/rust/coverage.py)
- [floss/language/rust/extract.py](floss/language/rust/extract.py)
- [floss/language/utils.py](floss/language/utils.py)
- [floss/render/sanitize.py](floss/render/sanitize.py)
- [tests/test_language_extract_go.py](tests/test_language_extract_go.py)
- [tests/test_language_extract_rust.py](tests/test_language_extract_rust.py)
- [tests/test_language_go_coverage.py](tests/test_language_go_coverage.py)

</details>



## Overview

Language-Specific Extraction is a key component of FLARE-FLOSS that specializes in extracting strings from binaries compiled with specific programming languages. While general string extraction techniques work for many binaries, programming languages like Go, Rust, and .NET have unique ways of storing and handling strings in memory. This module identifies the source language of a binary and applies specialized extraction techniques tailored to that language's string storage mechanisms.

For information about general string extraction, see [String Extraction System](#4), and for details about specific language implementations, see [Go Language Support](#5.1) and [Rust Language Support](#5.2).

Sources: [floss/language/identify.py:33-65](), [floss/language/go/extract.py:16-39](), [floss/language/rust/extract.py:15-36]()

## Architecture

Language-specific extraction follows a two-phase process: first identifying the programming language of the binary, then applying the appropriate string extraction technique based on that language.

```mermaid
flowchart TD
    Binary["Binary File"] --> LangIdentifier["Language Identifier"]
    
    LangIdentifier -- "Go" --> GoExtractor["Go String Extractor"]
    LangIdentifier -- "Rust" --> RustExtractor["Rust String Extractor"]
    LangIdentifier -- ".NET" --> DotNetHandler["DotNET Handler"]
    LangIdentifier -- "Unknown" --> GeneralExtractor["General String Extraction"]
    
    GoExtractor --> StringBlob["String Blob Analysis"]
    GoExtractor --> StackExtract["Stack String Analysis"]
    
    RustExtractor --> RdataAnalysis["RDATA Section Analysis"]
    
    subgraph "String Results"
        GoResults["Go Strings"]
        RustResults["Rust Strings"]
        DotNetResults["DotNET Strings"]
    end
    
    StringBlob --> GoResults
    StackExtract --> GoResults
    RdataAnalysis --> RustResults
    DotNetHandler --> DotNetResults
```

Sources: [floss/language/identify.py:42-65](), [floss/language/go/extract.py:392-404](), [floss/language/rust/extract.py:122-134]()

## Language Identification

The language identification component determines which programming language was used to compile the binary. This enables FLOSS to apply the appropriate string extraction techniques.

### Identification Process

```mermaid
flowchart TD
    Sample["Sample Binary"] --> CheckRust["Check for Rust Indicators"]
    
    CheckRust -- "rustc/hash or rustc/version found" --> IsRust["Identified as Rust"]
    CheckRust -- "No Rust indicators" --> CheckPE["Check if valid PE file"]
    
    CheckPE -- "Not a valid PE" --> Unknown["Unknown Language"]
    CheckPE -- "Valid PE" --> CheckGo["Check for Go Indicators"]
    
    CheckGo -- "Go magic or functions found" --> IsGo["Identified as Go"]
    CheckGo -- "No Go indicators" --> CheckDotNet["Check for .NET indicators"]
    
    CheckDotNet -- "COM_DESCRIPTOR entry found" --> IsDotNet["Identified as .NET"]
    CheckDotNet -- "No .NET indicators" --> Unknown
    
    IsRust --> ReturnLanguage["Return Language and Version"]
    IsGo --> ReturnLanguage
    IsDotNet --> ReturnLanguage
    Unknown --> ReturnLanguage
```

The language identification process uses several heuristics:

- **Rust**: Searches for strings matching "rustc/[commit-hash]/library" or "rustc/[version]"
- **Go**: Looks for magic values in the pclntab structure or common Go function names
- **.NET**: Checks for the presence of the COM_DESCRIPTOR entry in the PE header

Sources: [floss/language/identify.py:42-65](), [floss/language/identify.py:68-96](), [floss/language/identify.py:101-176](), [floss/language/identify.py:214-226]()

## Go Language Extraction

Go binaries store strings in a unique way that makes them challenging to extract using general purpose string extraction methods.

### String Blob Identification

Go stores strings in a "string blob" area, which contains all string data in a contiguous memory region. The strings are referenced by pointers through a struct resembling:

```
type String struct {
    Data unsafe.Pointer
    Len  int
}
```

FLOSS identifies these string blobs by:

1. Finding struct String candidates throughout the binary
2. Identifying the longest run of monotonically increasing string lengths (a pattern in Go string blobs)
3. Finding the start and end of this range in memory
4. Extracting all valid UTF-8 strings from this region

```mermaid
flowchart TD
    PE["PE File"] --> CollectCandidates["Collect String Struct Candidates"]
    CollectCandidates --> FindStringBlob["Find String Blob Range"]
    FindStringBlob --> ExtractStrings["Extract Strings from Blob"]
    
    ExtractStrings --> ProcessRefs["Process String References"]
    ProcessRefs --> ValidateUTF8["Validate UTF-8 Strings"]
    ValidateUTF8 --> Results["Return Go Strings"]
    
    subgraph "String Structure Analysis"
        StructFind["find_struct_string_candidates()"]
        BlobRange["find_string_blob_range()"]
        XrefFind["find_lea_xrefs()"]
    end
    
    CollectCandidates --- StructFind
    FindStringBlob --- BlobRange
    ProcessRefs --- XrefFind
```

Sources: [floss/language/go/extract.py:143-207](), [floss/language/go/extract.py:266-389](), [floss/language/utils.py:386-468]()

### Go Stack String Extraction

In addition to the string blob, FLOSS extracts Go stack strings, which are strings constructed on the stack during execution. These are identified by searching for specific assembly patterns in the code section:

- For AMD64 (64-bit) architecture:
  - Pattern: `mov rdx, 64726F7773736150h` (moving string data directly into registers)
  
- For i386 (32-bit) architecture:
  - Pattern: `cmp dword ptr [ebp+0], 73736150h` (comparing stack data with string constants)

Sources: [floss/language/go/extract.py:69-137](), [floss/language/go/extract.py:40-66]()

## Rust Language Extraction

Rust binaries have their own string storage mechanisms that require specialized extraction techniques.

### RDATA Section Analysis

Rust primarily stores strings in the `.rdata` section of the binary. The extraction process:

1. Finds the `.rdata` section in the PE file
2. Extracts all potential UTF-8 strings from this section
3. Identifies cross-references to these strings through LEA, MOV, and PUSH instructions
4. Splits strings at reference points to handle cases where multiple logical strings appear contiguous in memory

```mermaid
flowchart TD
    PE["PE File"] --> FindRDATA["Find .rdata Section"]
    FindRDATA -- "Section found" --> ExtractUTF8["Extract UTF-8 Strings"]
    FindRDATA -- "Section not found" --> NoRustStrings["Return Empty List"]
    
    ExtractUTF8 --> FindXREFs["Find Instruction References"]
    
    subgraph "Reference Finding"
        LEA["find_lea_xrefs()"]
        PUSH["find_push_xrefs()"]
        MOV["find_mov_xrefs()"]
    end
    
    FindXREFs --> LEA
    FindXREFs --> PUSH
    FindXREFs --> MOV
    
    LEA --> SplitStrings["Split Strings at Reference Points"]
    PUSH --> SplitStrings
    MOV --> SplitStrings
    
    SplitStrings --> ValidateUTF8["Validate UTF-8 Strings"]
    ValidateUTF8 --> Results["Return Rust Strings"]
```

Sources: [floss/language/rust/extract.py:122-207](), [floss/language/utils.py:63-68](), [floss/language/utils.py:145-168]()

### Handling Special Cases

Rust strings may be incorrectly parsed as wide strings in some cases. FLOSS includes special handling to fix incorrectly identified wide strings.

Sources: [floss/language/rust/extract.py:39-71]()

## .NET Support

FLOSS identifies .NET binaries by checking the PE header for the presence of the COM_DESCRIPTOR entry. Currently, FLOSS mainly provides detection of .NET binaries but does not have specialized string extraction for this language yet.

Sources: [floss/language/identify.py:214-226]()

## Integration with FLOSS Workflow

Language-specific extraction integrates with the overall FLOSS system by:

1. Running early in the analysis pipeline to determine if specialized extraction is needed
2. Feeding its results into the main FLOSS result collection system
3. Supplementing general string extraction techniques with language-specific extraction

```mermaid
flowchart LR
    Binary["Binary Input"] --> Analysis["Analysis Process"]
    
    subgraph "Analysis Process"
        direction TB
        
        LoadBinary["Load Binary"] --> IdentifyLanguage["identify_language_and_version()"]
        IdentifyLanguage --> LanguageSpecific{"Language Specific?"}
        
        LanguageSpecific -- "Go" --> GoExtract["extract_go_strings()"]
        LanguageSpecific -- "Rust" --> RustExtract["extract_rust_strings()"]
        LanguageSpecific -- "No/Unknown" --> GeneralExtract["General String Extraction"]
        
        GoExtract --> ResultCollection["Result Collection"]
        RustExtract --> ResultCollection
        GeneralExtract --> ResultCollection
        
        ResultCollection --> OutputFormat["Format Output"]
    end
    
    Analysis --> Results["Analysis Results"]
```

Sources: [floss/language/identify.py:42-65](), [floss/language/go/extract.py:392-404](), [floss/language/rust/extract.py:122-134]()

## Performance Considerations

Language-specific extraction can significantly improve string recovery in binaries compiled with supported languages. Tests show extraction rates of over 98% for Go strings compared to general-purpose methods.

The system includes optimizations to handle large binaries efficiently:
- For Go, it prioritizes finding the string blob rather than trying to extract all potential strings
- For Rust, it focuses on the `.rdata` section which typically contains most strings
- Memory views and efficient data structures are used to handle large binaries

Sources: [floss/language/go/coverage.py:73-77](), [tests/test_language_go_coverage.py:37-43](), [floss/language/utils.py:386-468]()

## Language Support Status

| Language | Detection | String Extraction | Stack Strings | Notes |
|----------|-----------|-------------------|--------------|-------|
| Go       | ✓ | ✓ | ✓ | Supports versions 1.12, 1.16, 1.18, 1.20 |
| Rust     | ✓ | ✓ | - | Version detection via commit hash database |
| .NET     | ✓ | - | - | Currently only detection is supported |

Sources: [floss/language/identify.py:177-197](), [floss/language/identify.py:68-96]()

---

