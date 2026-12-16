<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 7 Output Formats · fetched 2026-11-16 -->

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Cpp2IL.Core/Graphs/Block.cs](Cpp2IL.Core/Graphs/Block.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/WasmKeyFunctionAddresses.cs](Cpp2IL.Core/Il2CppApiFunctions/WasmKeyFunctionAddresses.cs)
- [Cpp2IL.Core/InstructionSets/Arm64InstructionSet.cs](Cpp2IL.Core/InstructionSets/Arm64InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs](Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs](Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs)
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs](Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs)
- [Cpp2IL.Core/Utils/WasmUtils.cs](Cpp2IL.Core/Utils/WasmUtils.cs)
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs](Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs)

</details>



Output Formats in Cpp2IL determine how the results of the IL2CPP reverse engineering process are presented to users. They represent the final stage in the Cpp2IL pipeline, transforming the analyzed and processed application data into various user-consumable formats. These range from managed .NET assemblies (DLLs) that recreate the structure of the original code to visual representations like control flow graphs or specialized mapping files.

For information about how the data is processed before reaching the output stage, see [Processing Layers](#6).

## Output Format Architecture

The output format system is built on a plugin-based architecture centered around the `Cpp2IlOutputFormat` abstract base class. Each format implements the `DoOutput` method which takes the analyzed `ApplicationAnalysisContext` and generates specific outputs.

### Output Format Class Hierarchy

```mermaid
classDiagram
    class Cpp2IlOutputFormat {
        <<abstract>>
        +string OutputFormatId
        +string OutputFormatName
        +DoOutput(ApplicationAnalysisContext, string)
    }
    
    class AsmResolverDllOutputFormat {
        <<abstract>>
        +BuildAssemblies(ApplicationAnalysisContext)
        #FillMethodBody(MethodDefinition, MethodAnalysisContext)
    }
    
    class AsmResolverDllOutputFormatIlRecovery {
        +string OutputFormatId = "dll_il_recovery"
        #FillMethodBody(MethodDefinition, MethodAnalysisContext)
    }

    class ControlFlowGraphOutputFormat {
        +string OutputFormatId = "cfg"
        +DoOutput(ApplicationAnalysisContext, string)
        +GenerateGraph(ISILControlFlowGraph, MethodAnalysisContext)
    }

    class IsilDumpOutputFormat {
        +string OutputFormatId = "isil"
        +DoOutput(ApplicationAnalysisContext, string)
    }
    
    Cpp2IlOutputFormat <|-- AsmResolverDllOutputFormat
    AsmResolverDllOutputFormat <|-- AsmResolverDllOutputFormatIlRecovery
    AsmResolverDllOutputFormat <|-- AsmResolverDllOutputFormatDefault
    Cpp2IlOutputFormat <|-- ControlFlowGraphOutputFormat
    Cpp2IlOutputFormat <|-- IsilDumpOutputFormat
```

Sources:
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:19-23]()
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:15-18]()
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:14-17]()
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:23-24]()
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs:7-11]()

## Available Output Formats

### Assembly Generation (Managed DLLs)

The primary output format family generates managed .NET assemblies that represent the structure of the original IL2CPP code. It uses the **AsmResolver** library to create these assemblies [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:9-11](). Cpp2IL provides several variants of this format depending on how method bodies should be handled:

*   **`dll_il_recovery`**: Attempts to reconstruct CIL instructions from the analyzed ISIL [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:20-22](). It uses `IlGenerator.GenerateIl` to populate method bodies [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:67-67]().
*   **`dll_default`**: Uses a minimal implementation for method bodies, effectively stubbing them out [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs:9-16]().
*   **`dll_il_recovery` (Error Handling)**: If decompilation fails, it generates IL that throws a `System.Exception` containing the error detail [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:90-97]().

For details, see [Assembly Generation](#7.1).

### Control Flow Graph Output

The Control Flow Graph (CFG) output format (`cfg`) generates visual representations of method execution paths. It analyzes the Instruction Set Independent Language (ISIL) of a method to produce DOT files compatible with Graphviz.

*   **`ControlFlowGraphOutputFormat`**: Orchestrates the generation of graph files for every method in the application [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:15-20]().
*   **`Block`**: Represents a basic block in the graph, containing a sequence of ISIL `Instruction` objects [Cpp2IL.Core/Graphs/Block.cs:8-17]().
*   **`BlockType`**: Categorizes blocks (e.g., `OneWay`, `TwoWay`, `TailCall`, `Return`) based on the final instruction's opcode [Cpp2IL.Core/Graphs/Block.cs:39-61]().

For details, see [Control Flow Graph Output](#7.2).

### ISIL Dump

The `isil` format provides a text-based dump of the intermediate representation for every method. This is primarily used for debugging the analysis pipeline and understanding how machine code was translated.

*   **`IsilDumpOutputFormat`**: Iterates through assemblies and types to print both the raw disassembly and the converted ISIL instructions [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:14-55]().
*   **Method Analysis**: Each method is analyzed via `method.Analyze()` before dumping the `ConvertedIsil` collection [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:57-65]().

## Data Flow: Context to Output

The following diagram illustrates how internal `AnalysisContext` entities are mapped to external output formats and the role of the ISIL conversion.

```mermaid
graph TD
    subgraph "Code Entity Space (Contexts)"
        AAC["ApplicationAnalysisContext"]
        MAC["MethodAnalysisContext"]
    end

    subgraph "Analysis Logic"
        IS["InstructionSet (e.g., WasmInstructionSet)"]
        ISIL["ConvertedIsil (List of Instructions)"]
        CFG["ISILControlFlowGraph"]
    end

    subgraph "Output Formats"
        ILRec["AsmResolverDllOutputFormatIlRecovery"]
        CFGGen["ControlFlowGraphOutputFormat"]
        IsilDump["IsilDumpOutputFormat"]
    end

    subgraph "Final Artifacts"
        DLL[".dll (with recovered IL)"]
        DOT[".dot (GraphViz)"]
        TXT[".txt (ISIL Dump)"]
    end

    AAC --> MAC
    MAC --> IS
    IS --> ISIL
    ISIL --> CFG
    ISIL --> ILRec
    CFG --> CFGGen
    ISIL --> IsilDump

    ILRec --> DLL
    CFGGen --> DOT
    IsilDump --> TXT
```

Sources:
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:62-67]()
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:47-54]()
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:57-68]()
- [Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs:67-78]()

## Summary Table

| Format ID | Name | Use Case |
| :--- | :--- | :--- |
| `dll_il_recovery` | DLL with IL Recovery | Best for decompilation into C# using tools like dnSpy. |
| `dll_default` | Default DLLs | Fast generation of reference assemblies with minimal method bodies. |
| `cfg` | CFG Dump | Visualizing complex branching logic and block structures via DOT files. |
| `isil` | ISIL Dump | Technical debugging of the ISIL translation and instruction mapping. |

Sources:
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:20-23]()
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs:9-11]()
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:17-18]()
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:16-17]()

---

