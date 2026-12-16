<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/AI-Writer · page 7 Troubleshooting and FAQs · fetched 2026-11-12 -->

# Troubleshooting and FAQs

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



This page provides solutions to common issues encountered when setting up and using the AI-Writer system. It covers installation problems, configuration errors, runtime exceptions, and generation quality concerns. For information about model configuration options, see [Model Configuration](#5).

## Common Installation Issues

This section addresses problems that may occur during initial setup of AI-Writer.

### Environment Setup

```mermaid
flowchart TD
    Start["Installation Problem"] --> Q1{"Python Version?"}
    Q1 -->|"Not 3.8.x"| Fix1["Install Python 3.8.x"]
    Q1 -->|"3.8.x"| Q2{"Hardware Type?"}
    
    Q2 -->|"NVIDIA GPU"| Q3{"CUDA/CUDNN?"}
    Q2 -->|"AMD/Intel GPU"| Q4{"DirectML?"}
    Q2 -->|"CPU only"| Fix4["Set RUN_DEVICE='cpu'\nin run.py/server.py"]
    
    Q3 -->|"Missing/Wrong"| Fix2["Install CUDA 11.1\nand CUDNN"]
    Q3 -->|"Installed"| Q5{"PyTorch?"}
    
    Q4 -->|"Missing"| Fix3["pip install\nonnxruntime-directml"]
    Q4 -->|"Installed"| Q6{"Using right model?"}
    
    Q5 -->|"Missing/Wrong"| Fix5["Install torch 1.9.1+cu111"]
    Q5 -->|"Installed"| Q6
    
    Q6 -->|"No"| Fix6["Download correct model\nfor your hardware"]
    Q6 -->|"Yes"| Success["Installation Complete"]
```

The AI-Writer system has specific requirements for each hardware type:

- **NVIDIA GPU**: Python 3.8.x, CUDA 11.1, CUDNN, PyTorch 1.9.1+cu111
- **AMD/Intel GPU**: Python 3.8.x, onnxruntime-directml, special A/I model files
- **CPU-only**: Python 3.8.x, PyTorch (CPU version), NVIDIA model files

Sources: [README.md:39-49]()

### Dependency Issues

If you encounter "no module named 'xxx'" errors, install the missing package:

```bash
pip install xxx
```

For GPU-specific dependencies:
- NVIDIA: `pip install torch==1.9.1+cu111`
- AMD/Intel: `pip install torch onnxruntime-directml`

Sources: [README.md:51-54]()

### Model Files

```mermaid
flowchart LR
    subgraph "Model File Structure"
        MODEL_FILES["Model Files"]
        MODEL_WEIGHTS[".pth/.onnx file"]
        VOCAB_JSON[".json file"]
        
        MODEL_FILES --- MODEL_WEIGHTS
        MODEL_FILES --- VOCAB_JSON
    end
    
    subgraph "Common Issues"
        NO_FILE["File not found error"]
        WRONG_MODEL["Incompatible model"]
        VOCAB_MISMATCH["Vocabulary mismatch"]
    end
    
    MODEL_WEIGHTS -.- NO_FILE
    MODEL_WEIGHTS -.- WRONG_MODEL
    VOCAB_JSON -.- VOCAB_MISMATCH
    VOCAB_JSON -.- NO_FILE
```

Ensure you:
1. Download the correct model for your hardware (N-card or A/I-card)
2. Extract model files to the `model` directory
3. Set the correct paths in `run.py` and `server.py`:
   ```python
   MODEL_NAME = 'model/wangwen-2022-02-15'
   WORD_NAME = 'model/wangwen-2022-02-15'
   ```

Sources: [README.md:20-21](), [run.py:30-31](), [server.py:22-23]()

## Runtime Errors

This section covers errors that occur when running the AI-Writer.

### Common Python Errors

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| `ModuleNotFoundError: No module named 'xxx'` | Missing dependency | `pip install xxx` |
| `module 'torch' has no attribute 'tile'` | PyTorch version too old | Update to PyTorch 1.9 or later |
| `FileNotFoundError: No such file or directory: 'model/xxx'` | Model file missing | Check model paths and downloads |
| `RuntimeError: CUDA out of memory` | Model too large for GPU | Use smaller model or switch to CPU mode |
| `AttributeError: 'NoneType' object has no attribute 'X'` | Incomplete model loading | Check model compatibility |

Sources: [README.md:52-56](), [run.py:85-112](), [server.py:176-221]()

### Device-Specific Issues

#### NVIDIA GPU Issues

```mermaid
flowchart TD
    CUDA_ERROR["CUDA Error"] --> Q1{"Error Type?"}
    
    Q1 -->|"Not found"| INSTALL["Install CUDA 11.1\nand CUDNN"]
    Q1 -->|"Version mismatch"| VERSION["Install correct\nPyTorch+CUDA version"]
    Q1 -->|"Out of memory"| MEMORY["Check GPU memory\nor switch to CPU mode"]
    
    INSTALL --> SET["Set RUN_DEVICE='gpu'\nin run.py/server.py"]
    VERSION --> SET
    MEMORY --> SET_CPU["Set RUN_DEVICE='cpu'\nin run.py/server.py"]
```

For NVIDIA GPU issues:
- Ensure CUDA 11.1 and CUDNN are installed properly
- Verify PyTorch CUDA version matches installed CUDA version
- For out-of-memory errors, try a smaller model or switch to CPU mode

Sources: [README.md:43](), [run.py:28-29](), [server.py:20]()

#### AMD/Intel GPU Issues

If experiencing issues with AMD/Intel GPUs:
1. Make sure you're using the correct model files specifically for A/I cards
2. Verify `onnxruntime-directml` is installed
3. Set `RUN_DEVICE = 'dml'` in both `run.py` and `server.py`
4. If issues persist, try CPU mode as a fallback

Sources: [README.md:44](), [run.py:28-29](), [server.py:20]()

## Text Generation Issues

### Quality and Parameters

```mermaid
flowchart LR
    subgraph "Generation Parameters"
        TOP_P["top_p (creativity)"]
        TOP_P_NEWLINE["top_p_newline"]
        LENGTH["LENGTH_OF_EACH"]
        CONTEXT["Input Context"]
    end
    
    subgraph "Output Quality"
        REPETITIVE["Repetitive text"]
        IRRELEVANT["Irrelevant content"]
        INCOHERENT["Incoherent text"]
        TOO_SHORT["Text too short"]
    end
    
    TOP_P -->|"too low"| REPETITIVE
    TOP_P -->|"too high"| INCOHERENT
    CONTEXT -->|"poor quality"| IRRELEVANT
    LENGTH -->|"too low"| TOO_SHORT
```

Fine-tune generation parameters for better quality:

- `top_p`: Controls randomness (0-1)
  - Lower values (e.g., 0.3): More predictable but potentially repetitive text
  - Higher values (e.g., 0.9): More creative but potentially less coherent text
  - Default is 0.75, which balances creativity and coherence

- `LENGTH_OF_EACH`: Controls how many characters are generated at once
  - Can be set to any value (even 9999999)
  - Very large values may lead to infinite loops or memory issues

- Input context quality heavily impacts output quality
  - High-quality, specific input context produces better continuations
  - Vague or poorly written input produces lower quality output

Sources: [README.md:57-61](), [run.py:36-37](), [server.py:25-26](), [run.py:34](), [server.py:28]()

### Context Limitations

The model has a fixed context window length (typically 512 characters) and will only consider the last 512 characters of your input when generating text. If your input is longer, earlier parts will be ignored.

To work around this limitation:
1. Keep critical context within the last 512 characters
2. For web interface, periodically save your work to avoid losing content
3. Consider breaking very long writing sessions into manageable chunks

Sources: [README.md:60](), [run.py:56](), [server.py:30]()

## Web Interface Issues

### Connection Problems

```mermaid
flowchart TD
    START["Web Interface\nProblem"] --> Q1{"Connection Issue?"}
    
    Q1 -->|"Yes"| Q2{"Server Running?"}
    Q1 -->|"No"| Q3{"Generation Issue?"}
    
    Q2 -->|"No"| FIX1["Run server.py\nor click server.bat"]
    Q2 -->|"Yes"| Q4{"WebSocket Error?"}
    
    Q4 -->|"Yes"| CHECK1["Check port 8266\nis not blocked\nor in use"]
    Q4 -->|"No"| CHECK2["Check browser\nconsole for errors"]
    
    Q3 -->|"Yes"| CHECK3["See Text\nGeneration Issues\nsection"]
    Q3 -->|"No"| CHECK4["Check browser\ncompatibility\n(use Chrome)"]
    
    CHECK1 --> FIX2["Edit PORT_NUM\nin server.py\nif needed"]
```

When facing web interface issues:

1. Ensure server is running:
   - Execute `python server.py` or double-click `server.bat`
   - Check for error messages in the terminal

2. WebSocket connection issues:
   - Verify port 8266 is not blocked by firewall or in use
   - Check browser console for connection errors
   - Try using Chrome browser (recommended)

3. Server errors to look for:
   - Python traceback in terminal
   - "ws error" messages in browser console

Sources: [README.md:28](), [server.py:10-11](), [web-client/index.html:66-74](), [web-client/index.js:27]()

### Text Continuation Workflow

The web interface has specific behaviors to be aware of:

1. **Waiting for generation**: After clicking "续写" (continue), wait for the generation to complete before clicking again. Clicking multiple times will cause all generated content to be mixed together.

2. **Rewriting vs. Continuing**:
   - "续写" (alt+Q): Continues from the current text
   - "换个写法" (alt+E): Regenerates from the last save point, but only works if you haven't manually edited the text

3. **Auto-saving**: The interface automatically saves content to localStorage in your browser.

Sources: [web-client/index.html:72-73](), [web-client/index.js:69-91]()

## Performance Optimization

### Memory Usage

The model requires specific amounts of VRAM depending on your configuration:
- Current models need approximately 2GB VRAM
- Future models may require up to 4GB VRAM

If encountering memory issues:
1. Close other GPU-intensive applications
2. Reduce `ctx_len` parameter if possible (though this may affect quality)
3. Switch to CPU mode as a last resort

Sources: [README.md:43]()

### Speed Optimization

```mermaid
flowchart TD
    START["Performance Issues"] --> Q1{"Hardware Type?"}
    
    Q1 -->|"NVIDIA GPU"| OPT1["Ensure CUDA+CUDNN\nis properly installed"]
    Q1 -->|"AMD/Intel GPU"| OPT2["Try newer drivers\nor DirectML version"]
    Q1 -->|"CPU only"| OPT3["Expect slower\nperformance"]
    
    OPT1 --> TIPS1["Close other\nGPU applications"]
    OPT2 --> TIPS1
    OPT3 --> TIPS2["Generate shorter\ntext chunks"]
    
    TIPS1 --> TIPS3["Reduce context\nlength if possible"]
    TIPS2 --> TIPS3
```

For optimal performance:

1. Hardware priorities (fastest to slowest):
   - NVIDIA GPU with CUDA+CUDNN
   - AMD/Intel GPU with DirectML
   - CPU-only (significantly slower)

2. Performance factors:
   - Model size (`n_layer`, `n_head`, `n_embd`)
   - Context length (`ctx_len`)
   - Generation length (`LENGTH_OF_EACH`)

Sources: [README.md:43-48](), [run.py:56-60](), [server.py:30-35]()

## FAQ

### General Questions

**Q: What kind of content can this model generate?**
A: The model is trained on Chinese web novels and is best suited for fictional story writing. It lacks real-world knowledge and common sense.

**Q: How much can I write with this model?**
A: You can generate any amount of text, but the model only considers the most recent 512 characters when generating each new segment.

**Q: Can I train my own model?**
A: Yes, training code is available at https://github.com/BlinkDL/RWKV-LM. There are also community tutorials available.

**Q: What are the legal considerations?**
A: The generated text is for entertainment purposes only. Users must comply with all applicable laws regarding content generation and usage.

Sources: [README.md:32](), [README.md:60](), [README.md:67-68]()

### Technical Questions

**Q: How do I switch between different models (e.g., fantasy vs. romance)?**
A: Edit the `MODEL_NAME` and `WORD_NAME` values in `run.py` and `server.py` to point to the desired model files.

**Q: What's the meaning of the `ctx_len` parameter?**
A: It represents the model's memory length - how many previous characters it considers when generating the next character. The current maximum is 512.

**Q: Why does my text generation get stuck in a loop?**
A: This can happen when using very long generation lengths. Try setting a smaller `LENGTH_OF_EACH` value and generating text in smaller chunks.

**Q: Can I use this model with languages other than Chinese?**
A: The provided models are trained specifically on Chinese text. For other languages, you would need to train custom models.

Sources: [README.md:53-54](), [README.md:60](), [README.md:57-58]()

## Diagnostic Flowchart

```mermaid
flowchart TD
    START["Error or Issue"] --> Q1{"Installation or\nRuntime?"}
    
    Q1 -->|"Installation"| Q2{"Python Environment?"}
    Q1 -->|"Runtime"| Q3{"Error Type?"}
    
    Q2 -->|"Error"| FIX1["Verify Python 3.8.x\nand dependencies"]
    Q2 -->|"OK"| Q4{"Hardware Type?"}
    
    Q4 -->|"NVIDIA"| FIX2["Check CUDA 11.1\nand PyTorch CUDA"]
    Q4 -->|"AMD/Intel"| FIX3["Check DirectML\nand model files"]
    Q4 -->|"CPU"| FIX4["Set RUN_DEVICE='cpu'"]
    
    Q3 -->|"Module Error"| FIX5["pip install\nmissing package"]
    Q3 -->|"File Not Found"| FIX6["Check model paths\nand downloads"]
    Q3 -->|"CUDA Error"| FIX7["Verify CUDA setup\nor switch to CPU"]
    Q3 -->|"Memory Error"| FIX8["Reduce model size\nor batch size"]
    Q3 -->|"Connection Error"| FIX9["Check server.py\nis running"]
    
    FIX1 --> CHECK["Test run.py"]
    FIX2 --> CHECK
    FIX3 --> CHECK
    FIX4 --> CHECK
    FIX5 --> CHECK
    FIX6 --> CHECK
    FIX7 --> CHECK
    FIX8 --> CHECK
    FIX9 --> CHECK_WEB["Test web interface"]
```

Use this flowchart to diagnose and resolve most common issues with the AI-Writer system.

Sources: [README.md:39-61](), [run.py:28-113](), [server.py:19-221]()

## System Components and Error Points

```mermaid
flowchart LR
    subgraph "User Interfaces"
        RUN_PY["run.py CLI"]
        SERVER_PY["server.py WebSocket"]
        INDEX_HTML["web-client/index.html"]
    end
    
    subgraph "Core Components"
        MODEL_PY["src/model.py"]
        UTILS_PY["src/utils.py"]
    end
    
    subgraph "Data Files"
        MODEL_PTH["model/*.pth\nNVIDIA Model"]
        MODEL_ONNX["model/*.onnx\nAMD/Intel Model"]
        VOCAB_JSON["model/*.json\nVocabulary"]
    end
    
    subgraph "Error Points"
        ERR1["E1: Missing Dependencies"]
        ERR2["E2: Model File Not Found"]
        ERR3["E3: CUDA/GPU Errors"]
        ERR4["E4: Memory Errors"]
        ERR5["E5: WebSocket Connection"]
    end
    
    RUN_PY --> MODEL_PY
    SERVER_PY --> MODEL_PY
    SERVER_PY --> INDEX_HTML
    
    MODEL_PY --> MODEL_PTH
    MODEL_PY --> MODEL_ONNX
    MODEL_PY --> VOCAB_JSON
    MODEL_PY --> UTILS_PY
    
    RUN_PY -.- ERR1
    RUN_PY -.- ERR2
    RUN_PY -.- ERR3
    MODEL_PY -.- ERR4
    SERVER_PY -.- ERR5
```

This diagram shows where common errors occur within the system architecture.

Sources: [run.py:6-13](), [run.py:69-79](), [run.py:88-111](), [server.py:167-193](), [server.py:151-156]()