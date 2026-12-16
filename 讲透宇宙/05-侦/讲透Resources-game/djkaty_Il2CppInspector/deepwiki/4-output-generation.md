<!-- source: DeepWiki mcp.deepwiki.com · repo djkaty/Il2CppInspector · page 4 Output Generation · fetched 2026-11-16 -->

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Il2CppInspector.CLI/Program.cs](Il2CppInspector.CLI/Program.cs)
- [Il2CppInspector.CLI/Utils.cs](Il2CppInspector.CLI/Utils.cs)
- [Il2CppInspector.Common/Outputs/AssemblyShims.cs](Il2CppInspector.Common/Outputs/AssemblyShims.cs)
- [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs](Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs)
- [Il2CppInspector.Common/Outputs/CppScaffolding.cs](Il2CppInspector.Common/Outputs/CppScaffolding.cs)
- [Il2CppInspector.Common/Properties/Resources.Designer.cs](Il2CppInspector.Common/Properties/Resources.Designer.cs)
- [Il2CppInspector.Common/Properties/Resources.resx](Il2CppInspector.Common/Properties/Resources.resx)
- [Il2CppInspector.GUI/App.xaml.cs](Il2CppInspector.GUI/App.xaml.cs)
- [Il2CppInspector.GUI/MainWindow.xaml](Il2CppInspector.GUI/MainWindow.xaml)
- [Il2CppInspector.GUI/MainWindow.xaml.cs](Il2CppInspector.GUI/MainWindow.xaml.cs)
- [Il2CppTests/TestRunner.cs](Il2CppTests/TestRunner.cs)
- [Il2CppTests/TestRunnerConfig.cs](Il2CppTests/TestRunnerConfig.cs)
- [Il2CppTests/update-expected-results.ps1](Il2CppTests/update-expected-results.ps1)
- [README.md](README.md)

</details>



## Purpose and Scope

The Output Generation system in Il2CppInspector transforms analyzed IL2CPP applications into multiple output formats that help reverse engineers and developers understand and work with IL2CPP applications. This system converts the internal application model into five main output formats:

1. C# code stubs - representing the original C# types, methods, and fields
2. .NET assembly shims (DLLs) - for use in decompilers and asset loading tools
3. C++ scaffolding - for disassembler annotations and DLL injection
4. Python scripts - for IDA Pro and Ghidra disassemblers
5. JSON metadata - for custom tools and analysis scripts

For information about how the application models that feed into the output generators are constructed, see [Type System](#3).

Sources: [README.md:17-39](), [Il2CppInspector.CLI/Program.cs:385-389]()

## Output Generator Architecture

The Output Generation system consists of several generator classes, each responsible for a specific output format:

```mermaid
graph TD
    subgraph "Application Models"
        TypeMod["TypeModel"]
        AppMod["AppModel"]
    end
    
    subgraph "Output Generators"
        CSGen["CSharpCodeStubs"]
        DLLGen["AssemblyShims"]
        CPPGen["CppScaffolding"]
        PyGen["PythonScript"]
        JSONGen["JSONMetadata"]
    end
    
    subgraph "Output Files"
        CS["C# Source Files"]
        DLL[".NET Assembly DLLs"]
        CPP["C++ Project Files"]
        PY["Python Scripts"]
        JSON["JSON Metadata File"]
    end
    
    TypeMod --> CSGen
    TypeMod --> DLLGen
    AppMod --> CPPGen
    AppMod --> PyGen
    AppMod --> JSONGen
    
    CSGen --> CS
    DLLGen --> DLL
    CPPGen --> CPP
    PyGen --> PY
    JSONGen --> JSON
```

Sources: [Il2CppTests/TestRunner.cs:111-191](), [Il2CppInspector.CLI/Program.cs:385-447]()

The following table summarizes the output generators and their corresponding class implementations:

| Output Type | Generator Class | Input Model | Primary Output |
|-------------|----------------|-------------|----------------|
| C# Stubs | `CSharpCodeStubs` | `TypeModel` | `.cs` files |
| .NET DLLs | `AssemblyShims` | `TypeModel` | `.dll` assemblies |
| C++ Scaffolding | `CppScaffolding` | `AppModel` | `.h` and `.cpp` files |
| Python Scripts | `PythonScript` | `AppModel` | `.py` scripts |
| JSON Metadata | `JSONMetadata` | `AppModel` | `.json` file |

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:18-22](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:59-63](), [Il2CppInspector.Common/Outputs/CppScaffolding.cs:18-26]()

## Output Generation Process

The following diagram shows the relationship between the output generators, their primary methods, and the files they produce:

```mermaid
graph TD
    subgraph "Output Generator Classes"
        CSGen["CSharpCodeStubs"]
        DLLGen["AssemblyShims"]
        CPPGen["CppScaffolding"]
        PyGen["PythonScript"]
        JSONGen["JSONMetadata"]
    end
    
    subgraph "Key Methods"
        CSMethods["WriteSingleFile\nWriteFilesByNamespace\nWriteFilesByAssembly\nWriteFilesByClass\nWriteFilesByClassTree\nWriteSolution"]
        DLLMethods["Write"]
        CPPMethods["Write\nWriteTypes"]
        PyMethods["WriteScriptToFile"]
        JSONMethods["Write"]
    end
    
    subgraph "Generated Files"
        CSFiles["types.cs\nnamespace.cs files\nassembly.cs files\nclass.cs files\nIl2CppProject.sln"]
        DLLFiles["Il2CppInspector.dll\nassembly.dll files"]
        CPPFiles["il2cpp-types.h\nil2cpp-functions.h\nil2cpp-types-ptr.h\nil2cpp-api-functions.h\nil2cpp-api-functions-ptr.h\nIL2CppDLL.sln"]
        PyFiles["il2cpp.py"]
        JSONFiles["metadata.json"]
    end
    
    CSGen --> CSMethods
    DLLGen --> DLLMethods
    CPPGen --> CPPMethods
    PyGen --> PyMethods
    JSONGen --> JSONMethods
    
    CSMethods --> CSFiles
    DLLMethods --> DLLFiles
    CPPMethods --> CPPFiles
    PyMethods --> PyFiles
    JSONMethods --> JSONFiles
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:55-181](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:497-551](), [Il2CppInspector.Common/Outputs/CppScaffolding.cs:95-250]()

## C# Code Stubs Generator

The `CSharpCodeStubs` class generates C# code that represents the IL2CPP application's types, methods, properties, and other members. These stubs help developers understand the structure of the original C# code.

### Features

- Multiple output layouts:
  - **Single file**: All types in a single C# file
  - **File per namespace**: One file per namespace in folders
  - **File per assembly**: One file per assembly
  - **File per class**: One file per class in namespace folders
  - **Tree layout**: One file per class in assembly and namespace folders
- Namespace exclusion filtering
- Code compilation improvement options
- Metadata suppression option
- Visual Studio solution generation

### Methods

The main methods in `CSharpCodeStubs` are:

```
WriteSingleFile(string outFile)
WriteSingleFile<TKey>(string outFile, Func<TypeInfo, TKey> orderBy)
WriteFilesByNamespace<TKey>(string outPath, Func<TypeInfo, TKey> orderBy, bool flattenHierarchy)
WriteFilesByAssembly<TKey>(string outPath, Func<TypeInfo, TKey> orderBy, bool separateAttributes)
WriteFilesByClass(string outPath, bool flattenHierarchy)
WriteFilesByClassTree(string outPath, bool separateAttributes)
WriteSolution(string outPath, string unityPath, string unityAssembliesPath)
```

### Usage Example

```csharp
var csharp = new CSharpCodeStubs(model) {
    ExcludedNamespaces = Constants.DefaultExcludedNamespaces,
    SuppressMetadata = false,
    MustCompile = true
};

// Generate a single file
csharp.WriteSingleFile("types.cs");

// Or create a Visual Studio solution
csharp.WriteSolution("output", unityPath, unityAssembliesPath);
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:55-181](), [Il2CppTests/TestRunner.cs:140-150](), [Il2CppInspector.GUI/MainWindow.xaml.cs:442-526]()

## .NET Assembly Shims Generator

The `AssemblyShims` class creates .NET assembly DLL files that mimic the structure of the original IL2CPP application. These can be loaded into tools like ILSpy, dnSpy, or used with Unity asset loading utilities like AssetStudio.

### Features

- Creates one DLL per IL2CPP assembly
- Applies custom attributes with metadata (addresses, offsets, etc.)
- Preserves type hierarchy and relationships
- Recreates method signatures and parameters
- Includes token information from the original assemblies

### Methods

The primary method in `AssemblyShims` is:

```
Write(string outputPath, EventHandler<string> statusCallback = null)
```

### Implementation Details

The `AssemblyShims` class uses the dnlib library to:
1. Create a base assembly with custom attribute definitions
2. Create assemblies for each IL2CPP assembly
3. Add types, methods, properties, and other members
4. Add custom attributes that store IL2CPP metadata
5. Write the assemblies to disk

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:88-496](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:497-551]()

## C++ Scaffolding Generator

The `CppScaffolding` class generates C++ header and source files that provide a scaffolding for working with the IL2CPP binary. This output is particularly useful for DLL injection projects or for analyzing the application with debuggers like x64dbg.

### Generated Files

The generator produces several files:

- **il2cpp-types.h**: Type definitions for IL2CPP internal types and application types
- **il2cpp-functions.h**: Function pointer signatures for all methods
- **il2cpp-types-ptr.h**: Addresses of all type information classes
- **il2cpp-api-functions.h**: Signatures for IL2CPP API functions
- **il2cpp-api-functions-ptr.h**: Addresses of IL2CPP API functions
- **Additional framework files** for DLL injection projects
- **Visual Studio project files** for easy compilation

### Methods

The primary methods in `CppScaffolding` are:

```
Write(string projectPath)
WriteTypes(string typeHeaderFile)
```

### Usage Example

```csharp
var cpp = new CppScaffolding(appModel);

// Generate C++ scaffolding with all files
cpp.Write("output");

// Or just the type definitions
cpp.WriteTypes("output/il2cpp-types.h");
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:28-94](), [Il2CppInspector.Common/Outputs/CppScaffolding.cs:95-250]()

## Python Script Generator

The `PythonScript` class creates Python scripts for disassemblers like IDA Pro and Ghidra. These scripts annotate the IL2CPP binary with type and function information, making reverse engineering significantly easier.

### Features

- Support for both IDA Pro and Ghidra
- Adds type definitions to the disassembler database
- Creates function definitions with proper signatures
- Adds comments for methods showing their .NET signatures
- Names string literals, metadata references, and API functions

### Usage Example

```csharp
var python = new PythonScript(appModel);

// Generate a Python script for IDA Pro
python.WriteScriptToFile("output.py", "IDA", "il2cpp-types.h", "metadata.json");

// Or for Ghidra
python.WriteScriptToFile("output.py", "Ghidra", "il2cpp-types.h", "metadata.json");
```

Sources: [Il2CppTests/TestRunner.cs:183-190](), [Il2CppInspector.GUI/MainWindow.xaml.cs:530-554]()

## JSON Metadata Generator

The `JSONMetadata` class creates a JSON file containing detailed metadata about the IL2CPP application. This metadata can be used by other tools or custom scripts for further analysis.

### Content Structure

The JSON output includes:

- **addressMap**: Contains addresses of methods, type information, string literals, etc.
  - **methodDefinitions**: Contains addresses and signatures of all methods
  - **typeInfoPointers**: Contains addresses for class definitions
  - **methodInfoPointers**: Contains addresses for method info structures
  - **stringLiterals**: Contains addresses and content of string literals
  - **functionAddresses**: Contains addresses of all identified functions
  - **apis**: Contains addresses and signatures of IL2CPP API functions

### Usage Example

```csharp
var json = new JSONMetadata(appModel);

// Generate JSON metadata
json.Write("metadata.json");
```

Sources: [Il2CppTests/TestRunner.cs:165-173](), [README.md:520-567]()

## Integration with User Interfaces

The output generators are used by both the Command Line Interface (CLI) and Graphical User Interface (GUI) applications.

### CLI Integration

In the CLI, the user specifies which outputs to generate using command-line arguments:

```
--cs-out <path>     Output path for C# code stubs
--dll-out <path>    Output path for .NET assembly shims
--cpp-out <path>    Output path for C++ scaffolding
--py-out <path>     Output path for Python scripts
--json-out <path>   Output path for JSON metadata
```

The CLI creates appropriate output generators and calls their methods based on the provided arguments.

```mermaid
graph TD
    subgraph "CLI Application Flow"
        ParseArgs["Parse Arguments"]
        LoadFiles["Load IL2CPP Files"]
        CreateModels["Create Models"]
        GenerateOutputs["Generate Outputs"]
    end
    
    subgraph "Output Generation"
        CheckCS["C# Stubs Requested?"]
        CheckDLL["DLL Shims Requested?"]
        CheckCPP["C++ Scaffolding Requested?"]
        CheckPY["Python Script Requested?"]
        CheckJSON["JSON Metadata Requested?"]
        
        GenCS["Generate C# Stubs"]
        GenDLL["Generate DLL Shims"]
        GenCPP["Generate C++ Scaffolding"]
        GenPY["Generate Python Script"]
        GenJSON["Generate JSON Metadata"]
    end
    
    ParseArgs --> LoadFiles
    LoadFiles --> CreateModels
    CreateModels --> GenerateOutputs
    
    GenerateOutputs --> CheckCS
    GenerateOutputs --> CheckDLL
    GenerateOutputs --> CheckCPP
    GenerateOutputs --> CheckPY
    GenerateOutputs --> CheckJSON
    
    CheckCS -- Yes --> GenCS
    CheckDLL -- Yes --> GenDLL
    CheckCPP -- Yes --> GenCPP
    CheckPY -- Yes --> GenPY
    CheckJSON -- Yes --> GenJSON
```

Sources: [Il2CppInspector.CLI/Program.cs:49-63](), [Il2CppInspector.CLI/Program.cs:385-447]()

### GUI Integration

In the GUI application, the user selects the desired output format using radio buttons and configures options through checkboxes and other controls. When the "Export" button is clicked, the application creates the appropriate output generator and calls its methods.

Sources: [Il2CppInspector.GUI/MainWindow.xaml:228-271](), [Il2CppInspector.GUI/MainWindow.xaml.cs:427-608]()

## Conclusion

The Output Generation system is a central component of Il2CppInspector, providing multiple ways to explore and understand IL2CPP applications. Each output format serves a different purpose in the reverse engineering workflow:

- **C# Code Stubs**: Provide a readable representation of the original C# code
- **DLL Assembly Shims**: Enable use of .NET decompilers and asset loading tools
- **C++ Scaffolding**: Support DLL injection and debugging
- **Python Scripts**: Enhance disassembly with type and function information
- **JSON Metadata**: Support custom analysis tools

Together, these outputs form a comprehensive toolkit for reverse engineers working with IL2CPP applications.

Sources: [README.md:17-39](), [Il2CppInspector.CLI/Program.cs:385-447]()

---

