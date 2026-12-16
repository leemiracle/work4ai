# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [version](version)

</details>



This document provides a high-level introduction to TikTokDownload (also known as F2), a specialized tool for downloading content from Douyin (Chinese TikTok) and TikTok platforms without watermarks. This overview explains the system's purpose, architecture, key features, and workflow.

## Purpose and Scope

TikTokDownload is designed to provide a comprehensive command-line interface for downloading various types of content from Douyin and TikTok, including user profiles, videos, live streams, images, and more. The tool focuses on obtaining content without watermarks and offers features like asynchronous downloading, custom save paths, and extensive configuration options.

This overview focuses on the high-level understanding of the system. For installation instructions, see [Getting Started](#2). For detailed features, see [Core Features](#3). For technical architecture details, see [Technical Architecture](#4).

## System Architecture

#### High-Level Architecture
```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface (TikTokTool.py)"]
    CLI --> DouyinModule["Douyin Module"]
    CLI --> TikTokModule["TikTok Module"]
    
    DouyinModule --> CoreFeatures["Core Features"]
    TikTokModule --> CoreFeatures
    
    CoreFeatures --> Authentication["Authentication Manager"]
    CoreFeatures --> Downloader["Content Downloader"]
    CoreFeatures --> ConfigManager["Configuration Manager"]
    
    Authentication --> API["API Interaction Layer"]
    Downloader --> API
    
    API --> DouyinAPI["Douyin API"]
    API --> TikTokAPI["TikTok API"]
    
    ConfigManager --> FileSystem["File System"]
    Downloader --> FileSystem
```

Sources: README.md, TikTokTool.py

The architecture follows a modular design that clearly separates platform-specific functionality (Douyin and TikTok) while sharing common core features. This separation allows for specialized implementation details for each platform while maintaining a consistent user experience.

## User Workflow

#### Content Download Workflow
```mermaid
sequenceDiagram
    actor User
    participant CLI as "TikTokTool.py"
    participant Platform as "Platform Module"
    participant API as "API Interaction Layer"
    participant Downloader as "Content Downloader"
    participant FileSystem as "File System"
    
    User->>CLI: Launch application
    CLI->>User: Prompt for platform selection
    User->>CLI: Select platform (Douyin/TikTok)
    CLI->>Platform: Initialize selected platform
    
    User->>CLI: Input content URL/ID
    CLI->>Platform: Process request
    Platform->>API: Authenticate and fetch metadata
    API-->>Platform: Return content metadata
    
    Platform->>Downloader: Schedule download tasks
    Downloader->>API: Request media URLs
    API-->>Downloader: Return media URLs
    
    loop For each content item
        Downloader->>FileSystem: Check if file exists
        alt File exists
            FileSystem-->>Downloader: Skip download
        else File doesn't exist
            Downloader->>API: Download content
            API-->>Downloader: Stream content
            Downloader->>FileSystem: Save content
            FileSystem-->>Downloader: Confirm save
        end
    end
    
    Downloader-->>Platform: Download complete
    Platform-->>CLI: Operation result
    CLI-->>User: Display completion message
```

Sources: README.md

This diagram illustrates how user requests flow through the system, from initial platform selection to content identification, downloading, and storage. The workflow demonstrates the system's capability to handle the complete content acquisition process efficiently.

## Core Features

TikTokDownload offers an extensive set of features for both Douyin and TikTok platforms:

| Feature Category | Description | Implementation Status |
|-----------------|-------------|------------------------|
| **Content Types** | Support for videos, images, live streams, user information, etc. | Complete for most content types |
| **Authentication** | Handling of complex authentication mechanisms | Complete with support for various parameters |
| **Asynchronous Downloads** | Efficient parallel downloading of multiple content items | Complete with configurable concurrency |
| **Configuration Options** | Customization of paths, proxies, naming templates, etc. | Complete with extensive options |
| **File Management** | Checking for duplicates and proper file naming | Complete with automatic renaming |
| **Cookie Management** | Automatic cookie retrieval from browsers | Complete with scan code login |
| **No Watermark Downloads** | Clean content without platform watermarks | Complete for both platforms |

Sources: README.md:53-141, README-EN.md:47-106

#### Supported Content Types
```mermaid
graph TD
    subgraph "Content Types"
        Videos["Published Videos"]
        Favorites["Favorite Videos"]
        Liked["Liked Videos"]
        Images["Image Sets"]
        Live["Live Streams"]
        Covers["Cover Images"]
        Descriptions["Video Descriptions"]
        Audio["Original Sound"]
        Collections["Collections"]
        Users["User Information"]
        Search["Search Results"]
    end
```

Sources: README.md:53-80, README-EN.md:48-63

## Authentication Mechanisms

The system handles the complex authentication requirements of both platforms through various security parameters:

#### Authentication Parameters
```mermaid
graph TD
    subgraph "Authentication Mechanisms"
        XBogus["XBogus Parameter"]
        ABogus["ABogus Parameter"]
        VerifyFP["verifyFp"]
        SVWebID["s_v_web_id"]
        TTWID["ttwid"]
        MSToken["msToken"]
        TTParams["x-tt-params"]
        Cookies["Cookie Management"]
        ScanLogin["Scan Code Login"]
    end
```

Sources: README.md:165-177, README-EN.md:99-105

These authentication mechanisms enable the system to interact with the platform APIs securely and reliably, maintaining access to protected content and features.

## Component Organization

The system is structured into several key components that work together to provide the full functionality:

#### System Components
```mermaid
classDiagram
    class TikTokTool {
        +main()
        +select_platform()
    }
    
    class PlatformModules {
        +Douyin
        +TikTok
    }
    
    class AuthenticationManager {
        +generate_xbogus()
        +generate_abogus()
        +get_cookies()
        +scan_login()
    }
    
    class DownloadManager {
        +async_download()
        +check_file_exists()
        +rename_file()
        +save_metadata()
    }
    
    class ConfigManager {
        +load_config()
        +save_config()
        +get_setting()
        +set_setting()
    }
    
    class APIInteraction {
        +make_request()
        +parse_response()
        +handle_errors()
    }
    
    TikTokTool --> PlatformModules
    PlatformModules --> AuthenticationManager
    PlatformModules --> DownloadManager
    PlatformModules --> ConfigManager
    AuthenticationManager --> APIInteraction
    DownloadManager --> APIInteraction
```

Sources: README.md:242-296

## Key Architectural Characteristics

The architecture of TikTokDownload is characterized by several important design decisions:

1. **Platform Separation**: Clear separation between Douyin and TikTok functionality, allowing for platform-specific implementation details while sharing core capabilities.

2. **Asynchronous Processing**: Download operations are performed asynchronously, enabling efficient parallel downloading of multiple content items while managing system resources.

3. **Modular Design**: The system employs a modular architecture that separates concerns (UI, API interaction, download management, etc.), facilitating maintenance and extension.

4. **Flexible Configuration**: Users can customize various aspects of the system's behavior through configuration settings, including download paths, file naming, and proxy settings.

5. **Authentication Abstraction**: The system abstracts the complex authentication requirements of both platforms, generating necessary security parameters automatically.

Sources: README.md:105-141

## Configuration Options

TikTokDownload provides extensive configuration options to customize its behavior:

| Configuration Category | Options |
|------------------------|---------|
| **Content Selection** | Content types, time intervals, quantity limits |
| **Download Options** | Save paths, file naming templates, proxy settings |
| **Filter Settings** | Like/play thresholds, specific content filters |
| **System Behavior** | Network concurrency, timeout settings, automatic updates |
| **Platform-specific** | Platform-specific authentication and feature settings |

Sources: README.md:123-141

## Summary

TikTokDownload (F2) is a comprehensive tool for downloading content from Douyin and TikTok platforms without watermarks. Its modular architecture, extensive feature set, and flexible configuration options make it a powerful solution for content acquisition. The system is actively maintained with ongoing feature development and community involvement.

For more detailed information about specific aspects of the system, please refer to the other sections of this documentation.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [TikTokTool.py](TikTokTool.py)

</details>



This guide provides step-by-step instructions for installing and configuring TikTokDownload (also known as F2), a specialized tool for downloading content from Douyin (Chinese TikTok) and TikTok platforms without watermarks. For detailed usage instructions after installation, please refer to [Basic Usage](#2.2).

## System Requirements

Before installing TikTokDownload, ensure your system meets the following requirements:

| Component | Minimum Requirement |
| --------- | ------------------- |
| Operating System | Windows 10 (v1809+), macOS 10.15+, Ubuntu 20.04+, Debian 10+, CentOS 7+ |
| Python | 3.11.1 or higher |
| Terminal | Windows Terminal (recommended for Windows users) |
| Disk Space | ~100MB for installation |

**Note**: Older console applications might not display the interface correctly. Windows Terminal is strongly recommended for Windows users.

### Recommended Setup for Windows

1. Install [Windows Terminal](https://aka.ms/terminal) from Microsoft Store
2. Install [Python 3.11.1+](https://www.python.org/downloads/) or higher

Sources: README.md:32-40, README-EN.md:28-38

## Installation Methods

TikTokDownload can be installed through several methods depending on your needs and technical expertise.

### Installation Flow Diagram

```mermaid
flowchart TD
    Start["Start Installation"]
    PipMethod["F2 Pip Installation"]
    SourceMethod["Source Code Installation"]
    ReleaseMethod["Pre-built Release"]
    
    Start --> PipMethod
    Start --> SourceMethod
    Start --> ReleaseMethod
    
    PipMethod --> PipInstall["pip install f2"]
    PipInstall --> F2Import["import f2"]
    F2Import --> F2Apps["f2.apps.douyin/tiktok"]
    
    SourceMethod --> GitClone["git clone TikTokDownload"]
    GitClone --> ReqInstall["pip install -r requirements.txt"]
    ReqInstall --> RunPy["python TikTokTool.py"]
    
    ReleaseMethod --> DownloadBin["Download Release"]
    DownloadBin --> ExtractFiles["Extract Files"]
    ExtractFiles --> RunExe["Run TikTokTool.exe"]
    
    F2Apps --> Verify["Verify Installation"]
    RunPy --> Verify
    RunExe --> Verify
    
    Verify --> ConfigSetup["Set Up Configuration"]
```

Sources: README.md:206-210, README-EN.md:149-156

### Method 1: Pip Installation (Recommended)

The simplest way to install TikTokDownload is through pip, Python's package manager:

```bash
pip install f2
```

This installs the F2 library, which is the current implementation of TikTokDownload. After installation, you can use it in your Python code:

```python
import f2
from f2.apps.douyin.cli import douyin
from f2.apps.tiktok.cli import tiktok
```

Sources: README.md:207-209

### Method 2: Installing from Source

For developers or users who want the latest features:

1. Clone the repository:
   ```bash
   git clone https://github.com/Johnserf-Seed/TikTokDownload.git
   ```
   
2. Navigate to the directory:
   ```bash
   cd TikTokDownload
   ```
   
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the tool:
   ```bash
   python TikTokTool.py
   ```

Sources: README-EN.md:150-156

### Method 3: Pre-built Binary

If you prefer not to install Python, you can download the pre-built binary from the releases page:

1. Download the appropriate release for your operating system from [GitHub Releases](https://github.com/Johnserf-Seed/TikTokDownload/releases)
2. Extract the files to a location of your choice
3. Run the executable file (TikTokTool.exe on Windows)

Sources: README.md:42-44, README-EN.md:36-38

## Verifying Installation

After installation, you can verify that TikTokDownload is correctly installed by running a test:

```bash
python -m pytest
```

If the installation is correct, the tests should run without errors.

Sources: README.md:215-220

## Command Line Interface Architecture

TikTokDownload uses a command-line interface built around the F2 library and platform-specific CLI modules.

### Command Processing Flow Diagram

```mermaid
classDiagram
    class TikTokTool {
        +main()
        +select_platform()
    }
    
    class RichConsoleManager {
        +rich_console
        +rich_prompt
        +ask()
    }
    
    class F2Library {
        +__version__
        +apps
    }
    
    class DouyinCLI {
        +douyin()
        +process_url()
        +download_video()
    }
    
    class TikTokCLI {
        +tiktok()
        +process_url()
        +download_video()
    }
    
    TikTokTool --> RichConsoleManager : "uses"
    TikTokTool --> F2Library : "imports"
    F2Library --> DouyinCLI : "provides"
    F2Library --> TikTokCLI : "provides"
    TikTokTool ..> DouyinCLI : "calls based on selection"
    TikTokTool ..> TikTokCLI : "calls based on selection"
```

Sources: TikTokTool.py:27-52

### Basic Command Structure

When you run TikTokTool, the basic flow is as follows:

1. The tool initializes and checks for command-line arguments
2. You're prompted to select a platform (1 for Douyin, 2 for TikTok)
3. Based on your selection, the appropriate CLI function is called
4. The command processes the requested operation

Here's the relevant code from TikTokTool.py that handles this flow:

```python
# Platform selection prompt
selected = RCManager.rich_prompt.ask(
    "[bold yellow]1.Douyin 2.TikTok:[/bold yellow]",
    choices=[str(i) for i in range(1, len(clis) + 1)],
)

# Call the appropriate CLI function
clis[int(selected) - 1]()
```

Sources: TikTokTool.py:46-52

## Initial Setup and Configuration

TikTokDownload uses configuration files to store settings. The configuration process is handled through the F2 library.

### Configuration System Diagram

```mermaid
flowchart TD
    Config["Configuration System"]
    YAMLConfig["YAML Config File"]
    CLIOptions["Command Line Options"]
    Defaults["Default Settings"]
    
    Config --> YAMLConfig
    Config --> CLIOptions
    Config --> Defaults
    
    YAMLConfig --> SavePath["save_path"]
    YAMLConfig --> MusicPath["music_path"]
    YAMLConfig --> CookieSettings["cookie"]
    YAMLConfig --> ProxySettings["proxies"]
    YAMLConfig --> DownloadOptions["download_settings"]
    
    DownloadOptions --> Intervals["download_interval"]
    DownloadOptions --> MaxCursor["max_cursor"]
    DownloadOptions --> CoverOption["download_cover"]
    DownloadOptions --> MusicOption["download_music"]
    
    CLIOptions --> Override["Overrides YAML"]
    
    Config --> InitialRun["First Run Setup"]
    InitialRun --> CreateDefault["Create Default Config"]
```

Sources: README.md:122-146

The configuration files typically store:

- Download paths (where videos, images, etc. will be saved)
- Cookie information (for authenticated access)
- Proxy settings (for network connectivity)
- Download preferences (whether to download covers, music, comments)
- Download limits and intervals (to avoid rate limiting)

For advanced configuration options, see [Configuration Options](#3.3).

## Platform Selection Process

TikTokDownload supports both Douyin and TikTok platforms with slightly different features.

### Platform Selection Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant TikTokTool
    participant RichConsoleManager as "RCManager"
    participant DouyinCLI
    participant TikTokCLI
    
    User->>TikTokTool: "Execute TikTokTool.py"
    TikTokTool->>RichConsoleManager: "Create RichConsoleManager"
    RichConsoleManager-->>User: "Display platform selection prompt"
    User->>RichConsoleManager: "Select platform (1=Douyin, 2=TikTok)"
    
    alt "Douyin Selected (1)"
        RichConsoleManager->>DouyinCLI: "Call douyin()"
        DouyinCLI-->>User: "Process Douyin commands"
    else "TikTok Selected (2)"
        RichConsoleManager->>TikTokCLI: "Call tiktok()"
        TikTokCLI-->>User: "Process TikTok commands"
    end
```

Sources: TikTokTool.py:27-52

This process is handled in the main `TikTokTool.py` file, which imports the platform-specific CLI modules from the F2 library:

```python
from f2.apps.douyin.cli import douyin
from f2.apps.tiktok.cli import tiktok

clis = [douyin, tiktok]
```

### Feature Availability by Platform

The following table shows which features are available for each platform:

| Feature | Douyin | TikTok | Related CLI Command |
| ------- | ------ | ------ | ------------------ |
| User Information | ✅ | ✅ | `--user-info` |
| Published Videos | ✅ | ✅ | `--post` |
| Favorite Videos | ✅ | ✅ | `--favorite` |
| Liked Videos | ✅ | ✅ | `--like` |
| Image Sets | ✅ | ✅ | `--image` |
| Cover Images | ✅ | ✅ | `--cover` |
| Original Sound | ✅ | ✅ | `--music` |
| Live Streams | ✅ | ✅ | `--live` |
| Collections | ✅ | ✅ | `--collection` |
| Search | ✅ | ✅ | `--search` |
| Comments | ⌛ | ⌛ | (Coming soon) |

Sources: README.md:53-101

## Cookie Management

TikTokDownload provides automated cookie management to authenticate with Douyin and TikTok servers.

### Auto-Cookie Feature

You can use the `--auto-cookie` option to automatically extract cookies from your browser:

```bash
python TikTokTool.py --auto-cookie
```

This will extract the necessary cookies from your installed browsers and use them for authentication.

Sources: README.md:111-113

## Next Steps

After installing and configuring TikTokDownload, you're ready to start downloading content from Douyin and TikTok. For detailed usage instructions, including specific commands and examples, see [Basic Usage](#2.2).

For more information about the available features and capabilities, see [Core Features](#3), where you'll find detailed explanations of Douyin-specific features ([Douyin Features](#3.1)) and TikTok-specific features ([TikTok Features](#3.2)).

Sources: README.md:102-103

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [Server/build-win.bat](Server/build-win.bat)

</details>



This page provides detailed instructions for installing the TikTokDownload (F2) tool on different operating systems. TikTokDownload is a specialized utility designed for downloading content from Douyin (Chinese TikTok) and TikTok platforms without watermarks. For information about using the tool after installation, please see [Basic Usage](#2.2).

## System Requirements

TikTokDownload supports multiple operating systems. Before installing, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | Version 3.11.1 or higher recommended |
| Operating System | Windows 10 (1809+)/11, macOS 10.15+, Ubuntu 20.04+ |
| Terminal  | Windows Terminal recommended for Windows users |
| Disk Space | ~100MB for installation |
| Internet Connection | Required for both installation and operation |

Sources: [README.md:186-202]()

## Installation Methods

TikTokDownload can be installed using several methods. Choose the one that best fits your needs:

```mermaid
flowchart TD
    Start["Start Installation"]
    Decision{"Choose Installation Method"}
    
    Pip["Install via Pip"]
    Release["Download Release Version"]
    Source["Build from Source"]
    
    Verify["Verify Installation"]
    End["Installation Complete"]
    
    Start --> Decision
    Decision -->|"Developer/Python User"| Pip
    Decision -->|"Regular User"| Release
    Decision -->|"Advanced User"| Source
    
    Pip --> Verify
    Release --> Verify
    Source --> Verify
    
    Verify --> End
```

Sources: [README.md:205-210](), [README-EN.md:149-156]()

### Method 1: Install via pip (Recommended for Python Users)

The simplest way to install TikTokDownload is through the Python Package Index (PyPI) using the package name `f2`:

```
pip install f2
```

To update an existing installation to the latest version:

```
pip install --upgrade f2
```

Sources: [README.md:207-209](), [README.md:21-22]()

### Method 2: Download Release Version

For users who prefer pre-built versions:

1. Visit the [GitHub Releases page](https://github.com/Johnserf-Seed/TikTokDownload/releases)
2. Download the latest release version for your operating system
3. Extract the downloaded file to a location of your choice
4. Run the executable file

Sources: [README.md:41-44](), [README-EN.md:36-38]()

### Method 3: Build from Source

For advanced users who want to build the application from source:

#### Windows

```
git clone https://github.com/Johnserf-Seed/TikTokDownload.git
cd TikTokDownload
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

#### macOS/Linux

```
git clone https://github.com/Johnserf-Seed/TikTokDownload.git
cd TikTokDownload
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

For building the executable version:

```
.\build-win.bat  # Windows
```

Sources: [README-EN.md:150-156](), [Server/build-win.bat:1-9]()

## System Components and Architecture

When installing TikTokDownload, the following components will be set up on your system:

```mermaid
classDiagram
    class "F2 (TikTokDownload)" {
        +Core Package
        +Application Modules
        +Utility Functions
    }
    
    class "Platform Modules" {
        +Douyin Module
        +TikTok Module
    }
    
    class "Core Components" {
        +API Authentication
        +Downloaders
        +Configuration Manager
    }
    
    class "External Dependencies" {
        +httpx
        +click
        +rich
        +other Python packages
    }
    
    "F2 (TikTokDownload)" --> "Platform Modules"
    "F2 (TikTokDownload)" --> "Core Components"
    "F2 (TikTokDownload)" --> "External Dependencies"
```

Sources: [README.md:330-342]()

## Platform-Specific Configuration

### Windows Terminal Configuration (Windows Users)

For optimal experience on Windows, it's recommended to configure Windows Terminal correctly:

1. Install Windows Terminal from the [Microsoft Store](https://aka.ms/terminal)
2. Open Windows Terminal settings (Ctrl+,)
3. Configure the appearance settings as shown in the repository documentation

Sources: [README.md:46-50](), [README-EN.md:40-44]()

### Environment Variables (All Platforms)

Ensure Python is added to your system's PATH environment variable. This is typically handled automatically by Python installers but may require manual setup in some cases.

## Verifying Your Installation

After installation, verify that TikTokDownload is working correctly:

1. Open a terminal or command prompt
2. Run the test command to verify the installation:

```
python -m pytest
```

If the installation is successful, you should see the tests passing without errors.

Sources: [README.md:215-220]()

## Dependencies

TikTokDownload relies on several key dependencies that will be automatically installed:

| Package | Purpose |
|---------|---------|
| httpx | Modern HTTP client with async support |
| click | Command-line interface creation |
| aiofiles | Asynchronous file operations |
| aiosqlite | Asynchronous SQLite interface |
| rich | Rich text formatting in terminal |
| qrcode | QR code generation for login |
| pyyaml | YAML parsing for configuration |
| jsonpath-ng | JSON path extraction |
| m3u8 | M3U8 playlist parsing |
| pytest | Testing framework |

Sources: [README.md:330-342]()

## Troubleshooting Common Installation Issues

### Python Version Issues

If you encounter errors related to Python version:
- Ensure you have Python 3.11.1 or higher installed
- On systems with multiple Python versions, use the specific Python version command (`python3.11` instead of `python`)

### Dependency Conflicts

If you experience dependency conflicts:
- Try installing in a virtual environment to isolate dependencies
- Update pip before installation: `pip install --upgrade pip`

### Permission Issues (macOS/Linux)

If you encounter permission errors:
- Use `pip install --user f2` to install without admin privileges
- Or use `sudo pip install f2` (not recommended, but sometimes necessary)

### Windows Terminal Display Issues

If the output appears garbled or incorrectly formatted in Windows Command Prompt:
- Switch to Windows Terminal as recommended in the documentation
- Configure Windows Terminal following the guidelines in the documentation

Sources: [README.md:32-41](), [README-EN.md:28-38]()

## Next Steps

After successfully installing TikTokDownload, proceed to the [Basic Usage](#2.2) page to learn how to configure and use the tool for downloading content from Douyin and TikTok.

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [TikTokTool.py](TikTokTool.py)

</details>



This document provides a comprehensive guide on how to use TikTokDownload (F2) for downloading content from Douyin (Chinese TikTok) and TikTok platforms without watermarks. For installation instructions, please refer to the [Installation](#2.1) guide.

## Command-Line Interface Overview

TikTokDownload provides a powerful command-line interface that allows you to download various types of content from both Douyin and TikTok platforms. The tool follows a straightforward workflow that begins with platform selection followed by specific download operations.

```mermaid
flowchart TD
    A["User runs TikTokTool"]
    B["Platform Selection"]
    C1["Douyin CLI"]
    C2["TikTok CLI"]
    D1["Douyin Download Operations"]
    D2["TikTok Download Operations"]
    E["Content Downloaded to Filesystem"]
    
    A --> B
    B -->|"Select 1"| C1
    B -->|"Select 2"| C2
    C1 --> D1
    C2 --> D2
    D1 --> E
    D2 --> E
```

**Title: Command Flow from User Input to Download**

Sources: [TikTokTool.py:27-52]()

## Starting the Tool

To start the TikTokDownload tool, open your terminal or command prompt and run:

```
python TikTokTool.py
```

If you run the tool without any arguments, you'll be prompted to select a platform and will be guided through the necessary parameters. For more advanced usage, you can provide command-line options directly.

For help with command-line options:

```
TikTokTool -h
```

Sources: [TikTokTool.py:30-39]()

## Platform Selection

When you start TikTokTool, the first step is to select which platform you want to work with:

1. **Douyin** (抖音) - For Chinese TikTok
2. **TikTok** - For international TikTok

```mermaid
sequenceDiagram
    actor User
    participant CLI as TikTokTool CLI
    participant Douyin as f2.apps.douyin.cli
    participant TikTok as f2.apps.tiktok.cli
    
    User->>CLI: Run TikTokTool
    CLI->>User: Prompt: "1.Douyin 2.TikTok:"
    User->>CLI: Select platform (1 or 2)
    
    alt Select Douyin (1)
        CLI->>Douyin: Call douyin() function
        Douyin->>User: Display Douyin-specific options
    else Select TikTok (2)
        CLI->>TikTok: Call tiktok() function
        TikTok->>User: Display TikTok-specific options
    end
```

**Title: Platform Selection Process**

Sources: [TikTokTool.py:41-52]()

## URL Formats and Content Types

TikTokDownload supports various URL formats for both platforms. The tool automatically detects the type of content based on the URL and processes it accordingly.

| Platform | Content Type | URL Format Example |
|----------|--------------|------------------|
| Douyin   | User Profile | `https://www.douyin.com/user/MS4wLjABAAAAxxxxx` |
| Douyin   | Single Video | `https://www.douyin.com/video/7xxxxxxxxxxxxx` |
| Douyin   | Short URL    | `https://v.douyin.com/xxxxxx/` |
| TikTok   | User Profile | `https://www.tiktok.com/@username` |
| TikTok   | Single Video | `https://www.tiktok.com/@username/video/7xxxxxxxxxxxxx` |
| TikTok   | Short URL    | `https://vm.tiktok.com/xxxxxx/` |

```mermaid
flowchart TD
    A["URL Input"] --> B{"URL Type Detection"}
    
    B -->|"Douyin User URL"| C1["Extract User ID"]
    B -->|"Douyin Video URL"| C2["Extract Video ID"]
    B -->|"Douyin Short URL"| C3["Resolve Short URL"]
    B -->|"TikTok User URL"| C4["Extract User ID"]
    B -->|"TikTok Video URL"| C5["Extract Video ID"]
    B -->|"TikTok Short URL"| C6["Resolve Short URL"]
    
    C1 --> D1["Process User Content"]
    C2 --> D2["Process Single Video"]
    C3 --> B
    C4 --> D3["Process User Content"]
    C5 --> D4["Process Single Video"]
    C6 --> B
    
    D1 --> E["Download Content"]
    D2 --> E
    D3 --> E
    D4 --> E
```

**Title: URL Processing Flow**

Sources: [README.md:124-138]()

## Basic Download Operations

### Downloading User Content

To download content from a user's profile, use the following syntax:

```
TikTokTool [platform-specific options] [user URL or ID]
```

After selecting your platform, you'll be prompted to provide the user URL or ID if not specified in the command.

### Common Download Operations

Based on the platform you've selected, you can perform various download operations:

| Operation | Description |
|-----------|-------------|
| Download published works | Download all videos/images posted by a user |
| Download favorite works | Download videos/images favorited by a user |
| Download liked works | Download videos/images liked by a user (requires login) |
| Download collections | Download videos from a user's collection |
| Download live streams | Download ongoing live streams |
| Download image sets | Download image posts (photo albums) |
| Extract audio | Download the original sound from videos |

```mermaid
classDiagram
    class TikTokTool {
        +main()
        +select_platform()
    }
    
    class DouyinCLI {
        +douyin()
        +download_user_videos()
        +download_favorites()
        +download_likes()
        +download_collections()
        +download_live()
    }
    
    class TikTokCLI {
        +tiktok()
        +download_user_videos()
        +download_favorites()
        +download_likes()
        +download_collections()
        +download_live()
    }
    
    class DownloadManager {
        +async_download()
        +process_video()
        +process_image()
        +process_audio()
    }
    
    TikTokTool --> DouyinCLI
    TikTokTool --> TikTokCLI
    DouyinCLI --> DownloadManager
    TikTokCLI --> DownloadManager
```

**Title: Download Operations Class Relationships**

Sources: [README.md:55-101]()

## Configuration Options

TikTokDownload provides numerous configuration options to customize your download experience. Here are the key options:

### Storage Options

| Option | Description |
|--------|-------------|
| `--save-path` | Specify a custom directory to save downloaded content |
| `--filename-template` | Customize the filename format for downloaded files |

### Content Selection Options

| Option | Description |
|--------|-------------|
| `--max-videos` | Limit the number of videos to download |
| `--time-range` | Specify a time range for downloading content |
| `--like-threshold` | Only download videos with likes above a threshold |
| `--play-threshold` | Only download videos with plays above a threshold |

### Content Type Options

| Option | Description |
|--------|-------------|
| `--download-cover` | Download video cover images |
| `--download-music` | Download original music/audio |
| `--download-description` | Download video descriptions/captions as text files |

### Authentication Options

| Option | Description |
|--------|-------------|
| `--cookie` | Manually provide a cookie for authentication |
| `--auto-cookie` | Automatically extract cookies from your browser |
| `--scan-login` | Login via QR code scan |

```mermaid
flowchart TD
    A["CLI Command with Options"] --> B["Command Parser"]
    
    B --> C["Configuration Manager"]
    
    C --> D1["Storage Configuration"]
    C --> D2["Content Selection"]
    C --> D3["Content Type Options"]
    C --> D4["Authentication"]
    
    D1 --> E1["File System"]
    D2 --> E2["API Request Builder"]
    D3 --> E3["Download Manager"]
    D4 --> E4["Authentication Manager"]
    
    E2 --> F["API Interaction Layer"]
    E4 --> F
    
    F --> G["Content Downloader"]
    E3 --> G
    
    G --> E1
```

**Title: Configuration Options Flow**

Sources: [README.md:124-146]()

## Advanced Features

### Asynchronous Downloads

TikTokDownload uses asynchronous processing to download multiple items simultaneously, improving efficiency. You can configure the concurrency level and timeout settings to optimize performance.

### Cookie Management

For content that requires login (like private videos or liked content), you can:
- Use the `--auto-cookie` option to automatically extract cookies from your browser
- Use the `--scan-login` option to login via QR code scan

### Proxy Settings

If you need to use a proxy server for API requests, you can configure proxy settings in the configuration file or via command-line options.

Sources: [README.md:105-111](), [README.md:112-113](), [README.md:132]()

## Examples

Here are some common usage examples:

1. **Download all videos from a Douyin user:**
   ```
   # After selecting Douyin (1)
   # When prompted, enter the user URL or ID
   https://www.douyin.com/user/MS4wLjABAAAAxxxxx
   ```

2. **Download favorite videos (requires login):**
   ```
   # After selecting platform
   # Choose the favorite videos option
   # When prompted for authentication, scan the QR code
   ```

3. **Download live stream:**
   ```
   # After selecting platform
   # Enter the live stream URL when prompted
   https://live.douyin.com/xxxxxx
   ```

For more advanced features specific to each platform, please refer to [Douyin Features](#3.1) and [TikTok Features](#3.2). For configuration options details, see [Configuration Options](#3.3).

Sources: [README.md:55-101](), [README.md:147-148]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of the main features and capabilities of the TikTokDownload system. The tool enables users to download content from both Douyin (Chinese TikTok) and TikTok platforms without watermarks. For platform-specific implementation details, see [Douyin Features](#3.1) and [TikTok Features](#3.2). For configuration settings, see [Configuration Options](#3.3).

## Supported Platforms and Content Types

TikTokDownload supports downloading a wide variety of content types from both platforms, handling each through specialized modules.

### Platform Support Diagram

```mermaid
graph TD
    TikTokDownload["TikTokDownload System"] --> DouyinModule["Douyin Module"]
    TikTokDownload --> TikTokModule["TikTok Module"]
    
    subgraph "Content Types"
        UserInfo["User Information"]
        PublishedVideos["Published Videos"]
        FavoriteVideos["Favorite Videos"]
        LikedVideos["Liked Videos"]
        LiveStreams["Live Streams"]
        ImageSets["Image Sets"]
        Covers["Cover Images"]
        Descriptions["Video Descriptions"]
        Sounds["Original Sounds"]
        Collections["Collections"]
        SearchResults["Search Results"]
    end
    
    DouyinModule --> "Content Types"
    TikTokModule --> "Content Types"
```

Sources: README.md:54-102

## Content Download Capabilities

The following table outlines the specific content types that can be downloaded from each platform:

| Content Type | Douyin | TikTok |
|--------------|--------|--------|
| User Information | ✅ | ✅ |
| Published Videos | ✅ | ✅ |
| Favorite Videos | ✅ | ✅ |
| Liked Videos | ✅ | ✅ |
| Image Sets | ✅ | ✅ |
| Short Drama Videos | ✅ | ❌ |
| Cover Images | ✅ | ✅ |
| Video Descriptions | ✅ | ✅ |
| Original Sounds | ✅ | ✅ |
| Live Streams | ✅ | ✅ |
| Collections/Playlists | ✅ | ✅ |
| Follower Content | ⌛ | ⌛ |
| Friend Content | ✅ | ⌛ |
| Recommended Content | ✅ | ⌛ |
| Related Recommendations | ✅ | ⌛ |
| Comments | ⌛ | ⌛ |
| Live Chat Messages | ✅ | ⌛ |
| Detailed User Info | ✅ | ✅ |

Sources: README.md:54-102

## Asynchronous Download Architecture

One of the core strengths of TikTokDownload is its asynchronous processing capability, which enables efficient handling of multiple content items simultaneously.

### Download Process Flow

```mermaid
sequenceDiagram
    actor User
    participant CLI as "Command Line Interface"
    participant Platform as "Platform Module"
    participant API as "API Interaction Layer"
    participant Downloader as "Content Downloader"
    participant FileSystem as "File System"
    
    User->>CLI: Input content URL/ID
    CLI->>Platform: Process request
    Platform->>API: Authenticate and fetch metadata
    API-->>Platform: Return content metadata
    
    Platform->>Downloader: Schedule download tasks
    Downloader->>API: Request media URLs
    API-->>Downloader: Return media URLs
    
    loop "For each content item"
        Downloader->>FileSystem: Check if file exists
        alt "File exists"
            FileSystem-->>Downloader: Skip download
        else "File doesn't exist"
            Downloader->>API: Download content
            API-->>Downloader: Stream content
            Downloader->>FileSystem: Save content
            FileSystem-->>Downloader: Confirm save
        end
    end
    
    Downloader-->>Platform: Download complete
    Platform-->>CLI: Operation result
    CLI-->>User: Display completion message
```

Sources: README.md:105-109

### Asynchronous Processing Benefits

The system implements several optimizations for efficient downloading:

- Simultaneous processing of multiple content items
- Asynchronous threads to reduce system load and API errors
- Controlled network concurrency to avoid platform rate limiting
- Timeout retry settings to minimize collection errors

Sources: README.md:105-109

## Authentication and API Interaction

TikTokDownload implements sophisticated authentication mechanisms to interact with both platform APIs.

### Authentication Parameter Generation

```mermaid
classDiagram
    class APISecurity {
        +generate_xbogus()
        +generate_abogus()
        +generate_signature()
        +generate_msToken()
        +generate_ttwid()
        +generate_verifyFp()
        +generate_s_v_web_id()
    }
    
    class PlatformAPIs {
        +douyin_api
        +tiktok_api
    }
    
    class CookieManager {
        +auto_cookie()
        +parse_cookies()
        +store_cookies()
    }
    
    APISecurity -- PlatformAPIs : Secures
    CookieManager -- PlatformAPIs : Authenticates
```

Sources: README.md:111-113, README.md:170-177

### Authentication Parameters

The system can locally generate these critical security parameters:

| Parameter | Platform | Purpose |
|-----------|----------|---------|
| XBogus | Douyin, TikTok | Request signature parameter |
| ABogus | Douyin | Updated request signature parameter |
| verifyFp | Douyin | Verification fingerprint |
| s_v_web_id | Douyin | Web session ID |
| ttwid | Douyin, TikTok | TikTok/Douyin web ID |
| _signature | Douyin | Request signature |
| x-tt-params | TikTok | TikTok parameter encryption |
| msToken | Douyin, TikTok | Session token |
| odin_tt | TikTok | TikTok authentication token |
| device_Id | TikTok | Device identifier |

Sources: README.md:170-177

## API Data Models and Filters

TikTokDownload provides pre-configured interface parameter models and filtering capabilities to streamline data processing.

### API Model Benefits

- Ready-to-use interface parameter configurations
- Complete parameter generation for XBogus and ABogus
- Data filtering to improve collection and processing efficiency

Sources: README.md:114-121

## Configuration and Customization

The system offers extensive configuration options for tailoring the download experience.

### Configuration Options Diagram

```mermaid
graph TD
    ConfigManager["Configuration Manager"] --> FilePaths["Custom File Paths"]
    ConfigManager --> DownloadOptions["Download Options"]
    ConfigManager --> NetworkSettings["Network Settings"]
    ConfigManager --> FilteringOptions["Filtering Options"]
    
    FilePaths --> SaveDirectory["Save Directory"]
    FilePaths --> FileTemplates["Filename Templates"]
    
    DownloadOptions --> DownloadSounds["Download Original Sounds"]
    DownloadOptions --> DownloadCovers["Download Covers"]
    DownloadOptions --> DownloadDescriptions["Download Descriptions"]
    DownloadOptions --> BatchSize["Batch Download Size"]
    
    NetworkSettings --> ProxySettings["Proxy Configuration"]
    NetworkSettings --> RequestIntervals["Request Intervals"]
    
    FilteringOptions --> TimeFilters["Time Range Filters"]
    FilteringOptions --> LikeThresholds["Like Count Thresholds"]
    FilteringOptions --> PlayThresholds["Play Count Thresholds"]
```

Sources: README.md:123-141

### Additional Features

- URL processing (long/short links)
- Custom file naming templates
- Multi-user configuration profiles
- File existence checking to prevent duplicate downloads
- Automatic user rename handling to prevent duplicate content

Sources: README.md:144-165

## URL Processing and ID Extraction

The system includes robust capabilities for handling various URL formats and extracting the necessary identifiers.

### URL Processing Flow

```mermaid
graph LR
    URLInput["URL Input"] --> URLParser["URL Parser"]
    URLParser --> ShortURLResolver["Short URL Resolver"]
    URLParser --> IDExtractor["ID Extractor"]
    
    IDExtractor --> UserIDs["User IDs"]
    IDExtractor --> VideoIDs["Video IDs"]
    IDExtractor --> CollectionIDs["Collection IDs"]
    IDExtractor --> LiveRoomIDs["Live Room IDs"]
```

Sources: README.md:124-137

## Feature Summary

The TikTokDownload system combines a wide array of features to provide a comprehensive solution for downloading content from Douyin and TikTok:

- Support for multiple content types across both platforms
- Asynchronous download architecture for efficient processing
- Sophisticated authentication mechanisms
- Extensive configuration options
- URL processing and ID extraction
- Local generation of required security parameters
- File management and duplicate prevention
- Command-line interface with planned web UI

Sources: README.md:53-177

This page provides an overview of the core capabilities of TikTokDownload. For platform-specific details, refer to [Douyin Features](#3.1) and [TikTok Features](#3.2), and for configuration options, see [Configuration Options](#3.3).

---

# Page: Douyin Features

# Douyin Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [TikTokTool.py](TikTokTool.py)

</details>



This page provides a comprehensive technical documentation of the features and capabilities specific to downloading content from Douyin (抖音), the Chinese version of TikTok, within the TikTokDownload system. For features related to the international version of TikTok, see [TikTok Features](#3.2).

## System Architecture

The Douyin module provides specialized functionality for interacting with the Douyin platform, including authentication, content discovery, and downloading various types of content without watermarks.

**Douyin Module System Architecture**
```mermaid
graph TD
    subgraph "Core Components"
        DyCLI["douyin CLI"]
        DyURLParser["URL Parser"]
        DyAuthManager["Authentication Manager"]
        DyAPIClient["API Client"]
        DyDownloader["Downloader"]
        DyConfig["Configuration Manager"]
    end
    
    User["User"] --> DyCLI
    DyCLI --> DyURLParser
    DyURLParser --> DyAuthManager
    DyAuthManager --> DyAPIClient
    DyAPIClient --> DouyinServers["Douyin API"]
    
    DyCLI --> DyConfig
    DyConfig --> DyDownloader
    DyAPIClient --> DyDownloader
    DyDownloader --> FileSystem["File System"]
```

Sources: [TikTokTool.py:41-43]()

## Authentication Mechanisms

Douyin requires sophisticated authentication for API access. The system implements several authentication methods to ensure successful content retrieval.

**Douyin Authentication Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "douyin CLI"
    participant Auth as "Authentication Manager"
    participant API as "API Client"
    participant Douyin as "Douyin Servers"
    
    User->>CLI: Provide Douyin URL/ID
    CLI->>Auth: Initialize authentication
    
    alt --auto-cookie option
        Auth->>Auth: Extract cookies from browser
    else Manual cookie
        User->>Auth: Provide cookie string
    else No cookie (Scan login)
        Auth->>API: Request QR code
        API->>Douyin: Generate login QR
        Douyin-->>API: Return QR code data
        API-->>Auth: Return QR code data
        Auth-->>CLI: Display QR code
        User->>Douyin: Scan QR with Douyin app
        Douyin-->>API: Authentication successful
        API-->>Auth: Return authentication tokens
    end
    
    Auth->>Auth: Generate ABogus parameter
    Auth->>Auth: Generate XBogus parameter
    Auth->>Auth: Prepare authentication headers
    Auth->>API: Send authenticated request
    API->>Douyin: Forward request with auth params
    Douyin-->>API: Return authenticated response
    API-->>CLI: Authentication successful
```

The system supports several authentication parameters unique to Douyin:

- **ABogus Parameter**: A newer authentication mechanism specific to Douyin (introduced in more recent versions)
- **XBogus Parameter**: Used for most API requests
- **Cookie Management**: Supports automatic extraction from browsers with `--auto-cookie` option
- **Scannable Login**: QR code-based authentication for scenarios without cookies
- **Additional Parameters**:
  - `verifyFp`: Verification fingerprint
  - `s_v_web_id`: Session verification web ID
  - `ttwid`: TikTok/Douyin web ID token
  - `msToken`: Session token
  - `web_id`: Web identifier
  - `_signature`: Request signature

Sources: [README.md:165-177]()

## Supported Content Types

The Douyin module can retrieve and download a comprehensive range of content types:

| Content Type | Description | Status |
|--------------|-------------|--------|
| User Information | Basic and detailed user profiles | ✅ |
| Published Videos | Content posted by users | ✅ |
| Favorite Videos | Content saved in user favorites | ✅ |
| Favorite Audio | Original soundtracks saved by users | ✅ |
| Liked Videos | Content liked by users | ✅ |
| Image Sets | Photo galleries posted by users | ✅ |
| Short Dramas | Multi-episode short video content | ✅ |
| Cover Images | Thumbnail images for videos | ✅ |
| Content Descriptions | Text captions accompanying content | ✅ |
| Original Audio | Sound tracks from videos | ✅ |
| Live Streams | Real-time broadcasts | ✅ |
| Collection Content | Videos organized in collections | ✅ |
| Following Content | Content from followed users | ⌛ |
| Following User Info | Information about followed users | ✅ |
| Follower User Info | Information about followers | ✅ |
| Friend Content | Content from user's friends | ✅ |
| Home Recommendations | Content from home feed | ✅ |
| Related Recommendations | Similar content recommendations | ✅ |
| Comments | User comments on content | ⌛ |

Sources: [README.md:56-80]()

## Content Identification and Processing

**Content Processing Flow**
```mermaid
graph TD
    DouyinURL["Douyin URL/ID Input"] --> URLParser["URL Parser"]
    URLParser --> ContentIdentifier["Content Type Identifier"]
    
    ContentIdentifier --> UserProcessor["User Information Processor"]
    ContentIdentifier --> VideoProcessor["Video Content Processor"]
    ContentIdentifier --> ImageProcessor["Image Content Processor"]
    ContentIdentifier --> AudioProcessor["Audio Content Processor"]
    ContentIdentifier --> LiveProcessor["Live Stream Processor"]
    ContentIdentifier --> CollectionProcessor["Collection Processor"]
    
    UserProcessor --> AuthManager["Authentication Manager"]
    VideoProcessor --> AuthManager
    ImageProcessor --> AuthManager
    AudioProcessor --> AuthManager
    LiveProcessor --> AuthManager
    CollectionProcessor --> AuthManager
    
    AuthManager --> APIClient["API Client"]
    APIClient --> MetadataParser["Metadata Parser"]
    MetadataParser --> DownloadQueue["Download Queue"]
    DownloadQueue --> Downloader["Async Downloader"]
    Downloader --> FileSystem["File System"]
```

The content identification process involves:

1. **URL/ID Parsing**: The system supports both short and long URLs, extracting relevant identifiers.
2. **Content Type Detection**: Different content types require specific API endpoints and parameters.
3. **Metadata Retrieval**: The system fetches detailed information about content before downloading.
4. **Watermark Processing**: For videos, the system processes content to remove watermarks.
5. **Data Filtering**: The system can filter content based on criteria like date, popularity, etc.

Sources: [README.md:119-121]()

## Download Capabilities

The downloading system includes sophisticated features for efficient content retrieval:

### Asynchronous Downloads

- **Concurrent Processing**: Downloads and processes multiple items simultaneously
- **Configurable Concurrency**: Adjustable thread limits to prevent API rate limiting
- **Network Parallelism**: Controlled parallel connections to reduce server verification
- **Timeout and Retry**: Configurable timeout settings with automatic retry functionality

### File Management

- **Duplicate Prevention**: Checks for existing files before downloading to avoid redundancy
- **Custom Storage Paths**: Configurable directory structure for saved content
- **Filename Templates**: Customizable naming patterns using content metadata
- **Auto-Renaming**: Handles renamed users to prevent duplicate downloads

### Content Selection

- **Download Limits**: Control the number of items downloaded per session
- **Date Filtering**: Download content from specific time periods
- **Asset Selection**: Choose which associated assets to download (covers, audio, descriptions)

Sources: [README.md:105-109]()

## Live Stream Features

The Douyin module provides extensive functionality for live stream content:

**Live Stream Processing**
```mermaid
graph TD
    LiveURL["Live Stream URL/ID"] --> LiveRoomParser["Live Room Parser"]
    LiveRoomParser --> LiveRoomInfo["Live Room Information"]
    
    LiveRoomInfo --> BroadcastMonitor["Broadcast Status Monitor"]
    LiveRoomInfo --> ChatCollector["Chat Data Collector"]
    LiveRoomInfo --> StreamDownloader["Stream Downloader"]
    
    BroadcastMonitor --> LiveStatusDB["Live Status Database"]
    ChatCollector --> ChatDataProcessor["Chat Data Processor"]
    StreamDownloader --> M3U8Handler["M3U8 Segment Handler"]
    M3U8Handler --> FileSystem["File System"]
    ChatDataProcessor --> ChatArchive["Chat Archive"]
```

Key live stream capabilities include:

- **Detailed Live Room Information**: Comprehensive data about active broadcasts
- **Broadcast Status Monitoring**: Tracking when followed users go live
- **Chat Data Collection**: Capturing chat messages during live streams
- **Live Room Chat Payload Analysis**: Technical data about chat message structure
- **Stream Recording**: Saving broadcasts for offline viewing

Sources: [README.md:76-79]()

## Configuration Options

The Douyin module offers extensive configuration options to customize behavior:

### Download Settings
- Custom save directories
- Maximum concurrent downloads
- Retry attempts and timeouts
- Download intervals to avoid rate limiting

### Content Filtering
- Date range restrictions
- Like/play count thresholds (planned)
- Content type selection

### Asset Selection
- Cover image downloading
- Original audio extraction
- Description text saving

### Authentication Settings
- Automatic cookie extraction
- Manual cookie specification
- Proxy configuration

### File Naming
- Custom filename templates
- Metadata inclusion in filenames

These configuration options provide great flexibility in how the Douyin module operates, allowing users to tailor the system to their specific needs.

Sources: [README.md:124-147]()

## Special Features

The Douyin module includes several specialized capabilities:

### ABogus Parameter Generation
The system implements the newer ABogus parameter generation algorithm required by recent Douyin API changes. This authentication parameter is unique to Douyin and is essential for reliable API access.

### Interface Data Filtering
The system offers advanced filtering capabilities for API data, improving collection efficiency by processing only relevant information.

```mermaid
graph LR
    APIResponse["API Response"] --> DataFilter["Interface Data Filter"]
    DataFilter --> JSONPathProcessor["JSONPath Processor"]
    JSONPathProcessor --> FilteredData["Filtered Data"]
    FilteredData --> DownloadProcessor["Download Processor"]
```

### Audio Processing
For music content, the system can convert JSON-formatted lyrics to LRC format, enhancing audio file metadata.

### Multi-user Configuration
The system supports different configurations for different users, allowing flexible content downloading based on user-specific requirements.

Sources: [README.md:116-121](), [README.md:144-147]()

## Integration with Core System

The Douyin module is integrated with the overall TikTokDownload system through the main entry point in TikTokTool.py. When users select the Douyin option, the system initializes the Douyin CLI interface to process commands.

```mermaid
sequenceDiagram
    participant User
    participant TikTokTool as "TikTokTool.py"
    participant DouyinCLI as "f2.apps.douyin.cli"
    participant DouyinModule as "Douyin Module Components"
    
    User->>TikTokTool: Run TikTokTool.py
    TikTokTool->>User: Prompt for platform selection
    User->>TikTokTool: Select Douyin (1)
    TikTokTool->>DouyinCLI: Initialize douyin() CLI function
    DouyinCLI->>User: Process command line arguments
    User->>DouyinCLI: Provide URL/command
    DouyinCLI->>DouyinModule: Delegate to appropriate components
    DouyinModule->>User: Execute requested operation
```

Sources: [TikTokTool.py:41-52]()

## Summary

The Douyin Features module provides comprehensive functionality for interacting with the Douyin platform, including sophisticated authentication mechanisms, support for diverse content types, asynchronous downloading capabilities, and extensive configuration options. The system's modular architecture allows for efficient content discovery, processing, and downloading while ensuring reliable API access through advanced authentication parameter generation.

---

# Page: TikTok Features

# TikTok Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [TikTokTool.py](TikTokTool.py)

</details>



This document details the specific features and capabilities of the TikTokDownload system when working with the international TikTok platform. For features related to the Chinese version Douyin, please refer to [Douyin Features](#3.1).

## Overview

TikTokDownload provides comprehensive capabilities for downloading TikTok content without watermarks. The system leverages custom authentication mechanisms to interact with TikTok's API securely and efficiently, allowing users to download various types of media including videos, image sets, audio, and metadata.

### TikTok Module Architecture

```mermaid
graph TD
    A["TikTokTool.py Entry Point"] --> B["Platform Selection"]
    B --> C["f2.apps.tiktok.cli.tiktok()"]
    
    C --> D["Content Processing"]
    C --> E["API Authentication"]
    C --> F["Download Management"]
    
    D --> D1["URL/ID Processing"]
    D --> D2["Metadata Extraction"]
    D --> D3["Content Filtering"]
    
    E --> E1["Parameter Generation"]
    E --> E2["Cookie Management"]
    E --> E3["API Request Handling"]
    
    F --> F1["Async Downloader"]
    F --> F2["File Management"]
    F --> F3["Error Handling"]
```

Sources: [TikTokTool.py:41-52]()

## Supported Content Types

TikTokDownload supports downloading various types of content from TikTok:

| Content Type | Status | Description |
|--------------|--------|-------------|
| Published Videos | ✅ | Videos posted by a specific user |
| Favorite Videos | ✅ | Videos favorited by a user |
| Liked Videos | ✅ | Videos liked by a user |
| Image Sets | ✅ | Photo collections posted by users |
| Playlists | ✅ | User-created video playlists |
| Collections | ✅ | TikTok collections/playlists |
| Cover Images | ✅ | Thumbnail images from videos |
| Video Descriptions | ✅ | Text captions from videos |
| Original Sound | ✅ | Audio tracks from videos |
| Search Results | ✅ | Videos from search queries |
| Live Stream Info | ✅ | Detailed information about live streams |
| User Information | ✅ | Detailed user profile data |

Sources: [README.md:83-101](), [README-EN.md:48-62]()

### Content Download Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "f2.apps.tiktok.cli"
    participant API as "TikTok API Layer"
    participant DL as "Async Downloader"
    participant FS as "File System"
    
    User->>CLI: Provide TikTok URL/ID
    CLI->>API: Process request
    API->>API: Generate authentication parameters
    API->>TikTok: Request content metadata
    TikTok->>API: Return content metadata
    API->>CLI: Process metadata
    CLI->>DL: Schedule download tasks
    
    loop For each content item
        DL->>FS: Check if file exists
        alt File exists
            FS->>DL: Skip download
        else File doesn't exist
            DL->>TikTok: Request media
            TikTok->>DL: Stream media content
            DL->>FS: Save content
            FS->>DL: Confirm save
        end
    end
    
    DL->>CLI: Download complete
    CLI->>User: Display completion message
```

Sources: [README.md:105-110](), [README-EN.md:64-68]()

## Authentication Mechanisms

TikTokDownload implements several authentication mechanisms to interact with TikTok's API securely. These parameters are essential for making successful API requests to TikTok:

| Parameter | Description | Status |
|-----------|-------------|--------|
| XBogus | Key security parameter for API requests | ✅ |
| verifyFp | Browser fingerprint verification | ✅ |
| s_v_web_id | Session identifier | ✅ |
| ttwid | TikTok Web ID | ✅ |
| x-tt-params | Request parameters hash | ✅ |
| msToken | Security token | ✅ |
| odin_tt | Authentication parameter | ✅ |
| device_Id | Device identifier | ✅ |

The system can either:
- Generate these parameters locally
- Extract them from an existing browser session using the `--auto-cookie` option

Sources: [README.md:168-177](), [README-EN.md:99-105]()

### Authentication Flow

```mermaid
flowchart TD
    A["API Request"] --> B["Authentication Layer"]
    B --> C["Parameter Generation"]
    
    C --> D1["XBogus Generator"]
    C --> D2["verifyFp Generator"]
    C --> D3["s_v_web_id Generator"]
    C --> D4["ttwid Generator"]
    C --> D5["x-tt-params Generator"]
    C --> D6["msToken Generator"]
    C --> D7["odin_tt/device_Id"]
    
    B --> E["TikTok API"]
    E --> F["API Response"]
    
    G["Browser Cookie Extraction"] -.-> B
```

Sources: [README.md:111-177]()

## Advanced Features

### Asynchronous Download

TikTokDownload implements efficient asynchronous downloading:

- Simultaneous processing of multiple content items
- Configurable thread management to reduce API errors
- Network concurrency control to avoid server detection
- Timeout and retry mechanisms for error resilience

Sources: [README.md:105-110]()

### Content Filtering and Configuration

The system supports various filtering and configuration options:

```mermaid
graph TD
    A["Configuration Options"] --> B["Content Filtering"]
    A --> C["Download Options"]
    A --> D["File Management"]
    A --> E["Network Settings"]
    
    B --> B1["Time Range Filtering"]
    B --> B2["User/Content ID Extraction"]
    B --> B3["Search Filtering"]
    
    C --> C1["Original Sound Download"]
    C --> C2["Cover Image Download"]
    C --> C3["Description Download"]
    C --> C4["Download Quantity Control"]
    
    D --> D1["Custom Save Directory"]
    D --> D2["Custom Filename Templates"]
    D --> D3["File Existence Checking"]
    
    E --> E1["Proxy Configuration"]
    E --> E2["Request Interval Settings"]
```

Sources: [README.md:123-138](), [README-EN.md:73-80]()

## Work in Progress Features

Several TikTok-specific features are currently in development:

- Downloading content from followed accounts
- Downloading friend content
- Downloading recommended content
- Downloading related recommendations
- Extracting comments
- Live stream chat data collection
- Setting download thresholds (likes/plays)

Sources: [README.md:93-97](), [README.md:100](), [README-EN.md:59-62]()

## Integration with Overall System

The TikTok module is one of the two main platforms supported by the TikTokDownload system (alongside Douyin). The entry point in [TikTokTool.py]() allows users to select between these platforms and then loads the appropriate CLI module:

```python
# Platform selection flow (simplified from TikTokTool.py)
from f2.apps.douyin.cli import douyin
from f2.apps.tiktok.cli import tiktok

# User selects platform (1=Douyin, 2=TikTok)
selected = 2  # For TikTok selection
clis = [douyin, tiktok]

# Call the TikTok CLI module
clis[int(selected) - 1]()  # Calls tiktok() function
```

Sources: [TikTokTool.py:41-52]()

## Technical Implementation

The TikTok module leverages the f2 library framework for its implementation, with the main functionality residing in the `f2.apps.tiktok` package. The system uses modern Python features like asynchronous programming (async/await) for efficient content downloading and processing.

Key components include:
- URL/ID parsing for content identification
- API interaction with proper authentication
- Metadata extraction and processing
- File existence checking to avoid duplicates
- Configurable saving patterns and templates

## Comparison with Douyin Features

While many features are shared between TikTok and Douyin modules, there are some differences due to the platforms' distinct API structures and capabilities. The TikTok module has some unique features:

- Playlist download support
- Search functionality
- Support for international content formats
- Different authentication parameters (x-tt-params vs Abogus for Douyin)

For a complete list of Douyin-specific features, see [Douyin Features](#3.1).

Sources: [README.md:55-80](), [README.md:82-101]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)

</details>



This document provides a comprehensive guide to configuring the TikTokDownload (F2) system. It covers how to customize paths, filename formats, network settings, download behavior, and platform-specific parameters to tailor the system to your needs.

For information about platform-specific features, see [Douyin Features](#3.1) and [TikTok Features](#3.2).

## Configuration System Overview

The F2 configuration system is designed to be flexible, allowing customization through both configuration files and command-line arguments. Settings can be specified at different levels of precedence, with command-line options overriding file-based settings.

```mermaid
graph TD
    User["User"] -->|"Edits"| ConfigFile["Configuration Files (conf.ini/conf.yaml)"]
    User -->|"Provides"| CommandLine["Command Line Arguments"]
    
    ConfigFile -->|"Loaded by"| ConfigManager["ConfigManager"]
    CommandLine -->|"Parsed by"| Command["Command"]
    
    Command -->|"Updates"| ConfigManager
    ConfigManager -->|"Provides settings to"| DownloadManager["Content Downloader"]
    ConfigManager -->|"Provides settings to"| APIManager["API Interaction Layer"]
    ConfigManager -->|"Provides settings to"| ProfileManager["Profile Manager"]
    
    DownloadManager -->|"Uses settings for"| FileSystem["File Operations"]
    APIManager -->|"Uses settings for"| NetworkRequests["Network Requests"]
    ProfileManager -->|"Uses settings for"| ContentSelection["Content Selection"]
```

Sources: README.md, system overview diagrams

## Configuration Files

F2 supports configuration files that store persistent settings. The system looks for configuration files in the following locations:

1. Custom path specified with `--config` argument
2. Default location in the application directory

### File Format

Configuration files can be in either INI or YAML format:

```mermaid
graph TD
    subgraph "Configuration Files"
        INI["conf.ini"] --> ConfigLoader["Configuration Loader"]
        YAML["conf.yaml"] --> ConfigLoader
    end
    
    ConfigLoader -->|"Populates"| ConfigDict["config_dict"]
    ConfigDict -->|"Used by"| Components["F2 Components"]
    
    Components --> DouyinModule["Douyin Module"]
    Components --> TikTokModule["TikTok Module"]
    Components --> CoreFeatures["Core Features"]
```

Sources: README.md lines 142-146

## Core Configuration Options

### Path Settings

Control where downloaded content is saved:

| Option | Description | Default |
|--------|-------------|---------|
| `save_path` | Base directory for all downloaded content | `./Download/` |
| `music_path` | Directory for downloaded audio | `{save_path}/music/` |
| `cover_path` | Directory for downloaded cover images | `{save_path}/cover/` |
| `desc_path` | Directory for saved descriptions | `{save_path}/description/` |

Example configuration:
```ini
[settings]
save_path = D:/TikTok/Downloads
```

Sources: README.md lines 125-126

### Download Content Options

Control what types of content are downloaded alongside the main video/image:

| Option | Description | Default |
|--------|-------------|---------|
| `download_music` | Whether to download original sound | `True` |
| `download_cover` | Whether to download cover images | `True` |
| `download_desc` | Whether to download text descriptions | `True` |

Example configuration:
```ini
[settings]
download_music = True
download_cover = True
download_desc = False
```

Sources: README.md lines 127-129

### Filename Templates

F2 supports customizable filename templates using placeholders that are replaced with content metadata:

| Placeholder | Description | Example Value |
|-------------|-------------|---------------|
| `{uid}` | User ID | `123456789` |
| `{sec_uid}` | Secondary User ID | `MS4wLjABAAAA...` |
| `{nickname}` | User nickname | `ExampleUser` |
| `{create_time}` | Creation time of the content | `20230815` |
| `{aweme_id}` | Unique identifier for the content | `7123456789` |
| `{desc}` | Description/caption of the content | `My cool video` |

Example configuration:
```ini
[settings]
filename_template = {nickname}/{create_time}-{desc}
```

Sources: README.md line 132

### Network Settings

Configure network-related settings:

| Option | Description | Default |
|--------|-------------|---------|
| `proxy` | HTTP/HTTPS proxy URL | `None` |
| `timeout` | Request timeout in seconds | `10` |
| `retry` | Number of retry attempts | `3` |
| `interval` | Time interval between requests in seconds | `0` |

Example with proxy:
```ini
[settings]
proxy = http://127.0.0.1:7890
timeout = 15
retry = 5
interval = 1.5
```

Sources: README.md lines 132, 134

### Download Limits and Filters

Control how many items are downloaded and apply filters:

| Option | Description | Default |
|--------|-------------|---------|
| `max_counts` | Maximum number of items to download | `0` (unlimited) |
| `max_cursor` | Maximum cursor value for pagination | `0` |
| `min_cursor` | Minimum cursor value for pagination | `0` |
| `like_threshold` | Minimum likes for download (planned) | `0` |
| `play_threshold` | Minimum plays for download (planned) | `0` |

Example configuration:
```ini
[settings]
max_counts = 100
```

Sources: README.md lines 130, 139-140

## Cookie and Authentication Options

F2 needs authentication to access certain content. These settings control how cookies and authentication parameters are handled:

| Option | Description | Default |
|--------|-------------|---------|
| `cookie` | Cookie string for authentication | `""` |
| `auto_cookie` | Auto-extract cookies from browser | `False` |
| `cookie_abogus` | Whether to use ABogus authentication (Douyin) | `True` |
| `cookie_xttparams` | Whether to use x-tt-params authentication (TikTok) | `True` |

Example configuration:
```ini
[settings]
auto_cookie = True
```

Sources: README.md lines 112-113, 166-177

## Platform-Specific Configurations

### Douyin-Specific Options

These options are specifically for the Douyin platform:

| Option | Description | Default |
|--------|-------------|---------|
| `abogus` | Whether to generate ABogus parameter | `True` |
| `item_ids_interval` | Time interval between item ID requests | `1` |
| `verifyFp` | verifyFp parameter for API requests | Auto-generated |
| `s_v_web_id` | s_v_web_id parameter for API requests | Auto-generated |
| `ttwid` | ttwid parameter for API requests | Auto-generated |

Sources: README.md lines 166-177

### TikTok-Specific Options

These options are specifically for the TikTok platform:

| Option | Description | Default |
|--------|-------------|---------|
| `xbogus` | Whether to generate XBogus parameter | `True` |
| `msToken` | msToken value for authentication | Auto-generated |
| `device_id` | Device ID for API requests | Auto-generated |
| `odin_tt` | odin_tt value for authentication | Auto-generated |
| `tt_params` | x-tt-params for API requests | Auto-generated |

Sources: README.md lines 166-177

## Command Line Configuration

Many configuration options can be set directly via command line arguments. These override settings in configuration files.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant ConfigFile as "Configuration File"
    participant ConfigManager as "Configuration Manager"
    participant Components as "F2 Components"
    
    User->>CLI: Launch with arguments
    CLI->>ConfigManager: Initialize
    ConfigManager->>ConfigManager: Set defaults
    ConfigManager->>ConfigFile: Check for file
    
    alt Config file exists
        ConfigFile-->>ConfigManager: Load settings
    else No config file
        ConfigManager->>ConfigManager: Use defaults
    end
    
    CLI->>ConfigManager: Parse command line args
    ConfigManager->>ConfigManager: Override with CLI values
    ConfigManager->>ConfigManager: Validate configuration
    ConfigManager-->>Components: Provide final configuration
    Components->>User: Execute with configuration
```

Common command line options:

| Argument | Description | Example |
|----------|-------------|---------|
| `--save-path` | Specify save directory | `--save-path ./MyDownloads` |
| `--proxy` | Specify proxy server | `--proxy http://127.0.0.1:7890` |
| `--max-counts` | Set maximum download count | `--max-counts 50` |
| `--auto-cookie` | Auto-extract cookies from browser | `--auto-cookie` |
| `--interval` | Set request interval | `--interval 1.5` |
| `--config` | Specify config file path | `--config myconfig.yaml` |

Sources: README.md lines 146-147, 206-220

## Multi-User Configuration

F2 supports creating separate configuration profiles for different users, allowing for flexible management of download settings.

```mermaid
graph TD
    subgraph "Multi-User Configuration"
        MasterConfig["Master Configuration File"]
        UserConfig1["User Config Profile 1"]
        UserConfig2["User Config Profile 2"]
    end
    
    MasterConfig -->|"Includes"| UserConfig1
    MasterConfig -->|"Includes"| UserConfig2
    
    UserConfig1 -->|"Applied to"| User1Downloads["Downloads for User 1"]
    UserConfig2 -->|"Applied to"| User2Downloads["Downloads for User 2"]
    
    CLI["Command Line Interface"] -->|"Selects profile"| MasterConfig
```

This feature allows:
- Different save paths per user
- Different download preferences per user
- Different authentication credentials per user

Sources: README.md lines 144-147

## Advanced Configuration Examples

### Basic Configuration in INI format

```ini
[settings]
save_path = D:/TikTok/Downloads
download_music = True
download_cover = True
download_desc = False
max_counts = 100
```

### Configuration with Proxy and Custom Filename

```ini
[settings]
save_path = ./Download
proxy = http://127.0.0.1:7890
timeout = 15
retry = 5
filename_template = {nickname}/{create_time}-{desc}
```

### Time-Based Download Filter Configuration

```ini
[settings]
# Only download content created between these dates
start_time = 2023-01-01
end_time = 2023-06-30
max_counts = 200
```

Sources: README.md lines 133, 142-146

## Configuration for Asynchronous Downloads

F2 supports asynchronous downloading to improve efficiency. These settings control the concurrency behavior:

| Option | Description | Default |
|--------|-------------|---------|
| `max_concurrent_downloads` | Maximum simultaneous downloads | `5` |
| `max_concurrent_requests` | Maximum simultaneous API requests | `3` |
| `download_timeout` | Timeout for download operations | `30` |

```ini
[settings]
max_concurrent_downloads = 10
max_concurrent_requests = 5
download_timeout = 60
```

Sources: README.md lines 105-109

By configuring these options appropriately, you can optimize TikTokDownload's behavior for your specific needs, whether you're downloading a few videos or archiving entire user profiles.

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [TikTokTool.py](TikTokTool.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the technical architecture of the TikTokDownload (also known as F2) system. It covers the core components, interactions, data flows, and implementation details that enable the system to download content from both Douyin (Chinese TikTok) and TikTok platforms without watermarks.

This document focuses on the structural organization of the system and the technical implementation details. For information about installation and setup, see [Getting Started](#2). For details about specific features, see [Core Features](#3).

## High-Level Architecture Overview

The TikTokDownload system follows a modular architecture that separates platform-specific functionality while sharing core components. This design enables the system to handle the distinct requirements of both Douyin and TikTok platforms while minimizing code duplication.

### System Architecture Diagram

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface"]
    CLI --> PlatformSelector["Platform Selector"]
    PlatformSelector --> DouyinModule["Douyin Module"]
    PlatformSelector --> TikTokModule["TikTok Module"]
    
    DouyinModule --> CoreComponents["Core Components"]
    TikTokModule --> CoreComponents
    
    subgraph "Core Components"
        AuthManager["Authentication Manager"]
        DownloadManager["Download Manager"]
        ConfigManager["Configuration Manager"]
    end
    
    AuthManager --> APILayer["API Interaction Layer"]
    DownloadManager --> APILayer
    
    APILayer --> DouyinAPI["Douyin API"]
    APILayer --> TikTokAPI["TikTok API"]
    
    ConfigManager --> FileSystem["File System"]
    DownloadManager --> FileSystem
```

Sources: [TikTokTool.py:41-52](), [README.md:51-166]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "TikTokTool"
    participant F2 as "F2 Library"
    participant PlatformCLI as "Platform CLI (Douyin/TikTok)"
    participant AuthModule as "Authentication Module"
    participant APIModule as "API Module"
    participant DownloadModule as "Download Module"
    participant FileSystem

    User->>CLI: Launch application
    CLI->>User: Prompt platform selection
    User->>CLI: Select platform
    CLI->>F2: Import platform-specific module
    CLI->>PlatformCLI: Call platform CLI function
    
    PlatformCLI->>AuthModule: Initialize authentication
    PlatformCLI->>User: Request input (URL/ID)
    User->>PlatformCLI: Provide content URL/ID
    
    PlatformCLI->>APIModule: Request content metadata
    APIModule->>AuthModule: Generate authentication params
    AuthModule->>APIModule: Return auth params (XBogus, etc.)
    APIModule->>PlatformCLI: Return content metadata
    
    PlatformCLI->>DownloadModule: Schedule download tasks
    DownloadModule->>APIModule: Request media content
    APIModule->>DownloadModule: Stream content data
    DownloadModule->>FileSystem: Save content
    DownloadModule->>PlatformCLI: Report completion
    PlatformCLI->>User: Display results
```

Sources: [TikTokTool.py:27-52](), [README.md:51-166]()

## System Components

The TikTokDownload system consists of several key components that work together to enable content downloading from Douyin and TikTok platforms:

### Entry Point Component

The main entry point for the application is the `TikTokTool.py` script, which provides a command-line interface for selecting either the Douyin or TikTok platform and initiating the appropriate CLI handler.

```mermaid
classDiagram
    class TikTokTool {
        +main()
        +select_platform()
        +handle_command_line_args()
    }
    
    class F2Library {
        +__version__
        +apps
        +cli
        +utils
    }
    
    TikTokTool --> F2Library : imports
    F2Library --> DouyinCLI : contains
    F2Library --> TikTokCLI : contains
    
    class DouyinCLI {
        +douyin()
        +process_url()
        +download_video()
        +download_user_videos()
        +download_live()
    }
    
    class TikTokCLI {
        +tiktok()
        +process_url()
        +download_video()
        +download_user_videos()
        +download_live()
    }
```

Sources: [TikTokTool.py:21-52]()

### Core Components Table

| Component | Responsibility | Interfaces |
|-----------|----------------|------------|
| Platform Selector | Allows the user to choose between Douyin and TikTok | Command-line prompt |
| Authentication Manager | Handles API authentication, generating necessary tokens | XBogus, ABogus, verifyFp, s_v_web_id, ttwid, msToken |
| Download Manager | Manages content downloading, including async operations | async_download(), file existence checking, renaming |
| Configuration Manager | Handles user configuration settings | Custom paths, filename templates, proxy settings |
| API Interaction Layer | Communicates with the platform APIs | Platform-specific API endpoints |

Sources: [README.md:54-101](), [README.md:105-177]()

## Authentication Architecture

Authentication is a critical component of the TikTokDownload system, as it enables access to platform APIs. The system supports multiple authentication methods and generates various security parameters required by the Douyin and TikTok APIs.

### Authentication Parameters

```mermaid
graph TD
    subgraph "Authentication Parameters"
        XBogus["XBogus Parameter"]
        ABogus["ABogus Parameter"]
        MSToken["MSToken"]
        TTParams["x-tt-params"]
        VerifyFP["verifyFp"]
        SVWebID["s_v_web_id"]
        TTWID["ttwid"]
    end
    
    subgraph "Authentication Methods"
        CookieAuth["Cookie Authentication"]
        ScanLogin["Scan Code Login"]
        AutoCookie["Auto-Cookie from Browser"]
    end
    
    CookieAuth --> XBogus
    CookieAuth --> ABogus
    CookieAuth --> MSToken
    CookieAuth --> TTParams
    CookieAuth --> VerifyFP
    CookieAuth --> SVWebID
    CookieAuth --> TTWID
    
    ScanLogin --> CookieAuth
    AutoCookie --> CookieAuth
```

Sources: [README.md:111-113](), [README.md:166-177]()

### Local Parameter Generation

The system includes local implementations for generating various security parameters required by the APIs:

```mermaid
flowchart TD
    subgraph "Parameter Generation"
        direction TB
        JSVM["JavaScript VM"] --> XBogusGen["XBogus Generator"]
        JSVM --> ABogusGen["ABogus Generator"]
        JSVM --> TTParamsGen["x-tt-params Generator"]
        JSVM --> VerifyFPGen["verifyFp Generator"]
        JSVM --> SVWebIDGen["s_v_web_id Generator"]
        LocalImpl["Native Python Implementation"] --> MSTokenGen["MSToken Generator"]
        LocalImpl --> TTWIDGen["ttwid Generator"]
    end
    
    XBogusGen --> API["API Request"]
    ABogusGen --> API
    TTParamsGen --> API
    VerifyFPGen --> API
    SVWebIDGen --> API
    MSTokenGen --> API
    TTWIDGen --> API
```

Sources: [README.md:166-177]()

## Download Architecture

The download functionality is implemented using asynchronous processing to improve efficiency and performance.

### Download Process Flow

```mermaid
flowchart TD
    URLInput["URL/User Input"] --> URLParser["URL Parser"]
    URLParser --> IDExtractor["ID Extractor"]
    
    IDExtractor --> MetadataFetcher["Metadata Fetcher"]
    MetadataFetcher --> ContentFilter["Content Filter"]
    
    ContentFilter --> DownloadQueue["Download Queue"]
    
    subgraph "Async Download Process"
        DownloadQueue --> TaskScheduler["Task Scheduler"]
        TaskScheduler --> Worker1["Worker Thread 1"]
        TaskScheduler --> Worker2["Worker Thread 2"]
        TaskScheduler --> WorkerN["Worker Thread N"]
        
        Worker1 --> FileChecker1["File Existence Checker"]
        Worker2 --> FileChecker2["File Existence Checker"]
        WorkerN --> FileCheckerN["File Existence Checker"]
        
        FileChecker1 --> Downloader1["Content Downloader"]
        FileChecker2 --> Downloader2["Content Downloader"]
        FileCheckerN --> DownloaderN["Content Downloader"]
        
        Downloader1 --> FileSaver1["File Saver"]
        Downloader2 --> FileSaver2["File Saver"]
        DownloaderN --> FileSaverN["File Saver"]
    end
    
    FileSaver1 --> FileSystem["File System"]
    FileSaver2 --> FileSystem
    FileSaverN --> FileSystem
```

Sources: [README.md:105-109](), [README.md:154-155]()

### Content Types and Processing

The system can handle various types of content from both Douyin and TikTok platforms:

```mermaid
graph TD
    subgraph "Content Types"
        Videos["Videos"]
        Images["Image Sets"]
        LiveStreams["Live Streams"]
        Profiles["User Profiles"]
        Comments["Comments"]
        Music["Original Sound"]
        Covers["Cover Images"]
        Descriptions["Video Descriptions"]
    end
    
    subgraph "Content Processing"
        MetadataExtraction["Metadata Extraction"]
        Filtering["Content Filtering"]
        NoWatermark["Watermark Removal"]
        CustomNaming["Custom Naming"]
    end
    
    Videos --> MetadataExtraction
    Images --> MetadataExtraction
    LiveStreams --> MetadataExtraction
    Profiles --> MetadataExtraction
    Comments --> MetadataExtraction
    
    MetadataExtraction --> Filtering
    Filtering --> NoWatermark
    NoWatermark --> CustomNaming
    CustomNaming --> FileSystem["File System"]
```

Sources: [README.md:56-101]()

## Configuration System

The configuration system allows users to customize various aspects of the TikTokDownload functionality.

### Configuration Options

```mermaid
graph TD
    subgraph "Configuration Categories"
        DownloadSettings["Download Settings"]
        ContentSettings["Content Settings"]
        APISettings["API Settings"]
        OutputSettings["Output Settings"]
    end
    
    subgraph "Download Settings"
        SavePath["Custom Save Path"]
        AsyncThreads["Async Thread Count"]
        Concurrency["Network Concurrency"]
        TimeoutRetry["Timeout Retry"]
        DownloadInterval["Download Interval"]
    end
    
    subgraph "Content Settings"
        MaxItems["Max Items"]
        LikeThreshold["Like Threshold"]
        PlayThreshold["Play Threshold"]
        TimeRange["Time Range Filter"]
    end
    
    subgraph "API Settings"
        CookieConfig["Cookie Settings"]
        ProxySettings["Proxy Settings"]
        AutoUpdate["Auto Update"]
    end
    
    subgraph "Output Settings"
        FilenameTemplate["Filename Template"]
        IncludeSound["Include Sound"]
        IncludeCover["Include Cover"]
        IncludeDescription["Include Description"]
    end
    
    ConfigManager["Configuration Manager"] --> DownloadSettings
    ConfigManager --> ContentSettings
    ConfigManager --> APISettings
    ConfigManager --> OutputSettings
```

Sources: [README.md:124-140](), [README.md:144-147]()

### File Structure and Organization

The system organizes downloaded content based on user configuration, platform, and content type:

```mermaid
graph TD
    RootDir["Root Directory"] --> DouyinDir["Douyin Content"]
    RootDir --> TikTokDir["TikTok Content"]
    
    DouyinDir --> DUserDir["User Folders"]
    TikTokDir --> TUserDir["User Folders"]
    
    DUserDir --> DVideos["Videos"]
    DUserDir --> DImages["Images"]
    DUserDir --> DCovers["Covers"]
    DUserDir --> DMusic["Music"]
    DUserDir --> DDescriptions["Descriptions"]
    
    TUserDir --> TVideos["Videos"]
    TUserDir --> TImages["Images"]
    TUserDir --> TCovers["Covers"]
    TUserDir --> TMusic["Music"]
    TUserDir --> TDescriptions["Descriptions"]
```

Sources: [README.md:125](), [README.md:131-133]()

## Platform-Specific Implementations

The system implements platform-specific modules for Douyin and TikTok, each handling the unique requirements of its respective platform.

### Douyin Module

```mermaid
classDiagram
    class DouyinCLI {
        +douyin()
        +process_url()
        +download_video()
        +download_user_videos()
        +download_favorite_videos()
        +download_liked_videos()
        +download_image_sets()
        +download_cover()
        +download_description()
        +download_sound()
        +download_live()
        +download_collection()
    }
    
    class DouyinAPIClient {
        +generate_abogus()
        +generate_xbogus()
        +get_user_info()
        +get_user_posts()
        +get_user_favorites()
        +get_user_likes()
        +get_live_info()
        +get_collection_videos()
    }
    
    class DouyinDownloader {
        +async_download()
        +check_file_exists()
        +rename_file()
        +parse_filename_template()
    }
    
    DouyinCLI --> DouyinAPIClient : uses
    DouyinCLI --> DouyinDownloader : uses
```

Sources: [README.md:55-80](), [TikTokTool.py:41-42]()

### TikTok Module

```mermaid
classDiagram
    class TikTokCLI {
        +tiktok()
        +process_url()
        +download_video()
        +download_user_videos()
        +download_favorite_videos()
        +download_liked_videos()
        +download_image_sets()
        +download_cover()
        +download_description()
        +download_sound()
        +download_playlist()
        +download_collection()
        +download_search_videos()
    }
    
    class TikTokAPIClient {
        +generate_xbogus()
        +generate_x_tt_params()
        +get_user_info()
        +get_user_posts()
        +get_user_favorites()
        +get_user_likes()
        +get_live_info()
        +get_playlist_videos()
        +get_collection_videos()
        +search_videos()
    }
    
    class TikTokDownloader {
        +async_download()
        +check_file_exists()
        +rename_file()
        +parse_filename_template()
    }
    
    TikTokCLI --> TikTokAPIClient : uses
    TikTokCLI --> TikTokDownloader : uses
```

Sources: [README.md:82-101](), [TikTokTool.py:41-42]()

## Entry Point and Platform Selection

The entry point for the system is the `TikTokTool.py` script, which provides a command-line interface for selecting the platform and executing the appropriate CLI handler.

```mermaid
flowchart TD
    Start["TikTokTool.py"] --> CheckArgs["Check Command Line Arguments"]
    
    CheckArgs -->|No Arguments| DisplayHelp["Display Help Message"]
    DisplayHelp --> PromptSelection["Prompt Platform Selection"]
    
    CheckArgs -->|Has Arguments| PromptSelection
    
    PromptSelection --> DouyinSelected["Select Douyin"]
    PromptSelection --> TikTokSelected["Select TikTok"]
    
    DouyinSelected --> ImportDouyinCLI["Import Douyin CLI"]
    TikTokSelected --> ImportTikTokCLI["Import TikTok CLI"]
    
    ImportDouyinCLI --> ExecuteDouyinCLI["Execute Douyin CLI"]
    ImportTikTokCLI --> ExecuteTikTokCLI["Execute TikTok CLI"]
    
    ExecuteDouyinCLI --> End["End"]
    ExecuteTikTokCLI --> End
```

Sources: [TikTokTool.py:27-52]()

## Integration Architecture

The system integrates with several external systems and libraries to provide its functionality.

### External Dependencies

| Dependency | Purpose | Usage |
|------------|---------|-------|
| httpx | HTTP client for API requests | Making API requests to Douyin and TikTok |
| click | Command-line interface creation | Building the CLI interface |
| aiofiles | Asynchronous file operations | Writing downloaded files asynchronously |
| aiosqlite | Asynchronous SQLite operations | Storing metadata and configuration |
| rich | Rich text and formatting in terminal | Enhancing the CLI user experience |
| qrcode | QR code generation | Enabling scan code login |
| pyyaml | YAML parsing | Processing configuration files |
| jsonpath-ng | JSON parsing | Processing API responses |
| m3u8 | M3U8 playlist parsing | Handling live stream playlists |

Sources: [README.md:331-342]()

### JavaScript VM Integration

```mermaid
flowchart TD
    PyCode["Python Code"] --> JSBridge["JavaScript Bridge"]
    JSBridge --> JSEnvironment["JavaScript VM Environment"]
    
    JSEnvironment --> XBogusJS["XBogus.js"]
    JSEnvironment --> ABogusJS["ABogus.js"]
    JSEnvironment --> SVWebIDJS["s_v_web_id.js"]
    JSEnvironment --> TTParamsJS["x-tt-params.js"]
    
    XBogusJS --> JSBridge
    ABogusJS --> JSBridge
    SVWebIDJS --> JSBridge
    TTParamsJS --> JSBridge
    
    JSBridge --> PyCode
    
    PyCode --> APIRequest["API Request with Generated Parameters"]
```

Sources: [README.md:166-177](), [README-EN.md:99-105]()

## Conclusion

The TikTokDownload system employs a modular architecture that separates platform-specific concerns while sharing core functionality. This design enables the system to efficiently handle the distinct requirements of both Douyin and TikTok platforms while minimizing code duplication.

Key architectural features include:

1. **Platform Separation**: Clear separation between Douyin and TikTok functionality
2. **Asynchronous Processing**: Efficient parallel downloading of multiple content items
3. **Complex Authentication Handling**: Management of platform-specific authentication requirements
4. **Flexible Configuration**: Customizable behavior through configuration settings
5. **Modular Design**: Separation of concerns for improved maintainability

For more detailed information about specific components, see [System Components](#4.1). For details about the authentication process, see [API Authentication](#4.2). For information about the download process, see [Download Process](#4.3).

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [TikTokTool.py](TikTokTool.py)

</details>



This document provides a detailed description of the key components that make up the TikTokDownload system and explains how they interact with each other. It covers the architectural structure, core modules, and system interactions from a technical perspective. For information about the API authentication process specifically, see [API Authentication](#4.2), and for details on the download process, see [Download Process](#4.3).

## System Architecture Overview

The TikTokDownload system (also known as F2) is structured as a modular application with platform-specific components that share core functionality. The system allows users to download content from both Douyin (Chinese TikTok) and TikTok platforms through a command-line interface.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Application Entrypoint"
        TikTokTool["TikTokTool.py (Entry Point)"]
    end
    
    subgraph "Platform Selection"
        CLI["Command Line Interface"]
    end
    
    subgraph "Platform-Specific Modules"
        DouyinModule["f2.apps.douyin"]
        TikTokModule["f2.apps.tiktok"]
    end
    
    subgraph "Core Services"
        Auth["Authentication Manager"]
        Downloader["Content Downloader"]
        Config["Configuration Manager"]
        APILayer["API Interaction Layer"]
    end
    
    subgraph "External Interfaces"
        DouyinAPI["Douyin API"]
        TikTokAPI["TikTok API"]
        FileSystem["File System"]
    end
    
    TikTokTool --> CLI
    CLI --> DouyinModule
    CLI --> TikTokModule
    
    DouyinModule --> Auth
    DouyinModule --> Downloader
    DouyinModule --> Config
    
    TikTokModule --> Auth
    TikTokModule --> Downloader
    TikTokModule --> Config
    
    Auth --> APILayer
    Downloader --> APILayer
    
    APILayer --> DouyinAPI
    APILayer --> TikTokAPI
    
    Downloader --> FileSystem
    Config --> FileSystem
```

Sources: [TikTokTool.py:20-52](), [README.md:53-102]()

## Core System Components

### 1. Application Entry Point (TikTokTool)

The `TikTokTool.py` file serves as the main entry point for the application. It provides the initial user interface for selecting between the Douyin and TikTok platforms.

Key features:
- Initializes the Rich Console Manager for enhanced console output
- Processes command-line arguments
- Imports platform-specific CLI modules
- Facilitates platform selection via user prompt

```mermaid
classDiagram
    class TikTokTool {
        +RCManager: RichConsoleManager
        +clis: list
        +main()
        +select_platform()
    }
    
    class F2Library {
        +__version__
        +apps
        +cli
        +utils
    }
    
    TikTokTool --> F2Library: imports
```

Sources: [TikTokTool.py:21-52]()

### 2. F2 Library

The F2 library is the core package that provides all the functionality for interacting with Douyin and TikTok. It's organized into several modules:

- `f2.apps`: Contains platform-specific modules
- `f2.cli`: Contains CLI-related functionality
- `f2.utils`: Contains utility functions used across the system

```mermaid
classDiagram
    class F2Library {
        +__version__: string
        +apps: module
        +cli: module
        +utils: module
    }
    
    class Apps {
        +douyin: module
        +tiktok: module
    }
    
    class CLI {
        +cli_console: module
        +commands: module
    }
    
    class Utils {
        +config: module
        +network: module
        +file: module
        +misc: module
    }
    
    F2Library --> Apps: contains
    F2Library --> CLI: contains
    F2Library --> Utils: contains
```

Sources: [TikTokTool.py:21-24](), [README.md:53-102]()

### 3. Platform-Specific Modules

The system maintains separate modules for Douyin and TikTok functionality, with each platform having its own CLI interface and specialized API handlers.

#### 3.1 Douyin Module

The Douyin module (`f2.apps.douyin`) handles all interactions with the Douyin platform. It includes:

- CLI interface specific to Douyin
- Implementation of Douyin-specific API endpoints
- Processing of Douyin URLs and content IDs
- Handling of Douyin authentication parameters (ABogus)

#### 3.2 TikTok Module

The TikTok module (`f2.apps.tiktok`) handles all interactions with the TikTok platform. It includes:

- CLI interface specific to TikTok
- Implementation of TikTok-specific API endpoints
- Processing of TikTok URLs and content IDs
- Handling of TikTok authentication parameters

```mermaid
classDiagram
    class DouyinCLI {
        +douyin()
        +process_url()
        +download_video()
        +download_user_info()
        +download_live()
        +download_favorites()
        +download_liked()
        +download_images()
    }
    
    class TikTokCLI {
        +tiktok()
        +process_url()
        +download_video()
        +download_user_info()
        +download_live()
        +download_favorites()
        +download_liked()
        +download_images()
    }
    
    class APIManager {
        +generate_xbogus()
        +generate_abogus()
        +get_cookies()
        +make_request()
    }
    
    DouyinCLI --> APIManager: uses
    TikTokCLI --> APIManager: uses
```

Sources: [TikTokTool.py:41-44](), [README.md:53-102]()

### 4. Core Services

#### 4.1 Authentication Manager

The Authentication Manager handles the complex authentication requirements for both Douyin and TikTok APIs, generating necessary security parameters and managing cookies.

Key features:
- Generates ABogus parameters for Douyin
- Generates XBogus parameters for both platforms
- Manages cookie values (ttwid, s_v_web_id, etc.)
- Handles API authentication flow

#### 4.2 Content Downloader

The Content Downloader is responsible for downloading and saving content from both platforms. It leverages asynchronous processing for efficient parallel downloads.

Key features:
- Asynchronous downloading of multiple content items
- File existence checking to avoid duplicates
- Content filtering based on user preferences
- Support for various content types (videos, images, etc.)

#### 4.3 Configuration Manager

The Configuration Manager handles user configuration settings and provides a flexible system for customizing the tool's behavior.

Key features:
- Loading and saving configuration
- Setting and getting configuration values
- Supporting multiple configuration profiles
- Handling default values

```mermaid
classDiagram
    class AuthManager {
        +generate_xbogus()
        +generate_abogus()
        +get_cookies()
        +verify_fp()
        +generate_s_v_web_id()
        +generate_ttwid()
        +generate_msToken()
    }
    
    class DownloadManager {
        +async_download()
        +check_file_exists()
        +rename_file()
        +save_metadata()
        +download_image()
        +download_video()
        +download_audio()
    }
    
    class ConfigManager {
        +load_config()
        +save_config()
        +get_setting()
        +set_setting()
        +create_profile()
        +switch_profile()
    }
    
    class APILayer {
        +make_request()
        +parse_response()
        +handle_rate_limits()
        +retry_mechanism()
    }
    
    AuthManager --> APILayer: authenticates
    DownloadManager --> APILayer: makes requests
    DownloadManager --> ConfigManager: uses settings
```

Sources: [README.md:53-102](), [README.md:105-141]()

### 5. API Interaction Layer

The API Interaction Layer serves as the interface between the system and the external Douyin and TikTok APIs. It handles HTTP requests, response parsing, and error handling.

Key components:
- Request formation and parameter generation
- Response parsing and data extraction
- Rate limit handling and retry mechanisms
- Error handling and recovery

## Component Interaction Flow

The following diagram illustrates how the components interact during a typical content download operation:

```mermaid
sequenceDiagram
    participant User
    participant TikTokTool as "TikTokTool.py"
    participant PlatformCLI as "Platform CLI (Douyin/TikTok)"
    participant Auth as "Authentication Manager"
    participant API as "API Interaction Layer"
    participant Downloader as "Content Downloader"
    participant Config as "Configuration Manager"
    participant FileSystem as "File System"
    
    User->>TikTokTool: Launch application with arguments
    TikTokTool->>User: Prompt for platform selection
    User->>TikTokTool: Select platform
    
    TikTokTool->>PlatformCLI: Call platform-specific CLI
    
    PlatformCLI->>Config: Load configuration
    Config->>PlatformCLI: Return configuration
    
    PlatformCLI->>Auth: Authenticate with API
    Auth->>API: Generate authentication parameters
    API->>Auth: Return authentication tokens
    
    PlatformCLI->>API: Request content metadata
    API->>PlatformCLI: Return content metadata
    
    PlatformCLI->>Downloader: Schedule download tasks
    
    loop For each content item
        Downloader->>FileSystem: Check if file exists
        FileSystem->>Downloader: File existence status
        
        alt File doesn't exist
            Downloader->>API: Request media URL
            API->>Downloader: Return media URL
            Downloader->>FileSystem: Save content
            FileSystem->>Downloader: Save confirmation
        else File exists
            Downloader->>Downloader: Skip download
        end
    end
    
    Downloader->>PlatformCLI: Download complete
    PlatformCLI->>User: Display completion message
```

Sources: [TikTokTool.py:27-52](), [README.md:105-141]()

## Component Implementation Details

### Configuration System

The Configuration Manager uses YAML files to store and manage user preferences, including:

- Download paths
- Authentication settings
- Content filtering preferences
- File naming templates
- Platform-specific settings

Each user can have multiple configuration profiles, allowing different settings for different use cases.

### Authentication Implementation

The Authentication Manager handles various authentication parameters required by Douyin and TikTok:

| Parameter | Platform | Purpose |
|-----------|----------|---------|
| ABogus | Douyin | Security signature for API requests |
| XBogus | Both | Security signature for API requests |
| verifyFp | Douyin | Fingerprinting parameter |
| s_v_web_id | Douyin | Session identification |
| ttwid | Both | Authentication token |
| msToken | Both | Session token |
| x-tt-params | TikTok | Request parameter encryption |

### Downloader Implementation

The Content Downloader implements asynchronous downloading capabilities:

- Uses Python's asyncio for concurrent downloads
- Implements concurrent connection limits to avoid API throttling
- Provides timeout and retry mechanisms
- Supports various content types (video, audio, images)

### File System Integration

The system integrates with the local file system for:

- Storing downloaded content
- Organizing content by user, type, and other criteria
- Managing configuration files
- Checking for duplicate files

## Conclusion

The TikTokDownload system is built with a modular architecture that separates platform-specific concerns while sharing core functionality. The clear separation between components allows for maintainability and extensibility, with new features able to be added to one platform without affecting the other. The system's asynchronous design enables efficient downloading of multiple content items, while the flexible configuration system allows users to customize their experience.

Sources: [README.md:31-177](), [TikTokTool.py:20-52]()

---

# Page: API Authentication

# API Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API/TikTokTool.txt](API/TikTokTool.txt)
- [README-EN.md](README-EN.md)
- [README.md](README.md)

</details>



This page explains how the TikTokDownload system authenticates with both Douyin (Chinese TikTok) and TikTok APIs to access protected content. For information about the actual download implementation, see [Download Process](#4.3).

## Overview

Authentication is a critical component of the TikTokDownload system, as both the Douyin and TikTok platforms implement strict security measures to protect their APIs. These platforms use various security parameters that must be included in API requests for successful content retrieval.

The system implements several authentication mechanisms that handle:
1. Generation of platform-specific security parameters
2. Cookie management and extraction
3. QR code-based login capabilities
4. Session maintenance across requests

```mermaid
graph TD
    subgraph "Authentication Flow"
        Request["User Request"] --> Authentication["Authentication System"]
        Authentication --> ParameterGeneration["Security Parameter Generation"]
        Authentication --> CookieManagement["Cookie Management"]
        Authentication --> SessionHandling["Session Handling"]
    
        ParameterGeneration --> API["Platform APIs"]
        CookieManagement --> API
        SessionHandling --> API
    
        API --> Response["Content Access"]
    end
```

Sources: README.md:154-178

## Authentication Parameters

Both Douyin and TikTok platforms require specific security parameters to be included in API requests. The system supports generation and management of the following parameters:

| Parameter | Platform | Purpose |
|-----------|----------|---------|
| XBogus | Douyin, TikTok | Security signature parameter |
| ABogus | Douyin | Newer security parameter (replaced XBogus) |
| verifyFp | Douyin | Browser fingerprint verification |
| s_v_web_id | Douyin | Session verification ID |
| ttwid | Douyin, TikTok | Authentication cookie |
| _signature | Douyin | Request signature |
| x-tt-params | TikTok | Encrypted request parameters |
| msToken | Douyin, TikTok | Session token |
| odin_tt | TikTok | Session parameter |
| device_Id | TikTok | Device identifier |

These parameters must be included in request headers or query strings depending on the specific API endpoint.

Sources: README.md:166-177

## Authentication Components

The TikTokDownload system implements authentication through a modular approach that separates different authentication concerns:

```mermaid
graph TD
    subgraph "Authentication Components"
        APIManager["APIManager"] --> XBogusGenerator["XBogus Generator"]
        APIManager --> ABogusGenerator["ABogus Generator"]
        APIManager --> CookieHandler["Cookie Handler"]
        APIManager --> RequestBuilder["Request Builder"]
        
        XBogusGenerator --> JSEngine["JavaScript Engine"]
        ABogusGenerator --> JSEngine
        
        CookieHandler --> AutoCookie["Auto Cookie Extraction"]
        CookieHandler --> ScanLogin["QR Code Login"]
        CookieHandler --> ManualConfig["Manual Configuration"]
        
        JSEngine --> NodeJS["Node.js Runtime"]
        JSEngine --> PythonImpl["Python Implementations"]
    end
```

Sources: README.md:112-113, 154-178

## Parameter Generation

The system generates security parameters through two main approaches:

1. **JavaScript Execution**: Using Node.js to execute the same algorithms that the platforms use
2. **Python Implementations**: Native Python implementations of some algorithms

### XBogus Parameter

XBogus is a critical security parameter used by both Douyin and TikTok. The system generates this parameter through the `generate_xbogus()` method in the APIManager class.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant APIManager as "APIManager"
    participant XBogus as "XBogus Generator"
    participant Platform as "Douyin/TikTok API"
    
    App->>APIManager: make_request()
    APIManager->>XBogus: generate_xbogus(url, params)
    XBogus-->>APIManager: Return XBogus value
    APIManager->>APIManager: Add XBogus to request
    APIManager->>Platform: Send authenticated request
    Platform-->>APIManager: Return response
    APIManager-->>App: Return processed data
```

Sources: README.md:116-117

### ABogus Parameter

ABogus is a newer security parameter used by Douyin that has replaced XBogus in some newer API endpoints. The system generates this parameter through the `generate_abogus()` method.

Sources: README.md:55, 117-118

## Cookie Management

Cookies are essential for authentication with both platforms. The TikTokDownload system provides several methods for obtaining and managing cookies:

```mermaid
graph TD
    subgraph "Cookie Management"
        AutoExtraction["Auto Extraction\n(--auto-cookie)"] --> CookieManager["Cookie Manager"]
        ScanLogin["QR Code Login"] --> CookieManager
        ManualEntry["Manual Configuration"] --> CookieManager
        
        CookieManager --> Storage["Cookie Storage"]
        Storage --> Retrieval["Retrieval for Requests"]
        
        Retrieval --> AuthHeaders["Authentication Headers"]
    end
```

Sources: README.md:112-113

### Auto Cookie Extraction

The system can automatically extract cookies from the user's browser using the `--auto-cookie` command-line option. This eliminates the need for manual cookie entry.

```
f2 douyin user https://v.douyin.com/abcdef/ --auto-cookie
```

Sources: README.md:112-113

### QR Code Scan Login

For users without existing cookies, the system provides a QR code-based login feature. This displays a QR code that the user can scan with their mobile app to authenticate:

```mermaid
sequenceDiagram
    participant User
    participant System
    participant Platform as "Douyin/TikTok"
    
    System->>Platform: Request login QR code
    Platform-->>System: Return QR code data
    System->>User: Display QR code
    User->>User: Scan with mobile app
    User->>Platform: Authorize via app
    Platform-->>System: Return authentication cookies
    System->>System: Store cookies
    System->>User: Display login success
```

Sources: README.md:176

## Platform-Specific Authentication

The authentication requirements differ between Douyin and TikTok, requiring platform-specific approaches.

### Douyin Authentication

Douyin now primarily relies on the ABogus parameter for newer endpoints, while still supporting XBogus for backward compatibility. Other important parameters include:

- verifyFp
- s_v_web_id
- ttwid
- _signature
- msToken

### TikTok Authentication

TikTok authentication focuses on:

- XBogus
- x-tt-params
- ttwid
- msToken
- odin_tt
- device_Id

## API Model Integration

The system implements API models that simplify the generation of security parameters. These models encapsulate the required parameters for specific endpoints:

```mermaid
graph TD
    subgraph "API Model"
        APIRequest["API Request"] --> ModelGenerator["API Model Generator"]
        ModelGenerator --> XBogusModel["XBogus Model"]
        ModelGenerator --> ABogusModel["ABogus Model"]
        
        XBogusModel --> RequestBuilder["Request Builder"]
        ABogusModel --> RequestBuilder
        RequestBuilder --> APICall["API Call"]
    end
```

For more information on using API models, refer to the links in the README.md file.

Sources: README.md:114-121

## Authentication Workflow

The overall authentication workflow combines all these elements to provide seamless authentication:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Auth as "Authentication Manager"
    participant Params as "Parameter Generator"
    participant API as "Platform API"
    
    User->>CLI: Submit download request
    CLI->>Auth: Initialize authentication
    Auth->>Auth: Check for existing cookies
    
    alt No cookies available
        Auth->>API: Request QR code
        API-->>Auth: Return QR code
        Auth->>User: Display QR code
        User->>User: Scan with mobile app
        API-->>Auth: Send authentication cookies
    else Have cookies
        Auth->>Auth: Load existing cookies
    end
    
    Auth->>Params: Generate security parameters
    Params-->>Auth: Return XBogus/ABogus/etc.
    Auth->>Auth: Build complete authentication headers
    Auth->>API: Submit authenticated request
    API-->>Auth: Return requested data
    Auth-->>CLI: Return data for processing
    CLI-->>User: Show download progress
```

Sources: README.md:105-177

## Troubleshooting Authentication

Common authentication issues include:

1. **Expired Cookies**: If you encounter "401 Unauthorized" errors, your cookies may have expired
2. **Parameter Generation Failures**: JavaScript engine errors or outdated algorithms
3. **API Changes**: Platforms frequently update their security measures

For solutions to these issues:
- Use the `--auto-cookie` flag to refresh cookies
- Ensure you're using the latest version of the tool
- Check the GitHub issues for any reported authentication problems

## Related Information

For more details on using the authentication system, please refer to:
- [Getting Started](#2)
- [Configuration Options](#3.3)
- [System Components](#4.1)

---

# Page: Download Process

# Download Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)

</details>



This document details the technical architecture and implementation of the content download process in the TikTokDownload (F2) system. It explains how the system identifies, requests, and saves content from both Douyin and TikTok platforms. For information about API authentication mechanisms used during this process, see [API Authentication](#4.2).

## 1. Download Process Overview

The TikTokDownload system implements a robust, asynchronous content download pipeline that handles various content types from both Douyin and TikTok platforms. The download process involves multiple steps from user-initiated requests through content identification, retrieval, and storage.

### High-Level Download Process Flow

```mermaid
flowchart TD
    A["User Input (URL/ID)"] --> B["URL/ID Processing"]
    B --> C["API Request Preparation"]
    C --> D["Authentication Parameters"]
    D --> E["Content Metadata Retrieval"]
    E --> F["Content Filtering (Optional)"]
    F --> G["Media URL Extraction"]
    G --> H["File Existence Check"]
    H -- "File Exists" --> I["Skip Download"]
    H -- "File Doesn't Exist" --> J["Async Download Task Creation"]
    J --> K["Content Download"]
    K --> L["File Saving"]
    L --> M["Rename/Format (If Configured)"]
    M --> N["Download Completion"]
```

Sources: README.md, README-EN.md

## 2. Content Identification Process

Before downloading, the system must identify the content type and extract necessary identifiers from user input. This process handles various input formats including short URLs, long URLs, and direct identifiers.

### URL and Content ID Processing

```mermaid
flowchart TD
    A["Input URL/ID"] --> B["Input Type Detection"]
    B -- "Short URL" --> C["URL Expansion"]
    B -- "Long URL" --> D["URL Parsing"]
    B -- "Direct ID" --> E["ID Validation"]
    
    C --> F["Extract Platform Identifier"]
    D --> F
    E --> F
    
    F --> G["Platform Selection (Douyin/TikTok)"]
    G --> H["Content Type Identification"]
    
    H -- "User Profile" --> I["Profile ID Extraction"]
    H -- "Video" --> J["Video ID Extraction"]
    H -- "Image Set" --> K["Image Set ID Extraction"]
    H -- "Collection" --> L["Collection ID Extraction"]
    H -- "Live Stream" --> M["Room ID Extraction"]
    
    I --> N["API Request Preparation"]
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: README.md

## 3. Asynchronous Download Implementation

The system utilizes asynchronous processing to efficiently download multiple content items simultaneously, managing system resources and reducing API errors through controlled concurrency.

### Asynchronous Download Architecture

```mermaid
classDiagram
    class DownloadManager {
        +async_download()
        +check_file_exists()
        +rename_file()
        +save_metadata()
    }
    
    class AsyncDownloader {
        +download_queue
        +worker_count
        +timeout
        +retry_count
        +start_workers()
        +add_task()
        +process_task()
    }
    
    class FileSystem {
        +save_file()
        +check_path_exists()
        +create_directory()
        +generate_filename()
    }
    
    class ContentProcessor {
        +process_video()
        +process_image()
        +process_audio()
        +remove_watermark()
    }
    
    DownloadManager --> AsyncDownloader: uses
    AsyncDownloader --> FileSystem: interacts with
    AsyncDownloader --> ContentProcessor: processes content with
```

Sources: README.md (Lines 105-109)

## 4. Download Request and Response Handling

The system interacts with platform APIs to request and receive content, handling authentication, request formation, and response processing.

### Request-Response Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as Command Line Interface
    participant Platform as Platform Module
    participant APIManager as API Manager
    participant Downloader as Content Downloader
    participant FileSystem as File System
    
    User->>CLI: Input content URL/ID
    CLI->>Platform: Process request
    Platform->>APIManager: Prepare API request
    
    Note right of APIManager: Generate authentication parameters <br/>(XBogus, ABogus, etc.)
    
    APIManager->>Platform: Return API request
    Platform->>APIManager: Request content metadata
    APIManager-->>Platform: Return content metadata
    
    Platform->>Downloader: Schedule download tasks
    
    loop For each content item
        Downloader->>FileSystem: Check if file exists
        alt File exists
            FileSystem-->>Downloader: Skip download
        else File doesn't exist
            Downloader->>APIManager: Request media URL
            APIManager-->>Downloader: Return media URL
            Downloader->>APIManager: Download content
            APIManager-->>Downloader: Stream content
            Downloader->>FileSystem: Save content
            FileSystem-->>Downloader: Confirm save
        end
    end
    
    Downloader-->>Platform: Download complete
    Platform-->>CLI: Operation result
    CLI-->>User: Display completion message
```

Sources: README.md (Lines 55-68, 105-109)

## 5. Content Type-Specific Download Processes

The system handles different content types using specialized download processes tailored to the characteristics of each content type.

### Content Type Handling

| Content Type | Process Characteristics | Key Challenges |
|--------------|-------------------------|----------------|
| Videos | Watermark removal, original sound preservation | Stream processing, format handling |
| Image Sets | Multiple image handling, maintaining order | Parallel downloads, naming conventions |
| Live Streams | Real-time processing, continuous downloading | Stream buffering, connection management |
| Cover Images | High-quality extraction | Image format conversion |
| Audio | Format extraction, metadata preservation | Audio quality maintenance |
| User Information | JSON processing, profile image downloads | Data structure handling |

Sources: README.md (Lines 55-68, 123-139)

## 6. File Management

The system implements robust file management to prevent duplicate downloads, organize content, and apply custom naming conventions.

### File Management Process

```mermaid
flowchart TD
    A["Download Task"] --> B["Generate Path from Template"]
    B --> C["Check if File Exists"]
    
    C -- "File Exists" --> D["Duplicate Handling"]
    D -- "Skip" --> E["Mark as Completed"]
    D -- "Overwrite" --> F["Continue Download"]
    D -- "Rename" --> G["Generate New Filename"]
    
    C -- "File Does Not Exist" --> H["Directory Check"]
    H -- "Directory Exists" --> F
    H -- "Directory Does Not Exist" --> I["Create Directory"]
    I --> F
    
    G --> F
    F --> J["Save Content to File"]
    J --> K["Post-Processing"]
    K -- "If Configured" --> L["Extract Original Sound"]
    K -- "If Configured" --> M["Save Cover Image"]
    K -- "If Configured" --> N["Save Description Text"]
    
    L --> O["Final Completion"]
    M --> O
    N --> O
    E --> O
```

Sources: README.md (Lines 125-139, 153-156)

## 7. Error Handling and Retry Mechanism

The download process includes comprehensive error handling and retry mechanisms to ensure successful downloads even in challenging network conditions or when facing API limitations.

### Error Handling Flow

```mermaid
flowchart TD
    A["Download Attempt"] --> B{"Success?"}
    B -- "Yes" --> C["Save Content"]
    B -- "No" --> D["Error Categorization"]
    
    D -- "Network Error" --> E["Retry with Backoff"]
    D -- "API Rate Limit" --> F["Wait and Retry"]
    D -- "Authentication Error" --> G["Refresh Authentication"]
    D -- "Resource Not Found" --> H["Mark as Failed"]
    D -- "Other Error" --> I["Log Error and Retry"]
    
    E --> J{"Retry Count < Max?"}
    F --> J
    G --> J
    I --> J
    
    J -- "Yes" --> K["Increase Retry Count"]
    J -- "No" --> L["Mark as Failed"]
    
    K --> A
    C --> M["Download Complete"]
    H --> N["Error Reporting"]
    L --> N
```

Sources: README.md (Lines 107-109)

## 8. Implementation Components

The key code components involved in the download process are organized to handle different aspects of content downloading.

### Core Download Components

```mermaid
classDiagram
    class DouyinCLI {
        +douyin()
        +process_url()
        +download_video()
        +download_user_info()
        +download_live()
    }
    
    class TikTokCLI {
        +tiktok()
        +process_url()
        +download_video()
        +download_user_info()
        +download_live()
    }
    
    class APIManager {
        +generate_xbogus()
        +generate_abogus()
        +get_cookies()
        +make_request()
    }
    
    class DownloadManager {
        +async_download()
        +check_file_exists()
        +rename_file()
        +save_metadata()
    }
    
    class ConfigManager {
        +load_config()
        +save_config()
        +get_setting()
        +set_setting()
    }
    
    DouyinCLI --> APIManager: uses
    TikTokCLI --> APIManager: uses
    DouyinCLI --> DownloadManager: delegates downloads to
    TikTokCLI --> DownloadManager: delegates downloads to
    DownloadManager --> ConfigManager: reads settings from
```

Sources: README.md

## 9. Download Filter and Thresholds

The system provides options to filter downloads based on various criteria such as popularity metrics, publication dates, and content characteristics.

### Download Filtering Process

```mermaid
flowchart TD
    A["Content Metadata"] --> B["Apply Filters"]
    
    subgraph "Filtering Criteria"
        C["Publication Date Filter"]
        D["Like Count Threshold"]
        E["Play Count Threshold"]
        F["Content Type Filter"]
        G["Custom Filter Expression"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    C --> H{"Passes All Filters?"}
    D --> H
    E --> H
    F --> H
    G --> H
    
    H -- "Yes" --> I["Queue for Download"]
    H -- "No" --> J["Skip Content"]
    
    I --> K["Proceed to Download"]
    J --> L["Log Skipped Content"]
```

Sources: README.md (Lines 119-122, 139-140)

## 10. Practical Usage Examples

The table below provides examples of how different content types are downloaded using the system:

| Content Type | Command Structure | Configuration Parameters |
|--------------|-------------------|--------------------------|
| User Videos | `f2 douyin --user <user_id> --count <number>` | `save_path`, `download_music`, `download_cover` |
| Single Video | `f2 douyin --video <video_id>` | `naming_template`, `skip_existing` |
| Image Sets | `f2 douyin --image <image_id>` | `save_path`, `naming_template` |
| Live Stream | `f2 douyin --live <room_id>` | `live_format`, `live_buffer_size` |
| User Collection | `f2 douyin --collection <collection_id>` | `count`, `save_path` |

Sources: README.md (Lines 207-213)

## Conclusion

The download process in TikTokDownload represents a sophisticated system that handles the complexity of retrieving content from Douyin and TikTok platforms. Through asynchronous processing, comprehensive error handling, and platform-specific adaptations, the system provides an efficient and reliable way to download various types of content while respecting system resources and API limitations.

The modular architecture allows for platform-specific implementations while sharing core download functionality, making it adaptable to changes in either platform's API structure. The configuration options provide flexibility for users to customize the download process according to their needs.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README-EN.md](README-EN.md)
- [README.md](README.md)

</details>



This document provides comprehensive information for developers who want to contribute to or extend the TikTokDownload project. It covers the development environment setup, project architecture, build process, contribution guidelines, and extension points.

## Purpose and Scope

This guide is intended for developers who want to:
- Contribute code to the TikTokDownload project
- Build the application from source
- Extend the system with new features
- Understand the architectural design

For basic usage instructions, please refer to [Getting Started](#2).

## Development Environment Setup

### Prerequisites

TikTokDownload requires the following environment:

- Python 3.11.1 or higher (earlier versions may cause unexpected errors)
- Windows Terminal (recommended for better compatibility on Windows)
- Git for version control

### Setting Up the Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/Johnserf-Seed/TikTokDownload.git
   cd TikTokDownload
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   
   # On Windows
   .\venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run tests to verify your setup:
   ```bash
   python -m pytest
   ```

Sources: [README.md:32-44](), [.gitignore:109-116]()

## Project Architecture

TikTokDownload (also known as F2) is designed with a modular architecture that separates platform-specific functionality while sharing core components.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface"]
    end
    
    subgraph "Platform Layer"
        DouyinModule["Douyin Module"]
        TikTokModule["TikTok Module"]
    end
    
    subgraph "Core Services Layer"
        Authentication["Authentication Manager"]
        Downloader["Content Downloader"]
        ConfigManager["Configuration Manager"]
    end
    
    subgraph "External Integration Layer"
        API["API Interaction Layer"]
        FileSystem["File System"]
    end
    
    CLI --> DouyinModule
    CLI --> TikTokModule
    
    DouyinModule --> Authentication
    DouyinModule --> Downloader
    DouyinModule --> ConfigManager
    
    TikTokModule --> Authentication
    TikTokModule --> Downloader
    TikTokModule --> ConfigManager
    
    Authentication --> API
    Downloader --> API
    Downloader --> FileSystem
    ConfigManager --> FileSystem
    
    API --> ExternalServices["Douyin/TikTok APIs"]
```

Sources: [README.md:53-102]()

### Component Responsibilities

| Component | Responsibility |
|-----------|----------------|
| Command Line Interface | Handles user input and displays output |
| Douyin/TikTok Modules | Platform-specific implementations for content access |
| Authentication Manager | Manages cookies, tokens, and security parameters |
| Content Downloader | Handles asynchronous downloading and file management |
| Configuration Manager | Manages user settings and preferences |
| API Interaction Layer | Communicates with Douyin/TikTok APIs |

Sources: [README.md:124-141]()

## Download Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Platform as "Platform Module (Douyin/TikTok)"
    participant Auth as "Authentication Manager"
    participant API as "API Interaction Layer"
    participant Downloader as "Content Downloader"
    participant FileSystem as "File System"
    
    User->>CLI: Input content URL/ID
    CLI->>Platform: Process request
    Platform->>Auth: Generate security parameters
    
    Note over Auth: Generate parameters like<br/>XBogus, ABogus, MSToken, etc.
    
    Auth->>API: Authenticate request
    Platform->>API: Fetch content metadata
    API-->>Platform: Return content metadata
    
    Platform->>Downloader: Schedule download tasks
    
    loop For each content item
        Downloader->>FileSystem: Check if file exists
        
        alt File already exists
            FileSystem-->>Downloader: Confirm file exists
            Downloader-->>Platform: Skip download
        else File doesn't exist
            Downloader->>API: Request content URL
            API-->>Downloader: Return content URL
            Downloader->>FileSystem: Download and save content
            FileSystem-->>Downloader: Confirm save complete
        end
    end
    
    Downloader-->>Platform: Download status
    Platform-->>CLI: Operation result
    CLI-->>User: Display completion message
```

Sources: [README.md:105-110](), [README.md:153-157]()

## Authentication System

TikTokDownload implements complex authentication mechanisms to interact with Douyin and TikTok APIs:

```mermaid
graph TD
    subgraph "Authentication Parameters"
        XBogus["XBogus (Douyin, TikTok)"]
        ABogus["ABogus (Douyin)"]
        VerifyFP["verifyFp (Douyin)"]
        SVWebID["s_v_web_id (Douyin)"]
        TTWID["ttwid (Douyin, TikTok)"]
        WebID["web_id (Douyin)"]
        Signature["_signature (Douyin)"]
        TTParams["x-tt-params (TikTok)"]
        MSToken["msToken (Douyin, TikTok)"]
        OdinTT["odin_tt (TikTok)"]
        DeviceID["device_Id (TikTok)"]
    end
    
    subgraph "Authentication Process"
        CookieManager["Cookie Management"]
        ParamGenerator["Parameter Generation"]
        AuthRequest["Authenticated Request"]
    end
    
    CookieManager --> ParamGenerator
    ParamGenerator --> |"Generate Parameters"| XBogus
    ParamGenerator --> |"Generate Parameters"| ABogus
    ParamGenerator --> |"Generate Parameters"| VerifyFP
    ParamGenerator --> |"Generate Parameters"| SVWebID
    ParamGenerator --> |"Generate Parameters"| TTWID
    ParamGenerator --> |"Generate Parameters"| WebID
    ParamGenerator --> |"Generate Parameters"| Signature
    ParamGenerator --> |"Generate Parameters"| TTParams
    ParamGenerator --> |"Generate Parameters"| MSToken
    ParamGenerator --> |"Generate Parameters"| OdinTT
    ParamGenerator --> |"Generate Parameters"| DeviceID
    
    XBogus --> AuthRequest
    ABogus --> AuthRequest
    VerifyFP --> AuthRequest
    SVWebID --> AuthRequest
    TTWID --> AuthRequest
    WebID --> AuthRequest
    Signature --> AuthRequest
    TTParams --> AuthRequest
    MSToken --> AuthRequest
    OdinTT --> AuthRequest
    DeviceID --> AuthRequest
    
    AuthRequest --> API["API Request"]
```

The authentication system supports:
- Auto-cookie retrieval from browsers
- Scan code login
- Generation of all security parameters locally

Sources: [README.md:111-113](), [README.md:166-177]()

## Building from Source

### Windows Build

You can use the provided build script to create a Windows executable:

```bash
# Run the build script
.\build-win.bat
```

The script uses PyInstaller to package the application and places the executable in the `dist` directory.

### Other Platforms

For other supported platforms:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. Build the application:
   ```bash
   pyinstaller --onefile --icon=f2-logo.ico TikTokTool.py
   ```

Sources: [README.md:186-202]()

## Project Structure

```mermaid
graph TD
    subgraph "Main Package"
        TikTokTool["TikTokTool.py (Entry Point)"]
    end
    
    subgraph "Core Components"
        API["API (API Reference Files)"]
        Server["Server (Server Components)"]
        GUI["GUI (User Interface)"]
    end
    
    subgraph "Configuration"
        Requirements["requirements.txt"]
        BuildScripts["build-win.bat"]
        GitIgnore[".gitignore"]
    end
    
    TikTokTool --> API
    TikTokTool --> Server
    TikTokTool --> GUI
```

Key directories and files:

| Path | Description |
|------|-------------|
| `TikTokTool.py` | Main entry point for the application |
| `API/` | Contains API reference files and examples |
| `Server/` | Server components and algorithms |
| `GUI/` | GUI-related files (to be refactored) |
| `requirements.txt` | Python dependencies |
| `build-win.bat` | Script for building on Windows |

Sources: [README.md:242-297]()

## Extending the System

TikTokDownload is designed to be extensible. Here are the main extension points:

### Adding Support for New Content Types

The system is structured to make it easy to add support for new content types. This is done through the Platform modules and API Interaction Layer.

```mermaid
graph LR
    subgraph "Extension Points"
        NewContent["New Content Type"]
        NewAPI["New API Integration"]
        NewFeature["New Feature"]
    end
    
    subgraph "Core Components"
        Platform["Platform Module"]
        API["API Interaction Layer"]
        Downloader["Content Downloader"]
    end
    
    NewContent --> Platform
    NewAPI --> API
    NewFeature --> Platform
    NewFeature --> API
    NewFeature --> Downloader
```

Key extension points:
1. Platform Modules: To add support for new content types
2. API Interaction Layer: To add new API endpoints
3. Content Downloader: To customize download behavior

Sources: [README.md:53-102]()

## Interface Models and Filters

TikTokDownload provides interface models for generating API parameters and filters for processing data:

1. Interface Models:
   - Generate XBogus parameters for API requests
   - Generate ABogus parameters for API requests
   - Complete parameter generation for platform APIs

2. Interface Data Filters:
   - Filter API response data
   - Improve collection and data processing efficiency

Sources: [README.md:114-121]()

## Contributing Guidelines

### Contribution Process

1. Fork the repository
2. Create a new branch for your feature or bug fix
3. Make your changes
4. Run tests to ensure your changes don't break existing functionality
5. Submit a pull request with a clear description of your changes

### Code Style and Standards

- Follow PEP 8 style guidelines for Python code
- Document new functions and modules with docstrings
- Write unit tests for new functionality
- Keep commit messages clear and descriptive

Sources: [README.md:362-370]()

## Reporting Issues

If you encounter bugs or have feature requests:

1. Go to the [Issues tab](https://github.com/Johnserf-Seed/TikTokDownload/issues)
2. Click "New Issue"
3. Select the appropriate issue template
4. Fill in the required information:
   - Detailed description of the issue
   - Steps to reproduce
   - Expected vs. actual behavior
   - Your environment (OS, Python version, etc.)

Sources: [README.md:322-327]()

## Version History

TikTokDownload follows semantic versioning (MAJOR.MINOR.PATCH):

- MAJOR: Incompatible API changes
- MINOR: New functionality in a backward-compatible manner
- PATCH: Backward-compatible bug fixes

The project has evolved from TikTokDownload to the F2 package, which is now available via pip:

```bash
pip install f2
```

For a complete version history, see [Version History](#5.3).

Sources: [README.md:150-152]()

## License

TikTokDownload is released under the MIT License. See the [LICENSE](LICENSE) file for details.

Sources: [LICENSE:1-22]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Server/build-win.bat](Server/build-win.bat)

</details>



This document provides comprehensive instructions for building the TikTokDownload (F2) system from source code. If you're looking for installation of pre-built binaries, see [Installation](#2.1).

## Overview of the Build Process

TikTokDownload can be built from source on Windows using PyInstaller to create standalone executables. The build process involves setting up the development environment, installing dependencies, and compiling the Python code into executable files.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Python Dependencies"]
    A --> C["Install Node.js Dependencies"]
    B --> D["PyInstaller Build Process"]
    C --> E["Server Component Setup"]
    D --> F["Executable Artifacts"]
    E --> F
    F --> G["Douyin Downloader"]
    F --> H["TikTok Downloader"]
```

Sources: [Server/build-win.bat:1-9]()

## Prerequisites

Before building TikTokDownload, ensure your development environment has the following components installed:

| Requirement | Minimum Version | Purpose |
|-------------|-----------------|---------|
| Python      | 3.7 or newer    | Core runtime environment |
| pip         | Latest          | Python package manager |
| Git         | Latest          | For cloning repository |
| Node.js     | 12.0 or newer   | For server component |
| npm         | Latest          | Node package manager |
| PyInstaller | Latest          | For creating executables |

Sources: [Server/build-win.bat:2-9]()

## Obtaining the Source Code

Clone the official repository from GitHub:

```bash
git clone https://github.com/Johnserf-Seed/TikTokDownload.git
cd TikTokDownload
```

## Installing Dependencies

### Python Dependencies

The project requires several Python packages that must be installed before building:

```bash
pip install -r requirements.txt
```

### Node.js Dependencies

The server component requires Node.js packages:

```bash
cd Server
npm install
```

Sources: [Server/build-win.bat:2-3](), [Server/build-win.bat:8-9]()

## Build Components Architecture

The following diagram illustrates the key components that get compiled during the build process:

```mermaid
classDiagram
    class "TikTokDownload System" {
        +F2Library
        +Server Component
        +Command-Line Interface
    }
    
    class "F2Library" {
        +DouyinModule
        +TikTokModule
        +Core Utilities
    }
    
    class "Server Component" {
        +Server.py
        +Node.js Dependencies
    }
    
    class "Build System" {
        +PyInstaller
        +build-win.bat
        +requirements.txt
    }
    
    class "Build Artifacts" {
        +Server.exe
        +DouyinDownloader.exe
        +TikTokDownloader.exe
    }
    
    "TikTokDownload System" --> "F2Library"
    "TikTokDownload System" --> "Server Component"
    "Build System" --> "TikTokDownload System" : processes
    "Build System" --> "Build Artifacts" : produces
```

Sources: [.gitignore:14-40]()

## Windows Build Process

On Windows, you can use the provided `build-win.bat` script in the Server directory:

```bash
cd Server
build-win.bat
```

The script performs the following operations:

1. Installs Python dependencies from requirements.txt
2. Uses PyInstaller to build Server.py into an executable with specific parameters:
   - `-F`: Creates a single-file bundle
   - `-i ..\f2-logo.ico`: Sets the application icon
   - `--distpath .`: Outputs to current directory
   - `--version-file Server.txt`: Embeds version information
   - `--hidden-import=charset_normalizer.md__mypyc`: Includes required hidden imports
3. Installs Node.js dependencies using npm

Sources: [Server/build-win.bat:4-9]()

## Manual Build Process

For a manual build or on non-Windows platforms:

1. Install PyInstaller if not already installed:
   ```bash
   pip install pyinstaller
   ```

2. Build the main executable:
   ```bash
   pyinstaller -F -i path/to/icon.ico --distpath output_directory main_script.py
   ```

3. For the server component:
   ```bash
   cd Server
   pyinstaller -F -i ../f2-logo.ico --distpath . --version-file Server.txt Server.py
   ```

## Build Process Detailed Flow

The following diagram illustrates the detailed flow of the build process:

```mermaid
flowchart TD
    A["TikTokDownload Source Repository"] --> B["Clone Repository"]
    
    B --> C["Repository Structure"]
    C --> D["Python Source Files"]
    C --> E["requirements.txt"]
    C --> F["Server/Server.py"]
    C --> G["f2-logo.ico"]
    
    E --> H["pip install -r requirements.txt"]
    H --> I["Python Dependencies Installed"]
    
    I & F & G --> J["PyInstaller Build"]
    J --> K["pyinstaller -F -i ../f2-logo.ico --distpath . Server.py"]
    
    F --> L["cd Server"]
    L --> M["npm install"]
    M --> N["Node.js Dependencies Installed"]
    
    K --> O["Server.exe"]
    K --> P["DouyinDownloader.exe"]
    K --> Q["TikTokDownloader.exe"]
    
    N & O & P & Q --> R["Complete Build"]
```

Sources: [Server/build-win.bat:1-9](), [.gitignore:14-40]()

## Build Artifacts and Output Files

After a successful build, the following executables will be created:

| Executable | Description | Path |
|------------|-------------|------|
| Server.exe | The server component | ./Server/ |
| DouyinDownloader.exe | For downloading from Douyin | ./dist/ |
| TikTokDownloader.exe | For downloading from TikTok | ./dist/ |

Note that PyInstaller generates additional files in the `build/` directory during compilation, but these are temporary and not part of the final output.

Sources: [.gitignore:14-40]()

## Troubleshooting Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing Python dependencies | Run `pip install -r requirements.txt` to ensure all requirements are installed |
| PyInstaller errors | Update PyInstaller with `pip install --upgrade pyinstaller` |
| "Failed to execute script" error | Check that all hidden imports are included in the PyInstaller command |
| Missing Node.js modules | Ensure you've run `npm install` in the Server directory |
| Antivirus blocking executables | Temporarily disable antivirus or add an exception for the build directory |
| UPX compression errors | Try building without UPX compression or update UPX to latest version |

## Licensing Considerations

When building from source, note that the project is distributed under the MIT License, which permits modification and redistribution with proper attribution.

Sources: [LICENSE:1-22]()

## Next Steps

After successfully building the executables, you may want to:

1. Move the executables to a suitable location
2. Create shortcuts for easy access
3. Configure the application settings
4. Report any issues found during the build process (see [Reporting Issues](#5.2))

---

# Page: Reporting Issues

# Reporting Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/--------.md](.github/ISSUE_TEMPLATE/--------.md)
- [README-EN.md](README-EN.md)
- [README.md](README.md)

</details>



This page provides detailed guidelines for reporting issues with the TikTokDownload project. A well-documented issue helps developers understand, reproduce, and fix problems efficiently. For information about contributing code fixes, see [Building from Source](#5.1).

## Issue Reporting Process Overview

The TikTokDownload project uses GitHub Issues to track bugs, feature requests, and other project-related questions. Following the proper issue reporting process ensures your concerns are addressed promptly and effectively.

```mermaid
flowchart TD
    A["User Encounters Issue"] --> B["Check Documentation"]
    B --> C["Search Existing Issues"]
    C --> D{"Issue Already Reported?"}
    D -- "Yes" --> E["Comment on Existing Issue"]
    D -- "No" --> F["Create New Issue"]
    F --> G["Select Issue Template"]
    G --> H["Complete Required Information"]
    H --> I["Submit Issue"]
    I --> J["Issue Triage"]
    J --> K{"Issue Valid?"}
    K -- "Yes" --> L["Issue Labeling"]
    L --> M["Development & Resolution"]
    K -- "No" --> N["Issue Closed"]
```

Sources: [.github/ISSUE_TEMPLATE/--------.md]()

## Before Creating a New Issue

Before reporting a new issue, please take these preliminary steps to ensure efficient issue processing:

1. **Check the documentation** - Many common questions are answered in the [F2 documentation](https://johnserf-seed.github.io/f2/quick-start.html)
2. **Search closed issues** - Your problem might have been solved already
3. **Review FAQ** - Check the [Common Questions and Answers](https://johnserf-seed.github.io/f2/question-answer/qa.html) section

This pre-reporting process helps reduce duplicate issues and allows developers to focus on new or unresolved problems.

Sources: [.github/ISSUE_TEMPLATE/--------.md:10-12]()

## Issue Templates

The project provides specific templates for different types of issues. Using the correct template helps organize information and ensures that maintainers have all the details needed to address your problem.

### Bug Report Template

When encountering errors or unexpected behavior, use the bug report template which requests the following information:

| Section | Purpose | Example |
|---------|---------|---------|
| Description | Brief summary of the issue | "Video downloads fail with HTTP 403 error" |
| System Platform | OS, browser, terminal, and F2 version | "Win10 x64, Edge 122.0.2365.52, WT 1.18.10301.0, F2 v0.0.1.5" |
| Reproduction Steps | Exact commands/actions to recreate the issue | "1. Run `f2 douyin -u https://example.com`" |
| Expected Behavior | What should happen | "Video should download successfully" |
| Screenshots | Visual evidence of the issue | [Image of the error message] |
| Debug Logs | Output from running with debug flag | [Log file content] |

Sources: [.github/ISSUE_TEMPLATE/--------.md:20-72]()

## Issue Lifecycle

The following diagram illustrates how issues move through the project workflow, from initial reporting to final resolution.

```mermaid
stateDiagram-v2
    [*] --> "Reported"
    "Reported" --> "Needs Information": Missing details
    "Reported" --> "Confirmed": Complete information
    "Reported" --> "Duplicate": Already exists
    "Needs Information" --> "Confirmed": Info provided
    "Needs Information" --> "Closed": No response
    "Confirmed" --> "In Progress": Developer assigned
    "In Progress" --> "Pull Request Created": Fix implemented
    "Pull Request Created" --> "Merged": PR approved
    "Merged" --> "Fixed": Released in version
    "Fixed" --> [*]
    "Duplicate" --> [*]
    "Closed" --> [*]
```

Sources: [README.md:18-19]()

## Issue Labels

The project uses various labels to categorize and track issues. Understanding these labels helps you follow the status of your reported issue.

| Label | Description |
|-------|-------------|
| bug | Indicates functionality that isn't working as expected |
| duplicate | Issue already exists |
| enhancement | New features or improvements to existing functionality |
| help wanted | Extra attention needed from the community |
| question | Further information is requested |
| confirmed | Issue has been verified and will be fixed |
| wontfix | This will not be addressed |

Sources: [.github/ISSUE_TEMPLATE/--------.md:6]()

## How to Report an Issue

### Gathering Required Information

Before submitting an issue, collect the following information:

1. **F2 Version**: Run `f2 --version` to check your installed version
2. **System Details**: Operating system, browser, and terminal details
3. **Command Line**: The exact command that caused the error
4. **Debug Logs**: Run failing command with `-d DEBUG` flag to generate detailed logs

### Creating a Debug Log

For effective debugging, run the command with the debug flag:

```bash
f2 -d DEBUG [your command here]
```

This generates detailed logs which help developers understand the context and cause of the issue.

Sources: [.github/ISSUE_TEMPLATE/--------.md:48-50]()

## Issue Reporting and Code Interaction

The following diagram illustrates how user-reported issues connect with the project's codebase and development process:

```mermaid
graph TD
    subgraph "User Space"
        A["User Experience"]
        B["Issue Report"]
    end
    
    subgraph "Development Process"
        C["Issue Triage"]
        D["Code Investigation"]
        E["Fix Implementation"]
        F["Release"]
    end
    
    subgraph "Code Entities"
        G["TikTokTool.py"]
        H["f2/apps/douyin"]
        I["f2/apps/tiktok"]
        J["f2/utils"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    D --> G
    D --> H
    D --> I
    D --> J
    
    E --> G
    E --> H
    E --> I
    E --> J
```

Sources: [README.md:245-295]()

## Best Practices for Issue Reporting

To ensure your issue gets prompt attention and resolution:

1. **Be specific**: Provide exact error messages and detailed descriptions
2. **One issue per report**: Create separate reports for different problems
3. **Include reproduction steps**: Make the issue reproducible for developers
4. **Remove sensitive information**: Redact personal data before posting logs
5. **Respond to requests**: Monitor your issue for questions from maintainers

Sources: [.github/ISSUE_TEMPLATE/--------.md:12-18]()

## Communication Channels

While GitHub Issues is the primary channel for reporting problems, the TikTokDownload project offers multiple ways to get support and stay connected:

| Channel | Purpose | Link |
|---------|---------|------|
| GitHub Issues | Bug reports and feature requests | [GitHub Issues](https://github.com/Johnserf-Seed/TikTokDownload/issues) |
| Discord | Community discussion and support | Discord server invite in README |
| Email | Direct communication with maintainer | johnserf-seed@foxmail.com |

Sources: [README.md:322-327](), [README-EN.md:285-288]()

## Issue Resolution Timeframes

Issue resolution times vary based on complexity, severity, and available developer resources. The project is maintained by volunteers, so please be patient while waiting for a response.

For critical issues affecting many users, consider contributing a fix yourself as described in the [Developer Guide](#5).

Sources: [README.md:359-369](), [README-EN.md:316-323]()

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API/TikTokTool.txt](API/TikTokTool.txt)
- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [version](version)

</details>



This page documents the chronological development of the TikTokDownload project, highlighting major releases, significant architectural changes, and feature additions over time. For information about building from source or contributing to the project, see [Building from Source](#5.1) and [Reporting Issues](#5.2).

## 1. Version Evolution Overview

TikTokDownload has undergone significant evolution since its inception, with a major transition from the original monolithic architecture to the newer modular F2 library system. The version numbering has also evolved through this transition.

```mermaid
timeline
    title "TikTokDownload Version Evolution"
    section Legacy Versions
        1.0.0 : "Initial release"
        1.2.0 : "Added multi-user support"
        1.3.0 : "Added live stream support"
        1.4.0 : "Improved no-watermark download"
    section F2 Transition
        1.4.2.2 : "Last pre-F2 release"
        F2 0.0.1.0 : "Initial F2 library release"
        F2 0.0.1.6-pw2 : "Improved F2 with pip workflow"
    section Current
        F2 1.6.0 : "Current stable release"
```

Sources: [version](), [API/TikTokTool.txt:9-10](), [README.md:42-44](), [README.md:189-190]()

## 2. Version Numbering Scheme

### 2.1 Original Versioning System

The original TikTokDownload project used a traditional four-segment version numbering system in the format of `Major.Minor.Patch.Build`. This can be seen in the file version metadata.

### 2.2 F2 Versioning System

With the transition to the F2 library, the project adopted a new versioning scheme with the format `F2 Major.Minor.Patch.Build-suffix` where:
- `Major`: Represents incompatible API changes
- `Minor`: Represents new functionality in a backward-compatible manner
- `Patch`: Represents backward-compatible bug fixes
- `Build`: Internal build number
- `suffix`: Optional designation for special releases (like "pw2" for "pip workflow 2")

Sources: [API/TikTokTool.txt:9-10](), [README.md:189-190]()

## 3. Major Releases and Key Features

### 3.1 Legacy TikTokDownload (Pre-F2)

```mermaid
graph TD
    subgraph "Legacy TikTokDownload Versions"
        V1["v1.0.0"]
        V1_2["v1.2.0"]
        V1_3["v1.3.0"]
        V1_4["v1.4.0"]
        V1_4_2_2["v1.4.2.2 (Last pre-F2)"]

        V1 --> V1_2
        V1_2 --> V1_3
        V1_3 --> V1_4
        V1_4 --> V1_4_2_2
    end

    V1 -.-> F1["Basic Video Download"]
    V1_2 -.-> F2["Multi-user Support"]
    V1_3 -.-> F3["Live Stream Support"]
    V1_4 -.-> F4["Improved No-watermark Download"]
    V1_4_2_2 -.-> F5["XBogus Parameter Support"]
```

- **v1.0.0**
  - Initial release with basic Douyin video download capability
  - Simple command-line interface
  - Basic watermark removal

- **v1.2.0**
  - Added multi-user support
  - Improved URL parsing
  - Added configuration file support

- **v1.3.0**
  - Added live stream download capabilities
  - Improved error handling
  - Added support for downloading user profile information

- **v1.4.0**
  - Redesigned no-watermark download mechanism
  - Added support for batch downloading
  - Improved file naming templates

- **v1.4.2.2**
  - Last release before the transition to F2
  - Added support for XBogus parameter generation
  - Improved cookie handling
  - Enhanced error reporting

Sources: [README.md:42-44](), [API/TikTokTool.txt:9-10](), [API/TikTokTool.txt:32-37]()

### 3.2 F2 Library Releases

```mermaid
graph TD
    subgraph "F2 Library Versions"
        F2_0_0_1["F2 0.0.1.0"]
        F2_0_0_1_6["F2 0.0.1.6-pw2"]
        F2_1_6_0["F2 1.6.0 (Current)"]

        F2_0_0_1 --> F2_0_0_1_6
        F2_0_0_1_6 --> F2_1_6_0
    end

    F2_0_0_1 -.-> FE1["Modular Architecture"]
    F2_0_0_1_6 -.-> FE2["pip Workflow Integration"]
    F2_1_6_0 -.-> FE3["ABogus Parameter Support"]
```

- **F2 0.0.1.0**
  - Complete architectural redesign
  - Modular library structure
  - Improved API authentication
  - Enhanced platform separation (Douyin and TikTok)

- **F2 0.0.1.6-pw2**
  - Integrated pip workflow for easier installation and updates
  - Improved configuration management
  - Added asynchronous download support
  - Enhanced error handling and logging

- **F2 1.6.0 (Current Stable)**
  - Added support for ABogus parameter generation
  - Enhanced TikTok features parity with Douyin
  - Improved proxy support
  - Added support for downloading collections
  - Advanced authentication methods including scan code login

Sources: [README.md:150-152](), [README.md:55-56](), [README.md:189-190]()

## 4. Architectural Evolution

The TikTokDownload project has undergone significant architectural changes from its initial version to the current F2 library system.

```mermaid
graph TD
    subgraph "Legacy Architecture"
        LM["Monolithic Application"]
        LC["Command Parser"]
        LD["Downloader"]
        LA["API Interaction"]
        
        LC --> LM
        LD --> LM
        LA --> LM
    end
    
    subgraph "F2 Library Architecture"
        FM["F2 Library Core"]
        FP1["Douyin Platform Module"]
        FP2["TikTok Platform Module"]
        FC["Configuration Manager"]
        FD["Asynchronous Downloader"]
        FA["API Authentication"]
        
        FP1 --> FM
        FP2 --> FM
        FC --> FM
        FD --> FM
        FA --> FM
    end
    
    LM --> FM
```

### 4.1 Legacy Architecture (Pre-F2)

The original TikTokDownload was designed as a monolithic application with tightly coupled components:

- Single script execution flow
- Limited separation between download logic and API interaction
- Platform-specific code mixed with general functionality
- Synchronous download operations

### 4.2 F2 Library Architecture

The F2 redesign introduced a modular approach with clear separation of concerns:

- Core library with platform-specific modules
- Separation of API authentication, download logic, and configuration
- Asynchronous operations for improved performance
- Clearly defined interfaces between components

Sources: [README.md:55-101](), [README.md:150-152]()

## 5. Feature Addition Timeline

The following diagram illustrates when key features were added to the TikTokDownload project throughout its evolution:

```mermaid
gantt
    title "Feature Addition Timeline"
    dateFormat X
    axisFormat %d
    section Basic Features
        Basic Video Download      :done, 0, 10
        Multi-user Support        :done, 10, 5
        Live Stream Support       :done, 15, 5
        No-watermark Download     :done, 20, 5
    section Authentication
        Basic Cookie Support      :done, 0, 15
        XBogus Parameter          :done, 15, 10
        Scan Code Login           :done, 25, 5
        ABogus Parameter          :done, 30, 5
    section Advanced Features
        Asynchronous Downloads    :done, 25, 10
        Custom File Templates     :done, 20, 15
        Proxy Support             :done, 25, 10
        Collection Downloads      :done, 30, 5
```

## 6. Version Release Changelog

### 6.1 F2 1.6.0 (Current)
- Added support for ABogus parameter generation
- Added detailed live stream information capabilities
- Added live stream chat message collection
- Added collection downloads
- Improved TikTok API interaction
- Enhanced error handling and logging
- Added multiple user configuration support

### 6.2 F2 0.0.1.6-pw2
- Integrated with pip for simpler installation and updates
- Added asynchronous download support
- Added auto-cookie feature from browser
- Improved configuration management
- Enhanced platform separation
- Added detailed API models and filter capabilities

### 6.3 F2 0.0.1.0
- Complete architectural redesign as a modular library
- Enhanced platform separation (Douyin and TikTok)
- Improved API authentication mechanisms
- Added configuration file support

### 6.4 v1.4.2.2 (Last Pre-F2 Release)
- Added support for XBogus parameter generation
- Improved cookie handling
- Enhanced error reporting
- Last version before the F2 transition

### 6.5 Earlier Versions
- v1.4.0: Redesigned no-watermark download, batch download support
- v1.3.0: Added live stream support, improved error handling
- v1.2.0: Added multi-user support, configuration file
- v1.0.0: Initial release with basic Douyin video download

Sources: [README.md:55-101](), [API/TikTokTool.txt:9-10](), [API/TikTokTool.txt:32-37]()

## 7. Transition from TikTokDownload to F2

The transition from the original TikTokDownload to the F2 library represented a significant evolution in the project's architecture and capabilities. This section details the key aspects of this transition.

```mermaid
flowchart LR
    subgraph "TikTokDownload (Legacy)"
        A["Monolithic Application"]
        B["Synchronous Operations"]
        C["Limited Platform Separation"]
        D["Static Configuration"]
    end
    
    subgraph "F2 Library (Current)"
        E["Modular Library"]
        F["Asynchronous Operations"]
        G["Clear Platform Separation"]
        H["Dynamic Configuration"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

### 7.1 Reasons for Transition

- Need for better code organization and maintainability
- Desire to support both Douyin and TikTok platforms cleanly
- Requirement for asynchronous operations to improve performance
- Need for a more flexible and extendable architecture

### 7.2 Key Improvements in F2

1. **Module-based Architecture**
   - Clear separation between Douyin and TikTok modules
   - Core functionality shared across platforms
   - Better component isolation

2. **Distribution Model**
   - Transition to pip-installable package
   - Cleaner dependency management
   - Easier updates for end users

3. **Configuration System**
   - More flexible configuration options
   - Support for multiple user profiles
   - Dynamic configuration changes

4. **Performance**
   - Asynchronous downloading capabilities
   - Better resource utilization
   - Reduced API request failures

Sources: [README.md:150-152](), [README.md:55-101]()

## 8. Future Development Roadmap

Based on the current state of the project and mentioned upcoming features, the following roadmap represents the anticipated future development of TikTokDownload:

```mermaid
graph LR
    subgraph "Current (F2 1.6.0)"
        A["ABogus Parameter Support"]
        B["Collection Downloads"]
        C["Live Stream Features"]
    end
    
    subgraph "Short-term Goals"
        D["Download Following Works"]
        E["Automated Tasks"]
        F["Extract Comments"]
    end
    
    subgraph "Medium-term Goals"
        G["Web UI Mode"]
        H["Content Filtering"]
        I["Local API Forwarding"]
    end
    
    subgraph "Long-term Goals"
        J["Cross-platform GUI"]
        K["Multi-user Parsing"]
        L["Advanced Analytics"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    G --> J
    H --> K
    I --> L
```

### 8.1 Short-term Goals
- Feature completion for downloading from following lists
- Adding automated task scheduling
- Implementing comment extraction
- Setting download thresholds based on likes/plays

### 8.2 Medium-term Goals
- Adding web UI interface
- Implementing advanced content filtering
- Adding local API forwarding for simplified deployment
- Enhanced file checking to prevent duplicate downloads

### 8.3 Long-term Goals
- Multi-user parsing and management
- Advanced analytics for downloaded content
- Cross-platform GUI application
- More advanced authentication methods

Sources: [README.md:180-183](), [README.md:72-77](), [README.md:139-141](), [README.md:158-160]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README-EN.md](README-EN.md)
- [README.md](README.md)

</details>



This page documents the licensing, usage restrictions, and legal disclaimers for the TikTokDownload (F2) repository. It explains the permissions granted by the license, copyright information, disclaimers, and legal considerations when using the software. For information about how to use the software, see the [Getting Started](#2) page.

## MIT License Overview

TikTokDownload is licensed under the MIT License, a permissive open-source license that provides considerable freedom to users while protecting the original author.

```mermaid
graph TD
    MITLicense["MIT License"] --> RightsGranted["Rights Granted"]
    MITLicense --> Conditions["Conditions"]
    MITLicense --> Limitations["Limitations"]
    
    RightsGranted --> Use["Use Software"]
    RightsGranted --> Modify["Modify Software"]
    RightsGranted --> Distribute["Distribute Software"]
    RightsGranted --> Sublicense["Sublicense Software"]
    RightsGranted --> Sell["Sell Copies"]
    
    Conditions --> IncludeLicense["Include License & Copyright Notice"]
    
    Limitations --> NoLiability["No Liability"]
    Limitations --> NoWarranty["No Warranty"]
```

Sources: [LICENSE:1-21](), [README.md:9]()

### License Terms

The MIT License grants users the following permissions and establishes specific conditions and limitations:

| Permission | Description |
|------------|-------------|
| Use | Use the software for any purpose |
| Modify | Change the software to suit your needs |
| Distribute | Share the software with others |
| Sublicense | Grant others the same permissions |
| Sell | Sell copies of the software |

| Condition | Description |
|-----------|-------------|
| License and Copyright Notice | Include the original license and copyright notice in any copy of the software |

| Limitation | Description |
|------------|-------------|
| No Warranty | The software is provided "as is" without warranty of any kind |
| No Liability | The authors are not liable for any damages arising from the use of the software |

Sources: [LICENSE:5-21]()

## Copyright Information

```mermaid
graph LR
    Copyright["Copyright"] --> OriginalAuthor["Original Author: JohnserfSeed"]
    Copyright --> Year["Year: 2021"]
```

Sources: [LICENSE:3](), [README.md:356](), [README-EN.md:311]()

The TikTokDownload project is copyrighted by JohnserfSeed since 2021. Per the MIT License requirements, this copyright notice must be included in all copies or substantial portions of the software.

## Repository License Structure

The following diagram illustrates how the license applies throughout the repository structure:

```mermaid
graph TD
    TikTokDownloadRepo["TikTokDownload Repository"] --> LicenseFile["LICENSE File"]
    TikTokDownloadRepo --> ReadmeFiles["README.md & README-EN.md"]
    TikTokDownloadRepo --> SourceCode["Source Code"]
    
    LicenseFile --> MITLicenseText["MIT License Text"]
    MITLicenseText --> CopyrightClause["Copyright (c) 2021 JohnserfSeed"]
    MITLicenseText --> PermissionsClause["Permission is hereby granted..."]
    MITLicenseText --> ConditionsClause["The above copyright notice..."]
    MITLicenseText --> DisclaimerClause["THE SOFTWARE IS PROVIDED 'AS IS'..."]
    
    ReadmeFiles --> LicenseBadge["MIT License Badge"]
    ReadmeFiles --> DisclaimerSection["Disclaimer Section"]
    ReadmeFiles --> LicenseSection["License Section"]
    
    SourceCode --> CodeFiles["All Code Files (MIT Licensed)"]
```

Sources: [LICENSE:1-21](), [README.md:9](), [README.md:353-358](), [README-EN.md:8](), [README-EN.md:309-313]()

## Disclaimer and Liability Limitations

The project includes explicit disclaimers regarding the use of the software and limitations of liability:

```mermaid
flowchart TD
    Disclaimer["Disclaimer"] --> NoDataCollection["No Personal Data Collection"]
    Disclaimer --> EducationalOnly["Educational Purpose Only"]
    Disclaimer --> NoWarranty["No Warranty"]
    Disclaimer --> NoLiability["No Liability"]
    
    NoDataCollection --> NoSale["No Sale of Personal Data"]
    NoDataCollection --> NoShare["No Sharing of Personal Data"]
    NoDataCollection --> NoEncrypt["No Encryption of Personal Data"]
    NoDataCollection --> NoUpload["No Upload of Personal Data"]
    NoDataCollection --> NoResearch["No Research on Personal Data"]
    
    EducationalOnly --> ResearchOnly["Learning & Research Only"]
    
    NoWarranty --> NoExpressWarranty["No Express Warranty"]
    NoWarranty --> NoImpliedWarranty["No Implied Warranty"]
    
    NoLiability --> NoResponsibilityLosses["No Responsibility for Losses"]
    NoLiability --> NoResponsibilityDamages["No Responsibility for Damages"]
```

Sources: [README.md:347-350](), [README-EN.md:304-306]()

The project explicitly states:

1. It does not sell, share, encrypt, upload, or research any personal information
2. The software is provided for learning and research purposes only
3. No express or implied warranties are provided
4. The author assumes no responsibility for any losses or damages caused by using the software

## Legal Usage Considerations

When using TikTokDownload, users should be aware of the following legal considerations:

```mermaid
flowchart TD
    LegalConsiderations["Legal Considerations"] --> PlatformTOS["Platform Terms of Service"]
    LegalConsiderations --> IntellectualProperty["Intellectual Property Rights"]
    LegalConsiderations --> DataProtectionLaws["Data Protection Laws"]
    
    PlatformTOS --> DouyinAPI["Douyin API Usage"]
    PlatformTOS --> TikTokAPI["TikTok API Usage"]
    
    IntellectualProperty --> CopyrightProtected["Copyright Protected Content"]
    IntellectualProperty --> CreatorsRights["Creator's Rights"]
    
    CopyrightProtected --> PermissionRequired["Permission Required"]
    CreatorsRights --> PermissionRequired
    
    PermissionRequired --> PersonalUseOnly["Personal Use Only"]
    PermissionRequired --> NoDistribution["No Distribution"]
    PermissionRequired --> NoCommercialUse["No Commercial Use"]
```

Sources: [README.md:347-350](), [README-EN.md:304-306]()

### Platform Terms of Service

Using TikTokDownload to download content from Douyin or TikTok may potentially violate the terms of service of these platforms. This could result in account termination or other actions by the platform providers.

### Intellectual Property Considerations

Content downloaded using TikTokDownload may be protected by copyright or other intellectual property rights. Users should ensure they have the right to download and use the content, or that their use falls under applicable exceptions such as fair use or personal use.

### Data Protection Laws

Users should comply with relevant data protection laws when downloading and storing content that may contain personal data.

## Code License Relationship

This diagram illustrates how the license and legal considerations relate to actual code components:

```mermaid
graph TD
    UserLegal["User Legal Considerations"] --> PlatformTOS["Platform Terms of Service"]
    UserLegal --> IntellectualProperty["Intellectual Property Rights"]
    UserLegal --> DataProtection["Data Protection Laws"]
    
    PlatformTOS --> APIUsage["API Interaction Components"]
    IntellectualProperty --> ContentDownload["Content Download Components"]
    DataProtection --> PersonalDataHandling["Personal Data Handling Components"]
    
    APIUsage --> DouyinModule["Douyin Module"]
    APIUsage --> TikTokModule["TikTok Module"]
    
    ContentDownload --> DownloadManager["Content Downloader"]
    ContentDownload --> MediaStorage["File System Storage"]
    
    PersonalDataHandling --> ConfigManager["Configuration Manager"]
    PersonalDataHandling --> AuthManager["Authentication Manager"]
```

Sources: [README.md:54-101](), [README-EN.md:48-105]()

## Third-Party Dependencies

TikTokDownload relies on various third-party open-source libraries, each with their own licenses:

```mermaid
graph TD
    TikTokDownloadDeps["TikTokDownload Dependencies"] --> CoreLibraries["Core Libraries"]
    
    CoreLibraries --> Httpx["httpx"]
    CoreLibraries --> Click["click"]
    CoreLibraries --> Aiofiles["aiofiles"]
    CoreLibraries --> Aiosqlite["aiosqlite"]
    CoreLibraries --> Rich["rich"]
    CoreLibraries --> Qrcode["qrcode"]
    CoreLibraries --> Pyyaml["pyyaml"]
    CoreLibraries --> JsonpathNg["jsonpath-ng"]
    CoreLibraries --> M3u8["m3u8"]
    CoreLibraries --> Pytest["pytest"]
```

Sources: [README.md:331-342](), [README-EN.md:292-301]()

All dependencies use permissive open-source licenses (MIT, BSD, Apache) that are compatible with the MIT License of TikTokDownload.

## Contributor Guidelines

Contributors to the TikTokDownload project are expected to adhere to the Contributor Code of Conduct, which aims to create a friendly environment for collaboration. The project welcomes various forms of contributions, including bug reports, improvement suggestions, and code or documentation contributions.

Sources: [README.md:361-369](), [README-EN.md:316-323]()

## License Badge and Verification

The project's MIT license is verified and displayed prominently in the repository:

| Badge | Meaning |
|-------|---------|
| [![License: MIT](https://img.shields.io/github/license/johnserf-seed/tiktokdownload?style=for-the-badge)](https://github.com/Johnserf-Seed/TikTokDownload/blob/main/LICENSE) | Confirms the project is licensed under MIT |

Sources: [README.md:9](), [README-EN.md:8]()

## Summary

TikTokDownload is licensed under the MIT License, allowing for free use, modification, and distribution while disclaiming warranty and liability. Users should be aware of potential legal considerations regarding platform terms of service, intellectual property rights, and data protection laws. The project is copyrighted by JohnserfSeed since 2021 and welcomes contributions under the same license terms.