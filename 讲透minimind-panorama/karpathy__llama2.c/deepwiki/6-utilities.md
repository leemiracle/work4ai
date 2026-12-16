<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llama2.c · page 6 Utilities · fetched 2026-11-26 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/llama_cute.jpg](assets/llama_cute.jpg)
- [run.ipynb](run.ipynb)
- [sample.py](sample.py)
- [tokenizer.model](tokenizer.model)

</details>



This page documents the utility scripts and tools included in the llama2.c repository that facilitate working with trained language models. These utilities complement the core inference engines ([Inference Engines](#2)) and training systems ([Training System](#3)), providing convenient interfaces for model interaction, sampling, and inference experimentation.

## Overview of Utilities

The llama2.c repository includes several utilities that help users to easily interact with trained models:

```mermaid
flowchart TD
    subgraph "Utility Components"
        direction LR
        sample["sample.py\n(PyTorch sampling)"]
        notebook["run.ipynb\n(Interactive notebook)"]
    end

    subgraph "Core Components"
        direction LR
        model["model.py\n(Transformer model)"]
        tokenizer["tokenizer.py\n(Tokenization)"]
        run["run.c\n(C inference engine)"]
        export["export.py\n(Model conversion)"]
    end

    sample --> model
    sample --> tokenizer
    notebook --> run
    model --> sample
    tokenizer --> sample
    export --> notebook
```

Sources: [sample.py:1-79](), [run.ipynb:1-130]()

## PyTorch Sampling Tool (sample.py)

The `sample.py` utility allows users to generate text samples directly from a trained PyTorch model checkpoint. It's useful for quickly validating model outputs without needing to export to the C format first.

### Key Features

- Loads PyTorch checkpoints saved during training
- Automatically determines and loads the appropriate tokenizer
- Configurable sampling parameters (temperature, top-k, etc.)
- Supports various device types (CPU/CUDA) and precision formats
- Can accept prompts directly or from text files

### Workflow

```mermaid
flowchart TD
    checkpoint["Checkpoint (ckpt.pt)"] --> loadModel["Load model\nand configuration"]
    tokenizer["Tokenizer model"] --> loadTokenizer["Initialize tokenizer"]
    prompt["User prompt"] --> encodePrompt["Encode prompt\nto token IDs"]
    
    loadModel --> setupModel["Setup model\n(device, precision)"]
    loadTokenizer --> encodePrompt
    
    setupModel --> generate["Generate text\n(model.generate())"]
    encodePrompt --> generate
    
    generate --> decode["Decode token IDs\nto text"]
    decode --> output["Output generated text"]
```

Sources: [sample.py:36-79]()

### Configuration Parameters

The script provides numerous parameters that can be customized through command-line arguments or a configuration file:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `checkpoint` | 'out/ckpt.pt' | Path to the PyTorch model checkpoint |
| `start` | "" | Starting prompt (or "FILE:filename.txt" to read from file) |
| `num_samples` | 1 | Number of text samples to generate |
| `max_new_tokens` | 100 | Maximum number of new tokens to generate |
| `temperature` | 1.0 | Temperature for sampling (higher = more random) |
| `top_k` | 300 | Only sample from top k most likely tokens |
| `tokenizer` | "" | Override path to tokenizer model |
| `device` | 'cuda' or 'cpu' | Device to run inference on |
| `dtype` | 'float32' | Data type for model (float32, float16, bfloat16) |
| `compile` | False | Whether to use PyTorch 2.0 compile feature |

Sources: [sample.py:13-26]()

### Usage Example

To generate text with sample.py:

1. Train a model or have a checkpoint available
2. Run the script with desired parameters
3. View the generated output

The script automatically uses the `configurator.py` to override settings from command-line arguments or a config file, making it flexible for various usage scenarios.

Sources: [sample.py:26-35]()

## Interactive Jupyter Notebook (run.ipynb)

The `run.ipynb` notebook provides an interactive interface for running the C inference engine with pre-trained models. It's particularly useful for those who want to experiment with the system in an environment like Google Colab without setting up the toolchain locally.

### Workflow

```mermaid
flowchart TD
    clone["Clone repository"] --> build["Build C inference engine\n(make runfast)"]
    build --> selectModel["Select model\n(stories15M/42M/110M)"]
    selectModel --> download["Download model weights"]
    download --> setParams["Set generation parameters\n(tokens, temperature, top_p)"]
    setParams --> generateText["Generate text\nwith ./run command"]
    
    huggingface["HuggingFace access token"] --> metaLlama["Download Meta's Llama 2\nfrom HuggingFace"]
    metaLlama --> convertModel["Convert model\nwith export.py"]
    convertModel --> runLlama["Run inference\non converted model"]
```

Sources: [run.ipynb:17-112]()

### Key Components

1. **Setup Section**: Clones the repository and builds the inference engine
   ```python
   !git clone https://github.com/karpathy/llama2.c.git
   %cd llama2.c
   !make runfast
   ```

2. **Model Selection**: Provides options to download pre-trained TinyStories models
   - stories15M (15 million parameters)
   - stories42M (42 million parameters)
   - stories110M (110 million parameters)

3. **Generation Interface**: Interactive controls for:
   - Maximum tokens to generate
   - Temperature
   - Top-p (nucleus sampling parameter)
   - Custom prompt input

4. **Meta Llama 2 Integration**: Functions to:
   - Download official Meta Llama 2 models from HuggingFace (requires authentication)
   - Convert them to llama2.c format using `export.py`
   - Run inference with the converted models

Sources: [run.ipynb:48-112]()

### Usage Example

The notebook is designed to be run in environments like Google Colab:

1. Open the notebook via the "Open In Colab" button
2. Execute cells sequentially to set up the environment
3. Select a model size based on your needs
4. Configure generation parameters
5. Input a prompt and generate text
6. Optionally, download and run Meta's official Llama 2 models

Sources: [run.ipynb:9-13](), [run.ipynb:78-91]()

## Relationship to Core Components

The utilities build upon and interface with the core components of the llama2.c system:

```mermaid
flowchart TD
    subgraph "Training Ecosystem"
        train["train.py"]
        modelpy["model.py"]
        tokenizer["tokenizer.py"]
    end
    
    subgraph "Export System"
        export["export.py"]
    end
    
    subgraph "Inference Engines"
        run["run.c"]
        runq["runq.c"]
    end
    
    subgraph "Utilities"
        sample["sample.py"]
        notebook["run.ipynb"]
    end
    
    train --> |produces| checkpoint["PyTorch checkpoint\n(ckpt.pt)"]
    modelpy --> train
    modelpy --> sample
    tokenizer --> train
    tokenizer --> sample
    
    checkpoint --> sample
    checkpoint --> export
    
    export --> |produces| binary["Binary model\n(*.bin)"]
    binary --> run
    binary --> runq
    
    notebook --> |executes| run
    
    sample -.-> |alternative to| export
    sample -.-> |alternative to| run
```

Sources: [sample.py:8-9](), [run.ipynb:85-90](), [run.ipynb:107-111]()

## Conclusion

The utilities in the llama2.c repository provide flexible interfaces for working with the trained language models:

- `sample.py` offers a quick way to validate and experiment with model outputs directly from PyTorch checkpoints
- `run.ipynb` provides an interactive environment for running the C inference engine with various models and parameters

These tools make the system more accessible and easier to use, especially for experimentation and prototyping. While the core C implementation focuses on performance and efficiency, these utilities prioritize convenience and flexibility.

For more information about text generation using the core inference engines, see [Text Generation Scripts](#6.1).

---

