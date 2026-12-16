<!-- source: DeepWiki mcp.deepwiki.com · repo KasperskyLab/hrtng · page 5 Tools and Utilities · fetched 2026-11-16 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MicrocodeExplorer.cpp](src/MicrocodeExplorer.cpp)
- [src/MicrocodeExplorer.h](src/MicrocodeExplorer.h)
- [src/appcall_view.cpp](src/appcall_view.cpp)
- [src/microavx.cpp](src/microavx.cpp)

</details>



This page provides an overview of the supplementary tools and utilities included in the HRTNG (Hex-Rays Tools Next Generation) plugin. These utilities enhance the reverse engineering experience by providing specialized functionality that addresses common challenges in malware analysis and complex software reverse engineering.

For information about specific deobfuscation techniques, see [Deobfuscation Techniques](#4). For details about core features like variable renaming and structure analysis, see [Core Features Overview](#3).

## Microcode Explorer

The Microcode Explorer is a tool for visualizing and analyzing Hex-Rays decompiler microcode at different maturity levels, providing insights into the decompilation process and helping to understand how code transformations work. The `MicrocodeExplorer.cpp` file contains the implementation for this viewer [src/MicrocodeExplorer.cpp:1-823]().

```mermaid
flowchart TB
    subgraph "Microcode Explorer"
        direction LR
        MExpl["Microcode Explorer\nInterface"] --> MaturitySelect["Maturity Selection"]
        MaturitySelect --> GenMicrocode["Generate Microcode"]
        GenMicrocode --> DisplayCode["Display Microcode"]
        DisplayCode --> MBlockView["Microcode Block View"]
        DisplayCode --> MGraphView["Microcode Graph View"] 
        DisplayCode --> MInsnView["Microinstruction Graph"]

        MBlockView --> Navigation["Navigation\n- Jump to Block\n- Jump to Address"]
        MGraphView --> BlockGraph["Block Relationships\nVisualization"]
        MInsnView --> InsnGraph["Instruction\nBreakdown"]
    end

    Decompiler["Hex-Rays\nDecompiler"] --> MExpl
    MExpl --> Analysis["Advanced\nAnalysis"]

    class MExpl,GenMicrocode,MGraphView,MInsnView emphasis
```

**Key Features:**
- Visualize microcode at different maturity levels (MMAT_GENERATED through MMAT_LVARS) [src/MicrocodeExplorer.cpp:18-28]()
- Navigate through microcode blocks by number or address [src/MicrocodeExplorer.cpp:183-200]()
- View microcode as formatted text or as a control flow graph
- Examine individual microinstructions with detailed operand breakdown [src/MicrocodeExplorer.cpp:60-137]()
- Understand the internal transformations applied by the decompiler

### Usage

1. To access the Microcode Explorer:
   - Navigate to "View → Open subviews → Generate pseudocode → [hrt] Microcode Explorer..."
   - Select the desired maturity level from the dialog

2. Navigation and visualization:
   - Press 'G' to jump to a specific block number or address
   - Press 'M' to view the microcode control flow graph
   - Press 'I' to examine a specific microinstruction in detail
   - Double-click on a block reference to jump to that block

The Microcode Explorer provides unique insights into how the Hex-Rays decompiler works internally, which is particularly valuable when dealing with obfuscated code or debugging decompilation issues.

For details, see [Microcode Explorer](#5.1).

Sources: [src/MicrocodeExplorer.cpp:18-28](), [src/MicrocodeExplorer.cpp:60-137](), [src/MicrocodeExplorer.cpp:183-200]()

## AVX Lifter and Appcall Viewer

This section covers two related but distinct tools: the AVX Lifter, which extends microcode generation for AVX/SSE instructions, and the Appcall Viewer, which displays results from appcall-driven operations like mass string decryption.

### AVX Lifter

The AVX Lifter, implemented in `src/microavx.cpp` [src/microavx.cpp:1-1000](), is responsible for translating AVX/SSE instructions into Hex-Rays microcode. This allows the decompiler to correctly represent and analyze code that uses these advanced instruction sets, which are often not natively supported by the decompiler.

```mermaid
flowchart TD
    subgraph "AVX Lifter Process"
        direction LR
        IDA_Instruction["IDA Instruction\n(e.g., VMOVUPS)"] --> Codegen_Hook["Hex-Rays Codegen Hook\n(microavx.cpp)"]
        Codegen_Hook --> AVXIntrinsic_Helper["AVXIntrinsic Helper\n(microavx.cpp)"]
        AVXIntrinsic_Helper --> Microcode_Generation["Microcode Generation\n(m_call, m_mov)"]
        Microcode_Generation --> Decompiler_Output["Decompiler Output\n(Pseudocode)"]
    end

    Codegen_Hook -- "Identifies AVX/SSE" --> is_avx_reg["is_avx_reg()"]
    AVXIntrinsic_Helper -- "Creates intrinsic call" --> set_return_reg["set_return_reg()"]
    AVXIntrinsic_Helper -- "Adds arguments" --> add_argument_reg["add_argument_reg()"]
    AVXIntrinsic_Helper -- "Handles memory ops" --> store_operand_hack["store_operand_hack()"]

    class IDA_Instruction,Codegen_Hook,AVXIntrinsic_Helper,Microcode_Generation emphasis
```

**Key Features:**
- Extends Hex-Rays microcode generation to support AVX, AVX2, and SSE instructions.
- Translates complex vector operations into readable intrinsic function calls (`m_call` with helper names) [src/microavx.cpp:134-135]().
- Handles various operand types including registers (XMM, YMM, ZMM) and memory [src/microavx.cpp:44-49]().
- Provides helper functions for creating intrinsic calls with proper return types and arguments [src/microavx.cpp:141-198]().

### Appcall Viewer

The Appcall Viewer provides a specialized interface for displaying and managing mass string decryption results. It leverages IDA's Appcall feature to execute a program's own decryption functions during debugging. The implementation resides in `src/appcall_view.cpp` [src/appcall_view.cpp:1-411]().

```mermaid
flowchart TB
    subgraph "Appcall View System"
        direction TB
        AppView["Appcall View"] --> Display["Results Display"]
        AppView --> Operations["Operations"]
        
        Display --> ResultsList["Decrypted Strings List"]
        Display --> DetailView["Call Details & Hints"]
        
        Operations --> Jump["Navigation\n- To Disassembly\n- To Pseudocode\n- To Patch Location"]
        Operations --> Apply["Apply Results\n- Write Comments\n- Apply Patches\n- Export to File"]
        Operations --> ReExec["Re-execute with\nDifferent Function"]
    end
    
    Debugger["IDA Debugger"] --> |"Appcall"| DecryptFuncs["Program's Own\nDecryption Functions"]
    DecryptFuncs --> AppView
    
    class AppView,Apply,ReExec emphasis
```

**Key Features:**
- View decrypted strings together with their addresses and any error messages [src/appcall_view.cpp:37-45]().
- Navigate directly to the location of encrypted strings in both disassembly and pseudocode views [src/appcall_view.cpp:93-108]().
- Apply the decryption results as comments or patches in the database [src/appcall_view.cpp:111-137]().
- Export decrypted strings to a text file for further analysis [src/appcall_view.cpp:139-165]().
- Re-execute decryption with a different function for previously identified encrypted strings [src/appcall_view.cpp:167-179]().

For details, see [AVX Lifter and Appcall Viewer](#5.2).

Sources: [src/microavx.cpp:1-1000](), [src/microavx.cpp:44-49](), [src/microavx.cpp:134-135](), [src/microavx.cpp:141-198](), [src/appcall_view.cpp:1-411](), [src/appcall_view.cpp:37-45](), [src/appcall_view.cpp:93-108](), [src/appcall_view.cpp:111-137](), [src/appcall_view.cpp:139-165](), [src/appcall_view.cpp:167-179]()

## COM Helper

The COM Helper is a specialized tool for analyzing and working with COM (Component Object Model) interfaces and objects, making it easier to reverse engineer Windows applications that use COM.

```mermaid
flowchart TB
    subgraph "COM Helper System"
        direction TB
        COMInit["com_init()"] --> LoadGUIDs["Load GUIDs\nfrom clsid.cfg"]
        COMInit --> ImportTypes["Import COM\nTypes from TIL"]
        
        FindGUID["com_find_guid_type()"] --> IdentifyGUID["Identify GUID\nat Address"]
        IdentifyGUID --> NameGUID["Name GUID\nand Interface"]
        NameGUID --> ImportInterface["Import Interface\nType Information"]
        
        ScanFunc["com_scan()"] --> FindCOMCalls["Find CoCreateInstance\nand QueryInterface Calls"]
        FindCOMCalls --> ProcessArgs["Process Call Arguments"]
        ProcessArgs --> ApplyTypes["Apply Interface Types\nto Variables"]
    end
    
    DisasmView["Disassembly\nView"] --> FindGUID
    TypeLib["Type Libraries\n(vc10_64, vc6win)"] --> ImportTypes
    GUIDDatabase["GUID Database\n(clsid.cfg)"] --> LoadGUIDs
    HexRaysView["Hex-Rays\nView"] --> ScanFunc
    
    class COMInit,FindGUID,ScanFunc emphasis
```

**Key Features:**
- Identifies GUIDs (Global Unique Identifiers) in the binary and resolves them to known interface names
- Automatically imports interface type information from type libraries
- Analyzes CoCreateInstance, CoGetClassObject, QueryInterface, and similar COM-related API calls
- Enhances decompiled code by applying correct interface types to variables based on detected GUIDs

### Usage

The COM Helper works automatically when analyzing code that contains COM references:

1. When a GUID data structure is detected, it:
   - Looks up the GUID in its database (clsid.cfg)
   - Renames the GUID with the appropriate interface name
   - Imports the interface type information
   - Adds comments with the GUID string representation

2. When analyzing decompiled code, it:
   - Identifies COM-related API calls
   - Determines the target interface type from the RIID parameter
   - Updates the type of the output variable to match the interface

The COM Helper significantly improves the readability of code that interacts with COM objects by providing meaningful type information and interface names instead of cryptic GUIDs.

For details, see [COM Helper](#5.3).

Sources: [src/comhelper.cpp:119-142](), [src/comhelper.cpp:161-208](), [src/comhelper.cpp:339-345]()

## Patching and Binary Modification

HRTNG provides a suite of tools for patching and modifying binaries, both in the IDA database and directly in files. These utilities are crucial for tasks such as NOP filling, jump patching, search-and-patch operations, and generating `.dec` files for external use.

```mermaid
flowchart TD
    subgraph "Patching and Binary Modification"
        direction LR
        PatchOps["Patching Operations"] --> NOPFill["NOP Fill"]
        PatchOps --> JumpPatch["Jump Patching"]
        PatchOps --> SearchAndPatch["Search and Patch"]
        PatchOps --> DebuggerPatch["Debugger Patching"]
        PatchOps --> FilePatch["File Patching"]
        PatchOps --> DecFileGen["Generate .dec File"]
    end

    InputBinary["Input Binary"] --> PatchOps
    PatchOps --> ModifiedIDB["Modified IDA Database"]
    PatchOps --> ModifiedFile["Modified Binary File"]
    PatchOps --> DecFile[".dec File"]

    class PatchOps,NOPFill,JumpPatch,SearchAndPatch,DecFileGen emphasis
```

**Key Features:**
- **NOP Fill:** Replace instructions with NOPs (No Operation) to disable code execution.
- **Jump Patching:** Modify conditional or unconditional jumps to alter control flow.
- **Search and Patch:** Find specific byte patterns or instructions and replace them.
- **Debugger Patching:** Apply patches directly within the IDA debugger context.
- **File Patching:** Modify the underlying binary file on disk.
- **.dec File Generation:** Create `.dec` files, which are IDA-specific patch files that can be applied to other IDBs or binaries.

These tools provide granular control over binary modification, enabling reverse engineers to test hypotheses, bypass protections, or fix issues directly within the IDA environment.

For details, see [Patching and Binary Modification](#5.4).

Sources: [src/patch.cpp:1-1000]() (example, specific functions for each feature would be cited in child page)

## Type Transformation Tools

HRTNG includes several specialized tools for handling complex type transformations and pointer manipulations that are common in low-level C/C++ code.

```mermaid
flowchart TB
    subgraph "Type Transformation Tools"
        direction TB
        Reinterp["reinterpret_cast\nSystem"] --> ReinterpOps["Operations"]
        ContOf["CONTAINER_OF\nMacro System"] --> ContOfOps["Operations"]
        
        ReinterpOps --> Insert["Insert\nreinterpret_cast"]
        ReinterpOps --> Remove["Remove\nreinterpret_cast"]
        ReinterpOps --> Convert["Convert\nOffset Expressions"]
        
        ContOfOps --> UseContOf["Use CONTAINER_OF\nfor Pointer"]
        ContOfOps --> DestroyContOf["Remove\nCONTAINER_OF"]
        ContOfOps --> AutoConvert["Auto-Convert\nNegative Offsets"]
    end
    
    PtrExpr["Pointer\nExpressions"] --> Reinterp
    Reinterp --> StructAccess["Structure Member\nAccess Expressions"]
    
    NegOffset["Negative Offset\nExpressions"] --> ContOf
    ContOf --> ParentStruct["Parent Structure\nAccess"]
    
    class Reinterp,ContOf,Convert,AutoConvert emphasis
```

### reinterpret_cast System

The reinterpret_cast functionality allows for transforming pointer expressions into structure member accesses, similar to the C++ reinterpret_cast operator but with enhanced visualization in the decompiler.

**Key Features:**
- Convert raw pointer arithmetic (ptr + offset) into structure member access expressions [src/cast.cpp:147-267]().
- Visualize complex data structures when working with void pointers or when type information is limited.
- Maintain the transformation in a persistent database so it's preserved across sessions.

**Usage:**
1. Position the cursor on a pointer expression
2. Right-click and select "[hrt] reinterpret_cast..."
3. Choose the target structure type
4. The expression will be transformed to show structure member access

### CONTAINER_OF Macro Support

The CONTAINER_OF functionality implements support for the common Linux kernel pattern of accessing a containing structure from a pointer to one of its members.

**Key Features:**
- Convert expressions of the form `ptr - offset` into CONTAINER_OF helper calls [src/cast.cpp:367-413]().
- Automatically identify potential container structs based on assignment analysis.
- Provide clear visualization of the relationship between nested structures.

**Usage:**
1. Position the cursor on a pointer subtraction or addition expression
2. Right-click and select "[hrt] Use CONTAINER_OF here"
3. Enter the base structure member information
4. The expression will be transformed to show container structure access

These type transformation tools significantly improve code readability when working with complex data structures, particularly in kernel code, drivers, and other low-level software that makes extensive use of pointer arithmetic and container patterns.

Sources: [src/cast.cpp:33-54](), [src/cast.cpp:147-267](), [src/cast.cpp:367-413](), [src/cast.cpp:419-442]()

## Utility Integration with IDA UI

All the utilities in HRTNG are seamlessly integrated with the IDA Pro user interface, making them easily accessible through menus, keyboard shortcuts, and context menus.

| Tool | Access Method | Keyboard Shortcut | Context |
|------|---------------|-------------------|---------|
| Microcode Explorer | View → Open subviews → Generate pseudocode → [hrt] Microcode Explorer... | - | Function context |
| Appcall View | View → Open subviews → Function calls → [hrt] Last mass-decr results | - | After mass string decryption |
| reinterpret_cast | Context menu in Hex-Rays view | I | On pointer expressions |
| Remove reinterpret_cast | Context menu in Hex-Rays view | I | On reinterpret_cast expressions |
| CONTAINER_OF | Context menu in Hex-Rays view | - | On offset expressions |
| Remove CONTAINER_OF | Context menu in Hex-Rays view | - | On CONTAINER_OF expressions |

These tools complement the core deobfuscation and analysis capabilities of HRTNG by providing specialized utilities for specific reverse engineering tasks, enhancing IDA Pro's built-in functionality with domain-specific knowledge and optimized workflows.

Sources: [src/MicrocodeExplorer.h:5](), [src/appcall_view.cpp:71-74](), [src/cast.cpp:40-42](), [src/cast.cpp:431-432]()

---

