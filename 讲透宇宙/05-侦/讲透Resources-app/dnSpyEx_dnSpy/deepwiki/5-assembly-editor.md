<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 5 Assembly Editor · fetched 2026-11-16 -->

# Assembly Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.Analyzer/TreeNodes/Commands.cs](Extensions/dnSpy.Analyzer/TreeNodes/Commands.cs)
- [Extensions/dnSpy.AsmEditor/Assembly/AssemblyCommands.cs](Extensions/dnSpy.AsmEditor/Assembly/AssemblyCommands.cs)
- [Extensions/dnSpy.AsmEditor/Commands/RefFinder.cs](Extensions/dnSpy.AsmEditor/Commands/RefFinder.cs)
- [Extensions/dnSpy.AsmEditor/Commands/TypeNodeCreator.cs](Extensions/dnSpy.AsmEditor/Commands/TypeNodeCreator.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs](Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddUpdatedNodesHelper.cs](Extensions/dnSpy.AsmEditor/Compiler/AddUpdatedNodesHelper.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs](Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandBase.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandBase.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs](Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs](Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytes.cs](Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytes.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs](Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ResourceNodeCreator.cs](Extensions/dnSpy.AsmEditor/Compiler/ResourceNodeCreator.cs)
- [Extensions/dnSpy.AsmEditor/Event/EventDefCommands.cs](Extensions/dnSpy.AsmEditor/Event/EventDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/Field/FieldDefCommands.cs](Extensions/dnSpy.AsmEditor/Field/FieldDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/Hex/Commands.cs](Extensions/dnSpy.AsmEditor/Hex/Commands.cs)
- [Extensions/dnSpy.AsmEditor/Hex/HexBoxDocumentTabContent.cs](Extensions/dnSpy.AsmEditor/Hex/HexBoxDocumentTabContent.cs)
- [Extensions/dnSpy.AsmEditor/Method/MethodDefCommands.cs](Extensions/dnSpy.AsmEditor/Method/MethodDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/Module/ModuleCommands.cs](Extensions/dnSpy.AsmEditor/Module/ModuleCommands.cs)
- [Extensions/dnSpy.AsmEditor/Namespace/NamespaceCommands.cs](Extensions/dnSpy.AsmEditor/Namespace/NamespaceCommands.cs)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.Designer.cs](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.Designer.cs)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.resx)
- [Extensions/dnSpy.AsmEditor/Property/PropertyDefCommands.cs](Extensions/dnSpy.AsmEditor/Property/PropertyDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs](Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveHexOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveHexOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml](Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/Types/TypeDefCommands.cs](Extensions/dnSpy.AsmEditor/Types/TypeDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/dnSpy.AsmEditor.csproj](Extensions/dnSpy.AsmEditor/dnSpy.AsmEditor.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Exceptions/ExceptionListSettings.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Exceptions/ExceptionListSettings.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs](dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Menus/IMenuItemContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Menus/IMenuItemContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Settings/ISettingsSection.cs](dnSpy/dnSpy.Contracts.DnSpy/Settings/ISettingsSection.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Utilities/UIUtilities.cs](dnSpy/dnSpy.Contracts.DnSpy/Utilities/UIUtilities.cs)
- [dnSpy/dnSpy/BackgroundImage/RawSettings.cs](dnSpy/dnSpy/BackgroundImage/RawSettings.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocumentList.cs](dnSpy/dnSpy/Documents/Tabs/DocumentList.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocumentListService.cs](dnSpy/dnSpy/Documents/Tabs/DocumentListService.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocumentTabServiceLoader.cs](dnSpy/dnSpy/Documents/Tabs/DocumentTabServiceLoader.cs)
- [dnSpy/dnSpy/Documents/Tabs/DsDocumentInfoSerializer.cs](dnSpy/dnSpy/Documents/Tabs/DsDocumentInfoSerializer.cs)
- [dnSpy/dnSpy/Documents/Tabs/ResourceCommands.cs](dnSpy/dnSpy/Documents/Tabs/ResourceCommands.cs)
- [dnSpy/dnSpy/Settings/SectionAttributes.cs](dnSpy/dnSpy/Settings/SectionAttributes.cs)
- [dnSpy/dnSpy/Settings/SettingsSection.cs](dnSpy/dnSpy/Settings/SettingsSection.cs)

</details>



The Assembly Editor is a core component of dnSpy that enables runtime modification of .NET assemblies. It provides a powerful code editing interface with compilation capabilities that allows users to edit methods, add new classes, modify entire assemblies, and merge the changes back into the original module.

For information about decompiled code display, see the Decompilation System section (#3).

## System Overview

The Assembly Editor system enables several key editing operations:

1. **Edit Method Bodies** - Modify the implementation of existing methods
2. **Edit Entire Classes** - Change class structure, members, and implementations
3. **Add New Classes** - Create entirely new types in existing assemblies
4. **Add Members** - Add new methods, fields, properties to existing types
5. **Edit Assembly Metadata** - Modify assembly and module attributes
6. **Merge Assemblies** - Combine multiple assemblies together

```mermaid
graph TD
    User["User"]
    Editor["Code Editor Interface"]
    Compiler["Language Compiler"]
    Importer["Module Importer"]
    Saver["Module Saver"]
    
    User -->|"Initiates editing"| Editor
    Editor -->|"Decompiles code"| Editor
    Editor -->|"Edits code"| Editor
    Editor -->|"Compiles code"| Compiler
    Compiler -->|"Raw assembly bytes"| Importer
    Importer -->|"Merges changes"| Importer
    Importer -->|"Updates UI"| Editor
    Editor -->|"Saves changes"| Saver
    Saver -->|"Writes to disk"| Saver
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:46-659]()
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:62-787]()
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:56-265]()

## Architecture

The Assembly Editor is structured around several key components that work together to provide a seamless editing experience.

```mermaid
classDiagram
    class EditCodeVM {
        <<abstract>>
        +Documents: ObservableCollection
        +Diagnostics: ObservableCollection
        +CompileCommand
        +StartDecompile()
        +CompileCode()
        #Import(ModuleImporter, CompilationResult)
    }
    
    class EditMethodCodeVM {
        -methodToEdit: MethodDef
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class EditAssemblyVM {
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class EditClassVM {
        -defToEdit: IMemberDef
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class AddClassVM {
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class AddMembersCodeVM {
        -defToEdit: IMemberDef
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class ModuleImporter {
        +Import(bytes, debugFile, options)
        +Import(bytes, debugFile, targetType)
        +Import(bytes, debugFile, method)
        +ImportNewMembers(bytes, debugFile, targetType)
        -InitializeTypesAndMethods()
        -MergeEditedTypes()
    }
    
    class SaveModuleOptionsVM {
        +Module: ModuleDef
        +CreateWriterOptions()
        +UseMixedMode: bool
        +WritePdb: bool
    }
    
    class ModuleSaver {
        +SaveAll()
        -Save(SaveModuleOptionsVM)
    }
    
    EditCodeVM <|-- EditMethodCodeVM
    EditCodeVM <|-- EditAssemblyVM
    EditCodeVM <|-- EditClassVM
    EditCodeVM <|-- AddClassVM
    EditCodeVM <|-- AddMembersCodeVM
    
    EditCodeVM --> ModuleImporter : uses
    SaveModuleOptionsVM --> ModuleSaver : used by
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:47-659]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:27-86]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:25-52]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs:27-74]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs:24-42]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs:26-86]()
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:62-1458]()
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:32-294]()
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:56-265]()

## Code Editing System

The code editing system is centered around the `EditCodeVM` abstract base class and its specialized implementations for different editing scenarios. For details, see [Code Editing](#5.1).

### EditCodeVM Hierarchy

The `EditCodeVM` class serves as the base for all code editing operations, providing common functionality such as:

- Decompiling code for display
- Managing documents and diagnostics
- Handling compilation
- Adding assembly references
- Processing compiler diagnostics

Each specialized implementation handles a different editing scenario:

1. **EditMethodCodeVM** - Edits a single method body [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:27-86]()
2. **EditAssemblyVM** - Edits assembly-level attributes and metadata [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:25-52]()
3. **EditClassVM** - Edits an entire class [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs:27-74]()
4. **AddClassVM** - Creates a new class [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs:24-42]()
5. **AddMembersCodeVM** - Adds members to an existing class or type [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs:26-86]()

```mermaid
graph TD
    EditCodeVM["EditCodeVM (Abstract Base)"]
    EditMethodCodeVM["EditMethodCodeVM"]
    EditAssemblyVM["EditAssemblyVM"]
    EditClassVM["EditClassVM"]
    AddClassVM["AddClassVM"]
    AddMembersCodeVM["AddMembersCodeVM"]
    
    EditCodeVM --> EditMethodCodeVM
    EditCodeVM --> EditAssemblyVM
    EditCodeVM --> EditClassVM
    EditCodeVM --> AddClassVM
    EditCodeVM --> AddMembersCodeVM
    
    subgraph "Common functionality"
        StartDecompile["StartDecompile()"]
        CompileCode["CompileCode()"]
        AddReferences["AddAssemblyReference()"]
        ManageDiagnostics["ManageDiagnostics()"]
    end
    
    EditCodeVM --- StartDecompile
    EditCodeVM --- CompileCode
    EditCodeVM --- AddReferences
    EditCodeVM --- ManageDiagnostics
    
    EditMethodCodeVM --> MethodDecompile["Decompiles specific method"]
    EditAssemblyVM --> AssemblyDecompile["Decompiles assembly attributes"]
    EditClassVM --> ClassDecompile["Decompiles entire class"]
    AddClassVM --> EmptyDocument["Creates empty document"]
    AddMembersCodeVM --> TypeDecompile["Decompiles type for member addition"]
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:47-659]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:27-86]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:25-52]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs:27-74]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs:24-42]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs:26-86]()

### Edit Code Workflow

The general workflow for editing code is:

1. **Decompilation** - The code to be edited is decompiled for display.
2. **User Editing** - The user modifies the code in the editor.
3. **Compilation** - The modified code is compiled.
4. **Importing** - The compiled changes are imported back into the original assembly.
5. **UI Update** - The UI is updated to reflect the changes.

```mermaid
sequenceDiagram
    participant User
    participant EditCodeVM
    participant Decompiler
    participant Compiler
    participant ModuleImporter
    
    User->>EditCodeVM: Select item to edit
    activate EditCodeVM
    EditCodeVM->>Decompiler: Decompile code
    Decompiler-->>EditCodeVM: Decompiled code
    EditCodeVM-->>User: Display code in editor
    deactivate EditCodeVM
    
    User->>EditCodeVM: Edit code
    User->>EditCodeVM: Trigger compilation
    activate EditCodeVM
    EditCodeVM->>Compiler: Compile code
    Compiler-->>EditCodeVM: Compilation result
    
    alt Compilation successful
        EditCodeVM->>ModuleImporter: Import changes
        ModuleImporter-->>EditCodeVM: Updated module
        EditCodeVM-->>User: Show success message
    else Compilation failed
        EditCodeVM-->>User: Display diagnostics
    end
    deactivate EditCodeVM
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:298-351]() - Decompilation
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:386-488]() - Compilation and import
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:358-407]() - Import process

## Module Importer

The `ModuleImporter` class is responsible for merging compiled code changes back into the original module. It supports several import modes. For details, see [Module Importing](#5.2).

1. **Import entire assembly** - Imports all types and resources from a compiled assembly.
2. **Import specific type** - Imports a specific type and its members.
3. **Import new members** - Imports new members to an existing type.
4. **Import method** - Imports a single method.

```mermaid
graph TD
    ModuleImporter["ModuleImporter"]
    
    ImportAssembly["Import(rawModule, debugFile, options)"]
    ImportType["Import(rawModule, debugFile, targetType)"]
    ImportNewMembers["ImportNewMembers(rawModule, debugFile, targetType)"]
    ImportMethod["Import(rawModule, debugFile, targetMethod)"]
    
    ModuleImporter --> ImportAssembly
    ModuleImporter --> ImportType
    ModuleImporter --> ImportNewMembers
    ModuleImporter --> ImportMethod
    
    ImportAssembly --> ProcessGlobalType["Process global type members"]
    ImportAssembly --> ProcessTypes["Process non-nested types"]
    ImportAssembly --> InitializeTypes["Initialize types and methods"]
    ImportAssembly --> ImportModuleAttrs["Import module attributes"]
    ImportAssembly --> ImportAssemblyAttrs["Import assembly attributes"]
    ImportAssembly --> ImportDeclSecurities["Import security declarations"]
    ImportAssembly --> ImportExportedTypes["Import exported types"]
    ImportAssembly --> ImportResources["Import resources"]
    
    ImportType --> FindSourceType["Find source type"]
    ImportType --> MergeEditedTypes["Merge edited types"]
    
    ImportNewMembers --> FindSourceType
    ImportNewMembers --> AddMergedType["Add merged type"]
    
    ImportMethod --> FindSourceMethod["Find source method"]
    ImportMethod --> AddEditedMethod["Add edited method"]
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:362-485]() - Import methods
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:562-649]() - Merge edited types
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:766-872]() - Add edited method

### Module Import Process

The module importer performs several key operations:

1. **Type Merging** - Matches types between the compiled assembly and target assembly.
2. **Member Diffing** - Identifies added, modified, and deleted members.
3. **Method Import** - Updates method bodies and implementation flags.
4. **Resource Import** - Imports resources from the compiled assembly.
5. **Metadata Import** - Updates assembly and module metadata.

The importer handles complex cases like:
- Nested types
- Generic types
- State machine types (for async methods)
- Property accessors
- Event accessors

```mermaid
graph TD
    subgraph "ModuleImporter.Import"
        LoadModule["Load compiled module"]
        ProcessGlobalType["Process global type"]
        ProcessNonNestedTypes["Process non-nested types"]
        InitializeTypesAndMethods["Initialize types and methods"]
        ImportResources["Import resources"]
    end
    
    subgraph "MergeEditedTypes"
        CreateMergedType["Create merged type"]
        DiffFields["Diff fields"]
        DiffMethods["Diff methods"]
        DiffProperties["Diff properties"]
        DiffEvents["Diff events"]
        ProcessNestedTypes["Process nested types"]
    end
    
    LoadModule --> ProcessGlobalType
    ProcessGlobalType --> ProcessNonNestedTypes
    ProcessNonNestedTypes --> InitializeTypesAndMethods
    InitializeTypesAndMethods --> ImportResources
    
    ProcessNonNestedTypes --> CreateMergedType
    CreateMergedType --> DiffFields
    CreateMergedType --> DiffMethods
    CreateMergedType --> DiffProperties
    CreateMergedType --> DiffEvents
    CreateMergedType --> ProcessNestedTypes
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:362-407]() - Import entry point
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:562-649]() - Merge edited types
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:239-270]() - Initialize types and methods

## Module Saving

The module saving system allows users to save modified assemblies to disk with various options. The main components are:

1. **SaveModuleOptionsVM** - View model for module saving options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:32-294]()
2. **ModuleSaver** - Handles the actual saving of modules [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:56-265]()

### Save Options

The `SaveModuleOptionsVM` provides a rich set of options for saving modules:

| Option | Description |
|--------|-------------|
| `ModuleKind` | Type of module (Console, Windows, DLL, NetModule) [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:134-150]() |
| `WritePdb` | Whether to write PDB debugging information [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:56-67]() |
| `UseMixedMode` | Whether to use the mixed-mode writer for native code [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:43-54]() |
| `ShareMethodBodies` | Whether to share method bodies [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:69-80]() |
| `AddCheckSum` | Whether to add PE file checksum [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:82-93]() |
| `PEHeadersOptions` | PE headers options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:153]() |
| `Cor20HeaderOptions` | .NET header options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:154]() |
| `MetadataOptions` | Metadata preservation options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:155]() |

Sources:
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:32-294]()
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml:19-199]()

### Save Process

The module saving process consists of:

1. **Options Creation** - Creating module writer options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:200-215]()
2. **Module Writing** - Writing the module to disk [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:177-190]()
3. **Progress Tracking** - Tracking and reporting save progress [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:141-155]()
4. **Logging** - Logging any errors or warnings [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:192-200]()

```mermaid
sequenceDiagram
    participant User
    participant SaveModuleOptionsVM
    participant ModuleSaver
    participant ModuleWriter
    
    User->>SaveModuleOptionsVM: Configure save options
    User->>ModuleSaver: Initiate save
    activate ModuleSaver
    
    ModuleSaver->>SaveModuleOptionsVM: Get writer options
    SaveModuleOptionsVM-->>ModuleSaver: Writer options
    
    alt Mixed Mode Module
        ModuleSaver->>ModuleWriter: Create NativeModuleWriter
    else Standard Module
        ModuleSaver->>ModuleWriter: Create ModuleWriter
    end
    
    ModuleSaver->>ModuleWriter: Write module to disk
    ModuleWriter-->>ModuleSaver: Progress updates
    ModuleSaver-->>User: Display progress
    
    ModuleWriter-->>ModuleSaver: Completion status
    ModuleSaver-->>User: Display completion/errors
    deactivate ModuleSaver
```

Sources:
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:141-155]() - Save process
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:177-190]() - Module writing
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:199-221]() - Writer options creation

## Assembly Reference Resolution

The `AssemblyReferenceResolver` handles resolving assembly references during the compilation process. It ensures that all referenced assemblies are available to the compiler.

```mermaid
graph TD
    AssemblyReferenceResolver["AssemblyReferenceResolver"]
    
    Resolve["Resolve(IAssembly)"]
    Create["Create(AssemblyDef)"]
    CreateRef["CreateRef(ModuleDef)"]
    
    AssemblyReferenceResolver --> Resolve
    AssemblyReferenceResolver --> Create
    AssemblyReferenceResolver --> CreateRef
    
    Resolve --> GetReference["Get assembly reference"]
    Create --> GetModuleBytes["Get raw module bytes"]
    CreateRef --> PatchModule["Patch module if needed"]
    CreateRef --> CreateMetadataRef["Create compiler metadata reference"]
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs:26-111]()
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs:28-120]()

## User Interface Integration

The Assembly Editor integrates with the dnSpy UI through various commands:

1. **EditAssemblyCommand** - Command for editing assembly metadata [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs:33-127]()
2. **EditMethodCommand** - Command for editing method bodies [Extensions/dnSpy.AsmEditor/Method/MethodDefCommands.cs:33-127]()
3. **AddClassCommand** - Command for adding new classes [Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs:32-126]()
4. **EditClassCommand** - Command for editing existing classes [Extensions/dnSpy.AsmEditor/Types/TypeDefCommands.cs:33-127]()
5. **AddMembersCommand** - Command for adding members to types [Extensions/dnSpy.AsmEditor/Types/TypeDefCommands.cs:129-223]()
6. **MergeWithAssemblyCommand** - Command for merging assemblies [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs:37-215]()

```mermaid
graph TD
    subgraph "User Interface Commands"
        EditAssemblyCommand["EditAssemblyCommand"]
        EditMethodCommand["EditMethodCommand"]
        AddClassCommand["AddClassCommand"]
        EditClassCommand["EditClassCommand"]
        AddMembersCommand["AddMembersCommand"]
        MergeWithAssemblyCommand["MergeWithAssemblyCommand"]
    end
    
    subgraph "Context Menus"
        DocumentsMenu["Documents Context Menu"]
        CodeMenu["Code Context Menu"]
        EditMenu["Edit Menu"]
    end
    
    subgraph "View Models"
        EditCodeVMCreator["EditCodeVMCreator"]
        EditAssemblyVM["EditAssemblyVM"]
        EditMethodCodeVM["EditMethodCodeVM"]
        AddClassVM["AddClassVM"]
        EditClassVM["EditClassVM"]
        AddMembersCodeVM["AddMembersCodeVM"]
    end
    
    DocumentsMenu --> EditAssemblyCommand
    DocumentsMenu --> EditMethodCommand
    DocumentsMenu --> AddClassCommand
    DocumentsMenu --> EditClassCommand
    DocumentsMenu --> AddMembersCommand
    DocumentsMenu --> MergeWithAssemblyCommand
    
    CodeMenu --> EditAssemblyCommand
    CodeMenu --> EditMethodCommand
    CodeMenu --> AddClassCommand
    CodeMenu --> EditClassCommand
    CodeMenu --> AddMembersCommand
    CodeMenu --> MergeWithAssemblyCommand
    
    EditMenu --> EditAssemblyCommand
    EditMenu --> EditMethodCommand
    EditMenu --> AddClassCommand
    EditMenu --> EditClassCommand
    EditMenu --> AddMembersCommand
    EditMenu --> MergeWithAssemblyCommand
    
    EditAssemblyCommand --> EditCodeVMCreator
    EditMethodCommand --> EditCodeVMCreator
    AddClassCommand --> EditCodeVMCreator
    EditClassCommand --> EditCodeVMCreator
    AddMembersCommand --> EditCodeVMCreator
    
    EditCodeVMCreator --> EditAssemblyVM
    EditCodeVMCreator --> EditMethodCodeVM
    EditCodeVMCreator --> AddClassVM
    EditCodeVMCreator --> EditClassVM
    EditCodeVMCreator --> AddMembersCodeVM
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs:33-127]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs:32-126]()
- [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs:37-215]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs:35-211]()

## Summary

The Assembly Editor is a sophisticated system that allows users to modify .NET assemblies by:

1. Decompiling existing code
2. Editing the decompiled code
3. Recompiling the modified code
4. Merging the changes back into the original assembly
5. Saving the modified assembly to disk

It supports a wide range of editing operations, from modifying individual methods to adding entire classes or merging assemblies together. The system handles complex operations like maintaining type hierarchies, resolving references, and preserving metadata while providing a seamless editing experience.

---

