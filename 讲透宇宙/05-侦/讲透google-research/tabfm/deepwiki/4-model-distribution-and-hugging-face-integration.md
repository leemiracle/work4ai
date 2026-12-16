<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tabfm · page 4 Model Distribution and Hugging Face Integration · fetched 2026-11-24 -->

# Model Distribution and Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/hugging_face/convert_and_upload.py](tabfm/src/hugging_face/convert_and_upload.py)
- [tabfm/src/hugging_face/torch_convert.py](tabfm/src/hugging_face/torch_convert.py)
- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)
- [tabfm/src/pytorch/tabfm_v1_0_0.py](tabfm/src/pytorch/tabfm_v1_0_0.py)

</details>



TabFM distributes pre-trained weights for both JAX and PyTorch backends via the Hugging Face Hub. This page details the hosting structure, the automated conversion pipeline from JAX to PyTorch, and the parity verification mechanisms that ensure cross-framework consistency.

## Hugging Face Repositories

TabFM maintains two distinct repositories on Hugging Face to serve the different backend implementations. Each repository contains weights for both "classification" and "regression" model types.

| Backend | Repository ID (`HF_REPO_ID`) | Primary Format |
| :--- | :--- | :--- |
| **JAX** | `google/tabfm-1.0.0-jax` | Orbax Checkpoint |
| **PyTorch** | `google/tabfm-1.0.0-pytorch` | `pytorch_model.bin` |

### Repository Structure
The repositories are organized by task type. For example, the PyTorch repository contains:
- `config.json`: Root metadata describing the model version and framework [[tabfm/src/hugging_face/convert_and_upload.py:213-217]().]
- `classification/pytorch_model.bin`: State dict for the classification model [[tabfm/src/hugging_face/convert_and_upload.py:163-165]().]
- `classification/config.json`: Architecture parameters for the classification variant [[tabfm/src/hugging_face/convert_and_upload.py:167-176]().]
- `regression/pytorch_model.bin`: State dict for the regression model [[tabfm/src/hugging_face/convert_and_upload.py:163-165]().]

**Sources:**
- [tabfm/src/jax/tabfm_v1_0_0.py:34-34]()
- [tabfm/src/pytorch/tabfm_v1_0_0.py:24-24]()
- [tabfm/src/hugging_face/convert_and_upload.py:160-178]()

---

## Weight Conversion Pipeline

The conversion pipeline transforms JAX/Flax parameters (stored as Orbax checkpoints) into PyTorch state dicts. This process is handled by the `convert_and_upload.py` CLI tool.

### Conversion Logic Flow
The conversion follows a strict mapping process to bridge the differences between JAX's functional parameter trees and PyTorch's object-oriented `nn.Module` state.

### Code Entity Relationship: Conversion Process
The following diagram maps the high-level conversion steps to the specific functions in `torch_convert.py` and `convert_and_upload.py`.

```mermaid
graph TD
    subgraph "Input Space (JAX)"
        A["Orbax Checkpoint"] --> B["tabfm_v1_0_0.load()"]
        B --> C["jax_params()"]
    end

    subgraph "Mapping Logic (torch_convert.py)"
        C -- "Flat Dict" --> D["to_jax_name()"]
        D -- "Remapped Keys" --> E["convert()"]
    end

    subgraph "Verification & Output"
        E -- "State Dict" --> F["torch_model.load_state_dict()"]
        F --> G["verify_parity()"]
        G -- "Max Diff < 1e-4" --> H["save_checkpoint()"]
    end

    style C font-family:monospace
    style D font-family:monospace
    style E font-family:monospace
    style G font-family:monospace
```
**Sources:**
- [tabfm/src/hugging_face/convert_and_upload.py:82-124]()
- [tabfm/src/hugging_face/torch_convert.py:22-82]()

### Key Transformation Functions

1.  **`jax_params(m)`**: Flattens the JAX `nnx.state` into a flat dictionary where keys are string paths (e.g., `icl_predictor.blocks.0.attn.q_proj.kernel`) [[tabfm/src/hugging_face/torch_convert.py:22-25]().]
2.  **`to_jax_name(tkey)`**: Maps PyTorch keys to JAX equivalents.
    *   **MLP Layer Alignment**: PyTorch `layers.k` (consecutive Linears) maps to JAX `layers.2k` because JAX includes activation modules in the child list [[tabfm/src/hugging_face/torch_convert.py:38-41]().]
    *   **Vmap Unstacking**: Identifies indices for weights that were vectorized in JAX (e.g., transformer blocks) [[tabfm/src/hugging_face/torch_convert.py:32-35]().]
3.  **`convert(jax_p, torch_model)`**: Performs the actual tensor transfer.
    *   **Kernel Transposition**: JAX `Linear` kernels are stored as `[in, out]`, while PyTorch expects `[out, in]`. The converter automatically transposes 2D kernels [[tabfm/src/hugging_face/torch_convert.py:76-77]().]
    *   **Bias Handling**: If JAX weights lack a bias (due to `use_bias=False`), the converter initializes PyTorch biases to zero [[tabfm/src/hugging_face/torch_convert.py:69-72]().]

**Sources:**
- [tabfm/src/hugging_face/torch_convert.py:22-82]()

---

## Parity Verification

To ensure the PyTorch port is numerically faithful to the JAX original, a parity check is performed during conversion using `verify_parity()`.

### Verification Mechanism
1.  **Input Synchronization**: Identical random tensors for features (`x`), targets (`y`), and training sizes (`ts`) are generated using a fixed-seed `numpy.random.default_rng(0)` [[tabfm/src/hugging_face/convert_and_upload.py:133-142]().]
2.  **Forward Pass**: Both models execute a forward pass in `eval` mode [[tabfm/src/hugging_face/convert_and_upload.py:114-118]().]
3.  **Comparison**: The maximum absolute difference between JAX and PyTorch outputs is calculated.
    *   **Threshold**: The conversion is only considered successful if the `max_diff` is less than `1e-4` [[tabfm/src/hugging_face/convert_and_upload.py:120-121]().]

### Data Flow: Parity Check
This diagram illustrates how data flows through both backend implementations to validate the conversion.

```mermaid
graph LR
    Input["Random Inputs (NumPy)"] --> JAX_In["jnp.asarray()"]
    Input --> PT_In["torch.tensor()"]
    
    subgraph "JAX Backend"
        JAX_In --> JModel["TabFM (JAX)"]
        JModel --> JOut["jout (NumPy)"]
    end
    
    subgraph "PyTorch Backend"
        PT_In --> PModel["TabFM (PyTorch)"]
        PModel --> POut["tout (NumPy)"]
    end
    
    JOut --> Diff["np.abs(jout - tout)"]
    POut --> Diff
    Diff --> Result{"max_diff < 1e-4?"}
```
**Sources:**
- [tabfm/src/hugging_face/convert_and_upload.py:131-151]()
- [tabfm/src/hugging_face/torch_convert.py:112-118]()

---

## Automated CLI Tool: `convert_and_upload.py`

The `convert_and_upload.py` script automates the end-to-end workflow of downloading JAX weights, converting them, verifying parity, and uploading to Hugging Face.

### Command Line Arguments
| Flag | Description |
| :--- | :--- |
| `--model_type` | `classification`, `regression`, or `all` [[tabfm/src/hugging_face/convert_and_upload.py:51-56]().] |
| `--output_dir` | Local path to save the `.bin` files [[tabfm/src/hugging_face/convert_and_upload.py:57-62]().] |
| `--repo_id` | Target HF repository (e.g., `google/tabfm-1.0.0-pytorch`) [[tabfm/src/hugging_face/convert_and_upload.py:63-68]().] |
| `--checkpoint_path` | Local JAX checkpoint path (if not downloading from HF) [[tabfm/src/hugging_face/convert_and_upload.py:75-79]().] |

### Execution Logic
1.  **Environment Setup**: Forces JAX to CPU mode (`JAX_PLATFORMS=cpu`) to ensure the converter runs on standard hardware without GPU/TPU requirements [[tabfm/src/hugging_face/convert_and_upload.py:187-187]().]
2.  **Conversion Loop**: Iterates through requested model types, running `convert_model()` for each [[tabfm/src/hugging_face/convert_and_upload.py:196-202]().]
3.  **Hugging Face Upload**: Uses `HfApi.upload_file` and `HfApi.upload_folder` to push weights and JSON configs to the hub [[tabfm/src/hugging_face/convert_and_upload.py:209-232]().]

**Sources:**
- [tabfm/src/hugging_face/convert_and_upload.py:49-80]()
- [tabfm/src/hugging_face/convert_and_upload.py:181-233]()

---

