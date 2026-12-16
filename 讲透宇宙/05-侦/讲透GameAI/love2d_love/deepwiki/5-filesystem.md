<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 5 Filesystem · fetched 2026-11-12 -->

# Filesystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/filesystem/File.cpp
- src/modules/filesystem/File.h
- src/modules/filesystem/Filesystem.cpp
- src/modules/filesystem/Filesystem.h
- src/modules/filesystem/NativeFile.cpp
- src/modules/filesystem/NativeFile.h
- src/modules/filesystem/physfs/File.cpp
- src/modules/filesystem/physfs/File.h
- src/modules/filesystem/physfs/Filesystem.cpp
- src/modules/filesystem/physfs/Filesystem.h
- src/modules/filesystem/wrap_File.cpp
- src/modules/filesystem/wrap_Filesystem.cpp
- src/modules/filesystem/wrap_Filesystem.h

</details>



The Filesystem module in LÖVE provides an interface for accessing, reading, and writing files within LÖVE games. It abstracts the underlying operating system's file operations and provides a secure sandbox for file access. The module uses the PhysicsFS (PhysFS) library to create a virtual file system that can mount various sources including directories, zip archives, and the game's own .love file.

For information about file-specific operations like reading, writing, and seeking within files, see the File API documentation.

## Architecture

The Filesystem module is a core part of LÖVE's architecture that bridges between the Lua game code and the underlying platform's file system capabilities.

```mermaid
classDiagram
    class Filesystem {
        <<Interface>>
        +init(arg0)
        +setIdentity(ident, appendToPath)
        +mount(archive, mountpoint, appendToPath)
        +read(filename, size)
        +write(filename, data, size)
        +getInfo(filepath)
        +getDirectoryItems(dir)
    }
    
    class PhysFSFilesystem {
        -saveIdentity: string
        -gameSource: string
        -fused: bool
        -requirePath: vector~string~
        +init(arg0)
        +setIdentity(ident, appendToPath)
        +setupWriteDirectory()
        +getFullCommonPath(path)
    }
    
    class File {
        <<Interface>>
        +open(mode)
        +close()
        +read(size)
        +write(data, size)
        +flush()
        +getMode()
    }
    
    class PhysFSFile {
        -filename: string
        -file: PHYSFS_File*
        -mode: Mode
        -bufferMode: BufferMode
        +open(mode)
        +read(size)
        +write(data, size)
    }
    
    class NativeFile {
        -filename: string
        -file: SDL_IOStream*
        -buffer: int8*
        +open(mode)
        +read(size)
        +write(data, size)
    }
    
    Filesystem <|-- PhysFSFilesystem
    File <|-- PhysFSFile
    File <|-- NativeFile
    Filesystem ..> File : creates
```

Sources: [src/modules/filesystem/Filesystem.h:60-338](), [src/modules/filesystem/physfs/Filesystem.h:39-143](), [src/modules/filesystem/File.h:44-160](), [src/modules/filesystem/physfs/File.h:41-91](), [src/modules/filesystem/NativeFile.h:38-89]()

## Virtual File System

The Filesystem module creates a virtual file system that abstracts the real file system. This allows games to:

1. Access files inside their .love package
2. Read/write files in the save directory
3. Mount additional archives or directories
4. Access various system directories in a platform-independent way

```mermaid
flowchart TD
    subgraph "Virtual File System"
        VFS["PhysFS Virtual File System"]
        MountPoints["Mount Points"]
        GameSource["Game Source (.love)"]
        SaveDir["Save Directory"]
        ExtraArchives["Extra Archives"]
    end
    
    subgraph "Physical Storage"
        LoveFile[".love File / Game Directory"]
        UserAppdata["User Appdata Directory"]
        ArchiveFiles["Zip/Archive Files"]
        ExternalDirs["External Directories"]
    end
    
    Game["Lua Game Code"] --> VFS
    VFS --> GameSource
    VFS --> SaveDir
    VFS --> ExtraArchives
    
    GameSource --> LoveFile
    SaveDir --> UserAppdata
    ExtraArchives --> ArchiveFiles
    ExtraArchives --> ExternalDirs
    
    MountPoints -.-> GameSource
    MountPoints -.-> SaveDir
    MountPoints -.-> ExtraArchives
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:109-128](), [src/modules/filesystem/physfs/Filesystem.cpp:377-418]()

## Key Concepts

### Identity

The identity is a string used to identify the game. It is used to create a subdirectory in the appropriate application data folder where the game can write files safely.

```mermaid
flowchart LR
    setIdentity["setIdentity(ident, appendToPath)"] --> SaveDir["Save Directory Creation"]
    SaveDir --> AppDataDir["System Appdata Directory"]
    
    subgraph "Common Paths"
        AppDataDir --> |"identity subfolder"| FinalSaveDir["Game's Save Directory"]
        AppDataDir --> |"if fused is true"| FusedDir["identity directly under AppData"]
        AppDataDir --> |"if not fused"| NonFusedDir["LOVE_APPDATA_FOLDER/identity"]
    end
    
    FinalSaveDir --> WriteDir["Write Directory for File Operations"]
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:181-214](), [src/modules/filesystem/physfs/Filesystem.cpp:581-618]()

### Source

The source is the location of the game's files. It can be a directory or a .love file. The source is mounted at the root of the virtual file system.

```mermaid
flowchart LR
    setSource["setSource(source)"] --> MountSource["Mount Source at Root"]
    MountSource --> |"Directory"| SourceDir["Directory Path"]
    MountSource --> |".love file"| LoveFile[".love Archive"]
    MountSource --> |"Fused executable"| FusedExe["Executable with Appended .love"]
    
    SourceDir & LoveFile & FusedExe --> FileAccess["File Access via Virtual FS"]
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:259-349]()

### Mounting

Mounting allows you to add directories or archives to the virtual file system.

```mermaid
flowchart TD
    subgraph "Mounting Methods"
        mount["mount(archive, mountpoint, appendToPath)"]
        mountFullPath["mountFullPath(archive, mountpoint, permissions, appendToPath)"]
        mountCommonPath["mountCommonPath(path, mountpoint, permissions, appendToPath)"]
    end
    
    mount & mountFullPath & mountCommonPath --> PhysFS["PHYSFS_mount()"]
    
    PhysFS --> VirtualFS["Virtual File System"]
    
    VirtualFS --> |"mountpoint/"| MountedLocation["Mounted Files and Directories"]
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:377-480]()

## Common Paths

The Filesystem module provides access to several common paths that are useful for games:

| Common Path Constant | Description | Platform Example |
|----------------------|-------------|-----------------|
| `COMMONPATH_APP_SAVEDIR` | The directory where the game can save files | `C:/Users/Username/AppData/Roaming/LOVE/GameName` (Windows) |
| `COMMONPATH_APP_DOCUMENTS` | Application-specific documents directory | `~/Documents/LOVE/GameName` (macOS) |
| `COMMONPATH_USER_HOME` | User's home directory | `C:/Users/Username` (Windows) |
| `COMMONPATH_USER_APPDATA` | User's application data directory | `C:/Users/Username/AppData/Roaming` (Windows) |
| `COMMONPATH_USER_DESKTOP` | User's desktop directory | `~/Desktop` (macOS) |
| `COMMONPATH_USER_DOCUMENTS` | User's documents directory | `~/Documents` (Linux) |

Sources: [src/modules/filesystem/Filesystem.h:74-83](), [src/modules/filesystem/Filesystem.cpp:243-251](), [src/modules/filesystem/physfs/Filesystem.cpp:581-744]()

## File Operations

### Reading and Writing Files

The Filesystem module provides high-level functions for reading from and writing to files:

```mermaid
flowchart TD
    subgraph "High-Level Operations"
        read["read(filename, size)"]
        write["write(filename, data, size)"]
        append["append(filename, data, size)"]
    end
    
    subgraph "File Object Operations"
        openFile["openFile(filename, mode)"]
        fileRead["file:read(size)"]
        fileWrite["file:write(data, size)"]
        fileClose["file:close()"]
    end
    
    read --> |"Creates temporary File"| tempFile1["File(filename, MODE_READ)"]
    write --> |"Creates temporary File"| tempFile2["File(filename, MODE_WRITE)"]
    append --> |"Creates temporary File"| tempFile3["File(filename, MODE_APPEND)"]
    
    openFile --> |"Returns"| File
    
    tempFile1 & File --> fileRead
    tempFile2 & tempFile3 & File --> fileWrite
    tempFile1 & tempFile2 & tempFile3 & File --> fileClose
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:892-924](), [src/modules/filesystem/physfs/File.cpp:189-223]()

### File Information

```mermaid
flowchart LR
    getInfo["getInfo(filepath)"] --> PHYSFS_stat["PHYSFS_stat()"]
    
    PHYSFS_stat --> |"Returns"| Info["Info Structure"]
    
    Info --> size["size: int64"]
    Info --> modtime["modtime: int64"]
    Info --> readonly["readonly: bool"]
    Info --> type["type: FileType"]
    
    type --> |"Can be"| FileTypes["FILETYPE_FILE, FILETYPE_DIRECTORY, FILETYPE_SYMLINK, FILETYPE_OTHER"]
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:829-852](), [src/modules/filesystem/Filesystem.h:100-107]()

## Initialization and Setup

The Filesystem module must be initialized before use, and typically the game's identity and source need to be set:

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant FS as "Filesystem Module"
    participant PhysFS as "PhysFS Library"
    participant OS as "Operating System"
    
    Game->>FS: init(arg0)
    FS->>PhysFS: PHYSFS_init(arg0)
    PhysFS->>OS: Initialize file system access
    
    Game->>FS: setIdentity("mygame")
    FS->>FS: Determine save directory path
    
    Game->>FS: setSource("path/to/game.love")
    FS->>PhysFS: PHYSFS_mount(source, NULL, 1)
    
    Note over Game,OS: Game can now read files from source and write to save directory
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:153-164](), [src/modules/filesystem/physfs/Filesystem.cpp:181-214](), [src/modules/filesystem/physfs/Filesystem.cpp:259-349]()

## Platform-Specific Behaviors

The Filesystem module handles platform-specific differences, providing a consistent API across all supported platforms:

| Platform | Save Directory Location | User Directory | Application Data |
|----------|-------------------------|----------------|------------------|
| Windows | `%APPDATA%\LOVE\Identity` | `C:/Users/Username` | `%APPDATA%` |
| macOS | `~/Library/Application Support/LOVE/Identity` | `~` | `~/Library/Application Support` |
| Linux | `~/.local/share/love/Identity` | `~` | `~/.local/share` |
| Android | External or internal storage path | `/sdcard` | App-specific storage |
| iOS | App sandbox | App sandbox | App sandbox |

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:620-742]()

## Lua Integration

The Filesystem module provides special functionality for Lua integration, including custom loaders for the `require` function:

```mermaid
flowchart TD
    require["require('module')"] --> loveLoader["love.filesystem custom loader"]
    
    loveLoader --> searchPath["Search in require path"]
    searchPath --> |"Found module"| load["Load module"]
    searchPath --> |"Not found"| nextLoader["Try next loader"]
    
    load --> executeModule["Execute module code"]
    
    subgraph "Require Path"
        defaultPaths["?.lua;?/init.lua"]
        customPaths["Custom paths set with setRequirePath()"]
    end
    
    searchPath -.-> defaultPaths
    searchPath -.-> customPaths
```

Sources: [src/modules/filesystem/wrap_Filesystem.cpp:897-929](), [src/modules/filesystem/physfs/Filesystem.cpp:962-967]()

## Best Practices

### Security Considerations

- Always use relative paths within the virtual filesystem
- Use the `write` directory for saving user data
- Don't allow arbitrary mounting of external directories
- Remember that the save directory is typically per-user, not per-machine

### Performance Tips

- Use buffered file operations for better performance
- Consider using `FileData` for small files that are read frequently
- Mount archives instead of individual files when possible
- Be careful with large directory listings as they can be slow

## Conclusion

The Filesystem module in LÖVE provides a powerful, cross-platform interface for file operations. It abstracts away platform-specific details while providing robust features like virtual file system mounting, sandboxed file access, and integration with Lua's module system. Understanding the concepts of identity, source, and mounting is key to effectively using the filesystem in LÖVE games.

---

