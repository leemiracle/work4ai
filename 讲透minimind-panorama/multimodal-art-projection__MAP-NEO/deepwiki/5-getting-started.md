<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · page 5 Getting Started · fetched 2026-11-26 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/Dockerfile](Matrix/document-convert/Dockerfile)
- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



This guide provides step-by-step instructions for setting up and using the MAP-NEO Large Language Model. You'll learn how to download pre-trained models, set up the necessary environment, and run basic inference. For information about the Matrix Data Pipeline, see [Matrix Data Pipeline](#2).

## System Requirements

To effectively use MAP-NEO models, you'll need:

- Python 3.8 or later
- Sufficient RAM (at least 16GB for 7B models)
- CUDA-compatible GPU with 16GB+ VRAM for optimal performance (though CPU inference is possible)
- PyTorch 1.10 or later

## Model Availability

MAP-NEO provides several model variants on HuggingFace:

| Model | Description | HuggingFace Path |
|-------|-------------|------------------|
| MAP-NEO 7B Base | Base model | m-a-p/neo_7b |
| MAP-NEO 7B Instruct | Instruction-tuned | m-a-p/neo_7b_instruct_v0.1 |
| MAP-NEO 7B SFT | SFT-tuned | m-a-p/neo_7b_sft_v0.1 |
| MAP-NEO 2B Base | Smaller base model | m-a-p/neo_2b_general |
| Scaling Law Models | 980M, 460M, 250M variants | m-a-p/neo_scalinglaw_* |

Sources: [README.md:49-66]()

## Environment Setup

### Setting Up Python Environment

```bash
# Create a virtual environment
python -m venv map-neo-env

# Activate the environment
# On Windows
map-neo-env\Scripts\activate
# On Unix or MacOS
source map-neo-env/bin/activate

# Install dependencies
pip install torch transformers accelerate
```

For GPU support, install the CUDA-compatible PyTorch version:

```bash
# For CUDA 11.7
pip install torch --index-url https://download.pytorch.org/whl/cu117
```

## Using MAP-NEO Models

The diagram below illustrates the typical workflow for using MAP-NEO models:

```mermaid
graph TD
    A["Choose MAP-NEO Model"] --> B["Load Model & Tokenizer"]
    B --> C["Prepare Input"]
    C --> D["Generate Text"]
    D --> E["Process Output"]

    A --> A1["m-a-p/neo_7b"]
    A --> A2["m-a-p/neo_7b_instruct_v0.1"]
    A --> A3["m-a-p/neo_7b_sft_v0.1"]
    A --> A4["m-a-p/neo_2b_general"]
```

Sources: [README.md:49-66]()

### Loading and Inference with Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model_name = "m-a-p/neo_7b"  # Choose your preferred variant
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",  # Automatically select precision
    device_map="auto"    # Automatically use available devices
)

# Prepare input
prompt = "Explain the concept of neural networks in simple terms."
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

# Generate text
outputs = model.generate(
    inputs.input_ids,
    max_length=200,
    temperature=0.7,
    top_p=0.9,
    do_sample=True
)

# Process output
generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

## Detailed Model Loading Process

The following diagram shows the code entities and process flow when loading and using a MAP-NEO model:

```mermaid
graph TD
    A["User Code"] --> B["from transformers import AutoTokenizer, AutoModelForCausalLM"]
    B --> C["tokenizer = AutoTokenizer.from_pretrained('m-a-p/neo_7b')"]
    B --> D["model = AutoModelForCausalLM.from_pretrained('m-a-p/neo_7b')"]
    C --> E["MAP-NEO Tokenizer"]
    D --> F["MAP-NEO Model"]
    E --> G["inputs = tokenizer(text, return_tensors='pt')"]
    G --> H["Tokenized Input IDs"]
    H --> I["outputs = model.generate(inputs.input_ids)"]
    I --> J["Generated Token IDs"]
    J --> K["result = tokenizer.decode(outputs[0])"]
    K --> L["Final Generated Text"]
```

Sources: [README.md:49-66]()

## Using the Instruction-Tuned Model

For tasks requiring instruction following, use the MAP-NEO Instruct model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load the instruction-tuned model
model_name = "m-a-p/neo_7b_instruct_v0.1"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)

# Format your instruction prompt
instruction = "Explain the theory of relativity in simple terms."
prompt = f"<human>: {instruction}\n<assistant>:"

inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
outputs = model.generate(
    inputs.input_ids,
    max_length=512,
    temperature=0.7,
    top_p=0.9,
    do_sample=True
)

response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(response)
```

## Document Conversion System

For users who need to convert documents as part of the Matrix data pipeline, MAP-NEO provides a Docker-based document conversion system:

```mermaid
graph TD
    A["Matrix/document-convert/Dockerfile"] --> B["Build Docker Image"]
    B --> C["docker build -t map-neo-doc-convert ."]
    C --> D["Run Container"]
    D --> E["docker run -it --gpus all -v /input:/workspace/input -v /output:/workspace/output map-neo-doc-convert"]
    E --> F["Document Processing Pipeline"]
    F --> G["PDF Processing"]
    F --> H["OCR Processing"]
    F --> I["Layout Analysis"]
    G --> J["Structured Document Data"]
    H --> J
    I --> J
```

Sources: [Matrix/document-convert/Dockerfile:1-7]()

### Setting Up the Document Conversion System

1. Navigate to the document conversion directory:
   ```bash
   cd Matrix/document-convert
   ```

2. Build the Docker image:
   ```bash
   docker build -t map-neo-doc-convert .
   ```

3. Run the container with appropriate volume mounts:
   ```bash
   docker run -it --gpus all \
     -v /path/to/input/documents:/workspace/input \
     -v /path/to/output/directory:/workspace/output \
     map-neo-doc-convert
   ```

For more detailed information about the document conversion system, see [Document Conversion System](#2.2).

Sources: [Matrix/document-convert/Dockerfile:1-7]()

## Optimizing Performance

### Memory Optimization

For systems with limited VRAM:

1. Use smaller model variants (e.g., MAP-NEO 2B instead of 7B)
2. Enable model offloading:
   ```python
   from accelerate import infer_auto_device_map
   
   device_map = infer_auto_device_map(
       model, 
       max_memory={0: "4GiB", "cpu": "16GiB"}
   )
   
   model = AutoModelForCausalLM.from_pretrained(
       model_name,
       device_map=device_map,
       torch_dtype=torch.float16  # Lower precision
   )
   ```

3. Use quantized versions if available (8-bit or 4-bit):
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_name,
       load_in_8bit=True,  # Or load_in_4bit=True
       device_map="auto"
   )
   ```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Out of memory errors | Reduce batch size, use smaller model, enable offloading or quantization |
| Slow inference | Ensure GPU is being used, reduce `max_length`, use `torch.compile()` for PyTorch 2.0+ |
| Installation problems | Check PyTorch/CUDA compatibility, resolve dependency conflicts |
| Generation issues | Try different temperature/top_p settings, ensure proper prompt formatting |

## Community Support

For additional help or questions, join our community:
- Discord: [MAP-NEO Discord](https://discord.com/invite/qeRsjRdRHf)
- WeChat: See QR code in README

Sources: [README.md:80-94]()