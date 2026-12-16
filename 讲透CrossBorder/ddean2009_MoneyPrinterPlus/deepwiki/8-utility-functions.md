<!-- source: DeepWiki mcp.deepwiki.com · repo ddean2009/MoneyPrinterPlus · page 8 Utility Functions · fetched 2026-11-17 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.example.yml](config/config.example.yml)
- [tools/file_utils.py](tools/file_utils.py)
- [tools/utils.py](tools/utils.py)

</details>



## Overview

The MoneyPrinterPlus system contains a comprehensive collection of utility functions that provide common functionality used throughout the codebase. These utilities simplify operations related to file handling, text processing, directory management, session state control, and media processing. The utility functions serve as building blocks that support the core functionality of the system while reducing code duplication and improving maintainability.

This page documents the utility functions available in the MoneyPrinterPlus system, organized by category and purpose.

Sources: [tools/file_utils.py:24-267](), [tools/utils.py:24-167]()

## Utility Function Organization

The utility functions in MoneyPrinterPlus are organized into two main modules:

```mermaid
graph TD
    subgraph "Utility Modules"
        UtilityFunctions["Utility Functions"]
        UtilityFunctions --> FileUtils["file_utils.py<br>File & Text Operations"]
        UtilityFunctions --> GeneralUtils["utils.py<br>General Utilities"]
    end

    subgraph "File Utilities"
        FileUtils --> FileIO["File I/O<br>read_yaml, save_yaml,<br>read_file, write_to_file"]
        FileUtils --> FileManagement["File Management<br>generate_temp_filename,<br>download_file_from_url"]
        FileUtils --> TextProcessing["Text Processing<br>is_chinese, split_text,<br>insert_newline"]
        FileUtils --> FileListing["File Listing<br>list_files,<br>list_all_files"]
    end

    subgraph "General Utilities"
        GeneralUtils --> RandomTime["Random & Time<br>random_with_system_time,<br>generate_operator"]
        GeneralUtils --> DirectoryOps["Directory Operations<br>get_images_with_prefix,<br>get_file_from_dir"]
        GeneralUtils --> StreamlitUtils["Streamlit Session<br>get_session_option,<br>must_have_value"]
        GeneralUtils --> FFmpegUtils["FFmpeg Utilities<br>run_ffmpeg_command,<br>extent_audio"]
    end

    FileUtils -.-> CoreSystems["Core Systems"]
    GeneralUtils -.-> CoreSystems
    
    CoreSystems --> VideoGen["AI Video Generator"]
    CoreSystems --> VideoMix["Video Mixer"]
    CoreSystems --> VideoMerge["Video Merger"]
    CoreSystems --> Publisher["Video Publisher"]
```

Sources: [tools/file_utils.py:24-267](), [tools/utils.py:24-167]()

## File I/O Utilities

MoneyPrinterPlus includes several utility functions for reading from and writing to files, with special support for common file formats and operations.

### YAML File Operations

```mermaid
sequenceDiagram
    participant Application as "Application"
    participant YAMLUtils as "YAML Utils"
    participant FileSystem as "File System"
    
    Application->>YAMLUtils: read_yaml("config.yml")
    YAMLUtils->>FileSystem: Open file (UTF-8)
    FileSystem-->>YAMLUtils: File content
    YAMLUtils->>YAMLUtils: yaml.safe_load()
    YAMLUtils-->>Application: Parsed YAML data
    
    Application->>YAMLUtils: save_yaml("config.yml", data)
    YAMLUtils->>YAMLUtils: yaml.dump()
    YAMLUtils->>FileSystem: Write to file (UTF-8)
    FileSystem-->>YAMLUtils: File written
    YAMLUtils-->>Application: Operation complete
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `read_yaml` | Reads and parses a YAML file | `file_name`: Path to the YAML file | Parsed YAML data as Python object |
| `save_yaml` | Saves Python data to a YAML file | `file_name`: Path to the YAML file<br>`data`: Python data to save | None |

These functions are critical for working with configuration files like `config.yml`.

Sources: [tools/file_utils.py:39-48]()

### Text File Operations

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `read_file` | Reads the entire content of a text file | `file`: Path to the text file | String containing file content |
| `write_to_file` | Writes content to a text file | `content`: Content to write<br>`file_name`: Path to the file | None |
| `read_head` | Reads only the first line of a file | `file`: Path to the text file | String containing the first line |
| `read_file_with_extra_enter` | Reads file content and adds a newline after the first line | `file`: Path to the text file | Modified file content |
| `read_file_start_with_secondline` | Reads file content starting from the second line | `file`: Path to the text file | Content from second line onward |
| `random_line` | Gets a random line from a file | `afile`: File object | Random line from the file |
| `random_line_from_text_file` | Gets a random line from a text file | `text_file`: Path to the text file | Random line with whitespace trimmed |

Sources: [tools/file_utils.py:34-194]()

## Text Processing Utilities

MoneyPrinterPlus includes several utilities for processing and manipulating text, particularly focused on Chinese text handling and text segmentation.

### Chinese Text Processing

```mermaid
flowchart LR
    Input["Input Text"] --> ChineseCheck["is_chinese()"]
    ChineseCheck --> |"true/false"| Result["Result"]
    
    Input --> SplitFirst["split_at_first_chinese_char()"]
    SplitFirst --> |"prefix, remainder"| SplitResult["Split Result"]
    
    Input --> AddNewline["add_next_line_at_first_chinese_char()"]
    AddNewline --> |"modified text, max length"| NewlineResult["Newline Result"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `is_chinese` | Checks if a character is Chinese | `char`: Character to check | Boolean (True if Chinese) |
| `split_at_first_chinese_char` | Splits a string at the first Chinese character | `s`: String to split | Tuple of (prefix, remainder) |
| `add_next_line_at_first_chinese_char` | Adds a newline before the first Chinese character | `s`: String to modify | Tuple of (modified string, max length) |

Sources: [tools/file_utils.py:50-70]()

### Text Segmentation and Formatting

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `insert_newline` | Inserts newlines into text at appropriate positions | `text`: Text to modify | Modified text with newlines |
| `split_text` | Splits text into segments with a minimum length | `text`: Text to split<br>`min_length`: Minimum segment length | List of text segments |

Sources: [tools/file_utils.py:73-267]()

## File and Directory Management

### File Operations

```mermaid
flowchart TD
    subgraph "File Operations"
        GenTemp["generate_temp_filename()<br>Creates temporary file names"]
        DownFile["download_file_from_url()<br>Downloads files from URLs"]
        SaveUp["save_uploaded_file()<br>Saves uploaded files"]
        ConvMP3["convert_mp3_to_wav()<br>Converts MP3 to WAV"]
        GetExt["get_file_extension()<br>Gets file extension"]
    end

    Input["Original File Path"] --> GenTemp
    GenTemp --> |"temp file path"| TempFile["Temporary File Path"]
    
    URL["File URL"] --> DownFile
    OutputPath["Output Path"] --> DownFile
    DownFile --> SavedFile["Downloaded File"]
    
    UploadedFile["Uploaded File"] --> SaveUp
    SavePath["Save Path"] --> SaveUp
    SaveUp --> SavedUpload["Saved Upload"]
    
    MP3File["MP3 File"] --> ConvMP3
    OutputWAV["Output WAV Path"] --> ConvMP3
    ConvMP3 --> WAVFile["WAV File"]
    
    Filename["Filename"] --> GetExt
    GetExt --> |"extension"| Extension["File Extension"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `generate_temp_filename` | Generates a temporary filename | `original_filepath`: Original file path<br>`new_ext`: Optional new extension<br>`new_directory`: Optional new directory | Temporary file path |
| `get_file_extension` | Gets the extension of a file | `filename`: Filename to process | File extension (with dot) |
| `download_file_from_url` | Downloads a file from a URL | `url`: URL to download from<br>`output_path`: Path to save the file | None |
| `save_uploaded_file` | Saves an uploaded file | `uploaded_file`: Uploaded file object<br>`save_path`: Path to save the file | None |
| `convert_mp3_to_wav` | Converts MP3 audio to WAV format | `input`: Path to MP3 file<br>`output`: Path to save WAV file | None |

Sources: [tools/file_utils.py:82-228]()

### Directory and File Listing

```mermaid
flowchart TD
    subgraph "Directory Operations"
        ListFiles["list_files()<br>Lists files in a directory"]
        ListAllFiles["list_all_files()<br>Lists files recursively"]
        GetImgPrefix["get_images_with_prefix()<br>Gets images with prefix"]
        GetFileDir["get_file_from_dir()<br>Gets files with extension"]
        GetFileMap["get_file_map_from_dir()<br>Maps file paths to names"]
        GetText["get_text_from_dir()<br>Gets text files"]
        GetMP4["get_mp4_from_dir()<br>Gets MP4 files"]
    end

    Directory["Directory Path"] --> ListFiles
    Extension["File Extension"] --> ListFiles
    ListFiles --> |"sorted file list"| FileList["File List"]
    
    Directory --> ListAllFiles
    Extension --> ListAllFiles
    ListAllFiles --> |"sorted file list"| RecursiveFileList["Recursive File List"]
    
    ImgDir["Image Directory"] --> GetImgPrefix
    Prefix["File Prefix"] --> GetImgPrefix
    GetImgPrefix --> |"matching images"| ImageList["Image List"]
    
    FileDir["File Directory"] --> GetFileDir
    FileExt["File Extensions"] --> GetFileDir
    GetFileDir --> |"matching files"| MatchingFiles["Matching Files"]
    
    FileDir --> GetFileMap
    FileExt --> GetFileMap
    GetFileMap --> |"path to name map"| FileMap["File Map"]
    
    TextDir["Text Directory"] --> GetText
    GetText --> |"text files"| TextFiles["Text Files"]
    
    VideoDir["Video Directory"] --> GetMP4
    GetMP4 --> |"MP4 files"| MP4Files["MP4 Files"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `list_all_files` | Lists all files in a directory recursively | `video_dir`: Directory to search<br>`extension`: File extension to filter | Sorted list of file paths |
| `list_files` | Lists files in a directory (non-recursive) | `video_dir`: Directory to search<br>`extension`: File extension to filter | Sorted list of file paths |
| `get_images_with_prefix` | Gets image files with a specific prefix | `img_dir`: Directory to search<br>`img_file_prefix`: Prefix to match | List of matching image paths |
| `get_file_from_dir` | Gets files with specific extensions | `file_dir`: Directory to search<br>`extension`: Extensions to match (comma-separated) | List of matching file paths |
| `get_file_map_from_dir` | Gets files as a map of path to filename | `file_dir`: Directory to search<br>`extension`: Extensions to match (comma-separated) | Dictionary mapping paths to filenames |
| `get_text_from_dir` | Gets all .txt files in a directory | `text_dir`: Directory to search | List of text file paths |
| `get_mp4_from_dir` | Gets all .mp4 files in a directory | `video_dir`: Directory to search | List of MP4 file paths |

Sources: [tools/file_utils.py:201-216](), [tools/utils.py:45-119]()

## Streamlit Session Utilities

```mermaid
flowchart LR
    subgraph "Streamlit Session Utilities"
        GetOption["get_session_option()<br>Gets optional value"]
        GetMustOption["get_must_session_option()<br>Gets required value"]
        MustHaveValue["must_have_value()<br>Validates value exists"]
    end
    
    Option["Option Name"] --> GetOption
    GetOption --> |"option value or None"| OptValue["Option Value"]
    
    Option --> GetMustOption
    ErrorMsg["Error Message"] --> GetMustOption
    GetMustOption --> |"option value or stop"| MustOptValue["Required Value"]
    
    Value["Value to Check"] --> MustHaveValue
    ErrorMsg --> MustHaveValue
    MustHaveValue --> |"value or stop"| ValidValue["Validated Value"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `get_session_option` | Gets an option from Streamlit session state | `option`: Option name | Option value or None |
| `get_must_session_option` | Gets a required option from session state | `option`: Option name<br>`msg`: Error message if missing | Option value (stops execution if missing) |
| `must_have_value` | Validates that a value exists | `option`: Value to check<br>`msg`: Error message if missing | The value (stops execution if empty) |

These functions are critical for form validation and state management in the Streamlit UI.

Sources: [tools/utils.py:122-138]()

## FFmpeg Utilities

```mermaid
flowchart TD
    subgraph "FFmpeg Utilities"
        RunFFmpeg["run_ffmpeg_command()<br>Runs FFmpeg command"]
        ExtendAudio["extent_audio()<br>Extends audio with padding"]
    end
    
    Command["FFmpeg Command"] --> RunFFmpeg
    RunFFmpeg --> |"execution result"| Result["Command Result"]
    
    AudioFile["Audio File"] --> ExtendAudio
    PadDuration["Padding Duration"] --> ExtendAudio
    ExtendAudio --> |"modified file"| PaddedAudio["Padded Audio"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `run_ffmpeg_command` | Runs an FFmpeg command | `command`: FFmpeg command array | None (prints result) |
| `extent_audio` | Extends an audio file with padding | `audio_file`: Audio file path<br>`pad_dur`: Padding duration in seconds | None (modifies file in place) |

These utilities support video and audio processing operations by providing a clean interface to FFmpeg functionality.

Sources: [tools/utils.py:141-167]()

## Random and Time Utilities

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `generate_operator` | Generates a random operator (+/-) | None | String containing + or - |
| `random_with_system_time` | Generates a random number based on system time | None | Random integer |

These functions provide pseudorandom number generation capabilities used in various parts of the application.

Sources: [tools/utils.py:34-42]()

## Integration with Core Systems

The utility functions serve as foundational building blocks that support the core functionality of MoneyPrinterPlus. The diagram below illustrates how utility functions integrate with and support the main systems:

```mermaid
flowchart TB
    subgraph "Utility Functions"
        FileUtils["File Utilities<br>file_utils.py"]
        GeneralUtils["General Utilities<br>utils.py"]
    end
    
    subgraph "Core Systems"
        AIVideoGen["AI Video Generator"]
        VideoMixer["Video Mixer"]
        VideoMerger["Video Merger"]
        VideoPublisher["Video Publisher"]
    end
    
    FileUtils --> |"File reading/writing<br>Text processing"| AIVideoGen
    FileUtils --> |"File listing<br>Directory operations"| VideoMixer
    FileUtils --> |"File operations<br>Media conversion"| VideoMerger
    FileUtils --> |"YAML configuration<br>File management"| VideoPublisher
    
    GeneralUtils --> |"Directory operations<br>Random generation"| AIVideoGen
    GeneralUtils --> |"Session management<br>FFmpeg operations"| VideoMixer
    GeneralUtils --> |"Media processing<br>Audio extension"| VideoMerger
    GeneralUtils --> |"Value validation<br>Session management"| VideoPublisher
    
    subgraph "Configuration"
        ConfigSystem["Configuration System"]
    end
    
    FileUtils --> |"YAML operations"| ConfigSystem
    GeneralUtils --> |"Session state"| ConfigSystem
    
    subgraph "User Interface"
        StreamlitUI["Streamlit UI"]
    end
    
    GeneralUtils --> |"Session utilities<br>Validation"| StreamlitUI
    FileUtils --> |"File operations"| StreamlitUI
```

Sources: [tools/file_utils.py:24-267](), [tools/utils.py:24-167]()

## Usage Examples

### Configuration File Handling

The YAML utility functions are heavily used for configuration management:

```python
# Load configuration
config = read_yaml('config/config.yml')
llm_provider = config['llm']['provider']

# Save updated configuration
config['llm']['provider'] = 'OpenAI'
save_yaml('config/config.yml', config)
```

### File Processing for Video Generation

The file and directory utilities are used extensively in video processing:

```python
# Find all MP4 files in a directory
video_files = get_mp4_from_dir('videos/')

# Process each video file
for video_file in video_files:
    # Generate temporary filename for processing
    temp_file = generate_temp_filename(video_file)
    
    # Convert audio if needed
    audio_file = video_file.replace('.mp4', '.mp3')
    convert_mp3_to_wav(audio_file, audio_file.replace('.mp3', '.wav'))
    
    # Extend audio with padding
    extent_audio(audio_file, pad_dur=2)
```

### Streamlit Form Validation

The Streamlit session utilities ensure that required values are provided:

```python
# Get required input from session state
topic = get_must_session_option('topic', 'Please enter a topic')

# Validate user input
video_path = must_have_value(st.text_input('Video Path'), 'Video path is required')
```

These examples demonstrate how utility functions simplify common operations throughout the codebase, promoting code reuse and maintainability.

Sources: [tools/file_utils.py:39-48](), [tools/utils.py:114-138]()

---

