<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara · page 4 Pattern Matching Engine · fetched 2026-11-16 -->

# Pattern Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/ahocorasick.c](libyara/ahocorasick.c)
- [libyara/atoms.c](libyara/atoms.c)
- [libyara/hex_grammar.c](libyara/hex_grammar.c)
- [libyara/hex_grammar.h](libyara/hex_grammar.h)
- [libyara/hex_grammar.y](libyara/hex_grammar.y)
- [libyara/include/yara/ahocorasick.h](libyara/include/yara/ahocorasick.h)
- [libyara/include/yara/atoms.h](libyara/include/yara/atoms.h)
- [libyara/include/yara/limits.h](libyara/include/yara/limits.h)
- [libyara/include/yara/re.h](libyara/include/yara/re.h)
- [libyara/include/yara/types.h](libyara/include/yara/types.h)
- [libyara/re.c](libyara/re.c)
- [libyara/re_grammar.c](libyara/re_grammar.c)
- [libyara/re_grammar.h](libyara/re_grammar.h)
- [libyara/re_grammar.y](libyara/re_grammar.y)
- [libyara/scan.c](libyara/scan.c)
- [libyara/scanner.c](libyara/scanner.c)
- [tests/test-alignment.c](tests/test-alignment.c)
- [tests/test-api.c](tests/test-api.c)
- [tests/test-atoms.c](tests/test-atoms.c)
- [tests/util.c](tests/util.c)
- [tests/util.h](tests/util.h)

</details>



The Pattern Matching Engine is the core component of YARA responsible for efficiently locating patterns within the data being scanned. It implements several algorithms and techniques to quickly identify potential matches and then verify them. This page explains how the pattern matching engine works, its key components, and the underlying algorithms that make efficient pattern matching possible.

For information about the Rule Compilation process that prepares patterns for matching, see [Rule Compilation and Parsing](#2). For details on how YARA scans files and memory, see [Rule Scanning and Execution](#3).

## Architecture Overview

The Pattern Matching Engine combines several techniques to achieve efficient pattern matching:

```mermaid
flowchart TD
    subgraph "Pattern Matching Process"
        Input["Input Data"] --> AC["Aho-Corasick Automaton"]
        AC --> PotentialMatches["Potential Matches"]
        PotentialMatches --> Verification["Match Verification"]
        Verification --> RE["Regular Expression Engine"]
        Verification --> HEX["Hex Pattern Verification"]
        RE & HEX --> Matches["Confirmed Matches"]
    end

    subgraph "Preprocessing"
        Rules["YARA Rules"] --> Compiler["Rule Compiler"]
        Compiler --> AtomExtraction["Atom Extraction"]
        AtomExtraction --> AhoCorasick["Build Aho-Corasick Automaton"]
        Compiler --> RegexCompilation["Regex Compilation"]
    end

    AtomExtraction -.-> AC
    RegexCompilation -.-> RE
```

Sources: [libyara/re.c:30-38](), [libyara/atoms.c:30-78](), [libyara/ahocorasick.c:1-28](), [libyara/scanner.c:45-204]()

The pattern matching process consists of two main phases:
1. **Filtering Phase**: Using the Aho-Corasick automaton to quickly identify potential matches
2. **Verification Phase**: Verifying potential matches using more detailed pattern matching

## Atoms: The Foundation of Efficient Matching

### What Are Atoms?

Atoms are small, fixed-length substrings extracted from patterns that are used as anchors for the initial matching phase. They function as a filtering mechanism - if an atom isn't found in the input data, the pattern it belongs to cannot possibly match.

```mermaid
flowchart LR
    subgraph "Atom Examples"
        direction LR
        Pattern1["Hex Pattern: { 01 02 03 04 05 ?? 06 07 08 [1-2] 09 0A }"]
        Atoms1["Atoms: '01 02 03 04 05', '06 07 08', '09 0A'"]
        
        Pattern2["Regexp: /abc.*ed[0-9]+fgh/"]
        Atoms2["Atoms: 'abc', 'ed', 'fgh'"]
    end
    
    Pattern1 --> Atoms1
    Pattern2 --> Atoms2
```

Sources: [libyara/atoms.c:30-58]()

Atoms have a maximum length of `YR_MAX_ATOM_LENGTH` (defined as 4 in [libyara/include/yara/limits.h:67]()), which is a configurable parameter. The engine always tries to use the most distinctive atoms possible to minimize false positives during the filtering phase.

### Atom Extraction

Atoms are extracted from both regular expressions and hex strings:

```mermaid
flowchart TD
    subgraph "Atom Extraction Process"
        RegexOrHex["Regex or Hex Pattern"] --> Parse["Parse Pattern"]
        Parse --> Extract["Extract Atoms"]
        Extract --> Assess["Assess Atom Quality"]
        Assess --> Select["Select Best Atoms"]
        Select --> AtomTree["Build Atom Tree"]
    end
```

Sources: [libyara/atoms.c:80-626]()

When multiple atoms are possible, YARA builds an atom tree to represent the possible combinations of atoms that can be searched:

```mermaid
flowchart TD
    subgraph "Atom Tree Example"
        OR["OR"] --> A["Atom 'Look'"]
        OR --> AND["AND"]
        OR --> C["Atom 'this'"]
        AND --> B1["Atom 'at'"]
        AND --> B2["Atom 'into'"]
    end
```

Sources: [libyara/atoms.c:59-77]()

### Atom Quality

Not all atoms are equally useful for efficient matching. YARA assigns a quality score to atoms based on:

1. Length of the atom
2. Byte diversity within the atom
3. Presence of common bytes (like 0x00, 0xFF)
4. Number of masked bytes (wildcards)

```mermaid
flowchart TD
    subgraph "Atom Quality Assessment"
        Atom["Atom"] --> Length["Length Assessment"]
        Atom --> Diversity["Byte Diversity"]
        Atom --> CommonBytes["Common Byte Check"]
        Atom --> Wildcards["Wildcard Analysis"]
        
        Length & Diversity & CommonBytes & Wildcards --> Score["Quality Score"]
    end
```

Sources: [libyara/atoms.c:106-202]()

Atoms with higher quality scores provide more efficient filtering. For example, an atom consisting of four unique bytes has a higher quality than an atom with four identical bytes or an atom containing common values like 0x00.

## Aho-Corasick Algorithm

The Aho-Corasick algorithm is a string-searching algorithm that efficiently locates multiple patterns in a text simultaneously. YARA uses this algorithm to search for all the atoms extracted from patterns in a single pass through the input data.

### Automaton Construction

```mermaid
flowchart TD
    subgraph "Aho-Corasick Automaton Construction"
        Atoms["Atom Collection"] --> BuildTrie["Build Trie Structure"]
        BuildTrie --> CreateFailureLinks["Create Failure Links"]
        CreateFailureLinks --> OptimizeLinks["Optimize Failure Links"]
        OptimizeLinks --> BuildTable["Build Transition Table"]
    end
```

Sources: [libyara/ahocorasick.c:216-326](), [libyara/ahocorasick.c:360-398]()

The Aho-Corasick automaton is built in several steps:
1. Construction of a trie from all atoms
2. Creation of failure links that indicate where to continue matching when a character doesn't match
3. Optimization of failure links to improve performance
4. Construction of an efficient transition table

### Matching Process

During scanning, the Aho-Corasick algorithm efficiently processes the input data one byte at a time:

```mermaid
flowchart TD
    subgraph "Aho-Corasick Scanning"
        Start["Start State"] --> ReadByte["Read Input Byte"]
        ReadByte --> Transition["Transition to Next State"]
        Transition --> CheckMatch["Check for Match"]
        CheckMatch --> |"No Match"|ReadNext["Read Next Byte"]
        CheckMatch --> |"Match Found"|ReportMatch["Report Potential Match"]
        ReadNext --> Transition
        ReportMatch --> ReadNext
    end
```

Sources: [libyara/scanner.c:74-152]()

Each time a match is found in the Aho-Corasick automaton, it represents a potential match for one or more patterns. These potential matches are then verified using more detailed pattern matching.

## Regular Expression Engine

YARA implements a regular expression engine based on Thompson's algorithm, which constructs a non-deterministic finite automaton (NFA) to represent the regular expression.

### Regex Compilation

```mermaid
flowchart TD
    subgraph "Regular Expression Compilation"
        RegexPattern["Regex Pattern"] --> Parse["Parse Regex"]
        Parse --> AST["Build Abstract Syntax Tree"]
        AST --> EmitCode["Emit Bytecode"]
        EmitCode --> CompiledRegex["Compiled Regex"]
    end
```

Sources: [libyara/re.c:202-220](), [libyara/re.c:1203-1220]()

The regex compilation process transforms a pattern string into executable bytecode:
1. The pattern is parsed into an abstract syntax tree (AST)
2. The AST is traversed to emit bytecode
3. The bytecode is used by the matcher to perform matching

### Regex Execution

```mermaid
flowchart TD
    subgraph "Regex Matching Process"
        Input["Input Data"] --> Initialize["Initialize Fibers"]
        Initialize --> Execute["Execute NFA"]
        Execute --> Fibers["Create/Destroy Fibers"]
        Fibers --> ExecuteMore["Continue Execution"]
        ExecuteMore --> MatchFound["Match Found"]
        ExecuteMore --> NoMatch["No Match"]
    end
```

Sources: [libyara/re.c:1222-1322]()

The regular expression engine uses a "fiber" (thread) based execution model:
1. Each active state in the NFA is represented by a fiber
2. Fibers are created and destroyed as needed during matching
3. When a fiber reaches an accept state, a match is reported

## Match Verification Process

When the Aho-Corasick automaton identifies a potential match, further verification is required to confirm if the full pattern matches:

```mermaid
flowchart TD
    subgraph "Match Verification Process"
        PotentialMatch["Potential Match from Aho-Corasick"] --> CheckType["Check Pattern Type"]
        CheckType --> |"Regex"|VerifyRegex["Verify with Regex Engine"]
        CheckType --> |"Hex String"|VerifyHex["Verify Hex Pattern"]
        CheckType --> |"Exact String"|VerifyString["Verify String Match"]
        
        VerifyRegex & VerifyHex & VerifyString --> |"Success"|ConfirmMatch["Confirm Match"]
        VerifyRegex & VerifyHex & VerifyString --> |"Failure"|Discard["Discard Match"]
        
        ConfirmMatch --> Chained{Is Chained?}
        Chained --> |"Yes"|VerifyChain["Verify Chain Conditions"]
        Chained --> |"No"|RecordMatch["Record Match"]
        VerifyChain --> |"Success"|RecordMatch
        VerifyChain --> |"Failure"|Discard
    end
```

Sources: [libyara/scan.c:784-920](), [libyara/scan.c:406-636]()

The verification process depends on the pattern type:
1. **Regular Expressions**: The regex engine verifies if the pattern matches at the given position
2. **Hex Patterns**: The hex pattern matching code verifies if the pattern matches at the position
3. **Exact Strings**: A direct comparison verifies if the string matches

For chained patterns (e.g., `{ 01 02 03 [0-10] 04 05 06 }`), additional verification ensures that all parts of the chain match with the correct distances between them.

## Performance Considerations

The Pattern Matching Engine includes several optimizations to maximize performance:

1. **Atom Selection**: Choosing high-quality atoms reduces false positives
2. **Aho-Corasick Optimization**: Optimizing failure links and transition tables
3. **Fast Path for Simple Patterns**: Simple patterns can bypass the regular expression engine
4. **Memory Management**: Efficient memory management with fiber pools

```mermaid
flowchart TD
    subgraph "Performance Optimizations"
        Atom["Atom Quality Assessment"] --> Filter["Minimize False Positives"]
        AC["Aho-Corasick Optimizations"] --> Transitions["Efficient Transitions"]
        FastPath["Fast Path Execution"] --> SkipRE["Skip Full Regex for Simple Patterns"]
        MemPool["Memory Pooling"] --> Reuse["Reuse Allocations"]
    end
```

Sources: [libyara/atoms.c:106-305](), [libyara/ahocorasick.c:360-398](), [libyara/re.c:1222-1350]()

The engine also includes mechanisms to detect when matching is becoming too slow or consuming too many resources, allowing for timely termination of problematic scans.

## String Matching Types

YARA supports several types of string matching:

| String Type | Description | Matching Mechanism |
|-------------|-------------|-------------------|
| Text String | Plain text string | Direct comparison or case-insensitive comparison |
| Hex String | Binary pattern with wildcards | Specialized hex pattern matcher |
| Regular Expression | PCRE-like patterns | Thompson NFA-based regexp engine |
| Wide String | UTF-16LE encoded strings | Specialized wide string matching |
| XOR String | Strings encoded with XOR | XOR-aware matching |
| Base64 String | Base64 encoded strings | Converted to regex alternatives |

Sources: [libyara/scan.c:142-255]()

Each string type has specialized matching functions optimized for the specific characteristics of that type.

## Integration with Scanning Process

The Pattern Matching Engine integrates with the scanner module to perform complete file/memory scans:

```mermaid
flowchart TD
    subgraph "Scanning Process"
        Input["Input Data"] --> Blocks["Memory Blocks"]
        Blocks --> ForEachBlock["For Each Block"]
        ForEachBlock --> ScanBlock["Scan Block"]
        ScanBlock --> ACMatch["Aho-Corasick Matching"]
        ACMatch --> Verify["Verify Matches"]
        Verify --> CollectResults["Collect Results"]
        CollectResults --> EvalRules["Evaluate Rules"]
    end
```

Sources: [libyara/scanner.c:464-555]()

The scanning process handles:
1. Breaking input into manageable blocks
2. Applying the pattern matching engine to each block
3. Collecting and organizing match results
4. Evaluating rule conditions based on matches

## Conclusion

YARA's Pattern Matching Engine combines multiple techniques to achieve efficient and accurate pattern matching across a variety of pattern types. By using atom extraction, the Aho-Corasick algorithm, and a specialized regular expression engine, it can quickly identify patterns in large amounts of data while minimizing false positives.

The engine is designed with flexibility and performance in mind, allowing it to handle complex pattern matching tasks efficiently while providing detailed match information that can be used for rule evaluation and threat detection.

Sources: [libyara/re.c](), [libyara/atoms.c](), [libyara/ahocorasick.c](), [libyara/scanner.c]()

---

