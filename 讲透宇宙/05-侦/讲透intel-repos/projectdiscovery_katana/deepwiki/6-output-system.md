<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 6 Output System · fetched 2026-11-19 -->

# Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/output/options.go](pkg/output/options.go)
- [pkg/output/output.go](pkg/output/output.go)

</details>



## Purpose and Scope

The Output System in Katana handles how crawling results are processed, formatted, and written to various destinations. This system is responsible for standardizing output formats, implementing filtering mechanisms, and managing response storage. It serves as the final stage in the [URL Processing Pipeline](#5).

Sources: [pkg/output/output.go:33-41]()

## Architecture Overview

The Output System uses a writer-based architecture with a central interface and implementation. 

```mermaid
classDiagram
    class Writer {
        <<interface>>
        +Close() error
        +Write(result *Result) error
        +WriteErr(err *Error) error
    }
    
    class StandardWriter {
        -storeFields []string
        -fields string
        -json bool
        -verbose bool
        -aurora Aurora
        -outputFile *fileWriter
        -outputMutex *sync.Mutex
        -storeResponse bool
        -storeResponseDir string
        -noClobber bool
        -omitRaw bool
        -omitBody bool
        -errorFile *fileWriter
        -matchRegex []*regexp.Regexp
        -filterRegex []*regexp.Regexp
        -extensionValidator *extensions.Validator
        -outputMatchCondition string
        -outputFilterCondition string
        +Write(result *Result) error
        +WriteErr(err *Error) error
        +Close() error
    }
    
    Writer <|.. StandardWriter
```

The `Writer` interface defines the core contract for output handling, while the `StandardWriter` struct implements this interface with various formatting, filtering, and storage capabilities.

Sources: [pkg/output/output.go:33-41](), [pkg/output/output.go:42-62]()

## Data Flow

The following diagram illustrates how data flows through the Output System:

```mermaid
flowchart TD
    A["Crawl Result"] --> B["Output System"]
    B --> C{"Match/Filter Check"}
    C -->|"Passes Filters"| D["Format Result"]
    C -->|"Fails Filters"| Z["Discard"]
    
    D --> E{"Output Format?"}
    E -->|"JSON"| F["JSON Formatter"]
    E -->|"Standard"| G["Screen Formatter"]
    
    F --> H["Output Writers"]
    G --> H
    
    H --> I["Console Output"]
    H --> J["File Output"]
    
    B --> K{"Store Response?"}
    K -->|"Yes"| L["Save Response to File"]
    
    B --> M{"Store Fields?"}
    M -->|"Yes"| N["Extract & Store Fields"]
```

Sources: [pkg/output/output.go:152-230](), [pkg/output/output.go:314-350]()

## Key Components

### Writer Interface

The `Writer` interface is the central abstraction of the Output System, defining three key methods:

- `Write(result *Result) error` - Writes a crawl result
- `WriteErr(err *Error) error` - Writes an error message
- `Close() error` - Closes the writer and any associated resources

Sources: [pkg/output/output.go:33-41]()

### StandardWriter

`StandardWriter` is the primary implementation of the `Writer` interface, handling:

- Output formatting (JSON or human-readable)
- Response storage
- Field extraction and storage
- Output filtering
- Multi-destination output (console, file)

Sources: [pkg/output/output.go:42-62]()

## Configuration Options

The output system can be extensively configured through the `Options` struct:

| Option | Type | Description |
|--------|------|-------------|
| Colors | bool | Enable colored output |
| JSON | bool | Output in JSON format |
| Verbose | bool | Enable verbose output |
| StoreResponse | bool | Store HTTP responses to disk |
| NoClobber | bool | Don't overwrite existing files |
| OmitRaw | bool | Omit raw request/response |
| OmitBody | bool | Omit response body |
| OutputFile | string | Path to output file |
| Fields | string | Custom fields to display |
| StoreFields | string | Fields to extract and store |
| StoreResponseDir | string | Directory for stored responses |
| StoreFieldDir | string | Directory for stored fields |
| FieldConfig | string | Custom field configuration |
| ErrorLogFile | string | File for error logging |
| MatchRegex | []*regexp.Regexp | Regexes to match URLs |
| FilterRegex | []*regexp.Regexp | Regexes to filter URLs |
| ExtensionValidator | *extensions.Validator | Validates file extensions |
| OutputMatchCondition | string | DSL condition to match output |
| OutputFilterCondition | string | DSL condition to filter output |

Sources: [pkg/output/options.go:9-30]()

## Filtering Capabilities

```mermaid
flowchart LR
    A["Result"] --> B{"Extension Filter"}
    B -->|"Pass"| C{"Match Regex"}
    B -->|"Fail"| Z1["Discard"]
    
    C -->|"Match Found"| E{"Filter Regex"}
    C -->|"No Match"| C1{"Match DSL"}
    C1 -->|"Pass"| E
    C1 -->|"Fail"| Z2["Discard"]
    
    E -->|"Filter Found"| Z3["Discard"]
    E -->|"No Filter"| E1{"Filter DSL"}
    E1 -->|"Filtered"| Z4["Discard"]
    E1 -->|"Not Filtered"| F["Output Result"]
```

The Output System provides two primary filtering mechanisms:

1. **Regex-based Filtering**:
   - `matchRegex`: Only include URLs matching these patterns
   - `filterRegex`: Exclude URLs matching these patterns

2. **DSL Expression Filtering**:
   - `outputMatchCondition`: Advanced matching with DSL expressions
   - `outputFilterCondition`: Advanced filtering with DSL expressions

Sources: [pkg/output/output.go:314-350](), [pkg/output/output.go:353-417]()

## Output Formats

### JSON Output

When JSON output is enabled, results are serialized to JSON format for machine readability.

### Custom Field Output

The system supports custom field selection, allowing users to specify which fields to include in the output:

1. Fields are specified as a comma-separated string
2. Custom fields are validated against available field names
3. Field extraction uses reflection to access the specified fields

Sources: [pkg/output/output.go:95-115]()

## Response Storage

The system can store HTTP responses to disk for further analysis:

```mermaid
flowchart TD
    A["Write Method"] --> B{"StoreResponse Enabled?"}
    B -->|"No"| C["Skip Storage"]
    B -->|"Yes"| D["Get Response Filename"]
    D --> E["Create File"]
    E --> F["Write Response"]
    F --> G["Update Index"]
```

Key features:

1. Responses are stored in a configurable directory (default: `katana_response`)
2. An index file tracks stored responses
3. NoClobber option prevents overwriting existing files

Sources: [pkg/output/output.go:122-148](), [pkg/output/output.go:175-193]()

## Integration Points

The Output System integrates with the rest of Katana in several ways:

1. The `Runner` component creates and configures the output writer
2. Crawling engines send results to the writer
3. Parser components may add data to results before they reach the output system

Sources: [pkg/output/output.go:64-150]()

## Use Cases

Common use cases for the Output System include:

1. **Security Analysis**: Saving responses for vulnerability analysis
2. **Content Discovery**: Filtering and formatting discovered URLs
3. **Data Extraction**: Selecting specific fields from responses
4. **Integration**: Using JSON output to pipe results to other tools

---

