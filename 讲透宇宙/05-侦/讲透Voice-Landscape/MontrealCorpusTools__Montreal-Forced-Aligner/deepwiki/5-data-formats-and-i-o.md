<!-- source: DeepWiki mcp.deepwiki.com · repo MontrealCorpusTools/Montreal-Forced-Aligner · page 5 Data Formats and I/O · fetched 2026-12-09 -->

# Data Formats and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/librispeech_textgrid.png](docs/source/_static/librispeech_textgrid.png)
- [docs/source/_static/multiple_speakers_output_textgrid.png](docs/source/_static/multiple_speakers_output_textgrid.png)
- [docs/source/_static/multiple_speakers_textgrid.png](docs/source/_static/multiple_speakers_textgrid.png)
- [montreal_forced_aligner/textgrid.py](montreal_forced_aligner/textgrid.py)

</details>



This page provides an overview of the data formats and input/output operations supported by the Montreal Forced Aligner. It covers the core I/O infrastructure, supported file formats, and data conversion processes that enable MFA to work with various speech and text data sources.

For detailed information about TextGrid creation and manipulation, see [TextGrid Processing](#5.1). For comprehensive format specifications and export options, see [Input and Output Formats](#5.2).

## Supported Data Formats

MFA supports multiple input and output formats to accommodate different workflows and integration requirements. The primary I/O operations are handled through a centralized system that converts between internal database representations and external file formats.

### Input Formats

The system accepts several input formats for audio and text data:

- **Audio Files**: Various formats supported through underlying audio processing libraries
- **Text Transcriptions**: Plain text files with utterance transcriptions
- **TextGrid Files**: Praat-compatible TextGrid files for importing existing alignments
- **Dictionary Files**: Pronunciation dictionaries in various formats

### Output Formats

MFA can export alignment results in multiple formats:

- **TextGrid**: Both short and long Praat-compatible formats
- **JSON**: Structured data format for programmatic access
- **CSV**: Tabular format for analysis and visualization
- **CTM**: Conversation Time Mark format for compatibility with other tools

## Core I/O Architecture

The I/O system is built around a modular architecture that separates format-specific handling from core data processing.

### Primary I/O Components

```mermaid
graph TB
    subgraph "Core I/O System"
        TextgridClass["Textgrid"]
        ExportFunc["export_textgrid()"]
        ConstructFunc["construct_textgrid_output()"]
        ParseFunc["parse_aligned_textgrid()"]
    end
    
    subgraph "Database Layer"
        PhoneInterval["PhoneInterval"]
        WordInterval["WordInterval"]
        Utterance["Utterance"]
        Speaker["Speaker"]
    end
    
    subgraph "Output Formats"
        TextgridOut["TextGrid Files"]
        JSONOut["JSON Files"]
        CSVOut["CSV Files"]
        CTMOut["CTM Files"]
    end
    
    subgraph "Input Sources"
        AudioFiles["Audio Files"]
        TextFiles["Text Files"]
        DictFiles["Dictionary Files"]
        TextgridIn["TextGrid Files"]
    end
    
    Database["SQLAlchemy Database"] --> ConstructFunc
    ConstructFunc --> ExportFunc
    ExportFunc --> TextgridOut
    ExportFunc --> JSONOut
    ExportFunc --> CSVOut
    
    TextgridIn --> ParseFunc
    ParseFunc --> Database
    
    TextgridClass --> ExportFunc
    
    PhoneInterval --> ConstructFunc
    WordInterval --> ConstructFunc
    Utterance --> ConstructFunc
    Speaker --> ConstructFunc
```

Sources: [montreal_forced_aligner/textgrid.py:1-573]()

### Data Conversion Pipeline

The system follows a consistent pipeline for converting between internal representations and external formats:

```mermaid
graph LR
    subgraph "Input Processing"
        RawInput["Raw Input Files"]
        ParseInput["Format Parsers"]
        ValidateInput["Data Validation"]
    end
    
    subgraph "Internal Representation"
        Database["Database Tables"]
        PhoneData["Phone Intervals"]
        WordData["Word Intervals"]
        UtteranceData["Utterance Data"]
    end
    
    subgraph "Output Generation"
        QueryDB["Database Queries"]
        FormatData["Data Formatting"]
        WriteOutput["File Writers"]
    end
    
    RawInput --> ParseInput
    ParseInput --> ValidateInput
    ValidateInput --> Database
    
    Database --> PhoneData
    Database --> WordData
    Database --> UtteranceData
    
    PhoneData --> QueryDB
    WordData --> QueryDB
    UtteranceData --> QueryDB
    
    QueryDB --> FormatData
    FormatData --> WriteOutput
```

Sources: [montreal_forced_aligner/textgrid.py:279-424]()

## TextGrid Processing System

The `Textgrid` class extends the praatio library's functionality to provide enhanced I/O capabilities with format-specific optimizations.

### Core TextGrid Operations

| Operation | Function | Purpose |
|-----------|----------|---------|
| Export | `export_textgrid()` | Convert alignment data to TextGrid format |
| Parse | `parse_aligned_textgrid()` | Read existing TextGrid files |
| Construct | `construct_textgrid_output()` | Build TextGrid from database |
| Path Building | `construct_output_path()` | Generate output file paths |

### TextGrid Export Formats

The system supports multiple TextGrid variants through the `TextgridFormats` enumeration:

- **SHORT_TEXTGRID**: Compact Praat format
- **LONG_TEXTGRID**: Verbose Praat format  
- **JSON**: Structured JSON representation
- **TEXTGRID_JSON**: JSON variant with TextGrid-specific structure

Sources: [montreal_forced_aligner/textgrid.py:50-162](), [montreal_forced_aligner/data.py:22-28]()

## CTM Format Support

The Conversation Time Mark (CTM) format is supported for compatibility with other speech processing tools. CTM files contain time-aligned phone or word information.

### CTM Processing

```mermaid
graph TB
    subgraph "CTM Input Processing"
        CTMLine["CTM Line"]
        ProcessLine["process_ctm_line()"]
        CTMInterval["CtmInterval"]
    end
    
    subgraph "CTM Format Structure"
        UttID["Utterance ID"]
        Channel["Channel Number"]
        StartTime["Start Time"]
        Duration["Duration"]
        PhoneID["Phone ID"]
        Confidence["Confidence Score"]
    end
    
    CTMLine --> ProcessLine
    ProcessLine --> CTMInterval
    
    UttID --> ProcessLine
    Channel --> ProcessLine
    StartTime --> ProcessLine
    Duration --> ProcessLine
    PhoneID --> ProcessLine
    Confidence --> ProcessLine
```

The `process_ctm_line()` function parses CTM format lines with the structure:
```
utt_id channel_num start_time phone_dur phone_id [confidence]
```

Sources: [montreal_forced_aligner/textgrid.py:164-199]()

## Database Integration

The I/O system integrates tightly with MFA's SQLAlchemy-based database schema to provide efficient data access and conversion.

### Database Query Patterns

The `construct_textgrid_output()` function demonstrates the typical query pattern for extracting alignment data:

```mermaid
graph TD
    subgraph "Database Queries"
        PhoneQuery["Phone Interval Query"]
        WordQuery["Word Interval Query"]
        UtteranceQuery["Utterance Query"]
    end
    
    subgraph "Query Components"
        Session["SQLAlchemy Session"]
        JoinTables["Table Joins"]
        FilterWorkflow["Workflow Filtering"]
        OrderResults["Result Ordering"]
    end
    
    subgraph "Data Processing"
        BatchFiles["File Batching"]
        ProcessData["Data Processing"]
        ExportFormat["Format Export"]
    end
    
    Session --> PhoneQuery
    Session --> WordQuery
    Session --> UtteranceQuery
    
    JoinTables --> PhoneQuery
    JoinTables --> WordQuery
    JoinTables --> UtteranceQuery
    
    FilterWorkflow --> PhoneQuery
    FilterWorkflow --> WordQuery
    FilterWorkflow --> UtteranceQuery
    
    PhoneQuery --> BatchFiles
    WordQuery --> BatchFiles
    UtteranceQuery --> BatchFiles
    
    BatchFiles --> ProcessData
    ProcessData --> ExportFormat
```

Sources: [montreal_forced_aligner/textgrid.py:290-333]()

## Format-Specific Writers

Each output format has specialized writing logic to handle format-specific requirements and optimizations.

### Export Format Selection

The `export_textgrid()` function uses conditional logic to route data to the appropriate format writer:

| Format | Extension | Handler |
|--------|-----------|---------|
| CSV | `.csv` | CSV writer with DictWriter |
| JSON | `.json` | JSON serializer with UTF-8 support |
| TextGrid | `.TextGrid` | Custom TextGrid formatter |
| LAB | `.lab` | Label file format |

### Multi-Speaker Support

The system handles multi-speaker scenarios by:
- Creating separate tiers per speaker
- Using naming convention: `{speaker} - {annotation_type}`
- Maintaining speaker-specific data structures
- Supporting speaker-specific cleanup and processing

Sources: [montreal_forced_aligner/textgrid.py:463-573](), [montreal_forced_aligner/textgrid.py:426-461]()

## Error Handling and Validation

The I/O system includes comprehensive error handling for file operations and data validation.

### Error Management

The `output_textgrid_writing_errors()` function centralizes error reporting:
- Logs export errors to `output_errors.txt`
- Provides detailed error context
- Supports continued processing despite individual file failures

### Path Construction and Validation

The `construct_output_path()` function ensures:
- Proper file extension assignment
- Directory creation
- Conflict resolution (e.g., `_aligned` suffix)
- Cross-platform path handling

Sources: [montreal_forced_aligner/textgrid.py:202-226](), [montreal_forced_aligner/textgrid.py:426-461]()

---

