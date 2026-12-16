<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 7 Symbol Management · fetched 2026-11-16 -->

# Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp](hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/settings.cpp)
- [hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/dump.cpp](hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/dump.cpp)
- [hyperdbg/symbol-parser/code/symbol-parser.cpp](hyperdbg/symbol-parser/code/symbol-parser.cpp)
- [hyperdbg/symbol-parser/header/symbol-parser.h](hyperdbg/symbol-parser/header/symbol-parser.h)
- [utils/counter.py](utils/counter.py)

</details>



## Purpose and Scope

The Symbol Management system provides debug symbol resolution for HyperDbg, enabling the conversion of function and variable names to memory addresses, structure field offset queries, and type information retrieval. This system integrates with the Windows DbgHelp API and Microsoft Symbol Server to load and parse PDB (Program Database) files for both kernel and user-mode modules.

The symbol parser is implemented as the `symbol-parser` library, which is consumed by `libhyperdbg` and exposed through the SDK for external applications. It depends on the `pdbex` library (included as a Git submodule) for advanced PDB parsing and structure visualization.

Symbol management underpins multiple HyperDbg features:
- **Command execution**: Converting symbolic names to addresses for commands like `bp` and memory access (see [Command Interface](#4))
- **Script engine**: Resolving symbols within script expressions using the `.` prefix notation (see [Script Engine](#6))
- **Disassembler**: Displaying function names in disassembly output via callback integration
- **Structure visualization**: Parsing and displaying structure contents via the `dt` command using `pdbex`
- **Memory dumping**: Resolving addresses for the `.dump` command (see [Debugging Commands](#4.4))

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:1-12](), [.gitmodules:1-3]()

## System Architecture

```mermaid
graph TB
    subgraph "User Commands"
        BP["bp nt!ExAllocatePool<br/>Breakpoint Command"]
        DT["dt nt!_EPROCESS<br/>Structure Display"]
        X["x nt!*Allocate*<br/>Symbol Search"]
        U["u nt!KeInitializeAffinityEx<br/>Disassembly"]
        DUMP[".dump @rax @rbx<br/>Memory Dump"]
    end
    
    subgraph "Symbol Parser Library (symbol-parser.lib)"
        SymInit["SymInit()<br/>Initialize DbgHelp"]
        SymConvert["SymConvertNameToAddress()<br/>Name→Address Resolution"]
        SymFieldOffset["SymGetFieldOffset()<br/>Structure Field Queries"]
        SymSearch["SymSearchSymbolForMask()<br/>Symbol Enumeration"]
        SymDisasm["SymCreateSymbolTableForDisassembler()<br/>Disassembler Integration"]
        SymLoad["SymbolInitLoad()<br/>Batch Symbol Loading"]
        SymDownload["SymbolPdbDownload()<br/>Download from Symbol Server"]
        SymShow["SymShowDataBasedOnSymbolTypes()<br/>Structure Display via pdbex"]
    end
    
    subgraph "Module Tracking"
        LoadedModules["g_LoadedModules<br/>vector<PSYMBOL_LOADED_MODULE_DETAILS>"]
        ModuleDetails["SYMBOL_LOADED_MODULE_DETAILS<br/>BaseAddress, ModuleBase<br/>ModuleName, AlternativeName<br/>PdbFilePath"]
    end
    
    subgraph "Windows DbgHelp API"
        DbgHelpInit["SymInitialize()"]
        DbgHelpLoad["SymLoadModule64()"]
        DbgHelpName["SymFromName()"]
        DbgHelpType["SymGetTypeInfo()"]
        DbgHelpEnum["SymEnumSymbols()"]
    end
    
    subgraph "External Libraries"
        PDBEX["pdbex_export()<br/>Structure Parser<br/>(Git Submodule)"]
        SymSrv["SymSrvGetFileIndexInfo()<br/>PDB GUID Extraction"]
    end
    
    BP --> SymConvert
    DT --> SymShow
    DT --> SymFieldOffset
    X --> SymSearch
    U --> SymDisasm
    DUMP --> SymConvert
    
    SymConvert --> LoadedModules
    SymFieldOffset --> LoadedModules
    SymSearch --> LoadedModules
    SymDisasm --> LoadedModules
    
    SymInit --> DbgHelpInit
    SymLoad --> SymDownload
    SymLoad --> LoadedModules
    
    LoadedModules --> ModuleDetails
    
    SymConvert --> DbgHelpName
    SymFieldOffset --> DbgHelpType
    SymSearch --> DbgHelpEnum
    SymDisasm --> DbgHelpEnum
    
    SymLoad --> DbgHelpLoad
    SymDownload --> SymSrv
    
    SymFieldOffset --> PDBEX
    DT --> PDBEX
```

**Symbol Management System Architecture**

The symbol parser maintains a global registry of loaded modules (`g_LoadedModules`) and interfaces with Windows DbgHelp for symbol operations. Commands interact with high-level symbol functions, which query the module registry and delegate to DbgHelp or external libraries.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:18-23](), [hyperdbg/symbol-parser/header/symbol-parser.h:28-36]()

## Module Tracking System

```mermaid
graph TB
    subgraph "Module Loading Flow"
        CheckInit["Check g_IsLoadedModulesInitialized"]
        CallSymInit["SymInit()<br/>Initialize if needed"]
        GetParams["SymGetFileParams()<br/>Extract PDB size"]
        ExtractName["_splitpath()<br/>Extract module name"]
        CheckAltName["SymCheckAndRemoveWow64Prefix()<br/>SymCheckNtoskrnlPrefix()"]
        LoadModule["SymLoadModule64()<br/>Load into DbgHelp"]
        AllocDetails["Allocate SYMBOL_LOADED_MODULE_DETAILS"]
        AddToList["g_LoadedModules.push_back()"]
    end
    
    subgraph "Module Details Storage"
        BaseAddr["BaseAddress<br/>Module load address"]
        ModBase["ModuleBase<br/>DbgHelp handle"]
        ModName["ModuleName<br/>Lowercase name"]
        AltName["ModuleAlternativeName<br/>e.g., 'nt' for ntoskrnl"]
        PdbPath["PdbFilePath<br/>Full path to PDB"]
    end
    
    subgraph "Module Name Handling"
        Wow64["32-bit modules in System32<br/>Remove 'w' prefix"]
        Ntoskrnl["ntoskrnl/ntkrnlmp/ntkrnlpa/ntkrpamp<br/>→ 'nt'"]
        Standard["Other modules<br/>Use filename"]
    end
    
    CheckInit --> CallSymInit
    CallSymInit --> GetParams
    GetParams --> ExtractName
    ExtractName --> CheckAltName
    CheckAltName --> Wow64
    CheckAltName --> Ntoskrnl
    CheckAltName --> Standard
    Wow64 --> LoadModule
    Ntoskrnl --> LoadModule
    Standard --> LoadModule
    LoadModule --> AllocDetails
    AllocDetails --> BaseAddr
    AllocDetails --> ModBase
    AllocDetails --> ModName
    AllocDetails --> AltName
    AllocDetails --> PdbPath
    BaseAddr --> AddToList
    ModBase --> AddToList
    ModName --> AddToList
    AltName --> AddToList
    PdbPath --> AddToList
```

**Module Loading and Tracking Flow**

Each loaded module is tracked in a `SYMBOL_LOADED_MODULE_DETAILS` structure containing both the actual module name and alternative names for compatibility.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:531-657](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:426-475](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:485-520]()

### SYMBOL_LOADED_MODULE_DETAILS Structure

| Field | Type | Description |
|-------|------|-------------|
| `BaseAddress` | `UINT64` | Module's base address in memory |
| `ModuleBase` | `UINT64` | DbgHelp's internal module handle |
| `ModuleName` | `char[_MAX_FNAME]` | Lowercase module name extracted from PDB filename |
| `ModuleAlternativeName` | `char[_MAX_FNAME]` | Alternative name (e.g., `"nt"` for ntoskrnl variants, or actual name for wow64 modules) |
| `PdbFilePath` | `char[MAX_PATH]` | Full path to the loaded PDB file |

Sources: [hyperdbg/symbol-parser/header/symbol-parser.h:28-36]()

## Symbol Initialization and Loading

### Initialization

```mermaid
graph LR
    SymInit["SymInit()"]
    GetOptions["SymGetOptions()"]
    SetOptions["SymSetOptions()<br/>SYMOPT_DEBUG | SYMOPT_CASE_INSENSITIVE"]
    SymInitialize["SymInitialize()<br/>GetCurrentProcess(), NULL, FALSE"]
    SetFlag["g_IsLoadedModulesInitialized = TRUE"]
    
    SymInit --> GetOptions
    GetOptions --> SetOptions
    SetOptions --> SymInitialize
    SymInitialize --> SetFlag
```

**Symbol System Initialization**

The `SymInit()` function initializes the Windows DbgHelp library with case-insensitive symbol lookups and debug output enabled.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:374-416]()

### Batch Symbol Loading

The `SymbolInitLoad()` function processes a buffer of module details and loads symbols for each module, handling both local PDB files and remote symbols from Microsoft Symbol Server.

**Symbol Path Format:**
```
SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols
```

**Components:**
- **`SRV`**: Indicates symbol server usage
- **`C:\Symbols`**: Local cache directory
- **`https://msdl.microsoft.com/download/symbols`**: Microsoft Symbol Server URL

```mermaid
graph TB
    Start["SymbolInitLoad()"]
    ParsePath["Parse symbol path<br/>Split by '*'"]
    IterateModules["Iterate MODULE_SYMBOL_DETAIL array"]
    CheckAbort["Check g_AbortLoadingExecution"]
    CheckSymDetails["Check IsSymbolDetailsFound"]
    CheckLocalPath["Check IsLocalSymbolPath"]
    
    subgraph "Local PDB"
        LocalExists["IsFileExists()<br/>Check PDB exists"]
        LocalCheckAlt["Check alternative names<br/>SymCheckAndRemoveWow64Prefix()"]
        LocalLoad["SymLoadFileSymbol()<br/>Load PDB"]
    end
    
    subgraph "Remote PDB"
        BuildPath["Build local cache path<br/>SymDir + PdbPath + GUID + PdbPath"]
        RemoteExists["Check if cached"]
        Download["SymbolPdbDownload()<br/>Download if missing"]
        RemoteCheckAlt["Check alternative names"]
        RemoteLoad["SymLoadFileSymbol()<br/>Load cached PDB"]
    end
    
    Start --> ParsePath
    ParsePath --> IterateModules
    IterateModules --> CheckAbort
    CheckAbort --> CheckSymDetails
    CheckSymDetails --> CheckLocalPath
    
    CheckLocalPath -->|Local| LocalExists
    LocalExists --> LocalCheckAlt
    LocalCheckAlt --> LocalLoad
    
    CheckLocalPath -->|Remote| BuildPath
    BuildPath --> RemoteExists
    RemoteExists --> Download
    Download --> RemoteCheckAlt
    RemoteCheckAlt --> RemoteLoad
    
    LocalLoad --> IterateModules
    RemoteLoad --> IterateModules
```

**Batch Symbol Loading Process**

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:1863-2062]()

### Alternative Module Name Handling

HyperDbg handles special cases for module names:

**Windows Kernel Variants:**
All kernel variants map to the alternative name `"nt"`:
- `ntoskrnl.exe` (single CPU)
- `ntkrnlmp.exe` (multi-processor)
- `ntkrnlpa.exe` (PAE)
- `ntkrpamp.exe` (multi-processor PAE)

**32-bit WOW64 Modules:**
For 32-bit modules in `C:\Windows\System32`, the `w` prefix is removed from the module name. The function `SymCheckAndRemoveWow64Prefix()` detects this pattern and uses the actual module filename as the alternative name.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:485-520](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:426-475]()

## Symbol Resolution

### Name to Address Conversion

```mermaid
graph TB
    SymConvertNameToAddress["SymConvertNameToAddress()<br/>Input: 'module!FunctionName' or 'FunctionName'"]
    ParseName["Parse module and function name<br/>Split by '!'"]
    CheckModule["Check if module specified"]
    
    subgraph "Module Name Resolution"
        HasModule["Extract module name"]
        SearchModules["Search g_LoadedModules"]
        CheckModuleName["strcmp() with ModuleName"]
        CheckAltName["strcmp() with ModuleAlternativeName"]
        BuildFinal["Build final name<br/>module!FunctionName"]
    end
    
    subgraph "Default to 'nt'"
        NoModule["No module specified"]
        FindNt["Find module with AlternativeName = 'nt'"]
        BuildNt["Build nt!FunctionName"]
    end
    
    SymFromName["SymFromName()<br/>DbgHelp API"]
    ReturnAddress["Return Symbol->Address"]
    
    SymConvertNameToAddress --> ParseName
    ParseName --> CheckModule
    
    CheckModule -->|Has '!'| HasModule
    HasModule --> SearchModules
    SearchModules --> CheckModuleName
    SearchModules --> CheckAltName
    CheckModuleName --> BuildFinal
    CheckAltName --> BuildFinal
    BuildFinal --> SymFromName
    
    CheckModule -->|No '!'| NoModule
    NoModule --> FindNt
    FindNt --> BuildNt
    BuildNt --> SymFromName
    
    SymFromName --> ReturnAddress
```

**Symbol Name to Address Resolution**

The function `SymConvertNameToAddress()` converts symbolic names to memory addresses. If no module is specified, it defaults to `"nt"` (the Windows kernel).

**Example Conversions:**
- `"nt!ExAllocatePool"` → Resolved address in ntoskrnl
- `"ExAllocatePool"` → Resolved address in ntoskrnl (defaults to `"nt"`)
- `"win32kbase!NtUserGetDC"` → Resolved address in win32kbase module

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:803-929]()

### Module Base Lookup

The `SymGetModuleBaseFromSearchMask()` function retrieves module information from a search mask:

```mermaid
graph LR
    Input["Input: 'module!symbol' or 'symbol'"]
    CheckDelim["Check for '!' delimiter"]
    ExtractMod["Extract module name<br/>Convert to lowercase"]
    SearchLoop["Iterate g_LoadedModules"]
    CompareMain["strcmp(ModuleName)"]
    CompareAlt["strcmp(ModuleAlternativeName)"]
    Return["Return SYMBOL_LOADED_MODULE_DETAILS*"]
    
    Input --> CheckDelim
    CheckDelim -->|Has '!'| ExtractMod
    CheckDelim -->|No '!'| DefaultNt["Default to 'nt'"]
    ExtractMod --> SearchLoop
    DefaultNt --> SearchLoop
    SearchLoop --> CompareMain
    SearchLoop --> CompareAlt
    CompareMain --> Return
    CompareAlt --> Return
```

**Module Base Lookup from Search Mask**

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:83-189]()

## Structure and Type Information

### Field Offset Resolution

The `SymGetFieldOffset()` function queries the offset of a field within a structure, enabling scripts and commands to access structure members.

**Workflow:**
1. Parse structure name to extract module (default to `"nt"`)
2. Call `SymGetModuleBaseFromSearchMask()` to find module details
3. Convert type and field names to wide characters
4. Call `SymGetFieldOffsetFromModule()` which:
   - Calls `SymGetTypeFromNameW()` to get type index
   - Calls `SymGetTypeInfo()` with `TI_GET_CHILDRENCOUNT` to get field count
   - Allocates buffer for children indices
   - Calls `SymGetTypeInfo()` with `TI_FINDCHILDREN` to enumerate fields
   - Iterates children to find matching field name
   - Returns offset via `TI_GET_OFFSET` or `TI_GET_BITPOSITION` for bitfields

```mermaid
graph TB
    SymGetFieldOffset["SymGetFieldOffset()<br/>'nt!_EPROCESS', 'ImageFileName'"]
    GetModule["SymGetModuleBaseFromSearchMask()"]
    RemoveModule["Remove 'nt!' prefix"]
    ConvertWide["Convert to WCHAR"]
    CallHelper["SymGetFieldOffsetFromModule()"]
    
    subgraph "Type Information Query"
        GetType["SymGetTypeFromNameW()<br/>Get type index"]
        GetChildCount["SymGetTypeInfo()<br/>TI_GET_CHILDRENCOUNT"]
        AllocBuffer["Allocate _TI_FINDCHILDREN_PARAMS"]
        FindChildren["SymGetTypeInfo()<br/>TI_FINDCHILDREN"]
        IterateFields["Iterate child fields"]
        MatchField["wcscmp(ChildName, FieldName)"]
        GetOffset["SymGetTypeInfo()<br/>TI_GET_OFFSET or TI_GET_BITPOSITION"]
    end
    
    SymGetFieldOffset --> GetModule
    GetModule --> RemoveModule
    RemoveModule --> ConvertWide
    ConvertWide --> CallHelper
    CallHelper --> GetType
    GetType --> GetChildCount
    GetChildCount --> AllocBuffer
    AllocBuffer --> FindChildren
    FindChildren --> IterateFields
    IterateFields --> MatchField
    MatchField --> GetOffset
```

**Structure Field Offset Resolution**

**Example Usage:**
- Query: `SymGetFieldOffset("nt!_EPROCESS", "ImageFileName", &offset)`
- Result: `offset = 0x5a8` (offset to process name in `_EPROCESS`)

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:941-1019](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:201-320]()

### Data Type Size Query

The `SymGetDataTypeSize()` function retrieves the size of a structure or data type:

```c
SymGetDataTypeSize("nt!_EPROCESS", &size)
// Returns: size = 0xb00 (example)
```

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:1030-1090](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:330-367]()

## Symbol Enumeration and Search

### Symbol Search by Mask

The `SymSearchSymbolForMask()` function enumerates symbols matching a search pattern:

```mermaid
graph LR
    Input["Input: 'nt!*Allocate*'"]
    GetModule["SymGetModuleBaseFromSearchMask()"]
    EnumSymbols["SymEnumSymbols()<br/>GetCurrentProcess()<br/>ModuleBase<br/>SearchMask<br/>SymDisplayMaskSymbolsCallback"]
    Callback["SymDisplayMaskSymbolsCallback()<br/>For each match"]
    Display["SymShowSymbolDetails()<br/>Display: address, module!name"]
    
    Input --> GetModule
    GetModule --> EnumSymbols
    EnumSymbols --> Callback
    Callback --> Display
```

**Symbol Enumeration Process**

The callback `SymDisplayMaskSymbolsCallback()` is invoked for each matching symbol, which then calls `SymShowSymbolDetails()` to format and display the symbol information.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:1099-1136](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1481-1493](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1528-1564]()

## Disassembler Integration

### Symbol Table Creation

The `SymCreateSymbolTableForDisassembler()` function creates a symbol map for the disassembler, enabling it to display function names in disassembly output:

```mermaid
graph TB
    CreateTable["SymCreateSymbolTableForDisassembler()<br/>Input: Callback function"]
    SetCallback["Set g_SymbolMapForDisassembler"]
    IterateModules["Iterate g_LoadedModules"]
    SetModuleName["Set g_CurrentModuleName"]
    EnumSymbols["SymEnumSymbols()<br/>NULL mask (all symbols)"]
    
    subgraph "Per-Symbol Callback"
        DeliverCallback["SymDeliverDisassemblerSymbolMapCallback()"]
        CheckCallback["Check g_SymbolMapForDisassembler != NULL"]
        CallRemote["g_SymbolMapForDisassembler()<br/>Address, ModuleName, SymbolName, Size"]
    end
    
    CreateTable --> SetCallback
    SetCallback --> IterateModules
    IterateModules --> SetModuleName
    SetModuleName --> EnumSymbols
    EnumSymbols --> DeliverCallback
    DeliverCallback --> CheckCallback
    CheckCallback --> CallRemote
    CallRemote --> IterateModules
```

**Disassembler Symbol Table Creation**

The callback delivers each symbol's address, module name, symbol name, and size to the disassembler's symbol map.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:1146-1189](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1504-1519]()

## PDB Download and Symbol Server

### PDB Metadata Extraction

Before downloading, HyperDbg extracts PDB metadata (filename, GUID, age) from PE files:

**Function:** `SymConvertFileToPdbFileAndGuidAndAgeDetails()`

```mermaid
graph TB
    Input["Input: LocalFilePath, Is32BitModule"]
    CheckWow64["Is32BitModule?"]
    ConvertPath["SymConvertWow64CompatibilityPaths()<br/>System32 → SysWOW64<br/>Program Files → (x86)"]
    GetIndex["SymSrvGetFileIndexInfo()<br/>Extract GUID and Age"]
    FormatPdb["Format PDB filename"]
    FormatGuid["Format GUID+Age string<br/>'%08x%04x%04x...'"]
    
    Input --> CheckWow64
    CheckWow64 -->|Yes| ConvertPath
    CheckWow64 -->|No| GetIndex
    ConvertPath --> GetIndex
    GetIndex --> FormatPdb
    GetIndex --> FormatGuid
```

**PDB Metadata Extraction**

For 32-bit modules, the path is converted to WOW64 equivalents before extraction.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:1790-1849](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1751-1777]()

### Symbol Download Process

```mermaid
graph TB
    SymbolPdbDownload["SymbolPdbDownload()<br/>SymName, GUID, SymPath"]
    ParsePath["Parse symbol path<br/>Extract local dir and server URL"]
    BuildUrl["Build download URL<br/>Server/SymName/GUID/SymName"]
    BuildLocal["Build local cache path<br/>SymDir/SymName/GUID/SymName"]
    CreateDir["CreateDirectoryRecursive()<br/>Create cache directory"]
    Download["URLDownloadToFileA()<br/>Download PDB"]
    CheckResult["Check download result"]
    
    SymbolPdbDownload --> ParsePath
    ParsePath --> BuildUrl
    ParsePath --> BuildLocal
    BuildLocal --> CreateDir
    CreateDir --> Download
    BuildUrl --> Download
    Download --> CheckResult
```

**Symbol Download from Microsoft Symbol Server**

**Example:**
- Input: `"ntdll.pdb"`, `"C8C69C8A...3"`, `"SRV*C:\Symbols*https://msdl.microsoft.com/download/symbols"`
- Download URL: `https://msdl.microsoft.com/download/symbols/ntdll.pdb/C8C69C8A...3/ntdll.pdb`
- Cache Path: `C:\Symbols\ntdll.pdb\C8C69C8A...3\ntdll.pdb`

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:2075-2123]()

### Abort Mechanism

The `SymbolAbortLoading()` function sets a global flag to abort lengthy download or load operations:

```c
g_AbortLoadingExecution = TRUE
```

This flag is checked during `SymbolInitLoad()` iteration to allow early termination when the user presses CTRL+C.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:2131-2139](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1888-1895]()

## Structure Display Integration (pdbex)

The `SymShowDataBasedOnSymbolTypes()` function integrates with the `pdbex` library to parse and display structure contents:

```mermaid
graph TB
    DTCommand["dt command<br/>'dt nt!_EPROCESS @rax'"]
    ParseParams["Parse TypeName and AdditionalParameters"]
    GetModule["SymGetModuleBaseFromSearchMask()<br/>Get PDB file path"]
    SplitArgs["SplitPathAndArgs()<br/>Parse display options"]
    AllocArgv["Allocate char** argv array"]
    
    subgraph "Build pdbex Arguments"
        Argv0["argv[0] = NULL (file name)"]
        Argv1["argv[1] = TypeName"]
        Argv2["argv[2] = PdbFilePath"]
        Argv3["argv[3+] = Additional params"]
    end
    
    CallPdbex["pdbex_export()<br/>argc, argv, is_struct, BufferAddress"]
    
    DTCommand --> ParseParams
    ParseParams --> GetModule
    GetModule --> SplitArgs
    SplitArgs --> AllocArgv
    AllocArgv --> Argv0
    Argv0 --> Argv1
    Argv1 --> Argv2
    Argv2 --> Argv3
    Argv3 --> CallPdbex
```

**Structure Display via pdbex Integration**

The `pdbex_export()` function parses the PDB file and formats the structure based on the buffer address provided, enabling the `dt` command to display structure contents with proper field names and offsets.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:2153-2263]()

## Global State and Configuration

### Global Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `g_LoadedModules` | `vector<PSYMBOL_LOADED_MODULE_DETAILS>` | List of all loaded modules with their symbol information |
| `g_IsLoadedModulesInitialized` | `BOOLEAN` | Tracks whether DbgHelp has been initialized |
| `g_AbortLoadingExecution` | `BOOLEAN` | Flag to abort loading/downloading operations |
| `g_CurrentModuleName` | `char*` | Current module name during enumeration (for callbacks) |
| `g_MessageHandler` | `PVOID` | Callback function pointer for displaying messages |
| `g_SymbolMapForDisassembler` | `SymbolMapCallback` | Callback for delivering symbols to disassembler |

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:18-23]()

### Message Handler

The `SymSetTextMessageCallback()` function registers a callback for message display, allowing the CLI to intercept and format symbol parser messages:

```c
void SymSetTextMessageCallback(PVOID Handler)
{
    g_MessageHandler = Handler;
    pdbex_set_logging_method_export(Handler);
}
```

This also propagates the message handler to the `pdbex` library.

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:31-40]()

## Key API Functions

### Core Symbol Operations

| Function | Purpose | Returns |
|----------|---------|---------|
| `SymInit()` | Initialize DbgHelp symbol system | `BOOLEAN` |
| `SymLoadFileSymbol(BaseAddress, PdbFileName, CustomModuleName)` | Load a PDB file into symbol system | `UINT32` (0=success, -1=error) |
| `SymUnloadModuleSymbol(ModuleName)` | Unload a specific module's symbols | `UINT32` |
| `SymUnloadAllSymbols()` | Unload all symbols and cleanup DbgHelp | `UINT32` |

### Resolution Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `SymConvertNameToAddress(FunctionOrVariableName, WasFound)` | Convert symbol name to memory address | `UINT64` address |
| `SymGetFieldOffset(TypeName, FieldName, FieldOffset)` | Get offset of structure field | `BOOLEAN` |
| `SymGetDataTypeSize(TypeName, TypeSize)` | Get size of data type | `BOOLEAN` |
| `SymSearchSymbolForMask(SearchMask)` | Enumerate symbols matching pattern | `UINT32` |

### Batch Operations

| Function | Purpose | Returns |
|----------|---------|---------|
| `SymbolInitLoad(BufferToStoreDetails, StoredLength, DownloadIfAvailable, SymbolPath, IsSilentLoad)` | Load symbols for multiple modules | `BOOLEAN` |
| `SymbolPdbDownload(SymName, GUID, SymPath, IsSilentLoad)` | Download PDB from symbol server | `BOOLEAN` |
| `SymbolAbortLoading()` | Abort ongoing load/download operations | `VOID` |

### Integration Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `SymCreateSymbolTableForDisassembler(CallbackFunction)` | Build symbol table for disassembler | `BOOLEAN` |
| `SymShowDataBasedOnSymbolTypes(TypeName, Address, IsStruct, BufferAddress, AdditionalParameters)` | Display structure via pdbex | `BOOLEAN` |
| `SymSetTextMessageCallback(Handler)` | Register message display callback | `VOID` |

### Helper Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `SymGetModuleBaseFromSearchMask(SearchMask, SetModuleNameGlobally)` | Find module info from name pattern | `PSYMBOL_LOADED_MODULE_DETAILS` |
| `SymConvertFileToPdbFileAndGuidAndAgeDetails(LocalFilePath, PdbFilePath, GuidAndAgeDetails, Is32BitModule)` | Extract PDB metadata from PE file | `BOOLEAN` |
| `SymCheckAndRemoveWow64Prefix(ModuleAddress, PdbFileName, CustomModuleName)` | Detect and remove WOW64 prefix | `BOOLEAN` |
| `SymCheckNtoskrnlPrefix(PdbFileName, CustomModuleName)` | Check for ntoskrnl variants | `BOOLEAN` |

Sources: [hyperdbg/symbol-parser/code/symbol-parser.cpp:374-416](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:531-657](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:666-718](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:725-793](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:803-929](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:941-1019](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1030-1090](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1099-1136](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1146-1189](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:1863-2062](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:2075-2123](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:2131-2139](), [hyperdbg/symbol-parser/code/symbol-parser.cpp:2153-2263]()

---

