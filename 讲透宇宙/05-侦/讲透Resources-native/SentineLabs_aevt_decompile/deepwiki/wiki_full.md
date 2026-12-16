# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aevt_decompile/main.m](aevt_decompile/main.m)

</details>



## Purpose and Scope

`aevt_decompile` is a command-line utility written in Objective-C designed to process and enrich the output of disassembled run-only AppleScript files (`aevt_decompile/main.m:11-13`, `README.md:5`). Because compiled or "run-only" AppleScript binaries conceal their source code and internal event structures, analysts rely on disassemblers to inspect bytecode execution. `aevt_decompile` bridges the gap between raw disassembler text and human-readable analysis by annotating Apple Event (`AEVT`) codes, decoding obfuscated strings, converting hard-coded hex numbers to decimals, and identifying targeted applications (`README.md:9-14`).

Sources: `aevt_decompile/main.m:11-15`, `README.md:5-14`

## Upstream Dependency and Malware Analysis Role

The tool serves as a secondary processing stage in macOS malware analysis workflows involving malicious AppleScripts (`aevt_decompile/main.m:11-13`, `README.md:7`). It does not parse binary AppleScripts directly; instead, it consumes text output produced by the upstream tool `applescript-disassembler` (`README.md:7`). 

```mermaid
graph TD
    A["RunOnlyAppleScript"] -->| "Disassembles via applescript-disassembler" | B["DisassemblerTextOutput"]
    B -->| "Parsed by main.m" | C["aevt_decompile"]
    C -->| "Outputs annotated script" | D["AnnotatedOutput"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `aevt_decompile/main.m:11-21`, `README.md:5-8`

By mapping low-level tokens—such as `CNSTNT`, `FIXNUM`, `DESCRP`, and `PUSLIT`—to recognizable Apple Event terminology and readable ASCII strings, `aevt_decompile` assists security researchers in uncovering the intent of malicious run-only scripts (`aevt_decompile/main.m:58-70`, `README.md:9-14`).

Sources: `aevt_decompile/main.m:58-70`, `README.md:9-14`

## Child Pages

For further details on setup, execution, and analysis pipelines, refer to the following child pages:

- [Getting Started & Usage](#1.1) — Details on building the project with Xcode, CLI execution via `aevt_decompile <file>`, input file requirements, and output generation at `~/Desktop/<file>.out`.
- [Analysis Workflow](#1.2) — End-to-end instructions on disassembling run-only AppleScript samples, executing `aevt_decompile`, and interpreting the resulting annotations.

Sources: `aevt_decompile/main.m:17-22`, `README.md:9-20`

---

# Page: Getting Started & Usage

# Getting Started & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aevt_decompile.xcodeproj/project.pbxproj](aevt_decompile.xcodeproj/project.pbxproj)

</details>



## Purpose and Scope

This page covers the build process, configuration, and command-line execution of `aevt_decompile`. The tool acts as a post-processor for disassembled run-only AppleScripts originally processed by `applescript-disassembler`. It parses textual token streams, resolves Apple Event (`AEVT`) codes, decodes hex strings, and writes a fully annotated version to the user's desktop without modifying the original input [README.md:5-21]().

---

## Building with Xcode

The project is structured as a standard macOS command-line tool target within an Xcode project wrapper (`aevt_decompile.xcodeproj`) [aevt_decompile.xcodeproj/project.pbxproj:83-84](). 

### Xcode Project Configuration

The project targets macOS 10.15 or later (`MACOSX_DEPLOYMENT_TARGET = 10.15`) [aevt_decompile.xcodeproj/project.pbxproj:180-180] and compiles a single Objective-C source file, `main.m`, packaged inside the `aevt_decompile` native target (`PBXNativeTarget`) [aevt_decompile.xcodeproj/project.pbxproj:27-27, 67-85](). 

```mermaid
graph TD
    Project["PBXProject aevt_decompile"] --> Target["PBXNativeTarget aevt_decompile"]
    Target --> SourcesPhase["PBXSourcesBuildPhase"]
    SourcesPhase --> SourceFile["PBXFileReference main.m"]
    Target --> BuildConfigs["XCBuildConfiguration Debug/Release"]
    BuildConfigs --> SDK["SDKROOT macosx (10.15+)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Xcode target build configuration mapping to project entities.*

**Sources:** `[aevt_decompile.xcodeproj/project.pbxproj:27-27](), [aevt_decompile.xcodeproj/project.pbxproj:67-85](), [aevt_decompile.xcodeproj/project.pbxproj:116-125](), [aevt_decompile.xcodeproj/project.pbxproj:127-187]()`

### Compilation Steps

1. Open `aevt_decompile.xcodeproj` in Xcode.
2. Select the `aevt_decompile` scheme and target the **My Mac** destination.
3. Build the project using `Cmd + B`. The build system invokes the compiler on `main.m` [aevt_decompile.xcodeproj/project.pbxproj:116-125]() and places the resulting Mach-O executable binary into the `BUILT_PRODUCTS_DIR` [aevt_decompile.xcodeproj/project.pbxproj:26-26]().

**Sources:** `[aevt_decompile.xcodeproj/project.pbxproj:26-26](), [aevt_decompile.xcodeproj/project.pbxproj:116-125]()`

---

## Command-Line Usage and Execution Flow

Once built, `aevt_decompile` is executed from the command line, taking a single text file input produced by `applescript-disassembler` [README.md:7-16]().

### CLI Syntax

```bash
aevt_decompile <file>
```

Where `<file>` is the path to the disassembler output file [README.md:16-18](). The tool operates non-destructively, meaning the source `<file>` is never written to or altered during processing [README.md:21-21]().

```mermaid
graph TD
    CLI["CLI Input: aevt_decompile <file>"] --> MainEntry["main() Execution"]
    MainEntry --> ReadFile["Read Disassembled Text File"]
    ReadFile --> ProcessTokens["Parse & Annotate Tokens"]
    ProcessTokens --> WriteOutput["Emit Annotated File"]
    WriteOutput --> DesktopOutput["~/Desktop/<file>.out"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution data flow from CLI invocation to desktop output emission.*

**Sources:** `[README.md:5-21]()`

---

## Input Format and Output Specification

### Input Format
The expected input is a structured text file generated by `applescript-disassembler`, which breaks down the compiled AppleScript bytecodes into tokenized lines containing constants, fixnums, descriptors, hex texts, event IDs, and script object identifiers [README.md:5-8]().

### Output Destination and Naming
`aevt_decompile` automatically routes its output to the current user's desktop directory, appending `.out` to the input filename:

```text
~/Desktop/<file>.out
```

### Output Annotations
The resulting file contains enriched context alongside the original disassembled text, including:
1. Resolved `AEVT` (Apple Event) codes matched with human-readable descriptions [README.md:9-11]().
2. Decoded hard-coded strings derived from obfuscated byte streams [README.md:9-12]().
3. Decimal representations of hard-coded hexadecimal integers (`FIXNUM`, `HEXTXT`) [README.md:9-13]().
4. Extracted target application bundle identifiers or names [README.md:9-14]().

**Sources:** `[README.md:5-21]()`

---

# Page: Analysis Workflow

# Analysis Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aevt_decompile/main.m](aevt_decompile/main.m)

</details>



The purpose of this page is to detail the end-to-end analysis workflow for investigating run-only AppleScript malware using `aevt_decompile` in conjunction with upstream disassembler tools. Because run-only AppleScripts are compiled bytecode blobs containing encrypted or tokenized Apple Events (AEVT) and strings, standard analysis tools cannot read them directly. This workflow bridges raw binary run-only scripts to human-readable decompiled logic.

Sources: [aevt_decompile/main.m:11-23](), [README.md:5-14]()

---

## 1. End-to-End Pipeline Overview

The analysis pipeline consists of three primary stages:
1. **Disassembly**: Converting the compiled binary run-only AppleScript into a structured text format containing bytecode tokens and constants using `applescript-disassembler.py` [README.md:7]().
2. **Decompilation and Annotation**: Passing the disassembler text output through `aevt_decompile`, which parses token streams (such as `CNSTNT`, `FIXNUM`, and `DESCRP`), queries Apple Event frameworks, and appends semantic annotations [aevt_decompile/main.m:40-139](), [README.md:9-14]().
3. **Interpretation**: Reviewing the generated `.out` report located on the desktop to identify targeted applications, event codes, and deobfuscated strings [README.md:9-20]().

```mermaid
graph TD
    A["RunOnlyAppleScript"] -->|"applescript-disassembler.py"| B["DisassemblyTextOutput.txt"]
    B -->|"aevt_decompile <file>"| C["main.m"]
    C -->|"Token Parsing"| D["CNSTNT / FIXNUM / DESCRP Handlers"]
    D -->|"SDK & SDEF Lookups"| E["human_readable_code & hexfunc"]
    E -->|"Annotated Output"| F["DesktopOutput.out"]

    subgraph "Code Entity Space"
        C
        D
        E
    end

    subgraph "Natural Language Space"
        A
        B
        F
    end
```

Sources: [aevt_decompile/main.m:17-23](), [README.md:7-20]()

---

## 2. Step-by-Step Execution Workflow

### Step 1: Disassemble the Run-Only Script
Run the upstream Python disassembler to extract the raw bytecode instructions and operand tokens from the target binary file into an intermediate text file:

```bash
python applescript-disassembler.py malicious_sample.scpt > disassembled_output.txt
```

### Step 2: Run `aevt_decompile`
Feed the intermediate text file into the `aevt_decompile` binary [README.md:16]():

```bash
aevt_decompile disassembled_output.txt
```

The tool reads the file contents via `[Foundation/Foundation.h]([aevt_decompile/main.m:29]())` utilities, iterates through each line, and looks for specific token signatures [aevt_decompile/main.m:45-73]().

### Step 3: Output Generation
By default, `aevt_decompile` non-destructively processes the file and writes the annotated output to the user's desktop under `~/Desktop/<file>.out` [README.md:20-21]().

```mermaid
graph LR
    Input["disassembled_output.txt"] --> Main["main.m (argc == 2)"]
    Main --> Reader["NSString stringWithContentsOfURL"]
    Reader --> Loop["componentsSeparatedByCharactersInSet"]
    Loop --> Matcher{"Token Match?"}
    Matcher -->|CNSTNT| HandlerC["Constant & AEVT Resolution"]
    Matcher -->|FIXNUM| HandlerF["Decimal Conversion"]
    Matcher -->|DESCRP| HandlerD["Target Application Extraction"]
    HandlerC --> Writer["NSMutableString output"]
    HandlerF --> Writer
    HandlerD --> Writer
    Writer --> Desktop["~/Desktop/<file>.out"]
```

Sources: [aevt_decompile/main.m:40-73](), [README.md:16-21]()

---

## 3. Interpreting Annotations

When analyzing the generated `.out` file, researchers will encounter several types of inline annotations appended by `aevt_decompile`:

| Token Type | Code Substring Pattern | Annotation Action | Example Output Format |
| :--- | :--- | :--- | :--- |
| **`CNSTNT`** | `constant value=0x` + `PushLiteral`/`PushGlobal` | Extracts hex constants, decodes via `hexfunc()`, and resolves to human-readable Apple Event terms via `human_readable_code()` [aevt_decompile/main.m:75-103]() | `constant value=0x... \n  ;  'some_command'` |
| **`FIXNUM`** | `fixnum value=0x` | Parses hardcoded hexadecimal integers and appends their decimal base-10 equivalent [aevt_decompile/main.m:116-128]() | `fixnum value=0x000A  ;  Decimal value = 10` |
| **`DESCRP`** | `Descriptor type=` | Inspects targeted application paths (e.g., `.app\x...`) and extracts bundle identifiers or app names [aevt_decompile/main.m:137-139]() | Targeted application metadata and paths |

Sources: [aevt_decompile/main.m:58-70](), [aevt_decompile/main.m:75-139]()

---

# Page: Core Tool Architecture (main.m)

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

# Page: Line Parsing and Token Handling

# Line Parsing and Token Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aevt_decompile/main.m](aevt_decompile/main.m)

</details>



## Purpose and Scope

This section details the line-by-line parsing architecture and token handling mechanisms implemented in `aevt_decompile/main.m`. The tool ingests raw textual output generated by `applescript-disassembler.py`, splits the stream into discrete lines, and evaluates them against specific bytecode token signatures (`CNSTNT`, `FIXNUM`, `DESCRP`, `HEXTXT`, `EVNTID`, `POMGSD`, `PUSLIT`, `PUSGLB`, `PUSHME`). Matched tokens undergo targeted string extraction, hex-to-ASCII decoding, and Apple Event dictionary resolution to append human-readable annotations.

Sources: `[aevt_decompile/main.m:11-115]()`

---

## Token Definition Constants

The parsing engine defines target token prefixes as `NSString` constants inside `main()` [aevt_decompile/main.m:40-70](). These identifiers correspond to disassembler instruction markers found in run-only AppleScript binaries:

* `CNSTNT` (`constant value=0x`): Represents constant literal values [aevt_decompile/main.m:58]()
* `FIXNUM` (`fixnum value=0x`): Represents fixed-width integer numerical values [aevt_decompile/main.m:59]()
* `DESCRP` (`Descriptor type=`): Represents Apple Event descriptors [aevt_decompile/main.m:60]()
* `HEXTXT` (`type=special value=nil>, <Value type=string value=`): Represents string/special value bindings [aevt_decompile/main.m:61]()
* `EVNTID` (`event_identifier`): Represents Apple Event target IDs [aevt_decompile/main.m:62]()
* `POMGSD` (`PositionalMessageSend`): Represents positional message sends [aevt_decompile/main.m:63]()
* `PUSHME` (`PushMe`): Represents stack push operations [aevt_decompile/main.m:64]()
* `PUSLIT` (`PushLiteral`): Stack push literal instruction [aevt_decompile/main.m:68]()
* `PUSGLB` (`PushGlobal`): Stack push global instruction [aevt_decompile/main.m:69]()

Sources: `[aevt_decompile/main.m:40-70]()`

---

## Line Iteration and Matching Architecture

The disassembler output file is read into memory as a single UTF-8 string and split into an `NSArray` of lines using the newline character set [aevt_decompile/main.m:45-71](). A `for` loop iterates over each line (`thisLine`), evaluating conditional clauses to route the text through specialized parsing routines.

```mermaid
graph TD
    A["main"] --> B["NSString *contents"]
    B --> C["componentsSeparatedByCharactersInSet:NSCharacterSet.newlineCharacterSet"]
    C --> D["for (NSString *thisLine in lines)"]
    D --> E{"[thisLine containsString:CNSTNT]?"}
    E -- Yes --> F{"[thisLine containsString:PUSLIT] || [thisLine containsString:PUSGLB]?"}
    E -- No --> G{"[thisLine containsString:FIXNUM]?"}
    F -- Yes --> H["Extract Hex & Resolve human_readable_code()"]
    F -- No --> I["Append Line Unchanged"]
    G -- Yes --> J["Extract Integer & Convert via strtol()"]
    G -- No --> K["Evaluate DESCRP / HEXTXT / EVNTID"]
```
*Figure 2.1.1: Natural Language Space to Code Entity Space mapping for line ingestion and token branching.*

Sources: `[aevt_decompile/main.m:45-136]()`

---

## Detailed Token Handlers

### CNSTNT Handler (Constant Values)

When a line contains the `CNSTNT` signature, the parser performs a secondary check for stack operation prefixes `PUSLIT` or `PUSGLB` [aevt_decompile/main.m:75-77](). 

1. **Extraction**: The line is split by `=` characters (`componentsSeparatedByString:@"="`), targeting the trailing hex payload [aevt_decompile/main.m:79-87]().
2. **Decoding**: If the hex token length exceeds 7 characters, a substring is extracted and passed to `hexfunc()` and `human_readable_code()` [aevt_decompile/main.m:85-89]().
3. **Fallbacks**: If standard code resolution yields no results, `aevt_divide()` attempts block splitting, falling back to a formatted string constant label [aevt_decompile/main.m:91-102]().
4. **Annotation**: The annotated string is appended to the output buffer [aevt_decompile/main.m:103]().

Sources: `[aevt_decompile/main.m:75-115]()`

### FIXNUM Handler (Fixed-Width Integers)

When a line matches the `FIXNUM` token, the parser extracts the hexadecimal integer value embedded between the final `=` and `>` delimiters [aevt_decompile/main.m:116-126]().

1. **Range Location**: Uses `rangeOfString:@">" options:NSBackwardsSearch` and `rangeOfString:@"=" options:NSBackwardsSearch` to bound the hex payload [aevt_decompile/main.m:119-122]().
2. **Decimal Conversion**: Converts the extracted substring to a decimal integer using `strtol(intnumStr.UTF8String, NULL, 16)` [aevt_decompile/main.m:128]().
3. **Appending**: Appends the original line alongside its decimal equivalent ` ; Decimal value = %lu` to the output buffer [aevt_decompile/main.m:128]().

Sources: `[aevt_decompile/main.m:116-136]()`

---

## Token Processing Data Flow

```mermaid
graph TD
    subgraph "Token Space"
        T1["CNSTNT + PUSLIT/PUSGLB"]
        T2["FIXNUM"]
        T3["DESCRP"]
    end

    subgraph "Function Processing Space"
        F1["hexfunc()"]
        F2["human_readable_code()"]
        F3["aevt_divide()"]
        F4["strtol()"]
    end

    subgraph "Output Buffer"
        O1["[output appendString:]"]
    end

    T1 --> F1
    F1 --> F2
    F2 -->|Empty Result| F3
    F3 --> O1
    T2 --> F4
    F4 --> O1
    T3 --> O1
```
*Figure 2.1.2: End-to-end data flow from token detection through decoding functions to the mutable output buffer.*

Sources: `[aevt_decompile/main.m:58-139]()`

---

# Page: Apple Event Code Resolution

# Apple Event Code Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aevt_decompile/main.m](aevt_decompile/main.m)

</details>



## Purpose and Scope
This section details the Apple Event code resolution mechanism within `aevt_decompile`. The primary responsibility of this subsystem is to translate raw hexadecimal strings and four-character codes (`OSTypes`) extracted from disassembler outputs into human-readable Apple Event terminology. This process relies on SDK header lookups via `ae_frameworks()`, string formatting utilities like `aevt_divide()` and `aevt_group()`, dictionary lookups through `human_readable_code()`, and application scripting definition (`.sdef`) search paths managed by `locateAppSDEF()`.

Sources: [aevt_decompile/main.m:31-37]()

---

## Core Resolution Functions and Signatures
The Objective-C pipeline defines several signature prototypes in `[aevt_decompile/main.m:31-37]()` to handle different stages of Apple Event code resolution:

*   `ae_frameworks()`: Returns an `NSArray` containing framework paths or SDK locations used for header lookups [aevt_decompile/main.m:31-31]().
*   `aevt_divide()`: Takes a hex string parameter and formats or splits it for parsing [aevt_decompile/main.m:32-32]().
*   `aevt_group()`: Groups code strings into structured representations [aevt_decompile/main.m:33-33]().
*   `human_readable_code()`: Queries known dictionaries or headers for a given search string to retrieve human-readable identifiers [aevt_decompile/main.m:36-36]().
*   `locateAppSDEF()`: Locates target application `.sdef` dictionary files for dictionary-based event resolution [aevt_decompile/main.m:37-37]().

Sources: [aevt_decompile/main.m:31-37]()

---

## Resolution Data Flow and Token Integration
During line-by-line text parsing of the disassembler output, lines containing constant values (`CNSTNT`) accompanied by push operations (`PUSLIT` or `PUSGLB`) are intercepted for Apple Event code resolution [aevt_decompile/main.m:75-77](). 

The resolution pipeline extracts the hex value, converts it using `hexfunc()`, and queries `human_readable_code()` [aevt_decompile/main.m:88-89](). If a match is not found directly, it falls back to `aevt_divide()` or formats it as a generic string constant [aevt_decompile/main.m:91-102]().

```mermaid
title "AppleEventResolutionFlow"

graph TD
    A["ParsedLine"] --> B{{"Contains CNSTNT & PUSLIT/PUSGLB"}}
    B -->|Yes| C["ExtractHexValue"]
    C --> D["hexfunc"]
    D --> E["human_readable_code"]
    E --> F{{"Match Found?"}}
    F -->|Yes| G["AppendAnnotatedOutput"]
    F -->|No| H["aevt_divide"]
    H --> I{{"Divide Success?"}}
    I -->|Yes| G
    I -->|No| J["FormatStringConstant"]
    J --> G
    B -->|No| K["ReturnUnchangedLine"]

    classDef default font-family:monospace;
```

Sources: [aevt_decompile/main.m:75-103]()

---

## Natural Language to Code Entity Space Mapping
The resolution system bridges high-level AppleScript terms and raw runtime codes by linking SDK definitions, `.sdef` dictionaries, and formatting functions.

```mermaid
title "NaturalLanguageToCodeEntitySpace"

graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["AppleEventTerminology"]
        B["ApplicationScriptingDefinitions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["ae_frameworks()"]
        D["locateAppSDEF()"]
        E["human_readable_code()"]
        F["aevt_divide()"]
        G["aevt_group()"]
    end

    A -->|"SDK Headers"| C
    B -->|".sdef Paths"| D
    C --> E
    D --> E
    E -->|"Fallback"| F
    F --> G

    classDef default font-family:monospace;
```

Sources: [aevt_decompile/main.m:31-37]()

---

# Page: String Decoding Helpers

# String Decoding Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aevt_decompile/main.m](aevt_decompile/main.m)

</details>



## Purpose and Scope
This section details the string decoding and transformation routines implemented in `aevt_decompile`. These functions handle hex-to-ASCII conversion (`hexfunc`), byte-offset deobfuscation (`decode`), application script definition localization (`locateAppSDEF`), and output formatting for disassembled run-only AppleScript tokens [aevt_decompile/main.m:31-38]().

Sources: [aevt_decompile/main.m:31-38]()

---

## Hex-to-ASCII Conversion (`hexfunc`)

The `hexfunc` routine is declared as `NSString * hexfunc(NSString * hex);` [aevt_decompile/main.m:35-35]() and is responsible for translating raw hexadecimal string representations extracted from AppleScript constant tokens into standard ASCII text. During the parsing loop in `main`, when a constant token (`CNSTNT`) associated with `PUSLIT` or `PUSGLB` is encountered, the hex payload is isolated and passed to `hexfunc` to retrieve its text equivalent [aevt_decompile/main.m:75-88]().

```mermaid
graph TD
    A["Constant Token (CNSTNT)"] --> B["Extract Hex Payload (main.m)"]
    B --> C["hexfunc(NSString *hex)"]
    C --> D["ASCII String Output"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Hex-to-ASCII Translation Pipeline*

Sources: [aevt_decompile/main.m:35-35](), [aevt_decompile/main.m:75-88]()

---

## Byte-Offset Deobfuscation (`decode`)

The `decode` function is declared with the signature `NSString * decode(NSString * hex, int d);` [aevt_decompile/main.m:34-34](). It addresses the string obfuscation techniques frequently encountered in malicious run-only AppleScripts, where strings are encoded with variable byte offsets or simple XOR/arithmetic transformations. By accepting a hex string and an integer offset parameter `d`, `decode` reconstructs the original plaintext strings embedded within compiled script bytecodes.

Sources: [aevt_decompile/main.m:34-34]()

---

## Application SDEF Locator (`locateAppSDEF`)

The `locateAppSDEF` function is declared as `NSString * locateAppSDEF(NSString *str);` [aevt_decompile/main.m:37-37](). It parses target application identifiers or path strings extracted from descriptor evaluations (`DESCRP`) and resolves the corresponding Scripting Definition (`.sdef`) files or application bundles on the host system, enabling semantic lookup of Apple Event codes and terminology.

Sources: [aevt_decompile/main.m:37-37]()

---

## Output Tidying and Formatting Pass

Once decoding and code resolution routines are executed on token components, the pipeline formats the transformed annotations and appends them to the mutable output buffer [aevt_decompile/main.m:103-107](). If a human-readable code or decoded string is successfully resolved, it is injected as a commented annotation directly beneath the raw disassembly line; otherwise, fallback string constants or unmodified lines are written [aevt_decompile/main.m:89-107]().

```mermaid
graph TD
    sub-routine["Token Processing Loop"]
    main["main.m"] --> hexfunc["hexfunc"]
    main --> human_readable["human_readable_code"]
    main --> aevt_divide["aevt_divide"]
    hexfunc --> output["NSMutableString output"]
    human_readable --> output
    aevt_divide --> output

    style main fill:none,stroke:#000,stroke-width:1px
    style hexfunc fill:none,stroke:#000,stroke-width:1px
    style human_readable fill:none,stroke:#000,stroke-width:1px
    style aevt_divide fill:none,stroke:#000,stroke-width:1px
    style output fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Output Tidying and Formatting Architecture in main.m*

Sources: [aevt_decompile/main.m:73-115]()

---

# Page: Build and Project Configuration

# Build and Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aevt_decompile.xcodeproj/project.pbxproj](aevt_decompile.xcodeproj/project.pbxproj)

</details>



This page provides an architectural overview of how the Xcode project and associated build metadata are structured for the `aevt_decompile` codebase. The project is organized as a standard macOS command-line utility project configured via an Xcode project bundle.

As a parent page, this section covers high-level concepts and structural relationships. For detailed implementation breakdown of individual build settings, target definitions, and IDE workspace metadata, refer to the following child pages:
- [Xcode Target and Build Settings](#3.1)
- [Workspace and IDE Metadata](#3.2)

## Xcode Target and Build Settings

The core project configuration is defined within the project control file `aevt_decompile.xcodeproj/project.pbxproj` [aevt_decompile.xcodeproj/project.pbxproj:1-203]. The build system defines a single native tool target named `aevt_decompile` [aevt_decompile.xcodeproj/project.pbxproj:67-84] that compiles the single-file Objective-C implementation `main.m` into a standalone command-line executable.

Build phases for the target consist of source compilation (`PBXSourcesBuildPhase`), framework linking (`PBXFrameworksBuildPhase`), and a copy files phase (`PBXCopyFilesBuildPhase`) [aevt_decompile.xcodeproj/project.pbxproj:71-75]. Configurations are partitioned into `Debug` and `Release` profiles [aevt_decompile.xcodeproj/project.pbxproj:128-187], enforcing strict Clang analyzer warnings, Automatic Reference Counting (`CLANG_ENABLE_OBJC_ARC`), and targeting macOS 10.15 (`MACOSX_DEPLOYMENT_TARGET = 10.15`) [aevt_decompile.xcodeproj/project.pbxproj:180].

Target Architecture and Build Phases
```mermaid
graph TD
  Proj["PBXProject \"Project object\""] --> Target["PBXNativeTarget \"aevt_decompile\""]
  Target --> SrcPhase["PBXSourcesBuildPhase \"Sources\""]
  Target --> FwkPhase["PBXFrameworksBuildPhase \"Frameworks\""]
  Target --> CopyPhase["PBXCopyFilesBuildPhase \"CopyFiles\""]
  SrcPhase --> BuildFile["PBXBuildFile \"main.m in Sources\""]
  BuildFile --> FileRef["PBXFileReference \"main.m\""]
```
Sources: `aevt_decompile.xcodeproj/project.pbxproj` [aevt_decompile.xcodeproj/project.pbxproj:1-203]

For a deep dive into the target definition, build phases, and compiler settings, see [Xcode Target and Build Settings](#3.1).

## Workspace and IDE Metadata

In addition to the core project file, the Xcode project bundle and workspace directories contain supporting metadata files that govern build configurations, user schemes, and environment sanity checks. These components ensure that Xcode correctly initializes the project container and tracks local user-specific scheme states without altering core compilation logic.

The configuration lists link build attributes directly to target specifications, defining optimization flags and developer attributes such as `INSTALL_OWNER` [aevt_decompile.xcodeproj/project.pbxproj:179].

Build Configuration Hierarchy
```mermaid
graph TD
  TargetConf["Build configuration list for PBXNativeTarget"] --> DebugConfig["XCBuildConfiguration \"Debug\""]
  TargetConf --> RelConfig["XCBuildConfiguration \"Release\""]
  DebugConfig --> Settings["BuildSettings \"MACOSX_DEPLOYMENT_TARGET = 10.15\""]
  RelConfig --> Settings
```
Sources: `aevt_decompile.xcodeproj/project.pbxproj` [aevt_decompile.xcodeproj/project.pbxproj:67-187]

For a complete breakdown of workspace data files and scheme management, see [Workspace and IDE Metadata](#3.2).

---

# Page: Xcode Target and Build Settings

# Xcode Target and Build Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aevt_decompile.xcodeproj/project.pbxproj](aevt_decompile.xcodeproj/project.pbxproj)

</details>



## Purpose and Scope

This document details the project structure and build configurations defined in `aevt_decompile.xcodeproj/project.pbxproj` [aevt_decompile.xcodeproj/project.pbxproj:1-203](). It covers the definition of the native command-line tool target, associated build phases, compiler settings for Debug and Release configurations, installation metadata, and the macOS deployment target.

---

## Native Tool Target Configuration (`PBXNativeTarget`)

The Xcode project defines a single native target named `aevt_decompile` (`5BA5F502258DCE73008E8D9A`) [aevt_decompile.xcodeproj/project.pbxproj:67-85](). Unlike standard Cocoa applications, this target is configured with the product type `com.apple.product-type.tool` [aevt_decompile.xcodeproj/project.pbxproj:83](), designating it as a compiled command-line executable (`compiled.mach-o.executable`) [aevt_decompile.xcodeproj/project.pbxproj:26]().

```mermaid
graph TD
    title "PBXProject Target Association Architecture"
    PBXProject["PBXProject_5BA5F4FB"] -->|targets| PBXNativeTarget["PBXNativeTarget_5BA5F502"]
    PBXNativeTarget -->|productReference| PBXFileReference["PBXFileReference_5BA5F503"]
    PBXNativeTarget -->|buildConfigurationList| XCConfigList["XCBuildConfigurationList_5BA5F50A"]
    PBXNativeTarget -->|buildPhases| PBXSourcesBuildPhase["PBXSourcesBuildPhase_5BA5F4FF"]
    PBXNativeTarget -->|buildPhases| PBXFrameworksBuildPhase["PBXFrameworksBuildPhase_5BA5F500"]
    PBXNativeTarget -->|buildPhases| PBXCopyFilesBuildPhase["PBXCopyFilesBuildPhase_5BA5F501"]
```
Sources: `aevt_decompile.xcodeproj/project.pbxproj:26-113`

---

## Build Phases and Sources

The `aevt_decompile` target executes three distinct build phases during compilation:

1. **Sources Build Phase (`PBXSourcesBuildPhase` / `5BA5F4FF258DCE73008E8D9A`)**: Compiles `main.m` (`5BA5F506258DCE73008E8D9A`), which serves as the sole source file entry point for the utility [aevt_decompile.xcodeproj/project.pbxproj:10-12, 116-125]().
2. **Frameworks Build Phase (`PBXFrameworksBuildPhase` / `5BA5F500258DCE73008E8D9A`)**: Contains an empty file list, indicating that no external frameworks or dynamic libraries are explicitly linked at build time [aevt_decompile.xcodeproj/project.pbxproj:30-38]().
3. **CopyFiles Build Phase (`PBXCopyFilesBuildPhase` / `5BA5F501258DCE73008E8D9A`)**: Configured to install manual pages into `/usr/share/man/man1/` with deployment postprocessing enabled (`runOnlyForDeploymentPostprocessing = 1`) [aevt_decompile.xcodeproj/project.pbxproj:13-22]().

```mermaid
graph TD
    title "Build Phase Execution and File Resolution Flow"
    PBXSourcesBuildPhase["PBXSourcesBuildPhase_5BA5F4FF"] -->|contains| PBXBuildFile["PBXBuildFile_5BA5F507"]
    PBXBuildFile -->|fileRef| main_m["PBXFileReference_5BA5F506"]
    PBXFrameworksBuildPhase["PBXFrameworksBuildPhase_5BA5F500"] -->|files| EmptyFrameworks["Empty_Framework_List"]
    PBXCopyFilesBuildPhase["PBXCopyFilesBuildPhase_5BA5F501"] -->|dstPath| ManPath["/usr/share/man/man1/"]
```
Sources: `aevt_decompile.xcodeproj/project.pbxproj:10-38, 116-125`

---

## Build Configurations (`XCBuildConfiguration`)

The project maintains separate configuration blocks for `Debug` (`5BA5F508258DCE73008E8D9A`) and `Release` (`5BA5F509258DCE73008E8D9A`) modes [aevt_decompile.xcodeproj/project.pbxproj:127-188](). Both configurations enforce strict analyzer diagnostics, Automatic Reference Counting (`CLANG_ENABLE_OBJC_ARC = YES`), and module support (`CLANG_ENABLE_MODULES = YES`) [aevt_decompile.xcodeproj/project.pbxproj:130-185]().

Key build settings defined for the `Debug` configuration include:
* `MACOSX_DEPLOYMENT_TARGET = 10.15;` [aevt_decompile.xcodeproj/project.pbxproj:180]() — Establishes macOS Catalina (10.15) as the minimum required operating system.
* `SDKROOT = macosx;` [aevt_decompile.xcodeproj/project.pbxproj:184]() — Binds compilation against the macOS system SDK.
* `INSTALL_OWNER = "Phil Stokes SentinelOne, SentinelLabs";` [aevt_decompile.xcodeproj/project.pbxproj:179]() — Metadata attribute tracking authorship.
* `GCC_PREPROCESSOR_DEFINITIONS` includes `"DEBUG=1"` alongside inherited flags [aevt_decompile.xcodeproj/project.pbxproj:169-172]().

Sources: `aevt_decompile.xcodeproj/project.pbxproj:127-187`

---

# Page: Workspace and IDE Metadata

# Workspace and IDE Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aevt_decompile.xcodeproj/project.xcworkspace/contents.xcworkspacedata](aevt_decompile.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [aevt_decompile.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist](aevt_decompile.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist)
- [aevt_decompile.xcodeproj/xcuserdata/sphil.xcuserdatad/xcschemes/xcschememanagement.plist](aevt_decompile.xcodeproj/xcuserdata/sphil.xcuserdatad/xcschemes/xcschememanagement.plist)

</details>



## Purpose and Scope
This page documents the Xcode workspace structure and IDE metadata files associated with the `aevt_decompile` project. These files reside inside the `aevt_decompile.xcodeproj` package and manage IDE-level workspace definitions, compatibility checks (such as 32-bit warning flags), and user scheme management state. While these configuration files do not affect the compiled binary or command-line execution directly, they dictate how Xcode interacts with the project, tracks user schemes, and manages build target associations.

---

## 1. Workspace Structure (`contents.xcworkspacedata`)
The Xcode workspace file `aevt_decompile.xcodeproj/project.xcworkspace/contents.xcworkspacedata` defines the root workspace container structure for the project. In standard Xcode projects, a workspace can aggregate multiple projects and file references. For `aevt_decompile`, the workspace references itself via a relative `self:` location descriptor.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Workspace
   version = "1.0">
   <FileRef
     location = "self:">
   </FileRef>
</Workspace>
```

The workspace version is set to `1.0`, and the `<FileRef>` node uses `location="self:"` to signify that the enclosing project acts as the primary and self-contained workspace root [aevt_decompile.xcodeproj/project.xcworkspace/contents.xcworkspacedata:1-7]().

### Diagram: Workspace Layout and Reference
```mermaid
graph TD
    WS["contents.xcworkspacedata"] -->|Defines| XML["Workspace XML Element"]
    XML -->|Version| V["version = 1.0"]
    XML -->|FileRef| FR["location = self:"]
    FR -->|Points To| PROJ["aevt_decompile.xcodeproj"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `aevt_decompile.xcodeproj/project.xcworkspace/contents.xcworkspacedata:1-8`

---

## 2. IDE Workspace Checks (`IDEWorkspaceChecks.plist`)
The Xcode IDE checks file located at `aevt_decompile.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist` stores flags used by Xcode to determine whether certain migration or deprecation warnings have already been computed or presented to the developer.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>IDEDidComputeMac32BitWarning</key>
	<true/>
</dict>
</plist>
```

The dictionary contains a single boolean entry:
* `IDEDidComputeMac32BitWarning`: Set to `true` [aevt_decompile.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist:5-6], indicating that the IDE has already evaluated the project's compatibility regarding legacy 32-bit macOS architectures, preventing redundant warning prompts during workspace loading.

Sources: `aevt_decompile.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist:1-9`

---

## 3. Scheme Management and User State (`xcschememanagement.plist`)
Scheme management metadata is stored in `aevt_decompile.xcodeproj/xcuserdata/sphil.xcuserdatad/xcschemes/xcschememanagement.plist`. This file controls scheme visibility, order in the scheme drop-down menu, and build target autacreation associations for the user profile `sphil`.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>SchemeUserState</key>
	<dict>
		<key>aevt_decompile.xcscheme_^#shared#^_</key>
		<dict>
			<key>orderHint</key>
			<integer>0</integer>
		</dict>
	</dict>
	<key>SuppressBuildableAutocreation</key>
	<dict>
		<key>5BA5F502258DCE73008E8D9A</key>
		<dict>
			<key>primary</key>
			<true/>
		</dict>
	</dict>
</dict>
</plist>
```

### Key Dictionaries
* `SchemeUserState`: Maps active schemes to user interface preferences. The shared scheme `aevt_decompile.xcscheme_^#shared#^_` is assigned an `orderHint` of `0` [aevt_decompile.xcodeproj/xcuserdata/sphil.xcuserdatad/xcschemes/xcschememanagement.plist:7-11], placing it at the top of the scheme list in Xcode.
* `SuppressBuildableAutocreation`: Contains dictionary entries mapped to specific target identifiers generated in `project.pbxproj`. The target identifier `5BA5F502258DCE73008E8D9A` has `primary` set to `true` [aevt_decompile.xcodeproj/xcuserdata/sphil.xcuserdatad/xcschemes/xcschememanagement.plist:13-20], indicating it is the primary build product for the workspace scheme.

### Diagram: Scheme State to Build Target Association
```mermaid
graph TD
    SM["xcschememanagement.plist"] -->|Contains| SU["SchemeUserState"]
    SM -->|Contains| SBA["SuppressBuildableAutocreation"]
    
    SU -->|Defines Order| SCH["aevt_decompile.xcscheme_^#shared#^_"]
    SCH -->|orderHint = 0| TOP["Top Scheme Position"]

    SBA -->|Maps Target ID| TID["5BA5F502258DCE73008E8D9A"]
    TID -->|primary = true| BT["Primary Native Tool Target"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `aevt_decompile.xcodeproj/xcuserdata/sphil.xcuserdatad/xcschemes/xcschememanagement.plist:1-22`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aevt_decompile.xcodeproj/project.pbxproj](aevt_decompile.xcodeproj/project.pbxproj)
- [aevt_decompile/main.m](aevt_decompile/main.m)

</details>



## Purpose and Scope

This section defines key technical terms, acronyms, disassembler token codes, AppleScript structures, and project metadata identifiers referenced across the `aevt_decompile` codebase and its associated analysis workflow. Each entry provides a technical definition and maps the concept directly to its implementation or reference within the source files (`[aevt_decompile/main.m]()`, `[README.md]()`, and `[aevt_decompile.xcodeproj/project.pbxproj]`).

---

## Core Concepts & AppleScript Architecture

### AEVT (Apple Event)
An inter-process messaging architecture used in macOS for communication between applications and scripts. In `aevt_decompile`, 4-byte hexadecimal codes representing Apple Events or script constants are parsed from disassembler output strings and translated into human-readable descriptions via `hexfunc` and `human_readable_code` [aevt_decompile/main.m:35-36]().

### SDEF (Scripting Definition Format)
An XML-based schema format utilized by macOS applications to declare their scriptable interface (commands, classes, properties, and suites). The tool references scripting dictionaries and paths via `locateAppSDEF` [aevt_decompile/main.m:37]().

### Run-only AppleScript
A compiled AppleScript format where human-readable source code is stripped by the AppleScript compiler, leaving only execution bytecode and embedded Apple Event constants. Because source text is absent, tools like `applescript-disassembler.py` and `aevt_decompile` are required to recover control flow and intent [aevt_decompile/main.m:11-13](), [README.md:5-7]().

### OSAX (Open Scripting Architecture Extension)
Also known as "scripting additions", OSAX modules provide custom commands (e.g., `display dialog`, `say`) that can be invoked globally within AppleScript environments.

### oapp
A standard Apple Event code (`kAEOpenApplication` / `oapp`) representing the "Open Application" event sent to target binaries upon startup.

### Fixnum
A fixed-number integer representation embedded within bytecode tokens. In `aevt_decompile`, lines containing `fixnum value=0x` are intercepted by the `FIXNUM` handler to extract hexadecimal values and compute their decimal equivalents using `strtol` [aevt_decompile/main.m:59,116-128]().

### Descriptor
An Apple Event data container (`AEDesc`) wrapping typed data structures. The disassembler outputs descriptor records prefixed by `Descriptor type=`, which are processed by `aevt_decompile` to identify targeted applications or data payloads [aevt_decompile/main.m:60,137-139]().

### Hardened Runtime
A macOS security mitigation feature enforced on binaries to protect against runtime code injection and unauthorized modifications. Configured within Xcode project build settings.

Sources: `[aevt_decompile/main.m:31-37](), [README.md:5-7](), [aevt_decompile.xcodeproj/project.pbxproj:127-203]()`

---

## Disassembler Token Codes

The input to `aevt_decompile` consists of text lines generated by `applescript-disassembler.py` [README.md:7](). The tool defines specific string markers to parse and annotate individual instruction tokens:

| Token Identifier | Disassembler String Prefix | Code Implementation Role |
| :--- | :--- | :--- |
| `CNSTNT` | `constant value=0x` | Identifies constant declarations, evaluated alongside `PUSLIT` or `PUSGLB` to resolve AEVT codes [aevt_decompile/main.m:58-77]() |
| `FIXNUM` | `fixnum value=0x` | Marks hardcoded integer literals converted to decimal values via `strtol` [aevt_decompile/main.m:59,116-128]() |
| `DESCRP` | `Descriptor type=` | Extracts target application bundle identifiers and path structures [aevt_decompile/main.m:60,137-139]() |
| `HEXTXT` | `type=special value=nil>, <Value type=string value=` | Parses specialized string literal definitions |
| `EVNTID` | `event_identifier` | Identifies Apple Event dispatch identifiers within bytecode streams [aevt_decompile/main.m:62]() |
| `POMGSD` | `PositionalMessageSend` | Represents positional message dispatch operations [aevt_decompile/main.m:63]() |
| `PUSLIT` | `PushLiteral` | Stack instruction pushing a literal value onto the evaluation stack [aevt_decompile/main.m:68,77]() |
| `PUSGLB` | `PushGlobal` | Stack instruction referencing global variables or symbols [aevt_decompile/main.m:69,77]() |
| `PUSHME` | `PushMe` | Internal stack management or context-pushing operation [aevt_decompile/main.m:64]() |

Sources: `[aevt_decompile/main.m:58-70]()`

---

## Project Metadata & PBXProj Object Types

The Xcode project configuration (`[aevt_decompile.xcodeproj/project.pbxproj]()`) utilizes standard `pbxproj` object types to define target structure, build phases, and compiler options:

*   **`PBXNativeTarget`**: Defines the command-line tool target named `aevt_decompile` with product type `com.apple.product-type.tool` [aevt_decompile.xcodeproj/project.pbxproj:68-84]().
*   **`PBXSourcesBuildPhase`**: Manages source files compiled during the build phase (specifically `main.m`) [aevt_decompile.xcodeproj/project.pbxproj:116-125]().
*   **`PBXFileReference`**: Points to physical or virtual files within the workspace, such as the output executable `aevt_decompile` and source file `main.m` [aevt_decompile.xcodeproj/project.pbxproj:25-28]().
*   **`PBXGroup`**: Hierarchical directory container grouping project files inside the Xcode navigator [aevt_decompile.xcodeproj/project.pbxproj:40-65]().
*   **`XCBuildConfiguration`**: Specifies compiler flags, deployment targets (`MACOSX_DEPLOYMENT_TARGET = 10.15`), and warning levels for Debug and Release configurations [aevt_decompile.xcodeproj/project.pbxproj:127-185]().

Sources: `[aevt_decompile.xcodeproj/project.pbxproj:9-185]()`

---

## Domain-to-Code Mapping Diagrams

### Diagram 1: Apple Event & Scripting Terms to main.m Functions

```mermaid
graph TD
    A["AppleEvent_AEVT"] -->|Parsed via| B["hexfunc"]
    C["Scripting_Dictionary_SDEF"] -->|Searched via| D["locateAppSDEF"]
    E["Hexadecimal_Code_String"] -->|Divided via| F["aevt_divide"]
    E -->|Grouped via| G["aevt_group"]
    B -->|Resolved via| H["human_readable_code"]
    
    sub:Sources
        B["aevt_decompile/main.m:35"]
        D["aevt_decompile/main.m:37"]
        F["aevt_decompile/main.m:32"]
        G["aevt_decompile/main.m:33"]
        H["aevt_decompile/main.m:36"]
    end
```

Sources: `[aevt_decompile/main.m:31-37]()`

### Diagram 2: Disassembler Token Strings to Handler Code Blocks

```mermaid
graph TD
    LineInput["Input_Text_Line"] -->|containsString:CNSTNT| CheckPush{"containsString:PUSLIT or PUSGLB"}
    CheckPush -->|Yes| ExtractHex["Extract Constant Hex Value"]
    ExtractHex -->|Calls| HexFunc["hexfunc"]
    
    LineInput -->|containsString:FIXNUM| ParseInt["Extract Hex Range & strtol"]
    LineInput -->|containsString:DESCRP| ParseApp["Extract Target App path"]

    sub:Sources
        CheckPush["aevt_decompile/main.m:75-77"]
        ExtractHex["aevt_decompile/main.m:79-87"]
        HexFunc["aevt_decompile/main.m:88"]
        ParseInt["aevt_decompile/main.m:116-128"]
        ParseApp["aevt_decompile/main.m:137-139"]
    end
```

Sources: `[aevt_decompile/main.m:58-139]()`