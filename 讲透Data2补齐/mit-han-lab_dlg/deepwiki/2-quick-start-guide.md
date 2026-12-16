<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · page 2 Quick Start Guide · fetched 2026-11-22 -->

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This guide provides step-by-step instructions for installing dependencies and executing the gradient leakage attack. It covers running the attack on CIFAR-100 dataset images and custom images, explaining command-line options and expected outputs.

For understanding the theoretical foundation of the attack, see [Understanding the Attack](#3). For detailed implementation architecture, see [Implementation Architecture](#4).

---

## Prerequisites

The Deep Leakage from Gradients implementation requires a Python environment with PyTorch and related libraries.

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Python | 3.6 | Runtime environment |
| PyTorch | 1.0 | Deep learning framework |
| torchvision | 0.4 | Dataset loading and transformations |
| matplotlib | (any) | Visualization of reconstruction results |
| PIL/Pillow | (any) | Custom image loading |
| numpy | (any) | Numerical operations |

**Hardware Requirements:**
- CPU: Sufficient for demonstration (slower reconstruction)
- GPU (CUDA): Optional but recommended for faster optimization
- RAM: Minimum 4GB for CIFAR-100 images
- Storage: ~200MB for CIFAR-100 dataset download

**Sources:** [README.md:60-67]()

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/mit-han-lab/dlg.git
cd dlg
```

### Step 2: Create Python Environment (Optional but Recommended)

```bash
# Using conda
conda create -n dlg python=3.8
conda activate dlg

# Or using venv
python -m venv dlg_env
source dlg_env/bin/activate  # On Windows: dlg_env\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install torch torchvision matplotlib pillow numpy
```

**Verification:**
```bash
python -c "import torch; import torchvision; print(f'PyTorch {torch.__version__}, torchvision {torchvision.__version__}')"
```

This should output version information without errors. The script at [main.py:15]() prints these versions when executed.

**Sources:** [README.md:60-67](), [main.py:1-15]()

---

## Running the Attack

### Execution Flow Overview

```mermaid
graph TB
    START["User executes:<br/>python main.py"]
    PARSE["Parse Arguments<br/>main.py:19-24<br/>--index or --image"]
    DEVICE["Device Selection<br/>main.py:26-29<br/>CUDA if available, else CPU"]
    
    LOAD_CIFAR{"Loading Data Source"}
    CIFAR["CIFAR-100 Dataset<br/>main.py:31<br/>downloads to ~/.torch"]
    CUSTOM["Custom Image<br/>main.py:38-40<br/>PIL.Image.open"]
    
    PREP["Data Preparation<br/>main.py:36-46<br/>ToTensor transform<br/>One-hot label encoding"]
    
    MODEL["Initialize LeNet<br/>main.py:50-56<br/>Apply weights_init"]
    
    ORIG_GRAD["Compute Original Gradients<br/>main.py:59-64<br/>Forward pass + autograd"]
    
    DUMMY["Initialize Dummy Data<br/>main.py:67-68<br/>torch.randn with requires_grad"]
    
    OPT_LOOP["Optimization Loop<br/>main.py:76-96<br/>300 iterations LBFGS<br/>closure function"]
    
    VIS["Generate Visualization<br/>main.py:98-105<br/>30 snapshots over iterations"]
    
    DISPLAY["Display Results<br/>plt.show"]
    
    START --> PARSE
    PARSE --> DEVICE
    DEVICE --> LOAD_CIFAR
    LOAD_CIFAR -->|"--index N"| CIFAR
    LOAD_CIFAR -->|"--image path"| CUSTOM
    CIFAR --> PREP
    CUSTOM --> PREP
    PREP --> MODEL
    MODEL --> ORIG_GRAD
    ORIG_GRAD --> DUMMY
    DUMMY --> OPT_LOOP
    OPT_LOOP --> VIS
    VIS --> DISPLAY
```

**Sources:** [main.py:1-106]()

---

### Example 1: Attack on CIFAR-100 Image

To reconstruct a specific image from the CIFAR-100 dataset:

```bash
python main.py --index 25
```

**What Happens:**

1. **Dataset Download** (first run only): CIFAR-100 dataset (~170MB) downloads to `~/.torch/` directory
2. **Data Loading**: Image at index 25 is loaded and preprocessed via [main.py:31-46]()
3. **Model Initialization**: LeNet network is created with random weights via [main.py:50-56]()
4. **Gradient Computation**: Original gradients are computed from ground truth data via [main.py:59-64]()
5. **Attack Execution**: 300 iterations of LBFGS optimization via [main.py:76-96]()
6. **Visualization**: Progress displayed as 3x10 grid showing reconstruction at intervals

**Expected Output:**
```
PyTorch 1.x.x, torchvision 0.x.x
Running on cuda
Files already downloaded and verified
0 123.4567
10 89.1234
20 56.7890
...
290 0.0012
```

The numbers represent iteration index and gradient difference loss. The loss should decrease significantly over iterations.

**Sources:** [README.md:78-80](), [main.py:35-96]()

---

### Example 2: Attack on Custom Image

To reconstruct your own image:

```bash
python main.py --image path/to/your/image.jpg
```

**Image Requirements:**
- Formats: Any format supported by PIL (JPG, PNG, BMP, etc.)
- Size: Any size (automatically converted to tensor)
- Channels: RGB color images recommended (grayscale also supported)

**Processing Pipeline:**
```mermaid
graph LR
    INPUT["Custom Image File<br/>yours.jpg"]
    PIL["PIL.Image.open<br/>main.py:39"]
    TENSOR["transforms.ToTensor<br/>main.py:40<br/>Normalizes to [0,1]"]
    RESHAPE["view(1, *size)<br/>main.py:43<br/>Add batch dimension"]
    DEVICE["to(device)<br/>main.py:40<br/>Move to GPU/CPU"]
    ATTACK["Gradient Matching<br/>Attack Algorithm"]
    
    INPUT --> PIL
    PIL --> TENSOR
    TENSOR --> RESHAPE
    RESHAPE --> DEVICE
    DEVICE --> ATTACK
```

**Note:** When using custom images, the label is still taken from CIFAR-100 index (default behavior at [main.py:44]()). This doesn't affect reconstruction quality as the label is also optimized during the attack.

**Sources:** [README.md:82-84](), [main.py:38-46]()

---

## Command-Line Arguments

The `main.py` script accepts two mutually-related arguments defined at [main.py:19-24]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--index` | int | 25 | Index of image from CIFAR-100 dataset (0-49999 for train set) |
| `--image` | str | "" (empty) | Path to custom image file (overrides `--index` if provided) |

**Argument Priority:**
```python
# From main.py:35-40
if len(args.image) > 1:
    # Custom image takes precedence
    gt_data = Image.open(args.image)
else:
    # Use CIFAR-100 index
    gt_data = tp(dst[img_index][0])
```

**Examples:**

```bash
# Specific CIFAR-100 image
python main.py --index 0
python main.py --index 100
python main.py --index 12345

# Custom images
python main.py --image cat.jpg
python main.py --image /home/user/photos/vacation.png
python main.py --image ../data/test_image.jpg
```

**Sources:** [main.py:19-46]()

---

## Understanding the Output

### Console Output

During execution, the script prints progress information every 10 iterations:

```
0 156.7823
10 98.4521
20 67.2314
30 45.8901
...
280 0.0234
290 0.0089
```

**Output Format:** `<iteration_number> <gradient_difference_loss>`

- **Iteration Number**: Progress through 300 total iterations
- **Gradient Difference Loss**: Sum of squared differences between dummy gradients and original gradients (from [main.py:85-90]())
- **Expected Behavior**: Loss should decrease monotonically, indicating convergence toward the original data

### Visual Output

The script generates a matplotlib window with a 3×10 grid (30 subplots) showing reconstruction progress:

| Columns | Content |
|---------|---------|
| 1-10 | Iterations 0, 10, 20, ..., 90 |
| 11-20 | Iterations 100, 110, 120, ..., 190 |
| 21-30 | Iterations 200, 210, 220, ..., 290 |

**Typical Progression:**
- **Iterations 0-50**: Random noise gradually forming rough shapes
- **Iterations 50-150**: Recognizable objects and colors emerge
- **Iterations 150-300**: Fine details and pixel-level accuracy achieved

This visualization is generated by [main.py:98-105]():

```python
plt.figure(figsize=(12, 8))
for i in range(30):
    plt.subplot(3, 10, i + 1)
    plt.imshow(history[i])
    plt.title("iter=%d" % (i * 10))
    plt.axis('off')
```

### Data Transformations in Output

```mermaid
graph LR
    DUMMY["dummy_data Tensor<br/>torch.Tensor<br/>shape: (1, C, H, W)<br/>values: [0, 1]<br/>requires_grad=True"]
    
    CPU["Move to CPU<br/>.cpu()<br/>main.py:96"]
    
    TOPIL["transforms.ToPILImage<br/>main.py:33, 96<br/>Tensor → PIL Image"]
    
    HISTORY["history list<br/>main.py:75, 96<br/>Store snapshots"]
    
    IMSHOW["plt.imshow<br/>main.py:101<br/>Display as image"]
    
    DUMMY --> CPU
    CPU --> TOPIL
    TOPIL --> HISTORY
    HISTORY --> IMSHOW
```

**Sources:** [main.py:75-105]()

---

## Verification and Troubleshooting

### Successful Execution Indicators

1. **No Python Errors**: Script runs to completion without exceptions
2. **Decreasing Loss**: Gradient difference loss decreases from ~150 to <1
3. **Visual Convergence**: Final reconstructions (iter=290) closely match original images
4. **CUDA Utilization** (if GPU available): "Running on cuda" message appears

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing Dependencies | `ModuleNotFoundError` | Install via `pip install torch torchvision matplotlib pillow numpy` |
| CUDA Out of Memory | `RuntimeError: CUDA out of memory` | Use CPU by setting device="cpu" in [main.py:26]() |
| CIFAR-100 Download Fails | Network errors during first run | Check internet connection; dataset downloads to `~/.torch/` |
| Custom Image Not Found | `FileNotFoundError` | Verify image path is correct and file exists |
| Poor Reconstruction | High final loss (>10) | Normal for some images; try different `--index` values |

### Quick Validation Test

Run this minimal test to verify installation:

```bash
python main.py --index 0
```

Expected behavior:
- Prints PyTorch and torchvision versions
- Shows device (cuda or cpu)
- Downloads CIFAR-100 if not present
- Runs 300 iterations (takes 1-5 minutes)
- Displays visualization window

**Sources:** [main.py:1-106]()

---

## Alternative: Google Colab

For users without local Python environments, a Google Colab notebook is available at the project's [README](https://github.com/mit-han-lab/dlg) that provides the same functionality with pre-installed dependencies and GPU access.

**Sources:** [README.md:70-76]()

---

## Next Steps

- To understand the theoretical foundation of how gradient matching works, see [Understanding the Attack](#3)
- For detailed code walkthrough and architecture explanation, see [Implementation Architecture](#4)
- For API reference of core functions, see [API Reference](#5)
- To view example reconstruction results, see [Results and Visualizations](#6)

**Sources:** [README.md:1-102](), [main.py:1-106]()

---

