<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenDelta · page 4 Saving, Loading & Sharing Models · fetched 2026-11-19 -->

# Saving, Loading & Sharing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/notes/deltacenter.md](docs/source/notes/deltacenter.md)
- [docs/source/notes/update.md](docs/source/notes/update.md)
- [opendelta/delta_configs.py](opendelta/delta_configs.py)
- [opendelta/utils/delta_hub.py](opendelta/utils/delta_hub.py)
- [opendelta/utils/saving_loading_utils.py](opendelta/utils/saving_loading_utils.py)

</details>



This page documents how to save, load, and share delta-tuned models in OpenDelta. Delta tuning allows you to add or modify a small number of parameters to a pre-trained model while keeping most parameters frozen. This page explains how to persist these delta parameters, reload them, and share them with others through the Delta Center.

## Overview of Model Persistence in OpenDelta

OpenDelta provides a mechanism to save only the modified parameters (deltas) rather than the entire backbone model, resulting in significantly smaller files. This is especially beneficial when working with large pre-trained models where delta tuning might modify less than 1% of the parameters.

```mermaid
flowchart TD
    A["Pre-trained Backbone Model\n(e.g., T5-large)"] --> B["Apply Delta Tuning\n(e.g., LoRA, Adapter)"]
    B --> C["Train Only Delta Parameters"]
    C --> D["Save Only Delta Parameters\n(Small File Size)"]
    D --> E1["Local Storage"]
    D --> E2["Delta Center\n(Sharing Platform)"]
    E1 --> F["Load Delta Parameters"]
    E2 --> F
    F --> G["Apply to Fresh Backbone Model"]
```

Sources: [opendelta/utils/saving_loading_utils.py:89-353]()/[README.md:96-106]()

## Saving Delta Models

### Basic Usage

After training a delta model, you can save it using the `save_finetuned` method:

```python
# Save the delta model to a local directory
delta_model.save_finetuned("./path/to/save/directory")
```

This saves only the delta parameters, not the entire backbone model, resulting in a much smaller file size than saving the full model.

### What Gets Saved

When saving a delta model, the following components are stored:

1. **Model State Dict**: Only the parameters of the delta modules (and any other unfrozen parameters)
2. **Configuration**: Delta model configuration (delta type, modified modules, etc.)
3. **Backbone Information**: Reference to the backbone model class and checksum

```mermaid
flowchart LR
    subgraph "Saving Process"
        A["Delta Model"] --> B["Extract Delta\nParameters"]
        A --> C["Create Configuration"]
        B --> D["Save State Dict\n(pytorch_model.bin)"]
        C --> E["Save Configuration\n(config.json)"]
    end
```

Sources: [opendelta/utils/saving_loading_utils.py:99-201]()/[opendelta/delta_configs.py:122-148]()

### Configuration Management

The configuration stored with a delta model includes critical information:

| Configuration Field | Description |
|---------------------|-------------|
| `delta_type` | Type of delta tuning (e.g., lora, adapter) |
| `modified_modules` | Which modules in the backbone were modified |
| `backbone_class` | Class name of the backbone model |
| `backbone_hash` | Hash of the backbone model for compatibility checking |
| `backbone_checkpoint_name` | Identifier of the specific backbone checkpoint |

This configuration is saved as `config.json` in the same directory as the model weights.

Sources: [opendelta/delta_configs.py:20-87]()/[opendelta/utils/saving_loading_utils.py:91-97]()

### Storage Considerations

OpenDelta automatically calculates the size of the saved delta model:

```python
# The output will show the size of the saved delta model
delta_model.save_finetuned("./my_model")
# >>> The state dict size is 1.443 MB
```

This provides a clear indication of the storage efficiency compared to saving the entire model (which might be several gigabytes).

Sources: [opendelta/utils/saving_loading_utils.py:202-211]()/[README.md:95-100]()

## Loading Delta Models

### Basic Usage

To load a previously saved delta model:

```python
from opendelta import AutoDeltaModel
from transformers import AutoModelForSeq2SeqLM

# Load the backbone model first
backbone_model = AutoModelForSeq2SeqLM.from_pretrained("t5-large")

# Load the delta model and apply it to the backbone
delta_model = AutoDeltaModel.from_finetuned("./path/to/saved/delta", backbone_model=backbone_model)

# Optionally freeze all parameters except the delta
delta_model.freeze_module()
```

### Loading Process

```mermaid
flowchart TD
    A["AutoDeltaModel.from_finetuned()"] --> B["Load Configuration"]
    B --> C["Create Delta Model Instance"]
    C --> D["Load State Dict"]
    D --> E["Apply Delta to Backbone"]
    E --> F["Verify Compatibility"]
    F --> G["Return Delta Model"]
```

Sources: [opendelta/utils/saving_loading_utils.py:239-353]()/[README.md:103-108]()

### Compatibility Verification

OpenDelta verifies the compatibility between the saved delta model and the provided backbone model using a hash-based mechanism:

1. When saving, a hash of the backbone model is stored
2. When loading, the hash of the current backbone is compared to the stored hash
3. If they don't match, a warning is issued but loading continues

This helps ensure that delta models are used with compatible backbone models.

Sources: [opendelta/utils/saving_loading_utils.py:333-347]()

## Sharing Models with Delta Center

Delta Center is OpenDelta's platform for sharing and discovering pre-trained delta models.

### Pushing Models to Delta Center

To share your delta model with the community:

```python
# Save and push to Delta Center
delta_model.save_finetuned(
    "./my_model",
    push_to_dc=True,
    center_args={
        "name": "MyModelName",
        "train_tasks": ["text_classification"],
        "test_performance": 0.92,
        "test_metrics": "accuracy"
    }
)
```

You can also save locally first and push later:

```python
# Save locally with delayed push
delta_model.save_finetuned(
    "./my_model",
    push_to_dc=True,
    delay_push=True
)
# Later push using DeltaCenter command line
# python -m DeltaCenter upload /path/to/my_model
```

Sources: [opendelta/utils/saving_loading_utils.py:149-201]()/[README.md:94-108]()

### Metadata Configuration

When sharing models to Delta Center, you can provide metadata to help others discover and use your model:

| Metadata Field | Description |
|----------------|-------------|
| `name` | Name of the delta model checkpoint |
| `backbone_model` | Backbone model identifier |
| `delta_type` | Type of delta tuning used |
| `train_tasks` | Task(s) the delta was trained on |
| `train_datasets` | Dataset(s) used for training |
| `test_performance` | Performance metrics |
| `usage` | Example code for using the model |

Sources: [opendelta/utils/saving_loading_utils.py:24-86]()/[opendelta/utils/saving_loading_utils.py:356-400]()

### Downloading from Delta Center

To use a model from Delta Center:

```python
from opendelta import AutoDeltaModel
from transformers import AutoModelForSeq2SeqLM

backbone_model = AutoModelForSeq2SeqLM.from_pretrained("t5-large")

# Load directly from Delta Center by providing the model identifier
delta_model = AutoDeltaModel.from_finetuned(
    "thunlp/Spelling_Correction_T5_LRAdapter_demo",
    backbone_model=backbone_model
)
```

The model will be automatically downloaded from Delta Center and applied to your backbone model.

```mermaid
flowchart LR
    A["from_finetuned()\nwith Remote ID"] --> B{"Check if\nModel Exists\nLocally"}
    B -->|"Yes"| C["Load from\nLocal Cache"]
    B -->|"No"| D["Download from\nDelta Center"]
    D --> E["Cache Model\nLocally"]
    E --> C
    C --> F["Apply to\nBackbone Model"]
```

Sources: [opendelta/utils/saving_loading_utils.py:279-307]()/[opendelta/delta_configs.py:240-247]()/[docs/source/notes/deltacenter.md:1-33]()

## Advanced Usage

### Detaching Delta Models

You can temporarily remove the effect of a delta model from the backbone:

```python
# Detach the delta model
delta_model.detach()

# The backbone model returns to its original behavior

# Later, you can reattach the delta model
delta_model.attach()
```

This is useful for comparing the performance of the model with and without the delta tuning.

Sources: [README.md:110-113]()

### Custom Save and Load Functions

OpenDelta allows customizing the save and load functions:

```python
# Custom save function
delta_model.save_finetuned(
    "./my_model",
    save_function=custom_save_function
)

# Custom load
delta_model = AutoDeltaModel.from_finetuned(
    "./my_model",
    backbone_model=model,
    state_dict=custom_state_dict
)
```

This flexibility enables integration with custom serialization methods or distributed training frameworks.

Sources: [opendelta/utils/saving_loading_utils.py:99-105]()/[opendelta/utils/saving_loading_utils.py:239-250]()

### Direct Checkpoint Management

For more direct control, OpenDelta provides simplified methods to save and load just the checkpoint:

```python
# Save just the checkpoint
delta_model.save_checkpoint("./checkpoint_path")

# Load just the checkpoint
delta_model.load_checkpoint("./checkpoint_path")
```

These methods are useful for scenarios like saving intermediate checkpoints during training.

Sources: [opendelta/utils/saving_loading_utils.py:226-237]()

## Use Cases and Examples

### Space-Efficient Multitask Serving

Delta tuning allows serving multiple specialized versions of a large model with minimal storage overhead:

1. Store one copy of the large backbone model
2. Store multiple small delta models for different tasks
3. Apply the appropriate delta model based on the requested task

This approach is orders of magnitude more efficient than storing complete copies of the backbone model for each task.

Sources: [README.md:39]()

### Collaborative Model Development

Delta Center facilitates collaborative model development:

1. Team members share a common backbone model
2. Each researcher develops specialized delta modules
3. Delta modules are shared via Delta Center
4. Others can easily apply these modules to their own backbone model

This simplifies collaboration without requiring the transfer of large model files.

Sources: [docs/source/notes/deltacenter.md:1-33]()

---

