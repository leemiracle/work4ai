<!-- source: DeepWiki mcp.deepwiki.com · repo ThunderCls/xAnalyzer · page 5 Usage Examples · fetched 2026-11-16 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/after_analysis.png](images/after_analysis.png)
- [images/before_analysis.png](images/before_analysis.png)
- [images/function_analysis.gif](images/function_analysis.gif)
- [images/selection_analysis.gif](images/selection_analysis.gif)

</details>



This page demonstrates practical usage scenarios for xAnalyzer, showing how the plugin enhances debugging sessions through static code analysis. The examples illustrate the plugin's core functionality: automatically identifying API functions, analyzing parameters, and enriching disassembly with contextual information.

For information about the underlying analysis engine architecture, see [Core Systems](#2). For details about building and configuring xAnalyzer, see [Development Guide](#3).

## Analysis Workflow Overview

xAnalyzer integrates seamlessly into the x64dbg debugging workflow, providing both automatic and manual analysis capabilities. The plugin operates by examining disassembled instructions, identifying API calls, and cross-referencing them against its comprehensive API definition database.

```mermaid
graph TD
    A["User loads target in x64dbg"] --> B["xAnalyzer plugin initialized"]
    B --> C{"Analysis trigger"}
    C -->|"Automatic"| D["Entry point reached"]
    C -->|"Manual"| E["User invokes analysis command"]
    D --> F["AnalyzeBytesRange function"]
    E --> F
    F --> G["SearchApiFileForDefinition"]
    G --> H["SetFunctionParams"]
    H --> I["Auto-comments and labels applied"]
    I --> J["Enhanced disassembly view"]
```

**Analysis Trigger Points:**
- Automatic analysis when debugger reaches entry point
- Manual analysis via `xanal` command
- Context menu selection analysis
- Function-specific analysis

Sources: [plugin.cpp:1-100](), [xanalyzer.cpp:1-50]()

## Automatic Function Analysis

When xAnalyzer encounters a function call during automatic analysis, it performs comprehensive parameter identification and documentation. The following example shows the transformation of a raw disassembly into an annotated, informative view.

### Before Analysis
```assembly
00401000 | 68 00304000    | push 403000
00401005 | 68 10304000    | push 403010  
0040100A | 6A 00          | push 0
0040100C | FF15 20204000  | call dword ptr ds:[402020]
```

### After Analysis
```assembly
00401000 | 68 00304000    | push 403000                    ; lpText
00401005 | 68 10304000    | push 403010                    ; lpCaption  
0040100A | 6A 00          | push 0                         ; uType = MB_OK
0040100C | FF15 20204000  | call dword ptr ds:[402020]     ; MessageBoxA
```

![Function Analysis](images/function_analysis.gif)

The analysis engine identifies the `MessageBoxA` function call and automatically annotates each parameter with its purpose and type information, drawing from the API definitions in `apis_def/user32.api`.

**Analysis Process:**
1. `AnalyzeBytesRange` examines instruction sequence
2. `SearchApiFileForDefinition` locates MessageBoxA definition
3. `SetFunctionParams` applies parameter annotations
4. Comments are inserted via x64dbg bridge APIs

Sources: [xanalyzer.cpp:200-300](), [apis_def/user32.api:1-50]()

## Manual Selection Analysis

Users can perform targeted analysis on specific code sections using the context menu or selection commands. This is particularly useful for analyzing specific functions or code blocks of interest.

### Selection-Based Analysis

![Selection Analysis](images/selection_analysis.gif)

The selection analysis workflow allows users to:
1. Select a range of instructions in the disassembly view
2. Right-click and choose "Analyze Selection" 
3. xAnalyzer processes only the selected instructions
4. Results are applied immediately to the selected range

```mermaid
graph LR
    A["User selects instructions"] --> B["Context menu: Analyze Selection"]
    B --> C["GetAnalysisBoundaries"]
    C --> D["AnalyzeBytesRange with bounds"]
    D --> E["Targeted API resolution"]
    E --> F["Localized annotations"]
```

This approach is powered by the `GetAnalysisBoundaries` function which determines the precise scope for analysis based on user selection.

Sources: [plugin.cpp:150-200](), [xanalyzer.cpp:100-150]()

## API Parameter Resolution

xAnalyzer's strength lies in its comprehensive API knowledge base. The plugin can resolve complex parameter types, flags, and constants across hundreds of Windows APIs.

### Flag Resolution Example

```assembly
; Before analysis
push 80000000
call CreateFileA

; After analysis  
push 80000000                    ; dwDesiredAccess = GENERIC_READ
call CreateFileA
```

### Constant Resolution

```mermaid
graph TD
    A["Raw constant: 0x80000000"] --> B["SearchApiFileForDefinition"]
    B --> C["Load kernel32.api definitions"]
    C --> D["Match constant to GENERIC_READ"]
    D --> E["Apply descriptive comment"]
```

The resolution process leverages both function definitions and header files:
- Function signatures from `apis_def/kernel32.api`
- Constant definitions from `apis_def/headers/*.h.api`
- Type information for complex structures

Sources: [apis_def/kernel32.api:1-100](), [apis_def/headers/kernel32.h.api:1-50]()

## Analysis Output Types

xAnalyzer generates several types of annotations and enhancements to the disassembly view:

| Output Type | Description | Source Function |
|-------------|-------------|-----------------|
| Parameter Comments | Function argument descriptions | `SetFunctionParams` |
| Function Labels | API function name identification | `SearchApiFileForDefinition` |
| Constant Resolution | Flag and enum value explanation | Type resolution system |
| Loop Detection | Control flow analysis markers | Instruction analysis engine |
| Summary Statistics | Analysis completion metrics | Analysis summary generator |

### Loop Detection Example

```assembly
.00401020:                      ; Loop detected
00401020 | 8B45 F8        | mov eax, dword ptr ss:[ebp-8]
00401023 | 83C0 01        | add eax, 1  
00401026 | 8945 F8        | mov dword ptr ss:[ebp-8], eax
00401029 | 837D F8 0A     | cmp dword ptr ss:[ebp-8], A
0040102D | 7C F1          | jl 401020                     ; Jump to loop start
```

The analysis engine automatically detects loop constructs and provides visual markers to aid in understanding control flow patterns.

Sources: [xanalyzer.cpp:300-400]()

## Integration with Debugger Commands

xAnalyzer extends x64dbg with custom commands that integrate analysis capabilities into the debugging workflow:

```mermaid
graph TD
    A["x64dbg Command Line"] --> B{"Command Type"}
    B -->|"xanal"| C["Analyze current function"]
    B -->|"xanalremove"| D["Remove analysis annotations"]
    B -->|"Context Menu"| E["Selection-based analysis"]
    C --> F["pluginCommandAnalyze"]
    D --> G["pluginCommandRemoveAnalysis"]
    E --> H["pluginMenuEntryCallback"]
```

### Command Examples

**Full Module Analysis:**
```
xanal
```
Analyzes the entire loaded module, applying comprehensive API recognition and parameter annotation.

**Remove Analysis:**
```
xanalremove  
```
Strips all xAnalyzer-generated comments and labels, returning to clean disassembly.

**Targeted Analysis:**
Select instructions → Right-click → "Analyze Selection"

Sources: [plugin.cpp:250-300](), [pluginmain.cpp:50-100]()

## Analysis Configuration and Scope

The analysis engine respects various boundary conditions and user preferences:

```mermaid
graph TD
    A["Analysis Request"] --> B["GetAnalysisBoundaries"]
    B --> C{"Scope Determination"}
    C -->|"Function"| D["Current function bounds"]
    C -->|"Selection"| E["User-selected range"]  
    C -->|"Module"| F["Entire loaded module"]
    D --> G["AnalyzeBytesRange execution"]
    E --> G
    F --> G
```

The boundary detection system ensures analysis remains within appropriate limits while maximizing useful output. This prevents analysis from crossing into unrelated code sections or corrupting existing annotations.

Sources: [xanalyzer.cpp:50-100](), [plugin.cpp:100-150]()

---

