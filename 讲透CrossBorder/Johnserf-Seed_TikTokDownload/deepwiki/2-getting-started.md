<!-- source: DeepWiki mcp.deepwiki.com · repo Johnserf-Seed/TikTokDownload · page 2 Getting Started · fetched 2026-11-17 -->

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

