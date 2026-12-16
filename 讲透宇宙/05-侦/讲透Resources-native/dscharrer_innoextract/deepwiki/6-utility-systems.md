<!-- source: DeepWiki mcp.deepwiki.com · repo dscharrer/innoextract · page 6 Utility Systems · fetched 2026-11-16 -->

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/PrintConfiguration.cmake](cmake/PrintConfiguration.cmake)
- [cmake/cpplint.py](cmake/cpplint.py)
- [src/setup/message.cpp](src/setup/message.cpp)
- [src/util/console.cpp](src/util/console.cpp)
- [src/util/console.hpp](src/util/console.hpp)
- [src/util/encoding.cpp](src/util/encoding.cpp)
- [src/util/encoding.hpp](src/util/encoding.hpp)
- [src/util/fstream.hpp](src/util/fstream.hpp)
- [src/util/load.cpp](src/util/load.cpp)
- [src/util/load.hpp](src/util/load.hpp)
- [src/util/time.cpp](src/util/time.cpp)
- [src/util/time.hpp](src/util/time.hpp)
- [src/util/windows.cpp](src/util/windows.cpp)
- [src/util/windows.hpp](src/util/windows.hpp)

</details>



The utility systems provide foundational infrastructure for cross-platform compatibility, user interface elements, data conversion, and file system operations. These systems abstract platform-specific functionality and provide consistent interfaces for console I/O, text encoding conversion, time handling, and binary data loading across different operating systems.

For information about the cryptographic utilities, see [Cryptography and Security](#7). For build system utilities, see [Build System](#3).

## Overview

The utility infrastructure is organized into several interconnected subsystems that handle different aspects of platform abstraction and data processing. The main components work together to provide a robust foundation for the extraction engine.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CONSOLE[console.cpp<br/>"Console I/O System"]
        PROGRESS[progress<br/>"Progress Bar Manager"]
        COLOR[color<br/>"Terminal Color System"]
    end
    
    subgraph "Data Processing Layer"
        ENCODING[encoding.cpp<br/>"Text Encoding Converter"]
        LOAD[load.cpp<br/>"Binary Data Loader"]
        UTF8[wtf8_to_utf16le<br/>"UTF Conversion"]
    end
    
    subgraph "System Interface Layer"
        TIME[time.cpp<br/>"File Time Manager"]
        WINDOWS[windows.cpp<br/>"Windows Compatibility"]
        FSTREAM[fstream.hpp<br/>"Unicode File Streams"]
    end
    
    subgraph "Configuration Layer"
        PRINT_CONFIG[PrintConfiguration.cmake<br/>"Build Config Display"]
    end
    
    CONSOLE --> COLOR
    CONSOLE --> PROGRESS
    ENCODING --> UTF8
    ENCODING --> LOAD
    TIME --> FSTREAM
    WINDOWS --> CONSOLE
    WINDOWS --> ENCODING
    WINDOWS --> FSTREAM
    
    classDef core fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef platform fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef config fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    
    class CONSOLE,ENCODING,TIME core
    class WINDOWS,FSTREAM platform
    class PRINT_CONFIG config
```

**Sources:** [src/util/console.cpp:1-425](), [src/util/encoding.cpp:1-899](), [src/util/time.cpp:1-338](), [src/util/windows.cpp:1-534]()

## Console I/O System

The console system provides cross-platform terminal output with color support, progress bars, and proper Unicode handling. The system automatically detects terminal capabilities and adjusts output accordingly.

```mermaid
graph TB
    subgraph "Color Management"
        COLOR_INIT[color::init<br/>"Initialize Terminal Colors"]
        SHELL_CMD[shell_command<br/>"ANSI Escape Sequences"]
        COLOR_DETECT[is_tty<br/>"Terminal Detection"]
    end
    
    subgraph "Progress Display"
        PROGRESS_CLASS[progress<br/>"Progress Bar Controller"]
        PROGRESS_SHOW[progress::show<br/>"Bounded Progress Display"]
        PROGRESS_UNBOUNDED[progress::show_unbounded<br/>"Unbounded Progress Display"]
        PROGRESS_UPDATE[progress::update<br/>"Progress Value Updates"]
    end
    
    subgraph "Platform Abstraction"
        SCREEN_WIDTH[get_screen_width<br/>"Terminal Width Detection"]
        ISATTY[isatty<br/>"Terminal Type Check"]
        CLEAR_MODE[ClearMode<br/>"Line Clearing Strategy"]
    end
    
    COLOR_INIT --> COLOR_DETECT
    COLOR_INIT --> SHELL_CMD
    PROGRESS_CLASS --> PROGRESS_SHOW
    PROGRESS_CLASS --> PROGRESS_UNBOUNDED
    PROGRESS_CLASS --> PROGRESS_UPDATE
    PROGRESS_SHOW --> SCREEN_WIDTH
    PROGRESS_SHOW --> CLEAR_MODE
    SCREEN_WIDTH --> ISATTY
    
    classDef color fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef progress fill:#e8eaf6,stroke:#3f51b5,stroke-width:2px
    classDef platform fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    
    class COLOR_INIT,SHELL_CMD,COLOR_DETECT color
    class PROGRESS_CLASS,PROGRESS_SHOW,PROGRESS_UNBOUNDED,PROGRESS_UPDATE progress
    class SCREEN_WIDTH,ISATTY,CLEAR_MODE platform
```

The console system implements several key components:

| Component | Function | Platform Support |
|-----------|----------|-------------------|
| `color::init()` | Initialize terminal color support | Unix/Windows |
| `progress` class | Manage progress bar display and updates | Cross-platform |
| `shell_command` | ANSI escape sequence wrapper | Terminal-dependent |
| `isatty()` | Detect if output is connected to terminal | Platform-specific |

The progress bar system supports both bounded and unbounded progress indicators with automatic rate limiting and terminal width detection.

**Sources:** [src/util/console.cpp:66-159](), [src/util/console.hpp:37-162](), [src/util/console.cpp:214-424]()

## Text Encoding System

The encoding system handles conversion between various character encodings and UTF-8, with special support for Windows codepages and Unicode formats. The system provides fallback mechanisms and cross-platform compatibility.

```mermaid
graph TB
    subgraph "UTF Conversion Core"
        UTF16_TO_WTF8[utf16le_to_wtf8<br/>"UTF-16 to WTF-8 Converter"]
        WTF8_TO_UTF16[wtf8_to_utf16le<br/>"WTF-8 to UTF-16 Converter"]
        UTF8_FIND_END[wtf8_find_end<br/>"UTF-8 Boundary Detection"]
    end
    
    subgraph "Encoding Detection"
        CODEPAGE_MAP[get_encoding_name<br/>"Codepage Name Mapping"]
        EXTENDED_ASCII[is_extended_ascii<br/>"ASCII Extension Check"]
        UTF8_CHECK[is_utf8<br/>"UTF-8 Validation"]
    end
    
    subgraph "Conversion Backends"
        ICONV_BACKEND[to_utf8_iconv<br/>"iconv Backend"]
        WIN32_BACKEND[to_utf8_win32<br/>"Windows API Backend"]
        FALLBACK_BACKEND[to_utf8_fallback<br/>"Fallback Converter"]
        WINDOWS1252[windows1252_to_utf8<br/>"Windows-1252 Converter"]
    end
    
    subgraph "Binary Data Loading"
        BINARY_STRING[binary_string<br/>"Length-prefixed String Loader"]
        ENCODED_STRING[encoded_string<br/>"Encoded String Loader"]
        ANSI_STRING[ansi_string<br/>"Windows-1252 String Loader"]
    end
    
    UTF16_TO_WTF8 --> UTF8_FIND_END
    WTF8_TO_UTF16 --> UTF8_FIND_END
    CODEPAGE_MAP --> EXTENDED_ASCII
    EXTENDED_ASCII --> UTF8_CHECK
    
    ICONV_BACKEND --> CODEPAGE_MAP
    WIN32_BACKEND --> UTF16_TO_WTF8
    WIN32_BACKEND --> WTF8_TO_UTF16
    FALLBACK_BACKEND --> UTF8_FIND_END
    
    ENCODED_STRING --> BINARY_STRING
    ENCODED_STRING --> ICONV_BACKEND
    ENCODED_STRING --> WIN32_BACKEND
    ENCODED_STRING --> FALLBACK_BACKEND
    ANSI_STRING --> WINDOWS1252
    
    classDef utf fill:#e3f2fd,stroke:#0277bd,stroke-width:2px
    classDef detect fill:#fff8e1,stroke:#f57c00,stroke-width:2px
    classDef backend fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef loading fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    
    class UTF16_TO_WTF8,WTF8_TO_UTF16,UTF8_FIND_END utf
    class CODEPAGE_MAP,EXTENDED_ASCII,UTF8_CHECK detect
    class ICONV_BACKEND,WIN32_BACKEND,FALLBACK_BACKEND,WINDOWS1252 backend
    class BINARY_STRING,ENCODED_STRING,ANSI_STRING loading
```

The encoding system supports multiple conversion backends with automatic fallback:

| Backend | Platform | Codepage Support |
|---------|----------|------------------|
| `iconv` | Unix/Linux | Comprehensive |
| Win32 API | Windows | Windows codepages |
| Built-in | All | UTF-16, Windows-1252, ASCII |
| Fallback | All | ASCII-only with replacement |

**Sources:** [src/util/encoding.cpp:82-896](), [src/util/encoding.hpp:36-194](), [src/util/load.cpp:28-71](), [src/util/load.hpp:41-226]()

## Time Handling System

The time system provides cross-platform file timestamp manipulation and time zone conversion. It handles platform-specific time representations and file system timestamp precision differences.

```mermaid
graph TB
    subgraph "Time Conversion"
        PARSE_TIME[parse_time<br/>"UTC Time to Timestamp"]
        FORMAT_TIME[format_time<br/>"Timestamp to UTC Time"]
        TO_LOCAL[to_local_time<br/>"UTC to Local Conversion"]
        SET_TIMEZONE[set_local_timezone<br/>"Timezone Configuration"]
    end
    
    subgraph "File Operations"
        SET_FILE_TIME[set_file_time<br/>"File Timestamp Setter"]
        UTIMENSAT[utimensat<br/>"Nanosecond Precision (Linux)"]
        FILETIME[to_filetime<br/>"Windows FILETIME Conversion"]
        UTIMES[utimes<br/>"Microsecond Precision (POSIX)"]
    end
    
    subgraph "Platform Backends"
        TIMEGM[timegm<br/>"GNU/BSD Extension"]
        GMTIME_R[gmtime_r<br/>"Thread-safe POSIX"]
        WIN32_TIME[SystemTimeToFileTime<br/>"Windows Time API"]
        BOOST_FALLBACK[boost::filesystem::last_write_time<br/>"Boost Fallback"]
    end
    
    PARSE_TIME --> TIMEGM
    PARSE_TIME --> WIN32_TIME
    FORMAT_TIME --> GMTIME_R
    FORMAT_TIME --> WIN32_TIME
    SET_FILE_TIME --> UTIMENSAT
    SET_FILE_TIME --> FILETIME
    SET_FILE_TIME --> UTIMES
    SET_FILE_TIME --> BOOST_FALLBACK
    TO_LOCAL --> PARSE_TIME
    TO_LOCAL --> FORMAT_TIME
    
    classDef conversion fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    classDef file fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef platform fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px
    
    class PARSE_TIME,FORMAT_TIME,TO_LOCAL,SET_TIMEZONE conversion
    class SET_FILE_TIME,UTIMENSAT,FILETIME,UTIMES file
    class TIMEGM,GMTIME_R,WIN32_TIME,BOOST_FALLBACK platform
```

The time system implements multiple precision levels for file timestamps:

| Precision | Platform | Functions |
|-----------|----------|-----------|
| Nanosecond | Linux | `utimensat()` |
| 100-nanosecond | Windows | `SetFileTime()` |
| Microsecond | POSIX | `utimes()` |
| Second | Fallback | `boost::filesystem` |

**Sources:** [src/util/time.cpp:103-336](), [src/util/time.hpp:37-87]()

## Cross-Platform Compatibility

The Windows compatibility layer handles platform-specific differences in Unicode support, console handling, and file system operations. This system enables consistent UTF-8 handling across all platforms.

```mermaid
graph TB
    subgraph "Windows Console System"
        WINDOWS_CONSOLE[windows_console_sink<br/>"Windows Console Handler"]
        ANSI_PARSER[ansi_console_parser<br/>"ANSI Escape Processor"]
        SGR[select_graphic_rendition<br/>"Color Attribute Setter"]
        EL[erase_in_line<br/>"Line Clearing Handler"]
    end
    
    subgraph "Unicode Argument Processing"
        UTF8_MAIN[utf8_main<br/>"UTF-8 Main Entry Point"]
        COMMAND_LINE[CommandLineToArgvW<br/>"Wide Argument Parser"]
        ARG_CONVERSION[argv_conversion<br/>"UTF-16 to UTF-8 Args"]
    end
    
    subgraph "File System Integration"
        PATH_FSTREAM[path_fstream<br/>"Unicode File Stream"]
        FILESYSTEM_LOCALE[filesystem_locale<br/>"UTF-8 Path Locale"]
        FILE_DESCRIPTOR[file_descriptor<br/>"Boost.Iostreams Integration"]
    end
    
    WINDOWS_CONSOLE --> ANSI_PARSER
    ANSI_PARSER --> SGR
    ANSI_PARSER --> EL
    UTF8_MAIN --> COMMAND_LINE
    COMMAND_LINE --> ARG_CONVERSION
    PATH_FSTREAM --> FILE_DESCRIPTOR
    PATH_FSTREAM --> FILESYSTEM_LOCALE
    
    classDef console fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef unicode fill:#e8eaf6,stroke:#3949ab,stroke-width:2px
    classDef filesystem fill:#f1f8e9,stroke:#558b2f,stroke-width:2px
    
    class WINDOWS_CONSOLE,ANSI_PARSER,SGR,EL console
    class UTF8_MAIN,COMMAND_LINE,ARG_CONVERSION unicode
    class PATH_FSTREAM,FILESYSTEM_LOCALE,FILE_DESCRIPTOR filesystem
```

The Windows compatibility system provides several key abstractions:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `windows_console_sink` | ANSI escape sequence interpretation | Win32 Console API |
| `utf8_main()` | UTF-8 command line arguments | Wide char conversion |
| `path_fstream` | Unicode filename support | Boost.Iostreams wrapper |
| `isatty()` | Terminal detection | Win32 console mode check |

**Sources:** [src/util/windows.cpp:71-534](), [src/util/windows.hpp:38-60](), [src/util/fstream.hpp:54-126]()

---

