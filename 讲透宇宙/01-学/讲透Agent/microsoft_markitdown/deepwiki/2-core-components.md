<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · page 2 Core Components · fetched 2026-11-13 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/__init__.py](packages/markitdown/src/markitdown/__init__.py)
- [packages/markitdown/src/markitdown/_exceptions.py](packages/markitdown/src/markitdown/_exceptions.py)
- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)

</details>



## Purpose and Scope

This document provides an overview of the core components that comprise the MarkItDown system. These components form the foundational layer responsible for orchestrating document conversion, managing converter registration, handling file type detection, and processing various input sources.

The core components covered include:
- The `MarkItDown` orchestrator class [packages/markitdown/src/markitdown/_markitdown.py:94-96]()
- `StreamInfo` metadata handling [packages/markitdown/src/markitdown/_stream_info.py:6-19]()
- Converter registry and priority system [packages/markitdown/src/markitdown/_markitdown.py:54-60]()
- Exception hierarchy [packages/markitdown/src/markitdown/_exceptions.py:11-77]()
- URI handling utilities [packages/markitdown/src/markitdown/_uri_utils.py:1-38]()
- Plugin loading system [packages/markitdown/src/markitdown/_markitdown.py:66-83]()

For details on specific converters and their implementations, see [Conversion System](#3). For deployment and integration patterns, see [Integration and Deployment](#5).

## Core Component Architecture

The MarkItDown system is organized around several key components that work together to convert documents to Markdown. The following diagram shows the primary components and their relationships:

**System Architecture Overview**
```mermaid
graph TB
    subgraph "markitdown/_markitdown.py"
        MarkItDown["MarkItDown class<br/>lines 94-784"]
        ConverterRegistration["ConverterRegistration<br/>dataclass lines 86-92"]
        PluginLoader["_load_plugins()<br/>lines 66-83"]
    end
    
    subgraph "markitdown/_stream_info.py"
        StreamInfo["StreamInfo<br/>dataclass"]
    end
    
    subgraph "markitdown/_base_converter.py"
        DocumentConverter["DocumentConverter<br/>abstract base class"]
        DocumentConverterResult["DocumentConverterResult<br/>dataclass"]
    end
    
    subgraph "markitdown/_exceptions.py"
        Exceptions["Exception Hierarchy<br/>MarkItDownException<br/>FileConversionException<br/>UnsupportedFormatException"]
    end
    
    subgraph "markitdown/_uri_utils.py"
        UriUtils["URI Utilities<br/>parse_data_uri()<br/>file_uri_to_path()"]
    end
    
    subgraph "External Dependencies"
        Magika["magika<br/>ML-based file detection"]
        CharsetNormalizer["charset_normalizer<br/>encoding detection"]
    end
    
    MarkItDown -->|"manages list of"| ConverterRegistration
    MarkItDown -->|"uses"| StreamInfo
    MarkItDown -->|"raises"| Exceptions
    MarkItDown -->|"uses"| UriUtils
    MarkItDown -->|"loads via"| PluginLoader
    MarkItDown -->|"identifies files with"| Magika
    MarkItDown -->|"detects encoding with"| CharsetNormalizer
    
    ConverterRegistration -->|"wraps"| DocumentConverter
    DocumentConverter -->|"produces"| DocumentConverterResult
```
Sources: [packages/markitdown/src/markitdown/_markitdown.py:1-784](), [packages/markitdown/src/markitdown/_base_converter.py:1-45](), [packages/markitdown/src/markitdown/_stream_info.py:1-33]()

## The MarkItDown Orchestrator

The `MarkItDown` class serves as the main orchestrator for the conversion system. It manages the converter registry, handles various input sources (local files, streams, URIs), and coordinates file type detection [packages/markitdown/src/markitdown/_markitdown.py:94-140]().

### Initialization and Configuration

The `MarkItDown` class is initialized with optional parameters for enabling built-in converters and plugins:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_builtins` | `Union[None, bool]` | `None` (treated as `True`) | Enable built-in converters [packages/markitdown/src/markitdown/_markitdown.py:133-136]() |
| `enable_plugins` | `Union[None, bool]` | `None` (treated as `False`) | Enable plugin converters [packages/markitdown/src/markitdown/_markitdown.py:138-139]() |
| Additional kwargs | Various | - | Configuration for LLM client, Azure services, exiftool path, etc. [packages/markitdown/src/markitdown/_markitdown.py:149-153]() |

When built-ins are enabled via `enable_builtins()` [packages/markitdown/src/markitdown/_markitdown.py:141-230](), the orchestrator:
1. Initializes service integrations like `llm_client` and `exiftool_path` [packages/markitdown/src/markitdown/_markitdown.py:149-178]().
2. Registers all built-in converters (e.g., `PdfConverter`, `DocxConverter`) with appropriate priorities [packages/markitdown/src/markitdown/_markitdown.py:182-226]().

### Conversion Entry Points

The `MarkItDown` class provides multiple entry points for conversion, all routing through the internal `_convert()` method:

**Conversion Entry Point Routing**
```mermaid
graph LR
    convert["convert()<br/>lines 252-300"]
    convert_local["convert_local()<br/>lines 302-337"]
    convert_stream["convert_stream()<br/>lines 339-384"]
    convert_uri["convert_uri()<br/>lines 405-464"]
    convert_response["convert_response()<br/>lines 466-536"]
    _convert["_convert()<br/>lines 538-631"]
    
    convert -->|"str path"| convert_local
    convert -->|"Path"| convert_local
    convert -->|"URI string"| convert_uri
    convert -->|"requests.Response"| convert_response
    convert -->|"BinaryIO"| convert_stream
    
    convert_local --> _convert
    convert_stream --> _convert
    convert_uri --> convert_response
    convert_uri --> convert_local
    convert_uri --> convert_stream
    convert_response --> _convert
```
Sources: [packages/markitdown/src/markitdown/_markitdown.py:252-536]()

For detailed information on the `MarkItDown` class methods and usage patterns, see [MarkItDown Class](#2.1).

## Stream Information and File Detection

The `StreamInfo` dataclass serves as a metadata container for file streams [packages/markitdown/src/markitdown/_stream_info.py:6-18](). It stores:

- `mimetype`: MIME type of the content [packages/markitdown/src/markitdown/_stream_info.py:11]()
- `charset`: Character encoding [packages/markitdown/src/markitdown/_stream_info.py:13]()
- `extension`: File extension (with leading dot) [packages/markitdown/src/markitdown/_stream_info.py:12]()
- `filename`: Full filename [packages/markitdown/src/markitdown/_stream_info.py:14]()
- `local_path`: Path to local file [packages/markitdown/src/markitdown/_stream_info.py:17]()
- `url`: URL or URI of the source [packages/markitdown/src/markitdown/_stream_info.py:18]()

### File Type Detection Pipeline

File type detection uses a multi-layered approach combining multiple sources of information:

**File Detection Pipeline**
```mermaid
flowchart TD
    Input["Input Source<br/>Path/Stream/URI"]
    
    BaseGuess["Base StreamInfo<br/>from source metadata"]
    
    Input --> BaseGuess
    
    subgraph "Enhancement Phase"
        ExtToMime["Extension to MIME<br/>mimetypes.guess_type()<br/>lines 686-690"]
        MimeToExt["MIME to Extension<br/>mimetypes.guess_all_extensions()<br/>lines 693-696"]
    end
    
    BaseGuess --> ExtToMime
    BaseGuess --> MimeToExt
    
    subgraph "Content Analysis"
        Magika["magika.identify_stream()<br/>ML-based detection<br/>line 701"]
        CharsetDet["charset_normalizer<br/>encoding detection<br/>lines 706-712"]
    end
    
    ExtToMime --> Magika
    MimeToExt --> Magika
    Magika --> CharsetDet
    
    Compat{"Compatible with<br/>base guess?<br/>lines 719-738"}
    
    CharsetDet --> Compat
    
    Compat -->|"Yes"| SingleGuess["Single merged<br/>StreamInfo"]
    Compat -->|"No"| MultiGuess["Multiple StreamInfo<br/>guesses"]
    
    SingleGuess --> Output["List of StreamInfo<br/>guesses"]
    MultiGuess --> Output
```
Sources: [packages/markitdown/src/markitdown/_markitdown.py:673-772]()

The `_get_stream_info_guesses()` method [packages/markitdown/src/markitdown/_markitdown.py:673-772]() coordinates this detection process, producing a prioritized list of `StreamInfo` guesses.

For more details on stream handling, see [Stream Handling and File Detection](#2.2).

## Converter Registry and Priority System

The converter registry manages the selection and ordering of document converters. Each converter is wrapped in a `ConverterRegistration` dataclass [packages/markitdown/src/markitdown/_markitdown.py:86-92]().

### Priority Constants

Two priority constants define the ordering [packages/markitdown/src/markitdown/_markitdown.py:54-60]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `PRIORITY_SPECIFIC_FILE_FORMAT` | 0.0 | Specific format converters (DOCX, PDF, etc.) |
| `PRIORITY_GENERIC_FILE_FORMAT` | 10.0 | Generic/catch-all converters (PlainText, HTML, ZIP) |

Lower priority values are tried first, so specific converters take precedence over generic ones [packages/markitdown/src/markitdown/_markitdown.py:549]().

### Registration and Selection Process

**Converter Selection Logic**
```mermaid
flowchart TD
    Register["register_converter()<br/>lines 641-671"]
    
    Register --> Insert["Insert at position 0<br/>with priority<br/>_converters list"]
    
    Convert["_convert() called"]
    
    Convert --> Sort["Sort _converters<br/>by priority<br/>stable sort line 549"]
    
    subgraph "Iteration"
        ForGuess["For each StreamInfo guess<br/>line 554"]
        ForConv["For each converter<br/>in sorted order line 555"]
        
        Accepts{"converter.accepts()<br/>line 594"}
        
        TryConvert["converter.convert()<br/>line 606"]
        
        Success{"Success?"}
        
        ForGuess --> ForConv
        ForConv --> Accepts
        Accepts -->|"True"| TryConvert
        Accepts -->|"False"| ForConv
        TryConvert --> Success
        Success -->|"Yes"| Return["Return result"]
        Success -->|"No"| Record["Record failed attempt<br/>lines 608-612"]
        Record --> ForConv
    end
    
    ForConv -->|"No more converters"| ForGuess
    ForGuess -->|"No more guesses"| RaiseException["Raise exception<br/>lines 625-631"]
```
Sources: [packages/markitdown/src/markitdown/_markitdown.py:538-631]()

For details on the plugin system, see [Plugin System](#4).

## Exception Handling

The exception hierarchy provides structured error reporting for conversion failures. The core exceptions defined in `_exceptions.py` include:

- `MarkItDownException`: Base exception class [packages/markitdown/src/markitdown/_exceptions.py:11-16]().
- `MissingDependencyException`: Thrown when an optional dependency is missing for a converter [packages/markitdown/src/markitdown/_exceptions.py:19-31]().
- `UnsupportedFormatException`: Thrown when no suitable converter was found [packages/markitdown/src/markitdown/_exceptions.py:34-39]().
- `FileConversionException`: Thrown when a converter fails during the conversion process [packages/markitdown/src/markitdown/_exceptions.py:52-77]().

The `_convert()` method tracks failed conversion attempts using `FailedConversionAttempt` and raises the appropriate aggregated exception [packages/markitdown/src/markitdown/_markitdown.py:625-631]().

For complete exception documentation, see [Exception Handling](#2.3).

## URI Handling

The URI handling utilities in `_uri_utils.py` support multiple URI schemes:

| Scheme | Handler | Description |
|--------|---------|-------------|
| `file:` | `file_uri_to_path()` | Convert file URIs to local paths [packages/markitdown/src/markitdown/_uri_utils.py:1-13]() |
| `data:` | `parse_data_uri()` | Parse data URIs into mimetype and bytes [packages/markitdown/src/markitdown/_uri_utils.py:16-38]() |
| `http:` / `https:` | `requests` library | Fetch remote content [packages/markitdown/src/markitdown/_markitdown.py:452-460]() |

The `convert_uri()` method [packages/markitdown/src/markitdown/_markitdown.py:405-464]() serves as the entry point for all URI processing.

For detailed URI handling documentation, see [URI Handling](#2.4).

## Plugin Loading System

The plugin system enables third-party extensions to register custom converters. Plugins are discovered using Python's `entry_points` mechanism under the group `markitdown.plugin` [packages/markitdown/src/markitdown/_markitdown.py:76]().

The `_load_plugins()` function [packages/markitdown/src/markitdown/_markitdown.py:66-83]() performs lazy loading of these entry points. Once loaded, the `enable_plugins()` method calls the `register_converters()` function on each discovered plugin [packages/markitdown/src/markitdown/_markitdown.py:240-247]().

For a complete example and detailed plugin documentation, see [Plugin System](#4).

## Normalization and Post-Processing

After successful conversion, the `_convert()` method normalizes the output Markdown [packages/markitdown/src/markitdown/_markitdown.py:617-622]():

1. **Line ending normalization**: Removes trailing whitespace from each line.
2. **Excessive blank line reduction**: Replaces 3+ consecutive newlines with exactly 2 newlines.

This ensures consistent Markdown formatting regardless of the source document's line endings or spacing.

Sources: [packages/markitdown/src/markitdown/_markitdown.py:617-622]()

---

