<!-- source: DeepWiki mcp.deepwiki.com · repo ohos-decompiler/abc-decompiler · page 4 Resource Processing · fetched 2026-11-16 -->

# Resource Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-core/src/main/java/jadx/api/ResourceFile.java](jadx-core/src/main/java/jadx/api/ResourceFile.java)
- [jadx-core/src/main/java/jadx/api/ResourceFileContent.java](jadx-core/src/main/java/jadx/api/ResourceFileContent.java)
- [jadx-core/src/main/java/jadx/api/ResourceType.java](jadx-core/src/main/java/jadx/api/ResourceType.java)
- [jadx-core/src/main/java/jadx/api/ResourcesLoader.java](jadx-core/src/main/java/jadx/api/ResourcesLoader.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java](jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java)
- [jadx-core/src/main/java/jadx/core/export/TemplateFile.java](jadx-core/src/main/java/jadx/core/export/TemplateFile.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java](jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResContainer.java](jadx-core/src/main/java/jadx/core/xmlgen/ResContainer.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java](jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java](jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/XmlSecurity.java](jadx-core/src/main/java/jadx/core/xmlgen/XmlSecurity.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/RawNamedValue.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/RawNamedValue.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/ResourceEntry.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/ResourceEntry.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignature.java](jadx-gui/src/main/java/jadx/gui/treemodel/ApkSignature.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/CodeNode.java](jadx-gui/src/main/java/jadx/gui/treemodel/CodeNode.java)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JResource.java](jadx-gui/src/main/java/jadx/gui/treemodel/JResource.java)
- [jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java](jadx-gui/src/main/java/jadx/gui/ui/JadxEventQueue.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/CommonSearchDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/SearchDialog.java)
- [jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java](jadx-gui/src/main/java/jadx/gui/ui/dialog/UsageDialog.java)
- [jadx-gui/src/main/java/jadx/gui/utils/JumpManager.java](jadx-gui/src/main/java/jadx/gui/utils/JumpManager.java)
- [jadx-gui/src/main/java/jadx/gui/utils/SystemInfo.java](jadx-gui/src/main/java/jadx/gui/utils/SystemInfo.java)
- [jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java](jadx-gui/src/main/java/jadx/gui/utils/UiUtils.java)

</details>



This page covers how ABC Decompiler processes non-code resources from Android applications during decompilation. The Resource Processing subsystem handles binary XML files (including AndroidManifest.xml), Android resource tables (.arsc files), images, and other resource types, converting them into human-readable formats.

## Overview

Android applications package resources in various formats that require specialized parsing and decoding. The ABC Decompiler's resource processing subsystem extracts these resources, decodes them into human-readable formats, and saves them alongside decompiled Java code.

```mermaid
flowchart TD
    subgraph "Resource Processing Flow"
        Input["Input Files (APK/JAR)"] --> ResourcesLoader["ResourcesLoader"]
        ResourcesLoader --> |"Identify Type"| ResourceType["Resource Type Detection"]
        ResourceType --> |"XML/Manifest"| BinaryXMLParser["BinaryXMLParser"]
        ResourceType --> |"Resource Table (.arsc)"| ResTableParser["ResTableBinaryParser"] 
        ResourceType --> |"Images"| ImageDecoder["Image Decoder"]
        ResourceType --> |"Other Resources"| DefaultHandler["Default Handler"]
        
        BinaryXMLParser --> ResContainer["ResContainer"]
        ResTableParser --> ResourceStorage["ResourceStorage"]
        ResourceStorage --> ValuesParser["ValuesParser"]
        ImageDecoder --> ResContainer
        DefaultHandler --> ResContainer
        
        ResContainer --> ResourcesSaver["ResourcesSaver"]
        ResourcesSaver --> OutputFiles["Output Files"]
    end
```

Sources: [jadx-core/src/main/java/jadx/api/ResourcesLoader.java:39-246](). [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:38-553](). [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java:35-267]().

## Resource Types and Handling

The system identifies different resource types and applies appropriate processing strategies:

| Resource Type | Description | Primary Handler | Output Format |
|---------------|-------------|-----------------|---------------|
| XML | XML layout files | BinaryXMLParser | Readable XML |
| MANIFEST | AndroidManifest.xml | BinaryXMLParser | Readable XML |
| ARSC | Android resource tables | ResTableBinaryParser | Resource XML files |
| IMG | Images (PNG, JPG, GIF) | ImageDecoder | Original format, 9-patch decoded |
| LIB | Native libraries (.so) | Direct save | Binary |
| FONT | Font files (TTF, OTF) | Direct save | Binary |
| MEDIA | Media files (audio, video) | Direct save | Binary |
| UNKNOWN | Other file types | Direct save | Original format |

Sources: [jadx-core/src/main/java/jadx/api/ResourceType.java:9-60](). [jadx-core/src/main/java/jadx/gui/treemodel/JResource.java:285-301]().

## Key Components

### ResourcesLoader

The `ResourcesLoader` class is the central component responsible for orchestrating the resource processing:

```mermaid
classDiagram
    class ResourcesLoader {
        -List~IResTableParserProvider~ resTableParserProviders
        -List~IResContainerFactory~ resContainerFactories
        -BinaryXMLParser binaryXmlParser
        +load(RootNode): List~ResourceFile~
        +addResContainerFactory(IResContainerFactory)
        +addResTableParserProvider(IResTableParserProvider)
        +decodeStream(ResourceFile, ResourceDecoder): T
        +loadContent(ResourceFile, InputStream): ResContainer
        -decodeTable(ResourceFile, InputStream): IResTableParser
        -decodeImage(ResourceFile, InputStream): ResContainer
        -loadFile(List~ResourceFile~, File)
        -defaultLoadFile(List~ResourceFile~, File, String)
    }
    
    class ResourceFile {
        -String name
        -ResourceType type
        -ZipRef zipRef
        +getType(): ResourceType
        +loadContent(): ResContainer
    }
    
    class BinaryXMLParser {
        +parse(InputStream): ICodeInfo
        -decode()
        -parseElement()
        -parseAttribute()
    }
    
    class ResTableBinaryParser {
        +decode(InputStream)
        +decodeFiles(): ResContainer
        -decodeTableChunk()
        -parsePackage()
    }
    
    ResourcesLoader --> ResourceFile: loads
    ResourcesLoader --> BinaryXMLParser: uses
    ResourcesLoader --> ResTableBinaryParser: uses
```

Sources: [jadx-core/src/main/java/jadx/api/ResourcesLoader.java:39-246](). [jadx-core/src/main/java/jadx/api/ResourceFile.java:9-105]().

### Binary XML Parser

The `BinaryXMLParser` handles binary XML files, which are commonly used in Android for layouts and the AndroidManifest.xml:

```mermaid
flowchart TD
    subgraph "Binary XML Parsing Process"
        Input["Binary XML Input"] --> CheckFormat["Check XML Format"]
        CheckFormat --> ParseStringPool["Parse String Pool"]
        ParseStringPool --> ParseResourceMap["Parse Resource Map"]
        
        ParseResourceMap --> ProcessChunks["Process XML Chunks"]
        
        ProcessChunks --> |"Start Namespace"| ParseNamespace["Parse Namespace"]
        ProcessChunks --> |"Start Element"| ParseElement["Parse Element"]
        ProcessChunks --> |"End Element"| ParseElementEnd["Parse Element End"]
        ProcessChunks --> |"Text"| ParseCData["Parse CDATA"]
        ProcessChunks --> |"End Namespace"| ParseNamespaceEnd["Parse Namespace End"]
        
        ParseElement --> ParseAttributes["Parse Attributes"]
        ParseAttributes --> DecodeAttributes["Decode Attribute Values"]
        
        DecodeAttributes --> ValuesParser["Values Parser"]
        
        ParseElement --> WriteXML["Write XML Output"]
        ParseElementEnd --> WriteXML
        ParseCData --> WriteXML
        ParseNamespace --> WriteXML
        ParseNamespaceEnd --> WriteXML
    end
```

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:38-553]().

### Resource Table Parser

The `ResTableBinaryParser` decodes Android resource tables (.arsc files), which contain resource definitions and values:

```mermaid
flowchart TD
    subgraph "Resource Table Parsing"
        Input["ARSC File"] --> CheckHeader["Check Table Header"]
        CheckHeader --> ParseStringPool["Parse Global String Pool"]
        ParseStringPool --> ParsePackages["Parse Packages"]
        
        ParsePackages --> |"For each package"| ParsePackage["Parse Package"]
        ParsePackage --> ParseTypeStrings["Parse Type Strings"]
        ParsePackage --> ParseKeyStrings["Parse Key Strings"]
        
        ParsePackage --> ProcessChunks["Process Package Chunks"]
        ProcessChunks --> |"Type Chunk"| ParseTypeChunk["Parse Type Chunk"]
        ProcessChunks --> |"Type Spec Chunk"| ParseTypeSpecChunk["Parse Type Spec Chunk"]
        ProcessChunks --> |"Library Chunk"| ParseLibraryChunk["Parse Library Chunk"]
        
        ParseTypeChunk --> ParseEntries["Parse Resource Entries"]
        ParseEntries --> ResourceStorage["Store in ResourceStorage"]
        
        ResourceStorage --> GenerateXML["Generate Resource XMLs"]
    end
```

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ResTableBinaryParser.java:35-267]().

### Values Parser

The `ValuesParser` handles the decoding of various resource value types:

```mermaid
classDiagram
    class ValuesParser {
        -BinaryXMLStrings strings
        -Map~Integer, String~ resMap
        +decodeValue(RawValue): String
        +decodeValue(int dataType, int data): String
        +getSimpleValueString(ResourceEntry): String
        +getValueString(ResourceEntry): String
        +decodeNameRef(int nameRef): String
    }
    
    class ResourceEntry {
        -int id
        -String typeName
        -String keyName
        -RawValue simpleValue
        -List~RawNamedValue~ namedValues
        +getId(): int
        +getTypeName(): String
        +getKeyName(): String
    }
    
    ValuesParser --> ResourceEntry: decodes
```

The parser can decode various value types based on Android resource type constants:

| Data Type | Description | Example Output |
|-----------|-------------|----------------|
| TYPE_NULL | Empty value | null |
| TYPE_STRING | String reference | "Hello World" |
| TYPE_INT_DEC | Decimal integer | 42 |
| TYPE_INT_HEX | Hexadecimal integer | 0x2A |
| TYPE_INT_BOOLEAN | Boolean value | true/false |
| TYPE_FLOAT | Floating point | 3.14 |
| TYPE_DIMENSION | Dimension value | 16dp, 8sp |
| TYPE_FRACTION | Fraction value | 50% |
| TYPE_INT_COLOR_* | Color values | #FF5722 |
| TYPE_REFERENCE | Resource reference | @string/app_name |
| TYPE_ATTRIBUTE | Attribute reference | ?android:attr/textColor |

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:1-168](). [jadx-core/src/main/java/jadx/core/xmlgen/ParserConstants.java:1-231]().

## Resource Data Structures

### ResourceFile

The `ResourceFile` class represents a resource file in the input:

```mermaid
classDiagram
    class ResourceFile {
        -String name
        -ResourceType type
        -ZipRef zipRef
        +getOriginalName(): String
        +getDeobfName(): String
        +getType(): ResourceType
        +loadContent(): ResContainer
        +setZipRef(ZipRef)
    }
    
    class ZipRef {
        -File zipFile
        -String entryName
        +getZipFile(): File
        +getEntryName(): String
    }
    
    class ResourceType {
        <<enumeration>>
        CODE
        XML
        ARSC
        FONT
        IMG
        MEDIA
        LIB
        MANIFEST
        UNKNOWN
        +getFileType(String): ResourceType
    }
    
    ResourceFile --> ZipRef: references
    ResourceFile --> ResourceType: has
```

Sources: [jadx-core/src/main/java/jadx/api/ResourceFile.java:9-105](). [jadx-core/src/main/java/jadx/api/ResourceType.java:9-60]().

### ResContainer

The `ResContainer` class serves as a container for resource data after processing:

```mermaid
classDiagram
    class ResContainer {
        -DataType dataType
        -String name
        -Object data
        -List~ResContainer~ subFiles
        +getName(): String
        +getFileName(): String
        +getDataType(): DataType
        +getText(): ICodeInfo
        +getDecodedData(): byte[]
        +getResLink(): ResourceFile
        +getSubFiles(): List~ResContainer~
    }
    
    class DataType {
        <<enumeration>>
        TEXT
        DECODED_DATA
        RES_LINK
        RES_TABLE
    }
    
    ResContainer --> DataType: has
    ResContainer --> ResContainer: contains
```

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ResContainer.java:1-101]().

### ResourceStorage

The `ResourceStorage` class maintains resource entries during processing:

```mermaid
classDiagram
    class ResourceStorage {
        -List~ResourceEntry~ list
        -Map~ResourceEntry, ResourceEntry~ uniqNameEntries
        -Map~Integer, String~ renames
        -String appPackage
        +add(ResourceEntry)
        +replace(ResourceEntry, ResourceEntry)
        +addRename(int, String)
        +getResources(): Iterable~ResourceEntry~
        +getResourcesNames(): Map~Integer, String~
    }
    
    class ResourceEntry {
        -int id
        -String pkgName
        -String typeName
        -String keyName
        -String config
        -RawValue simpleValue
        -List~RawNamedValue~ namedValues
    }
    
    ResourceStorage --> ResourceEntry: contains
```

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java:1-89](). [jadx-core/src/main/java/jadx/core/xmlgen/entry/ResourceEntry.java:1-95]().

## UI Integration

In the GUI component, resources are represented in the tree structure:

```mermaid
classDiagram
    class JResource {
        -ResourceFile resFile
        -JResType type
        -List~JResource~ subNodes
        -ICodeInfo content
        +loadNode()
        +getCodeInfo(): ICodeInfo
        +getContentPanel(TabbedPane): ContentPanel
        +getSyntaxName(): String
        +getIcon(): Icon
    }
    
    class JResType {
        <<enumeration>>
        ROOT
        DIR
        FILE
    }
    
    JResource --> JResType: has
    JResource --> JResource: contains subNodes
```

The UI provides specialized viewers for different resource types:
- XML viewer with syntax highlighting for XML and ARSC resources
- Image panel for image resources
- Binary content panel for binary resources like libraries

Sources: [jadx-gui/src/main/java/jadx/gui/treemodel/JResource.java:35-337]().

## Android Resource Details

### Manifest Attributes

The `ManifestAttributes` class provides special handling for Android manifest attributes:

```mermaid
classDiagram
    class ManifestAttributes {
        -Map~String, MAttr~ attrMap
        -Map~String, MAttr~ appAttrMap
        +decode(String attrName, long value): String
        +updateAttributes(IResTableParser)
    }
    
    class MAttr {
        -MAttrType type
        -Map~Long, String~ values
    }
    
    class MAttrType {
        <<enumeration>>
        ENUM
        FLAG
    }
    
    ManifestAttributes --> MAttr: contains
    MAttr --> MAttrType: has
```

This component decodes Android manifest attributes like:
- Activities, services, and receiver declarations
- Intent filters and permissions
- Android manifest flags and enumerations

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:1-235]().

### Resource Constants and Integration

The system integrates with the decompiler's constant storage to properly identify and handle Android resource references:

```mermaid
classDiagram
    class ConstStorage {
        -Map~Integer, String~ resourcesNames
        +setResourcesNames(Map~Integer, String~)
        +getResourcesNames(): Map~Integer, String~
        +getConstField(ClassNode, Object, boolean): IFieldInfoRef
    }
    
    class AndroidResourcesUtils {
        +searchAppResClass(RootNode, ResourceStorage): ClassNode
        +handleAppResField(ICodeWriter, ClassGen, ClassInfo): boolean
        +isResourceFieldValue(ClassNode, ArgType): boolean
        -addResourceFields(ClassNode, ResourceStorage, boolean)
    }
    
    ConstStorage --> AndroidResourcesUtils: uses
```

This integration allows the decompiler to:
- Resolve resource IDs to resource names
- Link between code references and resource entries
- Reconstruct R.java class with resource definitions

Sources: [jadx-core/src/main/java/jadx/core/dex/info/ConstStorage.java:1-218](). [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java:1-186]().

## Resource Saving

The `ResourcesSaver` class handles saving the processed resources to files:

```mermaid
flowchart TD
    subgraph "Resource Saving Process"
        ResContainer["ResContainer"] --> CheckType["Check Data Type"]
        
        CheckType --> |"TEXT/RES_TABLE"| SaveText["Save as Text"]
        CheckType --> |"DECODED_DATA"| SaveData["Save Decoded Data"]
        CheckType --> |"RES_LINK"| SaveResourceFile["Save Resource File"]
        
        SaveText --> CreateDirs["Create Directories"]
        SaveData --> CreateDirs
        SaveResourceFile --> CreateDirs
        
        CreateDirs --> WriteFile["Write to File"]
    end
```

The saver ensures that:
- Resource directory structure is maintained
- Files are saved with appropriate extensions
- Special handling is applied for certain resource types (like 9-patch images)

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/ResourcesSaver.java:1-107]().

## Integration with Decompilation Process

The resource processing is integrated into the decompilation workflow:

```mermaid
flowchart TD
    subgraph "Decompilation Pipeline"
        Input["Input Files"] --> JadxDecompiler["JadxDecompiler"]
        
        JadxDecompiler --> |"Load Sources"| ProcessCode["Process Code"]
        JadxDecompiler --> |"Load Resources"| ResourcesLoader["ResourcesLoader"]
        
        ResourcesLoader --> |"Process"| ResourceProcessing["Resource Processing"]
        
        ProcessCode --> SaveCode["Save Decompiled Code"]
        ResourceProcessing --> ResourcesSaver["ResourcesSaver"]
        
        SaveCode --> OutputDir["Output Directory"]
        ResourcesSaver --> OutputDir
    end
```

This integration ensures that both code and resources are properly decompiled and saved in the output directory.

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLI.java:1-114]().

## Security Considerations

The resource processing system includes security measures for handling potentially malicious XML data:

- XML entity expansion limits
- External entity resolution disabled
- DTD processing disabled
- Path traversal protection
- Package name validation

These protections are implemented in the `XmlSecurity` class.

Sources: [jadx-core/src/main/java/jadx/core/xmlgen/XmlSecurity.java:1-54]().

## Summary

The Resource Processing subsystem is a critical component of the ABC Decompiler, enabling comprehensive decompilation of Android applications by handling both code and non-code resources. It provides specialized handling for various resource types, converts binary formats to human-readable ones, and integrates seamlessly with the main decompilation process.

---

