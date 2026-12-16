<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 6 Neural Cellular Automata Systems · fetched 2026-11-24 -->

# Neural Cellular Automata Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [assets/mnist_ca/models.zip](assets/mnist_ca/models.zip)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [notebooks/mnist_ca.ipynb](notebooks/mnist_ca.ipynb)
- [notebooks/texture_nca_pytorch.ipynb](notebooks/texture_nca_pytorch.ipynb)
- [notebooks/texture_nca_tf2.ipynb](notebooks/texture_nca_tf2.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)

</details>



## Purpose and Scope

This document covers the three Neural Cellular Automata (NCA) research systems in the repository: **Growing CA** (pattern self-assembly), **Texture Generation CA** (style transfer), and **MNIST Classification CA** (self-classifying patterns). These systems explore how neural networks can guide cellular automata to produce complex emergent behaviors. Each system uses gradient-based training to learn local update rules that produce global patterns.

For the minimal reference implementations, see [μNCA (Minimal NCA)](#6.4). For biological evolution-based cellular automata, see [Biomaker CA System](#2).

---

## System Overview

```mermaid
graph TB
    subgraph GrowingCA["Growing CA System"]
        GCA_Model["CAModel<br/>16 channels<br/>TensorFlow"]
        GCA_Train["L2 Loss<br/>Target: RGBA emoji"]
        GCA_Pool["SamplePool<br/>1024 patterns"]
        GCA_Export["TensorFlow.js<br/>Interactive Demo"]
    end
    
    subgraph TextureCA["Texture CA System"]
        TCA_Model["CA<br/>12 channels<br/>PyTorch"]
        TCA_Train["VGG16 Style Loss<br/>Sliced OT"]
        TCA_Pool["Pool-based<br/>256 patterns"]
        TCA_Export["WebGL Demo"]
    end
    
    subgraph MNISTCA["MNIST CA System"]
        MCA_Model["CAModel<br/>19 channels<br/>10 class outputs"]
        MCA_Train["CE or L2 Loss<br/>Classification"]
        MCA_Pool["Mutating Pool<br/>160 patterns"]
        MCA_Export["TensorFlow.js<br/>Demo"]
    end
    
    GCA_Model --> GCA_Train
    GCA_Train --> GCA_Pool
    GCA_Pool --> GCA_Export
    
    TCA_Model --> TCA_Train
    TCA_Train --> TCA_Pool
    TCA_Pool --> TCA_Export
    
    MCA_Model --> MCA_Train
    MCA_Train --> MCA_Pool
    MCA_Pool --> MCA_Export
```

**Sources:** [notebooks/growing_ca.ipynb:1-1213](), [notebooks/texture_nca_pytorch.ipynb:1-436](), [notebooks/mnist_ca.ipynb:1-857]()

---

## Common Architecture Patterns

All three NCA systems share fundamental design patterns despite using different frameworks and solving different tasks.

### Perception Mechanism

Each CA implements local perception using convolution filters to detect spatial features in neighboring cells:

```mermaid
graph LR
    State["Cell State<br/>(n channels)"]
    Sobel["Sobel Filters<br/>dx, dy"]
    Identity["Identity Filter"]
    Laplacian["Laplacian<br/>(optional)"]
    Perception["Concatenated<br/>Perception Vector"]
    
    State --> Sobel
    State --> Identity
    State --> Laplacian
    Sobel --> Perception
    Identity --> Perception
    Laplacian --> Perception
```

**Growing CA** uses 3 perception filters:
- Identity kernel: `[[0,1,0],[0,1,0],[0,0,0]]`
- Sobel X and Y for gradient detection

[notebooks/growing_ca.ipynb:241-250]()

**Texture CA** uses 4 perception filters:
- Identity (`ident`)
- Sobel X (`sobel_x`)
- Sobel Y (`sobel_x.T`)
- Laplacian (`lap`)

[notebooks/texture_nca_pytorch.ipynb:296-310]()

**MNIST CA** uses a 3×3 convolutional layer with 80 output channels for perception.

[notebooks/mnist_ca.ipynb:333-336]()

**Sources:** [notebooks/growing_ca.ipynb:241-250](), [notebooks/texture_nca_pytorch.ipynb:296-310](), [notebooks/mnist_ca.ipynb:333-336]()

### Stochastic Cell Updates

All systems use stochastic updates controlled by a `fire_rate` parameter to prevent synchronization and enable robust, asynchronous behavior:

| System | Fire Rate | Implementation |
|--------|-----------|----------------|
| Growing CA | 0.5 | `update_mask = tf.random.uniform(...) <= fire_rate` |
| Texture CA | 0.5 | `udpate_mask = (torch.rand(...)+update_rate).floor()` |
| MNIST CA | 0.5 | `update_mask = tf.random.uniform(...) <= fire_rate` |

[notebooks/growing_ca.ipynb:260](), [notebooks/texture_nca_pytorch.ipynb:324](), [notebooks/mnist_ca.ipynb:358]()

### Living Mask Computation

Growing CA and MNIST CA apply updates only to "living" cells (cells where the alpha/grayscale channel exceeds a threshold):

```mermaid
graph TD
    AlphaChannel["Alpha/Gray Channel"]
    Threshold["Threshold > 0.1"]
    MaxPool["Max Pool 3×3<br/>(Growing CA only)"]
    LivingMask["Living Mask"]
    Updates["Apply Updates<br/>Only to Living Cells"]
    
    AlphaChannel --> Threshold
    Threshold --> MaxPool
    MaxPool --> LivingMask
    Threshold --> LivingMask
    LivingMask --> Updates
```

[notebooks/growing_ca.ipynb:215-217](), [notebooks/mnist_ca.ipynb:359]()

**Sources:** [notebooks/growing_ca.ipynb:215-217](), [notebooks/mnist_ca.ipynb:359]()

---

## Growing CA

Growing CA trains neural cellular automata to grow target patterns (emoji) from a single seed cell, with optional damage recovery capabilities.

### Model Architecture

```mermaid
graph TB
    Input["State<br/>[batch, h, w, 16]"]
    Perceive["perceive()<br/>Sobel + Identity<br/>[batch, h, w, 48]"]
    Conv1["Conv2D(128, 1)<br/>ReLU activation"]
    Conv2["Conv2D(16, 1)<br/>Zero-initialized"]
    FireMask["Fire Rate Mask<br/>Stochastic updates"]
    LifeMask["Living Mask<br/>Alpha > 0.1"]
    Output["Updated State<br/>[batch, h, w, 16]"]
    
    Input --> Perceive
    Perceive --> Conv1
    Conv1 --> Conv2
    Conv2 --> FireMask
    FireMask --> LifeMask
    LifeMask --> Output
    Output -.->|"Recurrent"| Input
```

The `CAModel` class defines the model structure:
- **Channels:** 16 (4 RGBA visible + 12 hidden state)
- **Perception:** 3 filters per channel = 48 total features
- **Network:** Two 1×1 convolutions (128 hidden units)
- **Output:** Zero-initialized to ensure stable initial training

[notebooks/growing_ca.ipynb:225-269]()

Key methods:
- `perceive(x, angle=0.0)`: Applies rotatable Sobel filters
- `call(x, fire_rate, angle, step_size)`: Performs one CA step
- `get_living_mask(x)`: Computes which cells are alive

**Sources:** [notebooks/growing_ca.ipynb:225-269]()

### Training Strategies

Growing CA supports three experiment types with different training regimes:

| Experiment Type | Pool Usage | Damage Application | Use Case |
|----------------|------------|-------------------|----------|
| Growing | No pool | None | Basic pattern growth |
| Persistent | Pool (1024) | None | Stable long-term patterns |
| Regenerating | Pool (1024) | 3 patterns/batch | Damage recovery |

[notebooks/growing_ca.ipynb:168-173]()

**Loss function:** L2 distance between predicted RGBA and target (padded emoji):
```python
def loss_f(x):
  return tf.reduce_mean(tf.square(to_rgba(x)-pad_target), [-2, -3, -1])
```

[notebooks/growing_ca.ipynb:404-405]()

**Damage mechanism:** Creates circular masks to zero out portions of patterns during training:
```python
make_circle_masks(n, h, w)  # Random circles with radius 0.1-0.4
```

[notebooks/growing_ca.ipynb:316-323]()

**Training loop structure:**
1. Sample batch from pool (or use fresh seeds)
2. Rank by loss, replace worst with seed
3. Apply circular damage to worst N patterns (if regenerating)
4. Run 64-96 CA steps
5. Compute loss and update weights
6. Commit updated patterns back to pool

[notebooks/growing_ca.ipynb:445-475]()

**Sources:** [notebooks/growing_ca.ipynb:168-173](), [notebooks/growing_ca.ipynb:404-405](), [notebooks/growing_ca.ipynb:316-323](), [notebooks/growing_ca.ipynb:445-475]()

### Export and Deployment

Models export to TensorFlow.js for browser-based interactive demos:

```python
def export_model(ca, base_fn):
  ca.save_weights(base_fn)
  cf = ca.call.get_concrete_function(...)
  cf = convert_to_constants.convert_variables_to_constants_v2(cf)
  # Convert to graph-model JSON format
```

[notebooks/growing_ca.ipynb:325-343]()

The exported model supports:
- Interactive seeding (shift-click)
- Damage application (click and drag)
- Rotation via `angle` parameter

[notebooks/growing_ca.ipynb:847-1050]()

**Sources:** [notebooks/growing_ca.ipynb:325-343](), [notebooks/growing_ca.ipynb:847-1050]()

---

## Texture Generation CA

Texture CA learns to generate stable texture patterns using VGG16-based perceptual style loss and Sliced Optimal Transport.

### Model Architecture

```mermaid
graph TB
    Input["State<br/>[batch, 12, h, w]"]
    Perception["perception()<br/>4 filters per channel<br/>[batch, 48, h, w]"]
    Conv1["Conv2D(96, 1)<br/>ReLU"]
    Conv2["Conv2D(12, 1)<br/>Zero-initialized"]
    UpdateMask["Update Mask<br/>fire_rate=0.5"]
    Output["Updated State"]
    
    Input --> Perception
    Perception --> Conv1
    Conv1 --> Conv2
    Conv2 --> UpdateMask
    UpdateMask --> Output
    Output -.->|"Recurrent"| Input
```

The PyTorch `CA` class:
- **Channels:** 12 (3 RGB visible + 9 hidden)
- **Perception:** 4 filters (identity, sobel_x, sobel_y, laplacian)
- **Hidden units:** 96
- **Parameters:** ~5,856 total

[notebooks/texture_nca_pytorch.ipynb:312-335]()

Key functions:
- `perchannel_conv(x, filters)`: Applies filters to each channel independently
- `perception(x)`: Stacks 4 filter responses per channel
- `CA.forward(x, update_rate)`: Single CA step with stochastic updates
- `to_rgb(x)`: Extracts visible RGB channels (adds 0.5 offset)

**Sources:** [notebooks/texture_nca_pytorch.ipynb:312-335]()

### Style Loss Functions

Texture CA uses VGG16 feature statistics for style matching:

```mermaid
graph TD
    Input["CA Output RGB<br/>[batch, 3, h, w]"]
    Normalize["Normalize<br/>ImageNet mean/std"]
    VGG["VGG16 Layers<br/>Extract features at<br/>layers 1,6,11,18,25"]
    Features["Feature Maps<br/>[batch, channels, pixels]"]
    Project["Random Projections<br/>32 directions"]
    Sort["Sort Projected Features"]
    Compare["Compare to<br/>Target Sorted Features"]
    Loss["Sliced OT Loss"]
    
    Input --> Normalize
    Normalize --> VGG
    VGG --> Features
    Features --> Project
    Project --> Sort
    Sort --> Compare
    Compare --> Loss
```

**VGG16 feature extraction:**
```python
def calc_styles_vgg(imgs):
  style_layers = [1, 6, 11, 18, 25]
  # Normalize with ImageNet statistics
  # Extract features at specified layers
  # Reshape to [batch, channels, height*width]
```

[notebooks/texture_nca_pytorch.ipynb:236-248]()

**Sliced Optimal Transport loss:**
```python
def ot_loss(source, target, proj_n=32):
  # Project features onto 32 random directions
  # Sort projected features
  # Compute L2 distance between sorted projections
  # Interpolate target to match source resolution
```

[notebooks/texture_nca_pytorch.ipynb:253-259]()

This loss compares texture statistics without requiring pixel-level correspondence, allowing the CA to generate textures of any size.

**Sources:** [notebooks/texture_nca_pytorch.ipynb:236-259]()

### Training Configuration

**Optimizer:** Adam with learning rate schedule:
- Initial: 1e-3
- Decay at steps [1000, 2000] by factor 0.3

[notebooks/texture_nca_pytorch.ipynb:379-380]()

**Pool:** 256 seed patterns, trains on batches from pool

[notebooks/texture_nca_pytorch.ipynb:382-383]()

**Training iterations:** Typically 5000 steps with periodic visualization

**Sources:** [notebooks/texture_nca_pytorch.ipynb:379-383]()

---

## MNIST Classification CA

MNIST CA learns to classify digit images through local cellular automata rules, with the classification emerging from collective cell behavior.

### Model Architecture

```mermaid
graph TB
    Input["Input State<br/>[batch, 28, 28, 20]<br/>1 gray + 19 state"]
    Split["Split Channels<br/>gray, state"]
    Perceive["perceive()<br/>Conv2D(80, 3)<br/>ReLU"]
    DModel["dmodel<br/>Conv2D(80, 1) ReLU<br/>Conv2D(19, 1) zeros"]
    Noise["Add Noise<br/>N(0, 0.02)"]
    FireMask["Fire Rate & Living Mask"]
    Residual["Add Residual<br/>to State"]
    Concat["Concatenate<br/>gray, state"]
    Output["Output State<br/>[batch, 28, 28, 20]"]
    Classify["classify()<br/>Extract last 10 channels"]
    
    Input --> Split
    Split --> Perceive
    Perceive --> DModel
    DModel --> Noise
    Noise --> FireMask
    FireMask --> Residual
    Residual --> Concat
    Concat --> Output
    Output --> Classify
```

The `CAModel` class for MNIST:
- **Channels:** 20 total (1 grayscale input + 19 state channels)
- **Classification channels:** Last 10 channels represent class logits (one per digit)
- **Perception network:** Conv2D(80, 3) with SAME padding
- **Update network:** Two 1×1 convolutions (80 hidden, 19 output)
- **Noise:** Optional Gaussian noise (σ=0.02) for robustness

[notebooks/mnist_ca.ipynb:322-380]()

Key methods:
- `initialize(images)`: Creates initial state from grayscale images
- `call(x, fire_rate, manual_noise)`: Performs one CA step
- `classify(x)`: Extracts classification logits from last 10 channels

**Sources:** [notebooks/mnist_ca.ipynb:322-380]()

### Classification Mechanism

Classification occurs through emergent consensus among living cells:

```mermaid
graph LR
    Input["MNIST Image<br/>28×28 grayscale"]
    Initialize["initialize()<br/>Zero state channels"]
    Steps["N CA Steps<br/>(64-96)"]
    Extract["classify()<br/>Last 10 channels"]
    Aggregate["Mean over<br/>living cells"]
    Prediction["Class Prediction"]
    
    Input --> Initialize
    Initialize --> Steps
    Steps --> Extract
    Extract --> Aggregate
    Aggregate --> Prediction
```

Only pixels within the digit (grayscale > 0.1) participate in classification. The loss is applied only to living cells:

```python
live_mask = x[..., 0] > 0.1
# Classification from last 10 channels
predictions = x[:,:,:,-10:]
# Loss only on living cells
loss = compute_loss(predictions[live_mask], labels[live_mask])
```

[notebooks/mnist_ca.ipynb:506-525]()

**Color-coded visualization:** Each of the 10 classes is assigned a distinct color for visualization using a lookup table.

[notebooks/mnist_ca.ipynb:182-221]()

**Sources:** [notebooks/mnist_ca.ipynb:182-221](), [notebooks/mnist_ca.ipynb:506-525]()

### Training Configurations

MNIST CA supports three model types with different training strategies:

| Model Type | Use Pool | Mutate Pool | Description |
|------------|----------|-------------|-------------|
| 1 Naive | No | No | Fresh seed each batch |
| 2 Persistent | Yes (160) | No | Fixed pool patterns |
| 3 Mutating | Yes (160) | Yes | Pool with random mutations |

[notebooks/mnist_ca.ipynb:299-303]()

**Loss types:**
- **L2:** Mean squared error between predictions and one-hot labels
- **CE:** Cross-entropy loss for classification

[notebooks/mnist_ca.ipynb:296]()

**Pool mutation mechanism:** Applies random noise to pool patterns to maintain diversity:
```python
if MUTATE_POOL:
  noise = np.random.normal(0., 0.02, pool.x.shape)
  pool.x += noise
```

This prevents overfitting to specific initialization patterns.

**Training hyperparameters:**
- **Batch size:** 16
- **Pool size:** 160 (10 × batch_size)
- **CA steps per training:** 64-96 (random)
- **Optional noise:** σ=0.02 added during forward pass

[notebooks/mnist_ca.ipynb:290-304]()

**Sources:** [notebooks/mnist_ca.ipynb:290-304]()

---

## Training Infrastructure

All three systems share common training patterns and utilities.

### SamplePool Pattern

The `SamplePool` class manages a diverse collection of CA states for curriculum learning:

```mermaid
graph TD
    Pool["SamplePool<br/>Store N patterns"]
    Sample["sample(n)<br/>Random selection"]
    Batch["Training Batch<br/>Child pool"]
    Train["Run CA + Training"]
    Commit["commit()<br/>Write back to parent"]
    
    Pool --> Sample
    Sample --> Batch
    Batch --> Train
    Train --> Commit
    Commit --> Pool
```

**Implementation:**
```python
class SamplePool:
  def __init__(self, **slots):
    # Store multiple arrays (e.g., x, y, loss)
    self._slot_names = slots.keys()
    for k, v in slots.items():
      setattr(self, k, np.asarray(v))
  
  def sample(self, n):
    idx = np.random.choice(self._size, n, False)
    batch = {k: getattr(self, k)[idx] for k in self._slot_names}
    return SamplePool(**batch, _parent=self, _parent_idx=idx)
  
  def commit(self):
    # Write child arrays back to parent at sampled indices
```

[notebooks/growing_ca.ipynb:293-313](), [notebooks/mnist_ca.ipynb:408-428]()

**Usage pattern:**
1. Initialize pool with seed patterns
2. Sample batch (maintains parent reference)
3. Train on batch patterns
4. Commit modified patterns back to pool

This enables:
- **Curriculum learning:** Patterns evolve during training
- **Diversity:** Large pool prevents overfitting
- **Persistence:** Same patterns improve incrementally

**Sources:** [notebooks/growing_ca.ipynb:293-313](), [notebooks/mnist_ca.ipynb:408-428]()

### Loss Functions

Each system uses task-specific loss functions:

| System | Loss Type | Formula | Purpose |
|--------|-----------|---------|---------|
| Growing CA | L2 RGBA | `mean((pred_rgba - target_rgba)²)` | Pixel-perfect pattern matching |
| Texture CA | Sliced OT + VGG | `sum(OT(VGG_features(pred), VGG_features(target)))` | Texture statistics matching |
| MNIST CA | CE or L2 | `cross_entropy(logits, labels)` or L2 | Classification accuracy |

**Growing CA:** Computes L2 loss over all pixels and channels simultaneously.

[notebooks/growing_ca.ipynb:404-405]()

**Texture CA:** Aggregates OT losses from 6 VGG layers (input + 5 style layers).

[notebooks/texture_nca_pytorch.ipynb:261-266]()

**MNIST CA:** Can use either cross-entropy (for classification) or L2 (matching one-hot labels).

[notebooks/mnist_ca.ipynb:296]()

**Sources:** [notebooks/growing_ca.ipynb:404-405](), [notebooks/texture_nca_pytorch.ipynb:261-266](), [notebooks/mnist_ca.ipynb:296]()

### Export and Deployment

All systems export trained models for interactive browser-based demos:

```mermaid
graph LR
    Weights["Model Weights"]
    Concrete["TensorFlow:<br/>Concrete Function<br/>---<br/>PyTorch:<br/>ONNX/Custom"]
    JSON["Model JSON<br/>graph-model format"]
    TFJS["TensorFlow.js<br/>Browser Runtime"]
    WebGL["WebGL<br/>Custom Renderer"]
    
    Weights --> Concrete
    Concrete --> JSON
    JSON --> TFJS
    JSON --> WebGL
```

**Growing CA and MNIST CA (TensorFlow.js):**
```python
def export_model(ca, base_fn):
  ca.save_weights(base_fn)
  cf = ca.call.get_concrete_function(...)
  cf = convert_to_constants.convert_variables_to_constants_v2(cf)
  graph_def = cf.graph.as_graph_def()
  graph_json = MessageToDict(graph_def)
  model_json = {
    'format': 'graph-model',
    'modelTopology': graph_json,
    'weightsManifest': []
  }
```

[notebooks/growing_ca.ipynb:325-343](), [notebooks/mnist_ca.ipynb:430-447]()

**Texture CA (WebGL):** Uses custom WebGL shaders for efficient rendering.

Interactive features:
- **Growing CA:** Seed placement, damage application, rotation control
- **Texture CA:** Real-time pattern generation at arbitrary resolutions
- **MNIST CA:** Draw digits, observe classification emergence

**Sources:** [notebooks/growing_ca.ipynb:325-343](), [notebooks/mnist_ca.ipynb:430-447]()

---

## Key Differences Summary

| Aspect | Growing CA | Texture CA | MNIST CA |
|--------|-----------|------------|----------|
| **Framework** | TensorFlow 2.x | PyTorch | TensorFlow 2.x |
| **Channels** | 16 (4 visible + 12 hidden) | 12 (3 visible + 9 hidden) | 20 (1 visible + 19 hidden, last 10 = classes) |
| **Task** | Pattern growth/regeneration | Texture synthesis | Digit classification |
| **Loss** | L2 pixel-wise | VGG + Sliced OT | Cross-entropy or L2 |
| **Perception** | 3 filters (Sobel + identity) | 4 filters (Sobel + Laplacian) | Conv2D(80, 3) |
| **Hidden Units** | 128 | 96 | 80 |
| **Pool Size** | 1024 | 256 | 160 |
| **Training Steps** | 8000 | 5000 | Variable |
| **Export** | TensorFlow.js | WebGL | TensorFlow.js |
| **Key Feature** | Damage recovery | Style matching without input | Emergent classification |

**Sources:** [notebooks/growing_ca.ipynb:159-173](), [notebooks/texture_nca_pytorch.ipynb:312-335](), [notebooks/mnist_ca.ipynb:290-304]()

---

