<!-- source: DeepWiki mcp.deepwiki.com · repo dscharrer/innoextract · page 2 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/debug.hpp](src/cli/debug.hpp)
- [src/cli/extract.cpp](src/cli/extract.cpp)
- [src/cli/extract.hpp](src/cli/extract.hpp)
- [src/cli/main.cpp](src/cli/main.cpp)

</details>



The Command Line Interface system provides the primary user-facing interface for innoextract, handling argument parsing, option validation, and orchestrating the extraction process. This system serves as the entry point and coordination layer between user input and the core processing engine.

For information about the core extraction algorithms and stream processing, see [Core Processing Engine](#4) and [Stream Processing Pipeline](#5). For details about console output and user interface utilities, see [Console I/O and User Interface](#6.1).

## Architecture Overview

The CLI system is organized around a main application flow that parses command-line arguments, validates options, and delegates to the extraction engine. The system supports multiple operation modes (extract, list, test, info) and provides extensive configuration options for customizing behavior.

### CLI System Components

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()"]
        get_command["get_command()"]
        ExitValues["ExitValues enum"]
    end
    
    subgraph "Option Processing"
        po_desc["po::options_description"]
        po_variables["po::variables_map"]
        extract_opts["extract_options struct"]
    end
    
    subgraph "Output Functions"
        print_version["print_version()"]
        print_help["print_help()"] 
        print_license["print_license()"]
    end
    
    subgraph "Core Processing"
        process_file["process_file()"]
        filter_entries["filter_entries()"]
        print_file_info["print_file_info()"]
    end
    
    main --> get_command
    main --> po_desc
    po_desc --> po_variables
    po_variables --> extract_opts
    main --> print_version
    main --> print_help
    main --> print_license
    extract_opts --> process_file
    process_file --> filter_entries
    process_file --> print_file_info
```

Sources: [src/cli/main.cpp:122-501](), [src/cli/extract.hpp:49-118](), [src/cli/extract.cpp:914-1422]()

### Command Line Argument Categories

The CLI system organizes options into logical categories for better user experience and maintainability:

| Category | Purpose | Key Options |
|----------|---------|-------------|
| Generic | Basic help and version info | `--help`, `--version`, `--license` |
| Actions | Operation modes | `--extract`, `--list`, `--test`, `--info` |
| Modifiers | Extraction behavior | `--output-dir`, `--password`, `--collisions` |
| Filters | Content selection | `--language`, `--include`, `--exclude-temp` |
| Display | Output formatting | `--quiet`, `--silent`, `--color`, `--progress` |

Sources: [src/cli/main.cpp:124-194]()

## Main Application Flow

The main application follows a structured initialization and processing pattern:

### Application Initialization Flow

```mermaid
graph TD
    start["main() entry"] --> parse_args["Parse command line arguments"]
    parse_args --> validate["Validate options"]
    validate --> setup_output["Setup color/progress output"]
    setup_output --> check_help["Check for help/version requests"]
    check_help --> init_options["Initialize extract_options"]
    init_options --> process_loop["Process input files"]
    process_loop --> cleanup["Cleanup and exit"]
    
    parse_args --> parse_error["Parse error"]
    parse_error --> exit_user_error["Exit with ExitUserError"]
    
    process_loop --> file_error["File processing error"]
    file_error --> suggest_bug["Suggest bug report"]
    suggest_bug --> exit_data_error["Exit with ExitDataError"]
```

Sources: [src/cli/main.cpp:122-501]()

### Exit Status Handling

The application defines three exit status codes to communicate different types of failures:

```cpp
enum ExitValues {
    ExitSuccess = 0,      // Normal completion
    ExitUserError = 1,    // Invalid command line arguments
    ExitDataError = 2     // File processing errors
};
```

Sources: [src/cli/main.cpp:49-53]()

## Extract Options Structure

The `extract_options` struct serves as the central configuration object that controls all aspects of the extraction process:

### Option Categories and Dependencies

```mermaid
graph LR
    subgraph "Output Control"
        quiet["quiet"]
        silent["silent"] 
        warn_unused["warn_unused"]
    end
    
    subgraph "Operation Modes"
        list["list"]
        test["test"] 
        extract["extract"]
        list_languages["list_languages"]
        gog_game_id["gog_game_id"]
        show_password["show_password"]
    end
    
    subgraph "File Processing"
        preserve_file_times["preserve_file_times"]
        local_timestamps["local_timestamps"]
        extract_temp["extract_temp"]
        extract_unknown["extract_unknown"]
    end
    
    subgraph "Filtering"
        language["language"]
        language_only["language_only"]
        include["include[]"]
        collisions["collisions"]
    end
    
    subgraph "Security"
        password["password"]
        check_password["check_password"]
    end
    
    silent --> quiet
    extract --> preserve_file_times
    preserve_file_times --> local_timestamps
    password --> check_password
```

Sources: [src/cli/extract.hpp:49-118]()

## File Processing Pipeline

The core file processing occurs in the `process_file()` function, which coordinates multiple subsystems:

### Processing Stages

```mermaid
graph TD
    input["Input File"] --> validate_input["Validate file access"]
    validate_input --> load_offsets["Load file offsets"]
    load_offsets --> version_check["Check data version"]
    version_check --> load_info["Load setup info"]
    load_info --> filter_entries["Filter entries"]
    filter_entries --> create_output["Create output directories"]
    create_output --> process_chunks["Process chunks and files"]
    process_chunks --> verify_checksums["Verify checksums"]
    verify_checksums --> set_timestamps["Set file timestamps"]
    set_timestamps --> cleanup["Cleanup"]
    
    version_check --> data_version_only["Data version mode"]
    data_version_only --> exit_early["Exit early"]
    
    load_info --> debug_dump["Debug header dump"]
    debug_dump --> exit_early
```

Sources: [src/cli/extract.cpp:914-1422]()

### Entry Filtering System

The system implements sophisticated filtering to determine which files and directories to process:

```mermaid
graph LR
    subgraph "Input Entries"
        files["setup::file_entry[]"]
        directories["setup::directory_entry[]"]
    end
    
    subgraph "Filters"
        temp_filter["Temporary file filter"]
        lang_filter["Language filter"] 
        path_filter["Path inclusion filter"]
        collision_handler["Collision handler"]
    end
    
    subgraph "Output Collections"
        processed_files["FilesMap"]
        processed_dirs["DirectoriesMap"]
    end
    
    files --> temp_filter
    files --> lang_filter
    directories --> temp_filter
    directories --> lang_filter
    
    temp_filter --> path_filter
    lang_filter --> path_filter
    path_filter --> collision_handler
    
    collision_handler --> processed_files
    collision_handler --> processed_dirs
```

Sources: [src/cli/extract.cpp:740-898]()

## Collision Handling

The system provides multiple strategies for handling filename collisions:

### Collision Resolution Strategies

| Strategy | Enum Value | Behavior |
|----------|------------|----------|
| Overwrite | `OverwriteCollisions` | Replace existing files based on version/timestamp rules |
| Rename | `RenameCollisions` | Rename conflicting files with suffixes |
| Rename All | `RenameAllCollisions` | Rename all conflicting files, including first occurrence |
| Error | `ErrorOnCollisions` | Abort processing on any collision |

The collision handling logic includes version comparison, timestamp checking, and intelligent suffix generation:

```cpp
// Suffix generation uses component, language, and architecture info
if (!common_component && !file.components.empty()) {
    oss << '#' << file.components;
}
if (!common_language && !file.languages.empty()) {
    oss << '@' << file.languages;
}
```

Sources: [src/cli/extract.cpp:533-620](), [src/cli/extract.hpp:42-47]()

## Debug and Information Display

The CLI system provides extensive information display capabilities:

### Information Display Modes

```mermaid
graph TB
    subgraph "Info Display Functions"
        print_file_info["print_file_info()"]
        print_filter_info["print_filter_info()"]
        print_size_info["print_size_info()"]
        print_checksum_info["print_checksum_info()"]
    end
    
    subgraph "Debug Functions"
        print_offsets["print_offsets()"]
        print_info_debug["print_info()"]
        dump_headers["dump_headers()"]
    end
    
    subgraph "Output Formatting"
        color_support["Color output"]
        progress_bars["Progress bars"]
        quiet_modes["Quiet/silent modes"]
    end
    
    print_file_info --> print_filter_info
    print_file_info --> print_size_info
    print_file_info --> print_checksum_info
    print_file_info --> color_support
    print_file_info --> progress_bars
```

Sources: [src/cli/extract.cpp:318-730](), [src/cli/debug.hpp:35-47]()

The information display system supports multiple output formats and verbosity levels, with special handling for silent mode operations and structured data output for scripting use.

---

