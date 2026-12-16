<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page DINO and EsViT · fetched 2026-11-19 -->

# DINO and EsViT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/esvit.png](images/esvit.png)
- [vit_pytorch/cvt.py](vit_pytorch/cvt.py)
- [vit_pytorch/es_vit.py](vit_pytorch/es_vit.py)

</details>



## Purpose and Scope

This document covers the implementation of DINO (Self-Distillation with No Labels) and EsViT (Emerging Properties in Self-Supervised Vision Transformers) self-supervised learning methods in the vit-pytorch codebase. These methods enable training Vision Transformers without labeled data, through knowledge distillation between differently augmented views of the same image. For other self-supervised learning approaches like Masked Autoencoder (MAE), see [MAE (Masked Autoencoder)](#5.2.1).

## Overview of Self-Distillation Approaches

DINO and EsViT are self-supervised learning techniques that employ a teacher-student framework where both networks are derived from the same model. Unlike traditional knowledge distillation which requires a pre-trained teacher, these methods simultaneously train both networks using different views of the same images and a self-distillation mechanism.

```mermaid
flowchart LR
    subgraph "Self-Supervised Learning Framework"
        direction LR
        Image["Input Image"] --> Augment["Image Augmentation"]
        Augment --> GlobalView["Global Views"]
        Augment --> LocalView["Local Views"]
        
        GlobalView --> Teacher["Teacher Network"]
        LocalView --> Student["Student Network"]
        
        Teacher --> TeacherProj["Teacher Projections"]
        Student --> StudentProj["Student Projections"]
        
        TeacherProj --> Loss["Self-Distillation Loss"]
        StudentProj --> Loss
        
        Loss --> Update["Parameter Updates"]
        Update --> Student
        
        Teacher -..-> |"EMA Update"| Teacher
    end
```

Sources: [vit_pytorch/es_vit.py:223-368]()

## EsViT Architecture and Components

EsViT extends DINO by incorporating both global (view-level) and local (region-level) feature learning, capturing both holistic and fine-grained visual representations.

```mermaid
classDiagram
    class EsViTTrainer {
        -net: nn.Module
        -student_encoder: NetWrapper
        -teacher_encoder: NetWrapper
        -student_temp: float
        -teacher_temp: float
        -teacher_ema_updater: EMA
        -teacher_view_centers: Buffer
        -teacher_region_centers: Buffer
        +forward(): loss
        +update_moving_average()
        +reset_moving_average()
    }
    
    class NetWrapper {
        -net: nn.Module
        -layer: int
        -view_projector: MLP
        -region_projector: MLP
        +get_embedding()
        +forward()
    }
    
    class MLP {
        -net: nn.Sequential
        +forward()
    }
    
    class EMA {
        -beta: float
        +update_average()
    }
    
    EsViTTrainer -- NetWrapper : uses >
    NetWrapper -- MLP : contains >
    EsViTTrainer -- EMA : uses >
```

Sources: [vit_pytorch/es_vit.py:118-141](), [vit_pytorch/es_vit.py:146-220](), [vit_pytorch/es_vit.py:223-368]()

### Key Components

1. **NetWrapper**: Wraps the base Vision Transformer, intercepting outputs from a specified hidden layer to extract both global and local representations.

2. **MLP Projector/Predictor**: Transforms the extracted features into a space where the self-distillation loss is computed.

3. **EMA (Exponential Moving Average)**: Updates the teacher network parameters as a moving average of the student parameters.

4. **Centering Mechanism**: Maintains a moving average of the teacher's output distributions to prevent collapse.

Sources: [vit_pytorch/es_vit.py:97-110](), [vit_pytorch/es_vit.py:118-141](), [vit_pytorch/es_vit.py:146-220]()

## Training Process

The EsViT training process involves creating multiple views of each image and using them to train the student network while the teacher network provides targets through a momentum-updated copy.

```mermaid
sequenceDiagram
    participant I as "Input Images"
    participant A as "Augmentation Pipeline"
    participant LC as "Local Crop"
    participant GC as "Global Crop"
    participant S as "Student Network"
    participant T as "Teacher Network"
    participant L as "Loss Function"
    
    I->>A: Raw images
    A->>LC: Augmented images
    A->>GC: Augmented images
    
    LC->>S: Local views
    GC->>T: Global views
    
    S->>L: Student projections
    T->>L: Teacher projections (detached)
    
    L->>S: Gradient update
    S-->>T: EMA update (no gradients)
```

Sources: [vit_pytorch/es_vit.py:313-367]()

### Multi-Level Representations

EsViT processes both view-level (global) and region-level (local) representations:

1. **View-Level**: Represents the entire image through a global pooling of feature maps.
2. **Region-Level**: Preserves spatial information by processing each patch/region individually.

```mermaid
flowchart TD
    subgraph "Representation Learning Hierarchy"
        Image["Input Image"] --> Patches["Image Patches"]
        Patches --> RegionFeatures["Region Features"]
        RegionFeatures --> GlobalFeature["Global Feature (pooled)"]
        
        RegionFeatures --> RegionProj["Region Projector"]
        GlobalFeature --> ViewProj["View Projector"]
        
        RegionProj --> RegionLoss["Region-Level Loss"]
        ViewProj --> ViewLoss["View-Level Loss"]
        
        ViewLoss --> TotalLoss["Combined Loss"]
        RegionLoss --> TotalLoss
    end
```

Sources: [vit_pytorch/es_vit.py:207-219](), [vit_pytorch/es_vit.py:359-367]()

## Loss Functions

EsViT employs two complementary loss functions:

### View-Level Loss

The view-level loss performs standard self-distillation between the global representations of different views:

```
view_loss = (view_loss_fn_(teacher_view_proj_one, student_view_proj_two) + 
             view_loss_fn_(teacher_view_proj_two, student_view_proj_one)) / 2
```

Sources: [vit_pytorch/es_vit.py:48-59](), [vit_pytorch/es_vit.py:359-360]()

### Region-Level Loss

The region-level loss aligns local regions between views based on feature similarity:

```
region_loss = (region_loss_fn_(teacher_region_proj_one, student_region_proj_two, teacher_latent_one, student_latent_two) + 
               region_loss_fn_(teacher_region_proj_two, student_region_proj_one, teacher_latent_two, student_latent_one)) / 2
```

This loss function finds the most similar regions between teacher and student views and applies self-distillation on those matched regions.

Sources: [vit_pytorch/es_vit.py:61-80](), [vit_pytorch/es_vit.py:364-365]()

## Implementation Details

### EsViTTrainer Class

The main implementation is contained in the `EsViTTrainer` class, which orchestrates the training process.

Key parameters:

| Parameter | Description |
|-----------|-------------|
| `net` | Base Vision Transformer network |
| `image_size` | Size of input images |
| `hidden_layer` | Layer from which to extract features (default: -2) |
| `num_classes_K` | Dimensionality of projection space (default: 65336) |
| `student_temp` | Temperature for student network (default: 0.9) |
| `teacher_temp` | Temperature for teacher network (default: 0.04) |
| `local_upper_crop_scale` | Upper scale limit for local crops (default: 0.4) |
| `global_lower_crop_scale` | Lower scale limit for global crops (default: 0.5) |
| `moving_average_decay` | EMA decay rate for teacher update (default: 0.9) |
| `center_moving_average_decay` | EMA decay rate for centering (default: 0.9) |

Sources: [vit_pytorch/es_vit.py:224-292]()

### Image Augmentation

EsViT employs a comprehensive augmentation pipeline including:

1. Color jittering
2. Random grayscale conversion
3. Horizontal flipping
4. Gaussian blur
5. Normalization
6. Random cropping at different scales (local and global)

The different crop scales help the model learn invariances to scale and position.

Sources: [vit_pytorch/es_vit.py:246-268]()

### Teacher-Student Mechanism

The student network is updated via gradient descent, while the teacher is updated using an exponential moving average of the student parameters:

```python
def update_moving_average(self):
    assert self.teacher_encoder is not None, 'target encoder has not been created yet'
    update_moving_average(self.teacher_ema_updater, self.teacher_encoder, self.student_encoder)
    
    # Update centering buffers
    new_teacher_view_centers = self.teacher_centering_ema_updater.update_average(
        self.teacher_view_centers, self.last_teacher_view_centers)
    self.teacher_view_centers.copy_(new_teacher_view_centers)
    
    new_teacher_region_centers = self.teacher_centering_ema_updater.update_average(
        self.teacher_region_centers, self.last_teacher_region_centers)
    self.teacher_region_centers.copy_(new_teacher_region_centers)
```

Sources: [vit_pytorch/es_vit.py:303-311]()

## Technical Implementation Highlights

### Feature Extraction Process

```mermaid
flowchart TD
    subgraph "NetWrapper Feature Extraction"
        Input["Input Image"] --> Net["Base Network (ViT)"]
        Net --> HiddenLayer["Hidden Layer Output"]
        HiddenLayer --> GlobalPool["Global Pooling"]
        HiddenLayer --> RegionFeatures["Region Features"]
        
        GlobalPool --> ViewProjector["View Projector"]
        RegionFeatures --> Reshape["Reshape (b c h w -> b (h w) c)"]
        Reshape --> RegionProjector["Region Projector"]
        
        ViewProjector --> ViewProjections["View Projections"]
        RegionProjector --> RegionProjections["Region Projections"]
    end
```

Sources: [vit_pytorch/es_vit.py:146-220]()

### The Centering Mechanism

To prevent representation collapse (where all inputs map to the same output), EsViT employs a centering mechanism. This involves maintaining running averages of the teacher's output distributions and subtracting them before applying the softmax normalization:

```python
teacher_probs = ((teacher_logits - centers) / teacher_temp).softmax(dim = -1)
```

Sources: [vit_pytorch/es_vit.py:58](), [vit_pytorch/es_vit.py:73]()

## Usage Example

To use EsViT for self-supervised training of a Vision Transformer:

1. Initialize a base Vision Transformer model
2. Wrap it with the EsViTTrainer
3. Train using unlabeled images
4. Extract the trained encoder for downstream tasks

```python
# Initialize base ViT
vit = ViT(
    image_size = 256,
    patch_size = 16,
    num_classes = 1000,
    dim = 384,
    depth = 12,
    heads = 6,
    mlp_dim = 1536
)

# Create EsViT trainer
trainer = EsViTTrainer(
    vit,
    image_size = 256,
    hidden_layer = -2,
    projection_hidden_size = 256,
    num_classes_K = 65536,
    projection_layers = 4,
    student_temp = 0.9,
    teacher_temp = 0.04
)

# Training loop (pseudocode)
for epoch in range(epochs):
    for images in dataloader:
        loss = trainer(images)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        trainer.update_moving_average()  # Update teacher
        
# Extract trained encoder for downstream tasks
encoder = trainer.student_encoder
```

## Conclusion

DINO and EsViT provide powerful self-supervised learning approaches for Vision Transformers. The EsViT implementation in vit-pytorch extends DINO by incorporating region-level learning to capture both global and local visual features. This multi-level approach helps the model learn rich representations that can transfer well to downstream tasks like classification, detection, and segmentation.

---

