<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Il2CppDumper · page 5 Output Generation · fetched 2026-11-16 -->

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Il2Cpp/Il2Cpp.cs](Il2CppDumper/Il2Cpp/Il2Cpp.cs)
- [Il2CppDumper/Outputs/HeaderConstants.cs](Il2CppDumper/Outputs/HeaderConstants.cs)
- [Il2CppDumper/Outputs/Il2CppDecompiler.cs](Il2CppDumper/Outputs/Il2CppDecompiler.cs)
- [Il2CppDumper/Outputs/StructGenerator.cs](Il2CppDumper/Outputs/StructGenerator.cs)
- [Il2CppDumper/Outputs/StructInfo.cs](Il2CppDumper/Outputs/StructInfo.cs)
- [Il2CppDumper/Utils/DummyAssemblyGenerator.cs](Il2CppDumper/Utils/DummyAssemblyGenerator.cs)

</details>



This page documents the output generation system of Il2CppDumper, which is responsible for converting the extracted IL2CPP metadata and binary information into various useful formats for further analysis and reverse engineering. The output generators take the processed IL2CPP data and transform it into C/C++ headers, script files for disassemblers, dummy .NET assemblies, and decompiled C# code.

For information about how IL2CPP data is extracted and processed before output generation, see [Metadata Processing](#4).

## Output Types Overview

Il2CppDumper can generate several types of output files to help with IL2CPP application analysis:

| Output Type | File | Purpose |
| ----------- | ---- | ------- |
| C/C++ Structure Definitions | il2cpp.h | Provides C/C++ structure definitions matching IL2CPP's internal data structures for use in disassemblers |
| Disassembler Scripts | script.json | Contains information about methods, metadata, and strings for integration with disassemblers like IDA Pro, Ghidra, and Binary Ninja |
| String Literals | stringliteral.json | Contains extracted string literals and their addresses |
| Dummy .NET Assemblies | DummyDLL directory | Reconstructed .NET assemblies that can be loaded in tools like dnSpy or dotPeek |
| Decompiled C# Code | dump.cs | Decompiled C# code representation of the original application |

```mermaid
graph TD
    subgraph "Input Data"
        A["Il2CppExecutor"] --> B["Metadata"]
        A --> C["Il2Cpp Binary"]
    end
    
    subgraph "Output Generators"
        D["StructGenerator"]
        E["DummyAssemblyGenerator"]
        F["Il2CppDecompiler"]
    end
    
    subgraph "Output Files"
        G["il2cpp.h"]
        H["script.json"]
        I["stringliteral.json"]
        J["DummyDLL/*.dll"]
        K["dump.cs"]
    end
    
    A --> D
    A --> E
    A --> F
    
    D --> G
    D --> H
    D --> I
    E --> J
    F --> K
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:35-40](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:27-33](), [Il2CppDumper/Outputs/Il2CppDecompiler.cs:17-22]()

## Structure Generation (il2cpp.h)

The Structure Generator creates a C/C++ header file (`il2cpp.h`) that defines the structures used by IL2CPP runtime. This is particularly useful for static analysis in disassemblers, as it allows proper type reconstruction and improves readability of the disassembled code.

### Process Overview

The StructGenerator follows these steps to create the il2cpp.h output:

1. Create unique names for IL2CPP types
2. Process generic class information
3. Build struct definitions for each type
4. Add field definitions to structs
5. Add method and vtable information
6. Add array class structures
7. Generate version-specific IL2CPP headers
8. Write the combined header file

```mermaid
flowchart TD
    A["Initialize StructGenerator"] --> B["Create Struct Names Dictionary"]
    B --> C["Process Generic Classes"]
    C --> D["Add Structs for Type Definitions"]
    D --> E["Add Generic Class Structs"]
    E --> F["Create il2cpp.h Header"]
    F --> G["Add Version-Specific Headers"]
    G --> H["Add Type Structs"]
    H --> I["Add Array Class Structs"]
    I --> J["Add Method Info Structs"]
    J --> K["Write Final il2cpp.h"]
    
    style A stroke-width:2px
    style F stroke-width:2px
    style K stroke-width:2px
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:42-432](), [Il2CppDumper/Outputs/HeaderConstants.cs:5-44]()

### Header Contents

The `il2cpp.h` file contains:
- Common header definitions (e.g., `Il2CppObject`, `Il2CppClass`, `MethodInfo`)
- IL2CPP version-specific structures (compatibility for different Unity versions)
- Generated structures for all IL2CPP types
- Array class definitions
- Method information structures

The header generation is affected by the detected IL2CPP version, with different headers being selected based on the version number. The version-appropriate header is included from the predefined constants in the HeaderConstants class.

Sources: [Il2CppDumper/Outputs/HeaderConstants.cs:5-681](), [Il2CppDumper/Outputs/StructGenerator.cs:394-431]()

## Script Generation (script.json and stringliteral.json)

The StructGenerator also produces script files for disassemblers, primarily:
- `script.json`: Contains information about methods, metadata, and strings
- `stringliteral.json`: A separate file containing string literals and their addresses

### script.json Contents

The script.json file includes:
- **ScriptMethod**: Method signatures and addresses 
- **ScriptMetadata**: Information about types, fields, and metadata
- **ScriptString**: String literals and their addresses
- **ScriptMetadataMethod**: Method information with linkage to implementations
- **Addresses**: Array of function addresses for analysis

```mermaid
graph TD
    subgraph "script.json"
        A["ScriptMethod[]"] 
        B["ScriptMetadata[]"]
        C["ScriptString[]"]
        D["ScriptMetadataMethod[]"]
        E["Addresses[]"]
    end
    
    F["Disassembler Scripts"] --> G["IDA Pro Script"]
    F --> H["Ghidra Script"]
    F --> I["Binary Ninja Script"]
    
    subgraph "Processing Steps"
        J["Process Methods"] --> A
        K["Process Metadata Usage"] --> B
        K --> C
        K --> D
        L["Process Function Addresses"] --> E
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:74-139](), [Il2CppDumper/Outputs/StructGenerator.cs:230-264](), [Il2CppDumper/Outputs/StructGenerator.cs:266-368]()

### Metadata Usage Processing

The script generator processes metadata usage information to help disassemblers identify and properly display:
- Type information
- IL2CPP type definitions
- Method definitions
- Field information
- String literals
- Method references

This information is critical for tools like IDA Pro, Ghidra, and Binary Ninja to properly annotate the disassembled code with type and method information.

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:266-341](), [Il2CppDumper/Outputs/StructGenerator.cs:434-519]()

## Dummy Assembly Generation

The DummyAssemblyGenerator creates .NET assemblies that represent the original .NET types from IL2CPP. These assemblies can be loaded in standard .NET tools like dnSpy or dotPeek, allowing for better inspection of the code structure.

### Generation Process

1. Create assemblies based on IL2CPP image definitions
2. Process type definitions to create corresponding .NET types
3. Add nested types and establish type relationships
4. Process generic parameters
5. Handle parent types and interfaces
6. Add fields, methods, properties, and events
7. Apply custom attributes when available
8. Generate dummy method bodies

```mermaid
flowchart TD
    A["Initialize DummyAssemblyGenerator"] --> B["Create Assemblies"]
    B --> C["Create Types"]
    C --> D["Add Nested Types"]
    D --> E["Process Generic Parameters"]
    E --> F["Set Base Types & Interfaces"]
    F --> G["Add Fields"]
    G --> H["Add Methods"]
    H --> I["Add Properties"]
    I --> J["Add Events"]
    J --> K["Add Custom Attributes"]
    K --> L["Generate Method Bodies"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style L stroke-width:2px
```

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:27-448]()

### Assembly Structure

The generated assemblies maintain the original structure:
- Namespace hierarchy
- Type relationships
- Generic parameters
- Method signatures
- Field definitions
- Custom attributes (when available)

The assemblies include special attributes to annotate IL2CPP-specific information:
- AddressAttribute: Contains the method's address in the binary
- FieldOffsetAttribute: Contains field offset information
- TokenAttribute: Contains the metadata token
- MetadataOffsetAttribute: Used for default values

Sources: [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:32-40](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:123-216]()

## C# Decompilation (dump.cs)

The Il2CppDecompiler produces a `dump.cs` file containing a decompiled representation of the original C# code. Unlike the DummyAssemblyGenerator, this doesn't produce executable assemblies but rather human-readable C# code.

### Decompilation Process

1. Process all image definitions from IL2CPP metadata
2. For each type, extract:
   - Namespace and type name
   - Type attributes and modifiers
   - Parent class and interfaces
3. Decompile fields with:
   - Access modifiers
   - Field type and name
   - Default values when available
4. Decompile properties with:
   - Access modifiers
   - Property type and name
   - Getter/setter information
5. Decompile methods with:
   - Access modifiers
   - Method signatures
   - Parameter information
   - Generic instantiations

```mermaid
flowchart TD
    A["Initialize Il2CppDecompiler"] --> B["Open Output File"]
    B --> C["Process Images"]
    C --> D["Process Type Definitions"]
    D --> E["Decompile Type Structure"]
    E --> F["Decompile Fields"]
    F --> G["Decompile Properties"]
    G --> H["Decompile Methods"]
    H --> I["Add Generic Method Info"]
    I --> J["Write Output"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style J stroke-width:2px
```

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:25-397]()

### Output Features

The dump.cs file includes:
- Full namespace and type hierarchy
- Access modifiers and type attributes
- Field and property definitions with types
- Method signatures with parameters
- Generic method instantiations
- Method address information (RVA, offset, VA)
- Custom attribute information

The output is enhanced with additional technical information useful for reverse engineering:
- Method addresses (when available)
- Virtual method slot information
- Generic instantiation details
- Metadata offsets for default values

Sources: [Il2CppDumper/Outputs/Il2CppDecompiler.cs:251-268](), [Il2CppDumper/Outputs/Il2CppDecompiler.cs:358-382]()

## Output Generation Flow

The complete output generation process integrates all generators to produce a comprehensive set of files for analysis:

```mermaid
graph TD
    subgraph "Core Components"
        A["Il2CppExecutor"] --> B["Metadata"]
        A --> C["Il2Cpp Binary"]
    end
    
    subgraph "Output Generators"
        D["StructGenerator"]
        E["DummyAssemblyGenerator"]
        F["Il2CppDecompiler"]
    end
    
    subgraph "Binary Analysis"
        G["Method Pointers"]
        H["Type Definitions"]
        I["Field Definitions"]
        J["Property Definitions"]
        K["Method Definitions"]
        L["String Literals"]
    end
    
    subgraph "Output Files"
        M["il2cpp.h"]
        N["script.json"]
        O["stringliteral.json"]
        P["DummyDLL/*.dll"]
        Q["dump.cs"]
    end
    
    A --> D
    A --> E
    A --> F
    
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    C --> L
    
    G --> D
    G --> E
    G --> F
    H --> D
    H --> E
    H --> F
    I --> D
    I --> E
    I --> F
    J --> E
    J --> F
    K --> D
    K --> E
    K --> F
    L --> D
    L --> F
    
    D --> M
    D --> N
    D --> O
    E --> P
    F --> Q
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:42-43](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:27-33](), [Il2CppDumper/Outputs/Il2CppDecompiler.cs:25-27]()

## Version Compatibility

Il2CppDumper's output generation system adapts to different IL2CPP versions, which vary significantly in their internal structure. The tool supports:

| IL2CPP Version Range | Supported Features |
| -------------------- | ------------------ |
| v16 - v21            | Basic structure generation, limited metadata support |
| v22 - v24.1          | Full struct generation, with version-specific headers |
| v24.2 - v24.5        | Enhanced code module support |
| v27 - v27.2          | Updated method and type handling |
| v29 - v31            | Latest metadata format support |

The version detection and adaptation are handled automatically, with version-specific code paths throughout the output generators.

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:394-427](), [Il2CppDumper/Il2Cpp/Il2Cpp.cs:45-68](), [Il2CppDumper/Il2Cpp/Il2Cpp.cs:120-158]()

## Integration with Disassemblers

The output files, especially `il2cpp.h` and `script.json`, are designed to integrate with popular disassemblers to enhance the reverse engineering experience:

| Disassembler | Script | Integration Method |
| ------------ | ------ | ------------------ |
| IDA Pro | ida.py | Loads functions, structures, and strings |
| Ghidra | ghidra.py | Creates function signatures and data types |
| Binary Ninja | binaryninja.py | Maps types and functions |

The integration scripts use the generated files to:
1. Define types and structures in the disassembler
2. Annotate function addresses with proper names and signatures
3. Apply type information to function parameters and return values
4. Mark string references
5. Identify and label class methods

This integration significantly improves the readability and navigability of the disassembled code.

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:376-378](), [Il2CppDumper/Outputs/StructGenerator.cs:134-138]()

## Performance Considerations

The output generation process can be memory-intensive for large applications:

1. The StructGenerator builds in-memory representations of all types before writing them out
2. The DummyAssemblyGenerator creates complete .NET assemblies in memory
3. The Il2CppDecompiler accumulates the entire decompiled code before writing

For very large applications, this can lead to high memory usage. The tool attempts to optimize memory usage by:

- Storing type names in dictionaries to avoid redundant string operations
- Using string builders for efficient string concatenation
- Employing caching mechanisms for repeated information

Sources: [Il2CppDumper/Outputs/StructGenerator.cs:17-28](), [Il2CppDumper/Utils/DummyAssemblyGenerator.cs:13-25]()

---

