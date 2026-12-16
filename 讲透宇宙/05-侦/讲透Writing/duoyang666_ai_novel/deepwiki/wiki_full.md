# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This document provides a comprehensive introduction to the AI Novel (多样智能) system, its architecture, and core functionalities. AI Novel is a local, free AI-powered application focused on content creation, knowledge management, and AI-driven conversations.

## Introduction

AI Novel (多样智能) is an integrated application designed to leverage artificial intelligence for creative writing, knowledge organization, and interactive conversations. The system operates entirely locally, prioritizing data privacy while providing advanced AI capabilities through various AI model integrations.

Key aspects of the system include:
- Completely local operation with no server dependencies
- Free to use without subscription requirements
- Support for multiple AI platforms (both cloud-based and local)
- Specialized tools for novel writing and content creation
- Advanced knowledge management capabilities
- AI-powered group chat functionality

For installation instructions and system requirements, see [System Requirements and Installation](#1.1).

Sources: [README.md:4-8]()

## System Architecture Overview

The AI Novel system is built on a modified version of OpenWebUI with custom extensions to support specialized content creation and knowledge management capabilities.

### High-Level Architecture

```mermaid
graph TD
    A["多样智能 Main Application"] --> B["AI Content Creation"]
    A --> C["Knowledge Management"]
    A --> D["AI Group Chat"]
    A --> E["External AI Integration"]
    
    B --> B1["Novel Writing"]
    B --> B2["Creation Library"]
    B --> B3["Character Settings"]
    
    C --> C1["Knowledge Base"]
    C --> C2["Knowledge Graph"]
    C --> C3["Book Analysis Library"]
    
    D --> D1["Custom Roles"]
    D --> D2["Special Prompting"]
    D --> D3["Chat Memory"]
    
    E --> E1["OpenAI"]
    E --> E2["Google Gemini"]
    E --> E3["Local GGUF Models"]
    E --> E4["Other AI Platforms"]
```

The system is organized into four primary subsystems:
1. **AI Content Creation** - Tools for novel writing and content generation
2. **Knowledge Management** - Components for organizing and accessing information
3. **AI Group Chat** - Interactive conversation features with custom roles
4. **External AI Integration** - Connectors to various AI models and platforms

Sources: [README.md:16-46](), [README.md:153-164]()

### Core Components and Data Flow

```mermaid
flowchart TD
    User["User"] <--> UI["Modified OpenWebUI Interface"]
    UI <--> Core["Core Application Logic"]
    
    subgraph "AI Processing Layer"
        Core --> AIDispatcher["AI Dispatcher"]
        AIDispatcher --> AIAgents["AI Agents"]
        AIAgents --> AIClients["AI Platform Clients"]
        
        AIClients --> OpenAIClient["OpenAI Client"]
        AIClients --> GeminiClient["Google Gemini Client"]
        AIClients --> LocalClient["Local Models Client"]
        AIClients --> OtherClients["Other API Clients"]
    end
    
    subgraph "Data Storage Layer"
        Core --> KnowledgeBase["Knowledge Base"]
        Core --> VectorStorage["Vector Storage"]
        Core --> DocumentStorage["Document Storage"]
        Core --> SettingsStorage["Settings Storage"]
        
        KnowledgeBase --> ChunkProcessor["Text Chunk Processor"]
        VectorStorage --> Embeddings["Text Embeddings"]
    end
    
    OpenAIClient --> |"API Calls"| ExternalAPIs["External AI APIs"]
    GeminiClient --> |"API Calls"| ExternalAPIs
    OtherClients --> |"API Calls"| ExternalAPIs
    
    LocalClient --> |"Local Processing"| LocalModels["Local GGUF Models"]
```

This diagram illustrates how data flows through the system. User interactions are processed through the modified OpenWebUI interface, which communicates with the core application logic. The AI Processing Layer handles requests to various AI platforms, while the Data Storage Layer manages the system's knowledge and configuration.

Sources: [README.md:219-228](), [README.md:144-150](), [README.md:214-217]()

## Key Features

AI Novel provides several key capabilities organized by functional area:

### AI Content Creation

- **Novel Writing System**: Structured approach to novel creation including synopsis, outlines, drafts, and polishing
- **Character and Plot Development**: Tools for creating and managing character profiles and plot structures
- **Creation Library**: Storage and management of creative content with retrieval capabilities

For detailed information about content creation features, see [AI Content Creation](#2).

Sources: [README.md:17-20](), [README.md:74-84]()

### Knowledge Management

- **Knowledge Base**: System for importing, storing, and retrieving reference materials
- **Knowledge Graph**: Visual representation of relationships between knowledge entities
- **Book Analysis Library**: Tools for analyzing and extracting information from existing books
- **Text Vectorization**: Conversion of text to vector representations for semantic search

For more details on knowledge management capabilities, see [Knowledge Management](#3).

Sources: [README.md:21-23](), [README.md:153-157](), [README.md:198-207]()

### AI Group Chat

- **Custom Role Configuration**: Creation of specialized AI personalities with defined roles
- **Group Conversation**: Multiple AI characters interacting simultaneously
- **Special Prompting**: Advanced prompt engineering for specific chat behaviors

For more information about the AI chat features, see [AI Group Chat](#4).

Sources: [README.md:24-26](), [README.md:81-83]()

### External AI Integration

The system supports multiple AI platforms through a flexible integration architecture:

```mermaid
graph TD
    A["AIDispatcher"] --> B["AIAgents"]
    B --> C["AI Platform Interface Layer"]
    
    C --> |"Configurable API"| D["OpenAI"]
    C --> |"Configurable API"| E["Google Gemini"]
    C --> |"Configurable API"| F["Zhipu GLM"]
    C --> |"Configurable API"| G["Alibaba"]
    C --> |"Configurable API"| H["Baidu"]
    C --> |"Local Processing"| I["Ollama"]
    C --> |"Local Processing"| J["Local GGUF Models"]
    C --> |"Configurable API"| K["SiliconFlow"]
```

This architecture allows the system to work with different AI platforms through a standardized interface. Users can configure API keys for cloud-based services or use local models for offline operation.

For more details on AI platform integration, see [External AI Integration](#5).

Sources: [README.md:27-39](), [README.md:144-150](), [README.md:187-191]()

## Novel Creation Workflow

The novel creation process follows a structured approach:

```mermaid
flowchart TD
    A["Novel Creation Start"] --> B["Generate Synopsis"]
    B --> C["Generate Main Outline"]
    C --> D["Generate Chapter Outlines"]
    D --> E["Generate Detailed Outlines"]
    E --> F["Generate Draft Text"]
    F --> G["Refine and Polish Text"]
    
    H["Knowledge Base"] -.-> |"Reference"| C
    H -.-> |"Reference"| D
    H -.-> |"Reference"| E
    H -.-> |"Reference"| F
    
    I["Book Analysis Library"] -.-> |"Inspiration"| C
    I -.-> |"Inspiration"| D
    I -.-> |"Character References"| F
    
    J["Custom Settings"] --> K["World Settings"]
    J --> L["Character Settings"]
    
    K -.-> C
    K -.-> D
    L -.-> D
    L -.-> F
    
    M["Previous Chapters"] -.-> |"Consistency"| F
```

This workflow integrates with the knowledge base, book analysis library, and custom settings to provide references and maintain consistency throughout the creation process.

Sources: [README.md:91-92](), [README.md:67-70]()

## Technical Implementation

The system is built using a combination of components:

### Core AI Components

| Component | Purpose |
|-----------|---------|
| AiDispatcher | Routes AI requests to appropriate platforms |
| AiAgent | Manages interaction with specific AI models |
| AiAgentConfig | Configures agent parameters and behavior |
| ComAiOpenAi | Handles OpenAI API communication |
| OpenAiClient | Client implementation for OpenAI services |

Sources: [README.md:144-150]()

### Knowledge Processing Components

| Component | Purpose |
|-----------|---------|
| Vector Processing | Manages text vectorization and retrieval |
| Chroma Vector DB | Stores and searches vector embeddings |
| Book Analysis | Analyzes and extracts information from books |
| Chapter Splitting | Divides books into analyzable segments |
| LLM Analysis | Uses AI to analyze and categorize content |

The system is implemented as a desktop application with a compiled size under 100MB, achieved through AOT (Ahead-of-Time) compilation techniques.

Sources: [README.md:214-217](), [README.md:118-119](), [README.md:66-66]()

## System Evolution

AI Novel has undergone continuous development with regular updates introducing new features:

| Version Date | Key Changes |
|--------------|-------------|
| 2025-05-10 | Added guided novel creation, donation channels, favorites list |
| 2025-04-28 | Transition to fully local operation, removed server dependencies |
| 2025-04-23 | Added custom parsing, node merging, knowledge graph enhancements |
| 2025-04-12 | Added image library, enhanced book analysis capabilities |
| 2025-03-30 | Added custom prompt parsing, creative library improvements |
| 2025-03-22 | AOT compilation, improved novel creation settings |
| 2025-03-16 | Enhanced novel creation with outline generation tools |
| 2025-03-06 | Added AI group chat functionality, character generation |
| 2025-02-19 | Added semi-automated creative workflow, chapter management |

The ongoing development focuses on enhancing creative capabilities, knowledge management, and AI integration while maintaining local operation and user privacy.

Sources: [README.md:15-165]()

## Conclusion

AI Novel (多样智能) provides a comprehensive set of tools for AI-assisted content creation, knowledge management, and interactive conversations. By combining local operation with flexible AI integration, the system offers powerful capabilities while prioritizing user privacy and control.

For more specific details about the system components and features, please refer to the other sections of this wiki.

---

# Page: System Requirements and Installation

# System Requirements and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md

</details>



This page details the hardware and software requirements for running the AI Novel (多样智能) system, along with comprehensive installation instructions and configuration guidance. This document focuses on getting the system up and running; for information about specific features, please refer to the relevant feature pages in the wiki.

## System Requirements

### Hardware Requirements

The AI Novel system has been designed to run on modern personal computers, with requirements varying based on whether you're using cloud-based AI services or local models.

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| Processor | Dual-core CPU | Quad-core CPU or better | Local AI models benefit significantly from more powerful CPUs |
| Memory (RAM) | 8GB | 16GB+ | Local GGUF models may require more RAM depending on model size |
| Storage | 5GB free space | 15GB+ free space | Additional space required for local models and knowledge bases |
| Graphics | Integrated GPU | Dedicated GPU | Local AI inference can leverage GPU acceleration |
| Network | Internet connection | Broadband connection | Required for cloud-based AI services |

Sources: [README.md:117-119]()

### Software Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Operating System | Windows 10/11 (64-bit) | System uses AOT compilation for optimal performance |
| .NET Runtime | Not required | Application uses AOT compilation, no separate runtime needed |
| Python | Python 3.x (optional) | Required for certain features like book parsing |
| Python Libraries | LangChain 0.1.7 (optional) | For advanced text processing features |

Sources: [README.md:117-119](), [README.md:209-212]()

## Installation Process

The AI Novel system is distributed as a pre-compiled application package with multiple installation options.

### Installation Flow

```mermaid
flowchart TD
    Start["Start Installation"] --> ChooseMethod["Choose Installation Method"]
    ChooseMethod --> DirectDownload["Direct Download"]
    ChooseMethod --> UseUpgrade["Use Upgrade Utility"]
    
    DirectDownload --> DownloadSource["Select Download Source"]
    DownloadSource --> GitHub["GitHub Release"]
    DownloadSource --> ThirdParty["Third-party Host"]
    
    GitHub --> DownloadZip["Download ZIP Package"]
    ThirdParty --> DownloadZip
    
    DownloadZip --> ExtractZip["Extract ZIP Contents"]
    ExtractZip --> LaunchApp["Launch Application"]
    
    UseUpgrade --> DownloadUpgradeTool["Download Upgrade Utility"]
    DownloadUpgradeTool --> CloseExisting["Close Existing Application"]
    CloseExisting --> RunUpgrader["Run Upgrade Utility"]
    RunUpgrader --> LaunchUpdated["Launch Updated Application"]
    
    LaunchApp --> ConfigSystem["Configure System"]
    LaunchUpdated --> ConfigSystem
```

Sources: [README.md:4-14](), [README.md:10-12]()

### Direct Download Installation

1. Download the application package from one of these sources:
   - GitHub: `https://github.com/duoyang666/ai_novel/releases/download/pub/duoyang.ai.zip`
   - Alternative host: `https://www.123912.com/s/j6nRVv-EpX7H`

2. Extract the ZIP file to a location of your choice

3. Run the main application executable to start the system

Note: The application is a standalone executable with AOT compilation, resulting in a package under 100MB that doesn't require a separate .NET runtime installation.

Sources: [README.md:13](), [README.md:67](), [README.md:100-101]()

### Upgrading Existing Installation

If you already have a previous version installed:

1. Download the upgrade utility:
   - GitHub: `https://github.com/duoyang666/ai_novel/releases/download/pub/upgrade.zip`
   - Alternative host: `https://www.123912.com/s/j6nRVv-vgP7H`

2. Close the main application if it's running

3. Extract and run the upgrade utility

4. Follow the on-screen instructions to complete the upgrade process

Detailed upgrade instructions are available at: `https://fcnwe3cpps5e.feishu.cn/wiki/RypOwZjswihjtdkWjfJc7QVOnJc`

Sources: [README.md:10-12]()

## Post-Installation Configuration

After installation, you'll need to configure various components of the system to take full advantage of its capabilities.

### AI Platform Integration

The AI Novel system supports multiple AI platforms through a unified interface layer. Each platform requires specific configuration steps.

```mermaid
flowchart TD
    User["User"] --> Interface["AI Novel Interface"]
    Interface --> AILayer["AI Platform Integration Layer"]
    
    AILayer --> CloudServices["Cloud AI Services"]
    AILayer --> LocalProcessing["Local AI Processing"]
    
    CloudServices --> OpenAI["OpenAI"]
    CloudServices --> Gemini["Google Gemini"]
    CloudServices --> Zhipu["Zhipu GLM"]
    CloudServices --> Alibaba["Alibaba"]
    CloudServices --> Baidu["Baidu"]
    CloudServices --> SiliconFlow["SiliconFlow"]
    
    LocalProcessing --> Ollama["Ollama"]
    LocalProcessing --> GGUF["Local GGUF Models"]
    
    OpenAI --> OpenAIConfig["API Key + Endpoint URL"]
    Gemini --> GeminiConfig["API Key + Proxy Settings"]
    Zhipu --> ZhipuConfig["API Key + Model Selection"]
    Alibaba --> AlibabaConfig["API Key"]
    Baidu --> BaiduConfig["API Key"]
    SiliconFlow --> SiliconFlowConfig["API Key"]
    
    Ollama --> OllamaConfig["Server Configuration"]
    GGUF --> GGUFConfig["Model File Paths"]
```

Sources: [README.md:145-148](), [README.md:187-191]()

#### Cloud-based AI Platforms

Configure one or more of the following platforms to enable AI capabilities:

| Platform | Configuration Requirements | Notes |
|----------|----------------------------|-------|
| OpenAI | API key, endpoint URL | Ensure endpoint URL doesn't end with "/" |
| Google Gemini | API key | May require proxy in certain regions |
| Zhipu GLM | API key | Supports models: glm-4-flash, glm-4-long, glm-4 |
| Alibaba | API key | |
| Baidu | API key | |
| SiliconFlow | API key | Offers free tokens upon registration |

For OpenAI-compatible endpoints, you must provide:
- API key (from your account on the platform)
- Full endpoint URL (without trailing slash)

Sources: [README.md:143-148](), [README.md:187-191]()

#### Local AI Processing

To use local models instead of cloud services:

1. **Ollama**:
   - Install Ollama on your system
   - Configure the Ollama server address in the AI Novel settings

2. **Local GGUF Models**:
   - Download compatible GGUF model files
   - Configure the model paths in the AI Novel settings

Note: Local models provide better privacy but may have higher system requirements.

Sources: [README.md:151-152]()

### Vector Model Configuration

For knowledge base and semantic search features:

1. Download the M3E vector embedding model:
   - Download link: `https://www.123pan.com/s/j6nRVv-5Bg7H.html` (extraction code: fydy)

2. Place the model in the `vector/m3e` directory within your installation folder

Sources: [README.md:214-217]()

### Python Components (Optional)

Some advanced features require Python with specific libraries:

1. Install Python 3.x

2. Install the required dependencies:
   ```
   pip install langchain==0.1.7 -i https://mirrors.aliyun.com/pypi/simple
   ```

3. Use the appropriate Python scripts for advanced text processing features

Sources: [README.md:209-212]()

## System Components and Integration

The AI Novel system consists of several interconnected components that work together to provide its functionality.

```mermaid
flowchart TD
    Core["多样智能 Core System"] --> UILayer["User Interface Layer"]
    Core --> CoreModules["Core Functional Modules"]
    Core --> StorageLayer["Data Storage Layer"]
    Core --> AILayer["AI Integration Layer"]
    
    CoreModules --> ChatModule["AI Chat Module"]
    CoreModules --> KnowledgeModule["Knowledge Management"]
    CoreModules --> NovelModule["Novel Creation"]
    CoreModules --> GroupModule["AI Group Chat"]
    
    StorageLayer --> KnowledgeBase["Knowledge Base Storage"]
    StorageLayer --> VectorStore["Vector Database"]
    StorageLayer --> BookLibrary["Book Analysis Library"]
    StorageLayer --> CharacterLibrary["Character Library"]
    
    AILayer --> CloudConnectors["Cloud AI Connectors"]
    AILayer --> LocalProcessors["Local AI Processors"]
    
    KnowledgeModule --> KnowledgeBase
    KnowledgeModule --> VectorStore
    
    NovelModule --> BookLibrary
    NovelModule --> CharacterLibrary
    
    CloudConnectors --> APIIntegration["API Integration Points"]
    LocalProcessors --> ModelLoader["Local Model Loader"]
```

Sources: [README.md:4](), [README.md:24-32]()

## Troubleshooting

If you encounter issues during installation or configuration:

1. Check the official documentation at: `https://fcnwe3cpps5e.feishu.cn/wiki/QgH7wA9uniOfFFkiAuocMfI2nsC`

2. For startup errors and solutions, refer to: `https://mp.weixin.qq.com/s/fEFJiHGlArqj1mf2uXeLIQ`

3. For AI platform configuration issues: `https://mp.weixin.qq.com/s/v5o7m-00csVcfjUQZ9bk7g`

Sources: [README.md:7-8](), [README.md:135-136]()

## Next Steps

After completing installation and basic configuration, refer to [Core Features](#1.2) for an overview of the system's capabilities and how to get started using them.

Sources: [README.md:24-32]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This page provides an overview of the main features and capabilities of the AI Novel (多样智能) system. It covers the core functionality that enables AI-powered content creation, knowledge management, group conversations, and integration with various AI platforms. For system requirements and installation, see [System Requirements and Installation](#1.1).

## Feature Overview

The AI Novel system is organized around four primary feature sets that work together to provide a comprehensive environment for AI-assisted content creation and knowledge management:

```mermaid
graph TD
    Root["多样智能 (AI Novel)"] --> A["AI Content Creation"]
    Root --> B["Knowledge Management"]
    Root --> C["AI Group Chat"]
    Root --> D["External AI Integration"]
    
    A --> A1["Novel Writing System"]
    A --> A2["Creation Library"]
    A --> A3["Character Development"]
    
    B --> B1["Knowledge Base"]
    B --> B2["Knowledge Graph"]
    B --> B3["Book Analysis Library"]
    B --> B4["Text Vectorization"]
    
    C --> C1["Custom AI Roles"]
    C --> C2["Advanced Prompting"]
    C --> C3["Group Conversation Memory"]
    
    D --> D1["Multiple AI Platform Support"]
    D --> D2["Local Model Integration"]
    D --> D3["Model Configuration"]
    
    style Root stroke-width:2px
```

Sources: README.md:4-31

## AI Content Creation

The system provides comprehensive tools for AI-assisted content creation, with a focus on novel writing and storytelling.

### Novel Writing System

The novel writing system implements a structured approach to AI-assisted writing:

1. **Synopsis Generation** - Create a concise summary of the story
2. **Main Outline Creation** - Develop the overarching structure
3. **Chapter Outlines** - Break down the story into manageable chapters
4. **Detailed Outlines** - Expand chapter outlines with specific plot points
5. **Draft Text Generation** - Convert outlines into complete prose
6. **Text Refinement** - Polish and improve the generated content

The system offers both guided creation workflows and tools for targeted assistance at specific stages of the writing process.

```mermaid
flowchart LR
    A["Novel Creation Process"] --> B["Synopsis"]
    B --> C["Main Outline"]
    C --> D["Chapter Outlines"]
    D --> E["Detailed Outlines"]
    E --> F["Draft Text"]
    F --> G["Refined Text"]
    
    H["Character Settings"] -.-> D
    H -.-> E
    H -.-> F
    
    I["World Settings"] -.-> C
    I -.-> D
    I -.-> F
    
    J["Knowledge Base"] -.-> |"Reference"| E
    J -.-> |"Reference"| F
    
    K["Book Analysis"] -.-> |"Inspiration"| C
    K -.-> |"Inspiration"| D
```

Sources: README.md:18-21, README.md:74-75, README.md:91-92

### Creation Library

The Creation Library offers:

1. **Content Storage** - Organizes and preserves generated content
2. **Chapter Management** - Tracks and organizes chapters 
3. **Custom Saving** - Allows selective preservation of generated content
4. **Selection-Based Rewriting** - Enables refining specific sections
5. **Knowledge Integration** - Links to knowledge base content

Sources: README.md:51-52, README.md:57, README.md:92-93

### Character Development

The system provides tools for creating and managing character details:

1. **Character Profiles** - AI-assisted generation of character details
2. **Realtime Generation** - Dynamic character creation during writing
3. **Custom Settings** - User-defined character parameters
4. **Sharing** - Export/import of character settings

Sources: README.md:82-83, README.md:39-40

## Knowledge Management

The knowledge management systems serve as the foundation for intelligent content creation by organizing, analyzing, and retrieving information.

```mermaid
graph TD
    A["Knowledge Management"] --> B["Knowledge Base"]
    A --> C["Knowledge Graph"]
    A --> D["Book Analysis Library"]
    
    B --> B1["Document Storage"]
    B --> B2["Custom Parsing"]
    B --> B3["Vectorized Search"]
    
    C --> C1["Node Editing"]
    C --> C2["Relationship Definition"]
    C --> C3["Node Merging"]
    
    D --> D1["Book Segmentation"]
    D --> D2["Chapter Analysis"]
    D --> D3["Character Analysis"]
    D --> D4["Plot Analysis"]
    
    E["Vector Storage"] --> B3
    
    style A stroke-width:2px
```

### Knowledge Base

The Knowledge Base enables:

1. **Document Storage** - Stores and organizes reference materials
2. **Custom Parsing** - Processes documents with user-defined prompts
3. **Search Functionality** - Retrieves relevant information
4. **Knowledge Organization** - Structures information for easy access
5. **AI Reference** - Provides context for AI-generated content

Sources: README.md:36, README.md:56, README.md:111-112

### Knowledge Graph

The Knowledge Graph provides:

1. **Node Editing** - Creates and modifies information nodes
2. **Relationship Definition** - Establishes connections between concepts
3. **Node Merging** - Combines related information
4. **Deletion Controls** - Removes unnecessary nodes
5. **Visual Representation** - Displays relationship networks

Sources: README.md:37-38, README.md:132

### Book Analysis Library

The Book Analysis Library offers:

1. **Book Segmentation** - Divides books into manageable sections
2. **Chapter-Based Analysis** - Analyzes individual chapters
3. **Plot Extraction** - Identifies key plot elements
4. **Character Identification** - Recognizes and extracts character details
5. **Analysis Export** - Exports analysis for reference
6. **Custom Segmentation** - User-defined book parsing options

```mermaid
flowchart TD
    A["Book Upload"] --> B["Book Analysis"]
    B --> C["Text Segmentation"]
    C --> D["AI Analysis"]
    D --> E["Extracted Elements"]
    
    E --> E1["Names"]
    E --> E2["Tags"]
    E --> E3["Action Lines"]
    E --> E4["Character Descriptions"]
    E --> E5["Character Personalities"]
    
    F["Analysis Storage"] --> G["Creation Reference"]
```

Sources: README.md:49-50, README.md:73-75, README.md:112, README.md:149-156

### Text Vectorization

The system implements text vectorization for semantic search:

1. **Embedding Generation** - Creates vector representations of text
2. **Semantic Search** - Finds conceptually similar content
3. **Local Models** - Uses on-device embedding models
4. **Integration** - Connects with other system components

Sources: README.md:111-112, README.md:214-217

## AI Group Chat

The AI Group Chat functionality enables complex multi-agent conversations:

```mermaid
graph TD
    A["AI Group Chat"] --> B["Role Definition"]
    A --> C["Conversation Management"]
    A --> D["Memory Systems"]
    
    B --> B1["Custom AI Roles"]
    B --> B2["Character Settings"]
    B --> B3["Specialized Prompts"]
    
    C --> C1["Multi-Agent Interaction"]
    C --> C2["User Participation"]
    
    D --> D1["Conversation History"]
    D --> D2["Auto-Generated Summaries"]
    D --> D3["Context Maintenance"]
    
    style A stroke-width:2px
```

### Custom AI Roles

The system provides:

1. **Role Creation** - Defines specialized AI participants
2. **Character Integration** - Uses character settings from creation library
3. **Behavior Configuration** - Controls AI response patterns
4. **Role Interaction** - Manages relationships between roles

Sources: README.md:81-83

### Advanced Prompting

The system implements:

1. **Custom Instructions** - User-defined prompting templates
2. **System Prompts** - Built-in effective prompting patterns
3. **Prompt Sharing** - Importing and exporting prompt configurations
4. **Prompt Library** - Collection of effective prompts

Sources: README.md:39-40, README.md:103-104, README.md:109-111, README.md:119-120

### Group Conversation Memory

The system maintains:

1. **Conversation History** - Records interaction context
2. **Local Storage** - Preserves conversations on-device
3. **Summary Generation** - Creates AI-generated conversation summaries
4. **Memory Management** - Organizes and retrieves past interactions

Sources: README.md:79-83, README.md:123-124, README.md:166

## External AI Integration

The system integrates with multiple AI platforms to provide flexible processing options:

```mermaid
graph TD
    A["External AI Integration"] --> B["Cloud AI Services"]
    A --> C["Local AI Processing"]
    
    B --> B1["OpenAI"]
    B --> B2["Google Gemini"]
    B --> B3["Zhipu GLM"]
    B --> B4["Alibaba Models"]
    B --> B5["Baidu Models"]
    B --> B6["SiliconFlow Models"]
    
    C --> C1["Ollama"]
    C --> C2["Local GGUF Models"]
    C --> C3["Model Quantization"]
    
    D["AI Dispatcher"] --> B
    D --> C
    
    style A stroke-width:2px
```

### Multiple AI Platform Support

The system connects to:

1. **OpenAI** - GPT model access with API key configuration
2. **Google Gemini** - Google's AI models
3. **Chinese Platforms** - Zhipu GLM, Alibaba, Baidu integration
4. **Specialized Services** - Additional AI platform support
5. **Custom Endpoints** - Configurable API endpoints

Sources: README.md:27-31, README.md:143-152, README.md:187-191

### Local Model Integration

The system provides:

1. **GGUF Model Support** - Runs compatible local models
2. **Ollama Integration** - Connects to local Ollama instances
3. **Quantized Models** - Supports optimized model variants
4. **Privacy Control** - Keeps data on local device

Sources: README.md:29-31, README.md:145-152, README.md:166

### Model Configuration

The system offers:

1. **API Key Management** - Securely stores service credentials
2. **Custom Parameters** - Controls response length, temperature, etc.
3. **Model Selection** - Chooses appropriate models for tasks
4. **Request Interruption** - Cancels in-progress AI requests

Sources: README.md:61, README.md:68-69

## Technical Implementation

The system's core features are built around a modular architecture of interconnected components:

```mermaid
graph TD
    A["User Interface<br>(Modified OpenWebUI)"] --> B["Core Feature Management"]
    
    B --> C["AI Content Creation<br>Components"]
    B --> D["Knowledge Management<br>Components"]
    B --> E["AI Group Chat<br>Components"]
    B --> F["External AI<br>Integration"]
    
    F --> G["AI Dispatcher"]
    G --> H["AI Platform Clients"]
    
    H --> H1["OpenAI Client"]
    H --> H2["Gemini Client"]
    H --> H3["Local Model Client"]
    H --> H4["Other Platform Clients"]
    
    D --> I["Vector Database<br>(Chroma)"]
    D --> J["Document Processor"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: README.md:219-228

### System Architecture

The system is built on a modified version of OpenWebUI with customizations for novel writing and knowledge management tasks. The architecture prioritizes:

1. **Local Operation** - Core functions operate on-device
2. **Modular Design** - Components can be used independently
3. **Privacy Focus** - Data storage remains under user control
4. **Easy Extension** - New features can be added without restructuring

Sources: README.md:25-31, README.md:122-124

## Summary

The AI Novel (多样智能) system provides a comprehensive environment for AI-assisted content creation with four core feature areas:

| Feature Area | Key Capabilities | Benefits |
|-------------|-----------------|----------|
| AI Content Creation | Novel writing, character development, creation management | Structured creative process, comprehensive writing assistance |
| Knowledge Management | Knowledge base, knowledge graph, book analysis, vectorization | Organized information, contextual reference, intelligent searching |
| AI Group Chat | Custom roles, advanced prompting, conversation memory | Multi-agent interactions, specialized assistants, context retention |
| External AI Integration | Multiple AI platforms, local model support, configuration | Flexibility, privacy options, performance control |

The system's modular architecture allows users to focus on specific features while maintaining integration across the entire application. All core features operate locally, providing both privacy and flexibility.

Sources: README.md:4-31, README.md:166

For more detailed information about specific features, see the corresponding wiki pages in the relevant sections.

---

# Page: AI Content Creation

# AI Content Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- chaishu/test.py
- vector/test.py

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AI Content Creation subsystem within the 多样智能 (AI Novel) application. This subsystem enables users to generate, develop, and refine written content with AI assistance, primarily focusing on novel writing and creative content development. For information about knowledge management features that support content creation, see [Knowledge Management](#3), and for AI group chat capabilities, see [AI Group Chat](#4).

## Overview

The AI Content Creation subsystem offers tools for creating literary content using AI technologies. It implements a structured workflow for novel writing, character development, plot construction, and content refinement. This system leverages both knowledge databases and AI models to produce high-quality written content.

```mermaid
graph TD
    AIContentCreation["AI Content Creation"] --> NovelWritingSystem["Novel Writing System"]
    AIContentCreation --> CharacterAndPlot["Character and Plot Development"]
    AIContentCreation --> CreationLibrary["Creation Library"]
    
    NovelWritingSystem --> SynopsisGenerator["Synopsis Generator"]
    NovelWritingSystem --> OutlineGenerator["Outline Generator"]
    NovelWritingSystem --> ChapterGenerator["Chapter Generator"]
    NovelWritingSystem --> TextRefiner["Text Refiner"]
    
    CharacterAndPlot --> CharacterSettings["Character Settings"]
    CharacterAndPlot --> PlotDevelopment["Plot Development"]
    CharacterAndPlot --> WorldBuilding["World Building Settings"]
    
    CreationLibrary --> CustomInstructions["Custom Instructions"]
    CreationLibrary --> ChapterMemory["Chapter Memory"]
    CreationLibrary --> SettingLibrary["Setting Library"]
    
    SupportSystems["Support Systems"] --> VectorProcessing["Vector Processing"]
    SupportSystems --> BookAnalysis["Book Analysis (Chaishu)"]
    
    VectorProcessing -.-> |"Supports"| CreationLibrary
    BookAnalysis -.-> |"Supports"| CreationLibrary
```

Sources: README.md

## Key Components and Features

The AI Content Creation subsystem consists of several integrated components that work together to support the creative writing process:

| Component | Purpose | Core Features |
|-----------|---------|---------------|
| Novel Writing System | Generate complete novels | Synopsis, outline, chapter, and draft generation |
| Character and Plot Development | Create detailed character profiles and plot structures | Character settings, plot development, world-building |
| Creation Library | Store and organize creative content | Custom instructions, chapter memory, settings library |
| Book Analysis (Chaishu) | Analyze existing books for reference | Chapter splitting, content analysis, character extraction |
| Text Vectorization | Convert text to searchable vector format | Semantic search, reference retrieval |

Sources: README.md, chaishu/test.py, vector/test.py

## Novel Creation Workflow

The AI Content Creation system implements a structured workflow for novel creation, following a progressive refinement approach:

```mermaid
flowchart TD
    StartCreation["Start Creation"] --> GenerateSynopsis["Generate Synopsis"]
    GenerateSynopsis --> GenerateMainOutline["Generate Main Outline"]
    GenerateMainOutline --> GenerateChapterOutlines["Generate Chapter Outlines"]
    GenerateChapterOutlines --> GenerateDetailedOutlines["Generate Detailed Outlines"]
    GenerateDetailedOutlines --> GenerateDraftText["Generate Draft Text"]
    GenerateDraftText --> RefineText["Refine and Polish Text"]
    
    KnowledgeBase["Knowledge Base"] -.-> |"Reference"| GenerateMainOutline
    KnowledgeBase -.-> |"Reference"| GenerateChapterOutlines
    KnowledgeBase -.-> |"Reference"| GenerateDetailedOutlines
    
    BookAnalysisLibrary["Book Analysis Library"] -.-> |"Inspiration"| GenerateMainOutline
    BookAnalysisLibrary -.-> |"Character References"| GenerateDraftText
    
    CustomSettings["Custom Settings"] --> WorldSettings["World Settings"]
    CustomSettings --> CharSettings["Character Settings"]
    
    WorldSettings -.-> GenerateMainOutline
    WorldSettings -.-> GenerateChapterOutlines
    CharSettings -.-> GenerateChapterOutlines
    CharSettings -.-> GenerateDraftText
    
    PreviousChapters["Previous Chapters"] -.-> |"Consistency"| GenerateDraftText
```

Sources: README.md (lines 17-22, 90-92)

## Novel Writing System

The Novel Writing System is the core component for creating complete novels through an AI-assisted workflow. Added in the 2025-02-19 update, it provides a semi-automated process for novel creation.

### Key Features:

1. **Synopsis Generation**: Creates a concise summary of the novel concept
2. **Main Outline Generation**: Develops the primary story structure
3. **Chapter Outline Generation**: Breaks the story into chapters with brief descriptions
4. **Detailed Outline Generation**: Expands chapter outlines with scene details
5. **Draft Text Generation**: Converts outlines into narrative prose
6. **Text Refinement**: Polishes drafts through enhancement and editing

### Integration with Custom Settings

The system allows users to create and incorporate custom settings that influence the generated content:

- **World Settings**: Define the fictional world's rules, history, and environment
- **Character Settings**: Create detailed character profiles with personalities, backgrounds, and motivations
- **Global Settings**: Configure system-wide parameters that affect all content generation

Sources: README.md (lines 17-22, 66-69, 90-92)

## Character and Plot Development

The Character and Plot Development component provides tools for creating and managing characters and storylines.

### Character Creation Features:

1. **Real-time Character Generation**: Added in the 2025-03-06 update, this feature allows users to generate character profiles in real-time, which can be integrated with the AI Group Chat system
2. **Character Settings Library**: Stores character profiles for reuse in different projects
3. **Character Relationships**: Defines connections between characters

### Plot Development Features:

1. **Memory-based Plot Continuation**: Added in the 2025-03-06 update, this feature uses context memory to continue storylines consistently
2. **Plot Point Generation**: Creates key story events and turning points
3. **Emotional Arc Development**: Tracks character emotional progression

```mermaid
flowchart TD
    AIContentCreation["AI Content Creation"] --> ContentGenerators["Content Generators"]
    ContentGenerators --> SynopsisGenerator["Synopsis Generator"]
    ContentGenerators --> OutlineGenerator["Outline Generator"]
    ContentGenerators --> TextGenerator["Text Generator"]
    
    AIContentCreation --> SupportSystems["Support Systems"]
    SupportSystems --> BookAnalysis["Book Analysis (chai_load)"]
    SupportSystems --> TextVectorization["Text Vectorization (chroma_vector_add)"]
    
    BookAnalysis --> ChapterSplitting["Chapter Splitting (spile_file)"]
    BookAnalysis --> LLMAnalysis["LLM Analysis (get_llm_open_ai)"]
    
    TextVectorization --> Embeddings["Embeddings (HuggingFaceEmbeddings)"]
    TextVectorization --> VectorStorage["Vector Storage (Chroma)"]
    
    SupportSystems -.-> |"Enhances"| ContentGenerators
    BookAnalysis -.-> |"Provides References"| ContentGenerators
    TextVectorization -.-> |"Semantic Search"| ContentGenerators
```

Sources: README.md (lines 81-83), chaishu/test.py, vector/test.py

## Creation Library

The Creation Library stores and organizes various types of content for reuse in different projects. It serves as a central repository for creative assets.

### Components:

1. **Custom Instructions**: First added in the 2024-12-30 update, this component allows users to create and save their own writing instructions. Instructions can be used for various purposes:
   - Text expansion ("扩写")
   - Text refinement ("润写")
   - User-defined general instructions

2. **Chapter Memory**: Stores chapter content with context to maintain consistency across a novel

3. **Setting Library**: Added in the 2025-04-23 update, this component allows sharing of character, world-building, and outline settings

4. **Selective Text Editing**: Added in the 2025-04-12 update, this feature enables editing selected portions of text

### Technical Implementation

The Creation Library leverages two key support systems:

1. **Book Analysis System (Chaishu)**:
   - Implemented in chaishu/test.py
   - Uses chapter splitting algorithms to break books into analyzable sections
   - Applies AI analysis to extract characters, plot points, and writing styles
   - Generates reference material for new content creation

2. **Text Vectorization System**:
   - Implemented in vector/test.py
   - Uses HuggingFaceEmbeddings for text embedding generation
   - Stores vectors in a Chroma database for efficient retrieval
   - Provides semantic search capabilities to find relevant reference material

Sources: README.md (lines 119-120, 126-127, 39-40, 51-53), chaishu/test.py, vector/test.py

## Feature Evolution Timeline

The AI Content Creation system has evolved significantly over time, with new features added in successive updates:

| Date | Version | Key Features Added |
|------|---------|-------------------|
| 2024-12-30 | Internal test | Custom prompt words for text expansion and refinement |
| 2025-02-19 | Public test | Semi-automatic creation flow (synopsis → outlines → text → polish) |
| 2025-03-06 | Public test | Real-time character generation, memory-based plot continuation |
| 2025-03-16 | Public test | Chapter outline breakdown, enhanced book analysis library integration |
| 2025-03-22 | Public test | Default setting references to knowledge tags, emotion-based continuation |
| 2025-04-12 | Public test | Selected text editing, knowledge base reference linking |
| 2025-04-23 | Public test | Custom settings sharing (characters, world-building, outlines) |
| 2025-05-10 | Semi-formal | Guided novel creation, favorites list for content |

Sources: README.md (lines 16-72)

## Integration with Other Systems

The AI Content Creation subsystem integrates with other components of the 多样智能 application:

1. **Knowledge Management** ([Knowledge Management](#3)):
   - Leverages knowledge base content as references during content generation
   - Uses knowledge graph relationships to maintain consistency
   - References book analysis library for style and character inspiration

2. **AI Group Chat** ([AI Group Chat](#4)):
   - Character settings can be used in group chat role definitions
   - Group chat discussions can inspire story elements

3. **External AI Integration** ([External AI Integration](#5)):
   - Configurable AI platforms for different generation tasks
   - Supports various AI models with different strengths (creative writing, editing, etc.)
   - Custom model parameters for temperature, max tokens, etc.

Sources: README.md (lines 68-69, 81-83)

## Conclusion

The AI Content Creation subsystem of the 多样智能 application provides a comprehensive set of tools for AI-assisted content creation, with a primary focus on novel writing. Through its structured workflow, integration with knowledge management systems, and customizable settings, it enables users to create high-quality written content efficiently.

The system continues to evolve with new features and improvements, enhancing the creative possibilities for users while maintaining a focus on local operation and user privacy.

---

# Page: Novel Writing System

# Novel Writing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



## Purpose and Scope

The Novel Writing System is a core component of the AI Novel (多样智能) application that provides comprehensive AI-assisted novel creation capabilities. This system enables users to create complete novels through a structured, semi-automated process that leverages AI language models while maintaining creative control.

This document covers the architecture, workflows, features, and technical implementation of the Novel Writing System. For information about specific character and plot development features, see [Character and Plot Development](#2.2).

Sources: [README.md:17-19]()

## System Architecture

The Novel Writing System is a key subsystem within the AI Content Creation component of the overall application architecture. It interfaces with several other subsystems, including the Knowledge Management System and AI Group Chat, to provide a comprehensive novel creation experience.

```mermaid
flowchart TD
    subgraph "AI Content Creation"
        direction TB
        NWS["Novel Writing System"]
        CL["Creation Library"]
        CS["Character Settings"]
    end
    
    subgraph "Knowledge Management"
        KB["Knowledge Base"]
        KG["Knowledge Graph"]
        BAL["Book Analysis Library"]
    end
    
    subgraph "External AI Integration"
        AIP["AI Platform Interface"]
        LLMs["Language Models"]
    end
    
    NWS --- CL
    NWS --- CS
    NWS --- KB
    NWS --- BAL
    NWS --- AIP
    AIP --- LLMs
```

The Novel Writing System integrates with multiple components:
- **Creation Library**: Stores generated content and provides templates for creative workflows
- **Character Settings**: Manages character profiles and development
- **Knowledge Base**: Provides reference materials and factual information
- **Book Analysis Library**: Offers insights from analyzed literary works
- **AI Platform Interface**: Connects to various AI models for text generation

Sources: [README.md:151-157](), [README.md:156-167]()

## Novel Creation Workflow

The Novel Writing System implements a structured, step-by-step workflow for novel creation that progresses from high-level concepts to detailed text. The system supports both fully-guided creation and more flexible approaches.

```mermaid
flowchart TD
    Start["Start Novel Project"] --> Synopsis["Generate Synopsis"]
    Synopsis --> MainOutline["Generate Main Outline"]
    MainOutline --> ChapterOutlines["Generate Chapter Outlines"]
    ChapterOutlines --> DetailedOutlines["Generate Detailed Outlines"]
    DetailedOutlines --> DraftText["Generate Draft Text"]
    DraftText --> Polish["Refine and Polish Text"]
    
    subgraph "Reference Materials"
        KB["Knowledge Base"]
        WS["World Settings"]
        CS["Character Settings"]
        PC["Previous Chapters"]
        BAL["Book Analysis Library"]
    end
    
    KB -.-> MainOutline
    KB -.-> ChapterOutlines
    KB -.-> DetailedOutlines
    KB -.-> DraftText
    
    WS -.-> MainOutline
    WS -.-> ChapterOutlines
    WS -.-> DetailedOutlines
    
    CS -.-> ChapterOutlines
    CS -.-> DetailedOutlines
    CS -.-> DraftText
    
    PC -.-> DraftText
    PC -.-> Polish
    
    BAL -.-> MainOutline
    BAL -.-> ChapterOutlines
    BAL -.-> DraftText
```

The workflow includes the following key stages:
1. **Synopsis Generation**: Create a brief summary of the novel's concept
2. **Main Outline Creation**: Develop the overall structure and major plot points
3. **Chapter Outline Generation**: Break down the main outline into chapter-level plots
4. **Detailed Outline Creation**: Expand chapter outlines with scene-by-scene details
5. **Draft Text Generation**: Convert detailed outlines into full narrative text
6. **Refinement and Polishing**: Edit and enhance the draft for quality and consistency

Each stage leverages AI assistance while allowing for user input and customization.

Sources: [README.md:91-92](), [README.md:156-157]()

## Key Features

### Semi-Automated Creation Process

The Novel Writing System provides a semi-automated workflow that balances AI assistance with user control. The system was introduced in the 2025-02-19 update and has been enhanced with additional capabilities in subsequent releases.

Features include:
- Complete workflow from synopsis to polished text
- Customizable AI generation parameters
- Integration with knowledge base for reference

### Custom Settings Management

The system supports extensive customization of novel settings, including:

| Setting Type | Description | Features |
|--------------|-------------|----------|
| World Settings | Define the world, environment, and rules | Can reference knowledge tags automatically |
| Character Settings | Define characters, traits, and relationships | Supports real-time generation and AI group chat integration |
| Custom Prompts | User-defined instructions for specific writing styles | Supports specialized commands for different creation stages |

### Chapter Management

The Novel Writing System includes comprehensive chapter management features:

- Chapter list viewing and organization
- Chapter-by-chapter breakdown analysis
- Fusion of multiple chapters for analysis
- Memory-based chapter continuation

### Text Generation Controls

The system provides fine-grained control over text generation:

- Customizable maximum output length
- Temperature adjustment for creativity control
- Request interruption for long generations
- Emotional tone controls for scene writing
- Selective rewriting of specific text sections

Sources: [README.md:17-19](), [README.md:61-69](), [README.md:91-96](), [README.md:150-157]()

## Integration with Other Subsystems

The Novel Writing System is designed to work seamlessly with other components of the AI Novel application to enhance the creative process.

```mermaid
flowchart LR
    NWS["Novel Writing System"]
    
    subgraph "Knowledge Management"
        KB["Knowledge Base"]
        KG["Knowledge Graph"]
        BAL["Book Analysis Library"]
    end
    
    subgraph "AI Group Chat"
        AGC["AI Group Chat"]
        CR["Custom Roles"]
    end
    
    subgraph "Book Analysis Tools"
        CS["Chapter Splitting"]
        BS["Book Segmentation"]
        CA["Character Analysis"]
    end
    
    NWS <--> KB
    NWS <--> KG
    NWS <--> BAL
    NWS <--> AGC
    NWS <--> CR
    
    BAL --- CS
    BAL --- BS
    BAL --- CA
```

Key integrations include:

1. **Knowledge Base Integration**
   - Reference factual information during writing
   - Import analyzed content into novel text
   - Custom knowledge tag references

2. **Book Analysis Library Integration**
   - Character and plot inspiration from analyzed books
   - Reference writing styles and techniques
   - Adaptation of existing literary elements

3. **AI Group Chat Integration**
   - Character development through simulated conversations
   - Plot brainstorming with AI agents
   - Collaborative story development

Sources: [README.md:73-75](), [README.md:104-105](), [README.md:151-157]()

## Technical Implementation

The Novel Writing System is implemented through a series of components that handle different aspects of the novel creation process.

### Data Flow Architecture

```mermaid
flowchart TD
    UI["User Interface"] <--> NWP["Novel Writing Process"]
    NWP <--> CL["Creation Library"]
    
    subgraph "Novel Writing Process"
        PS["Project State"]
        WF["Writing Workflows"]
        TG["Text Generation"]
    end
    
    subgraph "AI Backend"
        AID["AI Dispatcher"]
        AA["AI Agents"]
        AIC["AI Clients"]
    end
    
    TG <--> AID
    AID <--> AA
    AA <--> AIC
    
    subgraph "Data Storage"
        PD["Project Data"]
        CS["Custom Settings"]
        KBS["Knowledge Base Storage"]
    end
    
    NWP <--> PD
    NWP <--> CS
    NWP <--> KBS
```

The system components include:

1. **User Interface**: Provides access to novel writing tools and displays generated content
2. **Novel Writing Process**: Manages the creation workflow and coordinates with other components
3. **Creation Library**: Stores templates, generated content, and custom settings
4. **AI Backend**: Handles communication with AI models for text generation
5. **Data Storage**: Persists project data, settings, and references

The system follows a modular design that allows for different aspects of the novel creation process to be handled by specialized components.

### AI Generation Control

The Novel Writing System implements several controls for AI text generation:

| Control | Description | Implementation |
|---------|-------------|----------------|
| Length Control | Limits maximum output size | Custom configuration parameter |
| Temperature | Adjusts randomness and creativity | Model parameter setting |
| Interruption | Allows stopping long generations | Request cancellation handler |
| Context Management | Maintains narrative consistency | Previous text inclusion in prompts |
| Custom Prompts | User-defined instructions | Template system with variable substitution |

These controls allow users to fine-tune the AI's output to match their creative vision.

Sources: [README.md:61-69](), [README.md:91-96]()

## Usage Workflow

The typical usage workflow for the Novel Writing System follows these steps:

1. **Project Initialization**
   - Create a new novel project
   - Define basic settings (genre, style, theme)

2. **World and Character Setup**
   - Create custom world settings
   - Define character profiles
   - Link to knowledge base references

3. **Outline Development**
   - Generate synopsis
   - Create main outline
   - Develop chapter outlines
   - Refine detailed outlines

4. **Content Generation**
   - Generate draft text from outlines
   - Review and edit generated content
   - Add custom modifications

5. **Refinement**
   - Polish generated text
   - Ensure consistency across chapters
   - Apply final styling and formatting

Each step in this workflow leverages AI assistance while allowing for user input and creative direction.

Sources: [README.md:91-96](), [README.md:156-157]()

## Recent Enhancements

The Novel Writing System has been continuously improved with new features and capabilities:

| Update | Feature | Description |
|--------|---------|-------------|
| 2025-05-10 | Guided Creation | Added guided novel creation workflow |
| 2025-04-28 | Open Creation | Opened novel creation functionality to all users |
| 2025-04-23 | Custom Settings Sharing | Support for sharing characters, world views, and outlines |
| 2025-04-12 | Selective Rewriting | Ability to rewrite selected content individually |
| 2025-03-22 | Knowledge Tag Integration | Default references to knowledge tags in settings |
| 2025-03-16 | Advanced Outline Tools | Added breakdown of chapter outline, main outline, and key points |
| 2025-03-06 | Character Generation | Real-time generation of character settings |
| 2025-02-19 | Semi-Automatic Workflow | Complete process from synopsis to polished text |

These enhancements demonstrate the system's evolution from basic text generation to a comprehensive novel creation platform that integrates with the broader knowledge management capabilities of the AI Novel application.

Sources: [README.md:16-22](), [README.md:23-32](), [README.md:33-43](), [README.md:44-55](), [README.md:61-69](), [README.md:70-75](), [README.md:76-85](), [README.md:86-97]()

---

# Page: Character and Plot Development

# Character and Plot Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This document details the Character and Plot Development components within the AI Novel (多样智能) system. It covers the tools and workflows for creating, managing, and utilizing character settings and plot structures for AI-assisted creative writing. For information on the overall novel writing system, see [Novel Writing System](#2.1).

## 1. Overview

The Character and Plot Development subsystem provides structured methods for creating compelling characters and coherent plots through AI assistance. This subsystem serves as the foundation for the novel creation process, working in conjunction with the Knowledge Management system and Novel Writing components.

```mermaid
flowchart TD
    subgraph "Character and Plot Development"
        A["Character Development"] --> A1["Character Settings Generator"]
        A --> A2["Character Library"]
        A --> A3["Character Analysis"]
        
        B["Plot Development"] --> B1["Synopsis Generation"]
        B --> B2["Outline Creation"]
        B --> B3["Chapter Structure"]
        B --> B4["Plot Continuation"]
        
        C["Integration Systems"] --> C1["Knowledge Base Integration"]
        C --> C2["Memory Mechanisms"]
        C --> C3["Book Analysis Reference"]
    end
    
    A1 --> D["Novel Writing Process"]
    B4 --> D
    C1 --> A
    C1 --> B
    C2 --> B4
    C3 --> A3
    C3 --> B3
```

Sources: README.md:74-84, README.md:148-158

## 2. Character Development Features

The system provides comprehensive tools for creating, storing, and managing character profiles that drive narrative development.

### 2.1 Character Settings Generation

The Character Settings Generator creates detailed character profiles either through direct user input or AI generation based on narrative requirements. These profiles can be saved and shared within the system's creation library.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Character Settings UI" as CSU
    participant "AI Agent" as AIA
    participant "Character Library" as CL
    
    U->>CSU: Request character generation
    CSU->>AIA: Send generation parameters
    AIA->>AIA: Generate character profile
    AIA->>CSU: Return character profile
    CSU->>U: Display character profile
    U->>CSU: Edit/Refine character
    U->>CSU: Save character
    CSU->>CL: Store character data
    Note over CL: Character available for<br/>future novel projects
```

Sources: README.md:82-83

### 2.2 Character Library Management

Characters are stored in a dedicated library that allows for organization, retrieval, and application across different writing projects. The library maintains relationships between characters and their associated stories.

Key features include:
- Character profile storage and retrieval
- Character relationship mapping
- Character tags and categorization
- Character sharing and export

Sources: README.md:156-157

### 2.3 Character Analysis from Existing Works

The system can analyze characters from existing literary works, extracting traits, patterns, and development arcs to inform new character creation.

```mermaid
flowchart LR
    A["Book Upload"] --> B["Text Segmentation"]
    B --> C["Character Identification"]
    C --> D["Trait Analysis"]
    D --> E["Character Development Arc"]
    E --> F["Character Profile Creation"]
    F --> G["Character Library Storage"]
```

Sources: README.md:150-157

## 3. Plot Development Features

The plot development subsystem provides tools for creating coherent and engaging narrative structures at multiple levels of detail.

### 3.1 Multi-level Plot Structure Generation

The system employs a hierarchical approach to plot development, starting with high-level concepts and progressively adding detail.

| Plot Level | Description | AI Assistance |
|------------|-------------|---------------|
| Synopsis | Brief overview of the entire story | AI generates based on theme, genre, and character inputs |
| Main Outline | Primary plot points and narrative arc | AI structures major events and character developments |
| Chapter Outlines | Structure and purpose of each chapter | AI organizes content flow and chapter-specific goals |
| Detailed Outlines | Scene-by-scene breakdown with specific elements | AI develops detailed scene components and transitions |

Sources: README.md:18-22, README.md:74-75

### 3.2 Plot Generation Workflow

The plot generation follows a systematic workflow that maintains consistency while allowing for creativity and adaptation.

```mermaid
flowchart TD
    A["Define Initial Parameters"] --> B["Generate Synopsis"]
    B --> C["Generate Main Outline"]
    C --> D["Generate Chapter Outlines"]
    D --> E["Generate Detailed Outlines"]
    E --> F["Draft Writing"]
    
    G["Character Library"] -.-> |"Character References"| B
    G -.-> |"Character Development"| C
    G -.-> |"Character Interactions"| D
    G -.-> |"Character Details"| E
    
    H["Knowledge Base"] -.-> |"Reference Material"| C
    H -.-> |"Background Information"| D
    H -.-> |"Factual Context"| E
    
    I["Book Analysis"] -.-> |"Structural Patterns"| C
    I -.-> |"Chapter Patterns"| D
    
    J["Previous Chapters"] -.-> |"Consistency Check"| D
    J -.-> |"Narrative Continuity"| E
```

Sources: README.md:18-22, README.md:83-84

### 3.3 Plot Continuation Through Memory

The system integrates a memory mechanism that enables plot continuation based on previous narrative elements. This feature ensures consistency in long-form storytelling while providing creative inspiration for new developments.

Key capabilities:
- Reference to previously written content
- Maintenance of character consistency
- Tracking of plot threads and unresolved elements
- Suggestion of plot developments based on established patterns

Sources: README.md:83-84

## 4. Integration with Book Analysis Library

The Character and Plot Development subsystem integrates deeply with the Book Analysis Library to provide reference patterns and inspiration from existing literary works.

### 4.1 Book Disassembly and Analysis Process

```mermaid
flowchart LR
    subgraph "Book Analysis Library"
        A["Book Upload"] --> B["Text Segmentation"]
        B --> C["Analysis Components"]
        
        subgraph "Analysis Components"
            C1["Character Analysis"]
            C2["Plot Structure Analysis"]
            C3["Scene Analysis"]
            C4["Style Analysis"]
        end
        
        C --> D["Knowledge Graph Creation"]
        D --> E["Reference Library"]
    end
    
    subgraph "Character & Plot Development"
        F1["Character Generation"]
        F2["Plot Structure Generation"]
    end
    
    E -.-> |"Character References"| F1
    E -.-> |"Plot Pattern References"| F2
    C1 -.-> F1
    C2 -.-> F2
```

Sources: README.md:148-157

### 4.2 Extracting Character Profiles

The system applies specialized analysis to extract comprehensive character information from existing texts:

- Name and identity extraction
- Character tagging and categorization
- Action line tracking
- Personality trait analysis
- Character relationship mapping
- Descriptive passages collection

Sources: README.md:149-157

### 4.3 Plot Pattern Recognition

The Book Analysis component identifies and catalogs plot structures, enabling users to reference established patterns for new creations:

- Chapter structure analysis
- Scene breakdown and categorization
- Plot arc identification
- Conflict and resolution patterns
- Pacing analysis

Sources: README.md:154-157

## 5. Knowledge Base Integration

Character and plot development components integrate with the system's Knowledge Base to provide context, reference materials, and factual accuracy.

### 5.1 Knowledge Base Referencing

```mermaid
flowchart TD
    A["Knowledge Base"] --> B["Vector Search"]
    A --> C["Graph Relationships"]
    
    B --> D["Contextual References"]
    C --> E["Entity Relationships"]
    
    subgraph "Character Development"
        F["Character Background"]
        G["Character Knowledge"]
        H["Character Expertise"]
    end
    
    subgraph "Plot Development"
        I["Setting Details"]
        J["Historical Context"]
        K["Factual Accuracy"]
        L["Technical Details"]
    end
    
    D -.-> F
    D -.-> I
    D -.-> J
    D -.-> L
    
    E -.-> G
    E -.-> H
    E -.-> K
```

Sources: README.md:39-41

### 5.2 World Settings and Custom Settings Integration

The system connects character and plot elements with customizable world settings to maintain consistency throughout the creative process:

- World rules and logic integration
- Setting-specific character constraints
- Cultural and social context application
- Historical or fictional timeline alignment

Sources: README.md:68-69

## 6. User Workflows

The system supports multiple workflows for character and plot development, allowing users flexibility in their creative process.

### 6.1 Character-First Approach

```mermaid
sequenceDiagram
    participant User
    participant System
    
    User->>System: Create character profiles
    System->>User: Generated character details
    User->>System: Refine and approve characters
    User->>System: Request plot based on characters
    System->>System: Process character relationships
    System->>System: Generate plot possibilities
    System->>User: Provide plot options
    User->>System: Select and refine plot
    System->>User: Complete character and plot package
```

Sources: README.md:82-83

### 6.2 Plot-First Approach

```mermaid
sequenceDiagram
    participant User
    participant System
    
    User->>System: Define plot concept
    System->>User: Generate plot structure
    User->>System: Refine plot structure
    User->>System: Request characters for plot
    System->>System: Analyze character requirements
    System->>System: Generate suitable characters
    System->>User: Provide character options
    User->>System: Select and refine characters
    System->>User: Complete plot and character package
```

Sources: README.md:18-22

### 6.3 Guided Creation Process

The system supports a semi-automatic guided creation process that walks users through character and plot development in a structured manner:

1. Define basic parameters (genre, theme, setting)
2. Generate concept and synopsis
3. Develop main characters
4. Create supporting characters
5. Build main plot outline
6. Develop chapter structure
7. Create detailed outlines
8. Generate draft text

Sources: README.md:91-92

## 7. Technical Implementation

The Character and Plot Development components leverage the AI Agent system to process creation requests and generate appropriate content.

```mermaid
flowchart TD
    A["User Interface"] --> B["Character/Plot Development Request"]
    B --> C["AI Dispatcher"]
    
    C --> D["AI Agent Selection"]
    D --> E["Prompt Construction"]
    E --> F["AI Processing"]
    F --> G["Result Processing"]
    G --> H["Character/Plot Data Storage"]
    H --> I["User Display"]
    
    J["Knowledge Base"] -.-> E
    K["Character Library"] -.-> E
    L["Plot Library"] -.-> E
    M["Book Analysis"] -.-> E
    
    K <-.-> H
    L <-.-> H
```

Sources: README.md:82-83, README.md:91-92

## 8. Future Developments

The Character and Plot Development system continues to evolve with planned enhancements:

- Advanced character psychological profiling
- Dynamic character evolution throughout a narrative
- Multi-layered plot structure templates
- Genre-specific character and plot patterns
- Interactive character and plot development tools
- Expanded integration with external knowledge sources

## 9. Summary

The Character and Plot Development subsystem provides comprehensive tools for creating, managing, and utilizing character profiles and plot structures in AI-assisted creative writing. By integrating with the Knowledge Base, Book Analysis Library, and Novel Writing components, it enables users to create coherent, engaging narratives with well-developed characters and structured plots.

The system supports multiple workflows and approaches to creative writing, allowing for flexibility while maintaining consistency through AI assistance and structured development processes.

Sources: README.md:18-22, README.md:82-84, README.md:91-92, README.md:148-157

---

# Page: Knowledge Management

# Knowledge Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- chaishu/test.py
- vector/test.py

</details>



## Purpose and Overview

The Knowledge Management system in the AI Novel (多样智能) application provides comprehensive tools for organizing, analyzing, and retrieving information to support AI-driven content creation. This subsystem enables users to build structured knowledge repositories, create semantic relationships between concepts, and analyze literary works to extract valuable insights. For information on how this knowledge is applied to content creation, see [AI Content Creation](#2).

The knowledge management capabilities serve as the foundation for informed AI content generation, enabling context-aware responses and providing reference materials that enhance the quality and consistency of AI-generated content.

```mermaid
graph TD
    A["Knowledge Management System"] --> B["Knowledge Base"]
    A --> C["Knowledge Graph"]
    A --> D["Book Analysis Library"]
    
    B --> B1["Text Storage"]
    B --> B2["Vector Search"]
    B --> B3["Custom Parsing"]
    
    C --> C1["Node Editing"]
    C --> C2["Relationship Definition"]
    C --> C3["Node Merging"]
    
    D --> D1["Book Segmentation"]
    D --> D2["Character Analysis"]
    D --> D3["Plot Analysis"]
    D --> D4["Content Vectorization"]
    
    B2 -.-> |"Reference"| E["AI Content Creation"]
    C -.-> |"Reference"| E
    D -.-> |"Reference"| E
    
    style A stroke-width:2px
```

Sources: README.md

## Core Components

The Knowledge Management system consists of three primary components that work together to provide a comprehensive information management solution:

1. **Knowledge Base**: Stores and organizes text information with advanced search capabilities
2. **Knowledge Graph**: Creates and maintains relationships between knowledge entities
3. **Book Analysis Library**: Analyzes literary works to extract structured information

### Knowledge Base

The Knowledge Base component provides storage, retrieval, and processing of textual information. It enables users to import, organize, and search through collections of text documents to find relevant information for content creation.

#### Text Storage and Import

The Knowledge Base supports:
- Text file import with automatic encoding detection
- Support for multiple file formats including TXT, WORD, and others
- Customizable text chunking for optimal processing
- Manual and automatic text parsing

#### Vector Search

The system uses modern embedding techniques to create semantic representations of text:

```mermaid
flowchart LR
    A["Text Document"] --> B["Text Chunking"]
    B --> C["Vector Embedding"]
    C --> D["Vector Storage"]
    D --> E["Similarity Search"]
    
    subgraph "Search Process"
        F["User Query"] --> G["Query Embedding"]
        G --> H["Vector Similarity Calculation"]
        H --> I["Relevant Results"]
    end
    
    D -.-> H
```

Sources: vector/test.py

The vector embedding process utilizes the M3E model for text vectorization, which transforms text chunks into high-dimensional vectors that capture semantic meaning. These vectors are stored in a Chroma vector database, allowing for efficient similarity searches.

Key implementation features include:
- Configurable chunk size (default 500 characters)
- Configurable chunk overlap
- Multiple separator options ("\n", " ", "。", "，")
- Persistent vector storage for reuse

#### Custom Parsing

Added in recent updates, the Knowledge Base supports custom prompt-based parsing that allows users to:
- Define custom interpretation rules for imported knowledge
- Apply AI-powered analysis to extract specific types of information
- Create structured data from unstructured text

Sources: README.md (lines 31-32, 56-57)

### Knowledge Graph

The Knowledge Graph component provides a visual and structured representation of relationships between knowledge entities. It allows users to create, edit, and manage conceptual networks to support AI-driven content creation.

```mermaid
flowchart TD
    A["Knowledge Graph"] --> B["Nodes"]
    A --> C["Relationships"]
    
    B --> B1["Create Node"]
    B --> B2["Edit Node"]
    B --> B3["Delete Node"]
    B --> B4["Merge Nodes"]
    
    C --> C1["Define Relationship Types"]
    C --> C2["Create Relationships"]
    C --> C3["Edit Relationships"]
    
    D["Node Visualization"] --> D1["Graph View"]
    D --> D2["Node Information View"]
    
    A --> D
```

Sources: README.md (lines 72-73)

Key functionalities include:
- Node creation, editing, and deletion
- Relationship definition between nodes
- Node merging for consolidating similar concepts
- Graph visualization for exploring relationships
- Repeated parsing to update and refine the knowledge graph

The Knowledge Graph is particularly useful for:
- Organizing character relationships in stories
- Mapping plot developments and dependencies
- Creating concept hierarchies and networks
- Visualizing complex information structures

### Book Analysis Library

The Book Analysis Library (also referred to as the "拆书库" or "Book Disassembly Library") is specialized for analyzing literary works to extract structured information that can be used for content creation.

```mermaid
flowchart TD
    A["Book Analysis Library"] --> B["Book Importing"]
    A --> C["Automated Analysis"]
    A --> D["Analysis Results"]
    A --> E["Export Options"]
    
    B --> B1["Text File Import"]
    B --> B2["Chapter Detection"]
    B --> B3["Text Segmentation"]
    
    C --> C1["Character Analysis"]
    C --> C2["Plot Analysis"]
    C --> C3["Timeline Generation"]
    C --> C4["Style Analysis"]
    
    D --> D1["Character Information"]
    D --> D2["Plot Structure"]
    D --> D3["Timeline Data"]
    D --> D4["Stylistic Elements"]
    
    E --> E1["Export Summary"]
    E --> E2["Export Plot"]
    E --> E3["Export to Knowledge Graph"]
```

Sources: chaishu/test.py, README.md (lines 104-105, 152-156)

The Book Analysis Library processes literary works through several steps:
1. **Book Importing and Segmentation**: Imports book files and splits them into chapters using pattern recognition
2. **Automated Analysis**: Uses AI to analyze characters, plot, and writing style
3. **Data Extraction**: Extracts character details, plot elements, timelines, and stylistic patterns
4. **Results Organization**: Organizes analysis results for reference in content creation
5. **Export Options**: Provides multiple export formats including direct integration with the Knowledge Graph

The system performs several types of analysis:
- **Name Detection**: Identifies and catalogs character names
- **Tag Generation**: Creates descriptive tags for content categorization
- **Action Line Analysis**: Identifies and analyzes plot progressions
- **Character Description**: Extracts and synthesizes character traits and descriptions
- **Character Personality Analysis**: Generates personality profiles of characters
- **Timeline Construction**: Creates chronological mapping of events

## Text Vectorization

Text vectorization is a critical technology underpinning the Knowledge Management system. It enables semantic search and AI-powered information retrieval by converting text into numerical vectors that capture meaning.

```mermaid
flowchart LR
    A["Text Input"] --> B["Text Chunking"]
    B --> C["Vector Embedding"]
    C --> D["Vector Database"]
    
    E["Query Input"] --> F["Query Embedding"]
    F --> G["Similarity Calculation"]
    
    D --> G
    G --> H["Ranked Results"]
```

Sources: vector/test.py

The vectorization implementation uses:
- HuggingFaceEmbeddings with the M3E model
- Chroma vector database for storage and retrieval
- CPU-based processing (configurable)
- Persistent storage of vector embeddings

Performance benchmarks from the code comments:
- 215KB file: ~50 seconds vectorization time
- 431KB file: ~93 seconds vectorization time
- 862KB file: ~186 seconds vectorization time
- 2.65MB file: ~665 seconds vectorization time

## Integration with AI Content Creation

The Knowledge Management system integrates closely with the AI Content Creation component, providing contextual information to enhance content generation.

```mermaid
flowchart LR
    subgraph "Knowledge Management"
        A["Knowledge Base"] 
        B["Knowledge Graph"]
        C["Book Analysis Library"]
    end
    
    subgraph "AI Content Creation"
        D["Novel Writing"]
        E["Character Development"]
        F["Plot Generation"]
        G["Content Refinement"]
    end
    
    A --> |"Reference Material"| D
    A --> |"Facts & Context"| G
    
    B --> |"Relationship Context"| E
    B --> |"Consistency Checking"| G
    
    C --> |"Character Templates"| E
    C --> |"Plot Patterns"| F
    C --> |"Style Reference"| G
```

Sources: README.md

The integration points include:
- **Knowledge Base References in AI Dialogue**: AI conversations can reference knowledge base entries to provide factual support
- **Knowledge Graph Integration**: Character and plot relationships from the knowledge graph inform content creation
- **Book Analysis for Inspiration**: The book analysis library provides character and plot patterns that can serve as inspiration
- **Custom Settings**: Knowledge tags can be referenced in custom settings for content creation

## Technical Implementation

### Data Storage and Processing

The Knowledge Management system employs several data storage and processing approaches:

1. **File System Storage**:
   - Text files for raw document storage
   - Directory-based organization for analysis results
   - Export files for analysis outcomes

2. **Vector Database**:
   - Chroma vector database for embedding storage
   - Similarity search functionality
   - Persistent storage of vector data

3. **In-Memory Processing**:
   - Text splitting and processing
   - Pattern recognition for chapter detection
   - AI analysis integration

### AI Model Integration

The Knowledge Management system leverages AI models for various analysis tasks:

```mermaid
flowchart TD
    A["Knowledge Management"] --> B["AI Integration"]
    
    B --> C["Text Analysis"]
    B --> D["Knowledge Extraction"]
    B --> E["Custom Parsing"]
    
    C --> C1["LLM-Based Analysis"]
    C --> C2["Vector Embedding"]
    
    D --> D1["Entity Recognition"]
    D --> D2["Relationship Extraction"]
    
    E --> E1["Custom Prompt Templates"]
    E --> E2["AI-Powered Parsing"]
    
    F["AI Models"] --> C1
    F --> D1
    F --> E2
    
    G["Local Embedding Models"] --> C2
```

Sources: chaishu/test.py, vector/test.py

The system utilizes:
- Large Language Models for text analysis and interpretation
- Local embedding models (M3E) for vector representation
- Custom prompt templates for specialized analysis
- ChainLLM-based processing workflows

## User Interaction

Users interact with the Knowledge Management system through several interfaces:

1. **Knowledge Base Interface**:
   - File import and management
   - Search functionality
   - Custom parsing configuration

2. **Knowledge Graph Interface**:
   - Node creation and editing
   - Relationship management
   - Graph visualization

3. **Book Analysis Interface**:
   - Book import and processing
   - Analysis configuration
   - Results visualization and export

Each interface provides a set of tools specific to its knowledge management function, allowing users to effectively organize, analyze, and utilize information for AI-powered content creation.

## Summary

The Knowledge Management system provides a comprehensive set of tools for organizing, analyzing, and utilizing information to support AI-driven content creation. Through its three main components—Knowledge Base, Knowledge Graph, and Book Analysis Library—it enables users to build structured knowledge repositories, create semantic relationships between concepts, and extract valuable insights from literary works.

The system leverages modern technologies such as vector embeddings and AI analysis to provide powerful knowledge management capabilities that enhance the quality and consistency of AI-generated content.

---

# Page: Knowledge Base and Graph

# Knowledge Base and Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



## Purpose and Scope

This document details the Knowledge Base and Knowledge Graph components of the AI Novel (多样智能) system. These components form the foundation of the system's knowledge management capabilities, enabling structured information storage, retrieval, and relationship mapping. This documentation covers the architectural design, key functionalities, and integration points with other system components. For information on text vectorization specifically, see [Text Vectorization](#3.3).

## Overview

The Knowledge Base and Knowledge Graph components provide comprehensive knowledge management capabilities, serving as foundational elements for AI-assisted content creation, reference retrieval, and relationship mapping.

```mermaid
graph TD
    subgraph "Knowledge Management System"
        KMS["Knowledge Management System"] --> KB["Knowledge Base"]
        KMS --> KG["Knowledge Graph"]
        
        KB --> TextStore["Text Storage"]
        KB --> VectorSearch["Vector Search"]
        KB --> CustomParse["Custom Parsing"]
        
        KG --> NodeEdit["Node Editing"]
        KG --> RelDefine["Relationship Definition"]
        KG --> NodeMerge["Node Merging"]
        
        TextStore -.-> ContentRef["Content Reference"]
        VectorSearch -.-> ContentRef
        NodeEdit -.-> ContentRef
        RelDefine -.-> ContentRef
    end
    
    ContentRef -.-> AiContent["AI Content Creation"]
    ContentRef -.-> AiDialog["AI Dialog"]
```

Sources: README.md

## Knowledge Base Architecture

The Knowledge Base component provides structured storage and retrieval of textual information, serving as a reference library for AI-driven content generation and queries.

### Text Storage Capabilities

The Knowledge Base supports various text storage formats and implements efficient retrieval mechanisms:

1. **Document Import**: Supports multiple file formats including TXT, Word documents, and custom formats
2. **Custom Segmentation**: Allows definition of custom segmentation markers for text division
3. **Hierarchical Organization**: Enables structured storage of documents in categorized collections

```mermaid
flowchart TD
    User["User"] --> |"Upload Document"| Import["Document Import"]
    Import --> |"Process"| TextProcessor["Text Processor"]
    TextProcessor --> |"Segment"| Chunks["Text Chunks"]
    TextProcessor --> |"Custom Parsing"| CustomParser["Custom Parser"]
    Chunks --> |"Store"| Storage["Knowledge Base Storage"]
    CustomParser --> |"Enhanced Metadata"| Storage
    Storage --> |"Search"| SearchEngine["Search Engine"]
    SearchEngine --> |"Results"| User
```

Sources: README.md (lines 31-32, 36, 56-57, 109-112, 159-161)

### Vector Search Integration

The Knowledge Base incorporates vector search capabilities for semantic retrieval:

1. **Text Embedding**: Converts text into vector representations for semantic search
2. **Local Embedding Models**: Utilizes local M3E models for offline vector generation
3. **Query Optimization**: Implements optimized query operations for efficient retrieval

```mermaid
flowchart TD
    TextChunks["Text Chunks"] --> |"Process"| Embedder["Text Embedder"]
    Embedder --> |"Generate"| Vectors["Text Vectors"]
    Vectors --> |"Store"| VectorDB["Vector Database"]
    Query["User Query"] --> |"Embed"| QueryVector["Query Vector"]
    QueryVector --> |"Search"| VectorDB
    VectorDB --> |"Retrieve"| Results["Search Results"]
    
    subgraph "Local Models"
        M3E["M3E Embedding Model"]
    end
    
    Embedder --> |"Uses"| M3E
```

Sources: README.md (lines 36, 214-217)

### Custom Parsing Functionality

The Knowledge Base provides advanced parsing capabilities to extract structured information:

1. **Custom Prompts**: Supports user-defined prompts for document parsing
2. **AI-Driven Analysis**: Leverages AI to extract specific information patterns
3. **Metadata Generation**: Automatically generates metadata for improved searchability

```mermaid
flowchart LR
    Doc["Document"] --> |"Upload"| Parser["Custom Parser"]
    
    subgraph "Parser Configuration"
        UserPrompt["User-defined Prompt"]
        ParseTemplate["Parsing Template"]
        AIConfig["AI Configuration"]
    end
    
    UserPrompt --> Parser
    ParseTemplate --> Parser
    AIConfig --> Parser
    
    Parser --> |"Extract"| StructuredData["Structured Data"]
    StructuredData --> |"Store"| KnowledgeBase["Knowledge Base"]
```

Sources: README.md (lines 31-32, 36, 56-57)

## Knowledge Graph Architecture

The Knowledge Graph component provides relationship mapping and visual representation of knowledge entities and their connections.

### Node Management

The Knowledge Graph implements comprehensive node management capabilities:

1. **Node Creation**: Dynamic creation of nodes representing entities
2. **Node Editing**: Ability to modify node properties and contents
3. **Node Merging**: Support for combining related nodes
4. **Node Deletion**: Removal of unnecessary nodes

```mermaid
flowchart TD
    User["User"] --> |"Create/Edit"| Operations["Node Operations"]
    
    subgraph "Node Operations"
        Create["Create Node"]
        Edit["Edit Node"]
        Merge["Merge Nodes"]
        Delete["Delete Node"]
    end
    
    Operations --> |"Process"| KG["Knowledge Graph"]
    KG --> |"Visualize"| GraphView["Graph Visualization"]
    GraphView --> |"View"| User
```

Sources: README.md (lines 37, 132)

### Relationship Definition

The Knowledge Graph supports defining and managing relationships between nodes:

1. **Custom Relationships**: User-defined relationships between entities
2. **Relationship Types**: Support for different relationship taxonomies
3. **Bidirectional Links**: Automatic management of bidirectional relationships

```mermaid
flowchart LR
    NodeA["Node A"] --> |"Relationship"| NodeB["Node B"]
    
    subgraph "Relationship Properties"
        RelType["Relationship Type"]
        RelStrength["Relationship Strength"]
        RelMeta["Relationship Metadata"]
    end
    
    RelType -.-> |"Defines"| Relationship["Relationship"]
    RelStrength -.-> |"Quantifies"| Relationship
    RelMeta -.-> |"Describes"| Relationship
    
    Relationship -.-> |"Connects"| NodeA
    Relationship -.-> |"Connects"| NodeB
```

Sources: README.md (lines 37, 132)

### Graph Visualization

The Knowledge Graph provides visualization capabilities for knowledge representation:

1. **Interactive Graph**: Dynamic, interactive graph visualization
2. **Node Navigation**: Ability to navigate through related nodes
3. **Information Display**: Detailed information display for nodes and relationships

```mermaid
flowchart TD
    KG["Knowledge Graph Data"] --> |"Render"| Visualization["Graph Visualization"]
    
    subgraph "Visualization Features"
        InteractiveView["Interactive View"]
        NodeInfo["Node Information Panel"]
        RelationshipInfo["Relationship Details"]
        NavigationTools["Navigation Tools"]
    end
    
    Visualization --> InteractiveView
    Visualization --> NodeInfo
    Visualization --> RelationshipInfo
    Visualization --> NavigationTools
    
    User["User"] --> |"Interact"| InteractiveView
    InteractiveView --> |"Update"| NodeInfo
    InteractiveView --> |"Update"| RelationshipInfo
```

Sources: README.md (lines 132, 154-155)

## Integration with AI Systems

The Knowledge Base and Graph components are tightly integrated with the AI systems within the application:

### AI Content Creation Integration

```mermaid
flowchart TD
    KBG["Knowledge Base & Graph"] --> |"Reference"| AiContent["AI Content Creation"]
    
    subgraph "Knowledge Services"
        KB["Knowledge Base"]
        KG["Knowledge Graph"]
        SearchService["Search Service"]
        RefService["Reference Service"]
    end
    
    KB --> SearchService
    KG --> RefService
    SearchService --> |"Provide References"| AiContent
    RefService --> |"Provide Entity Relations"| AiContent
    
    subgraph "AI Content Workflows"
        NovelCreation["Novel Creation"]
        CharacterDev["Character Development"]
        PlotGen["Plot Generation"]
    end
    
    AiContent --> NovelCreation
    AiContent --> CharacterDev
    AiContent --> PlotGen
```

Sources: README.md (lines 35, 114-127)

### AI Dialog Integration

```mermaid
flowchart TD
    User["User"] --> |"Query"| AiDialog["AI Dialog"]
    AiDialog --> |"Search"| KBG["Knowledge Base & Graph"]
    KBG --> |"Provide Context"| AiDialog
    AiDialog --> |"Response"| User
    
    subgraph "Knowledge Integration"
        KBSearch["Knowledge Base Search"]
        KGReference["Knowledge Graph Reference"]
        RelevanceScoring["Relevance Scoring"]
        ContextAugmentation["Context Augmentation"]
    end
    
    KBG --> KBSearch
    KBG --> KGReference
    KBSearch --> RelevanceScoring
    KGReference --> RelevanceScoring
    RelevanceScoring --> ContextAugmentation
    ContextAugmentation --> |"Enhance"| AiDialog
```

Sources: README.md (lines 35, 114-127)

## Key Features and Capabilities

| Feature | Knowledge Base | Knowledge Graph |
|---------|---------------|----------------|
| **Data Storage** | Text chunks, Documents, Metadata | Nodes, Relationships, Attributes |
| **Search Capabilities** | Full-text, Vector similarity, Keyword | Graph traversal, Relationship-based |
| **Editing Functions** | Document import, Custom parsing | Node editing, Relationship definition |
| **Visual Representation** | None | Interactive graph visualization |
| **AI Integration** | Content reference, Context | Entity relationships, Semantic connections |
| **Unique Capabilities** | Custom prompts for parsing, Vector search | Node merging, Relationship mapping |

Sources: README.md (lines 31-32, 36-37, 56-57, 132, 154-155)

## Implementation Details

### Custom Parsing Implementation

The Knowledge Base implements custom parsing functionality using AI prompts to extract structured information from text documents. This allows users to define specific parsing templates for different document types.

```mermaid
sequenceDiagram
    participant User
    participant KB as "Knowledge Base"
    participant Parser as "Custom Parser"
    participant AI as "AI Service"
    
    User->>KB: Upload document
    User->>KB: Define parsing template
    KB->>Parser: Process document
    Parser->>AI: Send content with parsing prompt
    AI->>Parser: Return structured information
    Parser->>KB: Store parsed content
    KB->>User: Display parsed results
```

Sources: README.md (lines 31-32, 36, 56-57)

### Node Merging Implementation

The Knowledge Graph provides node merging functionality to combine related or duplicate nodes, maintaining relationship consistency:

```mermaid
sequenceDiagram
    participant User
    participant KG as "Knowledge Graph"
    participant MM as "Merge Manager"
    
    User->>KG: Select nodes to merge
    KG->>MM: Process merge request
    MM->>MM: Analyze relationships
    MM->>MM: Combine attributes
    MM->>MM: Resolve conflicts
    MM->>KG: Update graph structure
    KG->>User: Display updated graph
```

Sources: README.md (lines 37)

## Integration with Other System Components

### Book Analysis Library Integration

```mermaid
flowchart TD
    BookLib["Book Analysis Library"] --> |"Extract Data"| KB["Knowledge Base"]
    BookLib --> |"Generate Relationships"| KG["Knowledge Graph"]
    
    subgraph "Book Analysis Process"
        BookImport["Book Import"]
        Segmentation["Text Segmentation"]
        Analysis["AI-driven Analysis"]
        EntityExtraction["Entity Extraction"]
        RelationshipDiscovery["Relationship Discovery"]
    end
    
    BookImport --> Segmentation
    Segmentation --> Analysis
    Analysis --> EntityExtraction
    Analysis --> RelationshipDiscovery
    EntityExtraction --> KB
    RelationshipDiscovery --> KG
```

Sources: README.md (lines 154-155)

### Content Creation Integration

```mermaid
flowchart TD
    KBG["Knowledge Base & Graph"] --> |"Reference"| Creation["Content Creation Tools"]
    
    subgraph "Knowledge Services"
        KB["Knowledge Base"]
        KG["Knowledge Graph"]
    end
    
    KBG --> KB
    KBG --> KG
    
    subgraph "Creation Tools"
        NovelWriting["Novel Writing"]
        CharacterDesign["Character Design"]
        PlotDevelopment["Plot Development"]
        WorldBuilding["World Building"]
    end
    
    Creation --> NovelWriting
    Creation --> CharacterDesign
    Creation --> PlotDevelopment
    Creation --> WorldBuilding
    
    KB --> |"Provide References"| NovelWriting
    KB --> |"Provide References"| WorldBuilding
    KG --> |"Provide Character Relations"| CharacterDesign
    KG --> |"Provide Plot Structure"| PlotDevelopment
```

Sources: README.md (lines 114-127)

## Conclusion

The Knowledge Base and Knowledge Graph components form the core of the AI Novel system's knowledge management capabilities. They provide structured storage, retrieval, and relationship mapping functionalities that enhance the AI-driven content creation and dialog features. Through custom parsing, vector search, node editing, and relationship definition, these components enable sophisticated knowledge management workflows tailored to creative writing and conversational AI applications.

---

# Page: Book Analysis Library

# Book Analysis Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- chaishu/test.py
- vector/test.py

</details>



The Book Analysis Library (拆书库) is a sophisticated component of the Knowledge Management System in the AI Novel (多样智能) application. It provides tools for analyzing, segmenting, and extracting useful information from literary works to support AI-assisted content creation. This page details the architecture, functionality, and implementation of the Book Analysis Library.

For information about other knowledge management components, see [Knowledge Base and Graph](#3.1) and [Text Vectorization](#3.3).

## Purpose and Functionality

The Book Analysis Library serves as an analytical engine that processes literary texts to extract structured information about characters, plots, themes, and writing styles. This processed information provides valuable reference materials and inspiration for novel writing and content creation tasks. The library enables users to:

1. Upload and analyze text files (primarily novels and stories)
2. Segment books into chapters and sections
3. Extract character information and personality profiles
4. Identify plot structures and action lines
5. Create visualizations of book content through knowledge graphs
6. Export analysis results in various formats
7. Use extracted information as reference for AI-assisted writing

Sources: [README.md:152-156]()

## Architecture and Components

The Book Analysis Library integrates several components that work together to process and analyze literary texts:

```mermaid
flowchart TD
    A["Book Analysis Library"] --> B["Book Segmentation"]
    A --> C["Character Analysis"]
    A --> D["Plot Analysis"]
    A --> E["Content Vectorization"]
    
    B --> B1["Chapter Splitting"]
    B --> B2["Section Identification"]
    B --> B3["Custom Range Analysis"]
    
    C --> C1["Character Identification"]
    C --> C2["Personality Profiling"]
    C --> C3["Relationship Mapping"]
    
    D --> D1["Action Line Extraction"]
    D --> D2["Plot Point Detection"]
    D --> D3["Theme Analysis"]
    
    E --> E1["Text Embedding"]
    E --> E2["Semantic Indexing"]
    E --> E3["Vector Storage"]
    
    E1 --> F["AI LLM Processing"]
    C1 --> F
    D1 --> F
    
    F --> G["Knowledge Graph"]
    F --> H["Reference Materials"]
    F --> I["Creative Inspiration"]
```

Sources: [README.md:152-156](), [chaishu/test.py:1-50]()

### Book Segmentation

The Book Segmentation component is responsible for dividing literary works into manageable chunks for analysis. It supports:

- Automatic chapter detection using regular expressions
- Multiple segmentation methods including "snowflake" method
- Custom range specification for targeted analysis
- Sequential and fusion analysis modes

The system uses pattern matching to identify chapter beginnings and can process various text formats with different encodings.

Sources: [chaishu/test.py:133-186](), [README.md:62-63](), [README.md:47-48]()

### Character Analysis

The Character Analysis component identifies and profiles characters within literary works:

- Character identification through name frequency and context analysis
- Personality trait extraction
- Character development tracking
- Relationship mapping between characters
- Creation of character portraits with detailed personality profiles

This information is valuable for maintaining character consistency in AI-assisted writing and for inspiring new character development.

Sources: [README.md:152-155]()

### Plot Analysis

The Plot Analysis component examines narrative structures and storytelling elements:

- Action line extraction that tracks the progression of plot threads
- Identification of key plot points and turning moments
- Recognition of narrative patterns and story arcs
- Theme and motif detection
- Scene and setting analysis

The system can export summaries or plot elements separately for targeted reference.

Sources: [README.md:110-111]()

### Content Vectorization

The Content Vectorization component transforms textual content into vector representations for semantic searching and AI processing:

- Text embedding using language models
- Vector storage for efficient retrieval
- Semantic indexing to enable context-aware searching
- Integration with AI language models for enhanced analysis

This functionality allows the system to find semantically similar content across different works and sections.

Sources: [vector/test.py:1-81]()

## Integration with Other Systems

The Book Analysis Library is deeply integrated with other components of the AI Novel system:

```mermaid
flowchart LR
    A["Book Analysis Library"] <--> B["Knowledge Base"]
    A <--> C["Knowledge Graph"]
    A --> D["AI Content Creation"]
    
    subgraph "Knowledge Flow"
        A1["Text Upload"] --> A2["Analysis Processing"]
        A2 --> A3["Structured Data"]
        A3 --> A4["Reference Materials"]
    end
    
    subgraph "AI Utilization"
        D1["Novel Writing"] 
        D2["Character Development"]
        D3["Plot Generation"]
        D4["World Building"]
    end
    
    A4 --> D1
    A4 --> D2
    A4 --> D3
    A4 --> D4
    
    A --> E["Text Vectorization"]
    E --> F["Vector Database"]
    F --> G["Semantic Search"]
    G --> D
```

Sources: [README.md:74-75](), [README.md:104-105]()

## Analysis Workflow

The typical workflow for using the Book Analysis Library involves several steps:

1. **Upload Text File**: Users upload a text file (typically a novel or story) to the system.
2. **Configure Analysis Parameters**: Users select the analysis methods and parameters.
3. **Initiate Analysis**: The system processes the text using AI language models.
4. **Review Results**: Analysis results are presented in various formats (text, graphs, summaries).
5. **Export or Use**: Results can be exported or used directly within the content creation tools.

The analysis process employs AI language models to extract meaningful information from the text:

```mermaid
sequenceDiagram
    participant User
    participant System as "Book Analysis System"
    participant AI as "AI Language Model"
    participant Storage as "Data Storage"
    
    User->>System: Upload text file
    System->>System: Detect encoding & format
    System->>System: Split into chapters
    
    loop For each chapter
        System->>AI: Send chapter text
        AI->>AI: Process content
        AI->>System: Return analysis
        System->>Storage: Store results
    end
    
    System->>System: Compile complete analysis
    System->>User: Present analysis results
    
    User->>System: Request specific view
    System->>User: Generate requested visualization
    
    User->>System: Export analysis
    System->>User: Provide export file
```

Sources: [chaishu/test.py:237-304]()

## Implementation Details

### Text Processing and Splitting

The Book Analysis Library employs regular expressions and pattern matching to identify chapter boundaries and segment text:

```python
zj = re.search(r'^(.*?)第(\d+|[一二三四五六七八九十百千]+)[章节段][：:]?\s+[\u4e00-\u9fa5]+.*$', line)
if (zj is None):
    zj = re.search(r'^[0-9一二三四五六七八九十百千零]+[、，,  ：:].*$', line)
```

This pattern detection allows the system to work with various formats of Chinese novels and properly segment chapters for analysis.

Sources: [chaishu/test.py:156-160]()

### AI Analysis Methods

The system offers multiple analysis methods:

| Method | Description | Use Case |
|--------|-------------|----------|
| Default Analysis | Basic extraction of chapter information | General overview |
| Chapter Memory Analysis | Tracks continuity between chapters | Series analysis |
| Snowflake Method | Recursive refinement of analysis | Detailed character analysis |
| Fusion Analysis | Combines multiple analysis approaches | Comprehensive overview |

Each method employs specific prompts and AI models to extract different types of information.

Sources: [README.md:47-48](), [README.md:62-63](), [README.md:104-105]()

### AI Integration

The Book Analysis Library integrates with various AI platforms through a standardized interface:

```python
llm = ChatOpenAI(
    temperature=temperature,
    model=name,
    max_tokens=max_tokens,
    timeout=60*5,
    openai_api_key="...",
    openai_api_base="..."
)
```

This flexibility allows users to choose from different AI providers based on their needs and available resources.

Sources: [chaishu/test.py:188-203]()

### Data Export Options

The system supports various export options:

- Complete analysis export
- Summary-only export
- Plot-only export
- Character profile export
- Mind map string format
- Timeline format

These options allow users to focus on specific aspects of the analysis based on their creative needs.

Sources: [README.md:110-111](), [chaishu/test.py:282-289]()

## Usage Examples

### Basic Book Analysis

To analyze a book with the default settings:

1. Upload a TXT file to the Book Analysis Library
2. Select "Default Analysis" method
3. Start the analysis process
4. View the results, which include character information, plot structure, and thematic elements

### Character-Focused Analysis

For a detailed character analysis:

1. Upload a TXT file to the Book Analysis Library
2. Select "Character Analysis" as the focus
3. Choose "Snowflake Method" for recursive refinement
4. Start the analysis process
5. View the character profiles, personality traits, and relationships

### Integration with Content Creation

To use analysis results in novel writing:

1. Complete a book analysis
2. Open the Creation Library component
3. Select the "Reference Analysis" option
4. Choose specific elements (characters, plots, etc.) to reference
5. The AI will incorporate these references when generating content

## Conclusion

The Book Analysis Library is a powerful component of the AI Novel system that transforms literary works into structured, analyzable data. By leveraging AI language models and sophisticated text processing, it provides valuable insights and references for content creation. The system's flexibility in analysis methods and export options makes it adaptable to various creative needs.

For more information on how the Book Analysis Library integrates with the Knowledge Base, see [Knowledge Base and Graph](#3.1).

---

# Page: Text Vectorization

# Text Vectorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- chaishu/test.py
- vector/test.py

</details>



This document details the text vectorization subsystem that enables semantic search functionality within the AI Novel (多样智能) application. Text vectorization is the process of converting text into numerical vector representations, allowing the system to understand semantic relationships between different pieces of text.

For information about the broader knowledge management architecture, see [Knowledge Management](#3). For details on the book analysis capabilities that use vectorized text, see [Book Analysis Library](#3.2).

## 1. Text Vectorization Overview

The text vectorization system converts textual data (such as novels, chapters, or knowledge base entries) into numerical vectors that capture semantic meaning. These vectors enable:

- Semantic search across the knowledge base
- Finding contextually relevant information regardless of exact keyword matches
- Providing relevant context for AI-assisted content creation

```mermaid
flowchart TD
    subgraph "Text Vectorization Pipeline"
        A["Text Input"] --> B["Text Chunking"]
        B --> C["Embedding Generation"]
        C --> D["Vector Storage"]
        D --> E["Similarity Search"]
    end

    subgraph "Implementation Components"
        F["RecursiveCharacterTextSplitter"] -.-> B
        G["HuggingFaceEmbeddings (m3e model)"] -.-> C
        H["Chroma Vector Database"] -.-> D
    end
```

Sources: [vector/test.py:1-52]()**

## 2. Components and Implementation

### 2.1 Text Processing and Chunking

Before vectorization, text documents are processed and split into manageable chunks to optimize for vector storage and retrieval. The system uses `RecursiveCharacterTextSplitter` from the LangChain library with the following configuration:

- Chunk size: 500 characters
- Chunk overlap: 0 characters 
- Custom separators: newlines, spaces, Chinese periods, and commas

```mermaid
flowchart LR
    A["Raw Text"] --> B["TextLoader"]
    B --> C["Encoding Detection\n(UTF-8/GBK)"]
    C --> D["RecursiveCharacterTextSplitter"]
    D --> E["Document Chunks"]
    E --> F["Vector Embedding"]
    
    subgraph "Chunking Parameters"
        G["chunk_size: 500"] -.-> D
        H["chunk_overlap: 0"] -.-> D
        I["separators: \n, space, 。, ，"] -.-> D
    end
```

Sources: [vector/test.py:23-44]()**

### 2.2 Embedding Model

The system uses `HuggingFaceEmbeddings` from the LangChain library to generate vector embeddings from text. The default embedding model is "m3e", a multilingual embedding model that supports both English and Chinese text.

Key configuration parameters:
- Model location: Configurable, defaults to "./m3e"
- Device: CPU
- Model normalization: Default Hugging Face settings

Sources: [vector/test.py:14-17]()**

### 2.3 Vector Storage with Chroma

The Chroma vector database is used to store and retrieve the text embeddings. Key features of the integration include:

- Persistent storage to disk
- Collection-based organization
- Efficient similarity search

```mermaid
flowchart TD
    subgraph "Chroma Vector Database"
        A["Document Chunks"] --> B["Embedding Function"]
        B --> C["Vector Creation"]
        C --> D["Collection Storage\n(named by parameter)"]
        D --> E["Persistence Layer\n(local directory)"]
        
        F["Similarity Search"] --> G["Query Vector Creation"]
        G --> H["Distance Calculation"]
        H --> I["Ranked Results"]
    end
```

Sources: [vector/test.py:47-49]()**

## 3. Performance Analysis

The codebase includes performance measurements for vectorizing text files of various sizes:

| File Size | Processing Time |
|-----------|----------------|
| 215KB     | 50 seconds     |
| 431KB     | 93 seconds     |
| 862KB     | 186 seconds    |
| 2.65MB    | 665 seconds    |

These benchmarks demonstrate a roughly linear relationship between file size and processing time, with approximately 4 minutes of processing time per megabyte of text when using CPU-based embedding generation.

Sources: [vector/test.py:55-69]()**

## 4. Integration with Knowledge Management System

The text vectorization subsystem integrates with the broader Knowledge Management system to provide semantic search capabilities across the knowledge base.

```mermaid
flowchart TD
    subgraph "Knowledge Management System"
        A["Knowledge Base"] --> B["Imported Text"]
        B --> C["Book Analysis"]
        B --> D["Text Vectorization"]
        
        D --> E["Vector Database"]
        E --> F["Semantic Search"]
        
        F --> G["Content Creation Support"]
        F --> H["Knowledge Retrieval"]
        F --> I["Context for AI Agents"]
    end
    
    subgraph "Implementation"
        J["HuggingFaceEmbeddings"] -.-> D
        K["Chroma Vector DB"] -.-> E
        L["similarity_search()"] -.-> F
    end
```

The text vectorization module enables knowledge retrieval that supports:
- Providing relevant context for novel writing
- Character and plot development assistance
- Finding thematically similar content

Sources: [vector/test.py:10-80]()**

## 5. Usage Examples

### 5.1 Vectorizing a Text File

The `chroma_vector_add` function demonstrates how to vectorize a text file:

```python
chroma_vector_add("path/to/textfile.txt", "vector/output_directory")
```

This function:
1. Loads the text file with appropriate encoding detection
2. Splits the text into manageable chunks
3. Generates vector embeddings for each chunk
4. Stores the embeddings in a Chroma vector database
5. Persists the database to disk

Sources: [vector/test.py:10-52]()**

### 5.2 Performing Similarity Search

The system supports semantic search across the vectorized text:

```python
vectordb_load = Chroma(
    persist_directory="vector/215KB",
    embedding_function=embeddings_hf,
    collection_name="vectordb"
)
docs = vectordb_load.similarity_search("search query")
```

This returns the most semantically similar text chunks to the query, regardless of exact keyword matching.

Sources: [vector/test.py:73-80]()**

## 6. Technical Considerations

### 6.1 Storage Requirements

Vector embeddings require significant storage space compared to raw text. A typical embedding vector may have 384-1024 dimensions, with each dimension stored as a floating-point number. This means each text chunk requires several kilobytes of storage for its vector representation.

### 6.2 Performance Optimization

For larger knowledge bases, consider:
- Using GPU acceleration for embedding generation
- Implementing batch processing for large documents
- Adjusting chunk size based on content type
- Optimizing collection organization in Chroma

### 6.3 Integration with Book Analysis

The text vectorization system complements the book analysis library by enabling semantic search across analyzed texts. This allows the system to find thematically similar content across different works and provide relevant inspiration for content creation.

```mermaid
flowchart LR
    subgraph "Book Processing Flow"
        A["Book Text"] --> B["Chapter Splitting\n(chaishu/test.py)"]
        B --> C["Text Analysis"]
        B --> D["Text Vectorization"]
        
        D --> E["Vector Storage"]
        E --> F["Semantic Search"]
        
        C --> G["Analysis Storage"]
        G --> H["Knowledge Base"]
        
        F --> I["Knowledge Retrieval"]
        H --> I
        I --> J["AI Content Creation"]
    end
```

Sources: [vector/test.py:10-52](), [chaishu/test.py:133-186]()**

## 7. Future Improvements

Potential enhancements to the text vectorization system could include:

- Support for more embedding models optimized for different languages and domains
- Integration with hybrid search approaches (combining keyword and semantic search)
- Automated metadata extraction to enhance search capabilities
- Incremental vectorization to avoid reprocessing unchanged documents
- Enhanced chunking strategies based on semantic boundaries rather than character counts

---

# Page: AI Group Chat

# AI Group Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- group/Default/AiChat.cs
- group/Program2.cs

</details>



## Purpose and Scope

The AI Group Chat system provides a framework for simulating multi-participant AI conversations with diverse expertise and personalities. The system enables users to configure multiple AI agents with different roles, expertise areas, and response characteristics, then dynamically routes user messages to the most appropriate agents based on contextual relevance. This creates an interactive experience where different "expert" AI personas can collaborate to address user queries.

For information about the underlying AI agents implementation, see [AI Agent System](#4.1).

Sources: [README.md:76-85](), [group/Default/AiChat.cs:1-254]()

## System Overview

The AI Group Chat system consists of multiple specialized AI agents, each with a unique role and expertise, managed by a central dispatcher. User messages are evaluated and routed to the most appropriate agents based on content relevance, keywords, and configured agent properties.

```mermaid
flowchart TD
    User("User") --> |"Message"| Dispatcher["AiDispatcher"]
    
    Dispatcher --> |"Quick Filter"| CandidateAgents["Candidate Agents"]
    CandidateAgents --> |"Score & Rank"| SelectedAgents["Top Agents (Max 3)"]
    
    SelectedAgents --> Agent1["AiAgent 1"]
    SelectedAgents --> Agent2["AiAgent 2"]
    SelectedAgents --> Agent3["AiAgent 3"]
    
    Agent1 --> |"API Request"| AIModel1["External AI Model"]
    Agent2 --> |"API Request"| AIModel2["External AI Model"]
    Agent3 --> |"API Request"| AIModel3["External AI Model"]
    
    AIModel1 --> |"Response"| User
    AIModel2 --> |"Response"| User
    AIModel3 --> |"Response"| User
    
    subgraph "Agent Configuration"
        AgentConfig1["AiAgentConfig"]
        AgentConfig2["AiAgentConfig"]
        AgentConfig3["AiAgentConfig"]
    end
    
    AgentConfig1 --> Agent1
    AgentConfig2 --> Agent2
    AgentConfig3 --> Agent3
```

*System Architecture Diagram of AI Group Chat*

Sources: [group/Default/AiChat.cs:32-71](), [group/Program2.cs:11-51]()

## Core Components

### AiAgentConfig

The `AiAgentConfig` class defines the configuration for an individual AI agent, including its identity, capabilities, and response characteristics.

Key properties include:

| Property | Type | Description |
|----------|------|-------------|
| Id | string | Unique identifier for the agent |
| Model | string | AI model to use (e.g., "glm-4-flash") |
| Name | string | Display name for the agent |
| ApiEndpoint | string | API endpoint URL |
| ApiKey | string | API authentication key |
| SystemPrompt | string | Defines the agent's role and behavior |
| Keywords | string[] | Trigger words for message routing |
| ResponseWeight | float | Weight applied to this agent's scores |
| MaxHistory | int | Maximum conversation history to retain |
| CapacityThreshold | float | Minimum relevance threshold |

Sources: [group/Default/AiChat.cs:16-30]()

### AiDispatcher

The `AiDispatcher` class manages the collection of agents and handles the intelligent routing of user messages to the most relevant agents.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Dispatcher as "AiDispatcher"
    participant Agent as "AiAgent"
    participant API as "AI Model API"
    
    User->>Dispatcher: ProcessMessageAsync(message)
    Note over Dispatcher: Filters agents by keywords<br>using ShouldRespond()
    
    loop For each candidate agent
        Dispatcher->>Agent: CalculateRelevanceAsync(message)
        Agent->>API: Send evaluation request
        API-->>Agent: Return relevance scores
        Agent-->>Dispatcher: Return weighted score
    end
    
    Note over Dispatcher: Sort by score and<br>select top 3 agents
    
    par Generate responses in parallel
        Dispatcher->>Agent: GenerateResponseAsync(message)
        Agent->>API: Send generation request
        API-->>Agent: Stream response content
        Agent-->>Dispatcher: Return ChatResponse
    end
    
    Dispatcher-->>User: Return list of ChatResponses
```

*Message flow through the AI Group Chat system*

Sources: [group/Default/AiChat.cs:32-71]()

### AiAgent

The `AiAgent` class represents an individual AI persona with specific characteristics and capabilities. Each agent evaluates message relevance and generates responses using its configuration parameters.

The agent evaluation process uses a structured, multi-dimensional approach:

```mermaid
flowchart LR
    Message("User Message") --> Relevance["Relevance Calculation"]
    
    subgraph "Relevance Dimensions"
        KeywordMatch["Keyword Match<br>(0.3 weight)"]
        ExpertiseMatch["Domain Expertise<br>(0.4 weight)"]
        ContextMatch["Context Coherence<br>(0.2 weight)"]
        PriorityBoost["Priority Boost<br>(0.1 weight)"]
    end
    
    History["Conversation History"] --> Relevance
    AgentRole["Agent Role/Prompt"] --> Relevance
    Keywords["Configured Keywords"] --> Relevance
    
    Relevance --> KeywordMatch
    Relevance --> ExpertiseMatch
    Relevance --> ContextMatch
    Relevance --> PriorityBoost
    
    KeywordMatch --> |"Weighted"| FinalScore["Final Relevance Score"]
    ExpertiseMatch --> |"Weighted"| FinalScore
    ContextMatch --> |"Weighted"| FinalScore
    PriorityBoost --> |"Weighted"| FinalScore
    
    ResponseWeight["Agent Response Weight"] --> |"Multiplier"| FinalScore
```

*Agent relevance evaluation process*

Sources: [group/Default/AiChat.cs:73-188]()

#### Response Generation

After agent selection, each chosen agent generates a response:

1. The agent constructs a request with its system prompt and the user's message
2. The request is sent to the configured AI model API
3. The response is streamed back to the caller

Sources: [group/Default/AiChat.cs:198-227]()

## Implementation Details

The AI Group Chat system leverages external AI models through API calls. The system supports various AI platforms as shown in the code example below:

```mermaid
flowchart TD
    GroupChat["AI Group Chat System"] --> AiDispatcher
    
    AiDispatcher --> Agent1["AiAgent:<br>Security Expert"]
    AiDispatcher --> Agent2["AiAgent:<br>Creative Designer"]
    AiDispatcher --> Agent3["AiAgent:<br>Custom Role..."]
    
    Agent1 --> |"OpenAIRequest"| API1["External AI API:<br>GLM-4-flash"]
    Agent2 --> |"OpenAIRequest"| API2["External AI API:<br>GLM-4-flash"]
    Agent3 --> |"OpenAIRequest"| API3["External AI API:<br>(Configurable)"]
    
    subgraph "Code Components"
        AiAgentConfig1["AiAgentConfig for<br>Security Expert"]
        AiAgentConfig2["AiAgentConfig for<br>Creative Designer"]
    end
    
    AiAgentConfig1 --> Agent1
    AiAgentConfig2 --> Agent2
```

*Code components and external services integration*

Sources: [group/Default/AiChat.cs:140-150](), [group/Default/AiChat.cs:205-216](), [group/Program2.cs:11-36]()

## Usage Example

The following example demonstrates how to set up and use the AI Group Chat system:

1. Configure multiple agents with different roles and expertise
2. Create a dispatcher to manage these agents
3. Send user messages to the dispatcher
4. Process and display the responses

The system selects the most appropriate agents based on the message content and each agent's configuration.

```mermaid
flowchart LR
    Setup["Setup Phase:<br>Configure Agents"] --> |"Create"| Dispatcher["AiDispatcher"]
    UserInput["User Input"] --> |"Process"| Dispatcher
    Dispatcher --> |"Return"| Responses["Agent Responses"]
    Responses --> |"Display"| Output["User Interface"]
```

*Basic usage flow*

Sources: [group/Program2.cs:11-51]()

## Configuration Options

When configuring agents, several important parameters can be adjusted:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| Id | Unique identifier | "security" |
| Name | Display name | "Security Expert" |
| SystemPrompt | Defines role and behavior | "You are a cybersecurity expert..." |
| Keywords | Trigger words | ["security", "vulnerability", "encryption"] |
| ResponseWeight | Influence on selection | 1.2 (higher = more likely to be selected) |
| CapacityThreshold | Minimum relevance required | 0.7 (higher = more selective) |
| MaxHistory | Conversation memory length | 5 (messages) |

These settings allow for fine-tuned control over agent behavior and selection criteria.

Sources: [group/Default/AiChat.cs:16-30](), [group/Program2.cs:11-36]()

## Integration with Other Systems

The AI Group Chat system integrates with the larger AI Novel platform:

1. It leverages the common AI platform clients for model access
2. It can be used alongside the Knowledge Base for enhanced responses
3. It complements the Novel Writing System for character development

For creative writing, the AI Group Chat system provides a way to simulate interactions between characters, helping authors develop more authentic dialogue and relationships.

Sources: [README.md:76-85]()

---

# Page: AI Agent System

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- group/Default/AiChat.cs
- group/Program2.cs

</details>



The AI Agent System is a core component of the 多样智能 (Diverse Intelligence) platform that manages the routing and processing of user messages to appropriate AI agents. This system enables multi-agent conversations by dynamically selecting which AI personas should respond to user queries based on relevance and expertise. For information about the overall AI Group Chat functionality, see [AI Group Chat](#4).

## Overview

The AI Agent System implements a dispatcher-based architecture that routes messages to specialized AI agents, each configured with unique capabilities, personalities, and knowledge domains. The system employs a sophisticated two-stage selection process to determine the most appropriate agents to respond to a given message:

1. **Fast Filtering**: Initial screening based on keyword matching
2. **Intelligent Sorting**: AI-powered relevance scoring to rank candidates

```mermaid
flowchart TD
    User["User"] --> |"Sends Message"| Dispatcher["AiDispatcher"]
    Dispatcher --> |"Stage 1: Fast Filtering"| KeywordMatching["Keyword Matching"]
    KeywordMatching --> |"Candidate Agents"| RelevanceScoring["Stage 2: Relevance Scoring"]
    RelevanceScoring --> |"Ranked Agents"| TopAgents["Select Top Agents"]
    TopAgents --> |"Request Responses"| ParallelProcessing["Parallel Response Generation"]
    ParallelProcessing --> |"Multiple Responses"| User
    
    subgraph "Agent Pool"
        Agent1["Agent 1\n(Security Expert)"]
        Agent2["Agent 2\n(Creative Designer)"]
        Agent3["Agent 3\n(Literature Expert)"]
        AgentN["Agent N\n(Custom Role)"]
    end
    
    KeywordMatching -.-> Agent1
    KeywordMatching -.-> Agent2
    KeywordMatching -.-> Agent3
    KeywordMatching -.-> AgentN
    
    RelevanceScoring -.-> Agent1
    RelevanceScoring -.-> Agent2
    RelevanceScoring -.-> Agent3
    RelevanceScoring -.-> AgentN
```

**AI Agent System Overview**

Sources: [group/Default/AiChat.cs:32-71](), [group/Program2.cs:11-40]()

## Core Components

The AI Agent System consists of three main components:

1. **AiAgentConfig**: Configuration for individual AI agents
2. **AiDispatcher**: Central coordinator that routes messages to appropriate agents
3. **AiAgent**: Individual AI personas that generate responses
4. **ChatResponse**: Data structure for agent responses

```mermaid
classDiagram
    class AiAgentConfig {
        +string Id
        +string Model
        +string Name
        +string ApiEndpoint
        +string ApiKey
        +string SystemPrompt
        +string[] Keywords
        +float ResponseWeight
        +Dictionary~string,string~ CustomHeaders
        +List~OpenAIChatMessage~ History
        +int MaxHistory
        +float CapacityThreshold
    }
    
    class AiDispatcher {
        -List~AiAgent~ _agents
        +AiDispatcher(IEnumerable~AiAgentConfig~ configs)
        +Task~List~ChatResponse~~ ProcessMessageAsync(string message)
    }
    
    class AiAgent {
        +AiAgentConfig Config
        +AiAgent(AiAgentConfig config)
        +bool ShouldRespond(string message)
        +Task~float~ CalculateRelevanceAsync(string message)
        +Task~ChatResponse~ GenerateResponseAsync(string message)
        -float ProcessEvaluationResponse(string jsonResponse)
    }
    
    class ChatResponse {
        +string AgentId
        +IAsyncEnumerable~string~ Res
    }
    
    AiDispatcher o-- AiAgent : contains
    AiAgent *-- AiAgentConfig : uses
    AiAgent ..> ChatResponse : produces
```

**AI Agent System Class Diagram**

Sources: [group/Default/AiChat.cs:16-252]()

### AiAgentConfig

The `AiAgentConfig` class defines the properties and behavior of an AI agent:

| Property | Type | Description |
|----------|------|-------------|
| Id | string | Unique identifier for the agent |
| Model | string | AI model to use (e.g., "glm-4-flash") |
| Name | string | Display name of the agent |
| ApiEndpoint | string | URL for the AI API endpoint |
| ApiKey | string | Authentication key for API access |
| SystemPrompt | string | Prompt that defines the agent's role and behavior |
| Keywords | string[] | Keywords that trigger this agent |
| ResponseWeight | float | Weighting factor for agent responses (default: 1.0) |
| CustomHeaders | Dictionary<string, string> | Custom HTTP headers for API requests |
| History | List<OpenAIChatMessage> | Chat history for context |
| MaxHistory | int | Maximum number of history messages to retain (default: 5) |
| CapacityThreshold | float | Threshold for random activation (default: 0.7) |

Sources: [group/Default/AiChat.cs:16-30]()

### AiDispatcher

The `AiDispatcher` class serves as the central coordinator for the AI agent system:

```mermaid
flowchart TD
    Start["ProcessMessageAsync(message)"] --> FilterAgents["Filter Agents by Keywords"]
    FilterAgents --> CalculateRelevance["Calculate Relevance Scores"]
    CalculateRelevance --> SortAgents["Sort Agents by Score"]
    SortAgents --> SelectTop["Select Top 3 Agents"]
    SelectTop --> GenerateResponses["Generate Responses in Parallel"]
    GenerateResponses --> Return["Return List of Responses"]
```

**AiDispatcher Message Processing Flow**

The dispatcher implements a two-stage selection process:
1. **Fast Filtering**: Uses `ShouldRespond()` to quickly filter agents based on keyword matching
2. **Intelligent Sorting**: Uses `CalculateRelevanceAsync()` to assess each agent's relevance to the message

Sources: [group/Default/AiChat.cs:32-71]()

### AiAgent

The `AiAgent` class represents an individual AI persona with specific expertise:

1. **Agent Selection Logic**:
   - `ShouldRespond()`: Determines if the agent should respond based on keyword matching or random chance
   - `CalculateRelevanceAsync()`: Evaluates the agent's relevance to a message using AI evaluation

2. **Response Generation**:
   - `GenerateResponseAsync()`: Creates an AI response by passing the message to the configured LLM
   - Returns a `ChatResponse` containing the streaming response

The relevance calculation is particularly sophisticated, using an AI evaluation to score the agent's suitability across multiple dimensions:
- Keyword matching (30% weight)
- Domain expertise (40% weight)
- Context coherence (20% weight)
- Priority boost (10% weight)

Sources: [group/Default/AiChat.cs:73-250]()

### ChatResponse

The `ChatResponse` record is a simple data structure that contains:
- `AgentId`: Identifier of the responding agent
- `Res`: Asynchronous stream of response content

Sources: [group/Default/AiChat.cs:252]()

## Message Routing Process

The AI Agent System follows a sophisticated message routing process to ensure that user queries receive the most appropriate responses:

```mermaid
sequenceDiagram
    participant User
    participant Dispatcher as AiDispatcher
    participant Agents as AI Agents
    participant API as External AI API
    
    User->>Dispatcher: Send message
    
    Dispatcher->>Agents: Fast filtering (keyword matching)
    Note right of Agents: ShouldRespond() checks if<br>keywords match or random<br>threshold is met
    
    Agents-->>Dispatcher: Return candidate agents
    
    loop For each candidate agent
        Dispatcher->>Agents: Calculate relevance
        Agents->>API: Request evaluation
        API-->>Agents: Return evaluation scores
        Agents-->>Dispatcher: Return relevance score
    end
    
    Dispatcher->>Dispatcher: Sort by score and<br>select top 3 agents
    
    par Generate responses in parallel
        Dispatcher->>Agents: Generate response for Agent 1
        Dispatcher->>Agents: Generate response for Agent 2
        Dispatcher->>Agents: Generate response for Agent 3
        
        Agents->>API: Request response for Agent 1
        Agents->>API: Request response for Agent 2
        Agents->>API: Request response for Agent 3
        
        API-->>Agents: Stream response for Agent 1
        API-->>Agents: Stream response for Agent 2
        API-->>Agents: Stream response for Agent 3
    end
    
    Agents-->>Dispatcher: Return all responses
    Dispatcher-->>User: Deliver responses
```

**Message Routing Sequence Diagram**

Sources: [group/Default/AiChat.cs:41-69](), [group/Default/AiChat.cs:84-188](), [group/Default/AiChat.cs:201-227]()

## Agent Selection Mechanism

The AI Agent System employs a sophisticated two-stage selection mechanism:

### Stage 1: Fast Filtering

Initial candidate selection is performed using keyword matching and random sampling:

```csharp
public bool ShouldRespond(string message)
{
    // 关键词匹配 + 容量检查
    return Config.Keywords.Any(k =>
        message.Contains(k, StringComparison.OrdinalIgnoreCase))
        || new Random().NextDouble() < Config.CapacityThreshold;
}
```

This ensures that:
- Agents with matching keywords are always considered
- Agents without matching keywords still have a chance to respond (based on `CapacityThreshold`)

### Stage 2: Intelligent Sorting

For each candidate, a sophisticated AI-powered evaluation calculates a relevance score across multiple dimensions:

1. The system creates a structured evaluation prompt that includes:
   - Agent configuration (ID, name, system prompt, keywords)
   - Conversation context (recent history)
   - Current message

2. This prompt is sent to an AI model to evaluate:
   - Keyword matching score (30% weight)
   - Domain expertise score (40% weight)
   - Context coherence score (20% weight)
   - Priority boost (10% weight)

3. The final score is multiplied by the agent's `ResponseWeight` to allow for manual prioritization

The top-scoring agents (up to 3) are selected to generate responses.

Sources: [group/Default/AiChat.cs:84-188]()

## Implementation Example

Here's an example of how to create and use the AI Agent System:

```csharp
// Create agent configurations
var agents = new[]
{
    new AiAgentConfig
    {
        Id = "security",
        Model = "glm-4-flash",
        Name = "安全专家",
        ApiEndpoint = "https://open.bigmodel.cn/api/paas/v4",
        ApiKey = "your_api_key",
        SystemPrompt = "你是一位网络安全专家，擅长识别和解决各种安全漏洞。用简洁的技术语言回答，包含具体解决方案示例。",
        Keywords = new[] { "安全", "漏洞", "加密" },
        MaxHistory = 3
    },
    new AiAgentConfig
    {
        Id = "designer",
        Model = "glm-4-flash",
        Name = "创意设计师",
        ApiEndpoint = "https://open.bigmodel.cn/api/paas/v4",
        ApiKey = "your_api_key",
        SystemPrompt = "你是一位富有创意的设计师，用生动的比喻和视觉化语言回答问题。每个回答都要包含一个创意案例。",
        Keywords = new[] { "设计", "创意", "用户体验" },
    }
};

// Create dispatcher
var dispatcher = new AiDispatcher(agents);

// Process user message
var question = "如何设计一个安全的用户界面？";
var responses = await dispatcher.ProcessMessageAsync(question);

// Display responses
foreach (var response in responses)
{
    Console.WriteLine($"Agent: {response.AgentId}");
    await foreach (var chunk in response.Res)
    {
        var content = AiAgent.ToStr(chunk);
        Console.Write(content);
    }
}
```

Sources: [group/Program2.cs:11-51]()

## Integration with External AI Services

The AI Agent System integrates with external AI services through the `GenerateResponseAsync` method:

```mermaid
flowchart LR
    Agent["AiAgent"] --> |"Generate Response"| Request["OpenAIRequest"]
    Request --> |"API Call"| APIClient["ComAiOpenAi.Use()"]
    APIClient --> |"Response"| Response["ChatResponse"]
    
    subgraph "External LLM Providers"
        OpenAI["OpenAI Compatible APIs"]
        Zhipu["Zhipu GLM"]
        Gemini["Google Gemini"]
        Custom["Custom APIs"]
    end
    
    APIClient --> OpenAI
    APIClient --> Zhipu
    APIClient --> Gemini
    APIClient --> Custom
```

**External API Integration Diagram**

Key integration points:

1. The system uses a standardized `OpenAIRequest` format compatible with multiple providers
2. Agent configurations specify the API endpoint and authentication details
3. The `ComAiOpenAi.Use()` method handles communication with the external AI service
4. Responses are streamed back to the client asynchronously

Sources: [group/Default/AiChat.cs:201-227]()

## Summary

The AI Agent System provides a flexible framework for creating multi-agent conversational experiences. By combining keyword matching with AI-powered relevance evaluation, the system can intelligently route user messages to the most appropriate AI agents. Key advantages include:

1. **Specialized expertise**: Agents can be configured with domain-specific knowledge
2. **Dynamic selection**: The two-stage selection process ensures relevant responses
3. **Parallel processing**: Multiple agents can generate responses simultaneously
4. **Flexible integration**: Support for various LLM providers through a common interface

This system forms the foundation of the AI Group Chat functionality in the 多样智能 platform.

---

# Page: External AI Integration

# External AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- group/AiOpenAi/ComAiOpenAi.cs

</details>



## Overview

This document details the External AI Integration system within the AI Novel (多样智能) application. This component serves as the bridge between the application and various AI language models, enabling all AI-powered functionalities throughout the system. The integration supports both cloud-based AI services and local processing options, providing flexibility for different usage scenarios.

For information about the specific implementation of OpenAI, see [OpenAI Integration](#5.1).
For details on configuring and using local models, see [Local Models Configuration](#5.2).

## Supported AI Platforms

The system integrates with multiple AI platforms, categorized as follows:

### AI Platform Support Matrix

| Platform | Type | API Key Required | Default Base URL | Notable Features |
|----------|------|-----------------|------------------|------------------|
| OpenAI | Cloud | Yes | https://api.openai.com/v1 | Support for custom API URLs, model selection, temperature control |
| Google Gemini | Cloud | Yes | Requires proxy | Supports using cloudflare or huggingface proxy |
| Zhipu GLM | Cloud | Yes | https://open.bigmodel.cn/api/paas/v4 | Models: glm-4-flash, glm-4-long, glm-4 |
| Alibaba | Cloud | Yes | - | Alibaba's AI services |
| Baidu | Cloud | Yes | - | Baidu's AI services |
| SiliconFlow | Cloud | Yes | https://api.siliconflow.cn/v1 | Offers 20M free tokens upon registration |
| Ollama | Local | No | - | Requires separate Ollama installation |
| Local GGUF | Local | No | - | Supports quantized models for efficient local running |

Sources: README.md:146-148, README.md:186-191

## Integration Architecture

The External AI Integration implements a flexible architecture that standardizes communication with various AI platforms while accommodating their unique requirements.

### AI Platform Interface Architecture

```mermaid
graph TD
    A["多样智能 Application"] --> B["AI Platform Interface Layer"]
    
    B --> |"Configurable API Key"| C["OpenAI"]
    B --> |"Configurable API Key"| D["Google Gemini"]
    B --> |"Configurable API Key"| E["Zhipu GLM"]
    B --> |"Configurable API Key"| F["Alibaba"]
    B --> |"Configurable API Key"| G["Baidu"]
    B --> |"Local Processing"| H["Ollama"]
    B --> |"Local Processing"| I["Local GGUF Models"]
    B --> |"Configurable API Key"| J["SiliconFlow"]
    
    subgraph "External AI Services"
        C
        D
        E
        F
        G
        J
    end
    
    subgraph "Local AI Processing"
        H
        I
    end
```

Sources: README.md:26-28, README.md:146-148, README.md:186-191

### Request Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Core as "Core Application"
    participant Dispatcher as "AiDispatcher"
    participant Client as "ComAiOpenAi"
    participant External as "OpenAiClient"
    
    User->>Core: Request AI Processing
    Core->>Dispatcher: Dispatch Request
    Dispatcher->>Client: Format and Send Request
    Client->>External: API Call with Key and BaseURL
    External-->>Client: Streamed/Direct Response
    Client-->>Dispatcher: Process Response
    Dispatcher-->>Core: Return Processed Result
    Core-->>User: Display Result
```

Sources: group/AiOpenAi/ComAiOpenAi.cs:10-56

## Implementation Details

### AI Integration Code Architecture

The system implements a layered approach to AI integration, with specialized components handling different aspects:

```mermaid
graph TD
    A["AiDispatcher"] --> B["ComAiOpenAi"]
    A --> C["Other AI Clients"]
    
    B --> D["OpenAiClient"]
    D --> E["Use Method"]
    
    E --> F["ChatStreamedToStr"]
    E --> G["ChatStr"]
    
    subgraph "Request Objects"
        H["OpenAIRequest"]
        I["OpenAIChatMessage"]
    end
    
    E --> H
    H --> I
```

Sources: group/AiOpenAi/ComAiOpenAi.cs:8-58

### OpenAI Integration Example

The `ComAiOpenAi` class provides a standardized way to interact with OpenAI APIs:

```csharp
public async static IAsyncEnumerable<string> Use(string key, string baseUrl = "", OpenAIRequest request = null)
```

Key aspects:
- Takes API key, base URL (optional), and request object
- Creates an `OpenAiClient` instance with provided credentials
- Supports both streaming and non-streaming responses
- Returns results as an asynchronous enumerable of strings
- Handles JSON serialization and request formatting

Sources: group/AiOpenAi/ComAiOpenAi.cs:10-56

## Configuration

### API Key Management

API keys are required for cloud-based AI services and are managed securely through the application's configuration system. Users can configure:

1. API provider selection
2. API keys for each provider
3. Base URLs (allowing use of alternative API endpoints)
4. Model selection
5. Parameter settings (temperature, token limits, etc.)

### Local Model Configuration

For local models:

1. Ollama requires separate installation and configuration
2. GGUF models require downloading model files to specified locations
3. Quantization levels can be selected for performance/quality balance

## Platform-Specific Notes

### OpenAI Configuration

When configuring OpenAI:
- Base URL should not end with a trailing slash "/"
- Custom OpenAI-compatible endpoints can be used by changing the base URL
- Multiple API keys can be configured for load balancing

Sources: README.md:144-145

### Google Gemini Access

Google Gemini often requires:
- Network proxy in some regions
- Use of cloudflare or huggingface proxy services
- Specific configuration for proper authentication

Sources: README.md:146-148

### SiliconFlow Benefits

SiliconFlow offers:
- 20 million free tokens upon registration
- Access to multiple model types
- Simple API similar to OpenAI's

Sources: README.md:186-191

## Local vs. Cloud Comparison

| Aspect | Cloud-based AI | Local AI |
|--------|---------------|----------|
| Setup | Simple (API key only) | Complex (installation & configuration) |
| Processing Power | High (server-side) | Limited by local hardware |
| Privacy | Data sent to external servers | All processing stays local |
| Cost | Per-token or subscription | Free after initial setup |
| Availability | Requires internet connection | Works offline |
| Latency | Network-dependent | Hardware-dependent |
| Model Variety | Wide selection | Limited to compatible models |

Sources: README.md:26-28

## Integration with Other Components

The External AI Integration serves as a foundational component that powers multiple system features:

1. **AI Content Creation** - Generates novel content, outlines, and character development
2. **Knowledge Management** - Analyzes and processes text into knowledge structures
3. **AI Group Chat** - Powers conversational agents and role-playing
4. **Vector Processing** - Powers embeddings and semantic search capabilities

## Troubleshooting

Common issues when working with AI integrations:

1. **API Key Errors** - Verify key validity and correct input
2. **Network Connectivity** - Check internet connection for cloud services
3. **Rate Limiting** - Implement request throttling for high-volume usage
4. **Local Model Performance** - Balance quantization level with hardware capabilities

## Summary

The External AI Integration component provides a flexible system for connecting with various AI platforms, allowing users to choose options based on their specific needs, balancing factors like performance, privacy, and cost. Its standardized interface simplifies the addition of new AI platforms while providing consistent access to AI capabilities throughout the application.

---

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- group/AiOpenAi/ComAiOpenAi.cs
- group/AiOpenAi/OpenAI/OpenAIRequest.cs
- group/AiOpenAi/OpenAI/OpenAIResponse.cs
- group/AiOpenAi/OpenAiClient.cs

</details>



## Purpose and Scope

This document details the OpenAI API integration within the AI Novel (多样智能) system. It covers the implementation of OpenAI's chat and embedding APIs, the request/response structure, and how to utilize these capabilities within the application. The integration enables content generation, AI conversations, and semantic understanding through OpenAI's language models.

For information about using local AI models instead of OpenAI, see [Local Models Configuration](#5.2).

Sources: [group/AiOpenAi/ComAiOpenAi.cs:1-58](), [group/AiOpenAi/OpenAiClient.cs:10-16]()

## Integration Architecture

The OpenAI integration in the AI Novel system follows a layered design that handles API communication, request formatting, and response processing. This architecture enables both streaming and non-streaming interactions with OpenAI's services.

```mermaid
flowchart TD
    A["Application Layer"] --> B["ComAiOpenAi"]
    B --> C["OpenAiClient"]
    C --> D["HTTP Client"]
    D --> E["OpenAI API"]
    
    F["OpenAIRequest"] --> B
    C --> G["OpenAIResponse"]
    
    subgraph "Request/Response Models"
        F
        G
    end
    
    subgraph "API Communication"
        C
        D
    end
```

**OpenAI Integration Components**

The diagram shows how the different components interact:
1. The application layer accesses OpenAI functionality through `ComAiOpenAi`
2. `ComAiOpenAi` provides a simplified interface to `OpenAiClient`
3. `OpenAiClient` handles HTTP communication with the OpenAI API
4. Request and response objects define the data format

Sources: [group/AiOpenAi/ComAiOpenAi.cs:8-57](), [group/AiOpenAi/OpenAiClient.cs:15-213]()

## Core Components

### ComAiOpenAi

The `ComAiOpenAi` class serves as a simplified entry point for OpenAI API access within the system. It provides a static `Use` method that abstracts the complexity of the API communication.

```mermaid
classDiagram
    class "ComAiOpenAi" {
        +Use(string key, string baseUrl, OpenAIRequest request) IAsyncEnumerable~string~
    }
    
    "ComAiOpenAi" --> "OpenAiClient" : creates
    "ComAiOpenAi" --> "OpenAIRequest" : uses
```

Key features:
- Static access pattern for simplified usage
- Supports both streaming and non-streaming responses
- Handles serialization and deserialization of API data
- Processes OpenAI chat completions endpoint

Sources: [group/AiOpenAi/ComAiOpenAi.cs:8-57]()

### OpenAiClient

The `OpenAiClient` class is responsible for direct HTTP communication with the OpenAI API. It handles authentication, request formatting, and response processing.

```mermaid
classDiagram
    class "OpenAiClient" {
        +HttpClient HttpClient
        +string BaseUrl
        +OpenAiClient(string apiKey, string baseUri, HttpClient httpClient)
        +Task~T~ Chat~T~(string req, CancellationToken cancellationToken)
        +Task~string~ ChatStr(string req, CancellationToken cancellationToken)
        +IAsyncEnumerable~T~ ChatStreamed~T~(string req, CancellationToken cancellationToken)
        +IAsyncEnumerable~string~ ChatStreamedToStr(string request, CancellationToken cancellationToken)
        +void Dispose()
    }
```

Key features:
- Manages HTTP client with proper authentication headers
- Supports streaming and non-streaming API calls
- Error handling and response processing
- Resource cleanup through `IDisposable` implementation

Sources: [group/AiOpenAi/OpenAiClient.cs:15-213]()

### Request Model

The `OpenAIRequest` class defines the structure for requests to the OpenAI API, supporting both chat completions and other API formats.

```mermaid
classDiagram
    class "OpenAIRequest" {
        +string Model
        +List~OpenAIChatMessage~ Messages
        +string Prompt
        +int max_tokens
        +float Temperature
        +float top_p
        +int top_k
        +int Seed
        +bool Stream
        +List~string~ Stop
        +string UserId
    }
    
    class "OpenAIChatMessage" {
        +string Role
        +string Content
        +string Quote
        +IList~OpenAIFileContent~ Contents
    }
    
    class "OpenAIFileContent" {
        +string Type
        +string Text
        +ImageUrl ImageUrl
        +CreateTextContent(string text) OpenAIFileContent
        +CreateImageUrlContent(string imageUrl, string detail) OpenAIFileContent
        +CreateImageBinaryContent(byte[] binaryImage, string imageType, string detail) OpenAIFileContent
    }
    
    class "ImageUrl" {
        +string Url
    }
    
    "OpenAIRequest" --> "OpenAIChatMessage" : contains
    "OpenAIChatMessage" --> "OpenAIFileContent" : contains
    "OpenAIFileContent" --> "ImageUrl" : contains
```

The request model includes:
- Core parameters like model, messages, and generation controls
- Support for different message types (text and images)
- Utility methods for creating content objects

Sources: [group/AiOpenAi/OpenAI/OpenAIRequest.cs:6-182]()

### Response Model

The `OpenAIResponse` class defines the structure for responses from the OpenAI API.

```mermaid
classDiagram
    class "OpenAIResponse" {
        +string id
        +string obj
        +long created
        +string model
        +string system_fingerprint
        +ChatUsage usage
        +List~ChoicesModel~ choices
    }
    
    class "ChoicesModel" {
        +string finish_reason
        +int index
        +OpenAIMessage delta
        +OpenAIMessage message
    }
    
    class "OpenAIMessage" {
        +string role
        +string content
        +string reasoning_content
    }
    
    class "ChatUsage" {
        +int OutputTokens
        +int InputTokens
        +int TotalTokens
    }
    
    "OpenAIResponse" --> "ChoicesModel" : contains
    "OpenAIResponse" --> "ChatUsage" : contains
    "ChoicesModel" --> "OpenAIMessage" : contains
```

The response model includes:
- Metadata about the response (id, model, etc.)
- Generated content in the `choices` list
- Token usage statistics
- Support for both streaming deltas and complete messages

Sources: [group/AiOpenAi/OpenAI/OpenAIResponse.cs:5-73]()

## Usage Patterns

### Basic Usage Flow

The following diagram illustrates the typical flow when using the OpenAI integration:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant ComAI as "ComAiOpenAi"
    participant Client as "OpenAiClient"
    participant API as "OpenAI API"
    
    App->>ComAI: Call Use(apiKey, baseUrl, request)
    ComAI->>ComAI: Prepare request JSON
    ComAI->>Client: Create client with apiKey and baseUrl
    
    alt Stream=true
        ComAI->>Client: Call ChatStreamedToStr(reqJson)
        Client->>API: Send streaming HTTP request
        API-->>Client: Stream response chunks
        loop For each chunk
            Client-->>ComAI: Yield each response chunk
            ComAI-->>App: Yield each response chunk
        end
    else Stream=false
        ComAI->>Client: Call ChatStr(reqJson)
        Client->>API: Send HTTP request
        API-->>Client: Return complete response
        Client-->>ComAI: Return response string
        ComAI-->>App: Yield response string
    end
```

This diagram shows how:
1. The application calls `ComAiOpenAi.Use()` with API key and request data
2. `ComAiOpenAi` creates an instance of `OpenAiClient`
3. Based on the `Stream` parameter, it either uses streaming or non-streaming API calls
4. Responses are returned to the application as an async enumerable

Sources: [group/AiOpenAi/ComAiOpenAi.cs:10-56](), [group/AiOpenAi/OpenAiClient.cs:80-210]()

### Example: Creating a Chat Request

Here's how to create a request object for chat completions:

```csharp
var request = new OpenAIRequest
{
    Model = "gpt-3.5-turbo",
    Messages = new List<OpenAIChatMessage>
    {
        new OpenAIChatMessage { Role = "system", Content = "You are a helpful assistant." },
        new OpenAIChatMessage { Role = "user", Content = "Tell me about AI novels." }
    },
    Temperature = 0.7f,
    max_tokens = 1000,
    Stream = true
};
```

Then use it with the `ComAiOpenAi` class:

```csharp
string apiKey = "your-api-key";
await foreach (var response in ComAiOpenAi.Use(apiKey, "", request))
{
    // Process each chunk of the response
    Console.WriteLine(response);
}
```

Sources: [group/AiOpenAi/OpenAI/OpenAIRequest.cs:6-47](), [group/AiOpenAi/ComAiOpenAi.cs:10-56]()

## Multimodal Support

The OpenAI integration supports multimodal interactions, including sending images to vision-capable models.

### Text and Image Content

The request model allows for different content types:

```mermaid
flowchart TD
    A["OpenAIChatMessage"] --> B["Text Content"]
    A --> C["Image Content"]
    
    C --> D["URL Image"]
    C --> E["Base64 Image"]
    
    subgraph "Content Types"
        B
        C
    end
    
    subgraph "Image Sources"
        D
        E
    end
```

This diagram shows how the chat message structure supports both text and image content, with images available via URL or base64-encoded data.

Sources: [group/AiOpenAi/OpenAI/OpenAIRequest.cs:52-170]()

### Creating Image Content

The system provides utility methods for creating image content:

1. From an image URL:
```csharp
var imageContent = OpenAIFileContent.CreateImageUrlContent("https://example.com/image.jpg");
```

2. From binary image data:
```csharp
var imageContent = OpenAIFileContent.CreateImageBinaryContent(imageBytes, "png");
```

These content objects can be added to messages:

```csharp
var request = new OpenAIRequest
{
    Model = "gpt-4-vision-preview",
    Messages = new List<OpenAIChatMessage>
    {
        new OpenAIChatMessage
        {
            Role = "user",
            Contents = new List<OpenAIFileContent>
            {
                OpenAIFileContent.CreateTextContent("What's in this image?"),
                OpenAIFileContent.CreateImageUrlContent("https://example.com/image.jpg")
            }
        }
    }
};
```

Sources: [group/AiOpenAi/OpenAI/OpenAIRequest.cs:91-146]()

## Error Handling

The OpenAI integration includes several error handling mechanisms:

1. HTTP error handling in `OpenAiClient`
2. JSON deserialization error handling
3. Regional restriction detection

Key error handling points:

- HTTP status codes 403 (Forbidden) and 503 (Service Unavailable) are checked specifically
- JSON parse errors are caught and logged
- Errors are propagated back to the caller as readable messages

Sources: [group/AiOpenAi/OpenAiClient.cs:154-167](), [group/AiOpenAi/OpenAiClient.cs:96-107]()

## Configuration Options

The OpenAI integration supports several configuration options:

| Option | Description | Default Value |
|--------|-------------|---------------|
| `baseUrl` | Base URL for the OpenAI API | https://api.openai.com/v1 |
| `apiKey` | OpenAI API key for authentication | Required parameter |
| `Model` | OpenAI model to use | Required in request |
| `Temperature` | Controls randomness (0.0-2.0) | 0.8 |
| `max_tokens` | Maximum tokens to generate | 4096 |
| `top_p` | Controls diversity via nucleus sampling | 0.8 |
| `Stream` | Whether to use streaming response | false |

These options can be adjusted based on specific requirements.

Sources: [group/AiOpenAi/OpenAI/OpenAIRequest.cs:20-28](), [group/AiOpenAi/ComAiOpenAi.cs:19-20]()

## Integration with Other Components

The OpenAI integration connects with other parts of the AI Novel system:

```mermaid
flowchart TD
    A["AI Content Creation System"] --> B["ComAiOpenAi"]
    C["Knowledge Management System"] --> B
    D["AI Group Chat System"] --> B
    
    B --> E["OpenAi API"]
    
    subgraph "External AI Integration"
        B
        E
    end
    
    subgraph "AI Novel Core Systems"
        A
        C
        D
    end
```

This diagram illustrates how the OpenAI integration serves as a bridge between the core AI Novel systems and OpenAI's external API services.

Sources: [group/AiOpenAi/ComAiOpenAi.cs:8-57]()

## Summary

The OpenAI integration provides AI Novel with a robust connection to OpenAI's powerful language models, enabling:

1. Text generation for novel writing and content creation
2. Chat-based interactions with configurable parameters
3. Support for both streaming and non-streaming responses
4. Multimodal capabilities with text and image inputs
5. Flexible configuration options

This integration forms a key part of the external AI capabilities of the system, allowing users to leverage state-of-the-art AI models for creative and informational purposes.

---

# Page: Local Models Configuration

# Local Models Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This document explains how to configure and use local AI models within the AI Novel (多样智能) system. Local models provide privacy advantages, offline operation capability, and customization options beyond what cloud-based models offer.

## Purpose and Scope

This guide focuses specifically on configuring and using local AI models, including GGUF models and integration with Ollama. For information about configuring external AI providers like OpenAI, see [OpenAI Integration](#5.1).

## Supported Local Model Types

The AI Novel system supports two primary types of local models:

### GGUF Models

GGUF (GPT-Generated Unified Format) is a file format for storing large language models that replaced the older GGML format. The system supports direct loading of GGUF model files with features including:

- Support for various quantization levels (Q4_K_M, Q5_K_M, Q8_0, etc.)
- Adjustable inference parameters
- Compatibility with different model architectures (Llama, Mistral, etc.)

### Ollama Integration

Ollama is a tool that simplifies running large language models locally. The AI Novel system integrates with Ollama to provide:

- Easy model management through Ollama's interface
- Access to Ollama's model library
- Simplified deployment of complex models

Sources: [README.md:96-96](), [README.md:163-164]()

## Local Models Architecture

The following diagram illustrates how local models are integrated within the AI Novel system architecture:

```mermaid
flowchart TD
    User["User"] --> UI["AI Novel Interface"]
    UI --> AIDispatcher["AI Dispatcher"]
    
    subgraph "Local Model Processing"
        AIDispatcher --> LocalClient["Local Models Client"]
        LocalClient --> GGUFProcessor["GGUF Model Processor"]
        LocalClient --> OllamaConnector["Ollama Connector"]
        
        GGUFProcessor --> ModelLoader["Model Loader"]
        ModelLoader --> InferenceEngine["Inference Engine"]
        
        OllamaConnector --> OllamaAPI["Ollama API"]
        OllamaAPI --> OllamaModels["Ollama Models"]
    end
    
    subgraph "External AI Integration"
        AIDispatcher --> OpenAIClient["OpenAI Client"]
        AIDispatcher --> GeminiClient["Google Gemini Client"]
        AIDispatcher --> OtherClients["Other API Clients"]
    end
    
    InferenceEngine --> ResponseProcessor["Response Processor"]
    OllamaModels --> ResponseProcessor
    OpenAIClient --> ResponseProcessor
    GeminiClient --> ResponseProcessor
    OtherClients --> ResponseProcessor
    ResponseProcessor --> UI
```

Sources: [README.md:157-167]()

## Configuration Workflow

The following diagram shows the workflow for configuring local models in the system:

```mermaid
flowchart TB
    A["Start Configuration"] --> B["Select Model Type"]
    B -->|"GGUF Models"| C["Configure GGUF Options"]
    B -->|"Ollama"| D["Configure Ollama Connection"]
    
    C --> E["Select Model File"]
    C --> F["Set Context Length"]
    C --> G["Set Generation Parameters"]
    
    D --> H["Set Ollama Endpoint"]
    D --> I["Select Ollama Model"]
    
    E --> J["Test Configuration"]
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|"Success"| K["Save Configuration"]
    J -->|"Failure"| L["Troubleshoot Issues"]
    L --> B
```

Sources: [README.md:135-138]()

## Setting Up GGUF Models

To configure GGUF models for local use:

1. Obtain compatible GGUF model files from sources like Hugging Face or GitHub
2. Place model files in a directory accessible to the application
3. In the AI Novel interface, navigate to the AI platforms configuration section
4. Select "Local GGUF Models" as the model type
5. Configure the following parameters:
   - Model path: Location of your .gguf file
   - Context length: Maximum tokens the model can process at once
   - Temperature and other generation parameters

GGUF models come in different quantization levels that affect memory usage and performance:

| Quantization | Memory Usage | Quality | Recommended For |
|--------------|--------------|---------|-----------------|
| Q4_K_M | Lower | Good | Systems with limited RAM (8-16GB) |
| Q5_K_M | Medium | Better | Balanced performance (16GB+ RAM) |
| Q8_0 | Higher | Best | High-performance systems (24GB+ RAM) |

Sources: [README.md:136-137](), [README.md:164]()

## Setting Up Ollama

To use models through Ollama:

1. Install Ollama on your system from [ollama.ai](https://ollama.ai)
2. Pull desired models using Ollama's command-line interface (e.g., `ollama pull mistral`)
3. In the AI Novel interface, navigate to the AI platforms configuration section
4. Select "Ollama" as the model type
5. Configure the Ollama endpoint (typically http://localhost:11434)
6. Select the model to use from available Ollama models
7. Test the connection to verify proper integration

Popular models available through Ollama include:

| Model | Size | Description |
|-------|------|-------------|
| Llama 2 | 7B/13B/70B | Meta's open-source LLM with various sizes |
| Mistral | 7B | Efficient open-source model with strong performance |
| Wizard | 7B/13B | Instruction-tuned models for different tasks |
| Phi-2 | 2.7B | Small but capable model from Microsoft |

Sources: [README.md:96](), [README.md:137]()

## Hardware Requirements

Running local models requires sufficient hardware resources. Here are the recommended specifications:

| Component | Minimum Requirement | Recommended for Large Models |
|-----------|---------------------|------------------------------|
| CPU | 4+ cores, modern architecture | 8+ cores |
| RAM | 8GB for small models | 16GB+ for medium models, 32GB+ for large models |
| Storage | 10GB free space | 50GB+ for multiple models |
| GPU (optional) | CUDA-compatible NVIDIA GPU | 8GB+ VRAM |

Sources: [README.md:164]()

## Performance Optimization

To optimize the performance of local models:

1. **Model Selection**: Choose model size based on your hardware capabilities
2. **Quantization Level**: Higher quantization (e.g., Q4 vs Q8) reduces memory usage at some quality cost
3. **Context Length**: Reducing maximum context length decreases memory requirements
4. **GPU Acceleration**: Enable when available for significantly improved performance
5. **Batch Processing**: Adjust batch sizes based on your use case

Sources: [README.md:164]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Model fails to load | Insufficient memory | Use a smaller model or higher quantization level |
| Slow inference speed | CPU-only processing or unsuitable thread count | Enable GPU acceleration if available or adjust thread count |
| "Out of memory" errors | Model too large for system RAM/VRAM | Use a smaller model, increase quantization, or reduce context length |
| Connection errors with Ollama | Ollama service not running | Ensure Ollama is running on your system |
| Poor model performance | Incompatible or corrupted model file | Re-download the model or try a different version |

Sources: [README.md:135-137]()

## Integration with System Components

Local models integrate with various components of the AI Novel system:

```mermaid
flowchart LR
    subgraph "Local Models"
        GGUFModels["GGUF Models"]
        Ollama["Ollama"]
    end
    
    subgraph "System Components"
        NovelWriting["Novel Writing System"]
        KnowledgeBase["Knowledge Base"]
        AIGroupChat["AI Group Chat"]
        CharacterDev["Character Development"]
    end
    
    GGUFModels --> NovelWriting
    GGUFModels --> KnowledgeBase
    GGUFModels --> AIGroupChat
    GGUFModels --> CharacterDev
    
    Ollama --> NovelWriting
    Ollama --> KnowledgeBase
    Ollama --> AIGroupChat
    Ollama --> CharacterDev
```

These integrations enable:

1. **AI Content Creation**: Generate novel content, outlines, and chapter details
2. **Knowledge Management**: Process and analyze text for knowledge bases and graphs
3. **AI Group Chat**: Power multi-agent conversations with local models
4. **Character Development**: Create and evolve character profiles for storytelling

Sources: [README.md:29-33]()

## Supported Model Sources

The AI Novel system can work with models from various sources:

1. **GitHub Model Lists**: The system can pull model lists from GitHub repositories
2. **Hugging Face**: Models hosted on Hugging Face can be downloaded and used
3. **Direct Downloads**: Models obtained from other sources can be loaded if in compatible formats

Note that for GitHub model lists, the free version may not support automatic listing, requiring manual configuration.

Sources: [README.md:122-123](), [README.md:132]()

## Conclusion

Local models provide powerful AI capabilities while maintaining privacy and enabling offline use. By configuring either GGUF models directly or using the Ollama integration, you can enhance the AI Novel system with local processing capabilities for various tasks, including novel writing, knowledge management, and AI conversations.

For additional configuration options and detailed guides on using specific platforms, refer to the provided documentation links and system tutorials.

---

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- group/start.csproj

</details>



This document provides a technical overview of the AI Novel (多样智能) system architecture, implementation details, and key components. It explains how the different subsystems work together to deliver the application's functionality. For specific build and deployment information, see [Build and Deployment](#6.1).

## System Architecture Overview

The AI Novel system is built on a modular architecture with clear separation of concerns. The core application is implemented in .NET 8.0, with a modified version of OpenWebUI for the frontend interface.

```mermaid
flowchart TD
    UI["Modified OpenWebUI Interface"] <--> CoreApp["Core Application (.NET 8.0)"]
    
    CoreApp --> AIProcLayer["AI Processing Layer"]
    CoreApp --> DataLayer["Data Storage Layer"]
    CoreApp --> UICom["UI Communication Layer"]
    
    AIProcLayer --> Dispatcher["AiDispatcher"]
    Dispatcher --> Agents["AiAgent"]
    Agents --> Clients["AI Platform Clients"]
    
    Clients --> OpenAIClient["ComAiOpenAi"]
    Clients --> GeminiClient["Gemini Client"]
    Clients --> LocalClient["Local Models Client"]
    Clients --> OtherClients["Other API Clients"]
    
    DataLayer --> KnowledgeBase["Knowledge Base"]
    DataLayer --> VectorStorage["Vector Storage (Chroma)"]
    DataLayer --> DocStorage["Document Storage"]
    DataLayer --> SettingsStorage["Settings Storage"]
```

Sources: README.md, group/start.csproj

## Core Components

### AI Processing Layer

The AI Processing Layer manages communication with various AI platforms through a standardized interface. This layer contains the following key components:

```mermaid
flowchart TD
    subgraph "AI Processing Layer"
        Dispatcher["AiDispatcher"] --> |"Manages"| Agents["AiAgent"]
        Agents --> |"Configured by"| AgentConfig["AiAgentConfig"]
        Agents --> |"Uses"| Clients["AI Platform Clients"]
        
        Clients --> OpenAIImpl["ComAiOpenAi"]
        OpenAIImpl --> OpenAIClient["OpenAiClient"]
        OpenAIClient --> |"Uses"| ReqResp["OpenAIRequest/Response"]
        
        Clients --> GeminiImpl["Google Gemini Client"]
        Clients --> ZhipuImpl["Zhipu GLM Client"]
        Clients --> AlibabaImpl["Alibaba Client"]
        Clients --> BaiduImpl["Baidu Client"]
        Clients --> SiliconFlowImpl["SiliconFlow Client"]
        Clients --> OllamaImpl["Ollama Client"]
        Clients --> GGUFImpl["Local GGUF Models Client"]
    end
```

Sources: README.md

**Key Components:**

1. **AiDispatcher**: The central component that receives requests from the application and routes them to appropriate AI agents
2. **AiAgent**: Specialized components for handling specific AI tasks (novel writing, knowledge processing, etc.)
3. **AI Platform Clients**: Adapters for communicating with different AI services (OpenAI, Gemini, etc.)

### Data Storage Layer

The Data Storage Layer handles persistent data management, including knowledge bases, vector storage, and user settings.

```mermaid
flowchart TD
    subgraph "Data Storage Layer"
        KnowledgeBase["Knowledge Base"] --> |"Processes"| Chunks["Text Chunk Processor"]
        KnowledgeBase --> |"Stores"| KBData["Knowledge Data"]
        
        VectorDB["Vector Storage"] --> |"Uses"| Embeddings["M3E Embedding Model"]
        VectorDB --> |"Implements"| ChromaDB["Chroma Vector DB"]
        
        DocStorage["Document Storage"] --> |"Manages"| Files["File System"]
        Settings["Settings Storage"] --> |"Manages"| UserConfig["User Configuration"]
    end
```

Sources: README.md

**Key Components:**

1. **Knowledge Base**: Stores structured and unstructured information for AI reference
2. **Vector Storage**: Maintains vector embeddings using M3E model for semantic search
3. **Document Storage**: Manages uploaded files and generated content
4. **Settings Storage**: Maintains user preferences and AI configuration

## AI Platform Integration

The system supports multiple AI platforms through a standardized interface, allowing users to choose their preferred AI service.

| AI Platform | Integration Type | Configuration |
|-------------|------------------|--------------|
| OpenAI | API Key | Custom endpoint support with key rotation |
| Google Gemini | API Key | Supports proxy configurations |
| Zhipu GLM | API Key | Supports GLM-4, GLM-4-flash, GLM-4-long |
| Alibaba | API Key | Standard API integration |
| Baidu | API Key | Standard API integration |
| SiliconFlow | API Key | Free tier access with token limits |
| Ollama | Local | Local model server integration |
| GGUF Models | Local | Direct local model loading |

Sources: README.md

The platform integration is implemented with adapter classes that translate between the system's standardized request format and platform-specific API formats. This allows for easy switching between AI providers without affecting the rest of the application.

## Text Processing Implementation

The system employs sophisticated text processing techniques for knowledge management, vectorization, and book analysis.

```mermaid
flowchart TD
    subgraph "Text Processing System"
        TextProc["Text Processing"] --> Vectorization["Vector Processing"]
        TextProc --> BookAnalysis["Book Analysis Library"]
        TextProc --> ChunkProcessing["Text Chunk Processing"]
        
        Vectorization --> |"Uses"| M3EModel["M3E Embedding Model"]
        Vectorization --> |"Stores in"| ChromaVDB["Chroma Vector DB"]
        
        BookAnalysis --> ChapterSplit["Chapter Splitting"]
        BookAnalysis --> ContentAnalysis["Content Analysis"]
        BookAnalysis --> CharacterAnalysis["Character Analysis"]
        BookAnalysis --> PlotAnalysis["Plot Analysis"]
        
        ChunkProcessing --> ProcessDocs["Document Processing"]
        ChunkProcessing --> CreateKG["Knowledge Graph Creation"]
    end
```

Sources: README.md

**Key Components:**

1. **Vector Processing**: Converts text into vector embeddings for semantic search
2. **Book Analysis Library**: Analyzes books to extract characters, plot elements, and writing patterns
3. **Text Chunk Processing**: Breaks documents into manageable chunks for knowledge base integration

## Technical Dependencies

The system relies on several key technical dependencies to function properly:

| Dependency | Version | Purpose |
|------------|---------|---------|
| .NET | 8.0 | Core application runtime |
| Newtonsoft.Json | 13.0.3 | JSON processing and serialization |
| System.IO.Pipelines | 9.0.0 | High-performance I/O operations |
| M3E Model | - | Local text vectorization model |
| Chroma | - | Vector database for embeddings |
| Modified OpenWebUI | - | User interface framework |

Sources: group/start.csproj, README.md

## Build Process

The system uses modern build techniques to create a compact, efficient application:

```mermaid
flowchart LR
    Source["Source Code"] --> Compile[".NET Compiler"]
    Compile --> Binaries["Application Binaries"]
    Binaries --> AOT["AOT Compilation"]
    AOT --> Package["Self-contained Package (<100MB)"]
```

Sources: group/start.csproj, README.md

The build process leverages .NET 8.0's Ahead-of-Time (AOT) compilation capabilities to reduce the application size to under 100MB while maintaining performance. This makes the application easy to distribute and install.

## Data Flow Architecture

The following diagram illustrates how data flows through the system during a typical operation, such as AI-assisted novel writing:

```mermaid
sequenceDiagram
    participant User
    participant UI as Modified OpenWebUI
    participant Core as Core Application
    participant Dispatcher as AiDispatcher
    participant Agent as AiAgent
    participant AIClient as AI Platform Client
    participant KB as Knowledge Base
    participant Vector as Vector Storage
    
    User->>UI: Request (e.g., Generate Chapter)
    UI->>Core: Forward Request
    Core->>KB: Query Relevant Knowledge
    KB->>Vector: Semantic Search
    Vector-->>KB: Return Relevant Chunks
    KB-->>Core: Return Knowledge Context
    Core->>Dispatcher: Request with Context
    Dispatcher->>Agent: Route to Appropriate Agent
    Agent->>AIClient: Format Platform-Specific Request
    AIClient->>AIClient: Add API Keys & Format
    AIClient-->>Agent: Stream Response
    Agent-->>Dispatcher: Process Response
    Dispatcher-->>Core: Return Processed Result
    Core-->>UI: Return Formatted Result
    UI-->>User: Display Result
```

Sources: README.md

## Storage Architecture

The system uses a local-first storage approach to ensure privacy and offline functionality:

| Data Type | Storage Method | Format | Purpose |
|-----------|---------------|--------|---------|
| Knowledge Base | Local files | JSON/Text | Store structured knowledge |
| Vector Embeddings | Chroma DB | Binary | Semantic search capabilities |
| User Settings | Configuration files | JSON | Store user preferences |
| AI Configurations | Configuration files | JSON | Store API keys and endpoints |
| Chat History | Local files | JSON | Store conversation history |
| Novel Content | Local files | Text/JSON | Store created content |

Sources: README.md

## Summary

The AI Novel (多样智能) system employs a sophisticated technical architecture that balances flexibility, performance, and user privacy. By using a modular design with standardized interfaces, the system can support multiple AI platforms while maintaining a consistent user experience. The local-first approach to data storage ensures that user content remains private and accessible offline.

The implementation leverages modern .NET technologies like AOT compilation for a compact application size, along with specialized components for AI processing, knowledge management, and text analysis. This architecture enables the system to provide advanced AI-assisted content creation features without requiring server-side processing.

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- group/Properties/PublishProfiles/FolderProfile.pubxml
- group/Properties/PublishProfiles/FolderProfile.pubxml.user
- group/start.csproj
- group/start.csproj.user

</details>



This page documents the build process and deployment options for the AI Novel (多样智能) system. It covers the development environment setup, build configuration, and deployment approaches for both development and production environments. For information about AI integration configuration, see [External AI Integration](#5).

## Build Environment and Requirements

The AI Novel system is built using .NET 8.0. To set up the development environment, the following prerequisites are needed:

- .NET 8.0 SDK
- IDE (Visual Studio 2022 recommended, or VS Code with C# extensions)
- Git for source control

Sources: [group/start.csproj:1-10]()

## Project Structure

The project follows a standard .NET console application structure:

```mermaid
graph TD
    A["AI Novel Project"] --> B["start.csproj (Main Project File)"]
    A --> C["Source Code Files"]
    A --> D["Properties/"]
    D --> E["PublishProfiles/"]
    E --> F["FolderProfile.pubxml (Win-x64 Deployment)"]
    B --> G["Dependencies"]
    G --> H["Newtonsoft.Json"]
    G --> I["System.IO.Pipelines"]
```

Sources: [group/start.csproj:1-17](), [group/Properties/PublishProfiles/FolderProfile.pubxml:1-18]()

## Build Configuration

The project uses the following key build configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| OutputType | Exe | Specifies a console application |
| TargetFramework | net8.0 | Sets .NET 8.0 as the target framework |
| ImplicitUsings | enable | Enables implicit using directives |
| Nullable | enable | Enables nullable reference types |
| InvariantGlobalization | true | Uses invariant globalization for reduced size |

The project also has a commented-out option for ahead-of-time (AOT) compilation that could be enabled for further performance optimization:

```xml
<!--<PublishAot>true</PublishAot>-->
```

Sources: [group/start.csproj:3-10]()

## Build Process

The build process follows the standard .NET workflow:

```mermaid
flowchart TD
    A["Source Code (.cs files)"] --> B["Compilation (dotnet build)"]
    B --> C["Intermediate Files (.dll, .pdb)"]
    C --> D["Publishing (dotnet publish)"]
    D --> E["Deployment Package"]
    
    F["Dependencies"] --> B
    G["Configuration Files"] --> D
```

To build the project in development mode:

```
dotnet build
```

To create a release build:

```
dotnet build -c Release
```

Sources: [group/start.csproj:1-17]()

## Deployment Options

The project supports multiple deployment options:

```mermaid
flowchart TD
    A["Deployment Options"] --> B["Framework-dependent"]
    A --> C["Self-contained"]
    
    B --> D["Requires .NET Runtime"]
    B --> E["Smaller Package Size"]
    
    C --> F["No External Dependencies"]
    C --> G["Larger Package Size"]
    C --> H["Portable to Systems without .NET"]
    
    C --> I["Win-x64 (Current Configuration)"]
    C --> J["Other Platforms (Linux, macOS)"]
```

Sources: [group/Properties/PublishProfiles/FolderProfile.pubxml:6-17]()

## Self-contained Deployment for Windows

The primary deployment profile is configured for Windows 64-bit environments as a self-contained application. This means the application can run on any Windows system without requiring the .NET runtime to be installed separately.

Key configuration settings:

| Setting | Value | Description |
|---------|-------|-------------|
| Configuration | Release | Optimized build |
| PublishDir | bin\Release\net8.0\publish\win-x64\ | Output directory |
| SelfContained | true | Includes .NET runtime |
| RuntimeIdentifier | win-x64 | Windows 64-bit target |
| PublishSingleFile | false | Multiple files deployment |
| PublishReadyToRun | true | Ahead-of-time compilation for faster startup |

To publish using this profile:

```
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishReadyToRun=true
```

Sources: [group/Properties/PublishProfiles/FolderProfile.pubxml:6-17]()

## Deploy to Additional Platforms

While the current configuration targets Windows 64-bit, the application can be deployed to other platforms by creating additional publish profiles with different runtime identifiers:

| Platform | Runtime Identifier | Example Command |
|----------|-------------------|-----------------|
| Windows 32-bit | win-x86 | `dotnet publish -r win-x86 --self-contained` |
| Linux | linux-x64 | `dotnet publish -r linux-x64 --self-contained` |
| macOS | osx-x64 | `dotnet publish -r osx-x64 --self-contained` |
| ARM64 | linux-arm64 | `dotnet publish -r linux-arm64 --self-contained` |

To create additional publish profiles, duplicate the existing `FolderProfile.pubxml` and modify the `RuntimeIdentifier` and `PublishDir` properties.

Sources: [group/Properties/PublishProfiles/FolderProfile.pubxml:6-17]()

## Deployment History and Versioning

The deployment history shows regular updates to the application, with multiple successful deployments occurring between July 2024 and December 2024. This indicates an active development cycle with frequent releases.

```mermaid
timeline
    title "Deployment Timeline"
    section 2024
        July : First recorded deployments
        November : Multiple deployments
        December : Latest deployments
```

The deployment history can be viewed in the `FolderProfile.pubxml.user` file, which tracks successful and failed deployment attempts.

Sources: [group/Properties/PublishProfiles/FolderProfile.pubxml.user:6-9]()

## Package Dependencies

The application has minimal external dependencies, which simplifies deployment:

| Package | Version | Purpose |
|---------|---------|---------|
| Newtonsoft.Json | 13.0.3 | JSON serialization/deserialization |
| System.IO.Pipelines | 9.0.0 | High-performance I/O |

These dependencies are automatically included in the build output.

Sources: [group/start.csproj:12-15]()

## Deployment Architecture

The deployment architecture of the AI Novel system shows how the compiled components interact:

```mermaid
flowchart TD
    A["AI Novel (.exe)"] --> B["Application Core"]
    A --> C["Bundled .NET Runtime (in self-contained mode)"]
    A --> D["Configuration Files"]
    
    B --> E["AI Dispatcher"]
    B --> F["Knowledge Management"]
    B --> G["Content Creation"]
    
    E --> H["External AI Connections"]
    H -.-> I["OpenAI API (requires internet)"]
    H -.-> J["Google Gemini API (requires internet)"]
    H -.-> K["Local GGUF Models (offline capable)"]
    
    F --> L["Local Storage"]
```

Sources: [group/start.csproj:1-17](), [group/Properties/PublishProfiles/FolderProfile.pubxml:6-17]()

## Troubleshooting Common Deployment Issues

Here are some common issues that might occur during deployment and their solutions:

1. **Failed deployments**: Check the `FolderProfile.pubxml.user` file for error details
2. **Runtime errors**: Ensure the correct runtime identifier is selected for the target platform
3. **Missing dependencies**: For non-self-contained deployments, ensure the target system has the correct .NET runtime version
4. **Performance issues**: Consider enabling `PublishReadyToRun` and exploring AOT compilation

Sources: [group/Properties/PublishProfiles/FolderProfile.pubxml.user:6-9]()

## Continuous Integration Considerations

While the repository doesn't currently show explicit CI/CD configuration, the project structure is compatible with standard CI/CD pipelines. The publish profile could be used in automated build workflows:

```mermaid
flowchart TD
    A["Source Code Repository"] --> B["CI/CD Trigger (Git Push)"]
    B --> C["Build Process"]
    C --> D["Test Execution"]
    D --> E["Publishing"]
    E --> F["Deployment"]
    
    G["Publish Profile (FolderProfile.pubxml)"] --> E
```

To implement CI/CD, standard tools like GitHub Actions, Azure DevOps, or Jenkins could be configured to use the existing publish profile.

Sources: [group/Properties/PublishProfiles/FolderProfile.pubxml:6-17]()