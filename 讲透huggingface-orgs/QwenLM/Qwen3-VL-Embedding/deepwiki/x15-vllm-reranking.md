<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page vLLM Reranking · fetched 2026-11-18 -->

# vLLM Reranking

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



This page documents how to use vLLM's high-throughput inference engine for reranking with the Qwen3-VL-Reranker model. Reranking refines initial retrieval results by computing precise relevance scores for query-document pairs using cross-attention. For embedding generation with vLLM, see [4.2.1](#4.2.1). For the standard Transformers interface for reranking, see [4.1.2](#4.1.2).

vLLM provides optimized batch processing and memory management for production deployments where throughput is critical. The reranker uses a single-tower architecture that processes query-document pairs jointly, producing yes/no probability scores indicating relevance.

## Model Initialization

The vLLM reranker requires special configuration through the `hf_overrides` parameter to properly load the sequence classification architecture:

```python
from vllm import LLM

llm = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    dtype="bfloat16",
    trust_remote_code=True,
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True,
    },
)
```

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `runner` | `"pooling"` | Enables embedding/classification mode instead of generation |
| `dtype` | `"bfloat16"` | Uses mixed precision for memory efficiency |
| `hf_overrides.architectures` | `["Qwen3VLForSequenceClassification"]` | Specifies sequence classification architecture |
| `hf_overrides.classifier_from_token` | `["no", "yes"]` | Token IDs for binary classification |
| `hf_overrides.is_original_qwen3_reranker` | `True` | Enables reranker-specific behavior |

The `hf_overrides` dictionary is critical—it instructs vLLM to load the model with the correct architecture and classification head. Without these overrides, the model would default to the embedding architecture.

**Initialization Flow:**

```mermaid
graph TD
    LLM_INIT["LLM(model, runner='pooling')"]
    HF_OVER["hf_overrides configuration"]
    ARCH_RES["Architecture Resolution<br/>Qwen3VLForSequenceClassification"]
    MODEL_LOAD["Model Loading<br/>Load weights + classifier head"]
    CACHE_INIT["KV Cache Initialization"]
    GRAPH_CAP["CUDA Graph Capture<br/>PIECEWISE mode"]
    READY["Model Ready<br/>Supported tasks: classify, score"]
    
    LLM_INIT --> HF_OVER
    HF_OVER --> ARCH_RES
    ARCH_RES --> MODEL_LOAD
    MODEL_LOAD --> CACHE_INIT
    CACHE_INIT --> GRAPH_CAP
    GRAPH_CAP --> READY
```

Sources: [examples/reranker_vllm.ipynb:148-183]()

## Input Formatting

The reranker processes query-document pairs formatted using a Jinja2 template. Each pair combines both query and document content, including multimodal data.

### Template Structure

The reranking template defines the prompt structure:

```jinja
<|im_start|>system
Judge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>
<|im_start|>user
<Instruct>: {{ instruction }}<Query>:{{ query_content }}
<Document>:{{ doc_content }}<|im_end|>
<|im_start|>assistant
{{ "" }}
```

The template places the instruction, query, and document in a structured format that guides the model to produce binary relevance judgments.

### Input Preparation Pipeline

```mermaid
graph LR
    QUERY_DICT["query_dict<br/>{text, image}"]
    DOC_DICT["doc_dict<br/>{text, image}"]
    PARSE["parse_input_dict()<br/>Extract content + multimodal data"]
    TEMPLATE["Jinja2 Template<br/>reranker_template.jinja"]
    FORMAT["format_vllm_input()<br/>Combine query + doc"]
    PROMPT["Final Prompt<br/>with multi_modal_data"]
    
    QUERY_DICT --> PARSE
    DOC_DICT --> PARSE
    PARSE --> FORMAT
    TEMPLATE --> FORMAT
    FORMAT --> PROMPT
```

### Multimodal Content Parsing

The `parse_input_dict` function handles both text and image inputs:

```python
def parse_input_dict(input_dict: Dict[str, Any]):
    image = input_dict.get('image')
    text = input_dict.get('text')
    
    mm_data = {'image': []}
    content = ''
    
    if image:
        content += '<|vision_start|><|image_pad|><|vision_end|>'
        # Handle URL or local file path
        if isinstance(image, str):
            if image.startswith(('http://', 'https://')):
                image_obj = fetch_image(image)
                mm_data['image'].append(image_obj)
            else:
                abs_image_path = os.path.abspath(image)
                image_obj = Image.open(abs_image_path)
                mm_data['image'].append(image_obj)
        else:
            mm_data['image'].append(image)
    
    if text:
        content += text
    
    return content, mm_data
```

This function:
1. Prepends vision tokens (`<|vision_start|><|image_pad|><|vision_end|>`) for images
2. Fetches images from URLs or loads from local paths
3. Combines text and image content into a single string
4. Returns multimodal data separately for vLLM processing

**Input Dictionary Format:**

```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {
        "text": "A woman playing with her dog on a beach at sunset."
    },
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://example.com/image.jpeg"},
        {"text": "...", "image": "https://example.com/image.jpeg"}
    ]
}
```

Sources: [examples/reranker_vllm.ipynb:46-106]()

## Scoring with llm.classify()

The `llm.classify()` method computes relevance scores by extracting the probability of the "yes" token:

```mermaid
graph TB
    INPUT["inputs = {query, documents}"]
    GET_SCORES["get_rank_scores(llm, inputs)"]
    TEMPLATE_RENDER["Template Rendering<br/>Apply instruction"]
    LOOP["For each document"]
    FORMAT_PAIR["format_vllm_input()<br/>query + document"]
    PROMPTS["List of prompts"]
    CLASSIFY["llm.classify(prompts)"]
    EXTRACT["Extract probs[0]<br/>yes token probability"]
    SCORES["List of relevance scores"]
    
    INPUT --> GET_SCORES
    GET_SCORES --> TEMPLATE_RENDER
    TEMPLATE_RENDER --> LOOP
    LOOP --> FORMAT_PAIR
    FORMAT_PAIR --> PROMPTS
    PROMPTS --> CLASSIFY
    CLASSIFY --> EXTRACT
    EXTRACT --> SCORES
```

### Complete Scoring Function

The `get_rank_scores` function orchestrates the entire reranking process:

```python
def get_rank_scores(
    llm,
    inputs: Dict[str, Any],
    default_instruction: str = "Given a search query, retrieve relevant candidates that answer the query.",
    template_path: str = "reranker_template.jinja"
):
    query_dict = inputs['query']
    doc_dicts = inputs['documents']
    instruction = inputs.get('instruction') or default_instruction
    
    # Load and render template with instruction
    chat_template = Template(Path(template_path).read_text())
    chat_template = chat_template.render(instruction=instruction)
    
    # Create prompts for each query-document pair
    prompts = []
    for doc_dict in doc_dicts:
        prompt = format_vllm_input(query_dict, doc_dict, chat_template)
        prompts.append(prompt)
    
    # Classify all prompts in batch
    outputs = llm.classify(prompts=prompts)
    
    # Extract yes token probability as relevance score
    scores = [output.outputs.probs[0] for output in outputs]
    return scores
```

**Key Steps:**

1. **Template Rendering:** The instruction is injected into the template once
2. **Prompt Generation:** Each document is paired with the query using `format_vllm_input()`
3. **Batch Classification:** All prompts are classified in a single `llm.classify()` call
4. **Score Extraction:** The probability of `probs[0]` (yes token) serves as the relevance score

### Output Format

The `llm.classify()` method returns `ClassificationOutput` objects with the following structure:

```python
outputs = llm.classify(prompts)
# outputs[i].outputs.probs[0] = probability of "yes" token (relevance score)
# outputs[i].outputs.probs[1] = probability of "no" token

scores = [output.outputs.probs[0] for output in outputs]
# Example: [0.8600, 0.7232, 0.8189]
```

Higher scores indicate greater relevance. Typical usage involves sorting documents by these scores and selecting the top-k results.

**Example Output:**

```
Relevance Scores:
Document 1: 0.8600  # Text-only document
Document 2: 0.7232  # Image-only document
Document 3: 0.8189  # Text + image document
```

Sources: [examples/reranker_vllm.ipynb:108-138](), [examples/reranker_vllm.ipynb:844-943]()

## Multimodal Support

The reranker handles queries and documents with mixed modalities:

| Query Type | Document Type | Supported | Example Use Case |
|------------|---------------|-----------|------------------|
| Text | Text | ✓ | Traditional text retrieval |
| Text | Image | ✓ | Text-to-image search |
| Image | Text | ✓ | Image-to-text search |
| Image | Image | ✓ | Visual similarity |
| Text + Image | Text + Image | ✓ | Rich multimodal reranking |

### Multimodal Data Handling

```mermaid
graph TB
    QUERY["Query Content"]
    DOC["Document Content"]
    Q_PARSE["parse_input_dict(query)"]
    D_PARSE["parse_input_dict(doc)"]
    Q_MM["query_mm_data<br/>{image: [...]}"]
    D_MM["doc_mm_data<br/>{image: [...]}"]
    COMBINE["Combine MM Data<br/>mm_data.image.extend()"]
    MERGED["merged_mm_data<br/>{image: [q_img, d_img]}"]
    VLLM["vLLM Multimodal Processing"]
    
    QUERY --> Q_PARSE
    DOC --> D_PARSE
    Q_PARSE --> Q_MM
    D_PARSE --> D_MM
    Q_MM --> COMBINE
    D_MM --> COMBINE
    COMBINE --> MERGED
    MERGED --> VLLM
```

When both query and document contain images, the multimodal data is concatenated:

```python
def format_vllm_input(query_dict, doc_dict, chat_template):
    query_content, query_mm_data = parse_input_dict(query_dict)
    doc_content, doc_mm_data = parse_input_dict(doc_dict)
    
    # Merge multimodal data
    mm_data = {'image': []}
    mm_data['image'].extend(query_mm_data['image'])
    mm_data['image'].extend(doc_mm_data['image'])
    
    prompt = Template(chat_template).render(
        query_content=query_content,
        doc_content=doc_content,
    )
    
    return {
        'prompt': prompt,
        'multi_modal_data': mm_data
    }
```

The vision encoder processes all images in the order they appear in the prompt (query images first, then document images).

Sources: [examples/reranker_vllm.ipynb:46-106](), [examples/reranker_template.jinja:1-7]()

## Distributed Evaluation

For large-scale evaluation on MMEB-V2 benchmarks, the `eval_reranker.sh` script supports distributed multi-node execution:

### Distributed Architecture

```mermaid
graph TB
    subgraph "Master Node (rank=0)"
        MASTER["eval_reranker.sh<br/>RANK=0"]
        TORCHRUN_M["torchrun<br/>--nproc_per_node=8"]
        EVAL_M["eval_reranker.py<br/>8 GPU processes"]
        GATHER["gather_results.py<br/>Aggregate metrics"]
    end
    
    subgraph "Worker Node (rank=1)"
        WORKER["eval_reranker.sh<br/>RANK=1"]
        TORCHRUN_W["torchrun<br/>--nproc_per_node=8"]
        EVAL_W["eval_reranker.py<br/>8 GPU processes"]
    end
    
    COORD["Coordination<br/>MASTER_ADDR:MASTER_PORT"]
    EMBED["Embedding Outputs<br/>encode_output_path"]
    RESULTS["Reranking Results<br/>rerank_output_path"]
    
    MASTER --> TORCHRUN_M
    TORCHRUN_M --> EVAL_M
    WORKER --> TORCHRUN_W
    TORCHRUN_W --> EVAL_W
    
    COORD -.->|sync| EVAL_M
    COORD -.->|sync| EVAL_W
    
    EMBED --> EVAL_M
    EMBED --> EVAL_W
    
    EVAL_M --> RESULTS
    EVAL_W --> RESULTS
    RESULTS --> GATHER
```

### Multi-Node Configuration

The script uses environment variables for distributed coordination:

| Variable | Default | Description |
|----------|---------|-------------|
| `MASTER_ADDR` | `localhost` | IP address of master node |
| `MASTER_PORT` | `2277` | Port for inter-node communication |
| `RANK` | `0` | Rank of current node (0 = master) |
| `WORLD_SIZE` | `1` | Total number of nodes |
| `CUDA_VISIBLE_DEVICES` | Auto-detect | GPUs to use on this node |

**Usage Example:**

```bash
# On master node (192.168.1.100)
MASTER_ADDR=192.168.1.100 MASTER_PORT=2277 RANK=0 WORLD_SIZE=2 \
  ./scripts/evaluation/mmeb_v2/eval_reranker.sh \
  Qwen/Qwen3-VL-Reranker-2B \
  results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B

# On worker node
MASTER_ADDR=192.168.1.100 MASTER_PORT=2277 RANK=1 WORLD_SIZE=2 \
  ./scripts/evaluation/mmeb_v2/eval_reranker.sh \
  Qwen/Qwen3-VL-Reranker-2B \
  results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

### Execution Flow

```mermaid
graph TB
    START["Start Script"]
    ENV["Load Environment Variables<br/>MASTER_ADDR, RANK, WORLD_SIZE"]
    GPU["Detect GPU Count<br/>CUDA_VISIBLE_DEVICES"]
    LOOP["For each modality<br/>(image, video, visdoc)"]
    MKDIR["Create output dir<br/>(master only)"]
    SYNC["Wait for master<br/>sleep 2"]
    TORCHRUN["Launch torchrun<br/>--nnodes=$WORLD_SIZE<br/>--node_rank=$RANK"]
    EVAL["Execute eval_reranker.py<br/>--encode_output_path<br/>--rerank_output_path"]
    CHECK["Check exit status"]
    NEXT["Next modality"]
    GATHER["Gather results<br/>(master only)"]
    END["Complete"]
    
    START --> ENV
    ENV --> GPU
    GPU --> LOOP
    LOOP --> MKDIR
    MKDIR --> SYNC
    SYNC --> TORCHRUN
    TORCHRUN --> EVAL
    EVAL --> CHECK
    CHECK -->|success| NEXT
    CHECK -->|failure| END
    NEXT --> LOOP
    LOOP -->|done| GATHER
    GATHER --> END
```

### Key Script Parameters

The `eval_reranker.sh` script configures the following parameters:

```bash
TOPK=100                           # Rerank top-100 candidates
BATCH_SIZE=16                      # Documents per batch
MODALITIES=("image" "video" "visdoc")  # Modalities to evaluate
DATA_BASEDIR=data/evaluation/mmeb_v2   # Dataset location
```

The script reads pre-computed embeddings from `encode_output_path` and generates reranked results in `rerank_output_path`. This two-stage design allows:
1. Computing embeddings once (fast, dual-tower)
2. Reranking multiple times with different models (slower, single-tower)

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]()

## Performance Considerations

### Batch Processing

vLLM automatically batches query-document pairs for efficient GPU utilization:

```python
# Process 10 documents at once
prompts = [format_vllm_input(query, doc, template) for doc in documents]
outputs = llm.classify(prompts)  # Single batched call
```

Larger batches improve throughput but increase memory usage. The evaluation script uses `BATCH_SIZE=16` by default.

### Memory Management

The vLLM reranker uses:
- **PIECEWISE CUDA Graph Mode:** Optimizes for variable-length inputs common in reranking
- **PagedAttention:** Efficiently manages KV cache for long documents
- **Chunked Prefill:** Handles long contexts up to 262,144 tokens

These optimizations enable processing multiple long query-document pairs simultaneously without OOM errors.

### Throughput vs. Latency

The vLLM interface prioritizes throughput over latency:
- **Best for:** Reranking 100+ documents, offline evaluation, batch processing
- **Alternatives:** For low-latency single-query reranking, use the Transformers interface ([4.1.2](#4.1.2))

Sources: [examples/reranker_vllm.ipynb:148-783](), [scripts/evaluation/mmeb_v2/eval_reranker.sh:69-132]()

---

