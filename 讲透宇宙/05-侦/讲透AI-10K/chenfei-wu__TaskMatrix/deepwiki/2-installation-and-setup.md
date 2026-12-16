<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/README.md](LowCodeLLM/README.md)
- [LowCodeLLM/config.template](LowCodeLLM/config.template)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [visual_chatgpt.py](visual_chatgpt.py)

</details>



This document provides a comprehensive guide for installing and configuring the TaskMatrix repository components. It covers both primary systems in the repository: Visual ChatGPT and LowCodeLLM. For conceptual understanding of these systems, see [Overview](#1).

## System Overview

TaskMatrix consists of two main components with different installation procedures:

```mermaid
graph TB
    subgraph "TaskMatrix Installation"
        VC["Visual ChatGPT"]
        LC["LowCodeLLM"]
        
        VC -->|"Python environment<br>foundation models"| VCSetup["Visual ChatGPT Setup"]
        LC -->|"Docker-based<br>container"| LCSetup["LowCodeLLM Setup"]
    end
    
    VCSetup --> VCAPI["OpenAI API Key"]
    LCSetup --> LCAPI["OpenAI/Azure OpenAI"]
    
    VCAPI --> VCRun["Run Visual ChatGPT"]
    LCAPI --> LCRun["Run LowCodeLLM"]
```

Sources: [README.md:50-100](), [LowCodeLLM/README.md:14-36]()

## Prerequisites

Before installing TaskMatrix components, ensure you have the following prerequisites:

| Requirement | Visual ChatGPT | LowCodeLLM |
|-------------|----------------|------------|
| Python      | 3.8 | 3.8+ (via Docker) |
| GPU Support | Optional, recommended for performance | Not required |
| API Keys    | OpenAI API Key | OpenAI API Key or Azure OpenAI Service credentials |
| Docker      | Not required | Required |
| Disk Space  | ~10GB (with models) | ~2GB |

Sources: [README.md:59-65](), [LowCodeLLM/README.md:25-27]()

## Installation Process

### 1. Clone the Repository

Start by cloning the TaskMatrix repository:

```bash
git clone https://github.com/microsoft/TaskMatrix.git
```

Sources: [README.md:53-54]()

### 2. Visual ChatGPT Setup

Visual ChatGPT requires a Python environment with specific dependencies and foundation models.

#### 2.1 Environment Setup

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to visual-chatgpt directory"]
    B --> C["Create conda environment"]
    C --> D["Activate environment"]
    D --> E["Install requirements"]
    E --> F["Configure OpenAI API Key"]
    F --> G["Launch Visual ChatGPT"]
```

Follow these steps to set up the Visual ChatGPT environment:

1. Navigate to the visual-chatgpt directory:
   ```bash
   cd visual-chatgpt
   ```

2. Create a new Python environment:
   ```bash
   conda create -n visgpt python=3.8
   ```

3. Activate the environment:
   ```bash
   conda activate visgpt
   ```

4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   pip install git+https://github.com/IDEA-Research/GroundingDINO.git
   pip install git+https://github.com/facebookresearch/segment-anything.git
   ```

5. Configure your OpenAI API key:
   - For Linux/macOS:
     ```bash
     export OPENAI_API_KEY=your_openai_api_key
     ```
   - For Windows:
     ```bash
     set OPENAI_API_KEY=your_openai_api_key
     ```

Sources: [README.md:57-74]()

#### 2.2 Launch Options

You can launch Visual ChatGPT with different configurations depending on your hardware capabilities. The `--load` parameter specifies which foundation models to load and where (CPU or GPU).

```bash
# For CPU users
python visual_chatgpt.py --load ImageCaptioning_cpu,Text2Image_cpu

# For GPU users (e.g., Google Colab with Tesla T4)
python visual_chatgpt.py --load "ImageCaptioning_cuda:0,Text2Image_cuda:0"
```

The model loading format follows this pattern:
```
ModelName_device
```
Where:
- `ModelName` is one of the available foundation models
- `device` is either `cpu` or `cuda:N` (where N is the GPU device number)

Multiple models are separated by commas.

Sources: [README.md:76-98](), [visual_chatgpt.py:245-299]()

#### 2.3 GPU Memory Requirements

Visual foundation models have different GPU memory requirements. Plan your model loading based on your available GPU memory:

| Foundation Model        | GPU Memory (MB) |
|------------------------|-----------------|
| ImageEditing           | 3981            |
| InstructPix2Pix        | 2827            |
| Text2Image             | 3385            |
| ImageCaptioning        | 1209            |
| Image2Canny            | 0               |
| CannyText2Image        | 3531            |
| Image2Line             | 0               |
| LineText2Image         | 3529            |
| VisualQuestionAnswering| 1495            |
| *And others...*        | *Varies*        |

For the full list, refer to the README.md file.

Sources: [README.md:102-127]()

### 3. LowCodeLLM Setup

LowCodeLLM is deployed using Docker, which simplifies the setup process by encapsulating all dependencies.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to LowCodeLLM directory"]
    B --> C["Build Docker image"]
    C --> D["Configure API access"]
    D --> E["Run Docker container"]
    E --> F["Access web interface"]
```

Follow these steps to set up LowCodeLLM:

1. Navigate to the LowCodeLLM directory:
   ```bash
   cd LowCodeLLM
   ```

2. Build the Docker image:
   ```bash
   docker build -t lowcode:latest .
   ```

3. Run the Docker container with API configuration:
   
   - **Option 1**: Using OpenAI API directly:
     ```bash
     docker run -p 8888:8888 --env OPENAIKEY=your_openai_api_key lowcode:latest
     ```
   
   - **Option 2**: Using Azure OpenAI Service:
     - Create a configuration file by copying the template:
       ```bash
       cp config.template config.ini
       ```
     - Edit config.ini with your Azure OpenAI Service details
     - Run the container with the configuration:
       ```bash
       docker run -p 8888:8888 --env-file config.ini lowcode:latest
       ```

4. Access the web interface by navigating to:
   ```
   http://localhost:8888/
   ```

Sources: [LowCodeLLM/README.md:18-35](), [LowCodeLLM/config.template:1-5]()

## System Architecture

### Visual ChatGPT Architecture

The Visual ChatGPT system connects language models with visual foundation models through a central ConversationBot that manages tools:

```mermaid
graph TD
    subgraph "visual_chatgpt.py"
        CB["ConversationBot"]
        LLM["OpenAI LLM<br>Interface"]
        TM["Tool Manager"]
    end
    
    subgraph "Visual Foundation Models"
        IC["ImageCaptioning"]
        T2I["Text2Image"]
        IP2P["InstructPix2Pix"]
        VQA["VisualQuestionAnswering"]
        Seg["Segmenting"]
        Other["Other Models..."]
    end
    
    CB --> LLM
    CB --> TM
    TM --> IC
    TM --> T2I
    TM --> IP2P
    TM --> VQA
    TM --> Seg
    TM --> Other
    
    User["User"] <--> |"Gradio UI"| CB
```

This architecture allows Visual ChatGPT to process both text and image inputs, using the appropriate foundation models as needed.

Sources: [visual_chatgpt.py:138-320](), [README.md:44-47]()

### LowCodeLLM Architecture

LowCodeLLM provides a Docker-containerized system with planning and executing components:

```mermaid
graph TD
    subgraph "Docker Container"
        API["Flask API<br>Server"]
        Planning["planningLLM"]
        Executing["executingLLM"]
        WebUI["Web Interface"]
    end
    
    subgraph "External Services"
        OAI["OpenAI API / Azure OpenAI"]
    end
    
    User["User"] <--> |"Browser"| WebUI
    WebUI <--> API
    API <--> Planning
    API <--> Executing
    Planning <--> OAI
    Executing <--> OAI
```

This architecture enables a human-in-the-loop approach to working with LLMs through a visual workflow interface.

Sources: [LowCodeLLM/README.md:38-47]()

## Verification and Troubleshooting

After installation, verify that the systems are working correctly:

### Visual ChatGPT Verification

1. Check that Visual ChatGPT launches without errors
2. Verify that the specified models are loaded correctly
3. Test a simple prompt, such as generating an image or captioning an uploaded image

Common issues:
- Missing dependencies: Ensure all requirements are installed
- OpenAI API key not recognized: Verify the environment variable is set correctly
- GPU memory issues: Try loading fewer models or use CPU mode

### LowCodeLLM Verification

1. Ensure the Docker container is running (`docker ps`)
2. Access the web interface at http://localhost:8888/
3. Try creating a simple workflow to verify communication with the API

Common issues:
- Docker container fails to start: Check logs with `docker logs`
- API connection issues: Verify your API key and/or Azure configuration
- Web interface not loading: Check if port 8888 is available

## Conclusion

You have now successfully set up the TaskMatrix repository components. For information on using these systems, refer to the relevant documentation sections:

- For Visual ChatGPT usage, see [Visual ChatGPT Architecture](#1.1.1)
- For LowCodeLLM usage, see [LowCodeLLM System](#1.2)

Sources: [README.md:1-47](), [LowCodeLLM/README.md:1-16]()

---

