<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · extra page Structured Data Extraction · fetched 2026-11-16 -->

# Structured Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/dt.py](refinery/lib/dt.py)
- [refinery/lib/json.py](refinery/lib/json.py)
- [refinery/lib/lnk/__init__.py](refinery/lib/lnk/__init__.py)
- [refinery/lib/lnk/flags.py](refinery/lib/lnk/flags.py)
- [refinery/lib/lnk/idlist.py](refinery/lib/lnk/idlist.py)
- [refinery/lib/lnk/linkinfo.py](refinery/lib/lnk/linkinfo.py)
- [refinery/lib/xml.py](refinery/lib/xml.py)
- [refinery/units/encoding/wshenc.py](refinery/units/encoding/wshenc.py)
- [refinery/units/formats/__init__.py](refinery/units/formats/__init__.py)
- [refinery/units/formats/archive/xt.py](refinery/units/formats/archive/xt.py)
- [refinery/units/formats/archive/xtasar.py](refinery/units/formats/archive/xtasar.py)
- [refinery/units/formats/archive/xtsql.py](refinery/units/formats/archive/xtsql.py)
- [refinery/units/formats/csv.py](refinery/units/formats/csv.py)
- [refinery/units/formats/html.py](refinery/units/formats/html.py)
- [refinery/units/formats/json.py](refinery/units/formats/json.py)
- [refinery/units/formats/lnk.py](refinery/units/formats/lnk.py)
- [refinery/units/formats/msi.py](refinery/units/formats/msi.py)
- [refinery/units/formats/office/xtmdb.py](refinery/units/formats/office/xtmdb.py)
- [refinery/units/formats/xml.py](refinery/units/formats/xml.py)
- [refinery/units/misc/datefix.py](refinery/units/misc/datefix.py)
- [refinery/units/sinks/ppxml.py](refinery/units/sinks/ppxml.py)
- [test/lib/test_json.py](test/lib/test_json.py)
- [test/lib/test_patterns.py](test/lib/test_patterns.py)
- [test/units/encoding/test_wshenc.py](test/units/encoding/test_wshenc.py)
- [test/units/formats/office/test_xtmdb.py](test/units/formats/office/test_xtmdb.py)
- [test/units/formats/test_csv.py](test/units/formats/test_csv.py)
- [test/units/formats/test_html.py](test/units/formats/test_html.py)
- [test/units/formats/test_lnk.py](test/units/formats/test_lnk.py)
- [test/units/formats/test_xml.py](test/units/formats/test_xml.py)
- [test/units/misc/test_datefix.py](test/units/misc/test_datefix.py)
- [test/units/sinks/test_ppxml.py](test/units/sinks/test_ppxml.py)

</details>



## Purpose and Scope

This page documents the structured data extraction capabilities of the refinery framework, focusing on the processing of hierarchical and tabular formats such as XML, HTML, JSON, and CSV. The system provides a unified path-based extraction interface through the `PathExtractorUnit` class, allowing users to navigate and extract specific elements from structured documents using wildcard patterns or regular expressions.

For binary format processing such as PE files, see [PE File Analysis](3.1.2). For email and document processing, see [Email and Document Processing](3.1.3).

## Core Architecture

The structured data extraction system is built around a hierarchy of abstract base classes that provide a common interface for extracting data from hierarchical structures.

### PathExtractorUnit Framework

The `PathExtractorUnit` serves as the foundation for all structured data extractors. It implements a common processing pipeline that parses input data, applies path filtering, and manages metadata.

```mermaid
classDiagram
    class PathExtractorUnit {
        <<abstract>>
        +unpack(data: ByteString) Iterable[UnpackResult]*
        +process(data: ByteString) ByteString
        +_patterns PathPattern[]
        +_get_path_separator() str
        +CustomPathSeparator str
    }
    
    class XMLToPathExtractorUnit {
        <<abstract>>
        +_make_path_builder(meta, root) Callable
        +_normalize_key(attribute: str) str
        +_normalize_val(attr: str) str
    }
    
    class xtxml {
        +unpack(data) Iterable[UnpackResult]
        +handles(data) bool
    }
    
    class xthtml {
        +unpack(data) Iterable[UnpackResult]
        +handles(data) bool
    }
    
    class UnpackResult {
        +path: str
        +data: Union[ByteString, Callable]
        +meta: dict
        +get_data() ByteString
    }
    
    class PathPattern {
        +query: str
        +regex: bool
        +fuzzy: int
        +matchers: list
        +check(path: str, fuzzy: int) bool
        +reach(path: str) bool
    }
    
    PathExtractorUnit --> UnpackResult : "creates"
    PathExtractorUnit --> PathPattern : "uses"
    XMLToPathExtractorUnit --|> PathExtractorUnit
    xtxml --|> XMLToPathExtractorUnit
    xthtml --|> XMLToPathExtractorUnit
```

Sources: [refinery/units/formats/__init__.py:89-132](), [refinery/units/formats/__init__.py:32-45](), [refinery/units/formats/__init__.py:52-87]()

### Path Management and Extraction Logic

The extraction process follows a structured flow from raw input to filtered output chunks. The `unpack` method in child classes generates `UnpackResult` objects which are then processed by the base class.

```mermaid
flowchart TD
    input["Input Data"] --> unpack["unpack() method"]
    unpack --> results["List[UnpackResult]"]
    results --> normalize["Path Normalization"]
    normalize --> dedup["Deduplication by Checksum"]
    dedup --> patterns["Pattern Matching"]
    patterns --> output["Filtered Output Chunks"]
    
    subgraph "Path Processing"
        normalize --> path_join["Join Path Logic"]
        normalize --> path_sep["Path Separator Handling"]
        path_join --> conflict["File System Conflict Resolution"]
    end
```

Sources: [refinery/units/formats/__init__.py:189-310](), [refinery/units/formats/__init__.py:32-45]()

## XML and HTML Processing

### Core XML Infrastructure

The XML processing system uses a custom parsing infrastructure designed to handle malformed or non-standard XML documents gracefully via the `ForgivingXMLParser`.

```mermaid
graph TD
    XMLNode["XMLNode"] --> XMLNodeBase["XMLNodeBase"]
    ForgivingXMLParser["ForgivingXMLParser"] --> XMLParser["et.XMLParser"]
    
    subgraph "XML Data Structures"
        XMLNodeBase --> attributes["attributes: Dict[str, Any]"]
        XMLNodeBase --> children["children: List[XMLNode]"]
        XMLNodeBase --> content["content: str"]
        XMLNodeBase --> parent["_parent: weakref.ReferenceType"]
    end
    
    subgraph "Parsing Pipeline"
        raw_data["Raw XML Data"] --> ForgivingParse["ForgivingParse()"]
        ForgivingParse --> ElementTree["ElementTree"]
        ElementTree --> translate["translate() function"]
        translate --> XMLNode
    end
```

Sources: [refinery/lib/xml.py:25-38](), [refinery/lib/xml.py:40-78](), [refinery/lib/xml.py:79-114](), [refinery/lib/xml.py:219-245]()

The `xtxml` unit implements this by walking the `XMLNode` tree and yielding `UnpackResult` objects for each node, including its attributes as metadata [refinery/units/formats/xml.py:15-41]().

### HTML Processing with HTMLTreeParser

HTML processing utilizes the `HTMLTreeParser`, which extends the standard `HTMLParser` to build a DOM-like tree of `HTMLNode` objects. It handles HTML-specific behaviors like self-closing tags and unclosed elements.

```mermaid
classDiagram
    class HTMLTreeParser {
        +root: HTMLNode
        +tos: HTMLNode
        +_SELF_CLOSING_TAGS: set
        +handle_starttag(tag, attributes)
        +handle_endtag(tag)
        +handle_data(data)
    }
    
    class HTMLNode {
        +indent: str
        +textual: bool
        +root: bool
        +recover(inner: bool) str
    }
    
    HTMLTreeParser --> HTMLNode : "creates"
    HTMLNode --|> XMLNodeBase
```

Sources: [refinery/units/formats/html.py:39-63](), [refinery/units/formats/html.py:15-36]()

The `xthtml` unit provides an `outer` switch to include the HTML tags in the extracted output [refinery/units/formats/html.py:155-165](). It is frequently used to extract `<script>` tags from malicious HTML documents [refinery/units/formats/html.py:148-152]().

## JSON and Tabular Data

### JSON Extraction (xtjson, xj0, xjl)

Refinery provides multiple units for JSON processing, optimized for different extraction scenarios:

| Unit | Purpose | Key Features |
| :--- | :--- | :--- |
| `xtjson` | Path-based extraction | Uses dot-separated paths (e.g., `root.key.0.item`) [refinery/units/formats/json.py:13-18](). |
| `xj0` | Depth-0 extraction | Extracts fields from a JSON dictionary directly into metadata [refinery/units/formats/json.py:53-72](). |
| `xjl` | List extraction | Splits a JSON list into individual chunks; can be reversed to wrap chunks into a list [refinery/units/formats/json.py:122-128](). |

Sources: [refinery/units/formats/json.py:13-46](), [refinery/units/formats/json.py:53-120](), [refinery/units/formats/json.py:122-157]()

### CSV and Tabular Formats

The `csv` unit extracts rows from delimited text files. It supports automatic delimiter detection and can convert rows into JSON objects if headers are present.

Sources: [refinery/units/formats/csv.py:11-82]()

## Path Pattern Matching System

The `PathPattern` class handles the logic for matching extracted paths against user-provided queries. It supports:

1.  **Wildcards**: Standard `*` and `?` patterns via `fnmatch.translate` [refinery/units/formats/__init__.py:61-63]().
2.  **Regular Expressions**: Enabled with the `--regex` switch [refinery/units/formats/__init__.py:55-57]().
3.  **Fuzzy Matching**: Three levels of matching (fullmatch, prefix match, and search) controlled by the `fuzzy` parameter [refinery/units/formats/__init__.py:64-66](), [refinery/units/formats/__init__.py:81-83]().

The `reach` method provides a heuristic to determine if a pattern can potentially match any child of a given path, allowing for performance optimizations during tree traversal [refinery/units/formats/__init__.py:68-79]().

## Specialized Format Extractors

### Microsoft Installer (xtmsi)

The `xtmsi` unit extracts files and metadata from MSI archives. It synthesizes a `MsiTables.json` file containing the parsed database tables and extracts binary streams (e.g., CAB files) and custom actions [refinery/units/formats/msi.py:138-146](). It utilizes `MSIStringData` to resolve string references from the MSI string pool [refinery/units/formats/msi.py:90-108]().

Sources: [refinery/units/formats/msi.py:138-195](), [refinery/units/formats/msi.py:211-215]()

### Windows Shortcuts (lnk)

The `lnk` unit parses Shell Link files, returning metadata such as target paths, timestamps, and link information in JSON format [refinery/units/formats/lnk.py:8-18]().

Sources: [refinery/units/formats/lnk.py:8-46]()

## Supporting Units

-   **`ppxml`**: A sink unit that "pretty-prints" XML data, handling indentation and entity restoration [refinery/units/sinks/ppxml.py:11-22]().
-   **`wshenc`**: Decodes Windows Script Host (WSH) encoded scripts (`.jse`, `.vbe`), often found embedded in HTML [refinery/units/encoding/wshenc.py:8-15]().
-   **`datefix`**: Normalizes various date and timestamp formats into a unified ISO representation [refinery/units/misc/datefix.py:48-72]().

Sources: [refinery/units/sinks/ppxml.py:11-77](), [refinery/units/encoding/wshenc.py:8-55](), [refinery/units/misc/datefix.py:48-146]()

---

