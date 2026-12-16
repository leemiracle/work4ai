<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/AI-Writer · page 5 Model Configuration · fetched 2026-11-12 -->

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md
- model/wangwen-2022-02-15.json
- run.py
- server.bat
- server.py
- src/model.py
- web-client/index.html
- web-client/index.js

</details>



This document explains how to configure the RWKV (Receptance Weighted Key Value) language model in the AI-Writer system. It covers hardware selection, model files, architecture parameters, and text generation settings. For information about the model architecture itself, see [RWKV Model](#2.1), and for details on the text generation process, see [Text Generation Pipeline](#2.2).

## Configuration Overview

The AI-Writer model configuration consists of several key components that control how the model loads and generates text.

```mermaid
flowchart TD
    subgraph "Model Configuration Components"
        Hardware["Hardware Selection<br>(GPU/DML/CPU)"]
        ModelFiles["Model Files<br>(Weights & Vocabulary)"]
        Architecture["Architecture Parameters<br>(layers, heads, dimensions)"]
        Generation["Generation Parameters<br>(sampling, length)"]
    end
    
    Hardware --> Implementation["Model Implementation"]
    ModelFiles --> Implementation
    Architecture --> Implementation
    Implementation --> TextGen["Text Generation Process"]
    Generation --> TextGen
```

Sources: [run.py:28-61](). [server.py:20-35]()

## Hardware Configuration

AI-Writer supports three different hardware acceleration options, configured through the `RUN_DEVICE` parameter:

```mermaid
flowchart TD
    RunDevice["RUN_DEVICE setting"]
    RunDevice -->|"'gpu'"| NvidiaPath["NVIDIA GPU Path<br>(CUDA+CUDNN)"]
    RunDevice -->|"'dml'"| DirectMLPath["AMD/Intel GPU Path<br>(DirectML)"]
    RunDevice -->|"'cpu'"| CPUPath["CPU-only Path"]
    
    NvidiaPath --> LoadModel1["Load .pth model<br>Move to CUDA"]
    DirectMLPath --> LoadONNX["Load .onnx model<br>via onnxruntime-directml"]
    CPUPath --> LoadModel2["Load .pth model<br>Keep on CPU"]
```

To configure the hardware mode:

| Mode | Setting | Description | Requirements |
|------|---------|-------------|------------|
| `gpu` | `RUN_DEVICE = 'gpu'` | Uses NVIDIA GPUs with CUDA+CUDNN | NVIDIA GPU with CUDA and CUDNN installed |
| `dml` | `RUN_DEVICE = 'dml'` | Supports AMD/Intel GPUs | `pip install onnxruntime-directml` and different model file |
| `cpu` | `RUN_DEVICE = 'cpu'` | CPU-only execution | No special requirements |

The hardware mode must be set in both `run.py` (command-line interface) and `server.py` (web interface) if you're using both.

Sources: [run.py:28](). [server.py:20]()

## Model Selection

AI-Writer loads model files specified by two key parameters:

```python
MODEL_NAME = 'model/wangwen-2022-02-15'  # Path to model weights
WORD_NAME = 'model/wangwen-2022-02-15'   # Path to vocabulary file (without extension)
```

The system requires:
- Model weights: `.pth` file for GPU/CPU or `.onnx` file for DirectML
- Vocabulary: `.json` file (UTF-16 encoded)

```mermaid
flowchart LR
    ModelName["MODEL_NAME"]
    WordName["WORD_NAME"]
    
    ModelName -->|"+ '.pth'"| WeightsFile["Model Weights<br>(.pth file)"]
    ModelName -->|"+ '.onnx'"| ONNXFile["ONNX Model<br>(.onnx file)"]
    WordName -->|"+ '.json'"| VocabFile["Vocabulary<br>(.json file)"]
    
    WeightsFile --> ModelObj["GPT Model Object"]
    ONNXFile --> ONNXSession["ONNX Runtime Session"]
    VocabFile --> VocabMap["Character-Index Mappings"]
```

Different models are available based on your hardware:
- NVIDIA GPU models: `model/wangwen-2022-02-15`
- AMD/Intel GPU models: `model/wangwen-2022-02-15-A`

Sources: [run.py:30-31](). [server.py:22-23](). [run.py:69-77](). [server.py:178-186]()

## Architecture Parameters

The model's neural network architecture is defined by these parameters:

```python
ctx_len = 512    # Context length (memory)
n_layer = 12     # Number of transformer layers
n_head = 12      # Number of attention heads
n_embd = n_head * 64  # Embedding dimensions (768)
n_attn = n_embd  # Attention dimensions
n_ffn = n_embd   # Feed-forward network dimensions
```

These parameters must match the architecture used when training the model.

```mermaid
flowchart TD
    VocabSize["vocab_size<br>(from word_table)"]
    CtxLen["ctx_len (512)"]
    NLayer["n_layer (12)"]
    NHead["n_head (12)"]
    NEmbd["n_embd (768)"]
    
    subgraph "GPTConfig Parameters"
        VocabSize
        CtxLen
        NLayer
        NHead
        NEmbd
    end
    
    GPTConfig["GPTConfig"] --> GPTModel["GPT Model"]
    GPTModel --> Blocks["n_layer Transformer Blocks"]
    
    Blocks --> TimeMix["RWKV_TimeMix<br>(Attention Mechanism)"]
    Blocks --> ChannelMix["RWKV_ChannelMix<br>(Feature Processing)"]
```

The most important parameters to understand:

- `ctx_len`: Controls how many characters the model can "remember" at once (default: 512)
- `n_layer`: Number of transformer blocks in the model (default: 12)
- `n_head`: Number of attention heads for parallel processing (default: 12)

Sources: [run.py:56-61](). [server.py:30-35](). [src/model.py:93-99]()

## Text Generation Parameters

These parameters control the text generation behavior:

```python
LENGTH_OF_EACH = 512  # Number of characters to generate
top_p = 0.75          # Nucleus sampling parameter (0-1)
top_p_newline = 0.9   # Special sampling for newlines
```

```mermaid
flowchart TD
    Input["Input Context"]
    TopP["top_p (0.75)"]
    TopPNL["top_p_newline (0.9)"]
    Length["LENGTH_OF_EACH"]
    
    Input --> Tokenize["Tokenize Input"]
    Tokenize --> ProcessModel["Process through Model"]
    ProcessModel --> OutputDist["Output Probability Distribution"]
    
    OutputDist --> CheckNL{"Is previous token<br>a newline?"}
    CheckNL -->|"Yes"| SampleNL["Sample with top_p_newline"]
    CheckNL -->|"No"| SampleReg["Sample with top_p"]
    
    TopPNL --> SampleNL
    TopP --> SampleReg
    
    SampleNL --> AppendToken["Append Token to Output"]
    SampleReg --> AppendToken
    
    AppendToken --> CheckLen{"Generated<br>LENGTH_OF_EACH<br>tokens?"}
    CheckLen -->|"No"| ProcessModel
    CheckLen -->|"Yes"| Output["Final Generated Text"]
```

Key generation parameters:

- `top_p`: Controls text diversity (range: 0-1)
  - Higher values (e.g., 0.9): More creative but potentially less coherent text
  - Lower values (e.g., 0.3): More predictable, focused text
  - Value of 0: Always select the most probable token (deterministic)
  
- `LENGTH_OF_EACH`: Controls how many characters to generate at once
  - Command-line interface (run.py): Typically 512 characters
  - Web interface (server.py): Usually set lower (20) for interactive feedback

Sources: [run.py:34-37](). [server.py:25-28](). [run.py:147-150](). [server.py:270-273]()

## Vocabulary Configuration

The vocabulary mapping is loaded from a JSON file:

```python
with open(WORD_NAME + '.json', "r", encoding="utf-16") as result_file:
    word_table = json.load(result_file)   

vocab_size = len(word_table)

train_dataset = lambda: None
train_dataset.stoi = {v: int(k) for k, v in word_table.items()}
train_dataset.itos = {int(k): v for k, v in word_table.items()}
UNKNOWN_CHAR = train_dataset.stoi['\ue083']
```

This creates:
- `stoi` (string-to-index): Maps characters to numeric indices
- `itos` (index-to-string): Maps numeric indices back to characters
- `UNKNOWN_CHAR`: Special token ID for handling characters not in vocabulary

During generation, the model prevents generating unknown characters:
```python
out[:, :, UNKNOWN_CHAR] = -float('Inf')
```

Sources: [run.py:69-77](). [server.py:178-186](). [run.py:144](). [server.py:266]()

## Modifying Configuration

To change the model configuration, edit the relevant parameters in both `run.py` and `server.py`:

### Example Configurations

**1. Fast Generation on NVIDIA GPU:**
```python
RUN_DEVICE = 'gpu'
MODEL_NAME = 'model/wangwen-2022-02-15'
WORD_NAME = 'model/wangwen-2022-02-15'
top_p = 0.75
LENGTH_OF_EACH = 512
```

**2. AMD/Intel GPU Support:**
```python
RUN_DEVICE = 'dml'
MODEL_NAME = 'model/wangwen-2022-02-15-A'  # Different model file
WORD_NAME = 'model/wangwen-2022-02-15-A'
top_p = 0.75
LENGTH_OF_EACH = 512
```

**3. CPU-Only Mode:**
```python
RUN_DEVICE = 'cpu'
MODEL_NAME = 'model/wangwen-2022-02-15'
WORD_NAME = 'model/wangwen-2022-02-15'
top_p = 0.75
LENGTH_OF_EACH = 256  # Reduced for better CPU performance
```

**4. More Deterministic Text:**
```python
top_p = 0.3  # Lower value for more predictable output
```

Sources: [run.py:28-37](). [server.py:20-28]()

## Configuration for Different Model Sizes

When using custom-trained models with different architectures, you must update these parameters to match the model:

```python
ctx_len = 512  # Context length from training
n_layer = 12   # Number of layers in model
n_head = 12    # Number of attention heads
```

Additionally, you must ensure the vocabulary configuration matches:

```python
UNKNOWN_CHAR = train_dataset.stoi['\ue083']  # Check this character exists in your vocab
```

For models trained with the RWKV-LM repository, ensure these parameters match between the training configuration and AI-Writer.

Sources: [run.py:56-61](). [run.py:77](). [README.md:71-74]()

## Model Loading Process

When starting AI-Writer, the model loading process follows these steps:

```mermaid
flowchart TD
    Start["Start Application"] --> CheckDevice{"Check RUN_DEVICE"}
    
    CheckDevice -->|"'gpu'"| LoadPTH["Load .pth model file"]
    CheckDevice -->|"'dml'"| LoadONNX["Load .onnx model file"]
    CheckDevice -->|"'cpu'"| LoadPTHCPU["Load .pth model file"]
    
    LoadPTH --> ProcessWeights["Process time weights matrices"]
    LoadPTHCPU --> ProcessWeights
    
    ProcessWeights --> MoveToCUDA{"Is gpu mode?"}
    MoveToCUDA -->|"Yes"| GPUModel["Move model to CUDA"]
    MoveToCUDA -->|"No"| CPUModel["Keep model on CPU"]
    
    GPUModel --> Ready["Model Ready"]
    CPUModel --> Ready
    LoadONNX --> Ready
    
    subgraph "Load Vocabulary"
        LoadVocab["Load vocabulary JSON"]
        CreateMappings["Create stoi/itos mappings"]
        SetUnknown["Set UNKNOWN_CHAR"]
    end
```

For NVIDIA GPU and CPU modes, the model transforms certain weight matrices during loading to optimize performance.

Sources: [run.py:79-113](). [server.py:176-220]()

## Web Interface Configuration

The web interface (`server.py`) has additional configuration options:

```python
_DEBUG_LEVEL_ = 2  # 2 = full debug, 1 = partial, 0 = none
PORT_NUM = 8266    # WebSocket server port
```

- `_DEBUG_LEVEL_`: Controls verbosity of server logging
- `PORT_NUM`: The port on which the WebSocket server listens

The web client connects to this port through `web-client/index.js`.

Sources: [server.py:10-11](). [web-client/index.js:27]()

## Troubleshooting Configuration Issues

Common configuration problems and solutions:

| Problem | Possible Cause | Solution |
|---------|----------------|----------|
| "no module named 'xxx'" | Missing Python package | `pip install xxx` |
| "module 'torch' has no attribute 'tile'" | PyTorch too old | Update to PyTorch 1.9+ |
| "no such file or directory: 'model/xxx'" | Model files missing or wrong path | Check model files are in the correct directory |
| Memory errors | Context length too large | Reduce `ctx_len` |
| Slow generation | CPU mode or large model | Use GPU mode or reduce model size |

Sources: [README.md:52-61]()

---

