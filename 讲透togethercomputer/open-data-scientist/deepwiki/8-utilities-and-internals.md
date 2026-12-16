<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open-data-scientist · page 8 Utilities and Internals · fetched 2026-12-02 -->

# Utilities and Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [interpreter/README.md](interpreter/README.md)
- [open_data_scientist/utils/executors.py](open_data_scientist/utils/executors.py)
- [open_data_scientist/utils/strings.py](open_data_scientist/utils/strings.py)

</details>



This document covers the internal utility functions, data structures, and processing components that support the core ReAct agent functionality. These utilities handle prompt templating, execution result processing, file management, and the abstraction layer between different execution backends.

For information about the core agent logic and reasoning loop, see [ReAct Data Science Agent](#3.1). For details about execution environments and their APIs, see [Execution Environments](#3.2).

## Prompt Template System

The system uses structured prompt templates to guide the language model's behavior and ensure consistent output formatting. The templates are defined in a centralized dictionary and used throughout the agent's reasoning process.

### Template Architecture

```mermaid
graph TD
    PROMPT_TEMPLATE["PROMPT_TEMPLATE dict"] --> DATA_SCIENCE_AGENT["DATA_SCIENCE_AGENT template"]
    PROMPT_TEMPLATE --> REPORT_WRITER["REPORT_WRITER template"]
    
    DATA_SCIENCE_AGENT --> ReActFormat["ReAct Format Rules"]
    DATA_SCIENCE_AGENT --> SafetyGuidelines["Safety Guidelines"]
    DATA_SCIENCE_AGENT --> CodeExamples["Code Examples"]
    
    REPORT_WRITER --> ReportStructure["Report Structure"]
    REPORT_WRITER --> MarkdownFormat["Markdown Formatting"]
    
    ReActDataScienceAgent["ReActDataScienceAgent class"] --> DATA_SCIENCE_AGENT
    ReportGeneration["Report Generation"] --> REPORT_WRITER
```

Sources: [open_data_scientist/utils/strings.py:15-131]()

The `PROMPT_TEMPLATE` dictionary contains two main templates:

- **DATA_SCIENCE_AGENT**: Defines the ReAct framework format with strict rules for single-action execution, safety guidelines, and example code patterns
- **REPORT_WRITER**: Structures the format for generating comprehensive analysis reports from execution traces

## Execution Result Processing Pipeline

The system processes execution results through a structured pipeline that extracts, categorizes, and formats different types of outputs from code execution.

### Result Processing Flow

```mermaid
graph TD
    ExecutionResult["execution_result dict"] --> _parse_execution_result["_parse_execution_result()"]
    
    _parse_execution_result --> ParsedExecutionResult["ParsedExecutionResult dataclass"]
    
    ParsedExecutionResult --> status["status: str"]
    ParsedExecutionResult --> stdout_outputs["stdout_outputs: list[str]"]
    ParsedExecutionResult --> display_outputs["display_outputs: list[str]"]
    ParsedExecutionResult --> image_data["image_data: list[str]"]
    ParsedExecutionResult --> other_outputs["other_outputs: list[str]"]
    ParsedExecutionResult --> errors["errors: list[str]"]
    
    ParsedExecutionResult --> get_execution_summary["get_execution_summary()"]
    ParsedExecutionResult --> print_rich_execution_result["print_rich_execution_result()"]
    
    get_execution_summary --> ModelHistory["Model Conversation History"]
    print_rich_execution_result --> UserDisplay["User Display Output"]
    
    image_data --> save_image_to_disk["save_image_to_disk()"]
    save_image_to_disk --> DiskFiles["Saved PNG Files"]
```

Sources: [open_data_scientist/utils/strings.py:133-156](), [open_data_scientist/utils/strings.py:158-211](), [open_data_scientist/utils/strings.py:214-278]()

### ParsedExecutionResult Structure

The `ParsedExecutionResult` dataclass provides a structured representation of execution outputs:

| Property | Type | Description |
|----------|------|-------------|
| `status` | `str` | Execution status ("success", "failure", etc.) |
| `stdout_outputs` | `list[str]` | Text printed to stdout |
| `display_outputs` | `list[str]` | Rich display outputs and plot notifications |
| `image_data` | `list[str]` | Base64-encoded image data from plots |
| `other_outputs` | `list[str]` | Other execution artifacts |
| `errors` | `list[str]` | Error messages and exceptions |

The dataclass includes utility properties like `has_errors`, `has_images`, and `combined_text_output` for easy result inspection.

## Executor Factory and Backend Abstraction

The system uses a factory pattern to abstract different code execution backends, allowing seamless switching between local Docker execution and cloud-based TCI execution.

### Executor Architecture

```mermaid
graph TD
    execute_code_factory["execute_code_factory(type)"] --> TypeCheck{"type parameter"}
    
    TypeCheck -->|"internal"| HealthCheck["Docker Health Check"]
    TypeCheck -->|"tci"| TCIReturn["return execute_code_tci"]
    
    HealthCheck --> HealthPass{"Health OK?"}
    HealthPass -->|"Yes"| InternalReturn["return execute_code_internal"]
    HealthPass -->|"No"| SystemExit["sys.exit(1)"]
    
    InternalReturn --> execute_code_internal["execute_code_internal()"]
    TCIReturn --> execute_code_tci["execute_code_tci()"]
    
    execute_code_internal --> LocalDocker["Docker Container :8123"]
    execute_code_tci --> TogetherAPI["Together API"]
    
    LocalDocker --> ExecutionResult1["Execution Result"]
    TogetherAPI --> ExecutionResult2["Execution Result"]
    
    ExecutionResult1 --> StandardizedFormat["Standardized Result Format"]
    ExecutionResult2 --> StandardizedFormat
```

Sources: [open_data_scientist/utils/executors.py:99-118](), [open_data_scientist/utils/executors.py:120-189](), [open_data_scientist/utils/executors.py:286-323]()

### Backend Implementation Details

The factory function `execute_code_factory()` performs the following operations:

1. **Type Validation**: Checks if type is "internal" or "tci"
2. **Health Verification**: For internal execution, validates Docker service availability at `localhost:8123`
3. **Function Return**: Returns the appropriate executor function

Both executor functions (`execute_code_internal` and `execute_code_tci`) return results in a standardized format that can be processed by the result processing pipeline.

## File Management System

The system provides comprehensive file handling capabilities for both execution backends, with functions for collecting, uploading, and managing data files.

### File Collection and Upload Flow

```mermaid
graph TD
    DataDirectory["data_dir parameter"] --> collect_files["collect_files(directory)"]
    
    collect_files --> PathExists{"Path exists?"}
    PathExists -->|"No"| EmptyList["return []"]
    PathExists -->|"Yes"| FileLoop["rglob('*') iteration"]
    
    FileLoop --> FileCheck{"is_file() and not hidden?"}
    FileCheck -->|"Yes"| FileTypeCheck{"File type check"}
    FileCheck -->|"No"| FileLoop
    
    FileTypeCheck --> TextFiles[".csv, .txt, .json, .py, .log"]
    FileTypeCheck --> ExcelFiles[".xlsx, .xls (skipped)"]
    
    TextFiles --> FileDict["File dict: name, encoding, content"]
    FileDict --> FilesList["List of file dicts"]
    
    FilesList --> UploadBranch{"Upload destination?"}
    UploadBranch -->|"TCI"| upload_files_tci["upload_files_tci()"]
    UploadBranch -->|"Internal"| upload_file_internal["upload_file_internal()"]
    
    upload_files_tci --> TCISession["TCI Session with files"]
    upload_file_internal --> DockerUpload["Docker /upload endpoint"]
```

Sources: [open_data_scientist/utils/executors.py:17-56](), [open_data_scientist/utils/executors.py:325-366](), [open_data_scientist/utils/executors.py:192-284]()

### Session Management with Data

The `create_tci_session_with_data()` function orchestrates the complete process of file collection and session initialization:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `collect_files(data_dir)` | Gather all valid files from directory |
| 2 | `upload_files_tci(files)` | Upload files and create TCI session |
| 3 | Session ID extraction | Return session ID for subsequent executions |

## Image Processing and Storage

The system handles plot and image outputs from executed code, providing both immediate display and persistent storage capabilities.

### Image Handling Pipeline

```mermaid
graph TD
    ExecutionOutput["Code execution output"] --> ImageDetection{"Contains image/png?"}
    
    ImageDetection -->|"Yes"| Base64Data["Base64 image data"]
    ImageDetection -->|"No"| TextOutput["Text output only"]
    
    Base64Data --> TwoPath{"Processing path"}
    
    TwoPath --> UserDisplay["display_image() for user"]
    TwoPath --> ModelHistory["save_image_to_disk() for model"]
    
    UserDisplay --> IPythonDisplay["IPython.display.Image"]
    ModelHistory --> FilenameGeneration["Generate timestamp filename"]
    
    FilenameGeneration --> FileWrite["Write PNG to disk"]
    FileWrite --> FilenameReturn["Return filename to model"]
    
    FilenameReturn --> ExecutionSummary["Execution summary with filename"]
    ExecutionSummary --> ModelContext["Model conversation context"]
```

Sources: [open_data_scientist/utils/strings.py:281-284](), [open_data_scientist/utils/strings.py:287-306](), [open_data_scientist/utils/strings.py:229-241]()

### Filename Generation Strategy

The image saving functionality uses timestamp-based naming:

- Single image: `plot_YYYYMMDD_HHMMSS.png`
- Multiple images: `plot_1_YYYYMMDD_HHMMSS.png`, `plot_2_YYYYMMDD_HHMMSS.png`, etc.

The `sanitize_filename()` function ensures safe filenames by removing invalid characters and limiting length.

## Internal Data Structures and Utilities

The utilities module provides several helper functions and data structures that support the overall system operation.

### Key Utility Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `get_execution_summary()` | Create model-readable execution summary | `execution_result: Dict` | `str` |
| `print_rich_execution_result()` | Display formatted results to user | `execution_result: dict` | Console output |
| `sanitize_filename()` | Clean filenames for safe storage | `filename: str` | Sanitized string |
| `_parse_execution_result()` | Parse raw execution output | `execution_result: dict` | `ParsedExecutionResult` |

### Rich Console Integration

The system uses the Rich library for enhanced console output, providing:

- **Panel formatting**: Bordered output boxes with status indicators
- **Color coding**: Green for success, yellow for warnings/errors
- **Output truncation**: Long outputs are truncated with continuation indicators
- **Error highlighting**: Clear visual distinction for error states

Sources: [open_data_scientist/utils/strings.py:308-373](), [open_data_scientist/utils/strings.py:8-13](), [open_data_scientist/utils/strings.py:374-387]()

---

