<!-- source: DeepWiki mcp.deepwiki.com · repo nesrak1/UABEA · page 3 Core Libraries · fetched 2026-11-16 -->

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libs/AssetsTools.NET.Cpp2IL.dll](Libs/AssetsTools.NET.Cpp2IL.dll)
- [Libs/AssetsTools.NET.MonoCecil.dll](Libs/AssetsTools.NET.MonoCecil.dll)
- [Libs/AssetsTools.NET.Texture.deps.json](Libs/AssetsTools.NET.Texture.deps.json)
- [Libs/AssetsTools.NET.Texture.dll](Libs/AssetsTools.NET.Texture.dll)
- [Libs/AssetsTools.NET.dll](Libs/AssetsTools.NET.dll)
- [Libs/AssetsTools.NET.xml](Libs/AssetsTools.NET.xml)
- [UABEAvalonia/Assets/Icons/asset-text-asset.png](UABEAvalonia/Assets/Icons/asset-text-asset.png)
- [UABEAvalonia/Assets/Icons/asset-text-asset.svg](UABEAvalonia/Assets/Icons/asset-text-asset.svg)

</details>



The Core Libraries in UABEA form the foundation of the application's ability to read, modify, and write Unity asset bundles and their contents. This page provides an overview of the key libraries that power UABEA's functionality, their purposes, and how they interact. For information about the main application UI and functionality, see [Main Application](#4).

## Library Overview

UABEA's core functionality is built upon four primary libraries that handle different aspects of Unity asset processing:

```mermaid
graph TB
    subgraph "Core Libraries"
        direction TB
        AssetsTools["AssetsTools.NET<br>(Core Asset Manipulation)"]
        Cpp2IL["AssetsTools.NET.Cpp2IL<br>(C++ to IL Processing)"]
        Texture["AssetsTools.NET.Texture<br>(Texture Processing)"]
        MonoCecil["AssetsTools.NET.MonoCecil<br>(Assembly Handling)"]
        
        AssetsTools --> Cpp2IL
        AssetsTools --> Texture
        AssetsTools --> MonoCecil
    end
    
    User(("User")) --> UABEA["UABEA Application"]
    UABEA --> AssetsTools
    
    subgraph "External Dependencies"
        AssetRipper["AssetRipper.TextureDecoder"]
        LibCpp2IL["LibCpp2IL"]
        Mono.Cecil["Mono.Cecil"]
    end
    
    Texture --> AssetRipper
    Cpp2IL --> LibCpp2IL
    MonoCecil --> Mono.Cecil
```

Sources: Libs/AssetsTools.NET.Texture.deps.json

## AssetsTools.NET

AssetsTools.NET is the primary library responsible for loading, parsing, and manipulating Unity asset files and bundles. It provides the foundation for all asset operations in UABEA.

### Key Components

```mermaid
classDiagram
    class AssetsManager {
        +LoadAssetsFile()
        +LoadBundleFile()
        +UnloadAssetsFile()
        +UnloadBundleFile()
        +LoadAssetsFileFromBundle()
        +GetTypeInstance()
    }
    
    class AssetsFileInstance {
        +path: string
        +name: string
        +file: AssetsFile
        +parentBundle: BundleFileInstance
    }
    
    class BundleFileInstance {
        +path: string
        +name: string
        +file: AssetBundleFile
        +loadedAssetsFiles: List
    }
    
    class AssetBundleFile {
        +Header: AssetBundleHeader
        +BlockAndDirInfo: AssetBundleBlockAndDirInfo
        +GetFileData()
    }
    
    class AssetTypeValueField {
        +fieldName: string
        +value: AssetTypeValue
        +children: List
        +Get()
        +Set()
    }
    
    AssetsManager --> AssetsFileInstance: manages
    AssetsManager --> BundleFileInstance: manages
    BundleFileInstance --> AssetBundleFile: contains
    AssetsFileInstance --> "0..*" AssetTypeValueField: accesses
```

Sources: Libs/AssetsTools.NET.xml, Libs/AssetsTools.NET.dll

### Main Features

1. **Asset Bundle Loading and Manipulation**
   - Loading and unpacking bundle files
   - Accessing individual assets within bundles
   - Handling compressed bundles

2. **Asset File Operations**
   - Reading and parsing Unity asset files
   - Processing dependencies between asset files
   - Managing asset references

3. **Type Information System**
   - Reading Unity asset type information
   - Building type hierarchies
   - Supporting serialization and deserialization of complex types

4. **Asset Modification**
   - Creating asset replacers for modifying assets
   - Managing changes to assets
   - Writing modified assets back to files

Sources: Libs/AssetsTools.NET.xml

### Common Usage Pattern

```mermaid
sequenceDiagram
    participant App as "UABEA Application"
    participant AM as "AssetsManager"
    participant BFI as "BundleFileInstance"
    participant AFI as "AssetsFileInstance"
    participant ATI as "AssetTypeInstance"
    
    App->>AM: new AssetsManager()
    App->>AM: LoadBundleFile(path)
    AM-->>App: BundleFileInstance
    App->>AM: LoadAssetsFileFromBundle(bundleInst)
    AM->>BFI: GetFileData()
    BFI-->>AM: fileData
    AM->>AM: Create AssetsFileInstance
    AM-->>App: AssetsFileInstance
    
    App->>AFI: GetAssetInfo(pathId)
    AFI-->>App: AssetFileInfoEx
    App->>AM: GetTypeInstance(fileInst, info)
    AM-->>App: AssetTypeInstance
    
    App->>ATI: GetBaseField()
    ATI-->>App: AssetTypeValueField
    
    Note over App, ATI: Modify asset data...
    
    App->>AM: Write changes back
```

Sources: Libs/AssetsTools.NET.xml

## AssetsTools.NET.Cpp2IL

AssetsTools.NET.Cpp2IL provides support for processing IL2CPP-compiled Unity games, helping UABEA understand and manipulate MonoBehaviour scripts in games that use IL2CPP.

### Key Components

```mermaid
graph TD
    UABEA["UABEA Application"]
    Cpp2IL["Cpp2IlTempGenerator"]
    LibCpp2IL["LibCpp2IL"]
    Il2CppMetadata["Il2CppMetadata"]
    MonoBehaviourGen["IMonoBehaviourTemplateGenerator"]
    
    UABEA --> Cpp2IL
    Cpp2IL -.implements.-> MonoBehaviourGen
    Cpp2IL --> LibCpp2IL: "uses"
    LibCpp2IL --> Il2CppMetadata: "processes"
    
    subgraph "Key Functions"
        InitCpp2IL["InitializeCpp2IL()"]
        ResetCpp2IL["ResetCpp2IL()"]
        GetTemplateField["GetTemplateField()"]
    end
    
    Cpp2IL --> InitCpp2IL
    Cpp2IL --> ResetCpp2IL
    Cpp2IL --> GetTemplateField
```

Sources: Libs/AssetsTools.NET.Cpp2IL.dll

### Main Features

1. **IL2CPP Integration**
   - Initialization of LibCpp2IL for metadata processing
   - Setting and managing Unity version information
   - Finding and parsing IL2CPP metadata files

2. **MonoBehaviour Template Generation**
   - Generating field templates for MonoBehaviour scripts
   - Recreating class structure from IL2CPP metadata
   - Supporting script modification in IL2CPP games

3. **Type Reflection Support**
   - Mapping IL2CPP types to .NET types
   - Handling generic types and containers
   - Supporting custom attributes

Sources: Libs/AssetsTools.NET.Cpp2IL.dll

## AssetsTools.NET.Texture

AssetsTools.NET.Texture handles the processing of Unity texture assets, supporting various texture formats, compression methods, and conversion operations.

### Key Components

```mermaid
graph TD
    subgraph "Texture Processing Pipeline"
        TextureFile["Texture Asset"]
        TextureData["Texture Data"]
        DecodedData["Decoded Pixel Data"]
        EncodedData["Encoded Texture Data"]
        OutputImage["Output Image"]
        
        TextureFile --> TextureData: "Extract"
        TextureData --> DecodedData: "Decode"
        DecodedData --> EncodedData: "Encode"
        DecodedData --> OutputImage: "Export"
        EncodedData --> TextureFile: "Import"
    end
    
    subgraph "Format Handlers"
        ASTC["ASTC Handler"]
        DXT["DXT/BC Handler"]
        ETC["ETC Handler"]
        PVRTC["PVRTC Handler"]
        Uncompressed["Raw Format Handler"]
    end
    
    DecodedData --> ASTC
    DecodedData --> DXT
    DecodedData --> ETC
    DecodedData --> PVRTC
    DecodedData --> Uncompressed
    
    subgraph "External Decoders"
        AssetRipper["AssetRipper.TextureDecoder"]
    end
    
    ASTC --> AssetRipper
    DXT --> AssetRipper
    ETC --> AssetRipper
```

Sources: Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.Texture.deps.json

### Main Features

1. **Texture Format Support**
   - Reading and writing various Unity texture formats
   - Handling platform-specific texture encodings
   - Supporting different compression methods

2. **Conversion Operations**
   - Converting between texture formats
   - Unpacking compressed textures
   - Creating textures from raw pixel data

3. **Integration with External Libraries**
   - Using AssetRipper.TextureDecoder for advanced format support
   - Handling specialized texture compression formats

Sources: Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.Texture.deps.json

## AssetsTools.NET.MonoCecil

AssetsTools.NET.MonoCecil provides integration with Mono.Cecil to analyze and process .NET assemblies, which is essential for understanding script types and structures in Unity assets.

### Key Components

```mermaid
graph TD
    MonoCecilLib["AssetsTools.NET.MonoCecil"]
    Cecil["Mono.Cecil"]
    AssemblyDef["AssemblyDefinition"]
    TypeDef["TypeDefinition"]
    FieldDef["FieldDefinition"]
    AttributeData["CustomAttributeData"]
    
    MonoCecilLib --> Cecil: "uses"
    Cecil --> AssemblyDef: "reads"
    AssemblyDef --> TypeDef: "contains"
    TypeDef --> FieldDef: "contains"
    TypeDef --> AttributeData: "has"
    FieldDef --> AttributeData: "has"
    
    subgraph "Key Functions"
        LoadAssembly["Load Assembly"]
        FindType["Find Type"]
        GetFields["Get Fields"]
        GetAttributes["Get Attributes"]
    end
    
    MonoCecilLib --> LoadAssembly
    MonoCecilLib --> FindType
    MonoCecilLib --> GetFields
    MonoCecilLib --> GetAttributes
```

Sources: Libs/AssetsTools.NET.MonoCecil.dll

### Main Features

1. **Assembly Analysis**
   - Loading and parsing .NET assemblies
   - Extracting type information
   - Processing assembly references

2. **Type System Integration**
   - Mapping assembly types to Unity serialized types
   - Handling type hierarchies and inheritance
   - Supporting generic types and collections

3. **Custom Attribute Processing**
   - Reading custom attributes on types and fields
   - Supporting Unity-specific attributes like SerializeField
   - Understanding serialization requirements

Sources: Libs/AssetsTools.NET.MonoCecil.dll

## Library Integration Flow

This diagram shows how the core libraries work together to process Unity assets:

```mermaid
flowchart TD
    subgraph "Asset Processing Flow"
        direction TB
        Start["Start Asset Operation"] --> LoadBundle["Load Bundle\n(AssetsTools.NET)"]
        LoadBundle --> LoadAsset["Load Asset File\n(AssetsTools.NET)"]
        LoadAsset --> Identify["Identify Asset Type\n(AssetsTools.NET)"]
        
        Identify -->|"MonoBehaviour"| MonoProcess["Process MonoBehaviour\n(AssetsTools.NET.Cpp2IL)"]
        Identify -->|"Texture2D"| TexProcess["Process Texture\n(AssetsTools.NET.Texture)"]
        Identify -->|".NET Assembly"| AsmProcess["Process Assembly\n(AssetsTools.NET.MonoCecil)"]
        Identify -->|"Other Asset"| OtherProcess["Process Generic Asset\n(AssetsTools.NET)"]
        
        MonoProcess --> TypeGen["Generate Type Structure"]
        TypeGen --> ScriptData["Extract Script Data"]
        
        TexProcess --> TextureDecode["Decode Texture Data"]
        TextureDecode --> TextureConvert["Convert Format"]
        
        AsmProcess --> AsmReflect["Reflect Assembly"]
        AsmReflect --> TypeInfo["Extract Type Information"]
        
        ScriptData --> ModifyAsset["Modify Asset"]
        TextureConvert --> ModifyAsset
        TypeInfo --> ModifyAsset
        OtherProcess --> ModifyAsset
        
        ModifyAsset --> SaveChanges["Save Changes\n(AssetsTools.NET)"]
        SaveChanges --> End["End Asset Operation"]
    end
```

Sources: Libs/AssetsTools.NET.dll, Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.MonoCecil.dll

## Integration with UABEA

The Core Libraries provide the engine that powers UABEA's functionality. Here's how they integrate with the main application:

```mermaid
graph TD
    subgraph "UABEA Application"
        UI["User Interface\n(Avalonia)"]
        CommandLine["Command Line Interface"]
        AssetWorkspace["Asset Workspace"]
        InfoWindow["Info Window"]
        PluginSystem["Plugin System"]
    end
    
    subgraph "Core Libraries"
        AssetsTools["AssetsTools.NET"]
        Cpp2IL["AssetsTools.NET.Cpp2IL"]
        Texture["AssetsTools.NET.Texture"]
        MonoCecil["AssetsTools.NET.MonoCecil"]
    end
    
    UI --> AssetWorkspace
    CommandLine --> AssetWorkspace
    InfoWindow --> AssetWorkspace
    PluginSystem --> AssetWorkspace
    
    AssetWorkspace --> AssetsTools: "uses for asset operations"
    AssetsTools --> Cpp2IL: "for MonoBehaviour scripts"
    AssetsTools --> Texture: "for texture assets"
    AssetsTools --> MonoCecil: "for assembly analysis"
    
    PluginSystem -->|"TexturePlugin"| Texture: "uses for texture processing"
    PluginSystem -->|"Various Plugins"| AssetsTools: "use for asset operations"
```

Sources: Libs/AssetsTools.NET.dll, Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.MonoCecil.dll

## Common Operations with Core Libraries

The following table summarizes common operations performed with the Core Libraries:

| Operation | Primary Library | Key Classes/Methods | Description |
|-----------|----------------|---------------------|-------------|
| Load Bundle | AssetsTools.NET | `AssetsManager.LoadBundleFile()` | Loads a Unity asset bundle file from disk |
| Load Assets File | AssetsTools.NET | `AssetsManager.LoadAssetsFile()` | Loads a Unity asset file directly or from a bundle |
| Get Asset Data | AssetsTools.NET | `AssetsManager.GetTypeInstance()` | Creates a type instance for accessing asset data |
| Modify Asset | AssetsTools.NET | `AssetTypeValueField` methods | Modify asset field values and structure |
| Process MonoBehaviour | AssetsTools.NET.Cpp2IL | `Cpp2IlTempGenerator` | Generates templates for IL2CPP MonoBehaviours |
| Decode Texture | AssetsTools.NET.Texture | Texture format handlers | Decodes various texture formats to raw pixels |
| Encode Texture | AssetsTools.NET.Texture | Texture format handlers | Encodes raw pixels to various texture formats |
| Analyze Assembly | AssetsTools.NET.MonoCecil | Assembly/Type helpers | Extracts information from .NET assemblies |
| Save Changes | AssetsTools.NET | `AssetsFileWriter` | Writes modified assets back to files |
| Unload Files | AssetsTools.NET | `AssetsManager.Unload*()` methods | Cleans up resources when done with files |

Sources: Libs/AssetsTools.NET.xml, Libs/AssetsTools.NET.dll, Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.MonoCecil.dll

## Summary

The Core Libraries of UABEA form a comprehensive system for working with Unity asset files and bundles. AssetsTools.NET provides the foundation for all asset operations, while the specialized libraries for IL2CPP (Cpp2IL), textures, and assemblies (MonoCecil) extend its capabilities to handle specific asset types and scenarios. Together, these libraries enable UABEA to offer a powerful and flexible tool for Unity asset extraction, analysis, and modification.

Sources: Libs/AssetsTools.NET.dll, Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.MonoCecil.dll

---

