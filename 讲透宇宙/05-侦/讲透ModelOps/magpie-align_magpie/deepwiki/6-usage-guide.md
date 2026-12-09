<!-- source: DeepWiki mcp.deepwiki.com · repo magpie-align/magpie · page 6 Usage Guide · fetched 2026-11-28 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides comprehensive instructions for using Magpie to generate high-quality alignment data for language models. It covers the complete workflow from installation to data generation, processing, filtering, and preparation for fine-tuning. For information about available datasets, see [Available Datasets](#5).

## Overall Workflow

**Magpie Data Generation Pipeline**
```mermaid
flowchart TD
    A["Configuration Setup"] --> B["Instruction Generation"]
    B -->|"gen_ins.py"| C["Response Generation"]
    C -->|"gen_res.py"| D["Raw Dataset"]
    D --> E1["Data Tagging"]
    D --> E2["Multi-turn Extension"]
    E1 -->|"unitag.py"| F["Tagged Dataset"]
    E2 -->|"magpie-multi-turn.sh"| G["Multi-turn Dataset"]
    F --> H["Data Concatenation"]
    G --> H
    H -->|"data_concatenation.ipynb"| I["Combined Dataset"]
    I --> J["Duplicate Removal"]
    J -->|"gen_dis.py"| K["Deduplicated Dataset"]
    K --> L["Custom Filtering"]
    L -->|"data_filter.ipynb"| M["Final SFT Dataset"]
    M --> N["Fine-tuning"]
    M --> O["Preference Data Generation"]
    O -->|"gen_po_multi_res.py"| P["DPO Dataset"]
```

Sources: [README.md:100-148]()

## Prerequisites

Before using Magpie, ensure you have:

1. A CUDA-compatible GPU (RTX 4090 or better recommended for 8B models, A100s for larger models)
2. Hugging Face account with access to the desired models (Llama-3, Qwen2, Phi-3, etc.)
3. Python 3.10 or later

## Installation

1. Clone the repository and set up the environment:

```bash
git clone https://github.com/magpie-align/magpie.git
cd magpie
conda create -n magpie python=3.10 -y
conda activate magpie
pip install -r requirements.txt
```

2. Login to Hugging Face to access licensed models:

```bash
huggingface-cli login
# Enter your HF token when prompted
```

Sources: [README.md:71-90]()

## Core Components

**Magpie System Architecture**
```mermaid
graph LR
    subgraph "Shell Scripts"
        magpie["magpie.sh"]
        mturn["magpie-multi-turn.sh"]
        unitagsh["unitag.sh"]
        posh["magpie_example_po.sh"]
    end
    
    subgraph "Python Core"
        gins["gen_ins.py"]
        gres["gen_res.py"]
        gdis["gen_dis.py"]
        unitag["unitag.py"]
        strutils["str_utils.py"]
        gpo["gen_po_multi_res.py"]
        gpor["gen_po_rewards.py"]
    end
    
    subgraph "Notebooks"
        concat["data_concatenation.ipynb"]
        filter["data_filter.ipynb"]
        poproc["process_po.ipynb"]
        demo["demo.ipynb"]
    end
    
    magpie --> gins
    magpie --> gres
    mturn --> gins
    mturn --> gres
    unitagsh --> unitag
    posh --> gpo
    posh --> gpor
    
    gins <--> strutils
    gres <--> strutils
    gdis <--> strutils
```

Sources: [README.md:71-150]()

## Basic Usage

### Quick Start with Jupyter Notebook

For a quick introduction, Magpie provides a demo notebook that demonstrates the core functionality:

```bash
# Open the demo notebook
jupyter notebook demo.ipynb
```

Alternatively, you can run the demo in Google Colab using the badge in the README.

Sources: [README.md:91-98]()

### Batched SFT Data Generation

This is the main workflow for generating instruction-response pairs for supervised fine-tuning:

1. Navigate to the scripts directory:
   ```bash
   cd scripts
   ```

2. Run the data generation script:
   ```bash
   bash magpie.sh
   ```

This will generate both instructions and responses in the data folder. The default script uses Llama-3-8B-Instruct, but Magpie provides scripts for other models in the `scripts` directory.

**Model-Specific Scripts:**

| Model Family | Script Examples |
|--------------|-----------------|
| Llama 3.3    | [magpie-llama3.3-70b.sh]() |
| Llama 3.1    | [magpie-llama3.1-8b.sh](), [magpie-llama3.1-70b.sh]() |
| Llama 3      | [magpie-llama3-8b.sh](), [magpie-llama3-70b.sh]() |
| Qwen2.5      | [magpie-qwen2.5-3b.sh]() through [magpie-qwen2.5-72b.sh]() |
| Qwen2        | [magpie-qwen2-7b.sh](), [magpie-qwen2-72b.sh]() |
| Phi 3        | [magpie-phi3mini.sh](), [magpie-phi3small.sh](), [magpie-phi3medium.sh]() |
| Gemma-2      | [magpie-gemma2-9b.sh](), [magpie-gemma2-27b.sh]() |

Sources: [README.md:100-108]()

## Data Processing Pipeline

### Extending to Multi-turn Conversations (Optional)

After generating basic instruction-response pairs, you can extend them to multi-turn conversations:

```bash
bash magpie-multi-turn.sh path/to/your_ins_res.json
```

Where `your_ins_res.json` is the single-turn instruction-response pairs generated previously.

Sources: [README.md:110-115]()

### Data Tagging

Tagging adds metadata to your instruction-response pairs, including quality, difficulty, task category, safety information, reward potential, and language:

1. To tag all attributes:
   ```bash
   cd scripts
   bash unitag.sh path/to/your_ins_res.json all
   ```

2. To tag specific attributes (e.g., safety) on a specific device:
   ```bash
   bash unitag.sh path/to/your_ins_res.json safety 0
   ```

**Tagging Process Diagram**
```mermaid
flowchart LR
    A["Raw Dataset"] --> B["unitag.sh"]
    B --> C["unitag.py"]
    
    C --> D1["Quality Rating"]
    C --> D2["Difficulty Level"]
    C --> D3["Task Category"]
    C --> D4["Safety Evaluation"]
    C --> D5["Reward Scoring"]
    C --> D6["Language Detection"]
    
    D1 & D2 & D3 & D4 & D5 & D6 --> E["Tagged Dataset"]
```

Sources: [README.md:118-128]()

### Data Concatenation and Format Conversion

If you've generated multiple datasets with different configurations, you can combine them:

1. Use the provided notebook `data_sft/data_concatenation.ipynb` to:
   - Combine multiple dataset files
   - Convert to ShareGPT format (compatible with Axolotl for fine-tuning)

Sources: [README.md:129-131]()

### Removing Duplicates

To detect and remove redundant examples:

```bash
cd exp
python gen_dis.py --input_file path/to/your_sharegpt.jsonl
```

This script builds a FAISS index to calculate minimum distances between instructions and identifies duplicates.

Sources: [README.md:132-139]()

### Custom Filtering

Apply filtering based on quality scores, difficulty, task categories, or other metadata:

1. Use the notebook `data_sft/data_filter.ipynb` to design and apply custom filters
2. Adjust filtering parameters based on your specific requirements

**Filtering Pipeline**
```mermaid
flowchart TD
    A["Tagged Dataset"] --> B["FAISS Index"]
    B --> C["Distance Calculation"]
    C --> D["Deduplicated Dataset"]
    D --> E["Quality Filter"]
    E --> F["Task Filter"]
    F --> G["Difficulty Filter"]
    G --> H["Safety Filter"]
    H --> I["Final Filtered Dataset"]
```

Sources: [README.md:140-142]()

## Preference Optimization Data Generation

To generate data for Direct Preference Optimization (DPO) fine-tuning:

1. Prepare filtered instructions (see example at `data_po/example_instructions.jsonl`)
2. Generate multiple responses and compute rewards:
   ```bash
   cd scripts
   bash magpie_example_po.sh
   ```
3. Process the data and prepare it for upload using `data_po/process_po.ipynb`

This process creates preference pairs (chosen vs. rejected responses) that can be used for DPO training.

Sources: [README.md:143-148]()

## Using the Generated Data

### Fine-tuning Models

Refer to the recipes directory for fine-tuning instructions:

1. Navigate to `recipes/` for model-specific fine-tuning recipes
2. Follow the instructions provided there for SFT and DPO fine-tuning

**Data Flow for Model Training**
```mermaid
flowchart LR
    A["Filtered SFT Dataset"] --> B1["SFT Training"]
    A --> B2["PO Data Generation"]
    B2 --> C["DPO Dataset"]
    C --> D["DPO Training"]
    
    B1 --> E["Base SFT Model"]
    E --> D
    D --> F["Final Aligned Model"]
```

Sources: [README.md:149-150]()

## Advanced Usage

### Memory Considerations

- For 8B models: 24GB VRAM (RTX 4090) is sufficient
- For larger models (>8B): Consider using multiple A100 GPUs
- For limited GPU memory: Implement quantization using vLLM's FP8 implementation

### Model-Specific Considerations

Some models require special handling:

- Llama 3.1: Apply a logits processor to suppress markdown
- Gemma-2: Apply a filter before generating responses

See the [model support table in README](README.md:37-56) for detailed information on which models work well with Magpie.

Sources: [README.md:52-56]()

This Usage Guide provides a comprehensive overview of the Magpie system's functionality and workflow. By following these instructions, you can generate high-quality alignment data for various language models and prepare it for fine-tuning.

---

