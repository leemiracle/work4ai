<!-- source: DeepWiki mcp.deepwiki.com · repo junyanz/pytorch-CycleGAN-and-pix2pix · page 11 Troubleshooting and Tips · fetched 2026-11-19 -->

# Troubleshooting and Tips

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_es.md](docs/README_es.md)
- [docs/qa.md](docs/qa.md)
- [docs/tips.md](docs/tips.md)

</details>



This page provides solutions to common issues encountered when using the repository, debugging guidance for training and testing, and best practices for achieving optimal results. For general setup instructions, see [Installation and Setup](#1.1). For detailed training procedures, see [Training](#6), and for testing procedures, see [Testing](#7).

## Common Error Categories

The troubleshooting content is organized by the stage at which errors typically occur in the workflow:

```mermaid
graph TD
    Start["User Action"] --> Setup["Setup & Installation"]
    Setup --> DataLoad["Data Loading"]
    DataLoad --> Train["Training"]
    Train --> Test["Testing"]
    
    Setup --> E1["Environment Errors"]
    DataLoad --> E2["Data Errors"]
    Train --> E3["Training Errors"]
    Test --> E4["Testing Errors"]
    
    E1 --> S1["CUDA Issues<br/>Dependency Issues<br/>Visdom Connection"]
    E2 --> S2["randrange Error<br/>Image Size Issues<br/>Custom Data Format"]
    E3 --> S3["Loss Not Converging<br/>Out of Memory<br/>Color Inversion"]
    E4 --> S4["state_dict Loading<br/>Architecture Mismatch<br/>Results Quality"]
    
    style Start fill:#f9f9f9
    style E1 fill:#ffe6e6
    style E2 fill:#fff4e6
    style E3 fill:#e6f3ff
    style E4 fill:#f0e6ff
```

**Diagram: Error Category Decision Tree**

Sources: [docs/qa.md:1-176]()

---

## Installation and Environment Issues

### CUDA and PyTorch Compatibility

**Error Symptoms:**
- "RuntimeError: CUDA error on CUDA related code"
- "torch.cuda.init() fails"
- Device-related errors

**Diagnostic Test:**

```python
import torch
torch.cuda.init()
print(torch.randn(1, device='cuda'))
```

**Common Causes and Solutions:**

| Cause | Solution | Code Reference |
|-------|----------|----------------|
| PyTorch built without CUDA support | Reinstall PyTorch with CUDA version matching your GPU drivers | N/A |
| GPU too old/unsupported | Use CPU mode with `--gpu_ids -1` | [options/base_options.py]() |
| MacOS binary installation | PyTorch official MacOS binaries don't support CUDA; use CPU mode | N/A |

**CPU Mode Configuration:**
```bash
# Training on CPU
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra --model cycle_gan --gpu_ids -1

# Testing on CPU
python test.py --dataroot ./datasets/horse2zebra/testA --name horse2zebra --model test --gpu_ids -1
```

Sources: [docs/qa.md:23-33](), [docs/tips.md:4-5]()

---

### Visdom Connection Errors

**Error Symptoms:**
- "ConnectionError: HTTPConnectionPool"
- "Failed to establish a new connection"
- "Connection refused"

**Root Cause:** The Visualizer class attempts to connect to a visdom server that is not running.

**Solutions:**

1. **Start Visdom Server:**
```bash
# Install visdom if not already installed
pip install visdom

# Start the server (keep running in separate terminal)
python -m visdom.server
```

2. **Disable Visdom:**
```bash
# Use display_id 0 to disable
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan --display_id 0
```

3. **Use Alternative Visualization:**
```bash
# Use Weights & Biases instead
python train.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan --use_wandb
```

**Code Location:** The connection is attempted in [util/visualizer.py]() when `display_id > 0`.

Sources: [docs/qa.md:5-21](), [docs/tips.md:7-8]()

---

### PyTorch Version Compatibility

**Error Symptoms:**
- "TypeError: Object of type 'Tensor' is not JSON serializable"
- "AttributeError: module 'torch' has no attribute 'device'"

**Solution:** The codebase requires PyTorch 0.4 or higher. Earlier versions lack necessary features.

```bash
# Check PyTorch version
python -c "import torch; print(torch.__version__)"

# Upgrade PyTorch
pip install --upgrade torch torchvision
```

Sources: [docs/qa.md:35-39]()

---

## Data Loading Errors

### Image Size and Cropping Errors

**Error:** `ValueError: empty range for randrange()`

This is the most common data-related error, occurring during preprocessing.

```mermaid
graph LR
    Image["Input Image<br/>e.g., 256x384"] --> Check{{"load_size >= crop_size?"}}
    Check -->|No| Error["ValueError:<br/>empty range for randrange()"]
    Check -->|Yes| Resize["Resize to load_size"]
    Resize --> Crop["Random crop<br/>crop_size x crop_size"]
    Crop --> Success["Success"]
    
    Error --> Fix1["Use resize_and_crop"]
    Error --> Fix2["Use scale_width_and_crop"]
    Error --> Fix3["Adjust load_size/crop_size"]
    
    Fix1 --> Resize
    Fix2 --> Resize
    Fix3 --> Resize
```

**Diagram: Preprocessing Error Flow**

**Root Cause Analysis:**

| Scenario | Problem | Solution |
|----------|---------|----------|
| Image smaller than `crop_size` | Random crop cannot select valid region | Use `--preprocess resize_and_crop` with `--load_size >= crop_size` |
| `load_size < crop_size` | Resized image still too small | Set `--load_size` to value `>= crop_size` |
| Custom small images | Default `crop_size=256` too large | Reduce `--crop_size` or use `--preprocess none` |

**Example Fix:**
```bash
# Original failing command
python train.py --dataroot ./datasets/custom --preprocess crop --crop_size 512

# Fixed command - resize first, then crop
python train.py --dataroot ./datasets/custom --preprocess resize_and_crop --load_size 512 --crop_size 512

# Alternative - scale width then crop
python train.py --dataroot ./datasets/custom --preprocess scale_width_and_crop --load_size 512 --crop_size 256
```

**Code Reference:** The error originates from [data/base_dataset.py:24-60]() in the `get_transform` function where cropping parameters are calculated.

Sources: [docs/qa.md:41-45](), [docs/tips.md:10-11]()

---

### Image Size Multiple-of-4 Requirement

**Issue:** Generator architectures require input dimensions to be multiples of 4 due to downsampling/upsampling operations.

```mermaid
graph TD
    subgraph "Generator Architecture Requirements"
        Gen["Generator Input"] --> Down1["Downsample /2"]
        Down1 --> Down2["Downsample /2"]
        Down2 --> Resblocks["ResBlocks<br/>or U-Net"]
        Resblocks --> Up1["Upsample *2"]
        Up1 --> Up2["Upsample *2"]
        Up2 --> Output["Output"]
    end
    
    subgraph "Size Requirements by Architecture"
        Resnet["resnet_6blocks<br/>resnet_9blocks"] --> Req1["Width & Height:<br/>divisible by 4"]
        Unet128["unet_128"] --> Req2["Width & Height:<br/>divisible by 128"]
        Unet256["unet_256"] --> Req3["Width & Height:<br/>divisible by 256"]
    end
```

**Diagram: Architecture Size Requirements**

**Architecture-Specific Requirements:**

| Architecture (`--netG`) | Width Requirement | Height Requirement | Code Location |
|------------------------|-------------------|-------------------|---------------|
| `resnet_6blocks` | Divisible by 4 | Divisible by 4 | [models/networks.py]() |
| `resnet_9blocks` | Divisible by 4 | Divisible by 4 | [models/networks.py]() |
| `unet_128` | Divisible by 128 | Divisible by 128 | [models/networks.py]() |
| `unet_256` | Divisible by 256 | Divisible by 256 | [models/networks.py]() |

**Automatic Adjustment:** Even with `--preprocess none`, the code automatically adjusts image sizes to meet requirements. See [data/base_dataset.py:24-60]().

Sources: [docs/tips.md:35-36](), [docs/tips.md:42-44]()

---

### Custom Data Format Support

**Problem:** Need to use non-RGB data (16-bit PNG, TIFF, hyperspectral, etc.)

**Solution Steps:**

1. **Adjust Channel Parameters:**
```bash
# For 4-channel input, 3-channel output
python train.py --dataroot ./datasets/custom --input_nc 4 --output_nc 3
```

2. **Modify Data Loader:**

Option A - Create custom dataset class:
```python
# In data/custom_dataset.py
from data.base_dataset import BaseDataset

class CustomDataset(BaseDataset):
    def __getitem__(self, index):
        # Your custom loading logic here
        # Return dictionary with 'A', 'B', 'A_paths', 'B_paths'
        pass
```

Option B - Modify existing loader:
- For aligned data: Modify [data/aligned_dataset.py:41]()
- For unaligned data: Modify [data/unaligned_dataset.py:57]()

3. **Update Visualization (Optional):**
- Modify [util/visualizer.py]() to handle custom data types
- Adjust tensor-to-image conversion in `util.tensor2im`

Sources: [docs/qa.md:55-62]()

---

## Training Issues

### Loss Convergence and Oscillation

**Common Concern:** "Why does my training loss not converge?"

```mermaid
graph TB
    subgraph "GAN Loss Behavior"
        G["Generator Loss"] -.oscillates.-> Range1["Typical Range:<br/>0.5 - 3.0"]
        D["Discriminator Loss"] -.oscillates.-> Range2["Typical Range:<br/>0.3 - 2.0"]
        Cycle["Cycle Loss"] -.decreases.-> Range3["Decreasing:<br/>~10 → ~1"]
        Identity["Identity Loss"] -.decreases.-> Range4["Decreasing:<br/>~5 → ~0.5"]
    end
    
    Good["Normal Training"] --> G
    Good --> D
    Good --> Cycle
    Good --> Identity
    
    Bad["Problem Training"] --> Collapse["Mode Collapse"]
    Bad --> Explode["Loss Explosion"]
    
    Collapse --> Sign1["G loss → 0<br/>D loss → ∞"]
    Explode --> Sign2["Both losses → ∞<br/>or NaN"]
```

**Diagram: Expected Loss Patterns**

**Expected Behavior:**

| Loss Type | Expected Pattern | Cause | Evaluation Method |
|-----------|-----------------|-------|-------------------|
| GAN losses (G_A, G_B, D_A, D_B) | Oscillate up and down | Nature of minimax optimization | Do not use as quality metric |
| Cycle consistency loss | Gradually decrease | L1 reconstruction improves | Good indicator of cycle quality |
| Identity loss | Gradually decrease | Generator preserves target domain | Good indicator of color preservation |

**When to Worry:**

```bash
# Losses exploding to infinity or NaN
# Sign of training instability
G_GAN: 50.3, D_A: 120.5  # BAD

# Losses going to zero
# Sign of mode collapse
G_GAN: 0.0001, D_A: 15.2  # BAD

# Normal oscillation
G_GAN: 1.2, D_A: 0.8, cycle: 2.3  # GOOD
```

**Code Reference:** Loss computation occurs in [models/cycle_gan_model.py:180-250]() for CycleGAN and [models/pix2pix_model.py:130-180]() for pix2pix.

Sources: [docs/qa.md:51-53](), [docs/qa.md:124-126](), [docs/tips.md:46-47]()

---

### Color Inversion Problem

**Problem:** Generator inverts colors early in training and never corrects it.

**Root Cause:** Random weight initialization can lead to color-inverted mappings that become stable local minima.

**Solution Strategies:**

```mermaid
graph TD
    Problem["Color Inversion<br/>Observed Early"] --> Sol1["Add Identity Loss"]
    Problem --> Sol2["Reduce Init Variance"]
    
    Sol1 --> I1["--lambda_identity 1.0<br/>Conservative generator"]
    Sol1 --> I2["--lambda_identity 0.1<br/>Less conservative"]
    
    Sol2 --> W1["--init_gain 0.01<br/>from default 0.02"]
    Sol2 --> W2["--init_type xavier<br/>Try different init"]
    
    I1 --> Trade1["Trade-off:<br/>Less dramatic changes"]
    I2 --> Trade2["Trade-off:<br/>More color preservation"]
    W1 --> Trade3["Trade-off:<br/>Slower initial training"]
```

**Diagram: Color Inversion Solutions**

**Implementation:**

```bash
# Solution 1: Strong identity loss
python train.py --dataroot ./datasets/photo2painting --name photo2painting \
  --model cycle_gan --lambda_identity 1.0

# Solution 2: Weaker identity loss (balanced)
python train.py --dataroot ./datasets/photo2painting --name photo2painting \
  --model cycle_gan --lambda_identity 0.1

# Solution 3: Smaller weight initialization variance
python train.py --dataroot ./datasets/photo2painting --name photo2painting \
  --model cycle_gan --init_gain 0.01

# Combine both strategies
python train.py --dataroot ./datasets/photo2painting --name photo2painting \
  --model cycle_gan --lambda_identity 0.1 --init_gain 0.01
```

**Code References:**
- Identity loss: [models/cycle_gan_model.py:80-100]()
- Weight initialization: [models/networks.py:250-300]() in `init_weights` function
- `--init_gain` parameter: [options/base_options.py]()

Sources: [docs/qa.md:100-106]()

---

### Resuming Training

**Problem:** Need to continue training from a checkpoint after interruption.

**Solution:**

```bash
# Basic resume from latest checkpoint
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra \
  --model cycle_gan --continue_train

# Resume from specific epoch
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra \
  --model cycle_gan --continue_train --epoch_count 50

# Fine-tune pre-trained model with different learning rate
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra \
  --model cycle_gan --continue_train --epoch_count 1 --lr 0.0001
```

**Checkpoint Loading Behavior:**

```mermaid
graph LR
    Start["--continue_train"] --> CheckDir["Check checkpoints_dir/name/"]
    CheckDir --> FindEpoch{{"--epoch specified?"}}
    
    FindEpoch -->|No| LoadLatest["Load latest_net_*.pth"]
    FindEpoch -->|Yes| LoadSpecific["Load epoch_net_*.pth"]
    
    LoadLatest --> Networks["Restore Networks:<br/>G_A, G_B, D_A, D_B"]
    LoadSpecific --> Networks
    
    Networks --> Optimizers["Restore Optimizers:<br/>optimizer_G, optimizer_D"]
    Optimizers --> Schedulers["Restore LR Schedulers"]
    Schedulers --> EpochCount["Set epoch_count"]
```

**Diagram: Checkpoint Resume Flow**

**Important Notes:**

- Default `epoch_count` is 1 (starts from epoch 1)
- Use `--epoch_count` to start from a different epoch for learning rate scheduling
- Ensure same model architecture flags as original training

**Code Reference:** Checkpoint loading logic in [models/base_model.py:80-120]() in `load_networks` method.

Sources: [docs/qa.md:47-49](), [docs/tips.md:13-14]()

---

## Memory and GPU Issues

### Out of Memory Errors

**Problem:** CUDA out of memory during training, especially with CycleGAN and high-resolution images.

**Memory Usage Comparison:**

| Model | Generators | Discriminators | Approximate Memory | Use Case |
|-------|-----------|----------------|-------------------|----------|
| CycleGAN Training | 2 | 2 | 4x base | Unpaired translation |
| Pix2Pix Training | 1 | 1 | 2x base | Paired translation |
| TestModel Inference | 1 | 0 | 1x base | Single-direction |

```mermaid
graph TB
    subgraph "Training Memory Requirements"
        CG["CycleGAN Training"] --> CG_G1["Generator G_A"]
        CG --> CG_G2["Generator G_B"]
        CG --> CG_D1["Discriminator D_A"]
        CG --> CG_D2["Discriminator D_B"]
        CG --> CG_Opt["Optimizers + Gradients"]
        CG --> CG_Pool["ImagePool Buffer"]
    end
    
    subgraph "Inference Memory Requirements"
        Test["TestModel Inference"] --> Test_G["Generator Only"]
        Test --> Test_Fwd["Forward Pass Only"]
    end
    
    subgraph "Memory Optimization Strategies"
        OOM["Out of Memory"] --> S1["Reduce Batch Size"]
        OOM --> S2["Train on Crops"]
        OOM --> S3["Test with --model test"]
        OOM --> S4["Reduce crop_size"]
        
        S1 --> Impl1["--batch_size 1<br/>default for papers"]
        S2 --> Impl2["--preprocess scale_width_and_crop<br/>--load_size 1024 --crop_size 360"]
        S3 --> Impl3["--model test --model_suffix _A<br/>Load single generator"]
        S4 --> Impl4["--crop_size 256<br/>from default 512"]
    end
```

**Diagram: Memory Optimization Strategies**

**High-Resolution Training Strategy:**

```bash
# Training: Use cropped images
python train.py --dataroot ./datasets/cityscapes \
  --name cityscapes_highres \
  --model cycle_gan \
  --preprocess scale_width_and_crop \
  --load_size 1024 \
  --crop_size 360 \
  --batch_size 1

# Testing: Use full resolution with single generator
python test.py --dataroot ./datasets/cityscapes/trainA \
  --name cityscapes_highres \
  --model test \
  --model_suffix _A \
  --preprocess scale_width \
  --load_size 1024 \
  --netG resnet_9blocks
```

**Batch Size Considerations:**

- Paper experiments use `--batch_size 1`
- Larger batch sizes may help with multi-GPU training
- Instance normalization works better than batch normalization for small batches
- Increasing `--crop_size` can be more effective than increasing batch size

**Code References:**
- Image pool: [util/image_pool.py]() - uses 50 images by default
- Model loading for test: [models/test_model.py:15-40]()

Sources: [docs/qa.md:78-84](), [docs/tips.md:38-39](), [docs/tips.md:49-50]()

---

### Multi-GPU Training Configuration

**Setup:**

```bash
# Use first 4 GPUs
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra_multigpu \
  --model cycle_gan \
  --gpu_ids 0,1,2,3 \
  --batch_size 16

# Distributed training (recommended for multi-GPU)
python -m torch.distributed.launch --nproc_per_node=4 \
  train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra_distributed \
  --model cycle_gan \
  --batch_size 16
```

**Multi-GPU Configuration Checklist:**

```mermaid
graph TD
    Setup["Multi-GPU Setup"] --> GPU["Specify --gpu_ids 0,1,2,3"]
    GPU --> Batch["Increase --batch_size"]
    Batch --> Norm{{"Check normalization"}}
    
    Norm -->|Default batch norm| Issue["May not sync<br/>across GPUs"]
    Norm -->|Use instance norm| OK["--norm instance<br/>Works well"]
    Norm -->|Use sync batch norm| Advanced["Requires external lib"]
    
    Issue --> Switch["Switch to<br/>--norm instance"]
    Switch --> OK
    
    OK --> Calc["Effective batch per GPU:<br/>batch_size / num_gpus"]
    
    Advanced --> SBN["Synchronized BatchNorm<br/>github.com/vacancy/<br/>Synchronized-BatchNorm-PyTorch"]
```

**Diagram: Multi-GPU Configuration Flow**

**Key Configuration:**

| Parameter | Single GPU | Multi-GPU (4 GPUs) | Notes |
|-----------|-----------|-------------------|-------|
| `--gpu_ids` | `0` or not specified | `0,1,2,3` | Comma-separated list |
| `--batch_size` | `1` | `4` or `16` | Total batch across all GPUs |
| `--norm` | `batch` or `instance` | `instance` (recommended) | Batch norm doesn't sync across GPUs |
| Effective batch per GPU | `batch_size` | `batch_size / num_gpus` | Automatically split |

**Distributed Training Support:**

The repository supports PyTorch DistributedDataParallel (DDP) for better multi-GPU performance:
- Automatic detection via environment variables (`WORLD_SIZE`, `LOCAL_RANK`)
- Gradient synchronization across GPUs
- Only rank 0 performs I/O (checkpoints, visualization)
- See [Training/Distributed Training](#6.2) for details

**Code References:**
- Multi-GPU setup: [models/base_model.py:60-80]() in `__init__`
- DDP initialization: [util/util.py]() in `init_ddp` function

Sources: [docs/qa.md:64-68](), [docs/tips.md:4-5]()

---

## Testing and Inference Problems

### Model Loading Errors

**Error:** `RuntimeError: Error(s) in loading state_dict`

This is the most common testing error, caused by architecture mismatch between training and testing.

```mermaid
graph TB
    Error["state_dict Loading Error"] --> Check1{{"netG matches?"}}
    Check1 -->|No| Fix1["Specify correct --netG<br/>resnet_9blocks vs unet_256"]
    Check1 -->|Yes| Check2{{"norm matches?"}}
    
    Check2 -->|No| Fix2["Specify correct --norm<br/>instance vs batch"]
    Check2 -->|Yes| Check3{{"dropout matches?"}}
    
    Check3 -->|No| Fix3["Add/remove --no_dropout"]
    Check3 -->|Yes| Check4{{"model suffix correct?"}}
    
    Check4 -->|No| Fix4["Adjust --model_suffix<br/>_A or _B"]
    
    Fix1 --> Verify["Verify checkpoint<br/>network keys"]
    Fix2 --> Verify
    Fix3 --> Verify
    Fix4 --> Verify
```

**Diagram: state_dict Loading Troubleshooting**

**Common Mismatches and Solutions:**

| Training Config | Testing Config (Wrong) | Testing Config (Correct) | Issue |
|----------------|----------------------|-------------------------|-------|
| `--netG resnet_9blocks` | `--netG unet_256` | `--netG resnet_9blocks` | Architecture mismatch |
| `--norm instance` | `--norm batch` (default for pix2pix) | `--norm instance` | Normalization layer mismatch |
| No `--no_dropout` (has dropout) | `--no_dropout` | No flag (keep dropout) | Dropout layer mismatch |
| CycleGAN (default instance) | Pix2Pix test (default batch) | `--norm instance` | Model defaults differ |

**Model-Specific Defaults:**

```mermaid
graph LR
    subgraph "CycleGAN Defaults"
        CG["cycle_gan model"] --> CG_G["--netG resnet_9blocks"]
        CG --> CG_N["--norm instance"]
        CG --> CG_D["WITH dropout"]
        CG --> CG_DS["--dataset_mode unaligned"]
    end
    
    subgraph "Pix2Pix Defaults"
        P2P["pix2pix model"] --> P2P_G["--netG unet_256"]
        P2P --> P2P_N["--norm batch"]
        P2P --> P2P_D["WITH dropout"]
        P2P --> P2P_DS["--dataset_mode aligned"]
    end
    
    subgraph "TestModel Defaults"
        TM["test model"] --> TM_G["--netG resnet_9blocks"]
        TM --> TM_N["--norm instance"]
        TM --> TM_D["WITH dropout"]
        TM --> TM_DS["--dataset_mode single"]
    end
```

**Diagram: Model Default Configurations**

**Best Practice - Explicit Configuration:**

```bash
# BAD - Relies on defaults (may mismatch)
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra_pretrained --model test

# GOOD - Explicitly specify all architecture flags
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra_pretrained \
  --model test \
  --netG resnet_9blocks \
  --norm instance \
  --dataset_mode single
```

**Code References:**
- Model defaults modified in: [models/pix2pix_model.py:32]() and [models/cycle_gan_model.py]()
- Network loading: [models/base_model.py:80-120]()
- Error originates from: [models/networks.py]() when `define_G` architecture doesn't match checkpoint

Sources: [docs/qa.md:86-90]()

---

### Testing with Pre-trained Models

**Single-Direction Inference Optimization:**

```bash
# Standard test (loads all networks, both directions)
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model cycle_gan

# Optimized test (single generator, one direction)
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --model_suffix _A \
  --netG resnet_9blocks \
  --norm instance
```

**Model Suffix Usage:**

| Training Model | Generator to Load | `--model_suffix` Flag | Loads Checkpoint |
|---------------|------------------|---------------------|-----------------|
| CycleGAN A→B | G_A (A to B) | `_A` | `latest_net_G_A.pth` |
| CycleGAN A→B | G_B (B to A) | `_B` | `latest_net_G_B.pth` |
| Pix2Pix single | G | `` (empty) | `latest_net_G.pth` |

**Code Reference:** Model suffix handling in [models/test_model.py:15-40]().

Sources: [docs/qa.md:82-84]()

---

### Loading Models in Custom Code

**Problem:** Want to use trained generator in your own Python code.

**Solution:**

```python
import torch
from models.networks import define_G
from collections import OrderedDict

# Load checkpoint
model_dict = torch.load("checkpoints/stars_pix2pix/latest_net_G.pth")

# Add 'module.' prefix if needed (for DDP models)
new_dict = OrderedDict()
for k, v in model_dict.items():
    new_dict["module." + k] = v

# Create generator with matching architecture
generator_model = define_G(
    input_nc=1,           # Must match training
    output_nc=1,          # Must match training  
    ngf=64,              # Must match training
    netG="resnet_9blocks", # Must match training
    norm="batch",        # Must match training
    use_dropout=True,    # Must match training
    init_gain=0.02,
    gpu_ids=[0]
)

# Load weights
generator_model.load_state_dict(new_dict)

# Should see: <All keys matched successfully>
```

**Key Requirements:**
1. All `define_G` parameters must match training configuration
2. Add `module.` prefix if model was trained with DDP or DataParallel
3. Set model to eval mode: `generator_model.eval()`

**Code Reference:** Generator definition in [models/networks.py:50-100]() in `define_G` function.

Sources: [docs/qa.md:154-176]()

---

## Configuration Best Practices

### Preprocessing Configuration

**Preprocessing Options and Use Cases:**

```mermaid
graph TD
    Input["Input Image"] --> Choice{{"--preprocess"}}
    
    Choice -->|resize_and_crop| R1["1. Resize to load_size"]
    R1 --> R2["2. Random crop crop_size"]
    R2 --> Desc1["Default option<br/>Ensures crop_size reached"]
    
    Choice -->|crop| C1["Skip resize"]
    C1 --> C2["Random crop crop_size"]
    C2 --> Desc2["Requires image >= crop_size<br/>Preserves resolution"]
    
    Choice -->|scale_width| S1["Scale to width=crop_size"]
    S1 --> S2["Keep aspect ratio"]
    S2 --> Desc3["For inference<br/>No cropping"]
    
    Choice -->|scale_width_and_crop| SW1["Scale to width=load_size"]
    SW1 --> SW2["Random crop crop_size"]
    SW2 --> Desc4["Best for high-res training"]
    
    Choice -->|none| N1["Try no preprocessing"]
    N1 --> N2["Adjust to multiple of 4"]
    N2 --> Desc5["For pre-sized images<br/>Still adjusts for architecture"]
```

**Diagram: Preprocessing Options Decision Tree**

**Recommendation Table:**

| Scenario | Preprocessing | load_size | crop_size | Rationale |
|----------|--------------|-----------|-----------|-----------|
| Standard training | `resize_and_crop` | 286 | 256 | Default, works for most cases |
| High-res training | `scale_width_and_crop` | 1024 | 360 | Maintains aspect ratio, reduces memory |
| High-res testing | `scale_width` | 1024 | N/A | No cropping, full image |
| Pre-sized images | `none` | N/A | N/A | Images already correct size |
| Small images | `resize_and_crop` | 256 | 128 | Ensure images large enough |

**Code Reference:** Transform logic in [data/base_dataset.py:24-60]() in `get_transform` function.

Sources: [docs/tips.md:10-11]()

---

### Batch Size and Normalization

**Configuration Matrix:**

| Setup | Batch Size | Normalization | Notes |
|-------|-----------|---------------|-------|
| Paper reproduction | `1` | `instance` or `batch` | Original paper settings |
| Single GPU training | `1` - `4` | `instance` preferred | Depends on GPU memory |
| Multi-GPU training | `4` - `32` | `instance` recommended | Total batch split across GPUs |
| Multi-GPU with sync BN | `4` - `32` | Synchronized batch norm | Requires external library |

**Trade-offs:**

```mermaid
graph LR
    subgraph "Batch Size Trade-offs"
        Small["Small Batch<br/>--batch_size 1"] --> S1["+ Memory efficient"]
        Small --> S2["+ Works with instance norm"]
        Small --> S3["- Noisier gradients"]
        
        Large["Large Batch<br/>--batch_size 16"] --> L1["+ Smoother gradients"]
        Large --> L2["+ Better GPU utilization"]
        Large --> L3["- High memory usage"]
        Large --> L4["- May need different LR"]
    end
    
    subgraph "Alternative to Batch Size"
        Alt["Increase crop_size<br/>instead of batch_size"] --> A1["Similar effect on training"]
        Alt --> A2["May be more effective<br/>for GANs"]
    end
```

**Diagram: Batch Size Considerations**

**Code Reference:** Batch normalization vs instance normalization defined in [models/networks.py:200-250]().

Sources: [docs/tips.md:49-50]()

---

### Training vs Testing Configuration Match

**Critical Configuration Alignment:**

```mermaid
graph TB
    subgraph "Training Configuration"
        Train["Training Command"] --> T1["--netG resnet_9blocks"]
        Train --> T2["--norm instance"]
        Train --> T3["no --no_dropout"]
        Train --> T4["--ngf 64"]
        Train --> T5["--input_nc 3"]
        Train --> T6["--output_nc 3"]
    end
    
    subgraph "Testing Configuration"
        Test["Testing Command"] --> Test1["--netG resnet_9blocks<br/>MUST MATCH"]
        Test --> Test2["--norm instance<br/>MUST MATCH"]
        Test --> Test3["no --no_dropout<br/>MUST MATCH"]
        Test --> Test4["--ngf 64<br/>MUST MATCH"]
        Test --> Test5["--input_nc 3<br/>MUST MATCH"]
        Test --> Test6["--output_nc 3<br/>MUST MATCH"]
    end
    
    T1 -.must match.-> Test1
    T2 -.must match.-> Test2
    T3 -.must match.-> Test3
    T4 -.must match.-> Test4
    T5 -.must match.-> Test5
    T6 -.must match.-> Test6
```

**Diagram: Training-Testing Configuration Alignment**

**Checkpoint Testing:**

```bash
# Save training configuration in script or notes
# Training
python train.py --dataroot ./datasets/custom \
  --name custom_experiment \
  --model cycle_gan \
  --netG resnet_6blocks \
  --norm batch \
  --no_dropout \
  --ngf 32 \
  --input_nc 1 \
  --output_nc 3

# Testing - must match all architecture parameters
python test.py --dataroot ./datasets/custom/testA \
  --name custom_experiment \
  --model test \
  --netG resnet_6blocks \    # MUST MATCH
  --norm batch \             # MUST MATCH  
  --no_dropout \             # MUST MATCH
  --ngf 32 \                 # MUST MATCH
  --input_nc 1 \             # MUST MATCH
  --output_nc 3              # MUST MATCH
```

Sources: [docs/qa.md:86-90]()

---

## Advanced Troubleshooting

### Identity Loss Configuration

**What is Identity Loss:**

Identity loss encourages the generator to preserve images that already look like they're from the target domain. Defined as: `||G(y) - y||` where `y` is from the target domain.

```mermaid
graph LR
    subgraph "Without Identity Loss"
        A1["Domain A Image"] --> G1["Generator G_A"]
        G1 --> B1["Domain B-style Output"]
        B2["Domain B Image"] --> G1
        G1 --> B3["May alter B images unnecessarily"]
    end
    
    subgraph "With Identity Loss"
        A2["Domain A Image"] --> G2["Generator G_A"]
        G2 --> B4["Domain B-style Output"]
        B5["Domain B Image"] --> G2
        G2 --> B6["Preserves B images<br/>lambda_identity penalizes changes"]
    end
```

**Diagram: Identity Loss Effect**

**When to Use:**

| Use Case | `--lambda_identity` | Reason |
|----------|-------------------|--------|
| Photo to painting | `0.5` or `1.0` | Preserve artistic style in paintings |
| Style transfer | `0.1` - `0.5` | Balance between change and preservation |
| Domain adaptation | `0.0` (disabled) | Want maximum transformation |
| Color inversion issue | `0.1` or `1.0` | Prevents early color inversion |

**Configuration:**

```bash
# Enable with weight 0.5
python train.py --dataroot ./datasets/photo2painting \
  --name photo2painting \
  --model cycle_gan \
  --lambda_identity 0.5

# Disable (default for most cases)
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra \
  --model cycle_gan \
  --lambda_identity 0.0
```

**Code Reference:** Identity loss computation in [models/cycle_gan_model.py:80-100]().

Sources: [docs/qa.md:96-98](), [docs/qa.md:100-106]()

---

### Checkerboard Artifacts

**Problem:** Generated images show checkerboard or grid-like artifacts.

**Cause:** Uneven overlap in transposed convolution operations (deconvolution).

**Solution:** Replace transposed convolution with nearest-neighbor upsampling + regular convolution.

**Code Modification:**

```python
# Original (in networks.py generator)
nn.ConvTranspose2d(ngf * mult, int(ngf * mult / 2), 
                   kernel_size=3, stride=2, padding=1, 
                   output_padding=1)

# Replacement (resize-conv approach)
nn.Upsample(scale_factor=2, mode='bilinear'),
nn.ReflectionPad2d(1),
nn.Conv2d(ngf * mult, int(ngf * mult / 2), 
          kernel_size=3, stride=1, padding=0)
```

**Alternative:** Train longer - artifacts sometimes diminish with extended training.

**Reference:** See Distill article on [deconvolution checkerboard artifacts](https://distill.pub/2016/deconv-checkerboard/).

Sources: [docs/qa.md:128-138]()

---

### Evaluation Metrics

**Problem:** How to evaluate CycleGAN quality?

**Metrics by Task:**

| Task | Metric | Requirements | Code/Tools |
|------|--------|-------------|-----------|
| Cityscapes labels→photos | mIoU (FCN-8s) | Paired validation set | [scripts/eval_cityscapes/evaluate.py]() |
| General image quality | FID (Fréchet Inception Distance) | Target domain images | External: pytorch-fid |
| General image quality | IS (Inception Score) | None | External libraries |
| Subjective quality | User study | Human evaluators | Manual evaluation |
| Task-specific | Task-dependent metrics | Depends on application | Custom implementation |

**Cityscapes Evaluation Setup:**

```bash
# 1. Download FCN-8s model
bash ./scripts/eval_cityscapes/download_fcn8s.sh

# 2. Add to Python path
export PYTHONPATH=${PYTHONPATH}:./scripts/eval_cityscapes/

# 3. Run evaluation
python ./scripts/eval_cityscapes/evaluate.py \
  --cityscapes_dir /path/to/cityscapes/dataset/ \
  --result_dir /path/to/generated/results/ \
  --output_dir /path/to/output/

# Note: Expects 256x256 generated images 
# Will upsample to 1024x2048 for evaluation
```

**Important Notes:**

- No single metric works for all tasks and datasets
- Loss curves don't indicate quality - visual inspection needed
- For creative applications, results are subjective
- Consider task-specific metrics for your application

**Code References:**
- Cityscapes evaluation: [scripts/eval_cityscapes/evaluate.py]()
- FCN model details: [docs/tips.md:59-74]()

Sources: [docs/qa.md:116-126](), [docs/qa.md:108-114]()

---

## Quick Reference: Common Commands

### Training Commands

```bash
# Standard CycleGAN training
python train.py --dataroot ./datasets/horse2zebra --name horse2zebra --model cycle_gan

# Standard Pix2Pix training
python train.py --dataroot ./datasets/facades --name facades --model pix2pix --direction BtoA

# High-resolution training (memory-efficient)
python train.py --dataroot ./datasets/cityscapes \
  --name cityscapes_highres \
  --model cycle_gan \
  --preprocess scale_width_and_crop \
  --load_size 1024 \
  --crop_size 360

# Multi-GPU training
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra_multigpu \
  --model cycle_gan \
  --gpu_ids 0,1,2,3 \
  --batch_size 16 \
  --norm instance

# CPU-only training
python train.py --dataroot ./datasets/maps \
  --name maps_cpu \
  --model cycle_gan \
  --gpu_ids -1

# Resume training
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra \
  --model cycle_gan \
  --continue_train \
  --epoch_count 50
```

### Testing Commands

```bash
# Standard testing
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --netG resnet_9blocks

# Test with specific epoch
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --epoch 200

# High-resolution testing
python test.py --dataroot ./datasets/cityscapes/testA \
  --name cityscapes_highres \
  --model test \
  --preprocess scale_width \
  --load_size 1024 \
  --netG resnet_9blocks

# Test specific generator direction (CycleGAN)
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --model_suffix _A

# Test on CPU
python test.py --dataroot ./datasets/horse2zebra/testA \
  --name horse2zebra \
  --model test \
  --gpu_ids -1
```

### Visualization Commands

```bash
# Start Visdom server
python -m visdom.server

# Training with W&B logging
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra \
  --model cycle_gan \
  --use_wandb

# Disable visualization
python train.py --dataroot ./datasets/horse2zebra \
  --name horse2zebra \
  --model cycle_gan \
  --display_id 0 \
  --no_html
```

Sources: [docs/tips.md:1-75](), [docs/qa.md:1-176]()

---

## Diagnostic Checklist

When encountering issues, systematically check the following:

### Installation Issues
- [ ] PyTorch version >= 0.4
- [ ] CUDA available (if using GPU): `torch.cuda.is_available()`
- [ ] Visdom installed and running (if using visualization)
- [ ] All dependencies installed: `pip install -r requirements.txt`

### Data Issues
- [ ] Dataset directory exists and contains images
- [ ] Image file formats supported (JPEG, PNG)
- [ ] Image sizes >= `crop_size` (if using `--preprocess crop`)
- [ ] `load_size >= crop_size` (if using resize_and_crop)
- [ ] For aligned dataset: Images in A and B have same filenames

### Training Issues  
- [ ] Loss values reasonable (not NaN, not exploding)
- [ ] Checkpoints being saved in `checkpoints/[name]/`
- [ ] Visual results improving over time
- [ ] GPU memory sufficient for batch size and crop size
- [ ] Learning rate schedule appropriate for task

### Testing Issues
- [ ] Checkpoint exists: `checkpoints/[name]/latest_net_G.pth` (or `_A.pth`)
- [ ] `--netG` matches training
- [ ] `--norm` matches training  
- [ ] `--no_dropout` presence/absence matches training
- [ ] `--input_nc` and `--output_nc` match training
- [ ] `--model_suffix` correct for CycleGAN direction

### Configuration Issues
- [ ] Model type (`--model`) appropriate for task
- [ ] Dataset mode (`--dataset_mode`) matches model
- [ ] Preprocessing (`--preprocess`) appropriate for image sizes
- [ ] Architecture (`--netG`) sufficient for task complexity

Sources: [docs/qa.md:1-176](), [docs/tips.md:1-75]()