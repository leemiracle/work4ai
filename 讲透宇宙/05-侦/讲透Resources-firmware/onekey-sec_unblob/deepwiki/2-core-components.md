<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/unblob/cli.py](python/unblob/cli.py)
- [python/unblob/doc.py](python/unblob/doc.py)
- [python/unblob/extractor.py](python/unblob/extractor.py)
- [python/unblob/extractors/command.py](python/unblob/extractors/command.py)
- [python/unblob/file_utils.py](python/unblob/file_utils.py)
- [python/unblob/finder.py](python/unblob/finder.py)
- [python/unblob/handlers/archive/netgear/trx.py](python/unblob/handlers/archive/netgear/trx.py)
- [python/unblob/handlers/compression/uzip.py](python/unblob/handlers/compression/uzip.py)
- [python/unblob/handlers/filesystem/romfs.py](python/unblob/handlers/filesystem/romfs.py)
- [python/unblob/hookspecs.py](python/unblob/hookspecs.py)
- [python/unblob/iter_utils.py](python/unblob/iter_utils.py)
- [python/unblob/logging.py](python/unblob/logging.py)
- [python/unblob/models.py](python/unblob/models.py)
- [python/unblob/plugins.py](python/unblob/plugins.py)
- [python/unblob/processing.py](python/unblob/processing.py)
- [python/unblob/report.py](python/unblob/report.py)
- [python/unblob/testing.py](python/unblob/testing.py)
- [tests/extractors/test_command.py](tests/extractors/test_command.py)
- [tests/test_extracted_file_cleanup.py](tests/test_extracted_file_cleanup.py)
- [tests/test_file_utils.py](tests/test_file_utils.py)
- [tests/test_logging.py](tests/test_logging.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)
- [vulture_whitelist.py](vulture_whitelist.py)

</details>



This page provides an overview of the main components that make up unblob's architecture. Unblob is a tool designed to extract files from binary blobs, and its core components work together to identify, analyze, and extract content from various file formats. This document serves as a foundational reference for understanding how unblob is structured internally.

For detailed information about specific components, refer to the dedicated child pages:
- [Processing Engine](#2.1)
- [File Utilities](#2.2)
- [Handlers](#2.3) 
- [Extractors](#2.4)
- [Sandboxing](#2.5)

## System Architecture Overview

The diagram below illustrates the high-level architecture of unblob, mapping natural language concepts to the primary code entities:

```mermaid
graph TD
    User["User"] -->|"invokes"| CLI["cli.py"]
    CLI -->|"parses arguments"| ExtractionConfig["ExtractionConfig"]
    CLI -->|"calls"| ProcessFile["process_file"]
    
    ProcessFile -->|"uses"| Finder["finder.py: search_chunks"]
    ProcessFile -->|"uses"| Processor["Processor"]
    ProcessFile -->|"generates"| Reports["ProcessResult"]
    
    Finder -->|"searches with"| HyperscanDB["Hyperscan Database"]
    Finder -->|"identifies"| ValidChunks["ValidChunk"]
    Finder -->|"identifies"| UnknownChunks["UnknownChunk"]
    
    HyperscanDB -->|"built from"| Handlers["Handler.PATTERNS"]
    
    Processor -->|"manages"| Pool["pool.py: make_pool"]
    Processor -->|"orchestrates"| Task["Task"]
    
    Task -->|"carves"| extractor["extractor.py: carve_valid_chunk"]
    Task -->|"uses"| Extractors["Extractor classes"]
    
    Extractors -->|"operates within"| Sandbox["sandbox.py: Sandbox"]
    Extractors -->|"uses"| FileUtils["file_utils.py"]
```

Sources: [python/unblob/cli.py:212-333](), [python/unblob/processing.py:132-165](), [python/unblob/processing.py:168-191](), [python/unblob/finder.py:1-50]()

## ExtractionConfig

The `ExtractionConfig` class serves as the central configuration for the extraction process. It contains all parameters that control unblob's behavior, such as recursion depth, parallel processing counts, and filter rules.

```mermaid
classDiagram
    class ExtractionConfig {
        +Path extract_root
        +bool force_extract
        +int randomness_depth
        +bool randomness_plot
        +int max_depth
        +Iterable skip_magic
        +Iterable skip_extension
        +bool skip_extraction
        +int process_num
        +bool keep_extracted_chunks
        +str extract_suffix
        +str carve_suffix
        +Handlers handlers
        +DirectoryHandlers dir_handlers
        +int verbose
        +type progress_reporter
        +get_extract_dir_for(path) Path
        +get_carve_dir_for(path) Path
    }
```

The `ExtractionConfig` class provides methods to determine output paths for extraction:
- `get_extract_dir_for(path)`: Returns the directory where extracted content will be placed, typically appending `_extract` [python/unblob/processing.py:125-126]().
- `get_carve_dir_for(path)`: Returns the directory where carved chunks will be placed [python/unblob/processing.py:128-129]().

Sources: [python/unblob/processing.py:92-130](), [python/unblob/processing.py:55-83]()

## Processing Engine

The Processing Engine orchestrates the extraction workflow. It uses a multiprocessing pool to handle recursive extraction of discovered files.

### Orchestration Logic

```mermaid
classDiagram
    class Processor {
        +ExtractionConfig config
        +process_task(task) TaskResult
    }
    
    class Task {
        +Path path
        +int depth
        +str blob_id
        +bool is_multi_file
    }
    
    class TaskResult {
        +Task task
        +list reports
        +list subtasks
        +add_report(report)
        +add_subtask(task)
    }
    
    Processor --> TaskResult : produces
    TaskResult --> Task : generates subtasks
```

The processing flow works as follows:
1. `process_file` is the entry point that initiates processing [python/unblob/processing.py:132-134]().
2. It creates an initial `Task` and calls `_process_task` [python/unblob/processing.py:160-165]().
3. `_process_task` initializes a `Processor` and a process pool via `make_pool` [python/unblob/processing.py:168-191]().
4. The `Processor.process_task` method identifies chunks in a file and triggers extraction [python/unblob/processing.py:169-170]().
5. If extraction results in new files, new `Task` objects are created and submitted back to the pool [python/unblob/processing.py:177-178]().

For details, see [Processing Engine](#2.1).

Sources: [python/unblob/processing.py:132-191](), [python/unblob/models.py:109-114]()

## File Utilities

File Utilities provide safe and efficient ways to interact with the file system, specifically focusing on memory-mapped access and path security.

- **`File` Class**: Inherits from `mmap.mmap` to provide efficient random access to large binary blobs [python/unblob/file_utils.py:46-58]().
- **`StructParser`**: A wrapper around `dissect.cstruct` for parsing binary headers using C-like structure definitions [python/unblob/file_utils.py:17-18](), [python/unblob/models.py:15]().
- **Path Security**: The `is_safe_path` function prevents path traversal attacks by ensuring resolved paths remain within the intended base directory [python/unblob/file_utils.py:34-39]().

For details, see [File Utilities](#2.2).

Sources: [python/unblob/file_utils.py:34-101](), [tests/test_file_utils.py:117-136]()

## Handlers and Extractors

Handlers and Extractors are the functional units that understand specific file formats.

### Handlers
Handlers define how to identify a format and calculate its boundaries.
- **`ValidChunk`**: Represents a specific range of bytes identified by a handler [python/unblob/models.py:178-206]().
- **`calculate_chunk`**: The core logic implemented by handlers to determine the exact size of a file format once a pattern match is found [python/unblob/models.py:182]().

### Extractors
Extractors handle the actual unpacking of the data.
- **`Command` Extractor**: Executes external tools (like `7z` or `tar`) to perform extraction [python/unblob/extractors/command.py:25-50]().
- **`DirectoryExtractor`**: Handles formats that span multiple files or require directory-level processing [python/unblob/models.py:36]().

For details, see [Handlers](#2.3) and [Extractors](#2.4).

Sources: [python/unblob/models.py:178-206](), [python/unblob/extractors/command.py:25-113]()

## Sandboxing

The Sandboxing system provides security by restricting file system access during the execution of external extraction tools.

- **`Sandbox`**: Orchestrates the execution environment, using `Landlock` on Linux to enforce access rules [python/unblob/sandbox.py:41]().
- **Access Control**: Rules define which directories are readable or writable, preventing malicious blobs from writing outside the extraction root [python/unblob/report.py:133-139]().

For details, see [Sandboxing](#2.5).

Sources: [python/unblob/sandbox.py:32-122](), [python/unblob/cli.py:41]()

## Data Models and Reporting

Unblob uses Pydantic models to represent the state and results of the extraction process.

| Model | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Blob** | Base identifier for any data chunk | `python/unblob/models.py:Blob` |
| **ValidChunk** | A chunk identified by a handler | `python/unblob/models.py:ValidChunk` |
| **UnknownChunk** | Gaps between identified chunks | `python/unblob/models.py:UnknownChunk` |
| **TaskResult** | Result of processing a single task | `python/unblob/models.py:TaskResult` |
| **ProcessResult** | Final collection of all results | `python/unblob/models.py:ProcessResult` |

Reports are structured as a hierarchy of `Report` classes, including `StatReport` for file metadata, `HashReport` for integrity, and `ChunkReport` for extraction details [python/unblob/report.py:34-261]().

Sources: [python/unblob/models.py:117-261](), [python/unblob/report.py:34-261]()

---

