<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 5 Assembly Handling · fetched 2026-11-16 -->

# Assembly Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/Metadata/WebCilFileTests.cs](ICSharpCode.Decompiler.Tests/Metadata/WebCilFileTests.cs)
- [ICSharpCode.Decompiler.Tests/SingleFileBundleTests.cs](ICSharpCode.Decompiler.Tests/SingleFileBundleTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1145.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1145.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1145.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1145.il)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/PropertiesAndEvents.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/PropertiesAndEvents.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/IAnnotatable.cs](ICSharpCode.Decompiler/CSharp/Syntax/IAnnotatable.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/Backreference.cs](ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/Backreference.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/Choice.cs](ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/Choice.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/NamedNode.cs](ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/NamedNode.cs)
- [ICSharpCode.Decompiler/Metadata/MetadataFile.cs](ICSharpCode.Decompiler/Metadata/MetadataFile.cs)
- [ICSharpCode.Decompiler/Metadata/PEFile.cs](ICSharpCode.Decompiler/Metadata/PEFile.cs)
- [ICSharpCode.Decompiler/Metadata/PropertyAndEventBackingFieldLookup.cs](ICSharpCode.Decompiler/Metadata/PropertyAndEventBackingFieldLookup.cs)
- [ICSharpCode.Decompiler/Metadata/Resource.cs](ICSharpCode.Decompiler/Metadata/Resource.cs)
- [ICSharpCode.Decompiler/Metadata/WebCilFile.cs](ICSharpCode.Decompiler/Metadata/WebCilFile.cs)
- [ICSharpCode.Decompiler/Properties/AssemblyInfo.cs](ICSharpCode.Decompiler/Properties/AssemblyInfo.cs)
- [ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs](ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs)
- [ICSharpCode.Decompiler/SingleFileBundle.cs](ICSharpCode.Decompiler/SingleFileBundle.cs)
- [ICSharpCode.Decompiler/Util/CollectionExtensions.cs](ICSharpCode.Decompiler/Util/CollectionExtensions.cs)
- [ICSharpCode.Decompiler/Util/EmptyList.cs](ICSharpCode.Decompiler/Util/EmptyList.cs)
- [ICSharpCode.Decompiler/Util/KeyComparer.cs](ICSharpCode.Decompiler/Util/KeyComparer.cs)
- [ICSharpCode.Decompiler/Util/LongSet.cs](ICSharpCode.Decompiler/Util/LongSet.cs)
- [ICSharpCode.Decompiler/Util/MultiDictionary.cs](ICSharpCode.Decompiler/Util/MultiDictionary.cs)
- [ICSharpCode.Decompiler/Util/UnionFind.cs](ICSharpCode.Decompiler/Util/UnionFind.cs)
- [ICSharpCode.ILSpyX/AssemblyListSnapshot.cs](ICSharpCode.ILSpyX/AssemblyListSnapshot.cs)
- [ICSharpCode.ILSpyX/FileLoaders/FileLoaderRegistry.cs](ICSharpCode.ILSpyX/FileLoaders/FileLoaderRegistry.cs)
- [ICSharpCode.ILSpyX/FileLoaders/PEFileLoader.cs](ICSharpCode.ILSpyX/FileLoaders/PEFileLoader.cs)
- [ICSharpCode.ILSpyX/LoadedAssembly.cs](ICSharpCode.ILSpyX/LoadedAssembly.cs)
- [ICSharpCode.ILSpyX/LoadedPackage.cs](ICSharpCode.ILSpyX/LoadedPackage.cs)
- [ILSpy.Tests/LoadedPackageBundleTests.cs](ILSpy.Tests/LoadedPackageBundleTests.cs)
- [ILSpy/Properties/AssemblyInfo.cs](ILSpy/Properties/AssemblyInfo.cs)
- [ILSpy/TreeNodes/PackageFolderTreeNode.cs](ILSpy/TreeNodes/PackageFolderTreeNode.cs)

</details>



## Purpose and Scope

This document provides a high-level overview of how ILSpy loads, resolves, and analyzes .NET assemblies and other module formats. The assembly handling subsystem bridges file system I/O, package decompression (such as ZIP archives and single-file bundles), and metadata parsing, establishing the foundation for type system construction and decompilation.

For detailed technical explanations, refer to the child pages:
- [Assembly Resolution](#5.1)
- [Metadata and Type System](#5.2)

Sources: [ICSharpCode.ILSpyX/LoadedAssembly.cs:40-57](), [ICSharpCode.Decompiler/Metadata/MetadataFile.cs:35-50]()

## Architecture Overview

The assembly handling architecture manages files from initial discovery through stream extraction, PE header reading, and resolution via `UniversalAssemblyResolver` and `DotNetCorePathFinder`.

```mermaid
graph TD
    subgraph "Assembly Handling Architecture"
        LoadedAssembly["LoadedAssembly"]
        LoadedPackage["LoadedPackage"]
        AssemblyList["AssemblyList"]
        UniversalResolver["UniversalAssemblyResolver"]
        PEFile["PEFile"]
        MetadataFile["MetadataFile"]
    end
    
    subgraph "External and Storage Sources"
        FileSystem["File System"]
        NuGetPackages["NuGet Packages & Runtime Packs"]
        Bundles["Single-File Bundles / Zip / WebCIL"]
    end
    
    subgraph "Consumers"
        TreeView["Assembly Tree View"]
        Decompiler["Decompilation Engine"]
    end
    
    TreeView --> AssemblyList
    AssemblyList --> LoadedAssembly
    LoadedAssembly --> LoadedPackage
    LoadedAssembly --> UniversalResolver
    LoadedAssembly --> MetadataFile
    MetadataFile --> PEFile
    
    Bundles --> LoadedPackage
    FileSystem --> LoadedAssembly
    UniversalResolver --> NuGetPackages
    UniversalResolver --> FileSystem
    
    LoadedAssembly --> Decompiler
```

Sources: [ICSharpCode.ILSpyX/LoadedAssembly.cs:40-125](), [ICSharpCode.ILSpyX/LoadedPackage.cs:37-60](), [ICSharpCode.Decompiler/Metadata/PEFile.cs:34-52]()

## Core Components

### LoadedAssembly and AssemblyList
`LoadedAssembly` is the primary UI-facing unit representing a file or stream loaded into ILSpy [ICSharpCode.ILSpyX/LoadedAssembly.cs:41-54](). Despite its name, it can manage standalone .NET modules, single-file bundles, NuGet packages, or standalone portable PDBs [ICSharpCode.ILSpyX/LoadedAssembly.cs:41-54](). `AssemblyList` maintains collections of these items. Loading operates lazily using `Task<LoadResult>` to maintain UI responsiveness [ICSharpCode.ILSpyX/LoadedAssembly.cs:64-82]().

Sources: [ICSharpCode.ILSpyX/LoadedAssembly.cs:40-125]()

### UniversalAssemblyResolver and Path Finding
`UniversalAssemblyResolver` handles assembly reference resolution across different target frameworks, including .NET Framework (via GAC) and .NET Core/.NET 5+ (via `DotNetCorePathFinder`) [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:62-155](). It maps assembly names and reference identities to physical files on disk.

For details, see [Assembly Resolution](#5.1).

Sources: [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:62-155](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:33-80]()

### MetadataFile, PEFile, and LoadedPackage
`MetadataFile` serves as the abstract base for all metadata containers, wrapping `System.Reflection.Metadata.MetadataReader` [ICSharpCode.Decompiler/Metadata/MetadataFile.cs:35-62](). `PEFile` specializes in reading Portable Executable files using `PEReader` [ICSharpCode.Decompiler/Metadata/PEFile.cs:34-52](). Additionally, `LoadedPackage` parses archives and .NET single-file bundles [ICSharpCode.ILSpyX/LoadedPackage.cs:37-60](), utilizing `SingleFileBundle` to read manifests [ICSharpCode.Decompiler/SingleFileBundle.cs:18-95]().

For details, see [Assembly Resolution](#5.1) and [Metadata and Type System](#5.2).

Sources: [ICSharpCode.Decompiler/Metadata/PEFile.cs:34-52](), [ICSharpCode.Decompiler/Metadata/MetadataFile.cs:35-62](), [ICSharpCode.ILSpyX/LoadedPackage.cs:37-60](), [ICSharpCode.Decompiler/SingleFileBundle.cs:18-95]()

## Assembly Resolution Process

The resolution pipeline resolves references by detecting the target framework, searching runtime packs, consulting NuGet fallback paths, checking the GAC for legacy binaries, and scanning local directories.

### Resolution Logic Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        UAR["UniversalAssemblyResolver.Resolve()"]
        DCPF["DotNetCorePathFinder.TryResolveDotNetCore()"]
        GAC["UniversalAssemblyResolver.GetAssemblyInGac()"]
        Detect["DotNetCorePathFinderExtensions.DetectTargetFrameworkId()"]
    end

    subgraph "Natural Language Space"
        Step1["1. Detect Target Framework"]
        Step2["2. Search NuGet/Runtime Packs"]
        Step3["3. Search GAC (Legacy)"]
        Step4["4. Search Local Directories"]
    end

    Step1 -.-> Detect
    Step2 -.-> DCPF
    Step3 -.-> GAC
    Step4 -.-> UAR
```

Sources: [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:272-469](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:145-160]()

## Sub-Pages

- [Assembly Resolution](#5.1) — Detail `UniversalAssemblyResolver` pipeline, `DotNetCorePathFinder`, GAC lookup, assembly references, XML documentation loading, file loaders (PE, WebCIL, bundles, archives) and `FileLoaderRegistry`.
- [Metadata and Type System](#5.2) — Explain the type system layer over `System.Reflection.Metadata`: `DecompilerTypeSystem`, `MetadataModule`, `MetadataTypeDefinition`/`Method`/`Field`, `KnownAttributes`, `AttributeListBuilder`, `IType`/`ITypeDefinition`/`IMember`, type parameters and nullability.

---

