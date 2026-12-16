<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 6 Results Processing and Rendering · fetched 2026-11-16 -->

# Results Processing and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/features/extract.py](floss/features/extract.py)
- [floss/identify.py](floss/identify.py)
- [floss/main.py](floss/main.py)
- [floss/render/default.py](floss/render/default.py)
- [floss/render/json.py](floss/render/json.py)
- [floss/results.py](floss/results.py)
- [floss/tightstrings.py](floss/tightstrings.py)
- [floss/utils.py](floss/utils.py)

</details>



This document describes how FLARE-FLOSS processes extracted strings and renders results for output. The results processing system collects various types of extracted strings, organizes them into a structured document, and renders them in different formats for human or machine consumption. For information about the extraction methods themselves, see [String Extraction System](#4).

## Overview of Results Processing

FLOSS organizes all extracted strings into a unified `ResultDocument` structure that maintains both the extracted data and metadata about the analysis process. This document is then passed to renderers that format the output according to user preferences.

```mermaid
flowchart LR
    subgraph "String Extraction"
        Static["Static Strings"]
        Language["Language-Specific Strings"]
        Stack["Stack Strings"]
        Tight["Tight Strings"]
        Decoded["Decoded Strings"]
    end
    
    subgraph "Results Collection"
        ResultDoc["ResultDocument"]
        Meta["Metadata"]
        Analysis["Analysis Settings"]
        Strings["Extracted Strings"]
        
        ResultDoc --- Meta
        ResultDoc --- Analysis
        ResultDoc --- Strings
    end
    
    subgraph "Rendering"
        DefaultRender["Default Text Renderer"]
        JSONRender["JSON Renderer"]
    end
    
    Static --> ResultDoc
    Language --> ResultDoc
    Stack --> ResultDoc
    Tight --> ResultDoc
    Decoded --> ResultDoc
    
    ResultDoc --> DefaultRender
    ResultDoc --> JSONRender
    
    DefaultRender --> TextOut["Text Output"]
    JSONRender --> JSONOut["JSON Output"]
```

Sources: [floss/main.py:580-585](), [floss/main.py:825-836](), [floss/results.py:220-232]()

## Results Data Model

The results system is built around a hierarchical data model that organizes all extracted information.

```mermaid
classDiagram
    class ResultDocument {
        metadata: Metadata
        analysis: Analysis
        strings: Strings
    }
    
    class Metadata {
        file_path: str
        version: str
        imagebase: int
        min_length: int
        runtime: Runtime
        language: str
        language_version: str
        language_selected: str
    }
    
    class Analysis {
        enable_static_strings: bool
        enable_stack_strings: bool
        enable_tight_strings: bool
        enable_decoded_strings: bool
        functions: Functions
    }
    
    class Strings {
        static_strings: List[StaticString]
        stack_strings: List[StackString]
        tight_strings: List[TightString]
        decoded_strings: List[DecodedString]
        language_strings: List[StaticString]
        language_strings_missed: List[StaticString]
    }
    
    class Functions {
        discovered: int
        library: int
        analyzed_stack_strings: int
        analyzed_tight_strings: int
        analyzed_decoded_strings: int
        decoding_function_scores: Dict
    }
    
    class Runtime {
        start_date: datetime
        total: float
        vivisect: float
        find_features: float
        static_strings: float
        language_strings: float
        stack_strings: float
        decoded_strings: float
        tight_strings: float
    }
    
    class StringBase {
        string: str
        encoding: StringEncoding
    }
    
    class StaticString {
        string: str
        offset: int
        encoding: StringEncoding
    }
    
    class StackString {
        function: int
        string: str
        encoding: StringEncoding
        program_counter: int
        stack_pointer: int
        original_stack_pointer: int
        offset: int
        frame_offset: int
    }
    
    class TightString {
        <<extends StackString>>
    }
    
    class DecodedString {
        address: int
        address_type: AddressType
        string: str
        encoding: StringEncoding
        decoded_at: int
        decoding_routine: int
    }
    
    ResultDocument *-- Metadata
    ResultDocument *-- Analysis
    ResultDocument *-- Strings
    
    Analysis *-- Functions
    Metadata *-- Runtime
    
    StringBase <|-- StaticString
    StringBase <|-- StackString
    StringBase <|-- DecodedString
    StackString <|-- TightString
    
    Strings *-- StaticString
    Strings *-- StackString
    Strings *-- TightString
    Strings *-- DecodedString
```

Sources: [floss/results.py:51-220]()

### String Types

FLOSS collects and processes several types of strings, each with specific attributes:

| String Type | Class | Description | Unique Attributes |
|-------------|-------|-------------|-------------------|
| Static Strings | `StaticString` | Strings found directly in the binary | `offset` - Location in the file |
| Stack Strings | `StackString` | Strings constructed on the stack | `function`, `program_counter`, `stack_pointer`, `frame_offset` |
| Tight Strings | `TightString` | Special form of stack strings from tight loops | Same as `StackString` (subclass) |
| Decoded Strings | `DecodedString` | Strings created by decoding routines | `address`, `address_type`, `decoded_at`, `decoding_routine` |
| Language Strings | `StaticString` | Language-specific strings (Go, Rust) | Same as `StaticString` |

Sources: [floss/results.py:57-133]()

## Results Collection Process

During analysis, FLOSS gradually builds the `ResultDocument` by adding extracted strings as they are discovered:

```mermaid
sequenceDiagram
    participant Main as "FLOSS Main"
    participant Static as "Static String Extractor"
    participant Stack as "Stack String Extractor"
    participant Tight as "Tight String Extractor"
    participant Decoded as "Decoded String Extractor"
    participant Language as "Language-Specific Extractor"
    participant Results as "ResultDocument"
    
    Main->>Results: Create ResultDocument
    Main->>Results: Set metadata (file path, min_length)
    
    Main->>Static: Extract static strings
    Static-->>Results: Add static_strings
    
    alt Language Detected
        Main->>Language: Extract language-specific strings
        Language-->>Results: Add language_strings
    end
    
    alt Stack String Analysis Enabled
        Main->>Stack: Extract stack strings
        Stack-->>Results: Add stack_strings
    end
    
    alt Tight String Analysis Enabled
        Main->>Tight: Extract tight strings
        Tight-->>Results: Add tight_strings
    end
    
    alt Decoded String Analysis Enabled
        Main->>Decoded: Extract decoded strings
        Decoded-->>Results: Add decoded_strings
    end
    
    Main->>Results: Set runtime statistics
```

Sources: [floss/main.py:584-826]()

## Rendering System

Once all strings have been collected, FLOSS renders the results according to the user's preferences. There are two primary renderers:

1. **Default Text Renderer** - Human-readable output with sections for each string type
2. **JSON Renderer** - Machine-readable structured output

### Rendering Process Flow

```mermaid
flowchart TD
    ResultDoc["ResultDocument"]
    
    subgraph "Render Selection"
        direction LR
        JsonFlag{"--json flag?"}
        ResultDoc --> JsonFlag
        JsonFlag -->|Yes| JsonRender["JSON Renderer"]
        JsonFlag -->|No| TextRender["Default Text Renderer"]
    end
    
    subgraph "Text Rendering Process"
        direction TB
        Meta["Render Metadata"]
        StaticSection["Render Static Strings"]
        LangSection["Render Language Strings"]
        StackSection["Render Stack Strings"]
        TightSection["Render Tight Strings"]
        DecodedSection["Render Decoded Strings"]
        
        TextRender --> Meta
        Meta --> StaticSection
        StaticSection --> LangSection
        LangSection --> StackSection
        StackSection --> TightSection
        TightSection --> DecodedSection
    end
    
    TextRender --> TextOutput["Text Output"]
    JsonRender --> JsonOutput["JSON Output"]
```

Sources: [floss/main.py:827-834](), [floss/render/default.py:330-379]()

### Default Text Renderer

The default renderer organizes output into clear sections and handles different verbosity levels:

1. **Basic Mode**: Shows just the strings themselves
2. **Verbose Mode**: Shows strings with additional context (offsets, function addresses)
3. **Very Verbose Mode**: Shows detailed information about string context and location

#### Text Output Structure

```
FLARE FLOSS RESULTS (version X.Y.Z)

+-----------------+------------------+
| file path       | /path/to/binary  |
| identified lang | go (1.18)        |
| extracted strings                  |
|  static strings | 123 (789 chars)  |
|   language str  | 45 (345 chars)   |
|  stack strings  | 67               |
|  tight strings  | 12               |
|  decoded strings| 89               |
+-----------------+------------------+

---------------------------------
 FLOSS STATIC STRINGS (123)
---------------------------------

+--------------------------------+
| FLOSS STATIC STRINGS: ASCII (100) |
+--------------------------------+

string1
string2
...

+------------------------------------+
| FLOSS STATIC STRINGS: UTF-16LE (23) |
+------------------------------------+

stringA
stringB
...

... [other string sections] ...
```

Sources: [floss/render/default.py:60-167](), [floss/render/default.py:279-314]()

### JSON Renderer

The JSON renderer serializes the entire `ResultDocument` to a structured JSON format for machine consumption and integration with other tools.

```json
{
  "analysis": {
    "enable_decoded_strings": true,
    "enable_stack_strings": true,
    "enable_static_strings": true,
    "enable_tight_strings": true,
    "functions": {
      "analyzed_decoded_strings": 20,
      "analyzed_stack_strings": 156,
      "analyzed_tight_strings": 8,
      "decoded_function_scores": {
        "4198400": {
          "score": 0.825,
          "xrefs_to": 12
        },
        "4199552": {
          "score": 0.743,
          "xrefs_to": 8
        }
      },
      "discovered": 184,
      "library": 23
    }
  },
  "metadata": {
    "file_path": "/path/to/sample.exe",
    "imagebase": 4194304,
    "language": "go",
    "language_selected": "",
    "language_version": "1.18",
    "min_length": 4,
    "runtime": {
      "decoded_strings": 1.2345,
      "find_features": 0.5432,
      "language_strings": 0.2345,
      "stack_strings": 0.8765,
      "start_date": "2023-05-01T14:32:15Z",
      "static_strings": 0.1234,
      "tight_strings": 0.4321,
      "total": 3.5442,
      "vivisect": 1.1234
    },
    "version": "3.0.0"
  },
  "strings": {
    "decoded_strings": [...],
    "language_strings": [...],
    "language_strings_missed": [...],
    "stack_strings": [...],
    "static_strings": [...],
    "tight_strings": [...]
  }
}
```

Sources: [floss/render/json.py:23-44]()

## Verbosity Control

The rendering system supports different verbosity levels to control the amount of detail shown:

| Verbosity Level | Flag | Description | Output Detail |
|-----------------|------|-------------|---------------|
| Default | (none) | Basic output | Just the strings |
| Verbose | `-v` | Detailed output | Strings with offsets and context |
| Very Verbose | `-vv` | Most detailed | Additional function information, scores, etc. |

The verbosity setting particularly affects how much contextual information is displayed for each string type:

- For static strings: Adds file offsets
- For stack strings: Adds function address, frame offset, and program counter
- For decoded strings: Adds decoding function details and memory locations

Sources: [floss/render/default.py:169-276]()

## Result Document API

The `ResultDocument` class provides several methods for working with results:

1. **Creating and populating**: Main initialization with metadata and analysis settings
2. **Loading from file**: Parse JSON files of previous analysis results
3. **Filtering**: Filter results by string length or specific functions

```python
# Example of main flow:
results = ResultDocument(metadata=Metadata(file_path=str(sample), min_length=args.min_length), 
                         analysis=analysis)
# Populate results with extracted strings
results.strings.static_strings = static_strings
results.strings.stack_strings = stack_strings
# etc.

# Render results
if args.json:
    output = floss.render.json.render(results)
else:
    output = floss.render.default.render(results, args.verbose, args.quiet, args.color)
```

Sources: [floss/main.py:580-835](), [floss/results.py:229-319]()

## Integration with Analysis Pipeline

The results processing and rendering system integrates with the overall FLOSS analysis pipeline:

```mermaid
flowchart TB
    subgraph "Analysis Phase"
        Sample["Binary Sample"]
        StringExtract["String Extractors"]
        ResultCollect["ResultDocument Creation"]
        
        Sample --> StringExtract
        StringExtract --> ResultCollect
    end
    
    subgraph "Rendering Phase"
        RenderSelect{"JSON or Text?"}
        TextRenderer["floss.render.default.render()"]
        JSONRenderer["floss.render.json.render()"]
        
        ResultCollect --> RenderSelect
        RenderSelect -->|Text| TextRenderer
        RenderSelect -->|JSON| JSONRenderer
    end
    
    TextRenderer --> TextOutput["Text Output"]
    JSONRenderer --> JSONOutput["JSON Output"]
    
    JSONOutput --> ExternalTools["External RE Tools"]
```

Sources: [floss/main.py:510-836]()

## Extending the Results System

To extend the results system with new string types or rendering formats:

1. Define new string classes in `results.py` (extending existing base classes as needed)
2. Add fields to the `Strings` dataclass to store the new string types
3. Update the appropriate renderer(s) to display the new string types
4. Modify the analysis pipeline to populate the new string types

Sources: [floss/results.py:57-133](), [floss/render/default.py:330-379]()

## Conclusion

The Results Processing and Rendering system in FLARE-FLOSS provides a flexible framework for collecting, organizing, and presenting extracted strings. By separating the data model from the rendering layer, it allows for multiple output formats while maintaining a consistent internal representation of the analysis results.

---

