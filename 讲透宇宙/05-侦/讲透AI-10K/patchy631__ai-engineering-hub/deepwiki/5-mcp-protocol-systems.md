<!-- source: DeepWiki mcp.deepwiki.com · repo patchy631/ai-engineering-hub · page 5 MCP Protocol Systems · fetched 2026-11-19 -->

# MCP Protocol Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio-analysis-toolkit/README.md](audio-analysis-toolkit/README.md)
- [audio-analysis-toolkit/app.py](audio-analysis-toolkit/app.py)
- [audio-analysis-toolkit/assets/logo.png](audio-analysis-toolkit/assets/logo.png)
- [audio-analysis-toolkit/podcast.mp3](audio-analysis-toolkit/podcast.mp3)
- [audio-analysis-toolkit/requirements.txt](audio-analysis-toolkit/requirements.txt)
- [audio-analysis-toolkit/server.py](audio-analysis-toolkit/server.py)
- [kitops-mcp/README.md](kitops-mcp/README.md)
- [kitops-mcp/ml-project/Kitfile](kitops-mcp/ml-project/Kitfile)
- [kitops-mcp/ml-project/data/sample.csv](kitops-mcp/ml-project/data/sample.csv)
- [kitops-mcp/ml-project/docs/LICENSE](kitops-mcp/ml-project/docs/LICENSE)
- [kitops-mcp/ml-project/docs/README.md](kitops-mcp/ml-project/docs/README.md)
- [kitops-mcp/ml-project/model/model.pkl](kitops-mcp/ml-project/model/model.pkl)
- [kitops-mcp/ml-project/requirements.txt](kitops-mcp/ml-project/requirements.txt)
- [kitops-mcp/ml-project/train.py](kitops-mcp/ml-project/train.py)
- [kitops-mcp/prompt.txt](kitops-mcp/prompt.txt)
- [sdv-mcp/README.md](sdv-mcp/README.md)
- [sdv-mcp/data/guests.csv](sdv-mcp/data/guests.csv)
- [sdv-mcp/data/hotels.csv](sdv-mcp/data/hotels.csv)
- [sdv-mcp/data/metadata.json](sdv-mcp/data/metadata.json)
- [sdv-mcp/prompt.txt](sdv-mcp/prompt.txt)
- [sdv-mcp/pyproject.toml](sdv-mcp/pyproject.toml)
- [sdv-mcp/server.py](sdv-mcp/server.py)
- [sdv-mcp/tools.py](sdv-mcp/tools.py)
- [sdv-mcp/uv.lock](sdv-mcp/uv.lock)

</details>



This document provides a comprehensive overview of the Model Control Protocol (MCP) systems implemented in the AI Engineering Hub. These systems expose specialized domain functionality through standardized MCP interfaces, enabling AI agents to interact with ModelKit management, synthetic data generation, and audio analysis workflows.

The repository includes three main MCP server implementations: KitOps MCP Server for ML model management, SDV MCP Server for synthetic data operations, and Audio Analysis Toolkit for speech processing workflows.

## What is MCP?

The Model Control Protocol (MCP) is a standardized framework that enables AI agents to interact with specialized tools and services through a consistent interface. MCP servers expose domain-specific functionality as "tools" that can be discovered, validated, and executed by MCP-compatible clients like Cursor IDE.

MCP enables seamless integration between natural language requests and executable domain functions by providing:

1. Tool discovery and introspection
2. Parameter validation and type checking
3. Secure tool execution
4. Structured response formatting

Sources:
- [kitops-mcp/README.md:1-20]()
- [sdv-mcp/README.md:1-10]()
- [audio-analysis-toolkit/README.md:1-10]()

## MCP Architecture Overview

### System Architecture

```mermaid
graph TD
    subgraph "MCP Protocol Architecture"
        User["User"] -->|"Natural Language Query"| CursorIDE["Cursor IDE\n(MCP Host)"]
        CursorIDE -->|"Tool Requests"| MCPServers["MCP Servers"]
        MCPServers -->|"Tool Responses"| CursorIDE
        CursorIDE -->|"AI Response"| User
        
        subgraph "Domain-Specific MCP Servers"
            MCPServers --> KitOpsMCP["kitops_mcp\nFastMCP Server"]
            MCPServers --> SDVMCP["sdv_mcp\nFastMCP Server"] 
            MCPServers --> AudioMCP["assemblyai\nFastMCP Server"]
        end
        
        subgraph "External Services"
            KitOpsMCP --> JozuHub["Jozu Hub\nModelKit Registry"]
            KitOpsMCP --> KitCLI["Kit CLI\nLocal Operations"]
            SDVMCP --> SDVLib["SDV Library\nSynthetic Data"]
            AudioMCP --> AssemblyAI["AssemblyAI API\nAudio Processing"]
        end
    end
```

The MCP architecture consists of three layers:

1. **MCP Host**: Cursor IDE acts as the client interface for natural language interactions
2. **MCP Servers**: Domain-specific `FastMCP` servers that expose specialized tools 
3. **Backend Services**: External APIs and libraries that provide the actual functionality

Sources:
- [kitops-mcp/README.md:55-75]()
- [sdv-mcp/README.md:20-40]()
- [audio-analysis-toolkit/README.md:62-89]()

## MCP Server Implementation Patterns

All MCP servers in the repository follow a consistent implementation pattern using the `FastMCP` framework:

### Common Implementation Structure

```mermaid
classDiagram
    class FastMCP {
        +__init__(name: str)
        +tool() decorator
        +run(transport: str)
    }
    
    class MCPTool {
        +function_name: str
        +docstring: str
        +type_hints: dict
        +execute() -> response
    }
    
    FastMCP --> MCPTool : "Exposes via @mcp.tool()"
    
    class KitOpsMCP {
        +kit_inspect()
        +kit_pull()
        +kit_push()
        +kit_remove()
    }
    
    class SDVMCP {
        +sdv_generate()
        +sdv_evaluate() 
        +sdv_visualize()
    }
    
    class AudioMCP {
        +transcribe_audio()
        +get_audio_data()
    }
    
    FastMCP <|-- KitOpsMCP
    FastMCP <|-- SDVMCP  
    FastMCP <|-- AudioMCP
```

Each server implementation follows this pattern:

1. Import `FastMCP` from `mcp.server.fastmcp`
2. Create a named `FastMCP` instance
3. Define domain tools with `@mcp.tool()` decorator
4. Run server with `mcp.run(transport="stdio")`

Sources:
- [kitops-mcp/server.py:1-10]()
- [sdv-mcp/server.py:1-10]()
- [audio-analysis-toolkit/server.py:1-10]()

## MCP Server Implementations

### KitOps MCP Server

The KitOps MCP Server provides ModelKit management capabilities through the Kit CLI and Jozu Hub registry integration.

#### KitOps MCP Architecture

```mermaid
graph TD
    subgraph "KitOps MCP Server"
        CursorIDE["Cursor IDE"] -->|"ModelKit Operations"| KitOpsMCP["kitops_mcp\nFastMCP Server"]
        
        KitOpsMCP -->|"kit_inspect()"| KitCLI["Kit CLI\nSubprocess"]
        KitOpsMCP -->|"kit_pull()"| KitCLI
        KitOpsMCP -->|"kit_push()"| KitCLI  
        KitOpsMCP -->|"kit_remove()"| KitCLI
        
        KitCLI -->|"Remote Operations"| JozuHub["Jozu Hub Registry\njozuml/wine-class-prediction"]
        KitCLI -->|"Local Operations"| LocalStorage["Local ModelKit Storage"]
        
        KitCLI -->|"Command Results"| KitOpsMCP
        KitOpsMCP -->|"Formatted Response"| CursorIDE
    end
```

The KitOps MCP server exposes four primary tools:

| Tool | Purpose | Kit CLI Command |
|------|---------|-----------------|
| `kit_inspect` | Examine ModelKit metadata | `kit inspect <tag>` |
| `kit_pull` | Download ModelKit from registry | `kit pull <tag>` |
| `kit_push` | Upload ModelKit to registry | `kit push <path> <tag>` |
| `kit_remove` | Delete local ModelKit | `kit remove <tag>` |

#### Configuration

The server requires these environment variables in `.env`:

```
JOZU_USERNAME=<jozu_hub_email>
JOZU_PASSWORD=<jozu_hub_password>  
JOZU_NAMESPACE=<repository_name>
```

Sources:
- [kitops-mcp/README.md:35-47]()
- [kitops-mcp/server.py]()
- [kitops-mcp/ml-project/Kitfile:1-26]()

### SDV MCP Server  

The SDV MCP Server provides synthetic data generation capabilities using the Synthetic Data Vault library.

#### SDV MCP Architecture

```mermaid
graph TD
    subgraph "SDV MCP Server"
        CursorIDE["Cursor IDE"] -->|"Data Operations"| SDVMCP["sdv_mcp\nFastMCP Server"]
        
        SDVMCP -->|"sdv_generate()"| GenerateFunc["generate()"]
        SDVMCP -->|"sdv_evaluate()"| EvaluateFunc["evaluate()"]
        SDVMCP -->|"sdv_visualize()"| VisualizeFunc["visualize()"]
        
        GenerateFunc -->|"CSVHandler.read()"| DataFolder["data/\nhotels.csv, guests.csv\nmetadata.json"]
        GenerateFunc -->|"HMASynthesizer"| SDVLib["SDV Library\nSynthetic Data Generation"]
        GenerateFunc -->|"Output"| SyntheticFolder["synthetic_data/\nGenerated CSV Files"]
        
        EvaluateFunc -->|"evaluate_quality()"| SDVLib
        EvaluateFunc -->|"Compare"| DataFolder
        EvaluateFunc -->|"Compare"| SyntheticFolder
        
        VisualizeFunc -->|"get_column_plot()"| SDVLib
        VisualizeFunc -->|"Output"| PlotsFolder["evaluation_plots/\nVisualization PNG Files"]
        
        SDVMCP -->|"Results"| CursorIDE
    end
```

The SDV MCP server provides three core tools:

| Tool | Function | Output |
|------|----------|---------|
| `sdv_generate` | Generate synthetic data from real CSV data | Synthetic CSV files in `synthetic_data/` |
| `sdv_evaluate` | Compare synthetic vs real data quality | Quality metrics and scores |
| `sdv_visualize` | Create column distribution plots | PNG visualizations in `evaluation_plots/` |

#### Data Structure

The system expects this folder structure:

```
data/
├── metadata.json     # SDV metadata specification
├── hotels.csv       # Parent table  
└── guests.csv       # Child table with foreign key
```

Sources:
- [sdv-mcp/README.md:1-10]()
- [sdv-mcp/server.py:9-82]()
- [sdv-mcp/tools.py:9-189]()
- [sdv-mcp/data/metadata.json:1-77]()

### Audio Analysis Toolkit

The Audio Analysis Toolkit provides comprehensive audio processing through AssemblyAI integration, available as both a Streamlit app and MCP server.

#### Audio Analysis MCP Architecture

```mermaid
graph TD
    subgraph "Audio Analysis Toolkit"
        CursorIDE["Cursor IDE"] -->|"Audio Requests"| AudioMCP["assemblyai\nFastMCP Server"]
        StreamlitUI["Streamlit App\napp.py"] -->|"Direct Usage"| AssemblyAI["AssemblyAI API"]
        
        AudioMCP -->|"transcribe_audio()"| TranscribeFunc["transcribe_audio()"]
        AudioMCP -->|"get_audio_data()"| GetDataFunc["get_audio_data()"]
        
        TranscribeFunc -->|"TranscriptionConfig"| AssemblyAI
        GetDataFunc -->|"Access transcript"| GlobalTranscript["global transcript\nVariable"]
        
        AssemblyAI -->|"Transcript Object"| GlobalTranscript
        AssemblyAI -->|"Features"| AudioFeatures["Speaker Labels\nSentiment Analysis\nTopic Detection\nSummarization"]
        
        GlobalTranscript -->|"Formatted Data"| AudioMCP
        AudioMCP -->|"Response"| CursorIDE
    end
```

The Audio Analysis system provides two MCP tools:

| Tool | Parameters | Output |
|------|------------|--------|
| `transcribe_audio` | `audio_location: str` | Summary of transcript |
| `get_audio_data` | Feature flags (text, timestamps, summary, speakers, sentiment, topics) | Structured audio analysis data |

#### Audio Processing Features

The system supports comprehensive audio analysis:

- **Transcription**: Speech-to-text with timestamps
- **Speaker Detection**: Automatic speaker identification  
- **Sentiment Analysis**: Emotional tone analysis
- **Topic Detection**: IAB category classification
- **Summarization**: AI-generated content summaries
- **Interactive Chat**: Q&A with audio content via Lemur

Sources:
- [audio-analysis-toolkit/README.md:1-16]()
- [audio-analysis-toolkit/server.py:20-109]()
- [audio-analysis-toolkit/app.py:1-50]()

## MCP Tool Implementation Patterns

MCP tools are functions decorated with `@mcp.tool()` that expose domain functionality through a standardized interface:

### Tool Structure Pattern

```mermaid
graph TD
    subgraph "MCP Tool Implementation"
        Decorator["@mcp.tool()"] -->|"Wraps"| Function["Function\nwith Docstring & Types"]
        Function -->|"Executes"| Implementation["Domain Logic\nSubprocess/API/Library"]
        Implementation -->|"Returns"| Response["Typed Response\nstr | dict | structured"]
        
        subgraph "Example: kit_inspect"
            KitInspect["kit_inspect(tag: str)"] -->|"subprocess.run()"| KitCLI["kit inspect command"]
            KitCLI -->|"stdout"| ParsedOutput["Parsed CLI Output"]
        end
        
        subgraph "Example: sdv_generate"  
            SDVGenerate["sdv_generate(folder: str)"] -->|"CSVHandler.read()"| SDVLibrary["SDV HMASynthesizer"]
            SDVLibrary -->|"synthetic_data"| CSVFiles["Generated CSV Files"]
        end
    end
```

### Tool Requirements

Each MCP tool must include:

1. **Function signature** with type hints
2. **Comprehensive docstring** describing purpose, args, and returns
3. **Error handling** for domain-specific failures
4. **Structured responses** that MCP clients can parse

### Example Tool Implementations

**KitOps Tool Pattern:**
```python
@mcp.tool()
def kit_inspect(tag: str) -> str:
    """Inspect a ModelKit and return its metadata and structure.
    
    Args:
        tag (str): The ModelKit tag to inspect (e.g., 'jozu.ml/user/model:latest')
    
    Returns:
        str: Detailed information about the ModelKit structure and metadata
    """
```

**SDV Tool Pattern:**
```python
@mcp.tool()
def sdv_evaluate(folder_name: str) -> dict:
    """Evaluate the quality of synthetic data compared to real data.
    
    Args:
        folder_name (str): Path to folder containing original CSV data and metadata.json
    
    Returns:
        dict: Evaluation results including overall score and detailed properties
    """
```

Sources:
- [kitops-mcp/server.py:11-50]()
- [sdv-mcp/server.py:30-50]()
- [audio-analysis-toolkit/server.py:20-43]()

## MCP Server Setup and Configuration

### Installation and Dependencies

Each MCP server has specific dependencies managed through `uv` or `pip`:

**KitOps MCP Server:**
```bash
cd kitops-mcp
uv sync
```

**SDV MCP Server:**
```bash  
cd sdv-mcp
uv sync
```

**Audio Analysis Toolkit:**
```bash
cd audio-analysis-toolkit
pip install -r requirements.txt
```

### Environment Configuration

#### KitOps MCP Environment

Create `kitops-mcp/.env` with Jozu Hub credentials:
```
JOZU_USERNAME=<your_jozu_hub_email>
JOZU_PASSWORD=<your_jozu_hub_password>
JOZU_NAMESPACE=<repository_name>
```

#### Audio Analysis Environment  

Create `audio-analysis-toolkit/.env` with AssemblyAI API key:
```
ASSEMBLYAI_API_KEY=<your_assemblyai_api_key>
```

### MCP Client Configuration

Configure Cursor IDE to connect to MCP servers by adding to your global `mcp.json`:

```json
{
  "mcpServers": {
    "kitops_mcp": {
      "command": "uv",
      "args": [
        "--directory", 
        "/path/to/ai-engineering-hub/kitops-mcp",
        "run", "--with", "mcp", "server.py"
      ]
    },
    "sdv_mcp": {
      "command": "uv", 
      "args": [
        "--directory",
        "/path/to/ai-engineering-hub/sdv-mcp", 
        "run", "--with", "mcp", "server.py"
      ]
    },
    "assemblyai": {
      "command": "python",
      "args": ["server.py"],
      "env": {
        "ASSEMBLYAI_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```

### Running MCP Servers

Each server runs independently via `mcp.run(transport="stdio")`:

```bash
# KitOps MCP
cd kitops-mcp && uv run --with mcp server.py

# SDV MCP  
cd sdv-mcp && uv run --with mcp server.py

# Audio Analysis MCP
cd audio-analysis-toolkit && python server.py
```

Sources:
- [kitops-mcp/README.md:50-77]()
- [sdv-mcp/README.md:14-40]()
- [audio-analysis-toolkit/README.md:64-87]()

## Integration Patterns and Workflows

### CLI Integration Pattern

MCP servers can wrap command-line tools through subprocess execution:

#### KitOps CLI Integration

```mermaid
graph TD
    subgraph "CLI Integration Pattern"
        MCPTool["kit_inspect()"] -->|"subprocess.run()"| CLICommand["kit inspect <tag>"]
        CLICommand -->|"stdout/stderr"| ProcessResult["subprocess.CompletedProcess"]
        ProcessResult -->|"returncode check"| ErrorHandling["Error Handling"]
        ProcessResult -->|"stdout.decode()"| ParsedOutput["Formatted Response"]
        
        subgraph "Environment Setup"
            EnvVars[".env File\nJOZU_USERNAME\nJOZU_PASSWORD"] -->|"os.environ"| CLICommand
            KitCLIBinary["kit CLI Binary"] -->|"PATH"| CLICommand
        end
    end
```

The CLI integration pattern involves:
1. **Environment preparation** with credentials and PATH setup
2. **Subprocess execution** with proper error handling  
3. **Output parsing** to format responses for MCP clients
4. **Error propagation** with meaningful error messages

### Library Integration Pattern

MCP servers can directly integrate with Python libraries:

#### SDV Library Integration

```mermaid
graph TD
    subgraph "Library Integration Pattern" 
        MCPTool["sdv_generate()"] -->|"CSVHandler.read()"| DataLoader["CSV Data Loading"]
        DataLoader -->|"Metadata.load_from_json()"| MetadataLoader["Metadata Processing"]
        MetadataLoader -->|"HMASynthesizer()"| Synthesizer["SDV Synthesizer"]
        Synthesizer -->|"fit(data)"| Training["Model Training"]
        Training -->|"sample(scale=1)"| Generation["Data Generation"]
        Generation -->|"to_csv()"| OutputFiles["CSV Output Files"]
        
        subgraph "Error Handling"
            FileCheck["File Existence\nValidation"] --> DataLoader
            MetadataValidation["Metadata Schema\nValidation"] --> MetadataLoader
            SynthesizerErrors["SDV Library\nExceptions"] --> Training
        end
    end
```

The library integration pattern includes:
1. **Input validation** for files and data structures
2. **Library object creation** with proper configuration
3. **Error handling** for library-specific exceptions
4. **Output management** with structured file organization

### API Integration Pattern

MCP servers can integrate with external APIs for specialized services:

#### AssemblyAI API Integration

```mermaid
graph TD
    subgraph "API Integration Pattern"
        MCPTool["transcribe_audio()"] -->|"TranscriptionConfig"| ConfigBuilder["Configuration Object"]
        ConfigBuilder -->|"Transcriber()"| APIClient["AssemblyAI Client"]
        APIClient -->|"transcribe()"| APIRequest["HTTP API Request"]
        APIRequest -->|"polling/webhook"| TranscriptResult["Transcript Object"]
        TranscriptResult -->|"attribute access"| FeatureExtraction["Feature Extraction\n(speakers, sentiment, etc.)"]
        
        subgraph "Configuration"
            EnvAPIKey["ASSEMBLYAI_API_KEY"] -->|"aai.settings.api_key"| APIClient
            AudioLocation["audio_location\n(URL or file path)"] --> APIRequest
            ProcessingOptions["speaker_labels=True\nsentiment_analysis=True\nsummarization=True"] --> ConfigBuilder
        end
    end
```

The API integration pattern involves:
1. **API client configuration** with authentication and settings
2. **Request building** with proper parameters and options
3. **Response handling** with structured data extraction
4. **State management** for multi-step processing workflows

Sources:
- [kitops-mcp/server.py:11-80]()
- [sdv-mcp/tools.py:20-46]()
- [audio-analysis-toolkit/server.py:31-42]()

## Conclusion

MCP-based agent systems provide a flexible, standardized way to build agent applications that can use a variety of tools and services. The three implementations in the repository demonstrate different approaches to building RAG systems with MCP:

1. **Eyelevel MCP RAG**: Simple integration with GroundX for document search and retrieval
2. **MCP Agentic RAG**: Combined vector database and web search capabilities
3. **Cursor LinkUp MCP**: Integration with LlamaIndex for advanced RAG capabilities

Each implementation follows the same basic pattern of defining tools with the `@mcp.tool()` decorator and exposing them through a FastMCP server, while integrating with different backend services and capabilities.

---

