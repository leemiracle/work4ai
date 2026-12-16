<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 3 File Parsers · fetched 2026-11-16 -->

# File Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fileParsers/fileParser.ts](src/fileParsers/fileParser.ts)
- [src/fileParsers/fileParserRouter.ts](src/fileParsers/fileParserRouter.ts)

</details>



The File Parser subsystem is the first stage of the `react-native-decompiler` pipeline. Its primary responsibility is to ingest raw input—whether it be a single JavaScript bundle, a directory of files extracted from an APK/IPA, or a cached session—and transform it into an array of `Module` objects that the rest of the tool can process.

## The FileParser Interface

All ingestion logic is encapsulated within classes implementing the `FileParser` interface [src/fileParsers/fileParser.ts:19-31](). This interface ensures that the system can polymorphically handle various bundle formats (Metro, Webpack, etc.) and input structures (single files vs. folders).

The interface defines two primary methods:
1.  `canParse(args: CmdArgs)`: A heuristic check to determine if the input provided in the command-line arguments matches the format expected by the parser [src/fileParsers/fileParser.ts:24-24]().
2.  `parse(args: CmdArgs)`: The execution logic that reads the files, extracts module definitions, and returns a `Module[]` [src/fileParsers/fileParser.ts:30-30]().

### Parser Selection Strategy

The system uses the **Strategy Pattern** via the `FileParserRouter` class to determine which parser to use for a given input [src/fileParsers/fileParserRouter.ts:28-45]().

**Parser Resolution Flow**

```mermaid
graph TD
  A["CLI Entry Point"] --> B["FileParserRouter.route(args)"]
  B --> C{"Check canParse()"}
  C -- "CacheParser" --> D["parse() via Cache"]
  C -- "ReactNativeSingleParser" --> E["parse() Single JS Bundle"]
  C -- "ReactNativeFolderParser" --> F["parse() Extracted Folder"]
  C -- "WebpackSingleParser" --> G["parse() Webpack Bundle"]
  C -- "WebpackFolderParser" --> H["parse() Webpack Assets"]
  D & E & F & G & H --> I["Array of Module Objects"]
  I --> J["Main Decompiler Pipeline"]
```
Sources: [src/fileParsers/fileParserRouter.ts:29-43](), [src/fileParsers/fileParser.ts:19-31]()

## FileParserRouter Implementation

The `FileParserRouter` maintains an ordered list of available parsers [src/fileParsers/fileParserRouter.ts:29-35](). When `route()` is called, it executes the `canParse` check for every parser in parallel and selects the first one that returns `true` [src/fileParsers/fileParserRouter.ts:37-39]().

| Parser Class | Input Type | Format Targeted |
| :--- | :--- | :--- |
| `CacheParser` | `.cache` file | Internal tool cache (Aggressive Cache) |
| `ReactNativeSingleParser` | `.js` / `.bundle` | Single-file Metro Bundler output |
| `ReactNativeFolderParser` | Directory | Extracted assets from APK/IPA |
| `WebpackSingleParser` | `.js` | Single-file Webpack bundle |
| `WebpackFolderParser` | Directory | Multiple Webpack chunks/assets |

Sources: [src/fileParsers/fileParserRouter.ts:29-35]()

## Supported Formats

The tool currently supports two major bundler ecosystems. Each has specific logic for identifying module boundaries and extracting dependencies.

### React Native Bundle Parsers
These parsers focus on the Metro Bundler format. They look for the `__d` (define) function calls typically found in React Native apps. They handle the extraction of module IDs and the mapping of numeric dependencies.

For details, see [React Native Bundle Parsers](#3.1).

### Webpack Bundle Parsers
These parsers handle standard Webpack bundles, including entry points (often starting with `!function(e)`) and lazy-loaded chunks (typically identified by `window.webpackJsonp` or similar signatures).

For details, see [Webpack Bundle Parsers](#3.2).

### Caching System
While technically a parser, the `CacheParser` is a specialized implementation that bypasses the standard extraction logic. If a valid `.cache` file exists and the `--aggressiveCache` flag is used, this parser restores the `Module` objects directly from the previous session's serialized state.

For details, see [Caching System](#2.3).

## Data Flow: From Files to Modules

The following diagram illustrates how the `FileParserRouter` bridges the "Natural Language Space" (user intent/files) to the "Code Entity Space" (`Module` objects).

**Ingestion Pipeline Mapping**

```mermaid
graph LR
  subgraph "Natural Language Space (Input)"
    Input["'index.android.bundle'"]
    Folder["'assets/bin/'"]
  end

  subgraph "FileParserRouter (Strategy Selection)"
    Router["FileParserRouter"]
    RNSingle["ReactNativeSingleParser"]
    RNFolder["ReactNativeFolderParser"]
  end

  subgraph "Code Entity Space (Output)"
    M1["Module (ID: 0)"]
    M2["Module (ID: 1)"]
    M3["Module (ID: n)"]
  end

  Input --> Router
  Folder --> Router
  Router -- "matches file" --> RNSingle
  Router -- "matches dir" --> RNFolder
  RNSingle -- "extracts" --> M1
  RNFolder -- "extracts" --> M2
  RNFolder -- "extracts" --> M3
```
Sources: [src/fileParsers/fileParserRouter.ts:28-45](), [src/fileParsers/fileParser.ts:19-31]()

---

