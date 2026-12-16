<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 7 Integration with Reverse Engineering Tools · fetched 2026-11-16 -->

# Integration with Reverse Engineering Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/strings.py](floss/strings.py)
- [scripts/idaplugin.py](scripts/idaplugin.py)
- [scripts/render-binja-import-script.py](scripts/render-binja-import-script.py)
- [scripts/render-ghidra-import-script.py](scripts/render-ghidra-import-script.py)
- [scripts/render-ida-import-script.py](scripts/render-ida-import-script.py)
- [scripts/render-r2-import-script.py](scripts/render-r2-import-script.py)
- [scripts/render-x64dbg-database.py](scripts/render-x64dbg-database.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This document describes how FLARE-FLOSS integrates with popular reverse engineering tools, enabling analysts to import and visualize extracted strings directly within their preferred analysis environment. FLOSS provides integration capabilities with IDA Pro, Ghidra, x64dbg, Binary Ninja, and Radare2, allowing malware analysts to conveniently apply FLOSS's string extraction capabilities while maintaining their familiar workflow.

For information about the string extraction functionality itself, see [String Extraction System](#4).

## Integration Overview

FLOSS provides two primary integration methods with reverse engineering tools:

1. **Direct plugin integration** - Currently available for IDA Pro, allowing FLOSS to be run directly from within the tool
2. **Import script generation** - Available for all supported tools, which allows importing FLOSS results into the tool after analysis

### Integration Workflow Diagram

```mermaid
flowchart LR
    subgraph "Analysis Phase"
        Binary["Binary File"] --> FLOSS["FLOSS CLI"]
        FLOSS --> ResultJSON["Result Document (JSON)"]
    end
    
    subgraph "Import Phase"
        ResultJSON --> Renderers["Script Generators"]
        
        Renderers --> IDAScript["IDA Script"]
        Renderers --> GhidraScript["Ghidra Script"]
        Renderers --> X64dbgDB["x64dbg Database"]
        Renderers --> BinjaScript["Binary Ninja Script"]
        Renderers --> R2Script["Radare2 Script"]
    end
    
    subgraph "RE Tool Integration"
        IDAScript --> IDA["IDA Pro"]
        GhidraScript --> Ghidra["Ghidra"]
        X64dbgDB --> X64dbg["x64dbg"]
        BinjaScript --> Binja["Binary Ninja"]
        R2Script --> R2["Radare2"]
    end
    
    subgraph "Direct Integration"
        Binary --> IDAPlugin["IDA Plugin"] --> IDA
    end
```

Sources: [scripts/idaplugin.py](), [scripts/render-ida-import-script.py](), [scripts/render-ghidra-import-script.py](), [scripts/render-x64dbg-database.py](), [scripts/render-binja-import-script.py](), [scripts/render-r2-import-script.py]()

## JSON Result Document

The core of FLOSS's integration system is the JSON result document, which serves as an interchange format between FLOSS and reverse engineering tools. This document contains all extracted strings (static, stack, tight, and decoded) along with their metadata.

To generate this document:

```
floss suspicious.exe -j > floss-results.json
```

The result document contains:
- Metadata about the analyzed file
- Static strings
- Stack strings
- Tight strings
- Decoded strings
- Function metadata

## Tool-Specific Integrations

### IDA Pro Integration

FLOSS offers two methods for integration with IDA Pro:

#### 1. Direct Plugin Integration

The IDA plugin provides a direct way to run FLOSS analysis within the IDA environment.

```mermaid
flowchart TD
    IDA["IDA Pro Database"] --> Plugin["FLOSS IDA Plugin"]
    Plugin --> VivWorkspace["Load/Create Vivisect Workspace"]
    VivWorkspace --> Analysis["Run FLOSS Analysis"]
    Analysis --> Strings["Extract Strings"]
    
    subgraph "Results Processing"
        Strings --> DecodedStrings["Decoded Strings"]
        Strings --> StackStrings["Stack Strings"]
        Strings --> TightStrings["Tight Strings"]
    end
    
    DecodedStrings --> Comments["Add IDA Comments"]
    StackStrings --> StackComments["Add Stack Variable Comments"]
    TightStrings --> TightComments["Add Tight String Comments"]
```

Sources: [scripts/idaplugin.py:166-231]()

#### 2. Import Script Generation

For cases where direct integration isn't preferred, you can generate an IDA Python script from FLOSS results:

1. Run FLOSS with the JSON output option
2. Generate an IDA Python script from the results
3. Execute the script in IDA Pro

```
floss suspicious.exe -j > floss-results.json
python render-ida-import-script.py floss-results.json > apply_floss.py
```

The generated script creates appropriate comments in IDA at the locations where strings were found.

Sources: [scripts/render-ida-import-script.py:47-131]()

### Ghidra Integration

FLOSS integrates with Ghidra through a script generator that creates a Ghidra Python script from FLOSS results.

```mermaid
flowchart TD
    FLOSS["FLOSS Analysis"] --> Results["JSON Results"]
    Results --> Generator["Ghidra Script Generator"]
    Generator --> Script["Ghidra Python Script"]
    
    Script --> EOLComments["Add EOL Comments"]
    Script --> Bookmarks["Create Bookmarks"]
    
    subgraph "Bookmark Types"
        Bookmarks --> DecodedBookmarks["decoded_string"]
        Bookmarks --> StackBookmarks["stackstring"]
    end
```

Usage:
```
floss suspicious.exe -j > floss-results.json
python render-ghidra-import-script.py floss-results.json > apply_floss.py
```

The generated script can be run within Ghidra to create end-of-line (EOL) comments and bookmarks for the strings found by FLOSS.

Sources: [scripts/render-ghidra-import-script.py:40-117]()

### x64dbg Integration

FLOSS integrates with x64dbg by generating a database JSON file that can be loaded directly into x64dbg.

```mermaid
flowchart LR
    FLOSS["FLOSS Analysis"] --> Results["JSON Results"]
    Results --> Generator["x64dbg Database Generator"]
    Generator --> Database["x64dbg Database JSON"]
    Database --> x64dbg["x64dbg"]
    x64dbg --> Comments["Annotated Comments"]
```

Usage:
```
floss suspicious.exe -j > floss-results.json
python render-x64dbg-database.py floss-results.json > database.json
```

The script processes FLOSS output into a format compatible with x64dbg's database structure, focusing on global and decoded string addresses.

Sources: [scripts/render-x64dbg-database.py:57-83]()

### Binary Ninja Integration

FLOSS integrates with Binary Ninja through a script generator that creates a Python script that can be run within Binary Ninja.

```mermaid
flowchart LR
    FLOSS["FLOSS Analysis"] --> Results["JSON Results"]
    Results --> Generator["Binja Script Generator"]
    Generator --> Script["Binary Ninja Script"]
    Script --> Binja["Binary Ninja"]
    
    subgraph "Annotation Types"
        Binja --> DecodedComments["Decoded String Comments"]
        Binja --> StackComments["Stack String Comments"]
        Binja --> TightComments["Tight String Comments"]
    end
```

Usage:
```
floss suspicious.exe -j > floss-results.json
python render-binja-import-script.py floss-results.json > apply_floss.py
```

The generated script adds comments to function references and addresses where strings were found by FLOSS.

Sources: [scripts/render-binja-import-script.py:39-128]()

### Radare2 Integration

FLOSS integrates with Radare2 through a script generator that creates an r2 script that can be run within Radare2.

```mermaid
flowchart LR
    FLOSS["FLOSS Analysis"] --> Results["JSON Results"]
    Results --> Generator["r2 Script Generator"]
    Generator --> Script["Radare2 Commands"]
    Script --> r2["Radare2"]
    
    subgraph "Command Types"
        r2 --> Comments["CCu - Add Comments"]
        r2 --> AnalyzeFunctions["af - Analyze Functions"]
        r2 --> NameFunctions["afn - Name Functions"]
        r2 --> StackVarComments["Ca - Stack Variable Comments"]
    end
```

Usage:
```
floss suspicious.exe -j > floss-results.json
python render-r2-import-script.py floss-results.json > apply_floss.r2
```

The script generates Radare2 commands that:
1. Add comments at locations where strings were found
2. Analyze and rename functions identified as decoding routines
3. Add stack variable comments for stack strings

Sources: [scripts/render-r2-import-script.py:40-72]()

## Comparison of Integration Features

| Feature | IDA Pro | Ghidra | x64dbg | Binary Ninja | Radare2 |
|---------|---------|--------|--------|-------------|---------|
| Direct Plugin | ✓ | - | - | - | - |
| Import Script | ✓ | ✓ | ✓ | ✓ | ✓ |
| Decoded String Annotations | ✓ | ✓ | ✓ | ✓ | ✓ |
| Stack String Annotations | ✓ | ✓ | - | ✓ | ✓ |
| Tight String Annotations | ✓ | ✓ | - | ✓ | ✓ |
| Function Annotations | ✓ | - | - | - | ✓ |
| Bookmarks | - | ✓ | - | - | - |

Sources: All script files included in this analysis

## Common Workflows

### IDA Pro Workflow

1. **Direct Plugin Method:**
   - Open the target binary in IDA Pro
   - Run the FLOSS IDA plugin (idaplugin.py)
   - Review the annotated strings in the IDA interface

2. **Import Script Method:**
   ```
   floss suspicious.exe -j > floss-results.json
   python render-ida-import-script.py floss-results.json > apply_floss.py
   # Run apply_floss.py within IDA Pro
   ```

### Ghidra Workflow

```
floss suspicious.exe -j > floss-results.json
python render-ghidra-import-script.py floss-results.json > apply_floss.py
# Run apply_floss.py as a Ghidra script through the Script Manager
```

### x64dbg Workflow

```
floss suspicious.exe -j > floss-results.json
python render-x64dbg-database.py floss-results.json > database.json
# Load database.json in x64dbg
```

### Binary Ninja Workflow

```
floss suspicious.exe -j > floss-results.json
python render-binja-import-script.py floss-results.json > apply_floss.py
# Run apply_floss.py within Binary Ninja
```

### Radare2 Workflow

```
floss suspicious.exe -j > floss-results.json
python render-r2-import-script.py floss-results.json > apply_floss.r2
# In Radare2: . apply_floss.r2
```

## Implementation Details

### String Annotation Process

The core function across all integrations is the process of adding comments to the appropriate locations in the reverse engineering tool's database. Each tool has a different method for adding these comments:

```mermaid
flowchart TD
    ResultDoc["Result Document"] --> Strings["Extract Strings"]
    
    Strings --> DecodedStrings["Decoded Strings"]
    Strings --> StackStrings["Stack Strings"]
    Strings --> TightStrings["Tight Strings"]
    
    DecodedStrings --> ProcessLocations["Process String Locations"]
    StackStrings --> ProcessStackVars["Process Stack Variables"]
    TightStrings --> ProcessTightLoop["Process Tight Loop Strings"]
    
    ProcessLocations --> GlobalAddress["Global Address?"]
    GlobalAddress -->|Yes| GlobalComment["Comment at Global Address"]
    GlobalAddress -->|No| DecodedAtComment["Comment at Decoded At Address"]
    
    ProcessStackVars --> StackVarComment["Comment at Stack Variable Offset"]
    ProcessTightLoop --> TightLoopComment["Comment at Function Address"]
```

Sources: [scripts/render-ida-import-script.py:47-82](), [scripts/render-ghidra-import-script.py:40-72](), [scripts/render-x64dbg-database.py:57-83](), [scripts/render-binja-import-script.py:39-70](), [scripts/render-r2-import-script.py:40-72]()

### IDA Plugin Details

The IDA plugin implementation follows these steps:

1. Load or create a Vivisect workspace from the IDB
2. Identify decoding functions in the binary
3. Extract stack strings from functions without tight loops
4. Extract tight strings from functions with tight loops
5. Extract decoded strings from top decoding functions
6. Apply the results as comments in the IDA database

The plugin uses `append_comment()` and `append_lvar_comment()` functions to add comments to the IDA database without duplicating existing comments.

Sources: [scripts/idaplugin.py:49-79](), [scripts/idaplugin.py:81-117](), [scripts/idaplugin.py:120-131](), [scripts/idaplugin.py:133-155]()

## Conclusion

FLARE-FLOSS provides comprehensive integration with major reverse engineering tools, enabling analysts to visualize and work with extracted strings directly within their preferred environment. The modular design using a central JSON result document allows for consistent integration across tools while accommodating each tool's specific requirements and capabilities.

For information about running FLOSS from the command line, see [Command Line Interface](#8).

---

