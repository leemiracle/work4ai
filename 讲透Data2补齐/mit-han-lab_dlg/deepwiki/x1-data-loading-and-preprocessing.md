<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · extra page Data Loading and Preprocessing · fetched 2026-11-22 -->

# Data Loading and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



This document describes how the Deep Leakage from Gradients attack loads and prepares input data for the gradient matching algorithm. It covers dataset initialization, image transformations, data format conversions, and label encoding that occur before the actual gradient computation phase.

**Scope:** This page focuses exclusively on data preparation ([main.py:31-46]()). For information about how these preprocessed data are used to compute original gradients, see [Ground Truth Gradient Computation](#4.1.2). For details on the subsequent optimization process, see [The Optimization Loop](#4.1.3).

---

## Overview of Data Sources

The attack supports two modes of operation, controlled by command-line arguments defined in [main.py:19-24]():

| Mode | Command Line Argument | Data Source | Use Case |
|------|----------------------|-------------|----------|
| **CIFAR-100 Mode** | `--index N` | CIFAR-100 dataset at index N | Demonstration on standard benchmark |
| **Custom Image Mode** | `--image path/to/file` | User-provided image file | Testing on arbitrary images |

The mode selection logic prioritizes custom images: if `args.image` has more than 1 character, the system uses the custom image regardless of the index parameter ([main.py:38-40]()).

**Sources:** [main.py:19-24](), [main.py:38-40]()

---

## Dataset and Transform Initialization

### CIFAR-100 Dataset Setup

The CIFAR-100 dataset is initialized once at the module level ([main.py:31]()):

```python
dst = datasets.CIFAR100("~/.torch", download=True)
```

This creates a `torchvision.datasets.CIFAR100` object that:
- Downloads the dataset to `~/.torch` if not already present
- Provides indexed access to 100-class labeled images
- Returns tuples of `(PIL.Image, label_int)` when indexed

### Transform Objects

Two transform functions are instantiated for bidirectional conversion between PIL images and tensors ([main.py:32-33]()):

| Transform Object | Class | Purpose |
|-----------------|-------|---------|
| `tp` | `transforms.ToTensor()` | Converts PIL Images to PyTorch tensors (shape: [C, H, W], range: [0, 1]) |
| `tt` | `transforms.ToPILImage()` | Converts PyTorch tensors back to PIL Images for visualization |

These transforms are essential because:
- The CIFAR-100 dataset returns PIL Image objects
- The neural network expects tensor inputs
- Visualization functions (`matplotlib`) require PIL Images

**Sources:** [main.py:31-33]()

---

## Data Loading and Format Conversion

### CIFAR-100 Image Loading

The default data loading path retrieves an image from CIFAR-100 by index ([main.py:35-36]()):

```python
img_index = args.index
gt_data = tp(dst[img_index][0]).to(device)
```

**Data Flow:**
1. `dst[img_index]` returns `(PIL.Image, int_label)`
2. `dst[img_index][0]` extracts the PIL Image
3. `tp()` converts to tensor with shape `[C, H, W]` (e.g., `[3, 32, 32]`)
4. `.to(device)` moves tensor to GPU if available

### Custom Image Loading

When a custom image path is provided, the system overrides the CIFAR-100 image ([main.py:38-40]()):

```python
if len(args.image) > 1:
    gt_data = Image.open(args.image)
    gt_data = tp(gt_data).to(device)
```

This path uses PIL's `Image.open()` to load arbitrary image formats (JPEG, PNG, etc.) and applies the same tensor conversion pipeline.

### Batch Dimension Addition

The ground truth data is reshaped to include a batch dimension ([main.py:43]()):

```python
gt_data = gt_data.view(1, *gt_data.size())
```

This transforms the shape from `[C, H, W]` to `[1, C, H, W]`, creating a batch of size 1. This is required because:
- Neural networks expect batched inputs
- Gradient computation functions require consistent batch dimensions
- The attack simulates a single data point being leaked

**Sources:** [main.py:35-43]()

---

## Label Preprocessing

### Label Extraction and Device Placement

The ground truth label undergoes several transformations ([main.py:44-45]()):

```python
gt_label = torch.Tensor([dst[img_index][1]]).long().to(device)
gt_label = gt_label.view(1, )
```

**Transformation Steps:**

| Step | Operation | Input | Output | Purpose |
|------|-----------|-------|--------|---------|
| 1 | `dst[img_index][1]` | Dataset tuple | Python int | Extract class label |
| 2 | `torch.Tensor([...])` | Python int | Float tensor | Convert to tensor |
| 3 | `.long()` | Float tensor | Long tensor | Ensure integer type for cross-entropy |
| 4 | `.to(device)` | CPU tensor | Device tensor | Move to GPU if available |
| 5 | `.view(1, )` | Tensor | Shape `[1]` | Create batch dimension |

### One-Hot Encoding

The integer label is converted to a one-hot encoded vector ([main.py:46]()):

```python
gt_onehot_label = label_to_onehot(gt_label)
```

The `label_to_onehot` function from `utils.py` creates a vector of shape `[1, num_classes]` where:
- The element at index `gt_label[0]` is set to 1.0
- All other elements are 0.0

This one-hot representation is required for the custom cross-entropy loss function used in the attack (see [Utility Functions](#4.3) for details).

**Sources:** [main.py:44-46](), [utils.py]()

---

## Data Flow Diagram

The following diagram illustrates the complete data preprocessing pipeline:

```mermaid
graph TB
    subgraph Input["Input Sources"]
        CIFAR["CIFAR-100 Dataset<br/>dst = datasets.CIFAR100()"]
        CUSTOM["Custom Image File<br/>Image.open(args.image)"]
    end
    
    subgraph CLI["Command Line Interface"]
        INDEX["--index N<br/>args.index"]
        IMAGE_ARG["--image path<br/>args.image"]
    end
    
    subgraph Transforms["Transform Pipeline"]
        TP["ToTensor Transform<br/>tp = transforms.ToTensor()"]
        TT["ToPILImage Transform<br/>tt = transforms.ToPILImage()"]
    end
    
    subgraph Processing["Data Processing"]
        EXTRACT["Extract Image<br/>dst[img_index][0]"]
        CONVERT["Convert to Tensor<br/>tp(image)"]
        DEVICE["Move to Device<br/>.to(device)"]
        RESHAPE["Add Batch Dim<br/>.view(1, *size)"]
    end
    
    subgraph Labels["Label Processing"]
        LABEL_EXT["Extract Label<br/>dst[img_index][1]"]
        LABEL_TENSOR["Create Tensor<br/>torch.Tensor([label]).long()"]
        LABEL_DEVICE["Move to Device<br/>.to(device)"]
        LABEL_RESHAPE["Reshape<br/>.view(1, )"]
        ONEHOT["One-Hot Encode<br/>label_to_onehot()"]
    end
    
    subgraph Output["Preprocessed Data"]
        GT_DATA["gt_data<br/>shape: [1, C, H, W]<br/>dtype: float32"]
        GT_LABEL["gt_label<br/>shape: [1]<br/>dtype: long"]
        GT_ONEHOT["gt_onehot_label<br/>shape: [1, num_classes]<br/>dtype: float32"]
    end
    
    INDEX --> EXTRACT
    IMAGE_ARG --> CUSTOM
    
    CIFAR --> EXTRACT
    CUSTOM --> CONVERT
    EXTRACT --> TP
    TP --> CONVERT
    CONVERT --> DEVICE
    DEVICE --> RESHAPE
    RESHAPE --> GT_DATA
    
    CIFAR --> LABEL_EXT
    LABEL_EXT --> LABEL_TENSOR
    LABEL_TENSOR --> LABEL_DEVICE
    LABEL_DEVICE --> LABEL_RESHAPE
    LABEL_RESHAPE --> GT_LABEL
    GT_LABEL --> ONEHOT
    ONEHOT --> GT_ONEHOT
```

**Sources:** [main.py:31-46]()

---

## Code Entity Reference Map

The following diagram maps preprocessing components to their specific code locations and dependencies:

```mermaid
graph TB
    subgraph External["External Libraries"]
        PIL["PIL.Image<br/>from PIL import Image"]
        TV["torchvision.datasets<br/>torchvision.transforms"]
        TORCH["torch.Tensor<br/>torch operations"]
    end
    
    subgraph MainScript["main.py"]
        PARSER["argparse.ArgumentParser<br/>lines 19-24"]
        DST["dst<br/>line 31<br/>CIFAR100 dataset"]
        TP_VAR["tp<br/>line 32<br/>transforms.ToTensor()"]
        TT_VAR["tt<br/>line 33<br/>transforms.ToPILImage()"]
        INDEX_VAR["img_index<br/>line 35<br/>args.index"]
        GT_DATA_VAR["gt_data<br/>lines 36, 40, 43<br/>preprocessed image tensor"]
        GT_LABEL_VAR["gt_label<br/>lines 44-45<br/>integer label tensor"]
        GT_ONEHOT_VAR["gt_onehot_label<br/>line 46<br/>one-hot encoded label"]
    end
    
    subgraph Utils["utils.py"]
        L2O["label_to_onehot()<br/>converts integer to one-hot"]
    end
    
    subgraph DeviceConfig["Device Configuration"]
        DEVICE["device variable<br/>lines 26-29<br/>'cuda' or 'cpu'"]
    end
    
    TV --> DST
    TV --> TP_VAR
    TV --> TT_VAR
    PIL --> GT_DATA_VAR
    TORCH --> GT_DATA_VAR
    TORCH --> GT_LABEL_VAR
    
    PARSER --> INDEX_VAR
    DST --> GT_DATA_VAR
    DST --> GT_LABEL_VAR
    TP_VAR --> GT_DATA_VAR
    INDEX_VAR --> GT_DATA_VAR
    INDEX_VAR --> GT_LABEL_VAR
    
    GT_LABEL_VAR --> L2O
    L2O --> GT_ONEHOT_VAR
    
    DEVICE --> GT_DATA_VAR
    DEVICE --> GT_LABEL_VAR
```

**Sources:** [main.py:1-14](), [main.py:19-46](), [utils.py]()

---

## Data Format Summary

After preprocessing, the data has the following characteristics:

| Variable | Type | Shape | Device | Value Range | Purpose |
|----------|------|-------|--------|-------------|---------|
| `gt_data` | `torch.Tensor` (float32) | `[1, C, H, W]` | cuda/cpu | `[0.0, 1.0]` | Input to neural network |
| `gt_label` | `torch.Tensor` (long) | `[1]` | cuda/cpu | `[0, num_classes)` | Integer class label |
| `gt_onehot_label` | `torch.Tensor` (float32) | `[1, num_classes]` | cuda/cpu | `{0.0, 1.0}` | One-hot for custom loss |

**Key Properties:**
- All tensors have a batch dimension of 1 (single data point attack)
- All tensors reside on the same device for computation efficiency
- Image data is normalized to `[0, 1]` by `ToTensor()` transform
- The one-hot label maintains differentiability for optimization

**Sources:** [main.py:43-46]()

---

## Device Configuration

The preprocessing pipeline is device-aware, automatically utilizing GPU acceleration if available ([main.py:26-29]()):

```python
device = "cpu"
if torch.cuda.is_available():
    device = "cuda"
```

All preprocessed tensors are moved to the selected device using `.to(device)`, ensuring that:
- Subsequent operations (forward pass, gradient computation) execute on the same device
- No cross-device data transfers occur during optimization
- GPU acceleration is leveraged when available for faster attack execution

**Sources:** [main.py:26-29](), [main.py:36](), [main.py:40](), [main.py:44]()

---

## Usage Examples

### Example 1: Loading CIFAR-100 Image at Index 25

```bash
python main.py --index 25
```

**Internal Processing:**
1. `dst[25]` retrieves the 25th CIFAR-100 image
2. `tp()` converts the 32×32 RGB image to shape `[3, 32, 32]`
3. `.view(1, 3, 32, 32)` adds batch dimension
4. Label 25's integer class is extracted and one-hot encoded

### Example 2: Loading Custom Image

```bash
python main.py --image my_photo.jpg
```

**Internal Processing:**
1. PIL opens `my_photo.jpg` (any resolution)
2. `tp()` converts to tensor shape `[3, H, W]`
3. `.view(1, 3, H, W)` adds batch dimension
4. CIFAR-100 label at `img_index` is still used (limitation)

**Note:** In custom image mode, the label still comes from CIFAR-100 at the index position. The system does not infer labels from custom images.

**Sources:** [main.py:35-46]()

---

## Relationship to Subsequent Stages

The preprocessed data serves as input to the next stage of the attack:

1. **Immediate Use:** `gt_data` and `gt_onehot_label` are fed into the LeNet model to compute original gradients (see [Ground Truth Gradient Computation](#4.1.2))

2. **Shape Templates:** `gt_data.size()` provides the shape template for initializing `dummy_data` ([main.py:67]())

3. **Visualization:** The original `gt_data` is visualized using `tt()` transform and `plt.imshow()` ([main.py:48]())

The preprocessing ensures data is in the exact format required by the gradient computation and optimization stages, with proper device placement, data types, and dimensions.

**Sources:** [main.py:48](), [main.py:59-62](), [main.py:67]()

---

