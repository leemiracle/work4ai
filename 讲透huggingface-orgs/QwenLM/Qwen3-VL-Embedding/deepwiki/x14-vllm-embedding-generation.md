<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page vLLM Embedding Generation · fetched 2026-11-18 -->

# vLLM Embedding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



This page documents how to use vLLM for high-throughput embedding generation with Qwen3-VL-Embedding models. vLLM provides accelerated inference through optimizations including CUDA graph capture, chunked prefill, Flash Attention integration, and efficient batching. This interface is recommended for production deployments requiring high throughput.

For basic embedding generation using the Transformers library, see [Embedding Generation](#4.1.1). For vLLM-accelerated reranking, see [vLLM Reranking](#4.2.2).

## vLLM Embedding Pipeline Overview

The vLLM embedding pipeline consists of three main stages: input conversion to conversation format, vLLM-specific input preparation, and batch embedding generation.

```mermaid
graph TB
    subgraph "Input Layer"
        RAW["Raw Input Dictionaries<br/>{text, image, video, instruction}"]
    end
    
    subgraph "Conversion Layer"
        CONV["format_input_to_conversation()<br/>Converts to message format"]
        PREP["prepare_vllm_inputs()<br/>Creates prompt and multi_modal_data"]
        TOKENIZER["llm.llm_engine.tokenizer<br/>apply_chat_template()"]
        IMG_PROC["Image Processing<br/>fetch_image() / Image.open()"]
    end
    
    subgraph "vLLM Engine"
        LLM["LLM Instance<br/>runner='pooling'<br/>dtype='bfloat16'"]
        EMBED["llm.embed(vllm_inputs)<br/>Batch Processing"]
        ENGINE["EngineCore<br/>CUDA Graph + Chunked Prefill"]
    end
    
    subgraph "Output Layer"
        OUTPUT["EmbeddingRequestOutput<br/>outputs.embedding"]
        VECTORS["Embedding Vectors<br/>np.array shape (N, 2048)"]
    end
    
    RAW --> CONV
    CONV --> TOKENIZER
    CONV --> IMG_PROC
    TOKENIZER --> PREP
    IMG_PROC --> PREP
    PREP --> |"Dict[prompt, multi_modal_data]"| EMBED
    EMBED --> ENGINE
    LLM --> ENGINE
    ENGINE --> OUTPUT
    OUTPUT --> VECTORS
```

**Sources:** [examples/embedding_vllm.ipynb:1-970]()

## Initialization and Configuration

### Creating the LLM Instance

Initialize the vLLM `LLM` class with `runner="pooling"` to enable embedding mode. The engine automatically resolves this to pooling configuration and sets up the model for embedding extraction.

```mermaid
graph LR
    subgraph "Initialization Parameters"
        MODEL["model<br/>Qwen/Qwen3-VL-Embedding-2B/8B"]
        RUNNER["runner='pooling'<br/>Enables embedding mode"]
        DTYPE["dtype='bfloat16'<br/>Mixed precision"]
        TRUST["trust_remote_code=True<br/>Required for custom model"]
    end
    
    subgraph "Engine Setup"
        RESOLVE["Model Resolution<br/>Qwen3VLForConditionalGeneration"]
        POOLER["PoolerConfig<br/>seq_pooling_type='LAST'"]
        CUDA["CUDA Graph Mode<br/>cudagraph_mode=PIECEWISE"]
        CACHE["KV Cache Allocation<br/>~610k tokens"]
    end
    
    subgraph "Capabilities"
        TASKS["Supported Tasks<br/>['embed', 'token_embed']"]
    end
    
    MODEL --> RESOLVE
    RUNNER --> POOLER
    DTYPE --> RESOLVE
    TRUST --> RESOLVE
    RESOLVE --> CUDA
    POOLER --> CACHE
    CUDA --> TASKS
```

The initialization process performs several steps:
1. Resolves model architecture to `Qwen3VLForConditionalGeneration` [examples/embedding_vllm.ipynb:176]()
2. Sets maximum model length to 262,144 tokens [examples/embedding_vllm.ipynb:183]()
3. Enables chunked prefill with `max_num_batched_tokens=16384` [examples/embedding_vllm.ipynb:197]()
4. Configures asynchronous scheduling for better throughput [examples/embedding_vllm.ipynb:204]()
5. Overrides CUDA graph mode to `PIECEWISE` for pooling models [examples/embedding_vllm.ipynb:218]()
6. Allocates KV cache based on available GPU memory [examples/embedding_vllm.ipynb:492]()

### Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model` | Required | Model name or path (e.g., "Qwen/Qwen3-VL-Embedding-2B") |
| `runner` | Required | Must be "pooling" for embedding generation |
| `dtype` | "auto" | Data type: "bfloat16", "float16", or "auto" |
| `trust_remote_code` | False | Set to True for Qwen3-VL models |
| `enable_prefix_caching` | True | Enables KV cache reuse for repeated prefixes |
| `enable_chunked_prefill` | True | Processes long sequences in chunks |
| `max_num_batched_tokens` | 16384 | Maximum tokens per batch for chunked prefill |

**Sources:** [examples/embedding_vllm.ipynb:769-774]()

## Input Preparation

### Input Dictionary Format

Raw inputs are provided as dictionaries with the following structure:

```python
{
    "text": str,           # Text content (optional)
    "image": str | Image, # Image URL, file path, or PIL.Image (optional)
    "video": str,         # Video URL or file path (optional)
    "instruction": str    # Task instruction (optional, defaults to "Represent the user's input.")
}
```

For complete input format specifications, see [Input Format Specifications](#4.4).

### Conversion Pipeline

The conversion from raw inputs to vLLM-compatible format involves two functions defined in the notebook:

```mermaid
graph TB
    subgraph "format_input_to_conversation()"
        DICT["Input Dictionary"]
        INST["Extract instruction<br/>default: 'Represent the user's input.'"]
        CONTENT["Build content list"]
        IMG_CONTENT["Add image content<br/>type: 'image'"]
        TXT_CONTENT["Add text content<br/>type: 'text'"]
        CONV["Build conversation<br/>[system, user] messages"]
    end
    
    subgraph "prepare_vllm_inputs()"
        CONV_OUT["Conversation format"]
        TEMPLATE["apply_chat_template()<br/>tokenize=False"]
        PROMPT["prompt_text<br/>Tokenizable string"]
        MODAL["Process multi_modal_data"]
        FETCH["fetch_image() for URLs"]
        OPEN["Image.open() for paths"]
        MODAL_DATA["multi_modal_data<br/>{image: PIL.Image}"]
        RESULT["Return dict<br/>{prompt, multi_modal_data}"]
    end
    
    DICT --> INST
    DICT --> CONTENT
    INST --> CONV
    CONTENT --> IMG_CONTENT
    CONTENT --> TXT_CONTENT
    IMG_CONTENT --> CONV
    TXT_CONTENT --> CONV
    CONV --> CONV_OUT
    
    CONV_OUT --> TEMPLATE
    CONV_OUT --> MODAL
    TEMPLATE --> PROMPT
    MODAL --> FETCH
    MODAL --> OPEN
    FETCH --> MODAL_DATA
    OPEN --> MODAL_DATA
    PROMPT --> RESULT
    MODAL_DATA --> RESULT
```

**Function: `format_input_to_conversation()`** [examples/embedding_vllm.ipynb:46-84]()

Converts a raw input dictionary to the conversation message format expected by the tokenizer. The function:
1. Extracts the `instruction` field or uses a default
2. Builds a content list with image and text entries
3. Creates a two-message conversation with system and user roles

**Function: `prepare_vllm_inputs()`** [examples/embedding_vllm.ipynb:86-122]()

Prepares the vLLM-specific input format by:
1. Calling `format_input_to_conversation()` to get the message format
2. Applying the chat template via `llm.llm_engine.tokenizer.apply_chat_template()` [examples/embedding_vllm.ipynb:92-96]()
3. Processing images: fetching from URLs or loading from local paths [examples/embedding_vllm.ipynb:99-116]()
4. Returning a dictionary with `prompt` (string) and `multi_modal_data` (dict or None)

### Image Handling

Images are processed differently based on their input format:

| Input Type | Processing | Result |
|------------|------------|--------|
| HTTP(S) URL | `fetch_image(url)` from `vllm.multimodal.utils` | PIL.Image |
| File path | `Image.open(abs_path)` | PIL.Image |
| PIL.Image object | Used directly | PIL.Image |

The resulting PIL.Image object is stored in the `multi_modal_data` dictionary under the key "image" [examples/embedding_vllm.ipynb:105-116]().

**Sources:** [examples/embedding_vllm.ipynb:38-122]()

## Generating Embeddings

### Batch Processing with `llm.embed()`

The primary method for generating embeddings is `llm.embed()`, which accepts a list of vLLM input dictionaries:

```mermaid
graph LR
    subgraph "Input Preparation"
        INPUTS["List of input dicts"]
        CONVERT["prepare_vllm_inputs()"]
        VLLM_INPUTS["List of vllm_inputs"]
    end
    
    subgraph "llm.embed() Processing"
        SUBMIT["Submit to EngineCore"]
        BATCH["Batch processing"]
        PREFILL["Chunked prefill"]
        GRAPH["CUDA graph execution"]
        POOL["LAST token pooling"]
    end
    
    subgraph "Output Extraction"
        OUTPUTS["List[EmbeddingRequestOutput]"]
        EXTRACT["output.outputs.embedding"]
        EMB_LIST["List of embedding arrays"]
        STACK["np.array(embeddings_list)"]
        MATRIX["Shape: (N, 2048)"]
    end
    
    INPUTS --> CONVERT
    CONVERT --> VLLM_INPUTS
    VLLM_INPUTS --> SUBMIT
    SUBMIT --> BATCH
    BATCH --> PREFILL
    PREFILL --> GRAPH
    GRAPH --> POOL
    POOL --> OUTPUTS
    OUTPUTS --> EXTRACT
    EXTRACT --> EMB_LIST
    EMB_LIST --> STACK
    STACK --> MATRIX
```

### Code Example

```python
# Convert inputs to vLLM format
vllm_inputs = [prepare_vllm_inputs(inp, llm) for inp in inputs]

# Generate embeddings
outputs = llm.embed(vllm_inputs)

# Extract embedding vectors
embeddings_list = []
for output in outputs:
    emb = output.outputs.embedding
    embeddings_list.append(emb)

# Convert to numpy array
embeddings = np.array(embeddings_list)
# Shape: (batch_size, 2048) for 2B model or (batch_size, 4096) for 8B model
```

The `llm.embed()` method [examples/embedding_vllm.ipynb:896]():
- Accepts a list of vLLM input dictionaries
- Processes inputs in batches using chunked prefill
- Returns a list of `EmbeddingRequestOutput` objects
- Each output contains an `outputs.embedding` attribute with the embedding vector

### Output Format

Each `EmbeddingRequestOutput` object contains:
- `outputs.embedding`: NumPy array representing the embedding vector
- Dimension: 2048 for the 2B model, 4096 for the 8B model

The embeddings can be used directly for similarity computation [examples/embedding_vllm.ipynb:941-945]():

```python
# Calculate similarity matrix
similarity_scores = embeddings @ embeddings.T
```

**Sources:** [examples/embedding_vllm.ipynb:813-906]()

## Performance Characteristics

### Initialization Overhead

The vLLM initialization process includes several time-consuming steps documented in the notebook output:

| Phase | Duration | Description |
|-------|----------|-------------|
| Model loading | ~2.5 seconds | Loading weights into GPU memory (4.4 GiB) [examples/embedding_vllm.ipynb:408]() |
| torch.compile | ~10.3 seconds | JIT compilation of model graphs [examples/embedding_vllm.ipynb:478]() |
| KV cache allocation | < 1 second | Allocating 65.22 GiB available memory [examples/embedding_vllm.ipynb:492]() |
| CUDA graph capture | ~3 seconds | Capturing 51 different batch sizes [examples/embedding_vllm.ipynb:720]() |
| Total init time | ~28 seconds | Complete engine initialization [examples/embedding_vllm.ipynb:734]() |

### Runtime Performance

Once initialized, vLLM provides high-throughput embedding generation:

```mermaid
graph TB
    subgraph "Performance Optimizations"
        CHUNKED["Chunked Prefill<br/>max_num_batched_tokens=16384"]
        GRAPH["CUDA Graph Capture<br/>51 batch size variants"]
        CACHE["Prefix Caching<br/>KV cache reuse"]
        ASYNC["Asynchronous Scheduling<br/>Better GPU utilization"]
        FLASH["Flash Attention<br/>MMEncoderAttention"]
    end
    
    subgraph "Throughput Characteristics"
        BATCH["Efficient Batching<br/>Multiple inputs per forward pass"]
        MEMORY["Memory Efficient<br/>KV cache: 610,560 tokens"]
        CONCURRENT["Max Concurrency<br/>2.33x for 262k token requests"]
    end
    
    CHUNKED --> BATCH
    GRAPH --> BATCH
    CACHE --> MEMORY
    ASYNC --> BATCH
    FLASH --> MEMORY
    BATCH --> CONCURRENT
    MEMORY --> CONCURRENT
```

### Key Performance Features

1. **Chunked Prefill** [examples/embedding_vllm.ipynb:197](): Processes long sequences in chunks of 16,384 tokens, preventing memory overflow
2. **CUDA Graph Capture** [examples/embedding_vllm.ipynb:563-700](): Pre-captures execution graphs for 51 different batch sizes (1-512) for zero-overhead execution
3. **Flash Attention** [examples/embedding_vllm.ipynb:307](): Uses `AttentionBackendEnum.FLASH_ATTN` for efficient attention computation
4. **Prefix Caching** [examples/embedding_vllm.ipynb:239](): Enabled by default to reuse KV cache for repeated prefixes
5. **Asynchronous Scheduling** [examples/embedding_vllm.ipynb:204](): Improves GPU utilization through overlapped computation

### Memory Utilization

The model consumes:
- **Model weights**: 4.4 GiB [examples/embedding_vllm.ipynb:408]()
- **KV cache**: ~65 GiB available, allocating for 610,560 tokens [examples/embedding_vllm.ipynb:492-506]()
- **CUDA graphs**: -0.76 GiB (graph capture reduces memory usage) [examples/embedding_vllm.ipynb:720]()

**Sources:** [examples/embedding_vllm.ipynb:146-735]()

## Complete Example

### Multi-Modal Embedding Generation

The following example demonstrates embedding generation for text, images, and multimodal inputs:

```mermaid
graph TB
    subgraph "Example Inputs"
        I1["Input 1: Text + Instruction"]
        I2["Input 2: Long text description"]
        I3["Input 3: Image URL only"]
        I4["Input 4: Text + Image"]
    end
    
    subgraph "Processing"
        INIT["Initialize LLM<br/>runner='pooling'"]
        CONVERT["Convert all inputs<br/>prepare_vllm_inputs()"]
        EMBED["llm.embed(vllm_inputs)"]
    end
    
    subgraph "Output Analysis"
        E1["Embedding 1<br/>2048-dim vector"]
        E2["Embedding 2<br/>2048-dim vector"]
        E3["Embedding 3<br/>2048-dim vector"]
        E4["Embedding 4<br/>2048-dim vector"]
        SIM["Similarity Matrix<br/>4x4 scores"]
    end
    
    I1 --> CONVERT
    I2 --> CONVERT
    I3 --> CONVERT
    I4 --> CONVERT
    INIT --> EMBED
    CONVERT --> EMBED
    EMBED --> E1
    EMBED --> E2
    EMBED --> E3
    EMBED --> E4
    E1 --> SIM
    E2 --> SIM
    E3 --> SIM
    E4 --> SIM
```

### Sample Code Flow

The notebook demonstrates a complete workflow [examples/embedding_vllm.ipynb:767-802]():

1. **Define inputs** with various modalities:
   - Text with custom instruction
   - Pure text description
   - Image from URL
   - Combined text and image

2. **Convert inputs** to vLLM format:
   ```python
   vllm_inputs = [prepare_vllm_inputs(inp, llm) for inp in inputs]
   ```

3. **Generate embeddings**:
   ```python
   outputs = llm.embed(vllm_inputs)
   ```

4. **Extract and analyze**:
   ```python
   embeddings_list = [output.outputs.embedding for output in outputs]
   embeddings = np.array(embeddings_list)  # Shape: (4, 2048)
   ```

5. **Compute similarities**:
   ```python
   similarity_scores = embeddings @ embeddings.T
   ```

### Similarity Results

The example produces a 4×4 similarity matrix [examples/embedding_vllm.ipynb:933-936]() showing semantic relationships between inputs:

- Diagonal values are ~1.0 (self-similarity)
- Text-text similarity: 0.78-0.79
- Text-image similarity: 0.72-0.76
- Text+image combined shows higher similarity to both modalities: 0.82-0.85

**Sources:** [examples/embedding_vllm.ipynb:1-970]()

## Related Examples

For a complete multimodal RAG pipeline using vLLM embeddings with retrieval and reranking, see the RAG notebook at [examples/Qwen3VL_Multimodal_RAG.ipynb:1-581](). This demonstrates:
- PDF document processing into images
- Embedding generation for documents and queries
- Top-k retrieval using cosine similarity
- Reranking with Qwen3-VL-Reranker
- Answer generation with Qwen3-VL model

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:1-581]()

---

