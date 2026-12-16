<!-- source: DeepWiki mcp.deepwiki.com · repo SentineLabs/aevt_decompile · page 2 Core Tool Architecture (main.m) · fetched 2026-11-16 -->

# Core Tool Architecture (main.m)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aevt_decompile/main.m](aevt_decompile/main.m)

</details>



The `aevt_decompile` utility is implemented as a single-file Objective-C command-line tool centered around `main.m` [aevt_decompile/main.m:1-3]. Its primary responsibility is acting as an intermediary parser and annotator that transforms the raw, cryptic text output of `applescript-disassembler.py` into a human-readable format rich with Apple Event descriptions, resolved four-character codes (OSTypes/AEVT), and decoded string literals [aevt_decompile/main.m:11-13].

## Pipeline Overview

The tool follows a classic sequential data processing pipeline: **Ingest $\rightarrow$ Parse $\rightarrow$ Annotate $\rightarrow$ Emit**. 

```mermaid
graph TD
    A["Disassembler Output File"] -->|"NSURL fileURLWithPath"| B["main() Ingest [aevt_decompile/main.m:40-46]"]
    B -->|"componentsSeparatedByCharactersInSet"| C["Line Parser Loop [aevt_decompile/main.m:71-73]"]
    C -->|"Token Matching (CNSTNT, FIXNUM, DESCRP, etc.)"| D["Annotation Engine [aevt_decompile/main.m:75-139]"]
    D -->|"Helper Routines (hexfunc, human_readable_code, decode)"| E["NSMutableString Output Buffer [aevt_decompile/main.m:56]"]
    E -->|"Written/Printed Result"| F["Annotated Script Output"]
```
*Sources: [aevt_decompile/main.m:40-139]*

1. **Ingest**: The tool accepts a single file path argument from the command line, loads it via `Foundation`'s `NSURL` and `NSString` string-loading APIs, and validates the file contents [aevt_decompile/main.m:42-49].
2. **Parse**: The file contents are split into individual lines using newline character sets [aevt_decompile/main.m:71]. Each line is inspected for specific token strings (`CNSTNT`, `FIXNUM`, `DESCRP`, `HEXTXT`, `EVNTID`, etc.) defined as constant prefix strings [aevt_decompile/main.m:58-70].
3. **Annotate**: Depending on the matched token, specialized blocks extract raw hexadecimal values or offsets, invoke translation functions, and format explanatory comments [aevt_decompile/main.m:75-139].
4. **Emit**: Annotated lines are aggregated into an `NSMutableString` buffer for final presentation [aevt_decompile/main.m:56].

---

## Architectural Mapping: Natural Language to Code Entities

To bridge high-level decompilation concepts with the actual codebase implementation in `main.m`, the following mapping associates system responsibilities with their concrete functions and token identifiers:

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Token Classification"]
        B["Apple Event Resolution"]
        C["String Deobfuscation"]
        D["Application Dictionary Lookup"]
    end

    subgraph "Code Entity Space"
        E["main() token matchers [aevt_decompile/main.m:75-139]"]
        F["human_readable_code() & aevt_divide() [aevt_decompile/main.m:31-36]"]
        G["decode() & hexfunc() [aevt_decompile/main.m:34-35]"]
        H["locateAppSDEF() [aevt_decompile/main.m:37]"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Sources: [aevt_decompile/main.m:31-37], [aevt_decompile/main.m:75-139]*

---

## Core Pipeline Sub-Topics

The architecture of `main.m` is divided into three distinct functional areas, detailed in the respective child pages:

### 1. Line Parsing and Token Handling
The core loop iterates over every line of the disassembler output, matching against known AppleScript bytecode tokens such as `CNSTNT`, `FIXNUM`, `DESCRP`, `HEXTXT`, `EVNTID`, `POMGSD`, and `PUSLIT`/`PUSGLB`/`PUSHME` [aevt_decompile/main.m:58-73]. 
* For details, see [Line Parsing and Token Handling](#2.1).

### 2. Apple Event Code Resolution
When constant tokens or event identifiers are encountered, `main.m` extracts raw hex values and translates them into meaningful terminology using `human_readable_code`, macOS SDK framework headers (`ae_frameworks`), division routines (`aevt_divide`/`aevt_group`), and `.sdef` dictionary paths [aevt_decompile/main.m:31-36].
* For details, see [Apple Event Code Resolution](#2.2).

### 3. String Decoding Helpers
Malicious run-only scripts frequently obfuscate strings and payload references. Helper functions like `hexfunc` (hex-to-ASCII conversion), `decode` (byte-offset deobfuscation), `locateAppSDEF`, and output formatting passes clean up and reveal hidden artifacts [aevt_decompile/main.m:34-37].
* For details, see [String Decoding Helpers](#2.3).

---

