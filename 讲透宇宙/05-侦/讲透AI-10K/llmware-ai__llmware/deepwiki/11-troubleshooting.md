<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 11 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/community.md](docs/community/community.md)
- [docs/community/faq.md](docs/community/faq.md)
- [docs/community/join_our_community.md](docs/community/join_our_community.md)
- [docs/community/need_help.md](docs/community/need_help.md)
- [docs/community/troubleshooting.md](docs/community/troubleshooting.md)
- [docs/components/agent_inference_server.md](docs/components/agent_inference_server.md)
- [docs/components/agents.md](docs/components/agents.md)
- [docs/components/components.md](docs/components/components.md)
- [docs/components/data_stores.md](docs/components/data_stores.md)
- [docs/components/embedding_models.md](docs/components/embedding_models.md)
- [docs/components/library.md](docs/components/library.md)
- [docs/components/model_catalog.md](docs/components/model_catalog.md)
- [docs/examples/agents.md](docs/examples/agents.md)
- [docs/examples/datasets.md](docs/examples/datasets.md)
- [wheel_archives/README.md](wheel_archives/README.md)

</details>



This page provides systematic guidance for diagnosing and resolving common issues encountered when using llmware. It covers installation problems, model configuration issues, database connectivity, performance optimization, and debugging strategies.

For general setup and installation guidance, see [Installation](#6.1). For specific model configuration details, see [Models](#4). For database configuration options, see [Storage Systems](#2.3).

## Common Issue Categories

llmware troubleshooting issues typically fall into several primary categories based on the system architecture:

```mermaid
flowchart TD
    UserIssue["User Reports Issue"]
    
    InstallCheck{"Installation<br/>Complete?"}
    ModelCheck{"Model Loading<br/>Correctly?"}
    DatabaseCheck{"Database<br/>Connected?"}
    PerformanceCheck{"Performance<br/>Acceptable?"}
    
    InstallIssues["Installation Issues<br/>- Pip package conflicts<br/>- Missing dependencies<br/>- Platform compatibility"]
    
    ModelIssues["Model Issues<br/>- GGUF loading failures<br/>- HuggingFace downloads<br/>- CUDA configuration<br/>- Memory limitations"]
    
    DatabaseIssues["Database Issues<br/>- Collection DB connection<br/>- Vector DB configuration<br/>- Permission errors<br/>- Path issues"]
    
    PerformanceIssues["Performance Issues<br/>- Slow inference<br/>- Memory usage<br/>- GPU utilization<br/>- Batch processing"]
    
    ConfigResolution["Configuration<br/>Resolution"]
    
    UserIssue --> InstallCheck
    InstallCheck -->|No| InstallIssues
    InstallCheck -->|Yes| ModelCheck
    ModelCheck -->|No| ModelIssues
    ModelCheck -->|Yes| DatabaseCheck
    DatabaseCheck -->|No| DatabaseIssues
    DatabaseCheck -->|Yes| PerformanceCheck
    PerformanceCheck -->|No| PerformanceIssues
    
    InstallIssues --> ConfigResolution
    ModelIssues --> ConfigResolution
    DatabaseIssues --> ConfigResolution
    PerformanceIssues --> ConfigResolution
```

Sources: [docs/community/troubleshooting.md:1-167](), [wheel_archives/README.md:1-108]()

## Installation and Dependencies

### Package Installation Issues

| Issue Type | Symptoms | Resolution |
|------------|----------|------------|
| **Python Version Incompatibility** | Dependency constraint errors during pip install | Use Python 3.9-3.11; Python 3.12 requires llmware>=0.2.12 |
| **Dependency Conflicts** | Version constraint failures | Install in clean virtual environment; check specific dependency versions |
| **Platform Unsupported** | Parser module not found | Verify platform support; check `/lib` folder for platform-specific binaries |

The core dependency management follows this structure:

```mermaid
graph TB
    PipInstall["pip3 install llmware"]
    CoreDeps["Core Dependencies<br/>- numpy<br/>- huggingface_hub<br/>- tokenizers<br/>- boto3<br/>- colorama"]
    ExtrasDeps["Extras Dependencies<br/>- transformers<br/>- torch<br/>- openai<br/>- chromadb<br/>- pymilvus"]
    
    OptionalInstall["pip3 install 'llmware[full]'"]
    
    PipInstall --> CoreDeps
    OptionalInstall --> CoreDeps
    OptionalInstall --> ExtrasDeps
    
    CoreDeps --> BasicFunctionality["Basic Library Operations<br/>- Document parsing<br/>- GGUF models<br/>- SQLite database"]
    
    ExtrasDeps --> AdvancedFeatures["Advanced Features<br/>- HuggingFace models<br/>- Vector databases<br/>- API models"]
```

Sources: [wheel_archives/README.md:24-50](), [docs/community/troubleshooting.md:13-18]()

### Parser Module Issues

Parser module errors typically indicate platform or library path problems:

```python
# Check platform support
from llmware.configs import LLMWareConfig
supported_platforms = LLMWareConfig().get_supported_platforms()

# Verify lib folder structure
import os
lib_path = os.path.join(os.path.dirname(llmware.__file__), "lib")
```

**Common fixes:**
- Ensure `/lib` folder copied when cloning repository
- Verify platform-specific binaries present
- Check file permissions on library binaries

Sources: [docs/community/troubleshooting.md:20-24]()

## Model Configuration Issues

### GGUF Model Troubleshooting

GGUF model issues involve the `GGUFConfigs` class and platform-specific libraries:

```mermaid
flowchart TD
    LoadGGUF["Load GGUF Model"]
    CheckPlatform{"Platform<br/>Supported?"}
    CheckCUDA{"CUDA<br/>Available?"}
    CheckDrivers{"CUDA Drivers<br/>Version >= 12.1?"}
    
    PlatformError["Platform Error<br/>- Unsupported OS<br/>- Missing binaries"]
    CUDAError["CUDA Error<br/>- Drivers not found<br/>- Version mismatch"]
    FallbackCPU["Fallback to CPU"]
    SuccessGPU["GPU Inference"]
    SuccessCPU["CPU Inference"]
    
    LoadGGUF --> CheckPlatform
    CheckPlatform -->|No| PlatformError
    CheckPlatform -->|Yes| CheckCUDA
    CheckCUDA -->|No| FallbackCPU
    CheckCUDA -->|Yes| CheckDrivers
    CheckDrivers -->|No| CUDAError
    CheckDrivers -->|Yes| SuccessGPU
    
    FallbackCPU --> SuccessCPU
    CUDAError --> FallbackCPU
```

**Configuration Options:**

```python
from llmware.gguf_configs import GGUFConfigs

# Force CPU usage
GGUFConfigs().set_config("use_gpu", False)

# Force GPU usage
GGUFConfigs().set_config("force_gpu", True)

# Custom library path
GGUFConfigs().set_config("custom_lib_path", "/path/to/custom/llama_cpp")

# Check GPU availability
from llmware.models import ModelCatalog
gpu_status = ModelCatalog().gpu_available
```

Sources: [docs/community/troubleshooting.md:33-80](), [wheel_archives/README.md:66-90]()

### HuggingFace Model Issues

HuggingFace model problems typically involve the `HFGenerativeModel` class:

| Issue | Diagnostic | Solution |
|-------|------------|----------|
| **Model Not Found** | HTTP 404 during download | Verify model name in ModelCatalog |
| **PyTorch Compatibility** | Version mismatch errors | Use PyTorch 2.1; avoid 2.3 on Windows |
| **CUDA Not Detected** | `torch.cuda.is_available()` returns False | Install CUDA-enabled PyTorch |
| **Memory Issues** | OOM during model loading | Use quantized models or smaller variants |

```python
# Check PyTorch CUDA configuration
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")

# Install CUDA-enabled PyTorch
# pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

Sources: [docs/community/troubleshooting.md:26-32](), [wheel_archives/README.md:73-81]()

## Database and Storage Configuration

### Database Connection Flow

The database configuration follows this hierarchy through `LLMWareConfig`:

```mermaid
graph TD
    LLMWareConfig["LLMWareConfig"]
    
    CollectionDB["Collection Database<br/>set_active_db()"]
    VectorDB["Vector Database<br/>set_vector_db()"]
    
    SQLite["SQLite<br/>(Default)"]
    MongoDB["MongoDB<br/>(Production)"]
    Postgres["PostgreSQL<br/>(Enterprise)"]
    
    ChromaDB["ChromaDB<br/>(No-install)"]
    Milvus["Milvus<br/>(Production)"]
    PGVector["PG Vector<br/>(Postgres)"]
    FAISS["FAISS<br/>(Local)"]
    
    LLMWareConfig --> CollectionDB
    LLMWareConfig --> VectorDB
    
    CollectionDB --> SQLite
    CollectionDB --> MongoDB
    CollectionDB --> Postgres
    
    VectorDB --> ChromaDB
    VectorDB --> Milvus
    VectorDB --> PGVector
    VectorDB --> FAISS
```

**Common Configuration Patterns:**

```python
from llmware.configs import LLMWareConfig

# Fast start configuration (no external dependencies)
LLMWareConfig().set_active_db("sqlite")
LLMWareConfig().set_vector_db("chromadb")

# Production configuration
LLMWareConfig().set_active_db("mongo")
LLMWareConfig().set_vector_db("milvus")

# Single database configuration
LLMWareConfig().set_active_db("postgres")
LLMWareConfig().set_vector_db("postgres")
```

Sources: [docs/components/data_stores.md:14-35](), [docs/community/faq.md:58-78]()

### Library and Embedding Issues

The `Library` class manages both collection and vector database interactions:

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant CollectionDB
    participant EmbeddingHandler
    participant VectorDB
    
    User->>Library: "create_new_library()"
    Library->>CollectionDB: "Create collection"
    
    Note over User,VectorDB: Document Processing
    User->>Library: "add_files()"
    Library->>CollectionDB: "Insert text chunks"
    
    Note over User,VectorDB: Embedding Installation
    User->>Library: "install_new_embedding()"
    Library->>EmbeddingHandler: "Load embedding model"
    EmbeddingHandler->>VectorDB: "Store embeddings"
    
    Note over User,VectorDB: Error Scenarios
    CollectionDB-->>Library: "Connection Error"
    VectorDB-->>EmbeddingHandler: "Index Error"
    EmbeddingHandler-->>Library: "Model Error"
    Library-->>User: "Error Response"
```

**Debugging Database Issues:**

```python
from llmware.library import Library
from llmware.configs import LLMWareConfig

# Check active database configuration
print(f"Active DB: {LLMWareConfig().get_active_db()}")
print(f"Vector DB: {LLMWareConfig().get_vector_db()}")

# Test library creation
try:
    library = Library().create_new_library("test_library")
    print("Library creation successful")
except Exception as e:
    print(f"Library creation failed: {e}")

# Check embedding status
embedding_status = library.get_embedding_status()
print(f"Embedding status: {embedding_status}")
```

Sources: [docs/components/library.md:46-83](), [docs/community/faq.md:33-56]()

## Performance and Resource Issues

### Memory and Performance Optimization

Performance issues often relate to model size, batch processing, and resource allocation:

| Component | Memory Impact | Optimization Strategy |
|-----------|---------------|----------------------|
| **GGUF Models** | 1-8GB depending on quantization | Use Q4_K_M or Q2_K quantization |
| **HuggingFace Models** | 2-14GB for full precision | Use model.half() or quantized versions |
| **Vector Databases** | Proportional to embedding count | Use batch_size parameter |
| **Document Processing** | Depends on chunk_size | Optimize chunk_size and max_chunk_size |

```python
# Optimize library processing
library.add_files(
    input_folder_path="/path/to/docs",
    chunk_size=400,  # Smaller chunks for better memory usage
    max_chunk_size=800,
    smart_chunking=1
)

# Optimize embedding installation
library.install_new_embedding(
    embedding_model_name="mini-lm-sbert",  # Smaller model
    vector_db="chromadb",
    batch_size=100  # Smaller batches
)

# Set deterministic inference for testing
model = ModelCatalog().load_model("llmware/bling-tiny-llama-v0")
response = model.inference(
    prompt="test",
    temperature=0.0,
    sample=False
)
```

Sources: [docs/community/troubleshooting.md:83-88](), [docs/community/faq.md:181-191]()

## Agent and Function Calling Issues

### LLMfx Agent Troubleshooting

The `LLMfx` agent system has specific debugging approaches:

```mermaid
flowchart TD
    AgentStart["LLMfx Agent Start"]
    LoadWork["load_work()"]
    LoadTools["load_tool()"]
    ExecuteFunction["Execute Function"]
    
    ToolError{"Tool Loading<br/>Error?"}
    ModelError{"Model Inference<br/>Error?"}
    ResultError{"Result Parsing<br/>Error?"}
    
    DebugTool["Debug Tool Loading<br/>- Check model availability<br/>- Verify tool registration"]
    DebugModel["Debug Model Issues<br/>- Check GGUF config<br/>- Verify model path"]
    DebugResult["Debug Result Issues<br/>- Check output format<br/>- Verify JSON parsing"]
    
    Success["Function Success"]
    
    AgentStart --> LoadWork
    LoadWork --> LoadTools
    LoadTools --> ToolError
    ToolError -->|Yes| DebugTool
    ToolError -->|No| ExecuteFunction
    ExecuteFunction --> ModelError
    ModelError -->|Yes| DebugModel
    ModelError -->|No| ResultError
    ResultError -->|Yes| DebugResult
    ResultError -->|No| Success
```

**Common Agent Debugging:**

```python
from llmware.agents import LLMfx

agent = LLMfx()

# Check tool loading
try:
    agent.load_tool("sentiment")
    print("Tool loaded successfully")
except Exception as e:
    print(f"Tool loading failed: {e}")

# Check agent state
print(f"Loaded tools: {agent.loaded_tools}")
print(f"Work loaded: {len(agent.work_queue)}")

# Execute with error handling
try:
    result = agent.sentiment()
    print(f"Sentiment result: {result}")
except Exception as e:
    print(f"Sentiment analysis failed: {e}")

# Check activity summary
activity = agent.activity_summary()
print(f"Agent activity: {activity}")
```

Sources: [docs/components/agents.md:24-68](), [docs/components/agent_inference_server.md:16-126]()

## Development and Example Issues

### Running Examples and Tests

When examples fail, the issue often relates to source code vs. pip package versions:

```mermaid
graph TD
    ExampleFails["Example Not Working"]
    
    CheckVersion{"Using Latest<br/>pip Install?"}
    CheckSource{"Using Source<br/>Code?"}
    
    UpdatePip["Update pip package<br/>pip3 install --upgrade llmware"]
    MoveExample["Move example to<br/>repository root"]
    
    CheckDeps{"Dependencies<br/>Installed?"}
    InstallDeps["Install missing<br/>dependencies"]
    
    Success["Example Works"]
    
    ExampleFails --> CheckVersion
    CheckVersion -->|No| UpdatePip
    CheckVersion -->|Yes| CheckSource
    CheckSource -->|Yes| MoveExample
    CheckSource -->|No| CheckDeps
    
    UpdatePip --> CheckDeps
    MoveExample --> CheckDeps
    CheckDeps -->|No| InstallDeps
    CheckDeps -->|Yes| Success
    InstallDeps --> Success
```

**Example Troubleshooting Steps:**

1. **Version Mismatch**: Move example file to repository root directory
2. **Missing Dependencies**: Install extras with `pip3 install 'llmware[full]'`
3. **Model Access**: Ensure internet connectivity for model downloads
4. **Platform Issues**: Verify platform support for specific features

Sources: [docs/community/troubleshooting.md:90-97](), [wheel_archives/README.md:13-14]()

## Debugging Strategies

### Systematic Debugging Approach

```mermaid
flowchart TD
    StartDebug["Start Debugging"]
    
    EnableLogging["Enable Detailed Logging"]
    CheckConfig["Verify Configuration"]
    TestMinimal["Test Minimal Example"]
    
    IsolateComponent["Isolate Component"]
    CheckLogs["Check Log Output"]
    
    LibraryTest["Test Library Creation"]
    ModelTest["Test Model Loading"]
    DatabaseTest["Test Database Connection"]
    
    IdentifyRoot["Identify Root Cause"]
    ApplyFix["Apply Fix"]
    VerifyFix["Verify Fix"]
    
    StartDebug --> EnableLogging
    EnableLogging --> CheckConfig
    CheckConfig --> TestMinimal
    TestMinimal --> IsolateComponent
    
    IsolateComponent --> LibraryTest
    IsolateComponent --> ModelTest
    IsolateComponent --> DatabaseTest
    
    LibraryTest --> CheckLogs
    ModelTest --> CheckLogs
    DatabaseTest --> CheckLogs
    
    CheckLogs --> IdentifyRoot
    IdentifyRoot --> ApplyFix
    ApplyFix --> VerifyFix
```

**Debugging Configuration:**

```python
import logging

# Enable detailed logging
logging.basicConfig(level=logging.DEBUG)

# Test basic functionality
from llmware.library import Library
from llmware.models import ModelCatalog
from llmware.configs import LLMWareConfig

# Check system status
print(f"llmware version: {llmware.__version__}")
print(f"Active DB: {LLMWareConfig().get_active_db()}")
print(f"GPU available: {ModelCatalog().gpu_available}")

# Test minimal functionality
try:
    test_lib = Library().create_new_library("debug_test")
    print("Library creation: SUCCESS")
except Exception as e:
    print(f"Library creation: FAILED - {e}")
```

Sources: [docs/community/troubleshooting.md:1-167]()

## Getting Help

### Community Resources

When standard troubleshooting doesn't resolve issues:

| Resource | Use Case | How to Access |
|----------|----------|---------------|
| **GitHub Issues** | Bug reports, feature requests | Create issue with reproduction steps |
| **GitHub Discussions** | Questions, architecture discussions | Post in appropriate category |
| **Discord Community** | Real-time support, community help | Join technical support channel |
| **Documentation** | Reference material, examples | Browse wiki and example repository |

**When Creating Support Requests:**

1. **Include System Information**: OS, Python version, llmware version
2. **Provide Error Messages**: Full stack traces and log output
3. **Share Minimal Reproduction**: Smallest code example that demonstrates issue
4. **Describe Expected Behavior**: What should happen vs. what actually happens

Sources: [docs/community/need_help.md:1-72](), [docs/community/troubleshooting.md:108-131]()

---

