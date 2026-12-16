<!-- source: DeepWiki mcp.deepwiki.com · repo electron/asar · page 5 Programmatic API · fetched 2026-11-16 -->

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asar.ts](src/asar.ts)
- [test/api-spec.js](test/api-spec.js)
- [test/filesystem-spec.js](test/filesystem-spec.js)
- [test/util/createSymlinkApp.js](test/util/createSymlinkApp.js)

</details>



This page documents the JavaScript API provided by the ASAR library for programmatically creating, inspecting, and extracting ASAR (Atom Shell ARchive) files. The API allows developers to integrate ASAR archive functionality directly into their applications and build tools.

For information about using the command line interface instead, see [Command Line Interface](#4).

## API Overview

The ASAR library provides a set of functions to work with ASAR archives that can be imported into a Node.js application:

```javascript
// CommonJS
const asar = require('@electron/asar');

// ESM
import asar from '@electron/asar';
```

## API Architecture

The following diagram illustrates the main API functions and how they relate to the internal components of the ASAR system:

```mermaid
graph TD
    subgraph "External API"
        create["createPackage()"]
        createOpts["createPackageWithOptions()"]
        createFiles["createPackageFromFiles()"]
        createStreams["createPackageFromStreams()"]
        
        stat["statFile()"]
        raw["getRawHeader()"]
        list["listPackage()"]
        
        extractF["extractFile()"]
        extractA["extractAll()"]
        
        unca["uncache()"]
        uncaAll["uncacheAll()"]
    end
    
    subgraph "Internal Components"
        filesystem["Filesystem"]
        diskOps["Disk Operations"]
        crawl["Filesystem Crawler"]
        wrap["Wrapped FS"]
    end
    
    create --> createOpts
    createOpts --> createFiles
    createFiles --> filesystem
    createStreams --> filesystem
    
    stat --> diskOps
    raw --> diskOps
    list --> diskOps
    
    extractF --> diskOps
    extractA --> diskOps
    
    unca --> diskOps
    uncaAll --> diskOps
    
    createFiles --> crawl
    filesystem --> diskOps
    diskOps --> wrap
```

Sources: [src/asar.ts:36-440]()

## Package Creation Functions

### Basic Package Creation

The simplest way to create an ASAR archive is with the `createPackage` function:

```javascript
await asar.createPackage(sourceDirectory, outputFile);
```

Parameters:
- `sourceDirectory`: Path to the directory to be archived
- `outputFile`: Path where the ASAR archive will be created

Sources: [src/asar.ts:36-38]()

### Creating Packages with Options

For more control over the archive creation process:

```javascript
await asar.createPackageWithOptions(sourceDirectory, outputFile, options);
```

The `options` parameter is an object with the following properties:

| Option | Type | Description |
|--------|------|-------------|
| `dot` | boolean | Whether to include dot files (defaults to true) |
| `globOptions` | object | Options passed to the glob module |
| `ordering` | string | Path to a file specifying file order in the archive |
| `pattern` | string | Glob pattern for files to include (defaults to '/**/*') |
| `transform` | function | Function to transform file contents |
| `unpack` | string | Pattern for files to exclude from the archive |
| `unpackDir` | string | Pattern for directories to exclude from the archive |

Sources: [src/asar.ts:40-55](), [src/asar.ts:57-65]()

### Creating Packages from Specific Files

To create an archive with specific files:

```javascript
await asar.createPackageFromFiles(
  sourceDirectory, 
  outputFile, 
  filenames, 
  metadata, 
  options
);
```

Parameters:
- `sourceDirectory`: Base path for the archive
- `outputFile`: Path where the ASAR archive will be created
- `filenames`: Array of file paths relative to the source directory
- `metadata`: (Optional) Object with file metadata
- `options`: (Optional) Creation options as described above

Sources: [src/asar.ts:76-216]()

### Creating Packages from Streams

For advanced use cases, create an archive from streams:

```javascript
await asar.createPackageFromStreams(outputFile, streams);
```

The `streams` parameter is an array of objects representing files, directories, or symlinks:

```javascript
const streams = [
  {
    path: 'file.txt',           // Path in the archive
    type: 'file',               // 'file', 'directory', or 'link'
    streamGenerator: () => fs.createReadStream('/path/to/file.txt'),
    unpacked: false,            // Whether to unpack this file
    stat: fs.statSync('/path/to/file.txt')
  },
  {
    path: 'directory',
    type: 'directory',
    unpacked: false
  }
];
```

Sources: [src/asar.ts:218-317]()

### Package Creation Flow

The following diagram illustrates the process of creating an ASAR package:

```mermaid
flowchart TD
    Start["createPackage(src, dest)"]
    WithOpts["createPackageWithOptions"]
    Crawl["crawlFilesystem"]
    FromFiles["createPackageFromFiles"]
    
    InitFS["Initialize Filesystem"]
    
    subgraph "Process Files"
        ProcessFile["Process next file"]
        CheckType{"File Type?"}
        InsertDir["insertDirectory"]
        InsertFile["insertFile"]
        InsertLink["insertLink"]
        CheckUnpack{"Should Unpack?"}
        AddToUnpacked["Add to unpacked files"]
    end
    
    WriteFS["writeFilesystem"]
    
    Start --> WithOpts
    WithOpts --> Crawl
    Crawl --> FromFiles
    FromFiles --> InitFS
    
    InitFS --> ProcessFile
    
    ProcessFile --> CheckType
    CheckType -->|"Directory"| InsertDir
    CheckType -->|"File"| CheckUnpack
    CheckType -->|"Symlink"| InsertLink
    
    CheckUnpack -->|"Yes"| AddToUnpacked
    CheckUnpack -->|"No"| InsertFile
    AddToUnpacked --> InsertFile
    
    InsertDir --> ProcessFile
    InsertFile --> ProcessFile
    InsertLink --> ProcessFile
    
    ProcessFile -->|"All files processed"| WriteFS
```

Sources: [src/asar.ts:76-216]()

## Package Inspection Functions

### Listing Files

To list all files in an archive:

```javascript
const files = asar.listPackage(archivePath, options);
```

Parameters:
- `archivePath`: Path to the ASAR archive
- `options`: (Optional) Object with listing options
  - `isPack`: Boolean indicating whether to include unpacked files

Returns an array of file paths relative to the archive root.

Sources: [src/asar.ts:332-338]()

### Getting File Information

To get information about a specific file in an archive:

```javascript
const fileInfo = asar.statFile(archivePath, filename, followLinks);
```

Parameters:
- `archivePath`: Path to the ASAR archive
- `filename`: Path to the file within the archive
- `followLinks`: (Optional) Whether to follow symlinks (defaults to true)

Returns an object with file metadata such as size, offset, and executable flag.

Sources: [src/asar.ts:319-326]()

### Reading Raw Header

To get the raw header of an archive:

```javascript
const header = asar.getRawHeader(archivePath);
```

Returns the raw buffer containing the header of the ASAR archive.

Sources: [src/asar.ts:328-330]()

## Package Extraction Functions

### Extracting a Single File

To extract a single file from an archive:

```javascript
const content = asar.extractFile(archivePath, filename, followLinks);
```

Parameters:
- `archivePath`: Path to the ASAR archive
- `filename`: Path to the file within the archive
- `followLinks`: (Optional) Whether to follow symlinks (defaults to true)

Returns a buffer containing the file contents.

Sources: [src/asar.ts:340-347]()

### Extracting All Files

To extract all files from an archive:

```javascript
asar.extractAll(archivePath, destinationDirectory);
```

Parameters:
- `archivePath`: Path to the ASAR archive
- `destinationDirectory`: Directory where files will be extracted

Sources: [src/asar.ts:349-406]()

### Extraction Process

The following diagram illustrates the process of extracting files from an ASAR archive:

```mermaid
flowchart TD
    Start["extractAll(archivePath, dest)"]
    ReadFS["readFilesystemSync"]
    ListFiles["listFiles"]
    CreateDest["Create Destination Directory"]
    
    subgraph "For Each File"
        GetFile["getFile (with followLinks)"]
        CheckType{"Entry Type?"}
        MakeDir["Create Directory (mkdirpSync)"]
        HandleLink["Create Symlink (symlinkSync)"]
        ExtractFile["readFileSync"]
        WriteFile["writeFileSync"]
        SetExec{"Is Executable?"}
        Chmod["Set permissions (chmodSync)"]
    end
    
    Start --> ReadFS
    ReadFS --> ListFiles
    ListFiles --> CreateDest
    CreateDest --> GetFile
    
    GetFile --> CheckType
    CheckType -->|"Directory"| MakeDir
    CheckType -->|"Symlink"| HandleLink
    CheckType -->|"File"| ExtractFile
    
    ExtractFile --> WriteFile
    WriteFile --> SetExec
    SetExec -->|"Yes"| Chmod
    
    MakeDir --> GetFile
    HandleLink --> GetFile
    Chmod --> GetFile
    SetExec -->|"No"| GetFile
```

Sources: [src/asar.ts:349-406]()

## Cache Management Functions

### Uncaching a Single Archive

To remove a specific archive from the cache:

```javascript
asar.uncache(archivePath);
```

This is useful to free memory or ensure the latest version of an archive is used.

Sources: [src/asar.ts:408-410]()

### Uncaching All Archives

To clear all cached archives:

```javascript
asar.uncacheAll();
```

Sources: [src/asar.ts:412-414]()

## Advanced Features

### File Ordering

The order of files in an ASAR archive can impact performance. The `ordering` option allows specifying the exact order of files:

```javascript
await asar.createPackageWithOptions(src, dest, {
  ordering: 'ordering.txt'
});
```

The ordering file should contain one file path per line, relative to the source directory. The file format supports:
- Plain paths: `path/to/file.js`
- Paths with prefixes: `:path/to/file.js` or `prefix:path/to/file.js`

Sources: [src/asar.ts:95-137]()

### Unpacking Files

Some files may need to be accessed directly from the filesystem. The `unpack` and `unpackDir` options allow specifying files to be stored alongside the archive:

```javascript
await asar.createPackageWithOptions(src, dest, {
  // Unpack all .node files
  unpack: '*.node',
  // Unpack the entire node_modules directory
  unpackDir: 'node_modules'
});
```

Unpacked files are stored in a directory named `[archive-name].asar.unpacked`.

Sources: [src/asar.ts:151-164]()

### File Transformations

The `transform` option allows modifying files as they're added to the archive:

```javascript
await asar.createPackageWithOptions(src, dest, {
  transform: function(filePath) {
    if (filePath.endsWith('.js')) {
      return someTransformStream;
    }
    return undefined; // No transformation
  }
});
```

The transform function takes a file path and should return:
- A transform stream (instance of `stream.Transform`)
- `undefined` to use the file as-is

Sources: [src/asar.ts:40-55]()

### Symlink Handling

ASAR archives can include symlinks with platform-specific considerations:

- On Windows, symlinks are extracted as regular files
- On Unix-like systems, symlinks are preserved

The `followLinks` parameter in `statFile` and `extractFile` controls whether symlinks should be followed.

Sources: [src/asar.ts:351-386](), [test/util/createSymlinkApp.js:1-47]()

## Type Definitions

The ASAR library exports several TypeScript types and interfaces:

| Type | Description |
|------|-------------|
| `CreateOptions` | Options for creating packages |
| `ListOptions` | Options for listing files |
| `AsarStream` | Base type for streams in `createPackageFromStreams` |
| `AsarDirectory` | Directory entry for `createPackageFromStreams` |
| `AsarFileStream` | File entry for `createPackageFromStreams` |
| `AsarSymlinkStream` | Symlink entry for `createPackageFromStreams` |

Sources: [src/asar.ts:40-244]()

For additional details on advanced features and options, see [Advanced Features](#5.2).

## Example Usage

Here's an example showing how to create an ASAR package with various options:

```javascript
const asar = require('@electron/asar');
const path = require('path');

async function createAppPackage() {
  // Create a basic package
  await asar.createPackage('./app', './app.asar');
  
  // Create a package with options
  await asar.createPackageWithOptions('./app', './app-custom.asar', {
    // Include hidden files
    dot: true,
    // Unpack native modules
    unpack: '*.node',
    // Keep node_modules outside the archive
    unpackDir: 'node_modules',
    // Custom ordering for faster startup
    ordering: './ordering.txt'
  });
  
  // List files in the package
  const files = asar.listPackage('./app.asar');
  console.log('Files in package:', files);
  
  // Extract a specific file
  const configContent = asar.extractFile('./app.asar', 'config.json');
  console.log('Config:', JSON.parse(configContent));
  
  // Extract the entire package
  asar.extractAll('./app.asar', './extracted-app');
}

createAppPackage().catch(console.error);
```

Sources: [test/api-spec.js:27-31](), [test/api-spec.js:38-49](), [test/api-spec.js:71-75](), [test/api-spec.js:83-88](), [test/api-spec.js:100-102]()

---

