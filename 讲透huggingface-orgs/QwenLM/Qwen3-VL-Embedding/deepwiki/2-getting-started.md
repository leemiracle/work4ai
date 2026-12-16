<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · page 2 Getting Started · fetched 2026-11-18 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page guides you through the initial setup process for the Qwen3-VL-Embedding repository, from installing dependencies to running your first embedding or reranking task. By the end of this guide, you will have a working environment with model checkpoints downloaded and ready to use.

For detailed information about the model architectures and design principles, see [Model Architecture](#3). For comprehensive usage patterns and advanced configuration options, see [Usage Guide](#4).

---

## Setup Overview

The getting started process follows three main stages: environment setup, model acquisition, and verification through a minimal example. The diagram below shows the setup workflow with actual files and commands from the repository.

```mermaid
graph TD
    Start["Start: Fresh System"]
    Clone["Clone Repository<br/>git clone github.com/QwenLM/Qwen3-VL-Embedding"]
    Setup["Run Setup Script<br/>bash scripts/setup_environment.sh"]
    Activate["Activate Environment<br/>source .venv/bin/activate"]
    DownloadDeps["Install Download Tools<br/>huggingface-hub OR modelscope"]
    Download["Download Model Checkpoints<br/>huggingface-cli download OR<br/>modelscope download"]
    Verify["Verify Installation<br/>Import and run model"]
    
    Start --> Clone
    Clone --> Setup
    Setup --> Activate
    Activate --> DownloadDeps
    DownloadDeps --> Download
    Download --> Verify
    
    Setup -.->|"Creates .venv/<br/>Installs uv"| VenvDir[".venv/ directory"]
    Download -.->|"Saves to ./models/"| ModelsDir["models/ directory"]
```

**Setup Workflow with Repository Files**

Sources: [README.md:96-143]()

---

## Installation and Environment Setup

### Cloning the Repository

Clone the repository to your local machine:

```bash
git clone https://github.com/QwenLM/Qwen3-VL-Embedding.git
cd Qwen3-VL-Embedding
```

### Running the Setup Script

The repository includes an automated setup script that installs all required dependencies:

```bash
bash scripts/setup_environment.sh
```

The script performs the following operations:
- Installs `uv` package manager if not already present
- Creates a virtual environment in `.venv/`
- Installs all project dependencies specified in the project configuration

Sources: [README.md:96-112]()

### Activating the Environment

After the setup completes successfully, activate the virtual environment:

```bash
source .venv/bin/activate
```

The activated environment contains all necessary packages to run the embedding and reranking models, including PyTorch, transformers, and the custom model classes.

Sources: [README.md:113-116]()

---

## Downloading Models

Models are available from two sources: Hugging Face Hub and ModelScope. Both sources provide identical model checkpoints. The table below lists all available models with their download links.

### Available Models

| Model Name | Size | Type | Hugging Face | ModelScope |
|------------|------|------|--------------|------------|
| Qwen3-VL-Embedding-2B | 2B | Embedding | [Link](https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-2B) |
| Qwen3-VL-Embedding-8B | 8B | Embedding | [Link](https://huggingface.co/Qwen/Qwen3-VL-Embedding-8B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-8B) |
| Qwen3-VL-Reranker-2B | 2B | Reranker | [Link](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Reranker-2B) |
| Qwen3-VL-Reranker-8B | 8B | Reranker | [Link](https://huggingface.co/Qwen/Qwen3-VL-Reranker-8B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Reranker-8B) |

Sources: [README.md:118-127]()

### Download from Hugging Face

Install the Hugging Face Hub client:

```bash
uv pip install huggingface-hub
```

Download a model (example using the 2B embedding model):

```bash
huggingface-cli download Qwen/Qwen3-VL-Embedding-2B --local-dir ./models/Qwen3-VL-Embedding-2B
```

The model files will be saved to `./models/Qwen3-VL-Embedding-2B/` directory, including:
- Model weights (`model.safetensors` or sharded files)
- Configuration files (`config.json`)
- Tokenizer files (`tokenizer.json`, `tokenizer_config.json`)
- Processor configuration (`preprocessor_config.json`)

Sources: [README.md:129-136]()

### Download from ModelScope

Install the ModelScope client:

```bash
uv pip install modelscope
```

Download a model (example using the 2B embedding model):

```bash
modelscope download --model qwen/Qwen3-VL-Embedding-2B --local_dir ./models/Qwen3-VL-Embedding-2B
```

The directory structure and contents are identical to the Hugging Face download.

Sources: [README.md:138-143]()

---

## Quick Start Example

This section provides minimal working examples for both the embedding and reranking models using the Transformers interface. The examples demonstrate the core functionality with simple inputs.

### Model Class Loading and Execution Flow

```mermaid
graph LR
    subgraph "Embedding Workflow"
        EmbedImport["Import<br/>from src.models.qwen3_vl_embedding<br/>import Qwen3VLEmbedder"]
        EmbedInit["Initialize<br/>Qwen3VLEmbedder()"]
        EmbedInput["Prepare inputs list<br/>Dict with text/image/video keys"]
        EmbedProcess["Call model.process(inputs)"]
        EmbedOutput["Returns: torch.Tensor<br/>Shape: [N, embedding_dim]"]
        
        EmbedImport --> EmbedInit
        EmbedInit --> EmbedInput
        EmbedInput --> EmbedProcess
        EmbedProcess --> EmbedOutput
    end
    
    subgraph "Reranking Workflow"
        RerankImport["Import<br/>from src.models.qwen3_vl_reranker<br/>import Qwen3VLReranker"]
        RerankInit["Initialize<br/>Qwen3VLReranker()"]
        RerankInput["Prepare input dict<br/>query, documents, instruction"]
        RerankProcess["Call model.process(inputs)"]
        RerankOutput["Returns: List[float]<br/>Relevance scores"]
        
        RerankImport --> RerankInit
        RerankInit --> RerankInput
        RerankInput --> RerankProcess
        RerankProcess --> RerankOutput
    end
```

**Model Initialization and Processing Pipeline with Actual Classes and Methods**

Sources: [README.md:149-299]()

### Embedding Model Example

The embedding model uses the `Qwen3VLEmbedder` class from `src.models.qwen3_vl_embedding` module. The `.process()` method accepts a list of multimodal input dictionaries and returns embedding vectors.

**Initialization:**

```python
import torch
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    # Optional: enable flash_attention_2 for acceleration
    # torch_dtype=torch.bfloat16, 
    # attn_implementation="flash_attention_2"
)
```

**Processing Multimodal Inputs:**

```python
inputs = [{
    "text": "A woman playing with her dog on a beach at sunset.",
    "instruction": "Retrieve images or text relevant to the user's query.",
}, {
    "text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust."
}, {
    "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"
}, {
    "text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust.", 
    "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"
}]

embeddings = model.process(inputs)
print(embeddings @ embeddings.T)
```

The `inputs` list contains four examples:
1. Text query with instruction (queries typically include instructions)
2. Text-only document
3. Image-only document
4. Mixed-modal document (text + image)

The output is a tensor with shape `[4, 2048]` for the 2B model or `[4, 4096]` for the 8B model. The matrix multiplication `embeddings @ embeddings.T` computes pairwise cosine similarities between all inputs.

Sources: [README.md:149-178]()

### Reranking Model Example

The reranking model uses the `Qwen3VLReranker` class from `src.models.qwen3_vl_reranker` module. The `.process()` method accepts a dictionary containing a query and a list of documents, returning relevance scores.

**Initialization:**

```python
import torch
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    # Optional: enable flash_attention_2 for acceleration
    # torch_dtype=torch.bfloat16, 
    # attn_implementation="flash_attention_2"
)
```

**Processing Query-Document Pairs:**

```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "A woman playing with her dog on a beach at sunset."},
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust."},
        {"image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"},
        {"text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust.", 
         "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"}
    ],
    "fps": 1.0, 
    "max_frames": 64
}

scores = model.process(inputs)
print(scores)
```

The `inputs` dictionary structure:
- `query`: A multimodal object (the reference input to score against)
- `documents`: A list of multimodal objects to be scored
- `instruction`: Task description (optional but recommended)
- `fps`, `max_frames`: Video sampling parameters (only effective for video inputs)

The output is a list of float scores, one per document, representing the relevance of each document to the query. Higher scores indicate greater relevance.

Sources: [README.md:226-256]()

### Multimodal Input Format

Both models accept multimodal objects as input, which are dictionaries that can contain the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `text` | `str` | Text input as a string |
| `image` | `str` or `PIL.Image.Image` | Image input as local path, URL, or PIL image object |
| `video` | `str` or `List` | Video input as local path, URL, or sequence of frames |
| `instruction` | `str` | Task description (embedding model only, at input level) |
| `fps` | `float` | Frame sampling rate for video files (default: 1.0) |
| `max_frames` | `int` | Maximum number of frames to sample from video (default: 64) |

**Key Differences Between Models:**

- **Embedding Model**: Accepts a `list` of multimodal objects. Each object can optionally include an `instruction` field.
- **Reranking Model**: Accepts a `dict` with `query`, `documents` (list), and optional `instruction` at the top level.

Sources: [README.md:301-336]()

---

## Verification

To verify your installation is working correctly:

1. **Check imports:**
   ```python
   from src.models.qwen3_vl_embedding import Qwen3VLEmbedder
   from src.models.qwen3_vl_reranker import Qwen3VLReranker
   print("Imports successful")
   ```

2. **Load a model:**
   ```python
   model = Qwen3VLEmbedder(model_name_or_path="./models/Qwen3-VL-Embedding-2B")
   print("Model loaded successfully")
   ```

3. **Run a simple inference:**
   ```python
   embeddings = model.process([{"text": "Hello world"}])
   print(f"Embedding shape: {embeddings.shape}")
   # Expected output: torch.Size([1, 2048])
   ```

If all three steps complete without errors, your installation is ready for use.

---

## Next Steps

After completing this getting started guide, you can:

- Explore detailed model architecture information in [Model Architecture](#3)
- Learn about advanced configuration options in [Usage Guide](#4)
- Review comprehensive examples in [Examples and Recipes](#6)
- Understand evaluation procedures in [Evaluation and Benchmarks](#5)

For production deployments using vLLM for high-throughput serving, see [vLLM Interface](#4.2).

Sources: [README.md:145-299]()

---

