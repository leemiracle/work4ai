<!-- source: DeepWiki mcp.deepwiki.com · repo ddean2009/MoneyPrinterPlus · page 3 Installation and Setup · fetched 2026-11-17 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [services/captioning/caption_helper.py](services/captioning/caption_helper.py)
- [services/captioning/captioning_service.py](services/captioning/captioning_service.py)

</details>



This document provides detailed instructions for installing and configuring the MoneyPrinterPlus system. It covers both automated and manual installation methods, environment configuration, and initial setup steps. For information about configuring specific services after installation, see [Configuration System](#4).

## Overview

MoneyPrinterPlus requires several components to function properly, including Python, FFmpeg, and various external service configurations. The installation process involves setting up these requirements, installing dependencies, and preparing the system to run.

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckReq["Check Requirements"]
    CheckReq --> InstallMethod["Choose Installation Method"]
    
    InstallMethod -->|"Automated"| AutoInstall["Run Setup Script"]
    InstallMethod -->|"Manual"| ManualInstall["Manual Installation"]
    
    AutoInstall --> Windows["Windows:\nsetup.bat"]
    AutoInstall --> MacLinux["Mac/Linux:\nbash setup.sh"]
    
    ManualInstall --> InstallDep["Install Dependencies\npip install -r requirements.txt"]
    
    Windows --> ConfigSystem["Configure System"]
    MacLinux --> ConfigSystem
    InstallDep --> ConfigSystem
    
    ConfigSystem --> ConfigResources["Configure Resource APIs"]
    ConfigSystem --> ConfigAudio["Configure Audio Services"]
    ConfigSystem --> ConfigLLM["Configure LLM Services"]
    
    ConfigResources --> RunApp["Run Application"]
    ConfigAudio --> RunApp
    ConfigLLM --> RunApp
    
    RunApp --> Windows2["Windows:\nstart.bat"]
    RunApp --> MacLinux2["Mac/Linux:\nbash start.sh"]
    RunApp --> Manual2["Manual:\nstreamlit run gui.py"]
    
    Windows2 --> End["Installation Complete"]
    MacLinux2 --> End
    Manual2 --> End
```

Sources: [README.md:242-252](), [README.md:255-283]()

## System Requirements

Before installing MoneyPrinterPlus, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Python      | Version 3.10 or 3.11 |
| FFmpeg      | Version 6.1.1+ |
| Windows     | VC Redistributable |
| Storage     | Minimum 2GB free space |
| Internet    | Required for resource fetching and API access |
| APIs        | Various service API keys (detailed below) |

### External Dependencies

The system requires these external binaries to be installed:

1. **Python 3.10/3.11**: Download from https://www.python.org/
2. **FFmpeg 6.1.1+**: Download from https://ffmpeg.org/ or a distribution package
3. **Windows Only**: Visual C++ Redistributable

Sources: [README.md:242-252]()

## Installation Methods

MoneyPrinterPlus provides both automated and manual installation options to accommodate different user preferences and system environments.

### Automated Installation

The automated installation method uses scripts to simplify the setup process by handling dependency installation and environment configuration.

#### Windows

1. Download and extract the MoneyPrinterPlus package
2. Install the Visual C++ Redistributable if not already installed
3. Double-click `setup.bat` to install dependencies
4. Double-click `start.bat` to launch the application

```mermaid
flowchart TD
    WindowsStart["Windows Installation"] --> Extract["Extract Package"]
    Extract --> InstallVC["Install VC++ Redistributable"]
    InstallVC --> RunSetup["Double-click setup.bat"]
    RunSetup --> RunStart["Double-click start.bat"]
    RunStart --> OpenBrowser["Open Browser\nat localhost URL"]
```

#### macOS/Linux

1. Download and extract the MoneyPrinterPlus package
2. Open a terminal in the extracted directory
3. Run the setup script: `bash setup.sh`
4. Run the start script: `bash start.sh`

```mermaid
flowchart TD
    LinuxStart["macOS/Linux Installation"] --> Extract["Extract Package"]
    Extract --> OpenTerminal["Open Terminal"]
    OpenTerminal --> RunSetup["Run: bash setup.sh"]
    RunSetup --> RunStart["Run: bash start.sh"]
    RunStart --> OpenBrowser["Open Browser\nat localhost URL"]
```

Sources: [README.md:271-283](), [README.md:292-303]()

### Manual Installation

For users who prefer more control over the installation process or need to troubleshoot specific issues, manual installation is available.

1. Ensure Python 3.10/3.11 is installed and added to PATH
2. Ensure FFmpeg 6.1.1+ is installed and added to PATH
3. Clone or download the MoneyPrinterPlus repository
4. Open a terminal or command prompt in the project directory
5. Install required dependencies:
   ```
   pip install -r requirements.txt
   ```
6. Run the application:
   ```
   streamlit run gui.py
   ```

Sources: [README.md:255-269](), [README.md:287-290]()

## System Components and Dependencies

The following diagram shows the core components of MoneyPrinterPlus and their dependencies. This helps visualize what services need to be configured during setup.

```mermaid
flowchart TD
    StreamlitApp["gui.py: Streamlit App"] --> Config["config.yml"]
    
    StreamlitApp --> AIVideoPage["pages/01_auto_video.py"]
    StreamlitApp --> MixVideoPage["pages/02_mix_video.py"]
    StreamlitApp --> MergeVideoPage["pages/02_merge_video.py"]
    StreamlitApp --> PublishPage["pages/03_auto_publish.py"]
    
    AIVideoPage --> LLMService["LLM Services"]
    AIVideoPage --> ResourceService["Resource Services"]
    AIVideoPage --> TTS["Text-to-Speech Services"]
    AIVideoPage --> VideoService["Video Processing"]
    
    MixVideoPage --> VideoMixService["Video Mix Service"]
    MixVideoPage --> TTS
    
    MergeVideoPage --> VideoMergeService["Video Merge Service"]
    
    PublishPage --> PublisherService["Publisher Service"]
    
    LLMService --> Config
    ResourceService --> Config
    TTS --> Config
    PublisherService --> Config
    
    %% External dependencies
    LLMService -->|"requires"| ExternalLLM["External LLM APIs or Local Models"]
    ResourceService -->|"requires"| ExternalResources["Resource APIs (Pexels, Pixabay)"]
    TTS -->|"requires"| ExternalTTS["TTS Services (Azure, Ali, Tencent)"]
    VideoService -->|"requires"| FFmpeg["FFmpeg"]
    PublisherService -->|"requires"| WebBrowser["Web Browser"]
```

Sources: [README.md:316-379]()

## Configuration Setup

After installation, you need to configure various components of the system to work with external services.

### Resource APIs

MoneyPrinterPlus uses video and image resources from external providers. Configure these in the Basic Configuration section.

Currently supported resource providers:
- **Pexels**: Requires an API key from [www.pexels.com](https://www.pexels.com/)
- **Pixabay**: Requires an API key from [pixabay.com](https://pixabay.com/)

Sources: [README.md:320-331]()

### Audio Services

Text-to-speech and speech recognition features require configuration of cloud services.

Supported providers:
1. **Azure Cognitive Services**:
   - Register for a key at https://speech.microsoft.com/portal
   - New users receive 1 year free service

2. **Aliyun (Alibaba Cloud)**:
   - Activate service at https://nls-portal.console.aliyun.com/overview
   - Enable both speech synthesis and file recognition (rapid version)

3. **Tencent Cloud**:
   - Activate service at https://console.cloud.tencent.com/asr
   - Enable both speech recognition and speech synthesis

Local audio services:
- FasterWhisper
- SenseVoice
- ChatTTS
- GPT-SoVITS

Sources: [README.md:333-356](), [services/captioning/captioning_service.py:24-107]()

### LLM Configuration

The system supports multiple large language models for content generation. Configure these in the LLM section.

Supported providers:
- **Moonshot**: https://platform.moonshot.cn/
- **OpenAI**: https://platform.openai.com/
- **Azure OpenAI**: https://azure.microsoft.com/products/ai-services/openai-service
- **Baidu Qianfan**: https://cloud.baidu.com/doc/WENXINWORKSHOP/s/yloieb01t
- **Baichuan**: https://platform.baichuan-ai.com/
- **Tongyi Qwen**: https://help.aliyun.com/document_detail/611472.html
- **DeepSeek**: https://www.deepseek.com/
- **Local Ollama**: For local model deployment

Sources: [README.md:361-380]()

## First Run

After completing the installation and configuration process, you can start the application:

### Windows

Double-click `start.bat` to launch the application.

### macOS/Linux

Run the following command in the terminal:
```bash
bash start.sh
```

### Manual Start

Run the following command in the terminal:
```bash
streamlit run gui.py
```

The application will open in your default web browser at a local address (typically http://localhost:8501).

You should see the basic configuration interface first, where you'll need to configure your API keys and service settings.

```mermaid
flowchart LR
    Start[("Launch App")] --> FirstConfig["First-Time Configuration"]
    
    FirstConfig --> ConfigResource["Configure Resource APIs"]
    ConfigResource --> ConfigAudio["Configure Audio Services"]
    ConfigAudio --> ConfigLLM["Configure LLM Services"]
    
    ConfigLLM --> SaveConfig["Save Configuration"]
    SaveConfig --> Ready["System Ready"]
    
    Ready --> AIVideo["Use AI Video Generator"]
    Ready --> VideoMix["Use Video Mixer"]
    Ready --> VideoMerge["Use Video Merger"]  
    Ready --> VideoPublish["Use Video Publisher"]
```

Sources: [README.md:306-315]()

## Directory Structure

Understanding the key directories in the MoneyPrinterPlus system helps with using and maintaining your installation:

| Directory      | Purpose                                      |
|----------------|----------------------------------------------|
| `/config`      | Contains configuration files                 |
| `/fonts`       | Font files for subtitles                     |
| `/bgmusic`     | Background music files                       |
| `/temp`        | Temporary files created during processing    |
| `/final`       | Final output videos                          |
| `/services`    | Core service implementation code             |
| `/pages`       | UI pages for different functions             |
| `/tools`       | Utility functions and helper tools           |

Sources: [README.md:584-586](), [.gitignore:1-24]()

## Browser Integration for Video Publishing

To use the video publishing features, you'll need to configure browser integration:

### Chrome Setup

1. Download and install Chrome browser
2. Download ChromeDriver matching your Chrome version from the [official site](https://googlechromelabs.github.io/chrome-for-testing/)
3. Start Chrome in debug mode:
   - **Windows**: Add `--remote-debugging-port=9222` to your Chrome shortcut target
   - **macOS**: Run `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --remote-debugging-port=9222`

### Firefox Setup

1. Download and install Firefox browser
2. Download geckodriver matching your Firefox version from [GitHub](https://github.com/mozilla/geckodriver/releases)
3. Start Firefox in debug mode:
   - Add `-marionette -start-debugger-server 2828` to the Firefox launch command

Sources: [README.md:603-673]()

## Troubleshooting Common Installation Issues

### FFmpeg Not Found

Make sure FFmpeg is installed and added to your system PATH.

**Windows Fix:** 
1. Download FFmpeg from the official website
2. Extract to a directory (e.g., C:\ffmpeg)
3. Add to PATH: System Properties → Environment Variables → Path → Edit → Add C:\ffmpeg\bin

**Linux/macOS Fix:**
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS with Homebrew
brew install ffmpeg
```

### Python Dependencies Installation Errors

If you encounter errors during pip installation:

1. Ensure you're using Python 3.10 or 3.11
2. Try installing dependencies one by one:
   ```bash
   pip install streamlit==1.34.0
   pip install langchain==0.1.20
   # Continue with other packages
   ```
3. For Windows: Ensure Visual C++ Redistributable is installed

### Configuration File Issues

If you experience configuration errors:
1. Check if `config.yml` exists in the config directory
2. If not, run the application to create default configuration
3. Verify file permissions allow read/write access

Sources: [README.md:779-784]()

## Next Steps

Once you've completed the installation and setup process, you're ready to use the MoneyPrinterPlus system. For information on how to configure and customize the system, see [Configuration System](#4). To learn about using the Streamlit-based user interface, see [User Interface](#5).

For specific functionality, refer to these sections:
- [AI Video Generation](#6.1)
- [Video Mixing](#6.2)
- [Video Merging](#6.3)
- [Automatic Video Publishing](#6.4)

---

