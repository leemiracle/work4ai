<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenDelta · page 6 Examples & Tutorials · fetched 2026-11-19 -->

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/examples.md](docs/source/notes/examples.md)
- [docs/source/notes/installation.md](docs/source/notes/installation.md)
- [docs/source/notes/keyfeature.md](docs/source/notes/keyfeature.md)
- [docs/source/notes/quickstart.md](docs/source/notes/quickstart.md)
- [docs/source/notes/unifyname.md](docs/source/notes/unifyname.md)
- [docs/source/notes/withaccelerate.md](docs/source/notes/withaccelerate.md)
- [docs/source/notes/withbmtrain.md](docs/source/notes/withbmtrain.md)
- [examples/examples_prompt/README.md](examples/examples_prompt/README.md)
- [examples/examples_prompt/configs/gen_albert.py](examples/examples_prompt/configs/gen_albert.py)
- [examples/examples_prompt/configs/gen_gpt.py](examples/examples_prompt/configs/gen_gpt.py)
- [examples/examples_prompt/configs/gen_roberta.py](examples/examples_prompt/configs/gen_roberta.py)
- [examples/tutorial/0_regex.py](examples/tutorial/0_regex.py)
- [examples/tutorial/README.md](examples/tutorial/README.md)
- [opendelta/utils/name_based_addressing.py](opendelta/utils/name_based_addressing.py)

</details>



This page provides practical examples and tutorials for using OpenDelta to efficiently fine-tune pre-trained language models with delta tuning methods. These examples demonstrate how to implement various delta tuning approaches, integrate with other frameworks, and apply OpenDelta to specific NLP tasks. For installation instructions, see [Installation & Setup](#1.2).

## 1. Basic Usage Examples

OpenDelta is designed for easy adoption with minimal changes to existing code. The following examples demonstrate the basic usage patterns for applying delta tuning to pre-trained models.

### 1.1 Minimal Example

Here's a minimal example showing how to add delta tuning to an existing fine-tuning workflow:

```python
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained("bert-large-cased")

# Add OpenDelta
from opendelta import AdapterModel
delta_model = AdapterModel(model)
delta_model.freeze_module(exclude=["deltas", "classifier"])

# Fine-tuning stays the same
training_dataloader = get_dataloader()
optimizer, loss_function = get_optimizer_loss_function()
for batch in training_dataloader:
    optimizer.zero_grad()
    targets = batch.pop('labels')
    outputs = model(**batch).logits
    loss = loss_function(outputs, targets)
    loss.backward()
    optimizer.step()

# Save only the delta parameters
delta_model.save_finetuned("finetuned_bert")
```

Sources: [docs/source/notes/quickstart.md:1-27]()

### 1.2 Using Regular Expressions with Module Addressing

OpenDelta uses name-based addressing to target specific modules within the backbone model. You can use regular expressions to select modules:

```python
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained("roberta-base")

from opendelta import LoraModel
import re
# Using regex to select output dense layers in multiple transformer blocks
delta_model = LoraModel(backbone_model=model, 
                       modified_modules=['[r](\d)+\.output.dense', 'attention.output.dense'])
```

This example demonstrates how to use regex to select output dense layers across multiple transformer blocks.

Sources: [examples/tutorial/0_regex.py:1-15](), [opendelta/utils/name_based_addressing.py:1-46]()

## 2. Interactive Module Selection

OpenDelta provides tools for interactively visualizing and selecting modules to modify. This helps in understanding the model structure and selecting the appropriate modules for delta tuning.

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Visualization Tool"]
    B --> C["Interactive Module Selection"]
    C --> D["Delta Model Application"]
    D --> E["Modified Model"]
    
    B -- "display structure" --> F["module hierarchical view"]
    F -- "select modules" --> C
```

To use interactive module selection, run the following in a terminal with port forwarding (VSCode terminal is recommended):

```python
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained("roberta-base")

# Visualize before modification
from bigmodelvis import Visualization
Visualization(model).structure_graph()

# Apply delta tuning with interactive selection
from opendelta import LoraModel
delta_model = LoraModel(backbone_model=model)
```

Sources: [examples/tutorial/README.md:5-7]()

## 3. Integration with Other Frameworks

### 3.1 Integration with OpenPrompt

OpenDelta can be seamlessly integrated with OpenPrompt for prompt-based learning:

```mermaid
sequenceDiagram
    participant User
    participant BackboneModel
    participant DeltaModel
    participant PromptTemplate
    participant PromptModel
    
    User->>BackboneModel: Load pre-trained model
    User->>DeltaModel: Apply delta tuning
    User->>PromptTemplate: Define prompt template
    User->>PromptModel: Combine model + prompt
    PromptModel->>BackboneModel: Forward pass through backbone
    Note over BackboneModel: Only delta parameters updated
```

Prerequisites:
```bash
pip install openprompt
```

Example usage with OpenPrompt:

```python
from transformers import AutoModelForSequenceClassification
from opendelta import AdapterModel
from openprompt import PromptForClassification

# Load backbone model
model = AutoModelForSequenceClassification.from_pretrained("bert-base-cased")

# Apply delta tuning
delta_model = AdapterModel(model)
delta_model.freeze_module(exclude=["deltas"])

# Use with OpenPrompt
prompt_model = PromptForClassification(
    template=template,
    model=model,
    tokenizer=tokenizer
)
```

Sources: [examples/tutorial/README.md:9-16]()

### 3.2 Integration with BMTrain for Distributed Training

For large-scale models, OpenDelta supports integration with BMTrain for efficient distributed training:

```mermaid
flowchart LR
    A["OpenDelta"] --> B["BMTrain Backend"]
    B --> C["Distributed Training"]
    C --> D["Multiple GPUs"]
    A --> E["Delta Methods"]
    E --> F["LoRA/Adapter/etc."]
    F --> B
```

To use OpenDelta with BMTrain, simply specify `backend='bmt'` when initializing the delta model:

```python
from opendelta import LoraModel, AdapterModel
from transformers import AutoModelForSequenceClassification

model = AutoModelForSequenceClassification.from_pretrained("bert-base-cased")
delta_model = AdapterModel(model, backend='bmt')
```

For a complete example of using BMTrain with OpenDelta:

1. Install BMTrain:
```bash
pip install git+https://github.com/OpenBMB/BMTrain.git
```

2. Run with distributed training script:
```bash
bash examples/tutorial/2_with_bmtrain.sh
```

Sources: [examples/tutorial/README.md:18-36](), [docs/source/notes/withbmtrain.md:1-13]()

## 4. Task-Specific Examples

OpenDelta provides various examples for different NLP tasks, particularly focusing on classification tasks from benchmarks like SuperGLUE and GLUE.

### 4.1 Text Classification with Different Delta Methods

The following table summarizes the supported delta tuning methods for different pre-trained models in the examples:

| Model | LoRA | BitFit | Adapter | Low-Rank Adapter | Prefix Tuning | Soft Prompt |
|-------|------|--------|---------|-----------------|---------------|-------------|
| T5    | ✓    | ✓      | ✓       | ✓               | ✓             | ✓           |
| GPT-2 | ✓    | ✓      | ✓       | ✓               | ✓             | -           |
| BERT  | ✓    | ✓      | ✓       | ✓               | ✓             | ✓           |
| RoBERTa | ✓  | ✓      | ✓       | ✓               | ✓             | ✓           |

Sources: [docs/source/notes/examples.md:1-15]()

### 4.2 Configuration Examples for Different Models

The repository includes configuration generators for different models and delta methods. Here's how to use them:

```python
# Generate configurations for RoBERTa with adapter tuning
python configs/gen_roberta.py --job adapter_roberta-base

# Run training with generated config
python src/run.py configs/adapter_roberta-base/superglue-cb.json \
    --model_name_or_path path/to/roberta-base \
    --tokenizer_name path/to/roberta-base \
    --bottleneck_dim 24
```

Example configurations include:
- Learning rates optimized for each delta method
- Task-specific settings for various benchmarks
- Default configurations for model-delta combinations

Sources: [examples/examples_prompt/configs/gen_roberta.py:1-164]()

## 5. Practical Workflows

### 5.1 Training Workflow

```mermaid
flowchart TD
    A["Load Backbone Model"] --> B["Apply Delta Method"]
    B --> C["Freeze Non-Delta Parameters"]
    C --> D["Fine-tune Model"]
    D --> E["Save Delta Parameters"]
    E --> F["Push to Delta Center (Optional)"]
    
    B -- "Choose Method" --> G["LoRA"]
    B -- "Choose Method" --> H["Adapter"]
    B -- "Choose Method" --> I["Prefix"]
    B -- "Choose Method" --> J["BitFit"]
```

### 5.2 Offline Training Example

For users working in environments with limited internet connectivity, OpenDelta supports offline training:

```bash
# Generate configuration
python configs/gen_t5.py --job adapter_t5-base

# Set environment to offline mode
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1

# Run training with local files
python src/run.py configs/adapter_t5-base/superglue-cb.json \
  --model_name_or_path /path/to/t5-base \
  --tokenizer_name /path/to/t5-base \
  --datasets_saved_path /path/to/datasets \
  --finetuned_delta_path /path/to/delta_checkpoints/ \
  --bottleneck_dim 24
```

Sources: [examples/examples_prompt/README.md:15-36]()

### 5.3 Testing Pre-trained Deltas

You can also test pre-trained delta models without retraining:

```bash
export DELTACENTER_OFFLINE=0
python src/test.py configs/adapter_t5-base/superglue-cb.json \
  --model_name_or_path /path/to/t5-base \
  --tokenizer_name /path/to/t5-base \
  --datasets_saved_path /path/to/datasets \
  --finetuned_delta_path thunlp/t5-base_adapter_superglue-cb_XXXX \
  --delta_cache_dir "./delta_checkpoints/"
```

Sources: [examples/examples_prompt/README.md:38-59]()

## 6. Advanced Examples

### 6.1 Using Name-based Module Addressing

OpenDelta uses a sophisticated name-based addressing system to target specific modules within the backbone model. This example demonstrates how to use common structure mapping:

```mermaid
flowchart LR
    A["Original Module Names"] --> B["Common Structure Map"]
    B --> C["Unified Module Names"]
    C --> D["Delta Application"]
    
    subgraph "Example: BERT Structure"
        E["bert.encoder.layer.0.attention.self.query"] --> F["encoder.block.0.attn.q"]
        G["bert.encoder.layer.0.output.dense"] --> H["encoder.block.0.ff.w2"]
    end
```

The common structure mapping provides a consistent way to address modules across different model architectures.

Sources: [docs/source/notes/unifyname.md:1-81]()

### 6.2 Regex-Based Module Selection Examples

For more advanced module selection, you can use regex patterns:

- Select all output dense layers in attention blocks: `'[r](\d)+\.attention\.output\.dense'`
- Select first 5 layers only: `'[r][0-5]\.output\.dense'`
- Select all query and key projection layers: `['attention.self.query', 'attention.self.key']`

Sources: [examples/tutorial/0_regex.py:10-12](), [opendelta/utils/name_based_addressing.py:31-44]()

## 7. Example Repository Structure

The examples in OpenDelta are organized as follows:

```mermaid
flowchart TD
    A["examples/"] --> B["tutorial/"]
    A --> C["examples_prompt/"]
    
    B --> B1["0_basic.py: Basic usage examples"]
    B --> B2["1_interactive/: Interactive module selection"]
    B --> B3["1_with_openprompt.py: OpenPrompt integration"]
    B --> B4["2_with_bmtrain.py: BMTrain integration"]
    
    C --> C1["src/: Core implementation"]
    C --> C2["configs/: Configuration generators"]
    C --> C3["configs/gen_roberta.py: RoBERTa configs"]
    C --> C4["configs/gen_t5.py: T5 configs"]
    C --> C5["configs/gen_gpt.py: GPT configs"]
```

Sources: [examples/tutorial/README.md:1-37](), [examples/examples_prompt/README.md:1-59]()

By following these examples and tutorials, you can effectively implement parameter-efficient fine-tuning for various pre-trained models using OpenDelta. For more advanced features and detailed API documentation, please refer to the core components documentation [Core Components](#2).

---

