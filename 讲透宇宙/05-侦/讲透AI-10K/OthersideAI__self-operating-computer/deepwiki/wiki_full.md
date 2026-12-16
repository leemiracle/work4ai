# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [readme/key.png](readme/key.png)
- [requirements.txt](requirements.txt)

</details>



The Self-Operating Computer Framework is a system designed to enable multimodal AI models to autonomously operate a computer through visual perception and control of input devices. By using the same inputs (screen view) and outputs (mouse and keyboard actions) as a human operator, the framework allows AI models to perform arbitrary tasks on a computer based on natural language objectives.

For specific topics related to installation, see [Installation and Setup](#1.1), and for usage instructions, refer to [Basic Usage](#1.3).

## Purpose and Capabilities

The Self-Operating Computer Framework serves as a bridge between multimodal AI models and computer operating systems. It enables models to:

1. View the computer screen through screenshot capture
2. Interpret on-screen elements and content
3. Make decisions about required actions 
4. Execute mouse and keyboard operations to achieve objectives

This framework was one of the first examples of using a multimodal model to view the screen and operate a computer when released in November 2023.

Sources: [README.md:4-9]()

## Key Features

- **Multimodal Model Support**: Compatible with various multimodal models including GPT-4o, O1, Gemini Pro Vision, Claude 3, Qwen-VL, and LLaVa
- **Cross-Platform Compatibility**: Works on macOS, Windows, and Linux (with X server)
- **Visual Enhancement Technologies**: Integrates OCR (Optical Character Recognition) and YOLO-based Set-of-Mark (SoM) prompting
- **Voice Mode**: Supports voice input for specifying objectives
- **Modular Architecture**: Clear separation of concerns for easy extension and modification

Sources: [README.md:21-24](), [README.md:182-183]()

## High-Level Architecture

The Self-Operating Computer Framework follows a modular architecture with clear separation between user interaction, AI model integration, and computer control components.

```mermaid
graph TD
    User["User"] -->|"provides objective"| CLI["operate CLI\n(main.py)"]
    CLI -->|"invokes"| MainFunction["main function\n(operate.py)"]
    MainFunction -->|"configures"| Config["Config\n(config.py)"]
    Config -->|"manages"| APIKeys["API Keys"]
    MainFunction -->|"loads"| SystemPrompts["System Prompts\n(models/prompts.py)"]
    
    subgraph "Main Execution Loop"
        MainFunction -->|"captures"| Screenshot["Screenshot\n(utils/screenshot.py)"]
        Screenshot -->|"sent to"| GetNextAction["get_next_action\n(operate.py)"]
        GetNextAction -->|"selects"| ModelAPI["Model API\n(models/apis.py)"]
        ModelAPI -->|"returns"| Operation["Next Operation"]
        Operation -->|"executed by"| OperatingSystem["OperatingSystem\n(utils/operating_system.py)"]
        OperatingSystem -->|"updates"| Screenshot
    end
    
    OperatingSystem -->|"controls"| ComputerIO["Mouse & Keyboard"]
```

Sources: [operate/main.py](), [operate/operate.py](), [operate/config.py](), [operate/models/prompts.py](), [operate/utils/screenshot.py](), [operate/models/apis.py](), [operate/utils/operating_system.py]()

## Core Components and Data Flow

The Self-Operating Computer Framework consists of the following core components, which work together to process user objectives and control the computer:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "operate CLI (main.py)"
    participant Main as "main function (operate.py)"
    participant Config as "Config (config.py)"
    participant Screenshot as "Screenshot (utils/screenshot.py)"
    participant GetNextAction as "get_next_action (operate.py)"
    participant ModelAPI as "Model API (models/apis.py)"
    participant OS as "OperatingSystem (utils/operating_system.py)"
    
    User->>CLI: Provide objective
    CLI->>Main: Call main()
    Main->>Config: Validate API keys
    
    loop Until objective completed
        Main->>Screenshot: Capture screenshot
        Main->>GetNextAction: Send screenshot + prompt
        GetNextAction->>ModelAPI: Select appropriate model
        ModelAPI->>GetNextAction: Return next operation
        GetNextAction->>Main: Return operation
        Main->>OS: Execute operation (click/type/press)
        OS->>Main: Operation result
        
        alt Operation is "done"
            Main->>CLI: Complete objective
        end
    end
    
    Main->>User: Task complete
```

Sources: [operate/main.py](), [operate/operate.py](), [operate/utils/screenshot.py](), [operate/models/apis.py](), [operate/utils/operating_system.py]()

## Supported Models

The framework integrates with multiple multimodal AI models through dedicated handler functions in the `models/apis.py` file:

| Model | Handler Function | OCR Integration | YOLO Integration |
|-------|-----------------|----------------|-----------------|
| GPT-4o | `call_gpt_4o` | No | No |
| GPT-4o with OCR | `call_gpt_4o_with_ocr` | Yes | No |
| GPT-4o with SoM | `call_gpt_4o_labeled` | No | Yes |
| O1 with OCR | `call_o1_with_ocr` | Yes | No |
| Gemini Pro Vision | `call_gemini_pro_vision` | No | No |
| Claude 3 | `call_claude_3_with_ocr` | Yes | No |
| Qwen-VL | `call_qwen_vl_with_ocr` | Yes | No |
| LLaVa (via Ollama) | `call_ollama_llava` | No | No |

For more detailed information about each model and their specific capabilities, see [Supported Models](#1.2).

Sources: [operate/models/apis.py](), [README.md:56-107]()

## Visual Enhancement Technologies

The framework incorporates two primary technologies to enhance visual understanding:

1. **OCR (Optical Character Recognition)**: Provides models with a hash map of clickable elements by text and coordinates, allowing the model to specify clicks by referencing text elements.

2. **YOLO and Set-of-Mark (SoM) Prompting**: Uses trained object detection to identify UI elements like buttons and provides models with labeled reference points for improved visual grounding.

```mermaid
graph TD
    Screenshot["Screenshot\n(utils/screenshot.py)"] --> OCRProcessing["OCR Processing\n(utils/ocr.py)"]
    Screenshot --> YOLOProcessing["YOLO Processing\n(utils/label.py)"]
    
    OCRProcessing -->|"creates"| TextElementMap["Text Element Map\n{text: coordinates}"]
    YOLOProcessing -->|"creates"| LabeledScreenshot["Labeled Screenshot\nwith Reference Points"]
    
    TextElementMap -->|"used by"| ModelWithOCR["Model APIs with OCR\n(models/apis.py)"]
    LabeledScreenshot -->|"used by"| ModelWithSOM["Model APIs with SoM\n(models/apis.py)"]
    
    ModelWithOCR -->|"returns"| TextBasedClick["Text-Based Click\n(e.g., 'click: Save Button')"]
    ModelWithSOM -->|"returns"| CoordinateClick["Coordinate Click\n(e.g., 'click: 450,280')"]
    
    TextBasedClick --> OperatingSystem["OperatingSystem\n(utils/operating_system.py)"]
    CoordinateClick --> OperatingSystem
```

Sources: [operate/utils/ocr.py](), [operate/utils/label.py](), [operate/models/apis.py](), [README.md:139-157]()

## Core Execution Flow

The basic workflow of the Self-Operating Computer Framework follows this pattern:

```mermaid
flowchart TD
    Start["User starts 'operate'"] --> InputObjective["User inputs objective"]
    InputObjective --> MainFunction["main function\n(operate.py)"]
    MainFunction --> LoadPrompt["Load system prompt\n(models/prompts.py)"]
    
    subgraph "Main Loop"
        LoadPrompt --> CaptureScreenshot["Capture screenshot\n(utils/screenshot.py)"]
        CaptureScreenshot --> GetAction["get_next_action\n(operate.py)"]
        GetAction --> DetermineOperation["Determine operation\n(click/write/press/done)"]
        DetermineOperation --> ExecuteOperation["Execute operation\n(utils/operating_system.py)"]
        ExecuteOperation --> CheckDone{"Operation = 'done'?"}
        CheckDone -->|"No"| CaptureScreenshot
        CheckDone -->|"Yes"| ExitLoop["Exit loop"]
    end
    
    ExitLoop --> Complete["Task complete"]
```

Sources: [operate/operate.py](), [operate/models/prompts.py](), [operate/utils/screenshot.py](), [operate/utils/operating_system.py]()

## Module Organization

The codebase is organized into the following key modules:

- **main.py**: Entry point for the CLI command, handles user input
- **operate.py**: Core execution logic, including the main loop and operation handling
- **config.py**: Manages API keys and configuration settings
- **models/apis.py**: Contains all model-specific API calls and integration
- **models/prompts.py**: Stores system prompts for guiding AI models
- **utils/operating_system.py**: Handles mouse and keyboard interactions
- **utils/screenshot.py**: Manages screenshot capture and processing
- **utils/ocr.py**: Implements OCR functionality
- **utils/label.py**: Implements YOLO-based object detection and labeling

For more detailed information about the system architecture, see [System Architecture](#2).

Sources: [operate/main.py](), [operate/operate.py](), [operate/config.py](), [operate/models/apis.py](), [operate/models/prompts.py](), [operate/utils/operating_system.py](), [operate/utils/screenshot.py](), [operate/utils/ocr.py](), [operate/utils/label.py]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [operate/__init__.py](operate/__init__.py)
- [readme/key.png](readme/key.png)
- [requirements-audio.txt](requirements-audio.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up the Self-Operating Computer framework on your system. It covers the basic installation process, API key configuration, required system permissions, and additional setup options for specific features.

For information about using the system after installation, see [Basic Usage](#1.3). For details about the supported AI models, see [Supported Models](#1.2).

## System Requirements

The Self-Operating Computer framework is compatible with:
- macOS
- Windows 
- Linux (with X server installed)

### Prerequisites

- Python 3.7 or later
- pip (Python package installer)
- Administrative privileges (for granting system permissions)
- Internet connection (for downloading packages and API calls)

Sources: [README.md:181-183]()

## Basic Installation

The Self-Operating Computer framework can be installed using pip, the Python package manager.

### Standard Installation

```bash
pip install self-operating-computer
```

This command installs the package along with all required dependencies listed in the requirements.txt file.

Sources: [README.md:32-35](), [setup.py:11-28](), [requirements.txt:1-55]()

## Running the Self-Operating Computer

After installation, you can run the Self-Operating Computer using the `operate` command in your terminal:

```bash
operate
```

This command invokes the main_entry function from the operate.main module, which serves as the entry point for the application.

Sources: [README.md:36-39](), [setup.py:16-20]()

## Installation Flow

```mermaid
flowchart TD
    subgraph "Installation Process"
        pip["pip install self-operating-computer"] --> run["Run 'operate' command"]
        run --> apiKey["Configure API keys"]
        apiKey --> permissions["Grant system permissions"]
        permissions --> ready["Ready to use"]
    end
    
    subgraph "Package Components"
        setup["setup.py"] --> entry["Entry point: operate.main:main_entry"]
        reqs["requirements.txt"] --> deps["Dependencies"]
        entry --> console["Console script: operate"]
    end
    
    pip --> setup
    pip --> reqs
```

Sources: [README.md:32-39](), [setup.py:11-28]()

## API Key Configuration

The Self-Operating Computer framework requires API keys for the AI models it uses. When you first run the `operate` command, you'll be prompted to enter the appropriate API key based on the model you're using.

### OpenAI API Key (Default)

The default model is GPT-4o, which requires an OpenAI API key:

1. If you don't have an API key, you can obtain one from [OpenAI's platform](https://platform.openai.com/account/api-keys)
2. When prompted, enter your OpenAI API key
3. The key will be stored in a `.env` file in your current directory

To update your API key later, you can edit the `.env` file directly:

```bash
vim .env
```

**Note**: To use the GPT-4o model, your OpenAI account needs to have spent at least $5 in API credits. Pre-paying for these credits will unlock access if you haven't already spent the minimum.

Sources: [README.md:40-44](), [README.md:184-186]()

### API Keys for Other Models

Depending on the model you choose to use, you'll need to configure different API keys:

| Model | Command | API Key Source |
|-------|---------|----------------|
| OpenAI (default) | `operate` | https://platform.openai.com/account/api-keys |
| Google Gemini | `operate -m gemini-pro-vision` | https://makersuite.google.com/app/apikey |
| Anthropic Claude | `operate -m claude-3` | https://console.anthropic.com/dashboard |
| Qwen | `operate -m qwen-vl` | https://bailian.console.aliyun.com/ |
| Ollama (LLaVA) | `operate -m llava` | No API key required (local model) |

Sources: [README.md:64-109]()

## System Integration Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        cli["operate CLI Command"]
        cli --> mainEntry["main_entry() in operate.main"]
        mainEntry --> mainFunc["main() in operate.operate"]
    end
    
    subgraph "Configuration Management"
        mainFunc --> config["Config Class"]
        config --> apiKeys["API Keys Storage"]
        apiKeys --> env[".env File"]
    end
    
    subgraph "Model Integration"
        mainFunc --> modelSelector["Model Selector"]
        modelSelector --> openai["OpenAI (GPT-4o, o1)"]
        modelSelector --> google["Google (Gemini)"]
        modelSelector --> anthropic["Anthropic (Claude)"]
        modelSelector --> qwen["Qwen-VL"]
        modelSelector --> ollama["Local Ollama (LLaVA)"]
    end
    
    subgraph "System Permissions"
        mainFunc --> perms["System Permissions"]
        perms --> screen["Screen Recording"]
        perms --> access["Accessibility"]
    end
```

Sources: [README.md:40-44](), [README.md:54-109]()

## Required System Permissions

The Self-Operating Computer needs specific system permissions to function properly, as it interacts with your screen and controls the mouse and keyboard.

### macOS Permissions

When you first run the application, macOS will prompt you to grant the Terminal app the following permissions:

1. **Screen Recording**: Allows the application to capture screenshots of your screen
2. **Accessibility**: Allows the application to control the mouse and keyboard

To grant these permissions:
1. When prompted, click "Open System Preferences"
2. Navigate to "Security & Privacy" > "Privacy" tab
3. Enable the checkboxes for Terminal under both "Screen Recording" and "Accessibility" sections
4. Restart the Terminal application for the changes to take effect

### Windows Permissions

On Windows, you may need to run the terminal as Administrator to grant the necessary permissions for screen capture and input control.

### Linux Permissions

On Linux, ensure you have the appropriate X server permissions configured to allow screen capture and input control.

Sources: [README.md:46-51]()

## Additional Setup Options

### Voice Mode Setup

Voice mode allows you to provide objectives to the Self-Operating Computer using spoken commands. To set up voice mode:

1. Clone the repository:
   ```bash
   git clone https://github.com/OthersideAI/self-operating-computer.git
   ```

2. Navigate to the project directory:
   ```bash
   cd self-operating-computer
   ```

3. Install additional audio dependencies:
   ```bash
   pip install -r requirements-audio.txt
   ```

4. Install system-specific audio requirements:

   **For macOS:**
   ```bash
   brew install portaudio
   ```

   **For Linux:**
   ```bash
   sudo apt install portaudio19-dev python3-pyaudio
   ```

5. Run the application with voice mode enabled:
   ```bash
   operate --voice
   ```

Sources: [README.md:112-137](), [requirements-audio.txt:1]()

### Local Model Setup (Ollama/LLaVA)

To use the Self-Operating Computer with local models via Ollama:

1. Install Ollama from [ollama.ai/download](https://ollama.ai/download)
2. Pull the LLaVA model:
   ```bash
   ollama pull llava
   ```
3. Start the Ollama server:
   ```bash
   ollama serve
   ```
4. Run the Self-Operating Computer with the LLaVA model:
   ```bash
   operate -m llava
   ```

**Note**: Ollama currently supports macOS and Linux fully, with Windows in Preview. The LLaVA model requires approximately 5GB of storage space.

Sources: [README.md:86-109]()

## Verification and Troubleshooting

### Verifying Installation

To verify that the Self-Operating Computer was installed correctly:

1. Run the `operate` command in your terminal
2. If the command is recognized and the application starts, the installation was successful
3. You should be prompted to enter your API key (if not already configured)
4. The application should request the necessary system permissions

### Common Issues

1. **API Key Issues**: If you encounter errors related to API keys, ensure you've entered the correct key for the model you're using and check that your account has the necessary permissions or credits.

2. **Permission Errors**: If the application can't capture screenshots or control input devices, verify that you've granted the necessary system permissions.

3. **Dependency Issues**: If you encounter missing dependency errors, try reinstalling the package with:
   ```bash
   pip install --upgrade self-operating-computer
   ```

4. **Model-Specific Issues**: Different models may have specific requirements or limitations. Consult the [Supported Models](#1.2) page for details about each model.

Sources: [README.md:32-51]()

## Package Structure

```mermaid
graph TD
    subgraph "Package Structure"
        root["self-operating-computer Package"]
        root --> operate["operate/ Module"]
        operate --> main["main.py - Entry Point"]
        operate --> operatePy["operate.py - Core Functionality"]
        operate --> config["config.py - Configuration Management"]
        operate --> models["models/ - Model Integrations"]
        operate --> utils["utils/ - Utility Functions"]
        
        models --> apis["apis.py - Model API Interfaces"]
        models --> prompts["prompts.py - System Prompts"]
        models --> weights["weights/ - Model Weights"]
        
        utils --> screenshot["screenshot.py - Screenshot Utilities"]
        utils --> ocr["ocr.py - Optical Character Recognition"]
        utils --> osModule["operating_system.py - OS Interaction"]
    end
    
    subgraph "Entry Points"
        pip["pip install self-operating-computer"] --> setupPy["setup.py"]
        setupPy --> consoleScript["Console Script: operate"]
        consoleScript --> main
    end
```

Sources: [setup.py:11-28](), [operate/__init__.py:1]()

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)
- [operate/config.py](operate/config.py)
- [operate/models/apis.py](operate/models/apis.py)
- [readme/key.png](readme/key.png)

</details>



This document provides an overview of all AI models currently integrated with the Self-Operating Computer framework. It covers the specific capabilities, integration methods, and enhancement technologies for each model, as well as instructions for using them.

For information about how to install and set up the framework, see [Installation and Setup](#1.1). For details on how to use these models, see [Basic Usage](#1.3).

## Model Integration Architecture

The Self-Operating Computer framework is designed with a flexible architecture that enables support for multiple multimodal models. Each model is integrated through a specialized handler function that processes screenshots and returns the next operation to be performed.

```mermaid
graph TD
    GetNextAction["get_next_action()"] -->|model parameter| ModelSelection{"Model Selection"}
    
    ModelSelection -->|"gpt-4-with-ocr"| GPT4OCR["call_gpt_4o_with_ocr()"]
    ModelSelection -->|"o1-with-ocr"| O1OCR["call_o1_with_ocr()"]
    ModelSelection -->|"gpt-4-with-som"| GPT4SOM["call_gpt_4o_labeled()"]
    ModelSelection -->|"gemini-pro-vision"| Gemini["call_gemini_pro_vision()"]
    ModelSelection -->|"claude-3"| Claude["call_claude_3_with_ocr()"]
    ModelSelection -->|"qwen-vl"| Qwen["call_qwen_vl_with_ocr()"]
    ModelSelection -->|"llava"| Llava["call_ollama_llava()"]
    
    GPT4OCR & O1OCR & GPT4SOM -->|initialize| OpenAIClient["OpenAI Client"]
    Gemini -->|initialize| GoogleClient["Google AI Client"]
    Claude -->|initialize| AnthropicClient["Anthropic Client"]
    Qwen -->|initialize| QwenClient["Qwen Client"]
    Llava -->|initialize| OllamaClient["Ollama Client"]
    
    OpenAIClient & GoogleClient & AnthropicClient & QwenClient & OllamaClient -->|managed by| Config["Config Singleton"]
    
    OCREnhance["OCR Enhancement"] -.->|enhances| GPT4OCR & O1OCR & Claude & Qwen
    SOMEnhance["Set-of-Mark Enhancement"] -.->|enhances| GPT4SOM
```

Sources: [operate/models/apis.py:34-62](). [operate/config.py:12-187]().

## OpenAI Models

OpenAI provides several powerful multimodal models that serve as the foundation for the Self-Operating Computer framework.

### GPT-4o

GPT-4o is the default model for the framework and is accessed through the `call_gpt_4o()` function.

**Key Features:**
- Multimodal capabilities for visual understanding
- No additional enhancements required
- Provides direct screen interpretation and action generation

**Usage:**
```
operate
```
or
```
operate -m gpt-4
```

Sources: [operate/models/apis.py:65-139](). [README.md:57-62]().

### GPT-4o with OCR

This integration enhances GPT-4o with Optical Character Recognition (OCR) capabilities, enabling more precise text detection and clicking through the `call_gpt_4o_with_ocr()` function.

**Key Features:**
- Creates a hash map of clickable elements by coordinates
- Allows GPT-4o to click elements by text
- Converts text selection to precise coordinates

**Usage:**
```
operate -m gpt-4-with-ocr
```

Sources: [operate/models/apis.py:311-421](). [README.md:139-145]().

### o1 with OCR

OpenAI's o1 model is integrated with OCR capabilities through the `call_o1_with_ocr()` function.

**Key Features:**
- Utilizes OpenAI's latest o1 model
- Enhanced with OCR for better text recognition and clicking
- Similar implementation to GPT-4o with OCR

**Usage:**
```
operate -m o1-with-ocr
```

Sources: [operate/models/apis.py:424-534](). [README.md:57-62]().

### GPT-4o with Set-of-Mark (SoM) Prompting

This integration adds Set-of-Mark (SoM) Prompting to GPT-4o through the `call_gpt_4o_labeled()` function, which enhances visual grounding capabilities.

**Key Features:**
- Uses YOLOv8 model trained for button detection
- Labels interface elements with markers
- Improves precision for identifying clickable elements

**Usage:**
```
operate -m gpt-4-with-som
```

Sources: [operate/models/apis.py:537-678](). [README.md:146-157]().

## Google Models

### Gemini Pro Vision

Google's Gemini Pro Vision is integrated through the `call_gemini_pro_vision()` function.

**Key Features:**
- Google's multimodal model for visual understanding
- Direct screen interpretation without OCR enhancement
- Falls back to GPT-4o if processing fails

**Usage:**
```
operate -m gemini-pro-vision
```

**Note:** Requires Google AI Studio API key, which can be obtained from [Google AI Studio](https://makersuite.google.com/app/apikey).

Sources: [operate/models/apis.py:259-308](). [README.md:64-70]().

## Anthropic Models

### Claude 3 with OCR

Anthropic's Claude 3 model is integrated with OCR capabilities through the `call_claude_3_with_ocr()` function.

**Key Features:**
- Uses Claude 3 Opus for visual understanding
- Enhanced with OCR for text recognition
- Includes image resizing to comply with Claude's size limitations
- Falls back to GPT-4o if processing fails

**Usage:**
```
operate -m claude-3
```

**Note:** Requires Anthropic API key from the [Claude dashboard](https://console.anthropic.com/dashboard).

Sources: [operate/models/apis.py:759-951](). [README.md:72-77]().

## Alibaba Models

### Qwen-VL with OCR

Alibaba's Qwen-VL model is integrated with OCR capabilities through the `call_qwen_vl_with_ocr()` function.

**Key Features:**
- Uses Qwen2.5-VL-72B-Instruct model
- Enhanced with OCR for text recognition
- Includes screenshot compression for better processing
- Falls back to GPT-4o if processing fails

**Usage:**
```
operate -m qwen-vl
```

**Note:** Requires Qwen API key from the [Qwen dashboard](https://bailian.console.aliyun.com/).

Sources: [operate/models/apis.py:142-257](). [README.md:79-84]().

## Local Models

### LLaVa via Ollama

LLaVa is a local multimodal model that can be run through Ollama and is integrated via the `call_ollama_llava()` function.

**Key Features:**
- Fully local operation through Ollama
- No API key required
- Limited accuracy compared to cloud models
- Intended as a base for local model development

**Prerequisites:**
1. Install Ollama from [https://ollama.ai/download](https://ollama.ai/download)
2. Pull the LLaVa model: `ollama pull llava`
3. Start the Ollama server: `ollama serve`

**Usage:**
```
operate -m llava
```

**Note:** Currently supports macOS and Linux, with Windows in preview. Error rates are higher with this model compared to cloud-based alternatives.

Sources: [operate/models/apis.py:681-756](). [README.md:86-109]().

## Model Enhancement Technologies

The Self-Operating Computer framework employs several enhancement technologies to improve model performance and accuracy.

```mermaid
graph TD
    subgraph "Model Enhancement Flow"
        Screenshot["Screenshot Capture"] -->|raw image| EnhancementSelection{"Enhancement Type"}
        
        EnhancementSelection -->|OCR| OCRProcess["EasyOCR Processing"]
        EnhancementSelection -->|SoM| YOLOProcess["YOLO Object Detection"]
        
        OCRProcess -->|process text| TextMap["Text Coordinate Mapping"]
        YOLOProcess -->|detect buttons| LabelMap["UI Element Labeling"]
        
        TextMap -->|enhance| OCRModels["OCR-Enhanced Models"]
        LabelMap -->|enhance| SOMModels["SoM-Enhanced Models"]
        
        OCRModels -->|click by text| TextClick["Text-Based Clicking"]
        SOMModels -->|click by label| LabelClick["Label-Based Clicking"]
    end
```

### Optical Character Recognition (OCR)

OCR enhancement is applied to several models (GPT-4o, o1, Claude 3, Qwen-VL) to improve text recognition and enable precise clicking on text elements.

**Implementation:**
- Uses EasyOCR library to detect text in screenshots
- Creates a map of text elements with their screen coordinates
- Allows models to click on text references rather than describing coordinates

Sources: [operate/models/apis.py:311-421](). [operate/utils/ocr.py]().

### Set-of-Mark (SoM) Prompting

Set-of-Mark prompting enhances visual grounding by labeling interface elements with markers for the model to reference.

**Implementation:**
- Uses YOLOv8 model trained for button detection
- Labels UI elements in screenshots with numeric markers
- Allows models to reference elements by their markers rather than describing their position

Sources: [operate/models/apis.py:537-678](). [operate/utils/label.py]().

## Model Comparison and Selection

The following table compares the key features and requirements of each supported model:

| Model | Provider | OCR Enhanced | SoM Enhanced | API Key Required | Local/Cloud | Default |
|-------|----------|--------------|--------------|------------------|-------------|---------|
| GPT-4o with OCR | OpenAI | ✓ | ✗ | OpenAI | Cloud | ✓ |
| o1 with OCR | OpenAI | ✓ | ✗ | OpenAI | Cloud | ✗ |
| GPT-4o with SoM | OpenAI | ✗ | ✓ | OpenAI | Cloud | ✗ |
| Gemini Pro Vision | Google | ✗ | ✗ | Google AI | Cloud | ✗ |
| Claude 3 with OCR | Anthropic | ✓ | ✗ | Anthropic | Cloud | ✗ |
| Qwen-VL with OCR | Alibaba | ✓ | ✗ | Qwen | Cloud | ✗ |
| LLaVa | Open Source | ✗ | ✗ | None | Local | ✗ |

### Model Selection Logic

The framework selects the appropriate model handler based on the `-m` parameter passed to the `operate` command. This is implemented in the `get_next_action()` function:

```mermaid
flowchart TD
    Start["operate command"] -->|parse arguments| ModelFlag["Model Flag (-m)"]
    ModelFlag -->|not specified| DefaultModel["Default: gpt-4-with-ocr"]
    ModelFlag -->|specified| ModelCheck{"Check Model"}
    ModelCheck -->|"gpt-4-with-ocr"| GPT4OCR["call_gpt_4o_with_ocr()"]
    ModelCheck -->|"o1-with-ocr"| O1OCR["call_o1_with_ocr()"]
    ModelCheck -->|"gpt-4-with-som"| GPT4SOM["call_gpt_4o_labeled()"]
    ModelCheck -->|"gemini-pro-vision"| Gemini["call_gemini_pro_vision()"]
    ModelCheck -->|"claude-3"| Claude["call_claude_3_with_ocr()"]
    ModelCheck -->|"qwen-vl"| Qwen["call_qwen_vl_with_ocr()"]
    ModelCheck -->|"llava"| Llava["call_ollama_llava()"]
    ModelCheck -->|unrecognized| ErrorState["ModelNotRecognizedException"]
    GPT4OCR & O1OCR & GPT4SOM & Gemini & Claude & Qwen & Llava -->|return operation| OperationExecution["Execute Operation"]
```

Sources: [operate/models/apis.py:34-62](). [operate/exceptions.py]().

### Which Model to Choose

- **For best overall performance:** GPT-4o with OCR (default)
- **For cutting-edge capabilities:** o1 with OCR
- **For better UI element detection:** GPT-4o with SoM
- **For privacy or offline use:** LLaVa via Ollama
- **For Google ecosystem users:** Gemini Pro Vision
- **For Anthropic ecosystem users:** Claude 3 with OCR
- **For Alibaba ecosystem users:** Qwen-VL

Sources: [README.md:21-24](). [evaluate.py:13-16]().

## Upcoming Models

The framework has placeholder support for an "agent-1" model which is marked as "coming soon" in the code. This suggests future expansion of the model support roster.

Sources: [operate/models/apis.py:52-53]().

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [operate/main.py](operate/main.py)
- [operate/models/__init__.py](operate/models/__init__.py)
- [operate/models/weights/best.pt](operate/models/weights/best.pt)
- [operate/operate.py](operate/operate.py)
- [operate/utils/operating_system.py](operate/utils/operating_system.py)
- [readme/key.png](readme/key.png)

</details>



This page provides a step-by-step guide on using the Self-Operating Computer through its command-line interface (`operate`). You'll learn how to run the system with different AI models and operational modes to enable an AI to control your computer through visual perception and input device manipulation.

For installation instructions, see [Installation and Setup](#1.1). For detailed information about specific AI model capabilities, see [Supported Models](#1.2).

## Command-Line Interface Options

The Self-Operating Computer is controlled through the `operate` command-line tool, which offers several configuration options.

| Option | Description | Default |
|--------|-------------|---------|
| `-m, --model` | Specify the AI model to use | `gpt-4-with-ocr` |
| `--voice` | Enable voice input mode for speaking your objective | Disabled |
| `--verbose` | Enable detailed logging of operations | Disabled |
| `--prompt` | Directly provide the objective without interactive prompt | None |

Basic command structure:

```
operate [-m MODEL] [--voice] [--verbose] [--prompt "your objective"]
```

### Command-Line to Code Execution Flow

```mermaid
flowchart TD
    User["User"] --> CLI["operate CLI Command"]
    CLI -->|"-m model"| ModelSelection["Model Selection"]
    CLI -->|"--voice"| VoiceMode["Voice Input Mode"]
    CLI -->|"--verbose"| VerboseMode["Verbose Output Mode"]
    CLI -->|"--prompt objective"| DirectPrompt["Direct Objective Input"]
    
    ModelSelection --> main_entry["main_entry() in main.py"]
    VoiceMode --> main_entry
    VerboseMode --> main_entry
    DirectPrompt --> main_entry
    
    main_entry --> main["main() in operate.py"]
    main --> ConfigValidation["Config.validation()"]
    main --> PromptInput["Objective Input"]
    main --> SystemPrompt["get_system_prompt()"]
    main --> OperationLoop["Operation Loop"]
    
    OperationLoop --> Screenshot["Screenshot Capture"]
    Screenshot --> ModelAPI["get_next_action()"]
    ModelAPI --> Operation["operate() Function"]
    Operation --> |"Not Complete"| Screenshot
    Operation --> |"Complete"| TaskComplete["Task Complete"]
```

Sources: [operate/main.py:9-53](), [operate/operate.py:33-131]()

## Running with Different AI Models

The Self-Operating Computer supports multiple AI models that can be specified using the `-m` option.

### Default: GPT-4 with OCR

The default model uses GPT-4 with Optical Character Recognition for enhanced screen text understanding:

```
operate
```

Or explicitly:

```
operate -m gpt-4-with-ocr
```

### OpenAI Models

Use OpenAI's experimental o1 model with OCR for advanced capabilities:

```
operate -m o1-with-ocr
```

### Google's Gemini Pro Vision

Use Google's Gemini Pro Vision model:

```
operate -m gemini-pro-vision
```

Note: You will need to provide a Google AI Studio API key when prompted.

### Anthropic's Claude 3

Use Anthropic's Claude 3 model:

```
operate -m claude-3
```

Note: You will need to provide an Anthropic API key.

### Qwen-VL

Use the Qwen-VL vision language model:

```
operate -m qwen-vl
```

### Local Model: LLaVa via Ollama

Use LLaVa locally through Ollama:

```
operate -m llava
```

Note: This requires Ollama to be installed and the LLaVa model to be downloaded.

### Enhanced Visual Understanding with SoM

Use Set-of-Mark (SoM) prompting for better visual grounding capabilities:

```
operate -m gpt-4-with-som
```

Sources: [README.md:54-157]()

## Operation Modes

### Voice Mode

Enable voice input to speak your objective instead of typing:

```
operate --voice
```

Note: Voice mode requires additional dependencies as specified in the README:

```
pip install -r requirements-audio.txt
```

Additional system requirements:
- MacOS: `brew install portaudio`
- Linux: `sudo apt install portaudio19-dev python3-pyaudio`

### Verbose Mode

Get detailed output about each operation for debugging or learning purposes:

```
operate --verbose
```

### Direct Prompt Mode

Provide your objective directly in the command line:

```
operate --prompt "Open the calculator and compute 245 * 15"
```

Sources: [operate/main.py:22-41](), [README.md:112-137]()

## Basic Workflow

### Operation Loop Diagram

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "operate CLI"
    participant Main as "main() function"
    participant Model as "AI Model (get_next_action)"
    participant OS as "OperatingSystem"
    
    User->>CLI: operate command with objective
    CLI->>Main: Processes arguments
    Main->>User: Prompt for objective (if not provided)
    User->>Main: Provides objective
    
    loop Until completion
        Main->>OS: Capture screenshot
        Main->>Model: Send screenshot + objective
        Model->>Main: Return operations list
        Main->>OS: Execute operation (click/write/press)
        OS->>Main: Operation result
        Main->>User: Display operation details
        
        alt Operation is "done"
            Main->>User: Display completion message
        end
    end
```

Sources: [operate/operate.py:33-131]()

### 1. Starting the System

After running the `operate` command, the system displays a welcome message and asks for your objective unless provided directly via `--prompt`.

### 2. Providing an Objective

Type a clear instruction of what you want the computer to do, for example:
- "Open the calculator app and compute 245 * 15"
- "Create a new text file and write 'Hello World'"
- "Open a web browser and search for 'self-operating computer'"

In voice mode, speak your objective when prompted.

### 3. Operation Execution Loop

The system enters a loop that continues until the objective is completed:

1. Captures a screenshot of your screen
2. Sends the screenshot to the selected AI model
3. The model determines the next action(s) to take
4. The system executes these actions (mouse clicks, keyboard input)
5. Displays the executed operation and its details
6. Repeats until the model indicates the task is complete

Sources: [operate/operate.py:107-131]()

## Understanding Operations

The Self-Operating Computer performs operations based on the model's determination of what actions to take. Each operation is processed by the `operate()` function.

### Operation Types Diagram

```mermaid
flowchart LR
    AI["AI Model Output"] --> Operations["Operations List"]
    Operations --> OperateFunction["operate() function"]
    
    OperateFunction --> |"operation: click"| Click["Mouse Click"]
    OperateFunction --> |"operation: write"| Write["Text Input"]
    OperateFunction --> |"operation: press/hotkey"| Press["Key Press"]
    OperateFunction --> |"operation: done"| Done["Task Complete"]
    
    Click --> MouseMethod["OperatingSystem.mouse()"]
    Write --> WriteMethod["OperatingSystem.write()"]
    Press --> PressMethod["OperatingSystem.press()"]
    Done --> CompletionMessage["Display Summary"]
    
    MouseMethod --> ClickImpl["click_at_percentage()"]
    WriteMethod --> WriteImpl["pyautogui.write()"]
    PressMethod --> PressImpl["pyautogui.keyDown()/keyUp()"]
    
    subgraph "Operating System Interaction"
        ClickImpl
        WriteImpl
        PressImpl
    end
```

Sources: [operate/operate.py:134-187](), [operate/utils/operating_system.py:10-63]()

### Click Operations

The AI model specifies screen coordinates (as percentages) where it wants to click:

```json
{
  "operation": "click",
  "thought": "I need to click on the calculator icon",
  "x": "0.75",
  "y": "0.25"
}
```

The system converts these percentages to pixel coordinates and performs the click operation.

Sources: [operate/utils/operating_system.py:28-63]()

### Write Operations

The AI model specifies text content to be typed:

```json
{
  "operation": "write",
  "thought": "I'll type the calculation input",
  "content": "245*15"
}
```

The system types the specified content character by character.

Sources: [operate/utils/operating_system.py:10-16]()

### Press Operations

The AI model specifies keys to be pressed:

```json
{
  "operation": "press",
  "thought": "I'll press Enter to execute the calculation",
  "keys": ["enter"]
}
```

The system presses the specified keys, supporting both individual keys and combinations (hotkeys).

Sources: [operate/utils/operating_system.py:18-26]()

### Done Operation

When the AI model determines that the objective is complete, it returns:

```json
{
  "operation": "done",
  "thought": "The calculation is complete",
  "summary": "I opened the calculator and calculated 245 * 15, which equals 3675"
}
```

The system displays the completion message and exits.

Sources: [operate/operate.py:163-170]()

## Example Use Cases

Here are some practical examples of using the Self-Operating Computer:

### Basic Calculation

```
operate --prompt "Open the calculator and compute 245 * 15"
```

### Web Search with Gemini

```
operate -m gemini-pro-vision --prompt "Open a browser and search for 'self-operating computer'"
```

### Document Creation

```
operate --prompt "Open a text editor, write a short paragraph about AI assistants, then save the file to the desktop"
```

### System Navigation with Voice

```
operate --voice
```
Then when prompted, say: "Open the system preferences and adjust the display brightness"

## Troubleshooting

### API Key Issues

If you encounter API key errors, check that you've correctly entered your API key for the selected model. You can edit the `.env` file manually if needed.

### Permission Requirements

The terminal application requires both "Screen Recording" and "Accessibility" permissions in System Preferences/Security & Privacy on macOS. Similar permissions may be required on other operating systems.

### Model Performance

If one model doesn't perform well for your specific task, try using a different model. Some models excel at different types of tasks.

### Operation Limits

The system has a default limit of 10 operation loops. If your task is complex, it might not complete within this limit. You can monitor progress in verbose mode using `--verbose`.

Sources: [operate/operate.py:119-121]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/main.py](operate/main.py)
- [operate/models/__init__.py](operate/models/__init__.py)
- [operate/models/apis.py](operate/models/apis.py)
- [operate/models/weights/best.pt](operate/models/weights/best.pt)
- [operate/operate.py](operate/operate.py)
- [operate/utils/operating_system.py](operate/utils/operating_system.py)

</details>



This document outlines the high-level architecture of the Self-Operating Computer system, explaining how various components interact to enable AI models to perceive the screen and control the computer. For information about the execution flow in detail, see [Core Execution Flow](#2.1).

The Self-Operating Computer follows a modular design with clear separation of concerns, allowing it to support multiple AI models while providing a consistent interface for computer operation.

## Overview of System Components

The system is composed of several key components that work together to create a loop of perception, reasoning, and action.

```mermaid
graph TD
    User([User]) -->|uses| CLI["operate CLI"]
    CLI -->|invokes| MainEntry["main_entry()"]
    MainEntry -->|calls| Main["main()"]
    Main -->|configures| Config["Config"]
    Config -->|manages| APIKeys["API Keys"]
    Main -->|gets prompt from| Prompts["System Prompts"]
    Main -->|calls| GetNextAction["get_next_action()"]
    GetNextAction -->|selects| ModelAPI{"Model API"}
    ModelAPI -->|OpenAI| GPT4o["call_gpt_4o()"]
    ModelAPI -->|Google| Gemini["call_gemini_pro_vision()"]
    ModelAPI -->|Anthropic| Claude["call_claude_3_with_ocr()"]
    ModelAPI -->|Qwen| QwenVL["call_qwen_vl_with_ocr()"]
    ModelAPI -->|Local| Llava["call_ollama_llava()"]
    Main -->|executes actions using| OperatingSystem["OperatingSystem"]
    OperatingSystem -->|takes| Screenshots["Screenshots"]
    OperatingSystem -->|controls| Mouse["Mouse"]
    OperatingSystem -->|controls| Keyboard["Keyboard"]
    Screenshots -->|processed with| OCR["OCR"]
    Screenshots -->|processed with| YOLO["YOLO Object Detection"]
```

Sources: [operate/main.py:9-56]()``, [operate/operate.py:33-131]()``, [operate/models/apis.py:34-62]()``

## Data Flow and Process

The system operates as a continuous feedback loop, processing visual information and executing actions based on AI interpretations.

```mermaid
sequenceDiagram
    participant User
    participant CLI as operate CLI
    participant Main as main() function
    participant Config as Config class
    participant AIModel as AI Model Interface
    participant OS as OperatingSystem class
    
    User->>CLI: Invoke with objective
    CLI->>Main: main_entry() calls main()
    Main->>Config: Validate API keys
    
    alt Voice mode enabled
        Main->>Main: Capture voice input
    else Terminal mode
        User->>Main: Type objective
    end
    
    Main->>Main: Get system prompt
    
    loop Until completion
        Main->>OS: Capture screenshot
        OS->>Main: Return screenshot
        
        alt OCR-enabled model
            Main->>Main: Process with OCR
        else SOM-enabled model
            Main->>Main: Process with YOLO
        end
        
        Main->>AIModel: Send screenshot + prompt
        AIModel->>Main: Return next operations
        
        Main->>OS: Execute operation (click/type/press)
        OS->>Main: Operation result
        
        alt Operation is "done"
            Main->>User: Complete objective
        end
    end
```

Sources: [operate/operate.py:33-131]()``, [operate/models/apis.py:34-62]()``

## Model Integration Architecture

The system's architecture is designed to support multiple AI models, with each model having a specific handler function.

```mermaid
graph TD
    GetNextAction["get_next_action()"] -->|model selection| Models{Models}
    
    Models -->|"gpt-4o"| GPT4o["call_gpt_4o()"]
    Models -->|"o1-with-ocr"| O1OCR["call_o1_with_ocr()"]
    Models -->|"gpt-4-with-ocr"| GPT4OCR["call_gpt_4o_with_ocr()"]
    Models -->|"gpt-4-with-som"| GPT4SOM["call_gpt_4o_labeled()"]
    Models -->|"gemini-pro-vision"| Gemini["call_gemini_pro_vision()"]
    Models -->|"claude-3"| Claude3["call_claude_3_with_ocr()"]
    Models -->|"qwen-vl"| Qwen["call_qwen_vl_with_ocr()"]
    Models -->|"llava"| Llava["call_ollama_llava()"]
    
    GPT4o & O1OCR & GPT4OCR & GPT4SOM -->|initializes| OpenAI["OpenAI Client"]
    Gemini -->|initializes| GoogleAI["Google AI Client"]
    Claude3 -->|initializes| Anthropic["Anthropic Client"]
    Qwen -->|initializes| QwenClient["Qwen Client"]
    Llava -->|initializes| OllamaClient["Ollama Client"]
    
    OpenAI & GoogleAI & Anthropic & QwenClient & OllamaClient -->|access| Config["Config"]
    
    GPT4OCR & O1OCR & Claude3 & Qwen -->|uses| OCR["OCR Module"]
    GPT4SOM -->|uses| YOLO["YOLO Object Detection"]
```

Sources: [operate/models/apis.py:34-680]()``

## Visual Enhancement Technologies

Different model handlers use various methods of visual processing:

| Technology | Purpose | Model Handlers | Implementation |
|------------|---------|----------------|----------------|
| OCR (Optical Character Recognition) | Detects text in screenshots and determines click coordinates based on text content | `call_gpt_4o_with_ocr()`, `call_o1_with_ocr()`, `call_claude_3_with_ocr()`, `call_qwen_vl_with_ocr()` | Uses EasyOCR library |
| SoM (Set-of-Mark) Prompting | Labels UI elements in screenshots for more precise clicking | `call_gpt_4o_labeled()` | Uses YOLO object detection |

```mermaid
graph TD
    ModelHandler["Model Handler"] -->|captures| Screenshot["Screenshot"]
    
    Screenshot -->|processing| Method{Processing Method}
    
    Method -->|OCR| OCRProcessor["EasyOCR"]
    Method -->|SoM| YOLOProcessor["YOLO model"]
    
    OCRProcessor -->|detects| TextElements["Text Elements"]
    TextElements -->|gets coordinates| TextCoordinates["get_text_coordinates()"]
    
    YOLOProcessor -->|detects| UIElements["UI Elements"]
    UIElements -->|labels| LabeledImage["add_labels()"]
    UIElements -->|gets coordinates| LabelCoordinates["get_label_coordinates()"]
    
    TextCoordinates & LabelCoordinates -->|formatted for| ClickOperation["Click Operation"]
```

Sources: [operate/models/apis.py:312-403]()``, [operate/models/apis.py:537-678]()``

## Operating System Interaction

The system controls the computer through the `OperatingSystem` class, which abstracts hardware interaction.

```mermaid
graph TD
    Main["main() in operate.py"] -->|creates| OS["OperatingSystem"]
    Main -->|calls| OperateFunc["operate() function"]
    
    OperateFunc -->|processes| Operations["JSON Operations"]
    Operations -->|type| OperationType{Operation Type}
    
    OperationType -->|"click"| MouseMethod["OS.mouse()"]
    OperationType -->|"write"| WriteMethod["OS.write()"]
    OperationType -->|"press"| PressMethod["OS.press()"]
    OperationType -->|"done"| CompleteTask["Return completion"]
    
    MouseMethod -->|calls| ClickPercentage["click_at_percentage()"]
    
    MouseMethod & WriteMethod & PressMethod -->|use| PyAutoGUI["PyAutoGUI"]
    PyAutoGUI -->|controls| HardwareInterface["Hardware Interface"]
```

Sources: [operate/operate.py:134-187]()``, [operate/utils/operating_system.py:9-63]()``

## Main Execution Loop

The main execution loop is the core of the system, orchestrating the flow of data and control.

```mermaid
flowchart TD
    Start([Start]) --> GetObjective["Get objective from user"]
    GetObjective --> CreateMessages["Create system message"]
    CreateMessages --> MainLoop{Main Loop}
    
    MainLoop --> GetAction["get_next_action()"]
    GetAction --> Screenshot["Capture screenshot"]
    Screenshot --> ProcessImage["Process image"]
    ProcessImage --> CallModel["Call selected AI model"]
    CallModel --> ReturnOperations["Return operations"]
    
    ReturnOperations --> OperateFunction["operate() function"]
    OperateFunction --> ParseOperation["Parse operation type"]
    
    ParseOperation --> OperationType{Operation Type}
    OperationType -->|"click"| MouseAction["Mouse action"]
    OperationType -->|"write"| KeyboardAction["Keyboard typing"]
    OperationType -->|"press"| KeyCombo["Key combination"]
    OperationType -->|"done"| Exit["Exit loop"]
    
    MouseAction & KeyboardAction & KeyCombo --> MainLoop
    Exit --> Complete([Complete])
```

Sources: [operate/operate.py:33-131]()``, [operate/operate.py:134-187]()``

## Key Components in Code Architecture

The system is divided into several logical components:

1. **Entry Point**: `main_entry()` in [operate/main.py:9-52]()`` provides the CLI interface
2. **Core Operation**: `main()` in [operate/operate.py:33-131]()`` manages the main execution loop
3. **Model Integration**: `get_next_action()` in [operate/models/apis.py:34-62]()`` selects the appropriate model handler
4. **Computer Control**: `OperatingSystem` class in [operate/utils/operating_system.py:9-63]()`` controls the computer

## Operation Execution

The system parses operations returned by AI models and executes them through the operating system interface:

```mermaid
graph TD
    OperateFunction["operate() function"] -->|receives| Operations["JSON Operations"]
    Operations -->|parsed as| OperationObject["Operation JSON Object"]
    
    OperationObject -->|contains| OperationType["operation type"]
    OperationObject -->|contains| OperationThought["thought"]
    OperationObject -->|contains| OperationDetail["operation-specific details"]
    
    OperationType -->|determines| ActionType{Action Type}
    
    ActionType -->|"press"| PressAction["OS.press(keys)"]
    ActionType -->|"write"| WriteAction["OS.write(content)"]
    ActionType -->|"click"| ClickAction["OS.mouse({x, y})"]
    ActionType -->|"done"| DoneAction["Show summary & exit"]
    
    PressAction & WriteAction & ClickAction -->|uses| PyAutoGUI["PyAutoGUI"]
    PyAutoGUI -->|controls| Computer["Computer Interface"]
```

Sources: [operate/operate.py:134-187]()``, [operate/utils/operating_system.py:9-63]()``

## Error Handling and Fallbacks

The system includes multiple fallback mechanisms to handle errors and ensure robustness:

1. **Model Fallbacks**: If a specialized model handler fails, the system falls back to `call_gpt_4o()`
2. **OCR Retries**: When OCR fails to find text, the system can retry with different matching strategies
3. **Exception Handling**: All model calls are wrapped in try-except blocks to prevent crashes

The evaluation system in [evaluate.py]()`` provides a framework for testing the system's effectiveness at completing specific tasks.

## System Communication Interface

All model handlers follow a consistent interface for communicating with the main system:

```mermaid
sequenceDiagram
    participant Main as main() function
    participant GetAction as get_next_action()
    participant ModelHandler as Model Handler
    participant OS as OperatingSystem
    
    Main->>GetAction: Call with model, messages, objective
    GetAction->>ModelHandler: Select and call appropriate handler
    
    ModelHandler->>ModelHandler: Capture screenshot
    ModelHandler->>ModelHandler: Process screenshot (OCR/YOLO)
    ModelHandler->>ModelHandler: Call AI API
    ModelHandler->>ModelHandler: Parse JSON response
    ModelHandler->>ModelHandler: Process coordinates if click operation
    
    ModelHandler->>GetAction: Return processed operations
    GetAction->>Main: Return operations
    
    Main->>OS: Execute operations one by one
    OS->>Main: Return after execution
```

Sources: [operate/operate.py:33-131]()``, [operate/models/apis.py:34-62]()``

## Conclusion

The Self-Operating Computer system architecture is designed for flexibility and extensibility, with clear separation between:

1. User interaction (CLI interface)
2. Core execution logic (main loop)
3. Vision model integration (model handlers)
4. Computer control (operating system interface)

This modular approach allows for new models to be added easily while maintaining a consistent interface for computer operation. For more detailed information about specific components, see [Core Components](#3).

---

# Page: Core Execution Flow

# Core Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [operate/main.py](operate/main.py)
- [operate/models/__init__.py](operate/models/__init__.py)
- [operate/models/weights/best.pt](operate/models/weights/best.pt)
- [operate/operate.py](operate/operate.py)
- [operate/utils/operating_system.py](operate/utils/operating_system.py)

</details>



This document describes the main execution flow of the Self-Operating Computer system, from initial user input to the completion of tasks. It explains how commands are processed, how the system interacts with AI models, and how operations are executed to control the computer.

For information about model integration, see [Model Integration System](#2.2). For details on computer interaction mechanisms, see [Computer Interaction](#3.4).

## 1. Program Initialization

The Self-Operating Computer begins execution when a user runs the `operate` command. The system follows a clear initialization sequence before entering its main operating loop.

```mermaid
flowchart TD
    start["User runs 'operate' command"] --> main_entry["main_entry()"]
    main_entry --> parseArgs["Parse CLI arguments:
    - model
    - voice mode
    - verbose mode
    - prompt"]
    parseArgs --> callMain["Call main() with arguments"]
    callMain --> configValidation["Config validation
    Check API keys for selected model"]
    configValidation --> promptAcquisition["Acquire objective prompt
    (via terminal, argument, or voice)"]
    promptAcquisition --> systemPrompt["Create system prompt
    get_system_prompt(model, objective)"]
    systemPrompt --> prepMessages["Prepare messages list
    with system_message"]
    prepMessages --> mainLoop["Enter main execution loop"]

    class main_entry,callMain,configValidation,mainLoop primary
```

Sources: [operate/main.py:9-56](), [operate/operate.py:33-102]()

The program initialization follows these steps:

1. The command-line interface entry point `main_entry()` processes command-line arguments including:
   - Selected AI model (default: `gpt-4-with-ocr`)
   - Voice mode flag
   - Verbose mode flag
   - Direct prompt input (optional)

2. The `main()` function is called with these parameters and:
   - Sets up configuration with the specified verbosity
   - Validates configuration and API keys for the selected model
   - Initializes voice recognition if required
   - Acquires the user's objective through terminal input, voice, or directly from arguments
   - Creates the system prompt using `get_system_prompt(model, objective)`
   - Prepares the initial messages list with the system prompt

## 2. Main Execution Loop

After initialization, the program enters its main execution loop, which captures the current state of the screen, obtains AI-generated operations, and executes them until the task is complete.

```mermaid
flowchart TD
    start["Enter main loop"] --> screenshot["Capture screenshot"]
    screenshot --> nextAction["get_next_action(model, messages, objective, session_id)"]
    nextAction --> aiModel["AI Model Processing"]
    aiModel --> operationsList["Receive operations list"]
    operationsList --> executeOps["operate(operations, model)"]
    executeOps --> checkDone{"Task complete?"}
    checkDone -->|"No"| incrementCounter["Increment loop count"]
    incrementCounter --> checkLimit{"Loop count > 10?"}
    checkLimit -->|"No"| screenshot
    checkLimit -->|"Yes"| exit["Exit program"]
    checkDone -->|"Yes"| exit
    
    class start,nextAction,executeOps,checkDone primary
```

Sources: [operate/operate.py:104-131]()

The main loop in `operate.py` follows these steps:

1. The loop begins by calling `get_next_action()` asynchronously to obtain the next set of operations from the AI model.
2. The function passes the current model, message history, user objective, and session ID.
3. The AI model processes the screenshot and returns a list of operations.
4. These operations are executed via the `operate()` function.
5. If a completion signal is received (`operate()` returns `True`), the loop exits.
6. Otherwise, the loop counter is incremented and checked against a limit (10 iterations).
7. The loop continues until either:
   - The task is reported complete by the AI model
   - An error occurs
   - The maximum loop count is reached

The core loop is defined in [operate/operate.py:107-131]() and represents the heart of the Self-Operating Computer's execution flow.

## 3. Operation Execution

When operations are received from the AI model, they are processed by the `operate()` function, which interprets them and executes the appropriate actions on the operating system.

```mermaid
flowchart TD
    start["operate(operations, model)"] --> iterateOps["Iterate through operations"]
    iterateOps --> determineType{"Determine operation type"}
    
    determineType -->|"press/hotkey"| pressKeys["operating_system.press(keys)
    Press key combination"]
    determineType -->|"write"| writeText["operating_system.write(content)
    Type text content"]
    determineType -->|"click"| mouseClick["operating_system.mouse(click_detail)
    Click at coordinates"]
    determineType -->|"done"| taskComplete["Print completion summary
    Return True to exit loop"]
    determineType -->|"unknown"| errorUnknown["Print error
    Return True to exit loop"]
    
    pressKeys & writeText & mouseClick --> printFeedback["Print operation feedback"]
    printFeedback --> returnResult["Return False to continue loop"]
    
    class start,determineType,pressKeys,writeText,mouseClick,taskComplete primary
```

Sources: [operate/operate.py:134-187](), [operate/utils/operating_system.py:9-63]()

The operation execution process follows these steps:

1. The `operate()` function receives a list of operations from the AI model.
2. For each operation in the list:
   - It waits for 1 second (to pace the operations)
   - Extracts the operation type and details
   - Executes the appropriate action based on the operation type

3. The supported operation types are:
   - **press/hotkey**: Executes keyboard shortcuts using `operating_system.press(keys)`
   - **write**: Types text content using `operating_system.write(content)`
   - **click**: Moves the mouse and clicks at specified coordinates using `operating_system.mouse(click_detail)`
   - **done**: Indicates task completion, prints a summary, and signals the main loop to exit

4. For each operation, feedback is printed to the console, showing:
   - The AI's thought process behind the action
   - The action type and details

5. The function returns:
   - `True` if the task is complete or an error occurred
   - `False` to continue the main execution loop

## 4. Complete End-to-End Flow

The following diagram illustrates the complete execution flow from user input to task completion, showing how the different components interact.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "main_entry()"
    participant Main as "main()"
    participant Config as "Config"
    participant AIModel as "get_next_action()"
    participant OS as "OperatingSystem"
    
    User->>CLI: Run 'operate' command with arguments
    CLI->>Main: Parse arguments and call main()
    Main->>Config: validate(model, voice_mode)
    Config-->>Main: Configuration validated
    
    alt Voice mode enabled
        Main->>User: "Listening for your command..."
        User->>Main: Speak objective
    else Terminal mode
        Main->>User: Display USER_QUESTION prompt
        User->>Main: Type objective
    end
    
    Main->>Main: get_system_prompt(model, objective)
    
    loop Until completion or max iterations
        Main->>AIModel: Call get_next_action with model, messages, objective
        AIModel->>Main: Return operations list
        
        Main->>OS: operate(operations, model)
        
        loop For each operation
            alt operation == "press"
                OS->>OS: press(keys)
            else operation == "write"
                OS->>OS: write(content)
            else operation == "click"
                OS->>OS: mouse(click_detail)
            else operation == "done"
                OS->>Main: Return True (task complete)
            end
            
            OS->>User: Display operation feedback
        end
        
        alt Task complete or error
            Main->>User: Display completion message
            Main-->>CLI: Exit loop
        end
    end
    
    CLI->>User: Program termination
```

Sources: [operate/main.py:9-56](), [operate/operate.py:33-187](), [operate/utils/operating_system.py:9-63]()

## 5. Key Code Components

The core execution flow involves the following key code components:

| Component | File | Purpose |
|-----------|------|---------|
| `main_entry()` | [operate/main.py:9-56]() | Command-line interface entry point that parses arguments and calls `main()` |
| `main()` | [operate/operate.py:33-131]() | Main function that sets up the initial state and starts the execution loop |
| `get_next_action()` | [operate/models/apis.py] (imported) | Function that processes screenshots and gets operations from AI models |
| `operate()` | [operate/operate.py:134-187]() | Function that executes operations received from the AI model |
| `OperatingSystem` | [operate/utils/operating_system.py:9-63]() | Class that provides methods to interact with the computer |

The execution flow is designed to be model-agnostic, allowing different AI models to be used without changing the core operation of the system. The `get_next_action()` function handles the model-specific details, while the rest of the flow remains consistent.

## 6. Flow Control and Error Handling

The execution flow includes several mechanisms for flow control and error handling:

1. **Loop Count Limit**: The main loop has a maximum iteration limit of 10 to prevent infinite loops.
2. **Exception Handling**: 
   - Model-specific exceptions (`ModelNotRecognizedException`) are caught and reported
   - General exceptions are caught to prevent crashes and gracefully exit the program
3. **Keyboard Interrupt**: The program handles Ctrl+C interruptions in the `main_entry()` function
4. **Operation Validation**: The `operate()` function checks for unknown operation types and reports errors

These mechanisms ensure the system can gracefully handle errors and provide meaningful feedback to the user.

Sources: [operate/main.py:43-52](), [operate/operate.py:122-131](), [operate/operate.py:172-178]()

---

# Page: Model Integration System

# Model Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/config.py](operate/config.py)
- [operate/models/apis.py](operate/models/apis.py)

</details>



## Purpose and Scope

The Model Integration System manages how different AI models are incorporated into the Self-Operating Computer framework. This system serves as a bridge between user objectives and the AI models that power the computer's autonomous actions. It handles model selection, configuration management, image processing, and the standardization of model outputs for computer control.

This page focuses specifically on how different models are integrated and selected. For details on how these models interact with the operating system components, see [Computer Interaction](#3.4). For information about visual processing technologies like OCR and YOLO, see [Visual Processing Components](#4).

## System Overview

The Model Integration System enables the Self-Operating Computer to work with various AI vision-language models from different providers. It standardizes the interaction flow regardless of which model is being used, allowing users to switch between models while maintaining consistent functionality.

```mermaid
flowchart TD
    subgraph "Model Integration System"
        UserInput["User Input/Objective"] --> ModelSelection["Model Selection"]
        ModelSelection --> ModelAPI["Model API Call"]
        ModelAPI --> ImageProcessing["Image Processing"]
        ImageProcessing --> ResponseParsing["Response Parsing"]
        ResponseParsing --> OperationExecution["Operation Execution"]
    end
    
    ModelSelection --> ConfigSystem["Config System"]
    ConfigSystem --> APIKeys["API Keys"]
    
    subgraph "Visual Enhancement"
        ImageProcessing --> OCR["OCR Processing"]
        ImageProcessing --> YOLO["YOLO Object Detection"]
    end
    
    ResponseParsing --> StandardJSON["Standardized JSON Format"]
    StandardJSON --> ComputerControl["Computer Control"]
```

Sources: [operate/models/apis.py:34-62](), [operate/config.py:11-29]()

## Model Selection Process

The core of the Model Integration System is the `get_next_action` function, which serves as a dispatcher that routes requests to the appropriate model handler based on the selected model.

```mermaid
flowchart TD
    GetNextAction["get_next_action()"] --> ModelCheck{"Model Type"}
    
    ModelCheck -->|"gpt-4"| GPT4["call_gpt_4o()"]
    ModelCheck -->|"qwen-vl"| QwenVL["call_qwen_vl_with_ocr()"]
    ModelCheck -->|"gpt-4-with-som"| GPT4SOM["call_gpt_4o_labeled()"]
    ModelCheck -->|"gpt-4-with-ocr"| GPT4OCR["call_gpt_4o_with_ocr()"]
    ModelCheck -->|"o1-with-ocr"| O1OCR["call_o1_with_ocr()"]
    ModelCheck -->|"gemini-pro-vision"| Gemini["call_gemini_pro_vision()"]
    ModelCheck -->|"llava"| Llava["call_ollama_llava()"]
    ModelCheck -->|"claude-3"| Claude["call_claude_3_with_ocr()"]
    ModelCheck -->|"not recognized"| Error["Raise ModelNotRecognizedException"]
    
    GPT4 & QwenVL & GPT4SOM & GPT4OCR & O1OCR & Gemini & Llava & Claude --> ReturnOperation["Return Operation JSON"]
```

Sources: [operate/models/apis.py:34-62]()

Each model handler follows a similar pattern:
1. Initialize the appropriate client
2. Capture a screenshot
3. Process the screenshot (with OCR or YOLO if applicable)
4. Format the messages for the model
5. Make the API call
6. Parse the response
7. Return a standardized JSON operation

## Supported Models and Their Integration

The system integrates with multiple vision-language models across different providers, each with their own specific requirements and capabilities:

| Model | Provider | Handler Function | Special Features |
|-------|----------|------------------|-----------------|
| GPT-4o | OpenAI | `call_gpt_4o` | Basic vision model |
| GPT-4o with OCR | OpenAI | `call_gpt_4o_with_ocr` | OCR enhancement for text detection |
| GPT-4o with SoM | OpenAI | `call_gpt_4o_labeled` | YOLO object detection with Set-of-Mark prompting |
| Claude 3 | Anthropic | `call_claude_3_with_ocr` | OCR enhancement |
| Gemini Pro Vision | Google | `call_gemini_pro_vision` | Direct vision integration |
| LLaVA | Ollama | `call_ollama_llava` | Local model support |
| O1 with OCR | OpenAI | `call_o1_with_ocr` | OCR enhancement |
| Qwen-VL | Alibaba | `call_qwen_vl_with_ocr` | OCR enhancement |

Sources: [operate/models/apis.py:34-62](), [operate/models/apis.py:65-757]()

## Configuration Management

The Model Integration System relies on the `Config` class to manage API keys and initialize clients for the various AI providers.

```mermaid
classDiagram
    class Config {
        -_instance: Config
        -verbose: bool
        -openai_api_key: str
        -google_api_key: str
        -ollama_host: str
        -anthropic_api_key: str
        -qwen_api_key: str
        +__new__(cls)
        +__init__()
        +initialize_openai()
        +initialize_qwen()
        +initialize_google()
        +initialize_ollama()
        +initialize_anthropic()
        +validation(model, voice_mode)
        +require_api_key(key_name, key_description, is_required)
        +prompt_and_save_api_key(key_name, key_description)
        +save_api_key_to_env(key_name, key_value)
    }
```

Sources: [operate/config.py:11-187]()

The `Config` class implements a singleton pattern to ensure only one instance exists throughout the application. It handles:
- Loading API keys from environment variables or prompting users to enter them
- Initializing clients for different AI providers
- Validating required API keys based on the selected model
- Saving API keys to a `.env` file for future use

## Processing Pipelines

Different models may require different processing pipelines to prepare the screenshot and interpret the model's response.

### Basic Vision Model Pipeline

```mermaid
sequenceDiagram
    participant App as "Operate Function"
    participant Config as "Config"
    participant Screenshot as "Screenshot Capture"
    participant Model as "Vision Model API"
    participant Response as "Response Processing"
    
    App->>Config: Initialize client
    App->>Screenshot: Capture screen with cursor
    Screenshot-->>App: Return screenshot
    App->>App: Encode screenshot as base64
    App->>App: Prepare messages with screenshot
    App->>Model: Make API call
    Model-->>App: Return JSON response
    App->>Response: Clean and parse JSON
    Response-->>App: Return standardized operation
```

Sources: [operate/models/apis.py:65-139](), [operate/models/apis.py:259-308]()

### OCR-Enhanced Pipeline

```mermaid
sequenceDiagram
    participant App as "Operate Function"
    participant Config as "Config"
    participant Screenshot as "Screenshot Capture"
    participant Model as "Vision Model API"
    participant OCR as "OCR Processing"
    participant Response as "Response Processing"
    
    App->>Config: Initialize client
    App->>Screenshot: Capture screen with cursor
    Screenshot-->>App: Return screenshot
    App->>App: Encode screenshot as base64
    App->>App: Prepare messages with screenshot
    App->>Model: Make API call
    Model-->>App: Return JSON with text to click
    App->>OCR: Process screenshot with EasyOCR
    OCR-->>App: Return text coordinates
    App->>Response: Add coordinates to operation
    Response-->>App: Return enhanced operation
```

Sources: [operate/models/apis.py:311-421](), [operate/models/apis.py:424-534]()

### YOLO Object Detection Pipeline

```mermaid
sequenceDiagram
    participant App as "Operate Function"
    participant Config as "Config"
    participant Screenshot as "Screenshot Capture"
    participant YOLO as "YOLO Model"
    participant Label as "Label Processing"
    participant Model as "Vision Model API"
    participant Response as "Response Processing"
    
    App->>Config: Initialize client
    App->>Screenshot: Capture screen with cursor
    Screenshot-->>App: Return screenshot
    App->>App: Encode screenshot as base64
    App->>YOLO: Process image with YOLO
    YOLO-->>Label: Add labels to image
    Label-->>App: Return labeled image and coordinates
    App->>App: Prepare messages with labeled screenshot
    App->>Model: Make API call
    Model-->>App: Return JSON with label to click
    App->>Label: Get coordinates for label
    Label-->>App: Return label coordinates
    App->>Response: Add coordinates to operation
    Response-->>App: Return enhanced operation
```

Sources: [operate/models/apis.py:537-669]()

## Fallback Mechanism

The Model Integration System includes a robust fallback mechanism. If a model handler encounters an error, it can fall back to using `call_gpt_4o`, which tends to be more reliable.

```mermaid
flowchart TD
    ModelHandler["Model Handler Function"] -->|Try| ModelAPI["Call Model API"]
    ModelAPI -->|Success| ReturnResult["Return Operation"]
    ModelAPI -->|Error| FallbackCheck["Fallback Decision"]
    FallbackCheck -->|Use gpt_4_fallback| UpdateSystemPrompt["Update System Prompt for GPT-4o"]
    UpdateSystemPrompt --> CallGPT4o["Call GPT-4o"]
    CallGPT4o --> ReturnFallbackResult["Return Fallback Operation"]
```

Sources: [operate/models/apis.py:414-421](), [operate/models/apis.py:527-534](), [operate/models/apis.py:671-678](), [operate/models/apis.py:968-981]()

## Response Standardization

All model handlers format their responses into a standardized JSON format that can be understood by the operating system component. This typically includes operations like:

| Operation | Description | Required Fields |
|-----------|-------------|----------------|
| `click` | Click at a specific location | `"operation": "click"`, `"x"`, `"y"` |
| `write` | Type text | `"operation": "write"`, `"text"` |
| `press` | Press a key or combination | `"operation": "press"`, `"key"` |
| `done` | Mark the task as complete | `"operation": "done"` |

For `click` operations, models can specify either:
- Specific coordinates (`x`, `y`)
- Text to click, which is then processed with OCR to find coordinates
- A label (for SoM prompting), which is then mapped to coordinates

Sources: [operate/models/apis.py:366-405](), [operate/models/apis.py:479-519](), [operate/models/apis.py:608-668]()

## Evaluation Support

The Model Integration System also supports evaluation of different models through the `evaluate.py` script, which runs test cases with different models and evaluates their performance.

```mermaid
flowchart TD
    Evaluate["evaluate.py"] --> TestCases["Test Cases"]
    TestCases --> RunTestCase["run_test_case()"]
    RunTestCase --> RunOperate["Run operate command"]
    RunOperate --> EvaluateScreenshot["evaluate_final_screenshot()"]
    EvaluateScreenshot --> CallGPT4o["Call GPT-4o for evaluation"]
    CallGPT4o --> EvaluationResult["Evaluation Result"]
    EvaluationResult -->|Pass/Fail| Report["Generate Report"]
```

Sources: [evaluate.py:12-177]()

## Future Extensions

The Model Integration System is designed to be extensible, allowing for the addition of new models. To add a new model:

1. Create a new handler function similar to existing ones
2. Add a new case in the `get_next_action` function
3. Update the `Config.validation` method to include any new API key requirements
4. Implement the appropriate client initialization method if needed

The placeholder for "agent-1" in the code demonstrates how the system is prepared for future model integrations.

Sources: [operate/models/apis.py:52-53](), [operate/models/apis.py:34-62]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/main.py](operate/main.py)
- [operate/models/__init__.py](operate/models/__init__.py)
- [operate/models/apis.py](operate/models/apis.py)
- [operate/models/prompts.py](operate/models/prompts.py)
- [operate/models/weights/best.pt](operate/models/weights/best.pt)
- [operate/operate.py](operate/operate.py)
- [operate/utils/operating_system.py](operate/utils/operating_system.py)

</details>



This document provides a technical overview of the main components that constitute the Self-Operating Computer system. It covers the fundamental building blocks responsible for command-line interaction, AI model integration, computer control, and execution flow. For information about visual processing specifically, see [Visual Processing Components](#4), and for details on the high-level system architecture, refer to [System Architecture](#2).

## Core Component Architecture

```mermaid
graph TD
    CLI["CLI Interface (main_entry)"] --> MainFunction["Main Function (main)"]
    MainFunction --> ModelIntegration["Model Integration (get_next_action)"]
    MainFunction --> OperateFunction["Operation Execution (operate)"]
    
    ModelIntegration --> ConfigSystem["Configuration System (Config)"]
    ModelIntegration --> PromptSystem["Prompt System"]
    ModelIntegration --> ModelHandlers["Model Handlers"]
    
    OperateFunction --> OSInterface["OS Interface (OperatingSystem)"]
    
    OSInterface --> MouseControl["Mouse Control"]
    OSInterface --> KeyboardControl["Keyboard Control"]
    
    PromptSystem --> StandardPrompt["Standard Prompt"]
    PromptSystem --> OCRPrompt["OCR-Enhanced Prompt"]
    PromptSystem --> SOMPrompt["Set-of-Mark Prompt"]
    
    ModelHandlers --> OpenAIHandlers["OpenAI Handlers"]
    ModelHandlers --> ThirdPartyHandlers["Third-Party Handlers"]
    ModelHandlers --> LocalHandlers["Local Handlers"]
```

Sources: [operate/main.py:1-56](), [operate/operate.py:33-187](), [operate/models/apis.py:34-102]()

## CLI Interface

The CLI interface serves as the entry point for users to interact with the Self-Operating Computer. It handles command-line arguments and initializes the main execution loop.

```mermaid
classDiagram
    class main_entry {
        +argparse.ArgumentParser() parser
        +parser.add_argument() model
        +parser.add_argument() voice
        +parser.add_argument() verbose
        +parser.add_argument() prompt
        +parser.parse_args()
        +main() calling
    }
```

The CLI is implemented in the `main_entry` function in `operate/main.py`. It processes the following arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `-m, --model` | Specifies which AI model to use | `gpt-4-with-ocr` |
| `--voice` | Enables voice input mode | `False` |
| `--verbose` | Enables verbose logging | `False` |
| `--prompt` | Allows direct input of the objective | `None` |

After parsing the arguments, `main_entry` calls the `main` function with the parsed parameters.

Sources: [operate/main.py:9-52]()

## Main Execution Flow

The main execution flow is controlled by the `main` function, which acts as the central coordinator of the Self-Operating Computer.

```mermaid
flowchart TD
    Start["main()"] --> ConfigValidate["config.validation()"]
    ConfigValidate --> GetObjective{"Get objective"}
    GetObjective -->|"Terminal prompt provided"| UseTerminalPrompt["Use terminal_prompt"]
    GetObjective -->|"Voice mode enabled"| CaptureVoice["Capture voice input"]
    GetObjective -->|"User input needed"| PromptUser["Prompt user for objective"]
    
    UseTerminalPrompt & CaptureVoice & PromptUser --> CreateSystemPrompt["Create system prompt from objective"]
    CreateSystemPrompt --> InitializeMessages["Initialize message history"]
    
    InitializeMessages --> MainLoop["Enter main loop"]
    
    subgraph "Main Loop"
        GetAction["get_next_action()"] --> ExecuteOperation["operate()"]
        ExecuteOperation --> CheckDone{"Operation complete?"}
        CheckDone -->|"No"| GetAction
        CheckDone -->|"Yes"| Exit["Exit loop"]
    end
    
    MainLoop --> End["End"]
```

The main execution flow involves:

1. Validating the model selection and API keys through the `config.validation()` method
2. Obtaining the user's objective (from terminal prompt, voice input, or direct user entry)
3. Creating a system prompt based on the objective and selected model
4. Initializing the message history with the system prompt
5. Entering the main loop that iteratively:
   - Gets the next action from the selected AI model
   - Executes the operation
   - Checks if the objective is complete

Sources: [operate/operate.py:33-131]()

## Model Integration System

The model integration system routes requests to different AI model providers based on the selected model. It's centered around the `get_next_action` function.

```mermaid
graph TD
    GetNextAction["get_next_action()"] --> ModelSelector{"Model selector"}
    
    ModelSelector -->|"gpt-4"| GPT4o["call_gpt_4o()"]
    ModelSelector -->|"gpt-4-with-ocr"| GPT4OCR["call_gpt_4o_with_ocr()"]
    ModelSelector -->|"o1-with-ocr"| O1OCR["call_o1_with_ocr()"]
    ModelSelector -->|"gpt-4-with-som"| GPT4SOM["call_gpt_4o_labeled()"]
    ModelSelector -->|"gemini-pro-vision"| Gemini["call_gemini_pro_vision()"]
    ModelSelector -->|"claude-3"| Claude3["call_claude_3_with_ocr()"]
    ModelSelector -->|"qwen-vl"| Qwen["call_qwen_vl_with_ocr()"]
    ModelSelector -->|"llava"| Llava["call_ollama_llava()"]
    
    GPT4o & GPT4OCR & O1OCR & GPT4SOM --> OpenAI["OpenAI API Client"]
    Gemini --> Google["Google AI Client"]
    Claude3 --> Anthropic["Anthropic Client"]
    Qwen --> QwenAPI["Qwen Client"]
    Llava --> Ollama["Ollama Local Client"]
```

Each model handler follows a similar pattern:

1. Capture a screenshot of the current screen state
2. Format the appropriate prompt for the model
3. Process the screenshot (with OCR or YOLO if needed)
4. Send the prompt and processed screenshot to the AI API
5. Parse and normalize the JSON response
6. Append the response to the message history
7. Return the operation instructions

The system also includes fallback mechanisms when a model fails to process the request correctly.

Sources: [operate/models/apis.py:34-102](), [operate/models/apis.py:311-422](), [operate/models/apis.py:759-953]()

## Prompt System

The prompt system provides structured templates that guide AI models in interpreting screenshots and deciding on appropriate actions.

```mermaid
graph TD
    GetSystemPrompt["get_system_prompt()"] --> ModelCheck{"Check model type"}
    
    ModelCheck -->|"gpt-4-with-som"| LabeledPrompt["SYSTEM_PROMPT_LABELED"]
    ModelCheck -->|"OCR models"| OCRPrompt["SYSTEM_PROMPT_OCR"]
    ModelCheck -->|"other models"| StandardPrompt["SYSTEM_PROMPT_STANDARD"]
    
    LabeledPrompt & OCRPrompt & StandardPrompt --> FormatPrompt["Format prompt with:
    - Operating system info
    - Command keys
    - User objective"]
    
    FormatPrompt --> ReturnPrompt["Return formatted prompt"]
```

The prompt system defines three main types of prompts:

1. **Standard Prompt** (`SYSTEM_PROMPT_STANDARD`): Basic instructions for models without special processing
2. **OCR-Enhanced Prompt** (`SYSTEM_PROMPT_OCR`): Instructions for models using OCR to identify text elements
3. **Set-of-Mark Prompt** (`SYSTEM_PROMPT_LABELED`): Instructions for models using YOLO object detection with labeled elements

Each prompt template includes:
- Instructions on how to operate a computer
- Available operations (click, write, press, done)
- JSON format requirements for responses
- Example operations for common tasks
- Platform-specific command keys

The prompt system is crucial as it defines the protocol by which AI models understand how to operate a computer through vision.

Sources: [operate/models/prompts.py:11-128](), [operate/models/prompts.py:210-257]()

## Operation Execution

The operation execution component interprets model outputs and executes the corresponding computer operations through the `operate` function.

```mermaid
flowchart TD
    OperateFunction["operate()"] --> ParseOperations["Parse operations array"]
    ParseOperations --> OperationLoop["For each operation"]
    
    OperationLoop --> OperationType{"Operation type?"}
    
    OperationType -->|"press"| PressKeys["operating_system.press(keys)"]
    OperationType -->|"write"| WriteContent["operating_system.write(content)"]
    OperationType -->|"click"| MouseClick["operating_system.mouse(click_detail)"]
    OperationType -->|"done"| CompletionMsg["Display completion message
    Return True"]
    
    PressKeys & WriteContent & MouseClick --> DisplayFeedback["Display operation feedback"]
    DisplayFeedback --> ReturnStatus["Return False to continue loop"]
```

The operation execution process:

1. Receives an array of operations from the AI model
2. For each operation, determines the type (click, write, press, or done)
3. Executes the operation using the OperatingSystem interface
4. Provides user feedback about the executed operation
5. Returns `True` when an operation is "done" to exit the main loop, otherwise `False` to continue

Sources: [operate/operate.py:134-187]()

## Operating System Interface

The OperatingSystem class provides cross-platform methods for controlling the computer through mouse and keyboard actions.

```mermaid
classDiagram
    class OperatingSystem {
        +write(content): void
        +press(keys): void
        +mouse(click_detail): void
        -click_at_percentage(x_percentage, y_percentage, duration, circle_radius, circle_duration): void
    }
```

The OperatingSystem class has three main public methods:

1. **write(content)**: Types text into the current focused element, handling special characters
2. **press(keys)**: Presses keyboard combinations for hotkeys and shortcuts
3. **mouse(click_detail)**: Moves the mouse and clicks at specified coordinates (as percentages of screen size)

The `click_at_percentage` private method converts percentage-based coordinates to pixel coordinates and creates a visual circular animation before clicking, making it easier to follow the system's actions.

Sources: [operate/utils/operating_system.py:9-63]()

## Configuration System

The Config class manages API keys, model settings, and runtime configuration.

```mermaid
classDiagram
    class Config {
        +verbose: bool
        +validation(model, voice_mode): void
        +initialize_openai(): client
        +initialize_anthropic(): client
        +initialize_google(): client
        +initialize_qwen(): client
        +initialize_ollama(): client
    }
```

The Config class is responsible for:

1. Loading and validating API keys for different model providers
2. Initializing API clients for each supported model
3. Managing runtime configuration (e.g., verbose mode)
4. Validating model selection and dependencies

The Config class is implemented as a singleton to ensure consistent configuration across the application.

Sources: References in [operate/models/apis.py:13-31](), [operate/models/prompts.py:1-5](), [operate/operate.py:28-29]()

## Complete Execution Flow

The following sequence diagram illustrates how all components interact during a typical Self-Operating Computer session:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "main_entry()"
    participant Main as "main()"
    participant ModelIntegration as "get_next_action()"
    participant ModelHandler as "Model Handler"
    participant OS as "OperatingSystem"
    
    User->>CLI: operate command with arguments
    CLI->>Main: Pass parsed arguments
    
    Main->>Main: Get objective (terminal/voice/input)
    Main->>Main: Set up system prompt
    
    loop Until objective complete
        Main->>ModelIntegration: get_next_action(model, messages, objective)
        ModelIntegration->>ModelHandler: Call appropriate handler
        ModelHandler->>ModelHandler: Capture screenshot
        ModelHandler->>ModelHandler: Process screenshot (OCR/YOLO if needed)
        ModelHandler->>ModelHandler: Send to API
        ModelHandler->>ModelIntegration: Return operation instructions
        ModelIntegration->>Main: Return operations
        
        Main->>OS: operate(operations)
        OS->>OS: Execute each operation
        OS->>Main: Return completion status
    end
    
    Main->>User: Display completion message
```

This flow shows the iterative process of:
1. Capturing the current screen state
2. Sending it to an AI model for analysis
3. Receiving operation instructions
4. Executing those operations
5. Repeating until the objective is complete

Sources: [operate/main.py:9-52](), [operate/operate.py:33-187](), [operate/models/apis.py:34-102]()

## Summary

The core components of the Self-Operating Computer form a modular system that enables AI models to perceive and operate a computer:

1. **CLI Interface** provides user interaction and command-line options
2. **Main Execution Flow** coordinates the overall process
3. **Model Integration System** handles communication with various AI models
4. **Prompt System** structures instructions for the AI models
5. **Operation Execution** translates AI decisions into actions
6. **Operating System Interface** provides abstracted computer control
7. **Configuration System** manages settings and API connections

These components are designed with modularity in mind, allowing different AI models to be used, different prompt strategies to be implemented, and cross-platform operation to be maintained.

---

# Page: The operate Command

# The operate Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [operate/__init__.py](operate/__init__.py)
- [operate/main.py](operate/main.py)
- [setup.py](setup.py)

</details>



The `operate` command is the primary entry point for the Self-Operating Computer system. It provides a command-line interface (CLI) that allows users to initiate AI-powered computer automation sessions with various configuration options. This document covers the command's implementation, available options, and how it integrates with the rest of the system.

For information about the main execution flow after the command is invoked, see [Core Execution Flow](#2.1). For details about supported AI models, see [Supported Models](#1.2).

## Command Registration and Availability

The `operate` command becomes available as a system-wide command after installation of the Self-Operating Computer package. This is implemented through Python's entry point mechanism in the package setup file.

```mermaid
graph TD
    subgraph "Package Installation Flow"
        setup["setup.py"] -->|registers| entry["Entry Point: operate=operate.main:main_entry"]
        entry -->|makes available| cmd["operate Command"]
        cmd -->|calls| main_entry["main_entry() function"]
    end
```

Sources: [setup.py:16-20]()

## Command Structure and Options

The `operate` command accepts several options that configure how the Self-Operating Computer runs:

| Option | Shorthand | Description | Default | Required |
|--------|-----------|-------------|---------|----------|
| `--model` | `-m` | Specify which AI model to use | `gpt-4-with-ocr` | No |
| `--voice` | None | Enable voice input mode | `False` | No |
| `--verbose` | None | Run in verbose mode with additional output | `False` | No |
| `--prompt` | None | Directly provide the objective prompt | None | No |

```mermaid
graph TD
    subgraph "Command Option Processing"
        cmd["operate Command"] -->|parses| args["Command Arguments"]
        args -->|--model| model["AI Model Selection"]
        args -->|--voice| voice["Voice Input Mode"]
        args -->|--verbose| verbose["Verbose Output Mode"]
        args -->|--prompt| prompt["Direct Objective Input"]
        
        model & voice & verbose & prompt --> main["main() Function Call"]
    end
```

Sources: [operate/main.py:9-41]()

## Implementation Details

The `operate` command is implemented in two key files:

1. **Main Entry Point**: The `main_entry()` function in `operate/main.py` serves as the CLI entry point
2. **Setup Registration**: The entry point is registered in `setup.py`

```mermaid
flowchart TD
    subgraph "operate Command Execution Flow"
        user["User"] -->|invokes| cmd["operate Command"]
        cmd -->|executes| main_entry["main_entry() in operate/main.py"]
        main_entry -->|parses arguments| parser["ArgumentParser"]
        parser -->|validates options| args["Parsed Arguments"]
        args -->|passes to| main["main() in operate/operate.py"]
        main -->|executes with| config["Configuration:
        - Model selection
        - Voice mode
        - Verbose mode
        - Objective prompt"]
    end
```

Sources: [operate/main.py:9-52](), [setup.py:16-20]()

## Command Error Handling

The `operate` command includes basic error handling, specifically for keyboard interrupts (when a user presses Ctrl+C to terminate execution). This ensures graceful exit from the program.

```mermaid
flowchart TD
    subgraph "Error Handling Flow"
        main_entry["main_entry()"] -->|try| execute["Execute main()"]
        execute -->|success| complete["Complete Execution"]
        execute -->|KeyboardInterrupt| handle["Handle Interrupt"]
        handle -->|print message| exit["Exit Gracefully"]
    end
```

Sources: [operate/main.py:43-52]()

## Integration with System Components

The `operate` command serves as the integration point between user input and the Self-Operating Computer system's core functionality.

```mermaid
flowchart LR
    subgraph "System Integration"
        operate["operate Command"] -->|invokes| main["main() Function"]
        main -->|configures| model["Model Selection"]
        main -->|captures| screen["Screenshots"]
        main -->|controls| os["Operating System"]
        os -->|executes| actions["Mouse/Keyboard Actions"]
    end
```

Sources: [operate/main.py:9-52]()

## Usage Examples

Here are some common usage patterns for the `operate` command:

1. **Basic usage with default model**:
   ```
   operate
   ```

2. **Specifying a different AI model**:
   ```
   operate --model gpt-4o
   ```

3. **Using voice input mode**:
   ```
   operate --voice
   ```

4. **Providing an objective directly**:
   ```
   operate --prompt "Create a new text file and write 'Hello World' in it"
   ```

5. **Combining options**:
   ```
   operate --model claude-3 --verbose --prompt "Open the calculator application"
   ```

Sources: [operate/main.py:9-52]()

## Command Execution Process

When the `operate` command is invoked, it follows a specific execution process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "operate Command"
    participant Parser as "ArgumentParser"
    participant MainEntry as "main_entry()"
    participant Main as "main()"
    
    User->>CLI: operate [options]
    CLI->>MainEntry: Execute main_entry()
    MainEntry->>Parser: Create parser
    MainEntry->>Parser: Add arguments
    Parser->>MainEntry: Return parser
    MainEntry->>Parser: Parse arguments
    Parser->>MainEntry: Return parsed args
    MainEntry->>Main: Call main(args.model, args.prompt, args.voice, args.verbose)
    Main->>User: Interactive session begins
```

Sources: [operate/main.py:9-52]()

## Summary

The `operate` command serves as the primary user interface for the Self-Operating Computer system. Through its command-line options, users can configure how they want the AI to interact with their computer, which model to use, and how they want to input their objectives. The command's implementation is modular and designed to gracefully handle interruptions, making it a robust entry point for the system.

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [operate/models/prompts.py](operate/models/prompts.py)

</details>



The Prompt System is a central component of the Self-Operating Computer that provides structured guidance to AI models. It defines how instructions are crafted and delivered to the AI model to enable it to operate a computer autonomously. This page details the types of prompts used, their structure, how they're selected based on the AI model, and how they flow through the system during operation.

For information about how these prompts are used with specific models, see [Model Integration System](#2.2).

## Prompt Architecture Overview

The Prompt System serves as the interface between the user's objective and the AI model's actions. It translates high-level user goals into structured instructions that enable the AI to perceive the screen and take appropriate actions.

```mermaid
flowchart TD
    User["User Input\n(Objective)"] --> MainFunction["main function\n(operate.py)"]
    MainFunction --> PromptSystem["Prompt System\n(prompts.py)"]
    
    subgraph "Prompt System Components"
        PromptSystem --> ModelType{"Model Type\nSelection"}
        ModelType -->|"Standard\n(e.g. gpt-4o)"| StandardPrompt["SYSTEM_PROMPT_STANDARD"]
        ModelType -->|"With SOM\n(gpt-4-with-som)"| LabeledPrompt["SYSTEM_PROMPT_LABELED"]
        ModelType -->|"With OCR\n(gpt-4-with-ocr, claude-3, etc.)"| OCRPrompt["SYSTEM_PROMPT_OCR"]
        
        StandardPrompt & LabeledPrompt & OCRPrompt --> FormatPrompt["Format with:\n- OS-specific commands\n- User objective"]
        
        FormatPrompt --> FormattedPrompt["Formatted System Prompt"]
    end
    
    FormattedPrompt --> AIModel["AI Model\n(apis.py)"]
    AIModel --> UserPrompt["User Prompts\n(First message or subsequent)"]
    UserPrompt --> OperationLoop["Operation Loop\n(operate.py)"]
```

Sources: [operate/models/prompts.py:209-257](). 

## Prompt Types

The Self-Operating Computer employs three main categories of prompts:

### System Prompts

System prompts establish the context and capabilities for the AI model. They define the AI's role, available operations, and provide guidance on how to interpret the screen and execute actions.

#### Standard System Prompt

Used with models that don't require special visual processing. It provides basic instructions for operating a computer with four operation types: click, write, press, and done.

Structure:
1. Role and context definition
2. Available operations listing
3. Format instructions for response outputs
4. Examples of proper usage
5. Notes and special instructions
6. User objective

```mermaid
classDiagram
    class SYSTEM_PROMPT_STANDARD {
        +Operating system context
        +Four operations:
            -click
            -write
            -press
            -done
        +Response format instructions
        +Examples
        +Notes
        +User objective
    }
```

Sources: [operate/models/prompts.py:11-66]()

#### Labeled System Prompt

Used with Set-of-Mark (SoM) visual prompting, where UI elements on the screen are labeled with bounding boxes and identifiers (e.g., ~1, ~2). This helps the model identify clickable elements by their IDs rather than coordinates.

```mermaid
classDiagram
    class SYSTEM_PROMPT_LABELED {
        +Operating system context
        +Four operations:
            -click (with labels ~x)
            -write
            -press
            -done
        +Response format instructions
        +Examples (including label examples)
        +Notes
        +User objective
    }
```

Sources: [operate/models/prompts.py:69-128]()

#### OCR System Prompt

Used with models enhanced with Optical Character Recognition. Instead of using coordinates for clicking, the model identifies on-screen text to click.

```mermaid
classDiagram
    class SYSTEM_PROMPT_OCR {
        +Operating system context
        +Four operations:
            -click (by text)
            -write
            -press
            -done
        +Response format instructions
        +Examples (including text-based clicking)
        +Notes
        +User objective
    }
```

Sources: [operate/models/prompts.py:132-196]()

### User Prompts

User prompts are shorter prompts sent along with screenshots to guide the model's next actions. There are two types:

1. **First Message Prompt** - Used for the initial interaction, assuming the system is starting in a terminal
2. **Standard Operate Prompt** - Used for all subsequent interactions

```mermaid
classDiagram
    class UserPrompts {
        +OPERATE_FIRST_MESSAGE_PROMPT
        +OPERATE_PROMPT
    }

    class OPERATE_FIRST_MESSAGE_PROMPT {
        +Request for next action
        +Format reminder
        +Context: "You are in terminal"
    }

    class OPERATE_PROMPT {
        +Request for next action
        +Format reminder
    }

    UserPrompts --> OPERATE_FIRST_MESSAGE_PROMPT
    UserPrompts --> OPERATE_PROMPT
```

Sources: [operate/models/prompts.py:198-207]()

## Prompt Selection and Formatting Flow

The prompt system selects and formats the appropriate prompt based on the chosen AI model and operating system:

```mermaid
flowchart TD
    Start([Start]) --> GetSystemPrompt["get_system_prompt(model, objective)"]
    GetSystemPrompt --> DetectOS["Detect Operating System\n(Mac/Windows/Linux)"]
    DetectOS --> SetOSVars["Set OS-specific variables:\n- cmd_string\n- os_search_str\n- operating_system"]
    
    SetOSVars --> ModelCheck{"Check model type"}
    
    ModelCheck -->|"gpt-4-with-som"| UseSOMPrompt["Use SYSTEM_PROMPT_LABELED"]
    ModelCheck -->|"gpt-4-with-ocr\nclaud-3\nqwen-vl\no1-with-ocr"| UseOCRPrompt["Use SYSTEM_PROMPT_OCR"]
    ModelCheck -->|"Other models"| UseStandardPrompt["Use SYSTEM_PROMPT_STANDARD"]
    
    UseSOMPrompt & UseOCRPrompt & UseStandardPrompt --> FormatPrompt["Format prompt with:\n- objective\n- OS-specific variables"]
    
    FormatPrompt --> ReturnPrompt["Return formatted prompt"]
    ReturnPrompt --> End([End])
```

Sources: [operate/models/prompts.py:209-257]()

## OS-Specific Prompt Customization

Prompts are customized based on the detected operating system to ensure commands work correctly across different platforms:

| Operating System | Command Key | OS Search Shortcut | Used In |
|-----------------|-------------|-------------------|---------|
| Mac (Darwin) | "command" | ["command", "space"] | Examples and instructions |
| Windows | "ctrl" | ["win"] | Examples and instructions |
| Linux | "ctrl" | ["win"] | Examples and instructions |

Sources: [operate/models/prompts.py:215-226]()

## Response Format Enforcement

All prompts enforce a structured JSON-compatible response format for AI model outputs. This is crucial for parsing and executing the model's instructions:

```mermaid
classDiagram
    class ResponseFormat {
        <<interface>>
        +thought: string
        +operation: string
        +Additional parameters based on operation type
    }
    
    class ClickOperation {
        +thought: string
        +operation: "click"
        +x: string (standard)
        +y: string (standard)
        +label: "~x" (labeled)
        +text: string (OCR)
    }
    
    class WriteOperation {
        +thought: string
        +operation: "write" 
        +content: string
    }
    
    class PressOperation {
        +thought: string
        +operation: "press"
        +keys: string[]
    }
    
    class DoneOperation {
        +thought: string
        +operation: "done"
        +summary: string
    }
    
    ResponseFormat <|-- ClickOperation
    ResponseFormat <|-- WriteOperation
    ResponseFormat <|-- PressOperation
    ResponseFormat <|-- DoneOperation
```

Sources: [operate/models/prompts.py:16-36](), [operate/models/prompts.py:76-92](), [operate/models/prompts.py:139-154]()

## Prompt System Integration in the Operation Loop

The prompt system is integrated into the main operation loop of the Self-Operating Computer:

```mermaid
sequenceDiagram
    participant User
    participant Main as main (operate.py)
    participant PromptSystem as Prompt System
    participant AIModel as AI Model
    participant OS as Operating System
    
    User->>Main: Provide objective
    Main->>PromptSystem: get_system_prompt(model, objective)
    PromptSystem->>Main: Return formatted system prompt
    
    loop Operation Loop
        Main->>OS: Capture screenshot
        OS->>Main: Return screenshot
        
        alt First Iteration
            Main->>PromptSystem: get_user_first_message_prompt()
        else Subsequent Iterations
            Main->>PromptSystem: get_user_prompt()
        end
        
        PromptSystem->>Main: Return user prompt
        Main->>AIModel: Send system prompt, user prompt, and screenshot
        AIModel->>Main: Return JSON-formatted operation
        Main->>OS: Execute operation (click/write/press)
        
        alt Operation is "done"
            Main->>User: Complete and return summary
        end
    end
```

Sources: [operate/models/prompts.py:209-267]()

## Example Prompts and Usage

Each prompt type includes detailed examples to guide the AI model on how to perform common tasks:

1. **Common examples across all prompt types**:
   - Searching for and opening Google Chrome
   - Focusing on a browser address bar and navigating to a website

2. **Specialized examples**:
   - For SOM-labeled prompts: Clicking on labeled UI elements
   - For OCR prompts: Interacting with on-screen text

The examples guide the model on proper response formatting and demonstrate effective strategies for common tasks.

Sources: [operate/models/prompts.py:40-58](), [operate/models/prompts.py:97-120](), [operate/models/prompts.py:160-186]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [operate/__init__.py](operate/__init__.py)
- [operate/config.py](operate/config.py)
- [setup.py](setup.py)

</details>



The Configuration Management system in the Self-Operating Computer project handles the storage, validation, and retrieval of various API keys and configuration settings needed for the different AI models and services. This page documents how configurations are managed, stored persistently, and validated at runtime.

For information about the models that require these configurations, see [Supported Models](#1.2). For details on how these configurations are used in model integration, see [Model Integration System](#2.2).

## Overview

The Self-Operating Computer needs to communicate with various external AI providers such as OpenAI, Google, Anthropic, and Qwen, each requiring authentication via API keys. The Configuration Management system provides a centralized way to:

1. Store API keys securely
2. Validate that required keys are available for a given operation
3. Prompt users for missing keys and save them for future use
4. Initialize API clients with the appropriate credentials

```mermaid
flowchart TB
    User["User"] -->|"1. Initiates operation"| CLI["operate CLI"]
    CLI -->|"2. Requests validation"| Config["Config"]
    Config -->|"3. Checks for required keys"| EnvFile[".env file"]
    Config -->|"4. If key missing"| UserPrompt["API Key Prompt"]
    UserPrompt -->|"5. User provides key"| Config
    Config -->|"6. Saves new key"| EnvFile
    Config -->|"7. Initializes"| APIClients["API Clients"]
    APIClients -->|"8. Connect to"| ExternalServices["External AI Services"]

    subgraph "Configuration Management"
        Config
        EnvFile
        UserPrompt
    end
    
    subgraph "External Services"
        OpenAI["OpenAI (GPT-4o)"]
        Google["Google (Gemini)"]
        Anthropic["Anthropic (Claude)"]
        Qwen["Qwen (VL)"]
        Ollama["Ollama (Local LLaVa)"]
    end
    
    APIClients --> OpenAI
    APIClients --> Google
    APIClients --> Anthropic
    APIClients --> Qwen
    APIClients --> Ollama
```

Sources: [operate/config.py:1-187]()

## Config Class Design

The `Config` class is the central component of the configuration management system. It's implemented as a singleton to ensure that the same configuration instance is used throughout the application.

```mermaid
classDiagram
    class Config {
        -_instance: Config
        -verbose: bool
        -openai_api_key: str
        -google_api_key: str
        -anthropic_api_key: str
        -qwen_api_key: str
        -ollama_host: str
        +__new__(cls): Config
        +__init__()
        +initialize_openai(): OpenAI
        +initialize_google(): GenerativeModel
        +initialize_anthropic(): Anthropic
        +initialize_qwen(): OpenAI
        +initialize_ollama(): Client
        +validation(model, voice_mode)
        +require_api_key(key_name, key_description, is_required)
        +prompt_and_save_api_key(key_name, key_description)
        +save_api_key_to_env(key_name, key_value)
    }
```

Sources: [operate/config.py:12-187]()

### Singleton Pattern

The `Config` class implements the singleton design pattern to ensure that only one instance of the configuration exists throughout the application lifecycle. This provides consistent access to configuration data from any part of the application.

```python
def __new__(cls):
    if cls._instance is None:
        cls._instance = super(Config, cls).__new__(cls)
    return cls._instance
```

Sources: [operate/config.py:25-29]()

## API Key Management

### Storage Methods

The system uses two complementary methods to store API keys:

1. **Environment Variables**: Keys are primarily loaded from environment variables
2. **Instance Variables**: Keys are cached in instance variables as a backup
3. **.env File**: Keys are persisted to a `.env` file for future sessions

```mermaid
flowchart LR
    EnvVars["Environment Variables"]
    InstanceVars["Instance Variables"]
    EnvFile[".env File"]

    EnvVars -->|"Load on startup"| InstanceVars
    InstanceVars -->|"Save for persistence"| EnvFile
    EnvFile -->|"Load on next startup"| EnvVars
```

Sources: [operate/config.py:31-48](), [operate/config.py:183-186]()

### Key Validation and Collection

When the system runs, it validates that all required API keys are available for the selected model using the `validation()` method. If a key is missing, the user is prompted to enter it interactively.

```mermaid
flowchart TD
    Start[Start Validation] --> CheckModel{"Check which model \n is selected"}
    CheckModel -->|"GPT-4o or OCR/SOM"| ValidateOpenAI["Validate OpenAI Key"]
    CheckModel -->|"Gemini"| ValidateGoogle["Validate Google Key"]
    CheckModel -->|"Claude-3"| ValidateAnthropic["Validate Anthropic Key"]
    CheckModel -->|"Qwen-VL"| ValidateQwen["Validate Qwen Key"]
    
    ValidateOpenAI & ValidateGoogle & ValidateAnthropic & ValidateQwen --> KeyExists{"Key exists?"}
    
    KeyExists -->|"No"| PromptUser["Prompt user for key"]
    KeyExists -->|"Yes"| Continue["Continue operation"]
    
    PromptUser --> SaveKey["Save key to .env"]
    SaveKey --> ReloadEnv["Reload environment"]
    ReloadEnv --> Continue
```

Sources: [operate/config.py:131-150](), [operate/config.py:152-161](), [operate/config.py:162-182]()

## Client Initialization

The configuration system is responsible for initializing API clients for different services using the stored API keys. Each service has its own initialization method that constructs and configures the appropriate client.

| Service | Initialization Method | Client Type | Environment Variable |
|---------|----------------------|-------------|---------------------|
| OpenAI | `initialize_openai()` | `OpenAI` | `OPENAI_API_KEY` |
| Google | `initialize_google()` | `GenerativeModel` | `GOOGLE_API_KEY` |
| Anthropic | `initialize_anthropic()` | `Anthropic` | `ANTHROPIC_API_KEY` |
| Qwen | `initialize_qwen()` | `OpenAI` (custom base URL) | `QWEN_API_KEY` |
| Ollama | `initialize_ollama()` | `Client` | `OLLAMA_HOST` |

Sources: [operate/config.py:50-129]()

### OpenAI Client Initialization

The OpenAI client is initialized with the API key and optionally a custom base URL if specified in the environment.

```mermaid
flowchart TD
    Start["initialize_openai()"] --> HasCachedKey{"Has cached key?"}
    HasCachedKey -->|"Yes"| UseCachedKey["Use cached openai_api_key"]
    HasCachedKey -->|"No"| GetFromEnv["Get key from environment"]
    
    UseCachedKey & GetFromEnv --> CreateClient["Create OpenAI client"]
    CreateClient --> CheckBaseURL{"Custom base URL?"}
    CheckBaseURL -->|"Yes"| SetCustomURL["Set custom base URL"]
    CheckBaseURL -->|"No"| UseDefaultURL["Use default URL"]
    
    SetCustomURL & UseDefaultURL --> ReturnClient["Return client"]
```

Sources: [operate/config.py:50-70]()

### Custom Service Clients

For services like Qwen that use the OpenAI-compatible API but require a different base URL, the system provides specialized initialization methods.

```mermaid
flowchart TD
    Start["initialize_qwen()"] --> HasCachedKey{"Has cached key?"}
    HasCachedKey -->|"Yes"| UseCachedKey["Use cached qwen_api_key"]
    HasCachedKey -->|"No"| GetFromEnv["Get key from environment"]
    
    UseCachedKey & GetFromEnv --> CreateClient["Create OpenAI client with\ncustom base URL"]
    CreateClient --> SetBaseURL["Set base URL to Qwen API endpoint"]
    SetBaseURL --> ReturnClient["Return client"]
```

Sources: [operate/config.py:72-93]()

## Interactive API Key Collection

When a required API key is missing, the system prompts the user to enter it through an interactive dialog. This ensures a smooth user experience without requiring manual configuration file editing.

```mermaid
sequenceDiagram
    participant User
    participant Config as Config System
    participant Dialog as Input Dialog
    participant EnvFile as .env File
    
    Config->>Config: require_api_key(key_name, description, is_required)
    Config->>Dialog: Create input dialog
    Dialog->>User: Display prompt for API key
    User->>Dialog: Enter API key
    Dialog->>Config: Return key value
    Config->>Config: Store key in instance variable
    Config->>EnvFile: save_api_key_to_env(key_name, key_value)
    Config->>Config: Reload environment variables
```

Sources: [operate/config.py:162-186]()

## CLI Integration

The configuration management system is integrated with the command-line interface through the validation step performed when the `operate` command is executed. This ensures that all necessary API keys are available before attempting to perform operations.

```mermaid
flowchart TD
    Start["operate command"] --> ParseArgs["Parse arguments"]
    ParseArgs --> ExtractModel["Extract model parameter"]
    ExtractModel --> ValidateConfig["Config.validation(model, voice_mode)"]
    ValidateConfig --> RequiredKeysPresent{"Required keys\npresent?"}
    
    RequiredKeysPresent -->|"No"| PromptKeys["Prompt for missing keys"]
    RequiredKeysPresent -->|"Yes"| ContinueOperation["Continue with operation"]
    
    PromptKeys --> SaveKeys["Save keys to .env"]
    SaveKeys --> ContinueOperation
```

Sources: [operate/config.py:131-150](), [setup.py:16-20]()

## Environment File Structure

The configuration system manages a `.env` file that persists API keys across sessions. New keys are appended to this file when provided by the user.

Example `.env` file structure:
```
OPENAI_API_KEY='sk-...'
GOOGLE_API_KEY='...'
ANTHROPIC_API_KEY='sk-ant-...'
QWEN_API_KEY='...'
OLLAMA_HOST='http://localhost:11434'
```

Sources: [operate/config.py:183-186]()

## Best Practices and Security Considerations

When working with the configuration management system:

1. Never commit the `.env` file to version control
2. Use environment variables for CI/CD pipelines
3. If extending the `Config` class with new API keys, follow the existing pattern:
   - Add an instance variable
   - Add a validation check
   - Add an initialization method
   - Update the prompt mechanism

The configuration system provides a secure way to handle API keys by:
- Not exposing keys in logs (unless verbose mode is enabled)
- Using user dialogs for interactive collection
- Persisting keys only on the local machine

Sources: [operate/config.py:11-186]()

---

# Page: Computer Interaction

# Computer Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [operate/models/__init__.py](operate/models/__init__.py)
- [operate/models/weights/best.pt](operate/models/weights/best.pt)
- [operate/operate.py](operate/operate.py)
- [operate/utils/misc.py](operate/utils/misc.py)
- [operate/utils/operating_system.py](operate/utils/operating_system.py)

</details>



This document details how the Self-Operating Computer framework interacts with the underlying operating system to control the computer using programmatic mouse and keyboard actions. It covers the core functionality that translates AI model decisions into actual computer operations.

For information about how screenshots are captured and processed for AI models, see [Screenshot System](#4.1).

## Overview of Computer Interaction System

The computer interaction system is responsible for executing the operations determined by the AI model. These operations include mouse clicks, keyboard typing, and key presses. The primary component facilitating these interactions is the `OperatingSystem` class.

```mermaid
graph TD
    subgraph "AI Decision Flow"
        A["get_next_action()"] --> B["operations list"]
        B --> C["operate() function"]
    end
    
    subgraph "Computer Interaction"
        C --> D{"Operation Type"}
        D -->|"click"| E["OperatingSystem.mouse()"]
        D -->|"write"| F["OperatingSystem.write()"]
        D -->|"press/hotkey"| G["OperatingSystem.press()"]
        D -->|"done"| H["Objective Complete"]
        
        E --> I["click_at_percentage()"]
        I --> J["pyautogui.click()"]
        F --> K["pyautogui.write()"]
        G --> L["pyautogui.keyDown()/keyUp()"]
    end
```

Sources: [operate/operate.py:134-187](), [operate/utils/operating_system.py:9-64]()

## OperatingSystem Class

The `OperatingSystem` class serves as the interface between the Self-Operating Computer and the physical input devices. It leverages the `pyautogui` library to programmatically control the mouse and keyboard.

```mermaid
classDiagram
    class OperatingSystem {
        +write(content)
        +press(keys)
        +mouse(click_detail)
        -click_at_percentage(x_percentage, y_percentage, duration, circle_radius, circle_duration)
    }
    
    class PyAutoGUI {
        +write()
        +keyDown()
        +keyUp()
        +moveTo()
        +click()
        +size()
    }
    
    OperatingSystem --> PyAutoGUI : uses
```

Sources: [operate/utils/operating_system.py:9-64]()

### Key Methods

#### write() Method

The `write()` method simulates typing text on the keyboard:

```python
def write(self, content):
    content = content.replace("\\n", "\n")
    for char in content:
        pyautogui.write(char)
```

This method:
1. Replaces `\\n` escape sequences with actual newline characters
2. Types each character individually using `pyautogui.write()`

Sources: [operate/utils/operating_system.py:10-16]()

#### press() Method

The `press()` method simulates pressing keyboard keys, including modifier keys (e.g., Ctrl, Alt) for keyboard shortcuts:

```python
def press(self, keys):
    for key in keys:
        pyautogui.keyDown(key)
    time.sleep(0.1)
    for key in keys:
        pyautogui.keyUp(key)
```

This method:
1. Presses down all specified keys in sequence
2. Holds them for a brief moment (0.1 seconds)
3. Releases all keys in sequence

This approach allows the system to execute complex keyboard shortcuts like `Ctrl+C` or `Alt+Tab`.

Sources: [operate/utils/operating_system.py:18-26]()

#### mouse() Method

The `mouse()` method handles mouse interactions by converting percentage-based coordinates to actual screen positions:

```python
def mouse(self, click_detail):
    x = convert_percent_to_decimal(click_detail.get("x"))
    y = convert_percent_to_decimal(click_detail.get("y"))
    
    if click_detail and isinstance(x, float) and isinstance(y, float):
        self.click_at_percentage(x, y)
```

This method:
1. Extracts x and y coordinates from the `click_detail` dictionary
2. Converts them from percentage format to decimal values
3. Calls `click_at_percentage()` to perform the actual click

Sources: [operate/utils/operating_system.py:28-37]()

#### click_at_percentage() Method

The `click_at_percentage()` method converts percentage-based screen coordinates into pixel coordinates and performs a click:

```python
def click_at_percentage(self, x_percentage, y_percentage, duration=0.2, 
                        circle_radius=50, circle_duration=0.5):
    screen_width, screen_height = pyautogui.size()
    x_pixel = int(screen_width * float(x_percentage))
    y_pixel = int(screen_height * float(y_percentage))
    
    # Move to position
    pyautogui.moveTo(x_pixel, y_pixel, duration=duration)
    
    # Create visual circle animation
    start_time = time.time()
    while time.time() - start_time < circle_duration:
        angle = ((time.time() - start_time) / circle_duration) * 2 * math.pi
        x = x_pixel + math.cos(angle) * circle_radius
        y = y_pixel + math.sin(angle) * circle_radius
        pyautogui.moveTo(x, y, duration=0.1)
    
    # Perform click
    pyautogui.click(x_pixel, y_pixel)
```

This method:
1. Gets the screen dimensions
2. Converts percentage coordinates to actual pixel coordinates
3. Moves the cursor to the target position
4. Creates a visual circle animation around the target (for visual feedback)
5. Finally performs the click at the target coordinates

Sources: [operate/utils/operating_system.py:39-63]()

## Operation Processing Flow

The `operate()` function in `operate.py` is responsible for processing the operations returned by the AI model and executing them through the `OperatingSystem` class.

```mermaid
flowchart TD
    A["operate() function"] --> B["Iterate through operations"]
    B --> C{"Operation type?"}
    
    C -->|"press/hotkey"| D["Extract keys"]
    D --> E["operating_system.press(keys)"]
    
    C -->|"write"| F["Extract content"]
    F --> G["operating_system.write(content)"]
    
    C -->|"click"| H["Extract x,y coordinates"]
    H --> I["operating_system.mouse(click_detail)"]
    
    C -->|"done"| J["Print completion message"]
    J --> K["Return True to exit loop"]
    
    C -->|"unknown"| L["Print error message"]
    L --> M["Return True to exit loop"]
    
    E & G & I --> N["Print thought and action feedback"]
    N --> O["Continue to next operation"]
```

Sources: [operate/operate.py:134-187]()

### Operation Structure

Each operation returned by the AI model is a dictionary with the following structure:

| Field | Description | Example |
|-------|-------------|---------|
| `operation` | Type of operation to perform | `"click"`, `"write"`, `"press"`, `"hotkey"`, `"done"` |
| `thought` | AI's reasoning for the operation | `"I need to click the Save button"` |
| `keys` | List of keys to press (for `press`/`hotkey` operations) | `["ctrl", "s"]` |
| `content` | Text to type (for `write` operations) | `"Hello, world!"` |
| `x`, `y` | Screen coordinates as percentages (for `click` operations) | `"0.5"`, `"0.7"` |
| `summary` | Summary of completed task (for `done` operations) | `"Successfully saved the document"` |

Sources: [operate/operate.py:134-187]()

## Coordinate System

The Self-Operating Computer uses a percentage-based coordinate system for mouse interactions rather than absolute pixel coordinates. This makes the system more adaptable to different screen resolutions.

```mermaid
graph TD
    subgraph "Coordinate Conversion Process"
        A["AI identifies target at (50%, 70%)"] --> B["mouse() method receives coordinates"]
        B --> C["convert_percent_to_decimal() converts strings to floats"]
        C --> D["click_at_percentage() calculates pixel coordinates"]
        D --> E["pyautogui performs click at actual screen position"]
    end
```

For example, if the AI model identifies a button at coordinates (50%, 70%) on a 1920×1080 screen:
1. These percentages are converted to decimal values (0.5, 0.7)
2. The actual pixel coordinates are calculated as (960, 756)
3. The cursor moves to these coordinates and performs a click

Sources: [operate/utils/operating_system.py:28-63](), [operate/utils/misc.py:5-14]()

## Integration with Main Execution Flow

The computer interaction system is integrated into the main execution flow of the Self-Operating Computer through the `operate()` function, which is called within the main loop in the `main()` function.

```mermaid
sequenceDiagram
    participant M as "main() function"
    participant GA as "get_next_action()"
    participant O as "operate()"
    participant OS as "OperatingSystem"
    participant P as "pyautogui"
    
    M->>GA: Get next action from AI model
    GA->>M: Return operations list
    M->>O: Process operations list
    
    loop For each operation
        O->>O: Determine operation type
        
        alt click operation
            O->>OS: mouse(click_detail)
            OS->>OS: click_at_percentage()
            OS->>P: moveTo() and click()
        else write operation
            O->>OS: write(content)
            OS->>P: write()
        else press operation
            O->>OS: press(keys)
            OS->>P: keyDown() and keyUp()
        else done operation
            O->>M: Return True (task complete)
        end
        
        O->>O: Print feedback
    end
    
    O->>M: Return False (continue loop)
```

Sources: [operate/operate.py:33-187]()

## Error Handling

The computer interaction system includes basic error handling to prevent crashes when interactions fail. Each method in the `OperatingSystem` class is wrapped in try-except blocks that catch exceptions and print error messages without terminating the program.

Sources: [operate/utils/operating_system.py:10-63]()

---

# Page: Visual Processing Components

# Visual Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [operate/utils/label.py](operate/utils/label.py)
- [operate/utils/ocr.py](operate/utils/ocr.py)
- [operate/utils/screenshot.py](operate/utils/screenshot.py)

</details>



This page documents the components responsible for visual understanding and processing in the Self-Operating Computer system. These components enable AI models to perceive and interpret screen contents for effective computer operation. For information about how the system interacts with the computer through mouse and keyboard actions, see [Computer Interaction](#3.4).

## Overview

The Visual Processing Components form the "eyes" of the Self-Operating Computer, allowing AI models to understand what's on screen and make informed decisions. The system employs three main visual processing techniques:

1. Screenshot Capture - Captures the current state of the screen
2. Optical Character Recognition (OCR) - Extracts and locates text from screenshots
3. Object Detection with YOLO - Identifies and labels UI elements for interaction

```mermaid
flowchart TB
    subgraph "Visual Processing Pipeline"
        direction TB
        Screenshot["Screenshot Capture\n(capture_screen_with_cursor)"] --> ImageProcessing["Image Processing\n(compress_screenshot)"]
        
        ImageProcessing --> OCRProcessing["OCR Processing\n(get_text_element, get_text_coordinates)"]
        ImageProcessing --> YOLOProcessing["YOLO Object Detection\n(add_labels, get_label_coordinates)"]
        
        OCRProcessing --> TextCoordinates["Text Element Coordinates"]
        YOLOProcessing --> UIElementCoordinates["UI Element Coordinates"]
        
        TextCoordinates --> AIModel["AI Model Input"]
        UIElementCoordinates --> AIModel
    end
```

Sources: [operate/utils/screenshot.py:11-27](). [operate/utils/ocr.py:10-100](). [operate/utils/label.py:29-161]().

## Screenshot System

The Screenshot System captures the current state of the screen across different operating systems, providing the foundational visual input for AI analysis.

### Cross-Platform Screenshot Capture

```mermaid
flowchart TD
    capture["capture_screen_with_cursor()"] --> platformCheck{"Platform Check"}
    platformCheck -->|"Windows"| pyautogui["pyautogui.screenshot()"]
    platformCheck -->|"Linux"| xlib["Xlib.display + ImageGrab"]
    platformCheck -->|"macOS"| screencapture["screencapture -C utility"]
    
    pyautogui --> save["Save screenshot"]
    xlib --> save
    screencapture --> save
    
    save --> compress["compress_screenshot()"]
    compress --> jpegConversion["Convert to JPEG with\noptimal quality"]
```

The system handles platform-specific screenshot capture:
- **Windows**: Uses `pyautogui.screenshot()`
- **Linux**: Uses Xlib display and ImageGrab
- **macOS**: Uses the native `screencapture` utility with cursor included

### Image Compression

The `compress_screenshot` function optimizes screenshot file size by:
1. Checking for alpha channels (transparency)
2. Converting transparent images to RGB with white background
3. Saving as JPEG with optimized quality

This compression is essential for efficient transmission to AI models, particularly for models with token or input size limitations.

Sources: [operate/utils/screenshot.py:1-42]().

## OCR Integration

The OCR Integration identifies and locates text elements on the screen, enabling precise interaction with text-based UI elements.

### Text Element Detection and Localization

```mermaid
flowchart TB
    subgraph "OCR Processing Workflow"
        OCRResult["OCR Result"] --> TextSearch["get_text_element()\nSearch for text match"]
        TextSearch -->|"Text found"| DrawBoundingBox["Draw bounding box\n(for debugging)"]
        
        DrawBoundingBox --> GetCoordinates["get_text_coordinates()\nCalculate element position"]
        GetCoordinates --> ConvertToPercentages["Convert coordinates to\nscreen percentage"]
        
        ConvertToPercentages --> ReturnCoordinates["Return {x,y} position\nfor interaction"]
    end
```

The OCR system provides two core functions:

1. **`get_text_element`**: Locates a specific text on screen
   - Inputs: OCR results, search text, and image path
   - Outputs: Index of the matching text element
   - Debugging: Optionally draws bounding boxes (blue for all text, red for matches)

2. **`get_text_coordinates`**: Converts text position to screen coordinates
   - Calculates the center point of the text bounding box
   - Returns the position as percentages of screen dimensions (x, y)
   - Format suitable for mouse/keyboard interaction

The percentage-based coordinate system ensures that the system works correctly regardless of screen resolution.

Sources: [operate/utils/ocr.py:10-100]().

## YOLO and Set-of-Mark (SoM) Prompting

The YOLO integration with Set-of-Mark (SoM) prompting enhances visual understanding beyond text recognition, enabling interaction with various UI elements.

### Element Detection and Labeling Process

```mermaid
flowchart TB
    subgraph "YOLO and SoM Processing"
        Screenshot["Base64 Screenshot"] --> YOLOModel["YOLO Model Detection"]
        
        YOLOModel --> BoundingBoxes["UI Element Bounding Boxes"]
        BoundingBoxes --> FilterOverlaps["Filter Overlapping Elements"]
        
        FilterOverlaps --> LabelElements["Label Elements with ~N Format"]
        LabelElements --> SaveImages["Save Original, Labeled,\nand Debug Images"]
        
        SaveImages --> CoordinateMap["Build Label-Coordinate Map"]
        CoordinateMap --> ReturnLabeledImage["Return Labeled Image\nand Coordinate Map"]
    end
```

The Set-of-Mark system works as follows:

1. **Object Detection**: The YOLO model identifies UI elements (buttons, fields, icons)
2. **Labeling**: Each unique element receives a label in the format "~N" (e.g., "~0", "~1")
3. **Coordinate Mapping**: The system creates a map of labels to screen coordinates
4. **Visual Feedback**: 
   - Labeled image shows elements with "~N" notation
   - Debug image shows additional detection details

### Coordinate Calculation

The `get_click_position_in_percent` function:
1. Calculates the center point of each detected element
2. Converts coordinates to percentages of screen dimensions
3. Returns a format suitable for mouse interaction

This system allows the AI to refer to UI elements by their labels (e.g., "click ~3") rather than describing their visual appearance or position.

Sources: [operate/utils/label.py:10-161]().

## Integration with AI Model Workflow

The following diagram illustrates how visual processing components integrate with the broader Self-Operating Computer system:

```mermaid
sequenceDiagram
    participant MainLoop as "Main Loop (operate.py)"
    participant Screenshot as "Screenshot System"
    participant VisionProcessor as "Vision Processing"
    participant AIModel as "AI Model"
    participant OS as "Operating System"
    
    MainLoop->>Screenshot: Capture screenshot
    Screenshot->>VisionProcessor: Process image
    
    alt OCR Mode
        VisionProcessor->>VisionProcessor: Apply OCR
    else SoM Mode
        VisionProcessor->>VisionProcessor: Apply YOLO + labeling
    end
    
    VisionProcessor->>AIModel: Enhanced screenshot + coordinates
    AIModel->>MainLoop: Action recommendation
    MainLoop->>OS: Execute action
```

The Visual Processing Components serve as the critical bridge between the physical screen and the AI's understanding of it. By combining screenshot capture with OCR and object detection, the system enables AI models to "see" the screen in a structured way that supports accurate decision-making and precise interaction.

Sources: [operate/utils/screenshot.py:1-42](). [operate/utils/ocr.py:10-100](). [operate/utils/label.py:10-161]().

## Visual Processing Selection by Model

Different AI models in the Self-Operating Computer utilize different visual processing methods based on their capabilities:

| Model | OCR Used | YOLO SoM Used | Notes |
|-------|----------|---------------|-------|
| GPT-4o | No | No | Uses raw images |
| GPT-4o with OCR | Yes | No | Text-enhanced understanding |
| GPT-4o with SoM | No | Yes | UI element labeling |
| O1 with OCR | Yes | No | Text-enhanced understanding |
| Claude 3 with OCR | Yes | No | Text-enhanced understanding |
| Qwen-VL with OCR | Yes | No | Text-enhanced understanding |
| Gemini Pro Vision | No | No | Uses raw images |
| LLaVA | No | No | Uses raw images (local model) |

The integration of these visual processing components enables the Self-Operating Computer to provide AI models with enhanced perception capabilities, allowing them to function effectively when operating real computer interfaces.

Sources: [operate/utils/screenshot.py:1-42](). [operate/utils/ocr.py:10-100](). [operate/utils/label.py:10-161]().

---

# Page: Screenshot System

# Screenshot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/models/apis.py](operate/models/apis.py)
- [operate/utils/screenshot.py](operate/utils/screenshot.py)

</details>



The Screenshot System is a core component of the Self-Operating Computer that enables AI models to visually perceive the computer's screen. This system is responsible for capturing, processing, and delivering screenshots to the AI models, which then analyze the screen content to determine the next actions to take.

For information about how screenshots are enhanced with OCR capabilities, see [OCR Integration](#4.2). For details on object detection and Set-of-Mark (SoM) prompting, see [YOLO and Set-of-Mark (SoM) Prompting](#4.3).

## Overview

The Screenshot System provides the "eyes" for the Self-Operating Computer, allowing AI models to see what's on screen and make informed decisions about how to interact with graphical user interfaces. The system supports cross-platform screenshot capture, image compression, and integration with various AI models.

Sources: [operate/utils/screenshot.py:1-43]()

## Architecture

The Screenshot System consists of several interconnected components that work together to capture and process screenshots for AI analysis.

### Screenshot System Components

```mermaid
flowchart TD
    subgraph "Screenshot System"
        capture["capture_screen_with_cursor()"]
        compress["compress_screenshot()"]
        storage["screenshots/ directory"]
    end

    subgraph "Platform Specific Capture"
        windows["pyautogui.screenshot()"]
        linux["Xlib + ImageGrab"]
        macos["screencapture utility"]
    end

    subgraph "AI Model Processing"
        ocr["OCR Processing"]
        yolo["YOLO Object Detection"]
        base64["Base64 Encoding"]
    end

    model["AI Model"]
    
    capture --> windows
    capture --> linux
    capture --> macos
    
    capture --> storage
    storage --> compress
    
    storage --> base64
    base64 --> model
    
    storage --> ocr
    storage --> yolo
    ocr --> model
    yolo --> model
```

Sources: [operate/utils/screenshot.py:11-28](), [operate/utils/screenshot.py:30-43](), [operate/models/apis.py:71-77](), [operate/models/apis.py:149-162]()

## Cross-Platform Screenshot Capture

The Screenshot System supports multiple platforms through platform-specific implementation details:

```mermaid
flowchart LR
    start["capture_screen_with_cursor()"]
    platform{"Platform Detection"}
    windows["Windows: pyautogui.screenshot()"]
    linux["Linux: Xlib.display + ImageGrab"]
    macos["macOS: subprocess.run('screencapture')"]
    unsupported["Print Unsupported Message"]
    save["Save to File Path"]
    
    start --> platform
    platform -->|"Windows"| windows
    platform -->|"Linux"| linux
    platform -->|"Darwin"| macos
    platform -->|"Other"| unsupported
    
    windows --> save
    linux --> save
    macos --> save
```

Sources: [operate/utils/screenshot.py:11-28]()

## Screenshot Capture and Processing Flow

The following diagram illustrates how screenshots are captured, processed, and used in the Self-Operating Computer system:

```mermaid
sequenceDiagram
    participant Main as "Main Loop"
    participant Screenshot as "Screenshot System"
    participant Processing as "Image Processing"
    participant AI as "AI Model"
    participant OS as "Operating System"
    
    Main->>Screenshot: capture_screen_with_cursor()
    Screenshot->>Screenshot: Platform-specific capture
    Screenshot->>Main: Return saved screenshot path
    
    alt Compression required
        Main->>Processing: compress_screenshot()
        Processing->>Processing: Convert to JPEG
        Processing->>Main: Return compressed image path
    end
    
    Main->>Processing: Encode as base64
    
    alt OCR-enabled model
        Main->>Processing: Process with OCR
    else SoM-enabled model
        Main->>Processing: Process with YOLO
    end
    
    Main->>AI: Send screenshot + prompt
    AI->>Main: Return next operations
    
    Main->>OS: Execute operation (click/type/press)
    OS->>Main: Operation result
```

Sources: [operate/models/apis.py:65-139](), [operate/models/apis.py:311-421](), [operate/models/apis.py:537-678]()

## Screenshot Image Compression

To optimize performance and reduce bandwidth usage, the Screenshot System includes functionality to compress screenshots:

```mermaid
flowchart TD
    start["compress_screenshot()"]
    open["Open raw screenshot image"]
    check{"Has alpha channel?"}
    createBackground["Create white background"]
    pasteImage["Paste image with alpha mask"]
    convert["Convert to RGB"]
    save["Save as JPEG (quality=85)"]
    
    start --> open
    open --> check
    check -->|"Yes"| createBackground
    check -->|"No"| convert
    createBackground --> pasteImage
    pasteImage --> save
    convert --> save
```

Sources: [operate/utils/screenshot.py:30-43]()

## Integration with AI Models

The Screenshot System integrates with various AI models, each with its specific way of processing screenshots:

| Model | Screenshot Processing | Integration Function |
|-------|----------------------|---------------------|
| GPT-4o | Base64 encoding | `call_gpt_4o()` |
| Qwen-VL | Compression + OCR | `call_qwen_vl_with_ocr()` |
| GPT-4 with SoM | YOLO labeling | `call_gpt_4o_labeled()` |
| GPT-4 with OCR | OCR processing | `call_gpt_4o_with_ocr()` |
| O1 with OCR | OCR processing | `call_o1_with_ocr()` |
| Gemini Pro Vision | Base64 encoding | `call_gemini_pro_vision()` |
| LLaVa | File path reference | `call_ollama_llava()` |
| Claude 3 | Resizing + Base64 | `call_claude_3_with_ocr()` |

Sources: [operate/models/apis.py:34-62](), [operate/models/apis.py:142-257](), [operate/models/apis.py:259-308](), [operate/models/apis.py:311-421](), [operate/models/apis.py:424-534](), [operate/models/apis.py:537-678](), [operate/models/apis.py:681-756](), [operate/models/apis.py:759-951]()

## Screenshot Capture Implementation

The `capture_screen_with_cursor` function is the primary entry point for the Screenshot System:

```python
def capture_screen_with_cursor(file_path):
    user_platform = platform.system()

    if user_platform == "Windows":
        screenshot = pyautogui.screenshot()
        screenshot.save(file_path)
    elif user_platform == "Linux":
        # Use xlib to prevent scrot dependency for Linux
        screen = Xlib.display.Display().screen()
        size = screen.width_in_pixels, screen.height_in_pixels
        screenshot = ImageGrab.grab(bbox=(0, 0, size[0], size[1]))
        screenshot.save(file_path)
    elif user_platform == "Darwin":  # (Mac OS)
        # Use the screencapture utility to capture the screen with the cursor
        subprocess.run(["screencapture", "-C", file_path])
    else:
        print(f"The platform you're using ({user_platform}) is not currently supported")
```

Key points about this implementation:
- Windows uses PyAutoGUI's screenshot functionality
- Linux uses Xlib and ImageGrab to capture the screen
- macOS uses the built-in screencapture utility with the -C flag to include the cursor
- All methods save the screenshot to the specified file path

Sources: [operate/utils/screenshot.py:11-28]()

## Screenshot Usage in the System Loop

```mermaid
flowchart TD
    start([User starts operate]) --> main["main function"]
    main --> loop["Main Loop"]
    
    subgraph "Model Integration"
        getNextAction["get_next_action()"]
        getNextAction --> modelSelect{"Select model"}
        modelSelect -->|"gpt-4o"| gpt4["call_gpt_4o()"]
        modelSelect -->|"gpt-4-with-ocr"| gpt4ocr["call_gpt_4o_with_ocr()"]
        modelSelect -->|"gpt-4-with-som"| gpt4som["call_gpt_4o_labeled()"]
        modelSelect -->|"gemini-pro-vision"| gemini["call_gemini_pro_vision()"]
        modelSelect -->|"claude-3"| claude["call_claude_3_with_ocr()"]
        modelSelect -->|"qwen-vl"| qwen["call_qwen_vl_with_ocr()"]
        modelSelect -->|"llava"| llava["call_ollama_llava()"]
        
        gpt4 & gpt4ocr & gpt4som & gemini & claude & qwen & llava --> captureScreen["capture_screen_with_cursor()"]
        captureScreen --> processScreen{"Process screenshot?"}
        processScreen -->|"No"| encodeBase64["Encode as base64"]
        processScreen -->|"Yes (compress)"| compressImg["compress_screenshot()"]
        processScreen -->|"Yes (OCR)"| ocrProcess["OCR Processing"]
        processScreen -->|"Yes (YOLO)"| yoloProcess["YOLO Object Detection"]
        
        compressImg --> encodeBase64
        ocrProcess & yoloProcess --> encodeBase64
        
        encodeBase64 --> sendToAI["Send to AI model"]
        sendToAI --> getOperation["Get next operation"]
    end
    
    loop --> getNextAction
    getOperation --> execute["Execute operation"]
    execute --> check{"Operation done?"}
    check -->|"No"| loop
    check -->|"Yes"| end([Task complete])
```

Sources: [operate/models/apis.py:34-62](), [operate/models/apis.py:71-77](), [evaluate.py:88-116]()

## Screenshot System in Evaluation

The Screenshot System also plays a crucial role in the evaluation process, where final screenshots are analyzed to determine if tasks have been completed successfully:

```mermaid
flowchart TD
    start["evaluate_final_screenshot()"]
    open["Open screenshot from screenshots/screenshot.png"]
    encode["Encode as base64"]
    createPrompt["Create evaluation prompt"]
    sendToGPT["Send to GPT-4o"]
    parseResponse["Parse evaluation response"]
    returnResult["Return success/failure"]
    
    start --> open
    open --> encode
    encode --> createPrompt
    createPrompt --> sendToGPT
    sendToGPT --> parseResponse
    parseResponse --> returnResult
```

Sources: [evaluate.py:88-116](), [evaluate.py:119-133]()

## Error Handling and Fallbacks

The Screenshot System includes robust error handling to ensure that even if the preferred screenshot method fails, the system can continue operation:

1. If a model-specific screenshot processing method fails (e.g., OCR fails to find text), the system will fall back to the base GPT-4o integration
2. Platform-specific capture methods have appropriate error handling
3. Image compression handles both images with and without alpha channels

Sources: [operate/models/apis.py:414-421](), [operate/models/apis.py:671-678](), [operate/utils/screenshot.py:30-43]()

## Best Practices for Screenshot System Extensions

When extending the Screenshot System:

1. Maintain platform-independence by adding appropriate platform-specific implementations
2. Consider performance implications, especially with large or high-resolution screenshots
3. Ensure proper error handling and fallback mechanisms
4. When adding new AI model integrations, follow existing patterns for screenshot processing

---

# Page: OCR Integration

# OCR Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/models/apis.py](operate/models/apis.py)
- [operate/utils/ocr.py](operate/utils/ocr.py)

</details>



This document describes the Optical Character Recognition (OCR) integration within the Self-Operating Computer system. OCR enables AI models to accurately identify and interact with text elements displayed on screen, significantly improving the system's ability to navigate and operate user interfaces.

For information about other visual processing technologies such as YOLO object detection, see [YOLO and Set-of-Mark (SoM) Prompting](#4.3).

## 1. OCR System Overview

OCR integration serves as a bridge between AI model vision capabilities and precise screen interaction. When an AI model identifies text to click on, the OCR system locates its exact coordinates, allowing for accurate mouse positioning.

```mermaid
flowchart TD
    subgraph "OCR Integration System"
        Screenshot["Screenshot Capture"] --> OCRProcess["OCR Processing"]
        OCRProcess --> TextDetection["Text Detection"]
        TextDetection --> CoordinateCalculation["Coordinate Calculation"]
        CoordinateCalculation --> ActionExecution["Action Execution"]
    end
    
    subgraph "AI Model Integration"
        ModelRequest["Model Request"] --> Screenshot
        CoordinateCalculation --> ModelResponse["Model Response with Coordinates"]
    end
    
    ActionExecution --> ComputerInteraction["Computer Interaction System"]
```

Sources: [operate/utils/ocr.py:1-100](), [operate/models/apis.py:311-412]()

## 2. Core OCR Components

The Self-Operating Computer implements OCR functionality through the EasyOCR library, with two primary utility functions handling the text detection and coordinate calculation.

### 2.1 Text Element Detection

The `get_text_element` function processes OCR results to find specific text elements on screen:

```mermaid
flowchart LR
    OCRResults["OCR Results"] --> TextSearch["get_text_element()"]
    SearchText["Search Text"] --> TextSearch
    TextSearch --> |"If Found"| ElementIndex["Element Index"]
    TextSearch --> |"Not Found"| Exception["Exception"]
    
    subgraph "Debug Mode Only"
        TextSearch --> DrawBoundingBoxes["Draw Bounding Boxes"]
        DrawBoundingBoxes --> SaveOCRImage["Save OCR Debug Image"]
    end
```

This function:
1. Searches for specified text in OCR results
2. Returns the index of the matching text element
3. In verbose mode, draws bounding boxes around detected text for debugging

Sources: [operate/utils/ocr.py:10-63]()

### 2.2 Coordinate Calculation

The `get_text_coordinates` function calculates the precise screen coordinates for identified text:

```mermaid
flowchart TD
    ElementIndex["Element Index"] --> GetCoordinates["get_text_coordinates()"]
    ImagePath["Image Path"] --> GetCoordinates
    GetCoordinates --> BoundingBox["Extract Bounding Box"]
    BoundingBox --> CenterCalculation["Calculate Center Point"]
    CenterCalculation --> ScreenDimensions["Get Screen Dimensions"]
    ScreenDimensions --> PercentageConversion["Convert to Screen Percentages"]
    PercentageConversion --> Coordinates["x,y Coordinates"]
```

This function:
1. Retrieves the bounding box for the text element
2. Calculates the center point of the bounding box
3. Converts the coordinates to percentages relative to screen dimensions
4. Returns the coordinates as a dictionary with `x` and `y` values

Sources: [operate/utils/ocr.py:66-100]()

## 3. Model Integration with OCR

The Self-Operating Computer integrates OCR with multiple AI models to improve text interaction accuracy. The primary implementations are:

### 3.1 OCR-Enabled Model Handlers

```mermaid
graph TD
    GetNextAction["get_next_action()"] -->|"model selection"| ModelOptions{"Model Selection"}
    
    ModelOptions -->|"gpt-4-with-ocr"| GPT4OCR["call_gpt_4o_with_ocr()"]
    ModelOptions -->|"o1-with-ocr"| O1OCR["call_o1_with_ocr()"]
    ModelOptions -->|"claude-3"| Claude3OCR["call_claude_3_with_ocr()"]
    ModelOptions -->|"qwen-vl"| QwenOCR["call_qwen_vl_with_ocr()"]
    
    subgraph "OCR Processing Pipeline"
        ScreenCapture["Capture Screenshot"] --> AIAnalysis["AI Analysis"]
        AIAnalysis --> JSONParsing["Parse JSON Response"]
        JSONParsing --> ClickOperation{"Operation Type?"}
        ClickOperation -->|"click"| OCRProcessor["OCR Processor"]
        ClickOperation -->|"other"| DirectExecution["Direct Execution"]
        
        OCRProcessor --> EasyOCR["EasyOCR Reader"]
        EasyOCR --> GetTextElement["get_text_element()"]
        GetTextElement --> GetTextCoordinates["get_text_coordinates()"]
        GetTextCoordinates --> EnhancedOperation["Enhanced Operation"]
        
        EnhancedOperation --> ActionReturn["Return Action"]
        DirectExecution --> ActionReturn
    end
    
    GPT4OCR & O1OCR & Claude3OCR & QwenOCR --> ScreenCapture
```

Sources: [operate/models/apis.py:34-62](), [operate/models/apis.py:311-412](), [operate/models/apis.py:424-526](), [operate/models/apis.py:142-257](), [operate/models/apis.py:759-951]()

## 4. OCR Processing Workflow

The OCR integration follows a consistent workflow across different model handlers:

### 4.1 Core OCR Workflow

```mermaid
sequenceDiagram
    participant User
    participant AI as AI Model
    participant OCR as OCR System
    participant OS as Operating System
    
    User->>AI: Provide objective
    AI->>OS: Request screenshot
    OS->>AI: Return screenshot
    AI->>AI: Analyze screenshot
    AI->>AI: Identify text to click
    AI->>OCR: Send text query
    OCR->>OCR: Process screenshot with EasyOCR
    OCR->>OCR: Find matching text
    OCR->>OCR: Calculate coordinates
    OCR->>AI: Return precise coordinates
    AI->>OS: Execute click at coordinates
    OS->>User: Perform action on screen
```

Sources: [operate/models/apis.py:311-412](), [operate/utils/ocr.py:10-100]()

### 4.2 Implementation Specifics

Each OCR-enabled model handler follows this general pattern:

1. Capture a screenshot of the current screen
2. Send the screenshot to the AI model with the appropriate prompt
3. Process the AI model's response to extract intended operations
4. For "click" operations:
   - Extract the text to click
   - Use EasyOCR to process the screenshot
   - Locate the text and determine its coordinates
   - Enhance the operation with precise coordinates
5. Return the enhanced operations for execution

Sources: [operate/models/apis.py:311-412](), [operate/models/apis.py:424-526](), [operate/models/apis.py:759-951]()

## 5. Technical Implementation Details

### 5.1 EasyOCR Integration

The Self-Operating Computer uses EasyOCR as its OCR engine. EasyOCR is initialized with English language support and processes screenshots to detect text elements:

```python
reader = easyocr.Reader(["en"])
result = reader.readtext(screenshot_filename)
```

This integration provides robust text detection capabilities for various UI scenarios.

Sources: [operate/models/apis.py:373-377](), [operate/models/apis.py:487-490](), [operate/models/apis.py:876-879]()

### 5.2 Coordinate System

The OCR system uses a percentage-based coordinate system:

| Coordinate Type | Description |
|-----------------|-------------|
| Raw Pixel Coordinates | Initial coordinates extracted from the bounding box |
| Center Point | Calculated center of the text bounding box |
| Percentage Coordinates | Final coordinates as percentages of screen dimensions |

Percentage-based coordinates ensure compatibility across different screen resolutions and display settings.

Sources: [operate/utils/ocr.py:66-100]()

### 5.3 OCR Result Format

The OCR results contain the following information for each detected text element:

| Component | Description |
|-----------|-------------|
| Bounding Box | Four corner points of the text area |
| Text Content | The detected text string |
| Confidence Score | Confidence level of the OCR detection |

These components enable both the detection of text and the calculation of interaction coordinates.

Sources: [operate/utils/ocr.py:10-63](), [operate/utils/ocr.py:66-100]()

## 6. Model-Specific OCR Implementations

Each AI model integration has specific OCR implementation details:

### 6.1 GPT-4o with OCR

The `call_gpt_4o_with_ocr` function:
1. Captures a screenshot
2. Sends it to GPT-4o with the appropriate prompt
3. Processes the model's response to extract operations
4. For click operations, uses OCR to find precise coordinates
5. Returns the enhanced operations

Sources: [operate/models/apis.py:311-412]()

### 6.2 OpenAI O1 with OCR

The `call_o1_with_ocr` function follows a similar pattern to GPT-4o but uses OpenAI's O1 model. This integration helps maintain consistent OCR capabilities across different model capabilities.

Sources: [operate/models/apis.py:424-526]()

### 6.3 Claude 3 with OCR

The `call_claude_3_with_ocr` function includes additional image processing to meet Claude's requirements:
1. Resizes the screenshot to meet Claude's 5MB size limit
2. Converts RGBA images to RGB format
3. Uses a more constrained text matching approach (using only the first few characters)

Sources: [operate/models/apis.py:759-951]()

### 6.4 Qwen-VL with OCR

The `call_qwen_vl_with_ocr` function includes screenshot compression to reduce size:
1. Captures a raw screenshot
2. Compresses it to a smaller JPEG
3. Processes it with OCR for text detection

Sources: [operate/models/apis.py:142-257]()

## 7. Fallback Mechanism

The OCR integration includes a robust fallback mechanism when OCR processing fails:

```mermaid
flowchart TD
    OCRProcess["OCR-Enabled Model Process"] -->|"Try"| ProcessSuccess["Successful Processing"]
    OCRProcess -->|"Exception"| FallbackMechanism["Fallback Mechanism"]
    FallbackMechanism --> GPT4Fallback["gpt_4_fallback()"]
    GPT4Fallback --> ModelUpdate["Update System Prompt"]
    ModelUpdate --> DefaultModel["call_gpt_4o()"]
    DefaultModel --> ContinueOperation["Continue Operation"]
```

When an OCR-enabled model fails to process text correctly, the system falls back to the standard GPT-4o model without OCR, ensuring continued operation even when OCR fails.

Sources: [operate/models/apis.py:414-421](), [operate/models/apis.py:527-534](), [operate/models/apis.py:916-951](), [operate/models/apis.py:968-981]()

## 8. Debugging and Troubleshooting

The OCR system includes comprehensive debugging capabilities when the verbose mode is enabled:

1. **Bounding Box Visualization**: Draws blue boxes around all detected text and red boxes around matched text
2. **Debug Image Generation**: Saves images with visualized bounding boxes to the `ocr` directory
3. **Detailed Logging**: Logs the OCR process, search terms, and results

These debugging tools are invaluable for troubleshooting OCR-related issues and optimizing text detection.

Sources: [operate/utils/ocr.py:24-59](), [operate/models/apis.py:368-402]()

## 9. OCR in Evaluation

The OCR integration is also leveraged in the system's evaluation process:

1. The `evaluate.py` script uses OCR-enabled models (default: `gpt-4-with-ocr`) to test the system against predefined objectives
2. The evaluation captures screenshots after each test and assesses whether the objective was achieved
3. OCR helps the AI model accurately interact with text elements during these tests

Sources: [evaluate.py:136-149]()

## 10. Limitations and Considerations

While the OCR integration significantly improves text interaction, it has some limitations:

1. **Text Recognition Accuracy**: OCR may struggle with unusual fonts, low contrast text, or text in images
2. **Processing Time**: OCR adds processing overhead, especially for complex screens
3. **Language Support**: The current implementation is focused on English text detection

For scenarios where OCR might not be optimal, the system offers alternatives like the Set-of-Mark (SoM) prompting with YOLO object detection.

Sources: [operate/models/apis.py:537-678]()

---

# Page: YOLO and Set-of-Mark (SoM) Prompting

# YOLO and Set-of-Mark (SoM) Prompting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/models/apis.py](operate/models/apis.py)
- [operate/utils/label.py](operate/utils/label.py)

</details>



## Purpose and Scope

This document explains the YOLO object detection and Set-of-Mark (SoM) prompting system in the Self-Operating Computer. SoM enhances the AI model's ability to interact with graphical user interfaces by labeling UI elements with unique identifiers. For information about OCR-based visual processing, see [OCR Integration](#4.2).

## Overview

YOLO (You Only Look Once) and Set-of-Mark (SoM) prompting together form a visual enhancement system that improves the accuracy of AI models when identifying and interacting with UI elements. Unlike text-based OCR approaches, SoM relies on detecting visual objects and adding reference markers to them, allowing the AI to precisely specify which elements to interact with.

```mermaid
flowchart LR
    subgraph "Input Processing"
        Screenshot["Screenshot Capture"] --> YOLO["YOLO Object Detection"]
        YOLO --> Labeling["Set-of-Mark Labeling"]
    end
    
    subgraph "AI Processing"
        Labeling --> LabeledImage["Labeled Image"]
        LabeledImage --> GPT4o["GPT-4o Model"]
    end
    
    subgraph "Action Execution"
        GPT4o --> Response["Response with Label References"]
        Response --> Coordinates["Extract Label Coordinates"]
        Coordinates --> MouseOperation["Execute Mouse Operation"]
    end
```

Sources: [operate/models/apis.py:537-678](), [operate/utils/label.py:55-138]()

## How SoM Works

Set-of-Mark prompting works by detecting UI elements using YOLO object detection and adding unique numeric labels (e.g., "~0", "~1") to each detected element. The AI model can then reference these labeled elements in its responses, allowing for precise interaction with the UI.

```mermaid
sequenceDiagram
    participant Screen as "Computer Screen"
    participant YOLO as "YOLO Object Detection"
    participant SoM as "Set-of-Mark Labeler"
    participant AI as "AI Model (GPT-4o)"
    participant Computer as "Operating System"
    
    Screen->>YOLO: Capture screenshot
    YOLO->>SoM: Detect UI elements
    SoM->>AI: Add numeric labels to UI elements
    AI->>Computer: "Click on element ~2"
    Computer->>Screen: Execute click at label coordinates
```

Sources: [operate/models/apis.py:537-678](), [operate/utils/label.py:55-138]()

## Implementation Components

### 1. YOLO Integration

The system uses the Ultralytics YOLO implementation to detect UI elements in screenshots. YOLO is pre-trained to identify common UI components like buttons, text fields, and menu items.

```mermaid
classDiagram
    class YOLOModel {
        +load_model()
        +detect_objects()
    }
    
    class Screenshot {
        +capture()
        +process()
    }
    
    class LabelProcessor {
        +add_labels()
        +get_label_coordinates()
        +calculate_click_position()
    }
    
    Screenshot --> YOLOModel: feeds into
    YOLOModel --> LabelProcessor: detection results
```

Sources: [operate/models/apis.py:12](), [operate/models/apis.py:544-545]()

### 2. Label Generation Process

When UI elements are detected, the system assigns unique labels to non-overlapping elements:

1. YOLO detects bounding boxes around UI elements
2. The system filters out overlapping boxes to avoid confusion
3. Remaining elements receive numeric labels (e.g., "~0", "~1", "~2")
4. The labeled image is saved for reference and sent to the AI model

The labeling process creates a mapping between labels and screen coordinates for later reference.

Sources: [operate/utils/label.py:55-138]()

### 3. SoM Model Integration

The `call_gpt_4o_labeled` function integrates SoM with the GPT-4o model:

| Component | Description |
|-----------|-------------|
| Model Selection | Triggered when "gpt-4-with-som" is selected as the model |
| YOLO Model | Loaded from pre-trained weights located at "best.pt" |
| Labeling | Applied to screenshot using the `add_labels` function |
| Response Processing | Extracts label references and converts to screen coordinates |

Sources: [operate/models/apis.py:537-678]()

## Technical Implementation Details

### YOLO Model Initialization

The YOLO model is initialized from pre-trained weights stored in the package:

```mermaid
flowchart TD
    A["call_gpt_4o_labeled"] --> B["Load YOLO weights file"]
    B --> C["Initialize YOLO model"]
    C --> D["Capture screenshot"]
    D --> E["Run YOLO detection"]
```

Sources: [operate/models/apis.py:544-545]()

### Label Generation Process

The `add_labels` function processes YOLO detection results and adds visual markers:

1. Decode base64 image data
2. Run YOLO detection on the image
3. Create a drawing context on the image
4. For each detected object:
   - Check if it overlaps with previously labeled objects
   - If not overlapping, add a label in the form "~N" where N is a sequential number
   - Store the coordinates of the labeled object
5. Return the labeled image and coordinate mapping

Sources: [operate/utils/label.py:55-138]()

### Coordinate Processing

When the AI references a labeled element, the system retrieves its coordinates:

```mermaid
flowchart TD
    A["AI response: Click label ~2"] --> B["Find coordinates for label ~2"]
    B --> C["Calculate center point of bounding box"]
    C --> D["Convert to percentage of screen dimensions"]
    D --> E["Use percentages for cross-platform compatibility"]
```

Sources: [operate/utils/label.py:141-160](), [operate/models/apis.py:621-647]()

## System Integration

### Integration with Model Selection System

The YOLO and SoM system is integrated into the model selection flow of the Self-Operating Computer:

```mermaid
flowchart TD
    GetNextAction["get_next_action()"] --> ModelSelection{"Model Selection"}
    ModelSelection -->|"gpt-4-with-som"| SoM["call_gpt_4o_labeled()"]
    ModelSelection -->|"gpt-4-with-ocr"| OCR["call_gpt_4o_with_ocr()"]
    ModelSelection -->|"other models"| Others["other model handlers"]
    
    SoM --> YOLO["Load YOLO model"]
    YOLO --> AddLabels["add_labels()"]
    AddLabels --> SendToGPT["Send to GPT-4o"]
    SendToGPT --> ProcessResponse["Process response"]
```

Sources: [operate/models/apis.py:34-62](), [operate/models/apis.py:537-678]()

### Error Handling

The SoM system includes fallback mechanisms to ensure operation continues even if labeling fails:

1. If YOLO detection fails, the system falls back to standard GPT-4o visual processing
2. If a specific label can't be found, the system handles the error gracefully
3. For coordinate conversion issues, the system logs warnings and provides fallback behavior

Sources: [operate/models/apis.py:671-678]()

## Comparison with OCR

| Feature | SoM (YOLO-based) | OCR-based |
|---------|------------------|-----------|
| Detection Type | Visual object detection | Text recognition |
| Reference Method | Numeric labels (~1, ~2) | Text content |
| Strengths | Works with non-text UI elements | Better with text-heavy interfaces |
| Weaknesses | May miss small UI elements | Struggles with graphical elements |
| Use Cases | Graphical interfaces, buttons, icons | Text editors, web forms, documents |

Sources: [operate/models/apis.py:311-421](), [operate/models/apis.py:537-678]()

## Technical Details of Model Integration

The SoM approach is primarily integrated with GPT-4o, which can effectively process and reference the labeled elements:

```mermaid
flowchart TD
    subgraph "Model API System"
        GetNextAction["get_next_action()"]
        GetNextAction --> ModelSelection{"Model Selection"}
        ModelSelection -->|"gpt-4-with-som"| SoMFlow["SoM Workflow"]
    end
    
    subgraph "SoM Workflow"
        YOLO["YOLO Detection"] --> AddLabels["Label Generation"]
        AddLabels --> GPT4o["GPT-4o Processing"]
        GPT4o --> CoordExtraction["Coordinate Extraction"]
    end
    
    subgraph "Operation Execution"
        CoordExtraction --> MouseAction["Mouse Operation"]
    end
```

Sources: [operate/models/apis.py:34-62](), [operate/models/apis.py:537-678]()

## Implementation Examples

### YOLO Model Loading

The YOLO model is loaded from a pre-trained weights file included in the package:

```python
file_path = pkg_resources.resource_filename("operate.models.weights", "best.pt")
yolo_model = YOLO(file_path)  # Load the trained model
```

Sources: [operate/models/apis.py:544-545]()

### Label Addition

The `add_labels` function adds numeric markers to detected UI elements:

```python
img_base64_labeled, label_coordinates = add_labels(img_base64, yolo_model)
```

Sources: [operate/models/apis.py:557]()

### Coordinate Extraction and Conversion

When the AI references a labeled element, the system extracts its coordinates:

```python
coordinates = get_label_coordinates(label, label_coordinates)
click_position_percent = get_click_position_in_percent(coordinates, image_size)
```

Sources: [operate/models/apis.py:621-633]()

## Evaluation and Testing

The SoM system can be evaluated using the evaluation framework in `evaluate.py`, which tests its ability to complete tasks like navigating to websites or playing videos.

Sources: [evaluate.py:1-180]()

## When to Use SoM vs. OCR

- **Use SoM (YOLO-based approach) when**:
  - Working with graphical interfaces with many non-text elements
  - Dealing with complex UI layouts where text might be ambiguous
  - Needing to interact with buttons, icons, or other visual elements

- **Use OCR-based approaches when**:
  - Working primarily with text-heavy interfaces
  - Needing to find specific text content
  - Dealing with forms, documents, or text editors

Sources: [operate/models/apis.py:311-421](), [operate/models/apis.py:537-678]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides essential information for developers who want to contribute to or extend the Self-Operating Computer project. It covers the development workflow, project structure, testing methods, and guidelines for adding new features. For basic installation and usage instructions, see [Installation and Setup](#1.1) and [Basic Usage](#1.3).

## Development Environment Setup

Setting up your development environment for the Self-Operating Computer involves a few straightforward steps:

1. **Fork the repository** on GitHub
2. **Clone your fork** to your local machine
3. **Install dependencies**:
   ```bash
   pip install -e .  # Install in development mode
   pip install -r requirements.txt
   pip install -r requirements-audio.txt  # If working with voice mode
   ```
4. **Configure API keys** for the models you'll be using during development

The development mode installation (`pip install -e .`) ensures that changes to the code are immediately reflected without requiring reinstallation.

Sources: [CONTRIBUTING.md:11-14]()

## Project Structure

The Self-Operating Computer codebase is organized as follows:

```mermaid
graph TD
    Root["self-operating-computer/"]
    Root --> OperateDir["operate/"]
    Root --> SetupFiles["setup.py, requirements.txt, etc."]
    Root --> Docs["README.md, CONTRIBUTING.md"]
    Root --> Tools["evaluate.py"]
    
    OperateDir --> MainEntry["main.py (CLI entry point)"]
    OperateDir --> Core["operate.py (main operation logic)"]
    OperateDir --> Config["config.py (configuration management)"]
    OperateDir --> ModelsDir["models/"]
    OperateDir --> UtilsDir["utils/"]
    
    ModelsDir --> ApisFile["apis.py (model integrations)"]
    ModelsDir --> PromptsFile["prompts.py (system prompts)"]
    ModelsDir --> WeightsDir["weights/ (YOLO model weights)"]
    
    UtilsDir --> ScreenshotFile["screenshot.py"]
    UtilsDir --> OcrFile["ocr.py"]
    UtilsDir --> LabelFile["label.py (SoM processing)"]
    UtilsDir --> OsFile["operating_system.py (I/O control)"]
    UtilsDir --> MiscFile["misc.py (utilities)"]
    
    style Root fill:#f5f5f5,stroke:#333,stroke-width:1px
    style OperateDir fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ModelsDir fill:#f5f5f5,stroke:#333,stroke-width:1px
    style UtilsDir fill:#f5f5f5,stroke:#333,stroke-width:1px
```

### Key Components

| Component | File | Description |
|-----------|------|-------------|
| Command-line Interface | `operate/main.py` | Entry point for the CLI tool |
| Main Operation Logic | `operate/operate.py` | Core logic for capturing screenshots, getting AI responses, and executing actions |
| Model Integration | `operate/models/apis.py` | Handlers for different AI models (GPT-4o, Claude, Gemini, etc.) |
| System Prompts | `operate/models/prompts.py` | Prompt templates for guiding AI models |
| Operating System Interaction | `operate/utils/operating_system.py` | Mouse and keyboard control functions |
| Screenshot Capture | `operate/utils/screenshot.py` | Screen capture functionality |
| OCR Processing | `operate/utils/ocr.py` | Optical Character Recognition for enhancing text detection |
| YOLO Object Detection | `operate/utils/label.py` | Set-of-Mark (SoM) processing for visual elements |

Sources: All architecture diagrams, specifically the "Package and Module Structure" diagram

## Development Workflow

The Self-Operating Computer project follows a standard GitHub workflow:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Forked Repo"
    participant Upstream as "Upstream Repo"
    participant CI as "CI/Testing"
    
    Dev->>Upstream: Fork repository
    Dev->>Fork: Clone fork
    Dev->>Fork: Create feature branch
    Note over Dev,Fork: git checkout -b feature-branch
    
    loop Development
        Dev->>Fork: Make changes
        Dev->>Dev: Test locally with `operate`
        Dev->>Dev: Run `evaluate.py`
    end
    
    Dev->>Fork: Commit changes
    Note over Dev,Fork: git commit -am "Add feature"
    Dev->>Fork: Push changes
    Note over Dev,Fork: git push origin feature-branch
    
    Dev->>Upstream: Create Pull Request
    CI->>Upstream: Run tests
    
    alt Tests Pass
        Upstream->>Upstream: Review PR
        Upstream->>Upstream: Merge PR
    else Tests Fail
        Upstream->>Dev: Request changes
        Dev->>Fork: Fix issues
        Dev->>Upstream: Update PR
    end
```

### Making and Testing Changes

1. Make changes primarily in the core files
2. Run `pip install .` to update your installation
3. Test your changes using the `operate` command
4. Verify functionality with the evaluation script:
   ```bash
   python3 evaluate.py
   ```

The evaluation script runs a series of test cases to ensure the Self-Operating Computer can still perform common tasks after your changes.

Sources: [CONTRIBUTING.md:11-27]()

## Testing Framework

The project includes an automated testing system in `evaluate.py` that helps verify the functionality of your changes:

### How Evaluation Works

```mermaid
flowchart TD
    Start["evaluate.py execution"] --> LoadTests["Load test cases"]
    LoadTests --> RunTests["For each test case"]
    
    subgraph "Test Case Execution"
        RunTests --> RunOperate["Run operate with test objective"]
        RunOperate --> CaptureResult["Capture final screenshot"]
        CaptureResult --> EvaluateResult["AI evaluation of success"]
        EvaluateResult --> DeterminePass{Pass or Fail?}
        DeterminePass -->|Pass| MarkPass["Mark test as PASSED"]
        DeterminePass -->|Fail| MarkFail["Mark test as FAILED"]
    end
    
    MarkPass & MarkFail --> NextTest{More tests?}
    NextTest -->|Yes| RunTests
    NextTest -->|No| Summary["Generate test summary"]
    Summary --> End["End evaluation"]
```

The evaluation script:
1. Executes `operate` with predefined test objectives
2. Captures the final state after each objective
3. Uses GPT-4v to determine if the objective was successfully completed
4. Provides a summary of passed and failed tests

When submitting a PR, include a screenshot of the `evaluate.py` output to demonstrate that your changes don't break existing functionality.

Sources: [CONTRIBUTING.md:16-27](), [evaluate.py]()

## Adding New Features

### Adding Support for New AI Models

To add a new AI model to the system:

```mermaid
flowchart TD
    A["Identify New Model"] --> B["Add API client setup in config.py"]
    B --> C["Create model handler in models/apis.py"]
    C --> D["Add model to get_next_action selection"]
    D --> E["Test with evaluate.py"]
    E --> F["Document model capabilities"]
    
    subgraph "Model Handler Function" 
        G["Process screenshot"] --> H["Format prompt for model"]
        H --> I["Make API call"]
        I --> J["Parse response"]
        J --> K["Return standardized format"]
    end
```

The model handler function should:
1. Process the screenshot (using OCR if needed)
2. Format the prompt according to the model's requirements
3. Make the API call to the model
4. Parse the response to extract the operation
5. Return the operation in a standardized format

Sources: Model Integration Architecture diagram, [operate/models/apis.py]()

### Improving Screenshot Processing

The system uses a grid overlay on screenshots to help models identify click locations. To improve this system:

1. Experiment with different grid sizes and formats
2. Evaluate performance across different screen resolutions
3. Consider adding visual markup to improve model accuracy
4. Test with the evaluation script to measure improvements

Sources: [CONTRIBUTING.md:30-31]()

### Enhancing Security Features

When implementing security features:

1. Add confirmation prompts for potentially harmful actions
2. Create rules for identifying risky operations
3. Implement a permission system for different levels of access
4. Balance security with usability

Sources: [CONTRIBUTING.md:35]()

## Development Best Practices

### Code Organization Philosophy

The project follows a "Software 2.0" philosophy, which emphasizes:

1. Simplicity over complex abstractions
2. Keeping code centralized in main files until necessary to split
3. Letting AI capabilities drive design decisions

As per contributing guidelines, refactoring into separate files should be avoided until `main.py` exceeds 1000 lines.

Sources: [CONTRIBUTING.md:39-42]()

### Pull Request Guidelines

When submitting a PR:

1. Clearly describe what your PR accomplishes
2. Reference any related issues
3. Specify the type of change (bug fix, new feature, etc.)
4. Ensure you've self-reviewed your code
5. Include `evaluate.py` results to demonstrate functionality
6. Follow the PR template structure

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-27]()

### Bug Reports and Feature Requests

For effective bug reports:
- Provide clear steps to reproduce
- Include expected vs. actual behavior
- Specify your environment details
- Add screenshots where relevant

For feature requests:
- Describe the problem your feature solves
- Outline your proposed solution
- Consider alternatives you've explored

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-38](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

## Contribution Ideas

The project welcomes contributions in several areas:

| Area | Description |
|------|-------------|
| Screenshot Grid Optimization | Find the optimal grid for click location accuracy |
| System Prompt Improvements | Enhance the `SUMMARY_PROMPT` for better comprehension |
| Cross-Platform Compatibility | Resolve issues on Linux and Windows platforms |
| New Multimodal Models | Integrate additional vision-language models |
| Accurate Mode Enhancement | Improve the `--accurate` flag functionality |
| Security Features | Add confirmation for potentially harmful actions |

Sources: [CONTRIBUTING.md:29-36]()

## Conclusion

The Self-Operating Computer is an evolving project that welcomes contributions from developers interested in AI-controlled computer interaction. By following this development guide and the project's contribution guidelines, you can effectively extend and improve the system.

For more detailed information about specific components, refer to the [System Architecture](#2) and [Core Components](#3) documentation.

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [evaluate.py](evaluate.py)
- [operate/models/apis.py](operate/models/apis.py)

</details>



This document describes the testing and evaluation system for the Self-Operating Computer project. It covers the automated evaluation framework used to verify that the system can successfully complete defined tasks across different AI models.

For information about adding support for new AI models, see [Adding New Models](#5.2).

## Overview

The Self-Operating Computer includes a built-in evaluation system designed to verify that the system continues to function as expected after code changes. The evaluation framework automatically runs a series of predefined test cases and uses GPT-4o to assess whether each objective was successfully completed.

```mermaid
flowchart TD
    subgraph "Testing System"
        TestCases["Test Cases"]
        EvaluationPrompt["Evaluation Prompt"]
        EvaluateScript["evaluate.py"]
        
        TestCases -->|"defines objectives"| EvaluateScript
        EvaluationPrompt -->|"provides assessment criteria"| EvaluateScript
    end
    
    subgraph "Self-Operating Computer"
        OperateCommand["operate CLI"]
        ScreenshotSystem["Screenshot System"]
    end
    
    EvaluateScript -->|"runs with test objective"| OperateCommand
    OperateCommand -->|"performs objective"| ScreenshotSystem
    ScreenshotSystem -->|"captures final state"| EvaluateScript
    
    subgraph "Evaluation"
        GPT4o["GPT-4o"]
        Result["Pass/Fail Result"]
    end
    
    EvaluateScript -->|"sends screenshot + guideline"| GPT4o
    GPT4o -->|"assesses completion"| Result
    Result -->|"reports to"| EvaluateScript
```

Sources: [evaluate.py:1-180]()

## Evaluation Architecture

The evaluation system works by running the `operate` command with predefined test objectives, capturing the final screenshot, and using GPT-4o to determine if the objective was successfully completed based on specific guidelines.

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant Evaluate as "evaluate.py"
    participant Operate as "operate CLI"
    participant GPT4o as "GPT-4o"
    
    User->>Evaluate: Run evaluation
    
    loop For each test case
        Evaluate->>Operate: Run with test objective
        Operate->>Operate: Perform objective tasks
        Operate->>Evaluate: Complete operation
        
        Evaluate->>Evaluate: Capture final screenshot
        Evaluate->>GPT4o: Send screenshot + evaluation guideline
        GPT4o->>Evaluate: Assessment (success/failure)
        
        Evaluate->>User: Report test result
    end
    
    Evaluate->>User: Overall evaluation summary
```

Sources: [evaluate.py:119-134](), [evaluate.py:152-180]()

## Test Cases

Test cases are defined as key-value pairs in the `TEST_CASES` dictionary, where:
- The key is the objective given to the `operate` command
- The value is the guideline used to evaluate whether the objective was met

### Current Test Cases

| Objective | Evaluation Guideline |
|-----------|----------------------|
| Go to Github.com | A Github page is visible. |
| Go to Youtube.com and play a video | The YouTube video player is visible. |

These test cases verify basic functionality like web navigation and media interaction.

Sources: [evaluate.py:13-16]()

## Evaluation Process

The evaluation process consists of the following steps:

1. **Test Case Selection**: The system iterates through predefined test cases
2. **Command Execution**: For each test case, it runs the `operate` command with the specific objective
3. **Screenshot Capture**: After the operation completes, the system captures the final screenshot
4. **Evaluation**: The screenshot is sent to GPT-4o along with evaluation guidelines
5. **Assessment**: GPT-4o determines if the objective was met based on the visual evidence
6. **Result Reporting**: The system reports whether each test passed or failed with a justification

```mermaid
flowchart TD
    Start["Start Evaluation"] --> LoadModel["Load Selected Model"]
    LoadModel --> NextTest["Get Next Test Case"]
    
    NextTest --> RunTest["Run operate Command with Objective"]
    RunTest --> Capture["Capture Final Screenshot"]
    Capture --> SendToGPT["Send to GPT-4o with Guideline"]
    
    SendToGPT --> Evaluate{"Objective Met?"}
    Evaluate -->|"Yes"| Pass["Mark Test as PASSED"]
    Evaluate -->|"No"| Fail["Mark Test as FAILED"]
    
    Pass --> MoreTests{"More Tests?"}
    Fail --> MoreTests
    
    MoreTests -->|"Yes"| NextTest
    MoreTests -->|"No"| Summary["Display Evaluation Summary"]
    Summary --> End["End Evaluation"]
```

Sources: [evaluate.py:119-134](), [evaluate.py:88-117](), [evaluate.py:152-180]()

## GPT-4o Evaluation

The system uses GPT-4o to evaluate if an objective has been successfully completed. It sends the final screenshot along with specific evaluation guidelines and expects a structured JSON response.

### Evaluation Prompt

The evaluation prompt instructs GPT-4o to assess whether the guideline is met in the screenshot:

```
Your job is to look at the given screenshot and determine if the following guideline is met in the image.
You must respond in the following format ONLY. Do not add anything else:
{ "guideline_met": (true|false), "reason": "Explanation for why guideline was or wasn't met" }
guideline_met must be set to a JSON boolean. True if the image meets the given guideline.
reason must be a string containing a justification for your decision.

Guideline: {guideline}
```

This structured approach ensures consistent evaluation across different test cases.

Sources: [evaluate.py:18-26](), [evaluate.py:69-71](), [evaluate.py:88-117]()

## Running the Evaluation

Developers can run the evaluation system using the following command:

```bash
python3 evaluate.py
```

By default, the system evaluates using the `gpt-4-with-ocr` model. To evaluate with a different model, use:

```bash
python3 evaluate.py --model <model-name>
```

### Example Output

```
[EVALUATING MODEL `gpt-4-with-ocr`]
[STARTING EVALUATION]
[EVALUATING] 'Go to Github.com'
The GitHub homepage is clearly visible with repository listings and the GitHub logo.
[PASSED] 'Go to Github.com'
[EVALUATING] 'Go to Youtube.com and play a video'
A YouTube video is playing as indicated by the video player controls and progress bar.
[PASSED] 'Go to Youtube.com and play a video'
[EVALUATION COMPLETE] 2 tests passed, 0 tests failed
```

Sources: [evaluate.py:152-180](), [CONTRIBUTING.md:16-27]()

## Evaluation System Components

The evaluation system consists of several key components that work together:

```mermaid
classDiagram
    class "TestCase" {
        +String objective
        +String guideline
    }
    
    class "EvaluationPrompt" {
        +String templateText
        +formatPrompt(guideline)
    }
    
    class "ScreenshotEvaluator" {
        +String screenshotPath
        +evaluateFinalScreenshot(guideline)
    }
    
    class "TestRunner" {
        +String model
        +runTestCase(objective, guideline)
        +parseEvalContent(content)
    }
    
    class "EvaluationManager" {
        +Dictionary testCases
        +runAllTests()
        +reportResults()
    }
    
    EvaluationManager --* TestCase : contains
    EvaluationManager --> TestRunner : uses
    TestRunner --> ScreenshotEvaluator : uses
    ScreenshotEvaluator --> EvaluationPrompt : uses
```

Sources: [evaluate.py:13-16](), [evaluate.py:18-26](), [evaluate.py:69-71](), [evaluate.py:74-86](), [evaluate.py:88-117](), [evaluate.py:119-134]()

## Code Integration

The evaluation system interacts with the core Self-Operating Computer system by executing the `operate` command with specific objectives. This integration allows for end-to-end testing of the entire system with different AI models.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        Evaluate["evaluate.py"]
        TestCases["TEST_CASES Dictionary"]
        EvalPrompt["EVALUATION_PROMPT"]
    end
    
    subgraph "Core System"
        OperateMain["operate/main.py"]
        Operate["operate/operate.py"]
        APIs["operate/models/apis.py"]
        Screenshot["operate/utils/screenshot.py"]
    end
    
    Evaluate -->|"subprocess.run('operate')"| OperateMain
    TestCases -->|"provides objectives"| Evaluate
    
    OperateMain -->|"calls"| Operate
    Operate -->|"uses"| APIs
    Operate -->|"captures"| Screenshot
    Screenshot -->|"creates screenshots/screenshot.png"| Evaluate
    
    EvalPrompt -->|"formats for"| GPT4o["GPT-4o Evaluation"]
    Evaluate -->|"sends screenshot to"| GPT4o
    GPT4o -->|"returns assessment"| Evaluate
```

Sources: [evaluate.py:119-134](), [operate/models/apis.py:30-62]()

## Adding New Test Cases

To extend the evaluation system with new test cases, developers can add entries to the `TEST_CASES` dictionary in `evaluate.py`:

```python
TEST_CASES = {
    "Go to Github.com": "A Github page is visible.",
    "Go to Youtube.com and play a video": "The YouTube video player is visible.",
    # Add new test cases here:
    "New objective for operate": "Guideline for determining success",
}
```

When adding new test cases, consider:
1. **Objective Clarity**: The objective should be clear and actionable
2. **Evaluation Guideline**: The guideline should provide specific visual cues for GPT-4o to assess
3. **Complexity**: Start with simpler tests before adding more complex ones

Sources: [evaluate.py:13-16]()

## Best Practices for Evaluation

When using the evaluation system, follow these best practices:

1. **Run Before Pull Requests**: Always run the evaluation before submitting PRs
2. **Include Results**: Include a screenshot of the evaluation results in PR descriptions
3. **Test Multiple Models**: If your changes affect model compatibility, test with different models
4. **Add Test Cases**: For new features, consider adding appropriate test cases
5. **Investigate Failures**: If tests fail, investigate why before proceeding with changes

Sources: [CONTRIBUTING.md:16-27]()

## Troubleshooting

Common issues with the evaluation system and their solutions:

| Issue | Solution |
|-------|----------|
| OpenAI API Key errors | Ensure your OpenAI API key is correctly set in the `.env` file |
| Screenshot capture failures | Verify you have proper permissions for screenshot capture |
| Inconsistent results | Try running the evaluation multiple times, as AI model outputs can vary |
| Test failures | Check if the operate command is functioning properly with manual testing |

Sources: [evaluate.py:30-66](), [evaluate.py:152-156]()

## Conclusion

The Testing and Evaluation system provides an automated way to verify that the Self-Operating Computer continues to function as expected across various tasks and models. By running the evaluation system regularly, developers can ensure that changes to the codebase maintain or improve the system's capabilities.

For information about contributing to the project, including the evaluation system, see the [CONTRIBUTING.md]() file.

---

# Page: Adding New Models

# Adding New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [operate/config.py](operate/config.py)
- [operate/models/apis.py](operate/models/apis.py)
- [operate/models/prompts.py](operate/models/prompts.py)

</details>



This document provides a comprehensive guide for developers who want to extend the Self-Operating Computer by adding support for new AI models. The Self-Operating Computer project is designed with modularity in mind, allowing for integration of various vision-language models that can control a computer.

For information about using the currently supported models, see [Supported Models](#1.2).

## Model Integration Architecture

The Self-Operating Computer uses a pluggable architecture for model integration. Each supported model has a dedicated handler function that manages interactions with the model API, processes screenshots, and formats responses. The system is designed to maintain a consistent interface regardless of which underlying model is used.

### Model Selection Flow

```mermaid
flowchart TD
    start([User selects model]) --> getNextAction["get_next_action()"]
    getNextAction -->|model parameter| modelSwitch{"Model type?"}
    
    modelSwitch -->|"gpt-4"| gpt4["call_gpt_4o()"]
    modelSwitch -->|"gpt-4-with-ocr"| gpt4ocr["call_gpt_4o_with_ocr()"]
    modelSwitch -->|"gpt-4-with-som"| gpt4som["call_gpt_4o_labeled()"]
    modelSwitch -->|"o1-with-ocr"| o1ocr["call_o1_with_ocr()"]
    modelSwitch -->|"gemini-pro-vision"| gemini["call_gemini_pro_vision()"]
    modelSwitch -->|"llava"| llava["call_ollama_llava()"]
    modelSwitch -->|"claude-3"| claude["call_claude_3_with_ocr()"]
    modelSwitch -->|"qwen-vl"| qwen["call_qwen_vl_with_ocr()"]
    modelSwitch -->|"unrecognized model"| exception["raise ModelNotRecognizedException"]
    
    gpt4 & gpt4ocr & gpt4som & o1ocr & gemini & llava & claude & qwen --> format["Format response and return"]
    exception --> stop([Error])
    format --> complete([Return operation])
```

Sources: [operate/models/apis.py:34-62]()

### Model Handler Pattern

```mermaid
sequenceDiagram
    participant Main as "Main Loop"
    participant Handler as "Model Handler Function"
    participant Config as "Config"
    participant Screenshot as "Screenshot System"
    participant ModelAPI as "External Model API"
    participant Processor as "Response Processor"
    
    Main->>Handler: Call with messages, objective
    Handler->>Config: Initialize client for model provider
    Handler->>Screenshot: Capture screenshot
    
    alt OCR-enabled model
        Handler->>Handler: Prepare for OCR processing
    else SOM-enabled model
        Handler->>Handler: Prepare for Set-of-Mark processing
    end
    
    Handler->>Handler: Format prompt with screenshot
    Handler->>ModelAPI: Send request
    ModelAPI->>Handler: Return raw response
    Handler->>Processor: Clean and parse JSON
    Handler->>Main: Return standardized operation
```

Sources: [operate/models/apis.py:65-757](), [operate/config.py:50-129]()

## Adding a New Model: Step-by-Step Guide

### 1. Configure API Client Initialization

If your new model uses an API provider that isn't already supported, add a new initialization method to the `Config` class in [operate/config.py]():

```mermaid
classDiagram
    class Config {
        +verbose: bool
        +openai_api_key: str
        +google_api_key: str
        +anthropic_api_key: str
        +qwen_api_key: str
        +ollama_host: str
        +initialize_openai()
        +initialize_google()
        +initialize_anthropic()
        +initialize_qwen()
        +initialize_ollama()
        +initialize_new_provider() ⟵ Add this method
        +validation()
        +require_api_key()
        +prompt_and_save_api_key()
        +save_api_key_to_env()
    }
```

The initialization method should:
1. Check for a cached API key in the instance
2. Fall back to environment variables if no cached key exists
3. Return a configured client for the provider

You'll also need to update the `validation` method to validate the new API key when required.

Sources: [operate/config.py:1-187]()

### 2. Update Model Selection Logic

Modify the `get_next_action` function in [operate/models/apis.py]() to handle your new model:

```mermaid
flowchart LR
    A["get_next_action()"] -->|Add new condition| B["if model == 'new-model-name':
        return await call_new_model(messages, objective, model), None"]
```

Example:
```python
# Inside get_next_action function
if model == "new-model-name":
    operation = await call_new_model(messages, objective, model)
    return operation, None
```

Sources: [operate/models/apis.py:34-62]()

### 3. Implement the Model Handler Function

Create a new handler function for your model in [operate/models/apis.py](). The function should:

1. Initialize the appropriate client
2. Capture a screenshot
3. Format the user prompt
4. Call the model API
5. Process the response into the standard JSON operation format
6. Add error handling and fallbacks

The standard operation format is:
```json
[
  {
    "thought": "Reasoning behind the action",
    "operation": "click|write|press|done",
    "x": "x_percent",  // For click operations
    "y": "y_percent",  // For click operations
    "content": "text", // For write operations
    "keys": ["key1", "key2"], // For press operations
    "summary": "summary" // For done operations
  }
]
```

Sources: [operate/models/apis.py:65-139](), [operate/models/apis.py:142-257](), [operate/models/apis.py:259-308]()

### 4. Add Model-Specific Prompts (If Needed)

If your model requires a specialized prompt, update the prompt system in [operate/models/prompts.py]():

1. Add a new prompt template constant if needed
2. Update the `get_system_prompt` function to select the appropriate template for your model

```mermaid
flowchart TD
    A["get_system_prompt(model, objective)"] -->|"Check model type"| B{Model type?}
    B -->|"gpt-4-with-som"| C["Use SYSTEM_PROMPT_LABELED"]
    B -->|"OCR-enabled models"| D["Use SYSTEM_PROMPT_OCR"]
    B -->|"Other models"| E["Use SYSTEM_PROMPT_STANDARD"]
    B -->|"Your new model"| F["Use your new prompt template"]
```

Sources: [operate/models/prompts.py:210-256]()

### 5. Test Your Model Implementation

Use the evaluation framework to test your new model. You can extend [evaluate.py]() to include tests for your model:

```bash
python evaluate.py --model new-model-name
```

This will run a series of test cases to verify that your model can successfully complete common tasks.

Sources: [evaluate.py:118-134](), [evaluate.py:152-176]()

## Implementation Examples

Let's analyze existing model implementations to understand the patterns:

### Example 1: Standard Model Implementation (GPT-4o)

The `call_gpt_4o` function provides a reference implementation for a straightforward vision model:

```mermaid
flowchart TD
    A["call_gpt_4o(messages)"] --> B["Initialize OpenAI client"]
    B --> C["Capture screenshot"]
    C --> D["Convert screenshot to base64"]
    D --> E["Prepare vision message"]
    E --> F["Append to message history"]
    F --> G["Call OpenAI API"]
    G --> H["Extract model response"]
    H --> I["Clean JSON response"]
    I --> J["Parse JSON"]
    J --> K["Append assistant message to history"]
    K --> L["Return parsed operations"]
    
    subgraph "Error Handling"
    M["Catch exceptions"]
    M --> N["Print error message"]
    N --> O["Retry operation"]
    end
    
    G -->|"API error"| M
```

Sources: [operate/models/apis.py:65-139]()

### Example 2: OCR-Enhanced Model Implementation (Claude 3)

The `call_claude_3_with_ocr` function shows how to implement a model with OCR capabilities:

```mermaid
flowchart TD
    A["call_claude_3_with_ocr(messages, objective, model)"] --> B["Initialize Anthropic client"]
    B --> C["Confirm system prompt"]
    C --> D["Capture screenshot"]
    D --> E["Resize image (due to API limits)"]
    E --> F["Prepare vision message"]
    F --> G["Call Anthropic API"]
    G --> H["Extract and clean response"]
    H --> I["Parse JSON"]
    
    subgraph "Process click operations with OCR"
    I --> J["For each click operation"]
    J --> K["Extract text to click"]
    K --> L["Initialize OCR reader"]
    L --> M["Get text coordinates"]
    M --> N["Add coordinates to operation"]
    end
    
    N --> O["Append assistant message to history"]
    O --> P["Return processed operations"]
    
    subgraph "Error Handling"
    Q["Catch exceptions"]
    Q --> R["Try fallback to GPT-4"]
    end
    
    G -->|"API error"| Q
```

Sources: [operate/models/apis.py:759-951]()

## Best Practices for Model Integration

When adding a new model, follow these best practices:

1. **Consistent Response Format**:
   - Ensure your model outputs are cleaned and parsed to match the expected operation format
   - Handle edge cases where the model might not provide valid JSON

2. **Error Handling**:
   - Implement robust error handling for API calls
   - Add fallback mechanisms (like the `gpt_4_fallback` function) to recover from failures

3. **Resource Management**:
   - Resize or compress screenshots as needed to meet API limitations
   - Release resources (like file handles) properly

4. **Prompt Engineering**:
   - Design model-specific prompts that work well with your model's capabilities
   - Consider the model's context limitations when designing prompts

5. **Testing**:
   - Test your model against standard use cases in the evaluation framework
   - Document any model-specific limitations or strengths

Sources: [operate/models/apis.py:954-1030](), [operate/models/prompts.py:1-269]()

## Model Component Interface

All model implementations must adhere to the same interface to ensure compatibility with the rest of the system:

```mermaid
classDiagram
    class ModelHandler {
        <<interface>>
        +call(messages, objective, model) 
        +return List~Operation~
    }
    
    class Operation {
        +String thought
        +String operation
        +String x
        +String y
        +String content
        +List~String~ keys
        +String summary
    }
    
    ModelHandler --> Operation : returns
    
    class GPTModelHandler {
        +call_gpt_4o()
        +call_gpt_4o_with_ocr() 
        +call_gpt_4o_labeled()
        +call_o1_with_ocr()
    }
    
    class GeminiModelHandler {
        +call_gemini_pro_vision()
    }
    
    class ClaudeModelHandler {
        +call_claude_3_with_ocr()
    }
    
    class QwenModelHandler {
        +call_qwen_vl_with_ocr()
    }
    
    class LlavaModelHandler {
        +call_ollama_llava()
    }
    
    class NewModelHandler {
        +call_new_model()
    }
    
    ModelHandler <|.. GPTModelHandler
    ModelHandler <|.. GeminiModelHandler
    ModelHandler <|.. ClaudeModelHandler
    ModelHandler <|.. QwenModelHandler
    ModelHandler <|.. LlavaModelHandler
    ModelHandler <|.. NewModelHandler
```

Sources: [operate/models/apis.py:34-62](), [operate/models/apis.py:65-757]()

## Complete Integration Process

This diagram shows the complete process for adding and using a new model:

```mermaid
flowchart TD
    A["1. Create API Client initialization"] --> B["2. Add model to get_next_action()"]
    B --> C["3. Implement model handler function"]
    C --> D["4. Add model prompts if needed"]
    D --> E["5. Update validation for API keys"]
    E --> F["6. Test model with evaluation framework"]
    
    subgraph "Runtime Flow"
    G["User selects model"] --> H["Config validation checks API keys"]
    H --> I["Main loop calls get_next_action()"]
    I --> J["Handler function is called"]
    J --> K["Model generates operation"]
    K --> L["Operation is executed"]
    L --> M["Process repeats until objective complete"]
    end
```

Sources: [operate/models/apis.py:34-62](), [operate/config.py:131-160](), [evaluate.py:152-176]()

By following this guide, you should be able to successfully integrate new AI models into the Self-Operating Computer framework, expanding its capabilities and versatility.

---

# Page: Voice Mode Integration

# Voice Mode Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [operate/models/__init__.py](operate/models/__init__.py)
- [operate/models/weights/best.pt](operate/models/weights/best.pt)
- [operate/operate.py](operate/operate.py)
- [operate/utils/operating_system.py](operate/utils/operating_system.py)
- [readme/key.png](readme/key.png)
- [requirements-audio.txt](requirements-audio.txt)

</details>



Voice Mode Integration enables users to provide objectives to the Self-Operating Computer through speech rather than typing. This feature leverages the WhisperMic library to convert spoken input into text that can then be processed by the AI model in the same way as typed text.

## Overview and Requirements

Voice Mode serves as an alternative input method while maintaining the same core operational flow of the Self-Operating Computer. To use Voice Mode, additional dependencies must be installed beyond the standard requirements:

1. Install the whisper-mic package:
```
pip install -r requirements-audio.txt
```

2. Install platform-specific audio dependencies:
   - For macOS: `brew install portaudio`
   - For Linux: `sudo apt install portaudio19-dev python3-pyaudio`

3. Run with the `--voice` flag:
```
operate --voice
```

Sources:
- [README.md:111-137]()
- [requirements-audio.txt:1]()

## Technical Implementation

Voice Mode is implemented in the `main` function of operate.py. When the `--voice` flag is passed to the CLI, `voice_mode` is set to `True` and the following process occurs:

1. The system attempts to import the `WhisperMic` class
2. A `WhisperMic` instance is initialized if import succeeds
3. When it's time to capture the user's objective:
   - The system displays "Listening for your command..."
   - The `mic.listen()` method is called to capture and transcribe speech
   - The transcribed text becomes the objective

If WhisperMic cannot be imported, the system displays an error message and exits.

```python
# Voice Mode initialization in main function
if voice_mode:
    try:
        from whisper_mic import WhisperMic
        mic = WhisperMic()
    except ImportError:
        print("Voice mode requires the 'whisper_mic' module. Please install it using 'pip install -r requirements-audio.txt'")
        sys.exit(1)

# Later, when capturing the objective
elif voice_mode:
    print(f"{ANSI_GREEN}[Self-Operating Computer]{ANSI_RESET} Listening for your command... (speak now)")
    try:
        objective = mic.listen()
    except Exception as e:
        print(f"{ANSI_RED}Error in capturing voice input: {e}{ANSI_RESET}")
        return  # Exit if voice input fails
```

Sources:
- [operate/operate.py:46-60]()
- [operate/operate.py:82-91]()

## Voice Mode in the System Flow

### Voice Input Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "operate CLI"
    participant Main as "main() in operate.py"
    participant WhisperMic as "WhisperMic"
    participant AIModel as "get_next_action()"
    participant OS as "OperatingSystem"
    
    User->>CLI: "operate --voice"
    CLI->>Main: "Call with voice_mode=True"
    
    Main->>Main: "Import WhisperMic"
    Main->>WhisperMic: "Initialize mic instance"
    
    Main->>User: "Listening for your command..."
    User->>WhisperMic: "Speak objective"
    WhisperMic->>Main: "objective = mic.listen()"
    
    Main->>Main: "system_prompt = get_system_prompt(model, objective)"
    Main->>Main: "messages = [system_message]"
    
    loop Operation Loop
        Main->>OS: "Capture screenshot"
        OS->>Main: "Return screenshot"
        Main->>AIModel: "operations, session_id = get_next_action()"
        Main->>OS: "stop = operate(operations, model)"
        
        alt stop is True
            Main->>User: "Objective Complete"
            Main-->>CLI: "Exit loop"
        end
    end
```

Sources:
- [operate/operate.py:33-132]()

### Voice Mode System Architecture

```mermaid
graph TD
    User(["User"])
    CLI["operate CLI"]
    Main["main() in operate.py"]
    
    subgraph "Input Methods"
        VoiceMode["Voice Mode"]
        TextMode["Text Mode"]
    end
    
    subgraph "Voice Mode Components"
        WhisperMic["WhisperMic Library"]
        MicListen["mic.listen()"]
    end
    
    subgraph "Core System"
        SystemPrompt["get_system_prompt()"]
        ScreenCapture["Screenshot Capture"]
        ModelAPI["get_next_action()"]
        OperateFunc["operate() function"]
        OSInterface["OperatingSystem class"]
    end
    
    User -->|"operate --voice"| CLI
    CLI -->|"voice_mode=True"| Main
    
    Main -->|"Check voice_mode"| InputDecision{"voice_mode?"}
    InputDecision -->|"True"| VoiceMode
    InputDecision -->|"False"| TextMode
    
    VoiceMode -->|"Import"| WhisperMic
    WhisperMic -->|"Initialize"| MicListen
    MicListen -->|"Transcribed text as objective"| SystemPrompt
    
    TextMode -->|"prompt() for typed objective"| SystemPrompt
    
    SystemPrompt -->|"Creates system_message"| ScreenCapture
    ScreenCapture -->|"Screenshot"| ModelAPI
    ModelAPI -->|"operations"| OperateFunc
    OperateFunc -->|"Controls"| OSInterface
    OSInterface -->|"Feedback"| ScreenCapture
```

Sources:
- [operate/operate.py:33-136]()
- [operate/utils/operating_system.py:9-63]()

## Error Handling in Voice Mode

Voice Mode includes robust error handling for two primary scenarios:

1. **Missing Dependencies**: If the WhisperMic module cannot be imported, the system displays an error message instructing the user to install the required dependencies and exits gracefully.

2. **Voice Capture Failures**: If an exception occurs during the `mic.listen()` call, the system catches it, displays the error, and exits the operation.

This two-level error handling ensures users receive clear feedback on any issues with Voice Mode setup or execution.

Sources:
- [operate/operate.py:46-60]()
- [operate/operate.py:82-91]()

## Integration with Core Components

Voice Mode maintains the core operational flow of the Self-Operating Computer, only changing how the initial objective is captured. After the voice input is transcribed to text, the remaining process is identical to text input:

| Component | Role in Voice Mode | Integration Point |
|-----------|-------------------|-------------------|
| CLI | Passes `voice_mode=True` to main function | Command-line argument processing |
| WhisperMic | Converts speech to text | Used only during initial objective capture |
| Main Function | Controls input method selection | Conditional logic based on `voice_mode` |
| System Prompt | Uses transcribed text as objective | Constructed with text from either input method |
| AI Model | Processes input identically | No awareness of input source |
| Operating System | Executes actions | No change in behavior |

Sources:
- [operate/operate.py:33-97]()
- [operate/operate.py:107-131]()

## Data Flow Comparison

The following diagram illustrates how Voice Mode fits into the overall data flow of the Self-Operating Computer, showing the parallel paths for voice and text input:

```mermaid
flowchart TD
    Start([User starts operate])
    InputChoice{"--voice flag?"}
    VoiceInput["Capture voice with WhisperMic"]
    TextInput["Capture text with prompt()"]
    Transcribe["Transcribe speech to text"]
    Objective["User Objective as Text"]
    SystemPrompt["Build System Prompt"]
    MainLoop["Main Operational Loop"]
    End([Task Complete])
    
    Start --> InputChoice
    InputChoice -->|"Yes"| VoiceInput
    InputChoice -->|"No"| TextInput
    
    VoiceInput --> Transcribe
    Transcribe --> Objective
    TextInput --> Objective
    
    Objective --> SystemPrompt
    SystemPrompt --> MainLoop
    MainLoop -->|"Loop until completion"| End
```

Sources:
- [operate/operate.py:33-136]()

## Usage Guide

To use Voice Mode:

1. Ensure all required dependencies are installed
2. Run the command with the voice flag:
```
operate --voice
```
3. When prompted with "Listening for your command...", speak your objective clearly
4. The system will transcribe your speech and use it as the objective for the Self-Operating Computer

The model and other parameters can be combined with the voice flag:
```
operate --voice -m gpt-4-with-ocr
```

Sources:
- [README.md:111-137]()
- [operate/operate.py:82-86]()

## Conclusion

Voice Mode Integration provides a hands-free alternative for interacting with the Self-Operating Computer. The implementation leverages the WhisperMic library to handle speech recognition while maintaining the same operational flow as text input. This feature enhances accessibility and convenience for users who prefer speaking their objectives rather than typing them.

The voice input is seamlessly integrated into the existing architecture, requiring minimal changes to the core system while providing a significant enhancement to the user experience.