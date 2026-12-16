<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 9 Batch Processing · fetched 2026-11-16 -->

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UniExtract.au3](UniExtract.au3)
- [todo.txt](todo.txt)

</details>



Batch Processing in Universal Extractor 2 allows users to queue multiple files for extraction, processing them sequentially without requiring manual intervention for each file. This functionality is particularly useful when extracting numerous archive files or when working with directories containing multiple extractable files.

## Overview

Universal Extractor's batch processing system manages a queue of files to be extracted, enabling users to add files to the queue through various methods and process them one after another automatically. This document explains how to use batch processing, how it works internally, and its limitations.

## Enabling Batch Processing

Batch processing is controlled by a global setting in Universal Extractor. By default, batch processing is disabled (`$batchEnabled = 0`).

Sources: [UniExtract.au3:140]()

## Adding Files to Batch Queue

### Via GUI

When batch processing is enabled, Universal Extractor provides GUI options to add files to the batch queue. The main interface includes a "Batch" button that allows users to add the current file to the batch queue instead of extracting it immediately.

### Adding Directories

When a directory is provided as input instead of a file, Universal Extractor will add all extractable files in that directory to the batch queue:

```mermaid
flowchart TD
    A["User provides directory as input"] --> B["_IsDirectory($file) check"]
    B -->|"Yes"| C["GUI_Batch_AddDirectory($file)"]
    C --> D["Add files to batch queue"]
    D --> E["terminate($STATUS_BATCH)"]
    B -->|"No"| F["Process as regular file"]
```

Sources: [UniExtract.au3:380-383]()

### Via Command Line

Universal Extractor provides command-line parameters for batch processing:

- `/batch`: Adds the current file to the batch queue instead of extracting it immediately
- `/batchclear`: Clears the batch queue

```mermaid
flowchart TD
    A["Command line parsing"] --> B{"Command check"}
    B -->|"/batch"| C["AddToBatch()"]
    C --> D["terminate($STATUS_SILENT)"]
    B -->|"/batchclear"| E["GUI_Batch_Clear()"]
    E --> F["terminate($STATUS_SILENT)"]
    B -->|"other commands"| G["Continue normal processing"]
```

Sources: [UniExtract.au3:631-633](), [UniExtract.au3:687-690]()

## Batch Queue Management

### Queue Storage

Universal Extractor maintains a batch queue file at the location specified by `$batchQueue` (default: `$settingsdir & "\batch.queue"`). This file contains the list of files waiting to be processed.

Sources: [UniExtract.au3:148](), [UniExtract.au3:730-731]()

### Multiple Instances Handling

When Universal Extractor detects that another instance is already running and extraction is enabled, it automatically adds the current file to the batch queue instead of attempting to process it immediately, then terminates with a silent status:

```mermaid
flowchart TD
    A["Application starts"] --> B["Check for mutex ($hMutex)"]
    B -->|"Mutex = 0 (another instance running) AND $extract = True"| C["AddToBatch()"]
    C --> D["terminate($STATUS_SILENT)"]
    B -->|"No other instance or not extracting"| E["StartExtraction()"]
```

Sources: [UniExtract.au3:366-369]()

## Batch Processing Workflow

The following diagram illustrates the overall workflow of batch processing in Universal Extractor 2:

```mermaid
sequenceDiagram
    participant User
    participant GUI as GUI System
    participant Core as Core System
    participant Batch as Batch Queue
    participant Extraction as Extraction Engine
    
    User->>GUI: Add file(s) to batch
    GUI->>Batch: Store file path in batch queue
    
    loop For each file in queue
        Batch->>Core: Provide next file
        Core->>Extraction: Process file
        Extraction-->>Core: Return extraction result
        Core->>Batch: Mark file as processed
        Core->>GUI: Update status (if visible)
    end
    
    Batch-->>GUI: Queue empty notification
    GUI-->>User: Processing complete
```

## Interacting with Other Components

Batch processing interacts with several other components of Universal Extractor 2:

```mermaid
graph TD
    subgraph "Batch Processing System"
        A["Batch Queue File"]
        B["AddToBatch() Function"]
        C["GUI_Batch_AddDirectory() Function"]
        D["GUI_Batch_Clear() Function"]
    end
    
    subgraph "Core System"
        E["StartExtraction() Function"]
        F["ParseCommandLine() Function"]
    end
    
    subgraph "User Interface"
        G["Main GUI"]
        H["Command Line Interface"]
    end
    
    G -->|"Add to batch button"| B
    H -->|"/batch parameter"| B
    H -->|"/batchclear parameter"| D
    
    B --> A
    C --> A
    D --> A
    
    A --> E
    F -->|"Process batch commands"| B
    F -->|"Process batch commands"| D
    
    E -->|"Check if directory"| C
```

Sources: [UniExtract.au3:366-369](), [UniExtract.au3:380-383](), [UniExtract.au3:631-633](), [UniExtract.au3:687-690]()

## Limitations and Considerations

There are some important considerations when using batch processing:

1. **User Interaction**: Batch processing may stop if an extractor requires user input, such as password prompts or confirmation dialogs. As noted in the todo list, it's recommended to ensure output files don't already exist to avoid interruptions.

2. **Instance Management**: When batch processing is active and a new instance of Universal Extractor is launched, the new instance will add its file to the batch queue and exit, allowing the existing instance to handle the queue.

3. **Directory Handling**: When a directory is provided as input, Universal Extractor will add all suitable files from that directory to the batch queue rather than attempting to extract the directory itself.

Sources: [todo.txt:54]()

## Command-Line Usage Examples

To add a file to the batch queue:
```
UniExtract.exe "C:\path\to\archive.zip" /batch
```

To clear the batch queue:
```
UniExtract.exe /batchclear
```

## Related Wiki Pages

For information about command-line parameters in general, see [Command-line Interface](#2.3).

For information about how extracted files are processed, see [Extraction Process](#2.2).

---

