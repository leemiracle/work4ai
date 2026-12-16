<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/AssetStudio · page 3 Asset Loading System · fetched 2026-11-16 -->

# Asset Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/AssetsManager.cs](AssetStudio/AssetsManager.cs)
- [AssetStudio/BuildTarget.cs](AssetStudio/BuildTarget.cs)
- [AssetStudio/BundleFile.cs](AssetStudio/BundleFile.cs)
- [AssetStudio/Classes/PPtr.cs](AssetStudio/Classes/PPtr.cs)
- [AssetStudio/EndianBinaryReader.cs](AssetStudio/EndianBinaryReader.cs)
- [AssetStudio/EndianType.cs](AssetStudio/EndianType.cs)
- [AssetStudio/FileReader.cs](AssetStudio/FileReader.cs)
- [AssetStudio/FileType.cs](AssetStudio/FileType.cs)
- [AssetStudio/ImportHelper.cs](AssetStudio/ImportHelper.cs)
- [AssetStudio/ObjectInfo.cs](AssetStudio/ObjectInfo.cs)
- [AssetStudio/ObjectReader.cs](AssetStudio/ObjectReader.cs)
- [AssetStudio/SerializedFile.cs](AssetStudio/SerializedFile.cs)
- [AssetStudio/SerializedFileFormatVersion.cs](AssetStudio/SerializedFileFormatVersion.cs)
- [AssetStudio/SerializedFileHeader.cs](AssetStudio/SerializedFileHeader.cs)
- [AssetStudio/SerializedType.cs](AssetStudio/SerializedType.cs)
- [AssetStudio/StreamFile.cs](AssetStudio/StreamFile.cs)
- [AssetStudio/WebFile.cs](AssetStudio/WebFile.cs)

</details>



The Asset Loading System is responsible for loading, parsing, and deserializing Unity asset files into memory objects that can be processed by AssetStudio. This system handles various Unity file formats including raw assets files, bundle files, web files, and compressed archives.

For information about how these assets are previewed once loaded, see [Preview System](#2.2). For information about how to export the loaded assets, see [Export System](#6).

## Overview of the Asset Loading System

The Asset Loading System in AssetStudio is designed to handle the complexities of Unity's asset storage formats. It supports loading individual files, multiple files, or entire directories, and can process various Unity file formats including:

- Standard Unity serialized assets files (`.assets`)
- Unity bundle files (`.unity3d`, `.bundle`)
- Unity web files (`.unityweb`)
- Split files (`.split0`, `.split1`, etc.)
- Compressed files (GZip, Brotli, Zip archives)

The system decompresses files when necessary, detects file types, parses their headers and metadata, deserializes the binary data into C# objects, and resolves references between different assets.

Sources: [AssetStudio/AssetsManager.cs:1-566](), [AssetStudio/FileReader.cs:1-103](), [AssetStudio/ImportHelper.cs:1-82]()

## Core Components

The Asset Loading System consists of several key components that work together to load and process assets:

```mermaid
classDiagram
    class AssetsManager {
        +List~SerializedFile~ assetsFileList
        +Dictionary~string,int~ assetsFileIndexCache
        +Dictionary~string,BinaryReader~ resourceFileReaders
        +LoadFiles(string[] files)
        +LoadFolder(string path)
        -Load(string[] files)
        -LoadFile(string fullName)
        -ReadAssets()
        -ProcessAssets()
    }
    
    class FileReader {
        +string FullPath
        +string FileName
        +FileType FileType
        -CheckFileType()
        -IsSerializedFile()
    }
    
    class SerializedFile {
        +AssetsManager assetsManager
        +FileReader reader
        +List~Object~ Objects
        +Dictionary~long,Object~ ObjectsDic
        +SerializedFileHeader header
        +List~ObjectInfo~ m_Objects
        +List~FileIdentifier~ m_Externals
        +SerializedFile(FileReader reader, AssetsManager assetsManager)
        +AddObject(Object obj)
    }
    
    class BundleFile {
        +Header m_Header
        +StreamFile[] fileList
        +BundleFile(FileReader reader)
        -ReadHeader(EndianBinaryReader reader)
        -ReadBlocksInfoAndDirectory(EndianBinaryReader reader)
    }
    
    class WebFile {
        +StreamFile[] fileList
        +WebFile(EndianBinaryReader reader)
    }
    
    class ObjectReader {
        +SerializedFile assetsFile
        +long m_PathID
        +ClassIDType type
        +SerializedType serializedType
        +ObjectReader(EndianBinaryReader reader, SerializedFile assetsFile, ObjectInfo objectInfo)
    }
    
    class ImportHelper {
        +MergeSplitAssets(string path, bool allDirectories)
        +ProcessingSplitFiles(List~string~ selectFile)
        +DecompressGZip(FileReader reader)
        +DecompressBrotli(FileReader reader)
    }
    
    AssetsManager --> SerializedFile : manages
    AssetsManager --> FileReader : uses
    AssetsManager --> ImportHelper : uses
    FileReader --> SerializedFile : creates
    FileReader --> BundleFile : creates
    FileReader --> WebFile : creates
    SerializedFile --> ObjectReader : creates
    BundleFile --> StreamFile : contains
    WebFile --> StreamFile : contains
```

### AssetsManager

The `AssetsManager` class is the central coordinator of the Asset Loading System. It manages the loading process and maintains collections of loaded assets.

Key responsibilities:
- Loading files or folders from disk
- Detecting and handling split files
- Processing different file types (Assets, Bundle, Web, GZip, Brotli, Zip)
- Reading and deserializing asset data
- Resolving references between assets

Sources: [AssetStudio/AssetsManager.cs:11-565]()

### FileReader

The `FileReader` extends `EndianBinaryReader` and provides functionality for reading files and detecting their type. It determines whether a file is a Unity assets file, bundle file, web file, or compressed archive.

Sources: [AssetStudio/FileReader.cs:6-102]()

### SerializedFile

The `SerializedFile` class represents a Unity serialized assets file. It reads and parses the file header, metadata, type information, and object data.

Sources: [AssetStudio/SerializedFile.cs:9-380]()

### BundleFile

The `BundleFile` class handles Unity bundle files, which can contain multiple assets files. It extracts compressed data and creates `StreamFile` objects for each contained file.

Sources: [AssetStudio/BundleFile.cs:34-358]()

### ObjectReader

The `ObjectReader` class is used to read specific objects from serialized files. It extends `EndianBinaryReader` and provides methods for reading Unity object data.

Sources: [AssetStudio/ObjectReader.cs:9-47]()

## Asset Loading Process

The asset loading process follows a specific flow from file selection to loaded assets:

```mermaid
flowchart TD
    Start["User Initiates Loading"] --> LoadChoice{"Load Files or Folder?"}
    
    LoadChoice -->|"Files"| LoadFiles["LoadFiles(string[] files)"]
    LoadChoice -->|"Folder"| LoadFolder["LoadFolder(string path)"]
    
    LoadFiles --> MergeSplit1["MergeSplitAssets(path)"]
    LoadFolder --> MergeSplit2["MergeSplitAssets(path, true)"]
    
    MergeSplit1 --> ProcessSplit1["ProcessingSplitFiles(files)"]
    MergeSplit2 --> ProcessSplit2["ProcessingSplitFiles(files)"]
    
    ProcessSplit1 --> LoadMethod["Load(files)"]
    ProcessSplit2 --> LoadMethod
    
    LoadMethod --> IterateFiles["For each file"]
    
    IterateFiles --> LoadFile["LoadFile(file)"]
    LoadFile --> DetectType{"Detect File Type"}
    
    DetectType -->|"AssetsFile"| LoadAssets["LoadAssetsFile(reader)"]
    DetectType -->|"BundleFile"| LoadBundle["LoadBundleFile(reader)"]
    DetectType -->|"WebFile"| LoadWeb["LoadWebFile(reader)"]
    DetectType -->|"GZipFile"| DecompressGZ["DecompressGZip(reader)"]
    DetectType -->|"BrotliFile"| DecompressBR["DecompressBrotli(reader)"]
    DetectType -->|"ZipFile"| LoadZip["LoadZipFile(reader)"]
    
    DecompressGZ --> LoadFile
    DecompressBR --> LoadFile
    
    LoadAssets --> CheckNext{"More Files?"}
    LoadBundle --> CheckNext
    LoadWeb --> CheckNext
    LoadZip --> CheckNext
    
    CheckNext -->|"Yes"| IterateFiles
    CheckNext -->|"No"| ReadAssets["ReadAssets()"]
    
    ReadAssets --> ProcessAssets["ProcessAssets()"]
    ProcessAssets --> End["Loaded Assets Ready"]
```

The loading process can be broken down into several phases:

1. **Initialization Phase**: The user initiates loading through either `LoadFiles()` or `LoadFolder()`.

2. **File Preparation Phase**: 
   - Merge split assets using `MergeSplitAssets()`
   - Process split files with `ProcessingSplitFiles()`

3. **File Loading Phase**: For each file, `LoadFile()` is called to:
   - Detect the file type
   - Handle the file according to its type (assets, bundle, web, compressed)
   - For compressed files, decompress and reload

4. **Asset Reading Phase**: After all files are loaded, `ReadAssets()` is called to read and deserialize objects from the loaded files.

5. **Asset Processing Phase**: Finally, `ProcessAssets()` resolves references between objects and sets up object relationships.

Sources: [AssetStudio/AssetsManager.cs:24-63](), [AssetStudio/AssetsManager.cs:65-94](), [AssetStudio/ImportHelper.cs:11-52]()

## File Type Detection and Handling

The system supports various file types which are detected and processed differently:

```mermaid
flowchart TD
    Start["FileReader.CheckFileType()"] --> ReadSignature["Read File Signature"]
    
    ReadSignature --> CheckSignature{"Check Signature"}
    
    CheckSignature -->|"UnityWeb/UnityRaw/\nUnityArchive/UnityFS"| ReturnBundle["Return BundleFile"]
    CheckSignature -->|"UnityWebData1.0"| ReturnWeb["Return WebFile"]
    CheckSignature -->|"Other"| CheckMagic{"Check Magic Bytes"}
    
    CheckMagic -->|"GZip Magic"| ReturnGZip["Return GZipFile"]
    CheckMagic -->|"Brotli Magic"| ReturnBrotli["Return BrotliFile"]
    CheckMagic -->|"Zip Magic"| ReturnZip["Return ZipFile"]
    CheckMagic -->|"None of above"| CheckSerialized{"Is Serialized File?"}
    
    CheckSerialized -->|"Yes"| ReturnAssets["Return AssetsFile"]
    CheckSerialized -->|"No"| ReturnResource["Return ResourceFile"]
```

### AssetsFile Handling

For Unity serialized assets files:
1. Create a new `SerializedFile` instance
2. Read the file header and metadata
3. Read type information
4. Read object info for each object in the file
5. Add the file to the `assetsFileList`
6. Process external references to other assets files

### BundleFile Handling

For Unity bundle files:
1. Create a new `BundleFile` instance
2. Read the bundle header
3. Read blocks info and directory structure
4. Extract files from the bundle
5. For each extracted file, detect its type and process accordingly
6. If it's an assets file, load it as a `SerializedFile`

### WebFile Handling

For Unity web files:
1. Create a new `WebFile` instance
2. Read the web file header
3. Extract files from the web file
4. For each extracted file, detect its type and process accordingly
5. Process assets, bundles, or web files as needed

### Compressed File Handling

For compressed files:
1. Decompress the file using the appropriate method (`DecompressGZip`, `DecompressBrotli`)
2. Create a new `FileReader` for the decompressed data
3. Process the decompressed file according to its type

Sources: [AssetStudio/FileReader.cs:26-64](), [AssetStudio/AssetsManager.cs:96-148](), [AssetStudio/AssetsManager.cs:177-247](), [AssetStudio/ImportHelper.cs:54-80]()

## Asset Deserialization

After files are loaded, the system deserializes the binary data into C# objects:

```mermaid
flowchart TD
    Start["ReadAssets()"] --> CountObjects["Calculate Total Objects"]
    
    CountObjects --> IterateFiles["For Each SerializedFile"]
    IterateFiles --> IterateObjects["For Each ObjectInfo"]
    
    IterateObjects --> CreateReader["Create ObjectReader"]
    CreateReader --> DetermineType{"Determine Object Type"}
    
    DetermineType --> CreateObject["Create Corresponding Object"]
    CreateObject --> AddToAssetsFile["Add Object to AssetsFile"]
    
    AddToAssetsFile --> CheckMoreObjects{"More Objects?"}
    
    CheckMoreObjects -->|"Yes"| IterateObjects
    CheckMoreObjects -->|"No"| CheckMoreFiles{"More Files?"}
    
    CheckMoreFiles -->|"Yes"| IterateFiles
    CheckMoreFiles -->|"No"| End["Asset Deserialization Complete"]
```

The asset deserialization process involves:

1. For each `SerializedFile` in the `assetsFileList`:
   - For each `ObjectInfo` in the file:
     - Create an `ObjectReader` for the object
     - Determine the object type based on the class ID
     - Create the appropriate object instance (Texture2D, Mesh, GameObject, etc.)
     - Add the object to the file's object collection

2. After all objects are deserialized, process them to set up relationships:
   - Link GameObjects to their components
   - Link sprites to sprite atlases
   - Resolve other object references

This process creates a fully connected graph of objects that can be processed by the rest of the system.

Sources: [AssetStudio/AssetsManager.cs:379-501](), [AssetStudio/AssetsManager.cs:503-564]()

## External References Handling

Unity assets often reference other assets across different files. The `PPtr` (Persistent Pointer) class is used to handle these references:

```mermaid
classDiagram
    class PPtr~T~ {
        +int m_FileID
        +long m_PathID
        -SerializedFile assetsFile
        -int index
        +TryGet(out T result)
        +Set(T m_Object)
        +bool IsNull
    }
    
    class Object {
        +long m_PathID
        +SerializedFile assetsFile
    }
    
    class SerializedFile {
        +List~FileIdentifier~ m_Externals
        +List~Object~ Objects
        +Dictionary~long,Object~ ObjectsDic
    }
    
    PPtr~T~ --> Object : references
    PPtr~T~ --> SerializedFile : uses
    Object --> SerializedFile : belongs to
```

The reference resolution process works as follows:

1. If `m_FileID` is 0, the reference points to an object in the same file.
2. If `m_FileID` is positive, the reference points to an object in an external file:
   - The index in `m_Externals` is `m_FileID - 1`
   - The external file name is retrieved
   - The actual file is looked up using `assetsFileIndexCache`
3. Once the file is identified, the object with the matching `m_PathID` is retrieved.

This mechanism allows objects to reference each other across different assets files, creating a complete representation of the Unity project's object graph.

Sources: [AssetStudio/Classes/PPtr.cs:5-130]()

## Handling Unity Version Differences

The asset loading system is designed to handle different Unity versions, as the file formats and structures can change between versions:

```mermaid
flowchart TD
    Start["SerializedFile Constructor"] --> ReadHeader["Read File Header"]
    
    ReadHeader --> CheckVersion{"Check header.m_Version"}
    
    CheckVersion -->|"Version >= 9"| ReadEndianness1["Read Endianness from Header"]
    CheckVersion -->|"Version < 9"| ReadEndianness2["Read Endianness from End of Metadata"]
    
    ReadEndianness1 --> CheckLargeFiles{"Version >= 22?"}
    ReadEndianness2 --> CheckLargeFiles
    
    CheckLargeFiles -->|"Yes"| ReadLargeHeader["Read Extended Header Fields"]
    CheckLargeFiles -->|"No"| ContinueReading["Continue with Standard Header"]
    
    ReadLargeHeader --> ReadMetadata["Read Metadata"]
    ContinueReading --> ReadMetadata
    
    ReadMetadata --> CheckVersion2{"Version >= 7?"}
    
    CheckVersion2 -->|"Yes"| ReadUnityVersion["Read Unity Version"]
    CheckVersion2 -->|"No"| UseDefaultVersion["Use Default Unity Version"]
    
    ReadUnityVersion --> CheckStripped{"Is Version Stripped?"}
    UseDefaultVersion --> CheckStripped
    
    CheckStripped -->|"Yes and No SpecifyUnityVersion"| ThrowError["Throw Exception"]
    CheckStripped -->|"Yes and Has SpecifyUnityVersion"| UseSpecifiedVersion["Use SpecifyUnityVersion"]
    CheckStripped -->|"No"| ContinueLoading["Continue Loading"]
    
    UseSpecifiedVersion --> ContinueLoading
    ContinueLoading --> End["Serialized File Loaded"]
```

Key version handling approaches:

1. The system detects the `SerializedFileFormatVersion` from the file header.
2. Different processing paths are taken based on the version number.
3. If the Unity version information is stripped from the file, the user must specify a version.
4. Type information reading differs based on the Unity version.

Sources: [AssetStudio/SerializedFile.cs:34-217](), [AssetStudio/SerializedFile.cs:349-358](), [AssetStudio/SerializedFileFormatVersion.cs:9-86]()

## Summary

The Asset Loading System in AssetStudio provides a robust framework for loading and deserializing Unity assets from various file formats. It handles complex file structures, different Unity versions, compression, and cross-references between assets, enabling the rest of the application to work with fully formed object graphs.

Its modular design allows for clean separation of concerns:
- `AssetsManager` coordinates the overall loading process
- `FileReader` handles file access and type detection
- `SerializedFile`, `BundleFile`, and `WebFile` process specific Unity file formats
- `ObjectReader` deserializes binary data into typed objects
- `PPtr` resolves references between objects

This system forms the foundation of AssetStudio, enabling the extraction, preview, and export of Unity assets.

---

