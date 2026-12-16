<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · page 7 Troubleshooting & FAQ · fetched 2026-11-19 -->

# Troubleshooting & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)

</details>



This page addresses common issues, error messages, and frequently asked questions encountered when installing, deploying, and using ChatGLM2-6B. It provides diagnostic procedures and solutions organized by problem domain.

For general usage instructions, see [Getting Started](#2). For deployment configuration details, see [Deployment Options](#3). For fine-tuning issues, see [Fine-Tuning](#4).

---

## Installation & Dependency Issues

### Dependency Version Conflicts

**Problem**: Import errors or runtime failures due to incompatible library versions.

**Solution**: Ensure correct versions are installed as specified in [requirements.txt:1-11]():

```
protobuf>=3.19.5,<3.20.1
transformers>=4.30.2
cpm_kernels>=1.0.11
torch>=2.0
gradio>=3.38
mdtex2html>=1.2.0
sentencepiece>=0.1.99
accelerate>=0.20.3
sse-starlette>=1.6.1
streamlit>=1.24.0
```

**Critical Requirements**:
- `transformers` should be `>=4.30.2` for model compatibility
- `torch` should be `>=2.0` to leverage `torch.nn.functional.scaled_dot_product_attention` for efficient inference [README.md:141]()
- Lower PyTorch versions fallback to naive Attention implementation with higher memory usage

**Verification**:
```python
import torch
import transformers
print(f"PyTorch version: {torch.__version__}")  # Should be 2.0+
print(f"Transformers version: {transformers.__version__}")  # Should be 4.30.2+
```

**Sources**: [README.md:182-186](), [requirements.txt:1-11]()

---

### Git LFS Missing During Model Download

**Problem**: Model download incomplete or checkpoint files corrupted when cloning from Hugging Face Hub.

**Solution**: Install Git LFS before cloning:

```bash
# Install Git LFS (varies by OS)
# Ubuntu/Debian:
sudo apt-get install git-lfs

# macOS:
brew install git-lfs

# Initialize
git lfs install

# Then clone
git clone https://huggingface.co/THUDM/chatglm2-6b
```

**Alternative**: Skip LFS files and download manually:
```bash
GIT_LFS_SKIP_SMUDGE=1 git clone https://huggingface.co/THUDM/chatglm2-6b
```
Then download checkpoint files from [Tsinghua Cloud](https://cloud.tsinghua.edu.cn/d/674208019e314311ab5c/) [README.md:222-226]()

**Sources**: [README.md:217-226]()

---

## Model Loading Issues

### Out of Memory (OOM) During Model Loading

**Problem**: CUDA out of memory or system memory exhausted when loading model.

**Diagnostic Diagram**: Memory Requirements by Precision

```mermaid
graph TB
    subgraph "Precision Variants"
        FP16["FP16/BF16<br/>model.half()"]
        INT8["INT8<br/>model.quantize(8)"]
        INT4["INT4<br/>model.quantize(4)"]
    end
    
    subgraph "GPU VRAM Requirements"
        FP16 -->|"Encoding: 13.1GB<br/>Generation: 12.8GB"| GPU_FP16["High-end GPU<br/>RTX 3090, A100"]
        INT8 -->|"Encoding: 8.2GB<br/>Generation: 8.1GB"| GPU_INT8["Mid-range GPU<br/>RTX 3060 Ti"]
        INT4 -->|"Encoding: 5.5GB<br/>Generation: 5.1GB"| GPU_INT4["Consumer GPU<br/>RTX 3050"]
    end
    
    subgraph "CPU RAM Requirements"
        FP16_CPU["FP16 CPU<br/>model.float()"] -->|"32GB RAM"| CPU_Full["CPU Deployment"]
        INT4_CPU["INT4 CPU<br/>model.quantize(4).float()"] -->|"16GB RAM"| CPU_Quant["CPU Quantized"]
    end
    
    subgraph "Loading Methods"
        GPU_FP16 --> LoadFP16["AutoModel.from_pretrained()<br/>.cuda()"]
        GPU_INT4 --> LoadINT4["AutoModel.from_pretrained()<br/>'chatglm2-6b-int4'<br/>.cuda()"]
        CPU_Full --> LoadCPU["AutoModel.from_pretrained()<br/>.float()"]
    end
```

**Solutions by Available Hardware**:

| Available VRAM/RAM | Recommended Configuration | Code Pattern |
|-------------------|---------------------------|--------------|
| 13GB+ GPU VRAM | FP16/BF16 | `AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).cuda()` |
| 8-13GB GPU VRAM | INT8 quantization | `model = AutoModel.from_pretrained(...).cuda().quantize(8)` |
| 6-8GB GPU VRAM | INT4 quantization | `AutoModel.from_pretrained("THUDM/chatglm2-6b-int4", trust_remote_code=True).cuda()` |
| 32GB+ System RAM (no GPU) | FP16 CPU | `AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).float()` |
| 16-32GB System RAM (no GPU) | INT4 CPU | `AutoModel.from_pretrained("THUDM/chatglm2-6b-int4", trust_remote_code=True).float()` |
| Multi-GPU | Model splitting | Use `load_model_on_gpus()` from [utils.py:10-55]() |

**Multi-GPU Splitting** (when single GPU insufficient):
```python
from utils import load_model_on_gpus

# Split across 2 GPUs
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)

# Custom device map
device_map = {
    'transformer.embedding': 0,
    'transformer.encoder.layers[:12]': 0,
    'transformer.encoder.layers[12:]': 1,
    'transformer.output_layer': 1,
}
model = load_model_on_gpus("THUDM/chatglm2-6b", device_map=device_map)
```

**Sources**: [README.md:135-149](), [README.md:305-348](), [utils.py:10-55]()

---

### Model Revision Compatibility Issues

**Problem**: Code breaks after model implementation updates on Hugging Face Hub.

**Solution**: Pin to specific revision:
```python
from transformers import AutoTokenizer, AutoModel

# Pin to v1.0 release
tokenizer = AutoTokenizer.from_pretrained(
    "THUDM/chatglm2-6b", 
    trust_remote_code=True,
    revision="v1.0"
)
model = AutoModel.from_pretrained(
    "THUDM/chatglm2-6b",
    trust_remote_code=True,
    revision="v1.0"
).cuda()
```

Available revisions listed in [Hugging Face Change Log](https://huggingface.co/THUDM/chatglm2-6b#change-log).

**Sources**: [README.md:229-231]()

---

## Platform-Specific Issues

### macOS: OpenMP Compilation Error

**Problem**: `clang: error: unsupported option '-fopenmp'` when loading quantized models on Mac.

**Root Cause**: macOS lacks OpenMP libraries by default. The INT4/INT8 quantization kernels require OpenMP for CPU parallelization.

**Solution Procedure**:

```mermaid
flowchart TD
    Error["Error: clang unsupported option<br/>-fopenmp"] --> CheckGCC["Check gcc/clang version:<br/>gcc --version"]
    CheckGCC --> DetermineVersion["Determine version number<br/>(e.g., 14.x)"]
    DetermineVersion --> DownloadOMP["Download matching OpenMP:<br/>curl -O https://mac.r-project.org/<br/>openmp/openmp-VERSION.tar.gz"]
    DownloadOMP --> Extract["Extract to system:<br/>sudo tar fvxz openmp-*.tar.gz -C /"]
    Extract --> VerifyFiles["Verify files installed:<br/>/usr/local/lib/libomp.dylib<br/>/usr/local/include/omp.h"]
    VerifyFiles --> ClearCache["Clear HF cache:<br/>rm -rf ~/.cache/huggingface/<br/>modules/transformers_modules"]
    ClearCache --> Retry["Retry model loading"]
```

**Detailed Steps**:

1. **Determine GCC/Clang version**:
   ```bash
   gcc --version  # or clang --version
   ```
   Note the major version (e.g., 14.x).

2. **Download matching OpenMP** from [R-Project OpenMP](https://mac.r-project.org/openmp/):
   ```bash
   # For gcc 14.x:
   curl -O https://mac.r-project.org/openmp/openmp-14.0.6-darwin20-Release.tar.gz
   sudo tar fvxz openmp-14.0.6-darwin20-Release.tar.gz -C /
   ```

3. **Verify installation**:
   ```bash
   ls -l /usr/local/lib/libomp.dylib
   ls -l /usr/local/include/omp.h
   ls -l /usr/local/include/ompt.h
   ls -l /usr/local/include/omp-tools.h
   ```

4. **Clear Hugging Face cache** (critical if previous load attempts failed):
   ```bash
   rm -rf ${HOME}/.cache/huggingface/modules/transformers_modules/chatglm2-6b-int4
   # Or for base model:
   rm -rf ${HOME}/.cache/huggingface/modules/transformers_modules/chatglm2-6b
   ```

5. **Reload model**:
   ```python
   from transformers import AutoModel
   model = AutoModel.from_pretrained(
       "THUDM/chatglm2-6b-int4",
       trust_remote_code=True
   ).float()  # Use .float() for CPU on Mac
   ```

**Alternative**: Use [chatglm.cpp](https://github.com/li-plus/chatglm.cpp) for optimized Mac CPU inference without OpenMP issues.

**Sources**: [FAQ.md:1-16](), [README.md:325-340]()

---

### macOS: MPS Backend Setup

**Problem**: Unable to use GPU acceleration on Apple Silicon or AMD GPUs on Mac.

**Solution**: Install PyTorch-Nightly with MPS support:

```bash
# Uninstall stable PyTorch
pip uninstall torch

# Install PyTorch-Nightly (required for MPS)
pip install --pre torch --index-url https://download.pytorch.org/whl/nightly/cpu
```

**Verify MPS availability**:
```python
import torch
print(f"MPS available: {torch.backends.mps.is_available()}")
print(f"MPS built: {torch.backends.mps.is_built()}")
```

**Load model to MPS**:
```python
from transformers import AutoTokenizer, AutoModel

# Must load from local path on macOS
tokenizer = AutoTokenizer.from_pretrained(
    "/path/to/local/chatglm2-6b",
    trust_remote_code=True
)
model = AutoModel.from_pretrained(
    "/path/to/local/chatglm2-6b",
    trust_remote_code=True
).to('mps')
```

**Memory Requirements**: 13GB for FP16 model. On MacBook Pro with 16GB RAM, insufficient free memory triggers virtual memory swapping, severely degrading performance. Use INT4 quantization on CPU instead for low-memory Macs.

**Note**: MPS backend only supports FP16. INT4 quantization kernels use CUDA and cannot run on MPS. For quantized models on Mac, use CPU with OpenMP (see previous section).

**Sources**: [README.md:327-340]()

---

### Windows: OpenMP Configuration

**Problem**: INT4/INT8 quantization fails on Windows CPU deployment.

**Solution**: Install TDM-GCC with OpenMP:

1. Download [TDM-GCC](https://jmeubank.github.io/tdm-gcc/)
2. During installation, ensure `openmp` option is checked
3. Tested with TDM-GCC 10.3.0

**Verification**:
```bash
gcc --version  # Should show TDM-GCC
```

**Sources**: [README.md:325]()

---

## Deployment Issues

### Web Demo Errors

#### Gradio Demo Port Already in Use

**Problem**: `OSError: [Errno 48] Address already in use` when running `web_demo.py`.

**Solution**: Specify different port:
```bash
# Modify web_demo.py line for demo.queue().launch()
python web_demo.py
```

Or manually edit [web_demo.py]() to change:
```python
demo.queue().launch(share=False, inbrowser=True, server_port=7861)
```

**Sources**: [web_demo.py](), [README.md:233-238]()

---

#### Streamlit Demo Session State Errors

**Problem**: Conversation history lost or duplicated in `web_demo2.py`.

**Root Cause**: Streamlit's session state management requires proper initialization.

**Diagnostic**: Check session state structure in [web_demo2.py]():
```python
if "history" not in st.session_state:
    st.session_state.history = []
if "past_key_values" not in st.session_state:
    st.session_state.past_key_values = None
```

**Solution**: Ensure session state variables are initialized before use. Clear state if corrupted:
```python
# In Streamlit UI, add clear button
if st.button("Clear History"):
    st.session_state.history = []
    st.session_state.past_key_values = None
```

**Sources**: [web_demo2.py](), [README.md:240-247]()

---

### API Deployment Issues

#### FastAPI Server GPU Memory Not Released

**Problem**: GPU memory accumulates over multiple API calls in [api.py]().

**Diagnostic Workflow**:

```mermaid
graph TB
    Request["API Request to /"] --> Process["model.chat() generates<br/>response"]
    Process --> CheckCache["KV Cache allocated<br/>in GPU memory"]
    CheckCache --> Response["Return JSON response"]
    Response --> MemoryCheck{{"GPU memory<br/>released?"}}
    MemoryCheck -->|No| MemoryLeak["Memory accumulates<br/>OOM after N requests"]
    MemoryCheck -->|Yes| OK["Memory stable"]
    
    MemoryLeak --> Solution["Call torch_gc() after<br/>each request"]
    Solution --> TorchGC["torch.cuda.empty_cache()<br/>torch.cuda.ipc_collect()"]
```

**Solution**: The `torch_gc()` function in [api.py]() should be called after each inference:

```python
import torch
import gc

def torch_gc():
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
    gc.collect()

# In API endpoint:
@app.post("/")
async def create_item(request: Request):
    # ... model inference ...
    response, history = model.chat(tokenizer, prompt, history=history)
    
    # Clean up GPU memory
    torch_gc()
    
    return {"response": response, "history": history, ...}
```

**Verification**:
```python
import torch
print(f"Allocated: {torch.cuda.memory_allocated() / 1024**3:.2f} GB")
print(f"Reserved: {torch.cuda.memory_reserved() / 1024**3:.2f} GB")
```

**Sources**: [api.py](), [README.md:261-280]()

---

#### OpenAI API Streaming Failures

**Problem**: Server-Sent Events (SSE) stream breaks or times out in [openai_api.py]().

**Diagnostic**: SSE streaming flow in OpenAI-compatible API

```mermaid
sequenceDiagram
    participant Client
    participant openai_api.py
    participant model.stream_chat
    participant SSE Stream
    
    Client->>openai_api.py: POST /v1/chat/completions<br/>stream=True
    openai_api.py->>model.stream_chat: for new_response, _ in<br/>model.stream_chat()
    loop Token Generation
        model.stream_chat->>openai_api.py: Yield token
        openai_api.py->>SSE Stream: EventSourceResponse<br/>data: {delta: content}
        SSE Stream->>Client: Stream chunk
    end
    openai_api.py->>SSE Stream: data: [DONE]
    SSE Stream->>Client: Close stream
```

**Common Causes**:
1. **Network timeout**: Client closes connection before completion
2. **Exception in stream_chat**: Error breaks generator
3. **Message history too long**: Exceeds context window

**Solutions**:

1. **Add error handling** in stream generator:
```python
async def predict(query: str, history: List[List[str]]):
    try:
        for response, history in model.stream_chat(
            tokenizer, query, history, max_length=8192
        ):
            yield response
    except Exception as e:
        logger.error(f"Stream error: {e}")
        yield f"[ERROR]: {str(e)}"
```

2. **Increase client timeout**:
```python
import openai
openai.api_base = "http://localhost:8000/v1"
openai.api_key = "none"

# Increase timeout
import httpx
client = httpx.Client(timeout=300.0)  # 5 minutes
```

3. **Truncate long history** to stay within context limits:
```python
MAX_HISTORY_TURNS = 10
if len(history) > MAX_HISTORY_TURNS:
    history = history[-MAX_HISTORY_TURNS:]
```

**Sources**: [openai_api.py](), [README.md:281-300]()

---

## Performance Issues

### Slow Inference Speed

**Problem**: Tokens/second significantly below expected performance.

**Expected Performance Baselines**:

| Configuration | Expected Speed | Test Conditions |
|---------------|----------------|-----------------|
| FP16 on A100 | 44.62 tokens/s | BF16, batch_size=1, max_length=2048 |
| INT4 on RTX 3090 | ~35 tokens/s | Batch_size=1 |
| CPU FP16 | ~2-5 tokens/s | 32GB RAM, Intel i9 |
| CPU INT4 with OpenMP | ~8-12 tokens/s | 16GB RAM, multi-threaded |

**Diagnostic Checklist**:

```mermaid
graph TB
    SlowSpeed["Slow inference speed"] --> CheckPyTorch{"PyTorch version<br/>≥ 2.0?"}
    CheckPyTorch -->|No| UpgradePyTorch["Upgrade to PyTorch 2.0+<br/>for scaled_dot_product_attention"]
    CheckPyTorch -->|Yes| CheckPrecision{"Using FP16/BF16?"}
    
    CheckPrecision -->|No, using FP32| UseFP16["Convert to FP16:<br/>model.half()"]
    CheckPrecision -->|Yes| CheckBatch{"Batch size = 1?"}
    
    CheckBatch -->|No| SetBatch["Use batch_size=1<br/>for chat inference"]
    CheckBatch -->|Yes| CheckMQA{"Multi-Query<br/>Attention enabled?"}
    
    CheckMQA -->|Not sure| VerifyMQA["ChatGLM2-6B has MQA<br/>by default - check<br/>config.json"]
    CheckMQA -->|Yes| CheckKVCache{"KV Cache<br/>working?"}
    
    CheckKVCache -->|No| FixKVCache["Pass past_key_values<br/>in model.chat()"]
    CheckKVCache -->|Yes| CheckHardware["Check hardware<br/>utilization"]
```

**Solutions**:

1. **Upgrade PyTorch** to ≥2.0 to enable optimized attention:
   ```bash
   pip install torch>=2.0
   ```
   Verify fallback isn't occurring - check for warnings about `scaled_dot_product_attention`.

2. **Ensure KV Cache reuse** in dialogue:
   ```python
   history = []
   past_key_values = None
   
   for user_input in conversation:
       response, history, past_key_values = model.chat(
           tokenizer,
           user_input,
           history=history,
           past_key_values=past_key_values  # Critical for speed
       )
   ```

3. **Profile with PyTorch profiler**:
   ```python
   import torch.profiler as profiler
   
   with profiler.profile(
       activities=[profiler.ProfilerActivity.CPU, profiler.ProfilerActivity.CUDA],
       record_shapes=True
   ) as prof:
       response, _ = model.chat(tokenizer, "Hello", history=[])
   
   print(prof.key_averages().table(sort_by="cuda_time_total", row_limit=10))
   ```

**Sources**: [README.md:123-149](), [README.md:141]()

---

### High Memory Usage During Generation

**Problem**: VRAM/RAM usage exceeds expected values from table in README.

**Expected Values** (ChatGLM2-6B):

| Quantization | Encoding 2048 tokens | Generating 8192 tokens |
|-------------|---------------------|------------------------|
| FP16/BF16 | 13.1 GB | 12.8 GB |
| INT8 | 8.2 GB | 8.1 GB |
| INT4 | 5.5 GB | 5.1 GB |

**Diagnostic Steps**:

1. **Monitor memory**:
   ```python
   import torch
   
   def print_gpu_memory():
       if torch.cuda.is_available():
           allocated = torch.cuda.memory_allocated() / 1024**3
           reserved = torch.cuda.memory_reserved() / 1024**3
           print(f"Allocated: {allocated:.2f}GB, Reserved: {reserved:.2f}GB")
   
   # Before loading
   print_gpu_memory()
   
   # After loading
   model = AutoModel.from_pretrained(...).cuda()
   print_gpu_memory()
   
   # After inference
   response, _ = model.chat(tokenizer, "Test", history=[])
   print_gpu_memory()
   ```

2. **Check for memory leaks**:
   - Ensure `torch_gc()` called between requests
   - Verify no circular references in history
   - Clear past_key_values when starting new conversation

3. **Reduce context length**:
   ```python
   response, history = model.chat(
       tokenizer,
       query,
       history=history,
       max_length=4096  # Reduce from default 8192
   )
   ```

**Sources**: [README.md:135-149]()

---

## Fine-tuning Issues

### P-Tuning Training OOM

**Problem**: Out of memory during P-Tuning v2 training.

**Expected Memory**: ~7GB VRAM with INT4 base model and PRE_SEQ_LEN=128 [README.md:54]()

**Solution Hierarchy**:

```mermaid
graph TB
    PTuningOOM["P-Tuning OOM Error"] --> ReduceSeqLen["Reduce PRE_SEQ_LEN<br/>from 128 to 64"]
    ReduceSeqLen --> ReduceBatch["Reduce batch size<br/>per_device_train_batch_size=1"]
    ReduceBatch --> UseQuant{"Using quantization?"}
    
    UseQuant -->|No| AddQuant["Add quantization:<br/>--quantization_bit 4"]
    UseQuant -->|Yes| UseGradAccum["Use gradient accumulation:<br/>gradient_accumulation_steps=8"]
    
    AddQuant --> CheckMemory{"Still OOM?"}
    UseGradAccum --> CheckMemory
    
    CheckMemory -->|Yes| ReduceMaxLen["Reduce max_source_length<br/>and max_target_length"]
    CheckMemory -->|No| Success["Training proceeds"]
```

**Configuration in train.sh**:

```bash
PRE_SEQ_LEN=64  # Reduced from 128
LR=2e-2

CUDA_VISIBLE_DEVICES=0 python main.py \
    --do_train \
    --train_file AdvertiseGen/train.json \
    --validation_file AdvertiseGen/dev.json \
    --prompt_column content \
    --response_column summary \
    --overwrite_cache \
    --model_name_or_path THUDM/chatglm2-6b \
    --output_dir output/adgen-chatglm2-6b-pt-$PRE_SEQ_LEN-$LR \
    --overwrite_output_dir \
    --max_source_length 256 \
    --max_target_length 128 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 8 \
    --predict_with_generate \
    --max_steps 3000 \
    --logging_steps 10 \
    --save_steps 500 \
    --learning_rate $LR \
    --pre_seq_len $PRE_SEQ_LEN \
    --quantization_bit 4
```

**Sources**: [ptuning/README.md](), [README.md:54]()

---

### DeepSpeed Multi-GPU Synchronization Errors

**Problem**: `NCCL error` or `Timeout` during multi-GPU full fine-tuning.

**Common Causes**:
1. Incompatible DeepSpeed/NCCL versions
2. Network issues between GPUs
3. Unbalanced GPU memory

**Diagnostic**:
```bash
# Test NCCL communication
python -m torch.distributed.launch \
    --nproc_per_node=2 \
    --master_port=12345 \
    test_nccl.py

# Check GPU topology
nvidia-smi topo -m
```

**Solution**: Verify DeepSpeed configuration in `ds_train_finetune.sh`:

```bash
deepspeed --num_gpus=2 main.py \
    --deepspeed deepspeed.json \
    --do_train \
    --train_file AdvertiseGen/train.json \
    --prompt_column content \
    --response_column summary \
    --model_name_or_path THUDM/chatglm2-6b \
    --output_dir ./output/adgen-chatglm2-6b-ft \
    --per_device_train_batch_size 1 \
    --gradient_accumulation_steps 1 \
    --max_steps 5000 \
    --logging_steps 10 \
    --save_steps 1000 \
    --learning_rate 1e-4
```

**DeepSpeed Config** (`deepspeed.json`):
```json
{
    "train_micro_batch_size_per_gpu": 1,
    "gradient_accumulation_steps": 1,
    "optimizer": {
        "type": "AdamW",
        "params": {
            "lr": 1e-4,
            "betas": [0.9, 0.95],
            "eps": 1e-8,
            "weight_decay": 0.1
        }
    },
    "fp16": {
        "enabled": true
    },
    "zero_optimization": {
        "stage": 2
    }
}
```

**Sources**: [ptuning/README.md]()

---

## Frequently Asked Questions

### Q: Can I use ChatGLM2-6B commercially?

**A**: Yes, after registering via [this form](https://open.bigmodel.cn/mla/form). Academic use is fully open without registration. See [Model License](MODEL_LICENSE) for details.

**Sources**: [README.md:41](), [README.md:350-352]()

---

### Q: What's the difference between base and chat models?

**A**: 

| Model Type | Training | Evaluation Method | Use Case |
|-----------|----------|-------------------|----------|
| Base (e.g., ChatGLM2-6B-base) | Pre-training only, no alignment | Few-shot answer-only | Further fine-tuning, research |
| Chat (e.g., ChatGLM2-6B) | Pre-training + human preference alignment | Zero-shot Chain-of-Thought | Direct conversational use |

Base models typically score higher on benchmarks but require task-specific prompting. Chat models are optimized for dialogue.

**Sources**: [README.md:74-95]()

---

### Q: How do I preserve conversation context across API calls?

**A**: Pass `history` and `past_key_values` between calls:

```python
# First turn
response1, history1, past_kv1 = model.chat(
    tokenizer, 
    "What is the capital of France?",
    history=[]
)

# Second turn - preserves context
response2, history2, past_kv2 = model.chat(
    tokenizer,
    "What is its population?",  # "its" refers to Paris
    history=history1,
    past_key_values=past_kv1  # Reuses KV Cache
)
```

**For API deployment**, persist `history` in session/database:
```python
# api.py pattern
sessions = {}  # In production, use Redis/database

@app.post("/chat")
async def chat(session_id: str, prompt: str):
    history = sessions.get(session_id, [])
    response, new_history = model.chat(tokenizer, prompt, history=history)
    sessions[session_id] = new_history
    return {"response": response}
```

**Sources**: [README.md:133](), [README.md:192-212]()

---

### Q: Why is quantization performance different from reported values?

**A**: Quantization impact varies by task:

| Metric | BF16 | INT4 | Degradation |
|--------|------|------|-------------|
| MMLU Accuracy | 45.47% | 43.13% | -2.34% |
| C-Eval Accuracy | 53.57% | 50.30% | -3.27% |

**Factors affecting quantization quality**:
- Task complexity (math/reasoning more sensitive)
- Input length (longer contexts amplify errors)
- Hardware implementation (CPU vs GPU kernels)

**Sources**: [README.md:143-149]()

---

### Q: How do I clear conversation history in web demos?

**For Gradio** ([web_demo.py]()):
- Click "Clear" button in UI
- Or type `clear` command if using CLI

**For Streamlit** ([web_demo2.py]()):
- Session state resets on page refresh
- Add manual clear button:
```python
if st.button("Clear"):
    st.session_state.history = []
    st.experimental_rerun()
```

**For CLI** ([cli_demo.py]()):
```
User: clear
```

**Sources**: [web_demo.py](), [web_demo2.py](), [cli_demo.py](), [README.md:259]()

---

### Q: Can I run ChatGLM2-6B on Google Colab free tier?

**A**: Yes, with INT4 quantization. Colab free tier provides ~15GB GPU VRAM (T4).

```python
# In Colab notebook
!pip install -r requirements.txt

from transformers import AutoTokenizer, AutoModel

tokenizer = AutoTokenizer.from_pretrained(
    "THUDM/chatglm2-6b-int4",
    trust_remote_code=True
)
model = AutoModel.from_pretrained(
    "THUDM/chatglm2-6b-int4",
    trust_remote_code=True
).cuda()

response, _ = model.chat(tokenizer, "Hello!", history=[])
print(response)
```

**Memory usage**: INT4 requires ~5.5GB VRAM, well within T4 limits.

**Sources**: [README.md:135-149]()

---

### Q: What are the community accelerators and when should I use them?

**A**: 

| Accelerator | Use Case | Performance | Platform |
|------------|----------|-------------|----------|
| [fastllm](https://github.com/ztxz16/fastllm) | Batch inference, production servers | 10,000+ tokens/s (batch) | GPU/CPU/Mobile |
| [chatglm.cpp](https://github.com/li-plus/chatglm.cpp) | Mac/CPU optimization | Real-time on MacBook | macOS CPU |
| [ChatGLM2-TPU](https://github.com/sophgo/ChatGLM2-TPU) | Edge deployment | ~5 tokens/s | BM1684X (16T FP16) |

**Recommendations**:
- Use **fastllm** for high-throughput API services with batching
- Use **chatglm.cpp** for Mac deployment without Python dependencies
- Use **ChatGLM2-TPU** for edge devices with limited power/memory

**Sources**: [README.md:57-61]()

---

### Q: How do I monitor training progress in P-Tuning?

**A**: P-Tuning logs to console and saves checkpoints:

```bash
# Training outputs
Logging steps: 10
Save steps: 500

# Monitor training
tail -f output/adgen-chatglm2-6b-pt-128-2e-2/trainer_log.txt

# Check saved checkpoints
ls -lh output/adgen-chatglm2-6b-pt-128-2e-2/
# checkpoint-500/
# checkpoint-1000/
# ...
```

**Evaluate intermediate checkpoints**:
```bash
# Modify evaluate.sh to point to specific checkpoint
CHECKPOINT=checkpoint-1000
STEP=1000

CUDA_VISIBLE_DEVICES=0 python main.py \
    --do_predict \
    --validation_file AdvertiseGen/dev.json \
    --test_file AdvertiseGen/test.json \
    --model_name_or_path THUDM/chatglm2-6b \
    --ptuning_checkpoint output/adgen-chatglm2-6b-pt-128-2e-2/$CHECKPOINT \
    --output_dir output/adgen-chatglm2-6b-pt-128-2e-2 \
    --pre_seq_len 128
```

**Sources**: [ptuning/README.md]()

---

## Additional Resources

- **Discord Community**: https://discord.gg/fK2dz4bg
- **WeChat Group**: See [resources/WECHAT.md]()
- **Model Weights**: [Hugging Face Hub](https://huggingface.co/THUDM/chatglm2-6b)
- **Cloud Tutorials**: 
  - [Tencent Cloud Deployment](https://cloud.tencent.com/document/product/1721/104848)
  - [Heywhale Fine-tuning Tutorial](https://www.heywhale.com/mw/project/64984a7b72ebe240516ae79c)

**Sources**: [README.md:7](), [README.md:65-67]()

---

