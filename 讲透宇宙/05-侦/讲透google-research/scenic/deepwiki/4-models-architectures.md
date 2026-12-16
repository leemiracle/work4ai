<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/scenic · page 4 Models & Architectures · fetched 2026-11-24 -->

# Models & Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/model_lib/layers/nn_layers.py](scenic/model_lib/layers/nn_layers.py)
- [scenic/model_lib/layers/tests/test_nn_layers.py](scenic/model_lib/layers/tests/test_nn_layers.py)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/baselines/mixer.py](scenic/projects/baselines/mixer.py)
- [scenic/projects/baselines/tests/test_mixer.py](scenic/projects/baselines/tests/test_mixer.py)
- [scenic/projects/baselines/tests/test_vit.py](scenic/projects/baselines/tests/test_vit.py)
- [scenic/projects/baselines/vit.py](scenic/projects/baselines/vit.py)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)

</details>



This document surveys the major model architectures implemented in Scenic, covering both baseline reimplementations and novel research models. It explains the organizational structure separating baselines from research projects, details the implementation of key architecture families, and describes common patterns for building models on top of Scenic's base classes.

For information about the abstract `BaseModel` interface and task-specific base classes (`ClassificationModel`, `SegmentationModel`, etc.), see [Model Framework](#2.3). For guidance on training these models, see [Getting Started](#5).

---

## Architecture Organization

Scenic organizes models into two categories: **baselines** and **research projects**, each serving different purposes in the framework's design philosophy.

```mermaid
graph TB
    subgraph "Baselines (projects/baselines/)"
        ViT["ViT<br/>scenic/projects/baselines/vit.py<br/>ViTMultiLabelClassificationModel"]
        Mixer["MLP-Mixer<br/>scenic/projects/baselines/mixer.py<br/>MixerMultiLabelClassificationModel"]
        DETR["DETR<br/>projects/baselines/detr/"]
        ResNet["ResNet/BiT-ResNet<br/>projects/baselines/resnet.py"]
        CLIP["CLIP<br/>projects/baselines/clip/"]
        UNet["UNet<br/>projects/baselines/unet.py"]
        PCT["PCT<br/>projects/baselines/pointcloud/"]
        CenterNet["CenterNet<br/>projects/baselines/centernet/"]
        SAM["SAM<br/>projects/baselines/segment_anything/"]
    end
    
    subgraph "Research Projects (projects/)"
        ViViT["ViViT<br/>projects/vivit/<br/>Video classification"]
        OWLViT["OWL-ViT<br/>projects/owl_vit/<br/>Open-vocabulary detection"]
        MTV["MTV<br/>projects/mtv/<br/>Multiview video"]
        UnLoc["UnLoc<br/>projects/unloc/<br/>Video localization"]
        PolyViT["PolyViT<br/>projects/polyvit/<br/>Multi-modal co-training"]
        MatViT["MatViT<br/>projects/matvit/<br/>Nested elastic ViT"]
        UniVRD["UniVRD<br/>projects/univrd/<br/>Visual relationship detection"]
        AVATAR["AVATAR<br/>projects/avatar/<br/>Audiovisual speech recognition"]
    end
    
    subgraph "Model Lib Base Classes"
        BaseModel["BaseModel<br/>model_lib/base_models/base_model.py"]
        ClassificationModel["ClassificationModel<br/>MultiLabelClassificationModel"]
        SegmentationModel["SegmentationModel"]
        EncoderDecoderModel["EncoderDecoderModel"]
    end
    
    ViT --> ClassificationModel
    Mixer --> ClassificationModel
    ResNet --> ClassificationModel
    UNet --> SegmentationModel
    
    ViViT -.->|extends ViT| ViT
    OWLViT -.->|uses CLIP| CLIP
    
    ClassificationModel --> BaseModel
    SegmentationModel --> BaseModel
    EncoderDecoderModel --> BaseModel
    
    style BaseModel fill:#e1f5e1
    style ViT fill:#fff4e6
    style OWLViT fill:#e6f3ff
```

**Sources:** [README.md:40-101](), [scenic/projects/README.md:1-197](), [scenic/projects/baselines/README.md:1-109]()

### Baselines

Baseline models are reference implementations of established architectures, designed to be production-ready and well-tested. These live in `projects/baselines/` and include:

- **Vision Transformers**: ViT, MLP-Mixer
- **Object Detection**: DETR, Deformable DETR, CenterNet, SAM
- **CNNs**: ResNet, BiT-ResNet, Axial-ResNet
- **Multimodal**: CLIP, BERT
- **Specialized**: UNet (segmentation), PCT (point clouds), Universal Transformers, PonderNet

Baselines typically extend standard base classes and use Scenic's default training infrastructure with minimal customization. They serve as starting points for new projects.

**Sources:** [README.md:80-101](), [scenic/projects/baselines/README.md:5-22]()

### Research Projects

Research projects implement novel architectures or extend baselines with custom training procedures. Projects can range from configuration-only modifications to complete reimplementations of training loops. Notable projects include:

| Project | Base Architecture | Innovation |
|---------|------------------|------------|
| ViViT | ViT | Video temporal modeling |
| OWL-ViT | CLIP | Open-vocabulary object detection |
| MTV | Multi-encoder | Multiview video transformers |
| UnLoc | Transformer | Unified video localization |
| PolyViT | ViT | Multi-modal co-training |
| MatViT | ViT | Nested elastic inference |
| UniVRD | Vision-Language | Visual relationship detection |
| AVATAR | Encoder-Decoder | Audiovisual speech recognition |

**Sources:** [scenic/projects/README.md:6-197]()

---

## Vision Transformers

Vision Transformers (ViT) form the foundation of many Scenic models, providing a pure-attention architecture for image classification that extends naturally to other tasks and modalities.

### ViT Architecture

The ViT implementation in Scenic follows the original paper design with additional flexibility for positional embeddings and classifier heads.

```mermaid
graph LR
    Input["Input Image<br/>[B, H, W, C]"]
    Patch["Conv Embedding<br/>nn.Conv(hidden_size, patch_size)<br/>scenic/projects/baselines/vit.py:275-280"]
    Reshape["Reshape to Tokens<br/>[B, num_patches, hidden_size]"]
    CLS["Optional CLS Token<br/>vit.py:285-288"]
    PosEmb["Add Position Embeddings<br/>AddPositionEmbs or<br/>AddFixedSinCosPositionEmbedding<br/>vit.py:186-215"]
    Encoder["Transformer Encoder<br/>Encoder class<br/>vit.py:143-231"]
    Classifier["Classifier Head<br/>token/gap/gmp/map<br/>vit.py:303-314"]
    Output["Output Logits<br/>[B, num_classes]"]
    
    Input --> Patch
    Patch --> Reshape
    Reshape --> CLS
    CLS --> PosEmb
    PosEmb --> Encoder
    Encoder --> Classifier
    Classifier --> Output
```

**Sources:** [scenic/projects/baselines/vit.py:234-330]()

#### Core Components

**Patch Embedding**: Images are divided into patches and linearly embedded via a single convolution operation:

```python
# From vit.py:275-280
x = nn.Conv(
    self.hidden_size, (fh, fw),
    strides=(fh, fw),
    padding='VALID',
    name='embedding')(x)
```

**Positional Embeddings**: Three types are supported via the `positional_embedding` configuration:
- `learned_1d`: Learned 1D positional embeddings (default, from BERT)
- `sinusoidal_1d`: Fixed sinusoidal 1D embeddings
- `sinusoidal_2d`: Fixed 2D sinusoidal embeddings (MAE-style)
- `none`: No positional embeddings

**Sources:** [scenic/projects/baselines/vit.py:35-54, 186-215]()

**Transformer Encoder**: Stacked `Encoder1DBlock` modules implementing standard transformer layers:

```mermaid
graph TB
    Input["Input Tokens<br/>[B, N, D]"]
    LN1["LayerNorm"]
    MHSA["MultiHeadDotProductAttention<br/>num_heads, attention_dropout<br/>vit.py:118-124"]
    Drop1["Dropout"]
    SD1["StochasticDepth<br/>nn_layers.StochasticDepth<br/>vit.py:126"]
    Add1["Residual Add"]
    LN2["LayerNorm"]
    MLP["MlpBlock<br/>mlp_dim, gelu activation<br/>vit.py:131-138"]
    Drop2["Dropout"]
    SD2["StochasticDepth<br/>vit.py:139"]
    Add2["Residual Add"]
    Output["Output Tokens"]
    
    Input --> LN1
    LN1 --> MHSA
    MHSA --> Drop1
    Drop1 --> SD1
    SD1 --> Add1
    Input --> Add1
    Add1 --> LN2
    LN2 --> MLP
    MLP --> Drop2
    Drop2 --> SD2
    SD2 --> Add2
    Add1 --> Add2
    Add2 --> Output
```

**Sources:** [scenic/projects/baselines/vit.py:82-141](), [scenic/model_lib/layers/nn_layers.py:230-266]()

**Classifier Heads**: Multiple classifier strategies are supported:
- `token`: Use CLS token (index 0)
- `gap`: Global average pooling
- `gmp`: Global max pooling
- `gsp`: Global sum pooling
- `map`: Multi-head attention pooling (MAPHead)
- `none`: Return all tokens (for downstream tasks)

**Sources:** [scenic/projects/baselines/vit.py:303-314, 57-80]()

#### Model Class Structure

```mermaid
graph TB
    MultiLabel["MultiLabelClassificationModel<br/>model_lib/base_models/<br/>multilabel_classification_model.py"]
    ViTModel["ViTMultiLabelClassificationModel<br/>vit.py:332-441"]
    FlaxModule["ViT (nn.Module)<br/>vit.py:234-330"]
    
    BuildMethod["build_flax_model()<br/>Returns ViT nn.Module<br/>vit.py:335-356"]
    DefaultConfig["default_flax_model_config()<br/>Provides default hyperparams<br/>vit.py:358-372"]
    InitMethod["init_from_train_state()<br/>Position embedding interpolation<br/>vit.py:374-394"]
    LoadAugReg["load_augreg_params()<br/>Load pretrained checkpoints<br/>vit.py:396-441"]
    
    MultiLabel --> ViTModel
    ViTModel --> BuildMethod
    ViTModel --> DefaultConfig
    ViTModel --> InitMethod
    ViTModel --> LoadAugReg
    BuildMethod --> FlaxModule
```

The `ViTMultiLabelClassificationModel` extends `MultiLabelClassificationModel` and implements:
- `build_flax_model()`: Constructs the ViT Flax module with configured hyperparameters
- `default_flax_model_config()`: Provides sensible defaults for quick experimentation
- `init_from_train_state()`: Handles parameter surgery for resolution changes (position embedding interpolation)
- `load_augreg_params()`: Loads parameters from AugReg pretrained checkpoints

**Sources:** [scenic/projects/baselines/vit.py:332-441]()

#### Position Embedding Interpolation

When fine-tuning at different resolutions, position embeddings must be interpolated:

```python
# From vit.py:513-526
restored_gs = int(np.sqrt(len(restored_posemb_grid)))
gs = int(np.sqrt(ntok))
if restored_gs != gs:  # We need resolution change.
    logging.info('Grid-size from %s to %s.', restored_gs, gs)
    restored_posemb_grid = restored_posemb_grid.reshape(
        restored_gs, restored_gs, -1)
    zoom = (gs / restored_gs, gs / restored_gs, 1)
    restored_posemb_grid = scipy.ndimage.zoom(
        restored_posemb_grid, zoom, order=1)
```

This enables transferring models trained at 224px resolution to higher resolutions like 384px or 448px.

**Sources:** [scenic/projects/baselines/vit.py:462-542]()

### MLP-Mixer

MLP-Mixer replaces self-attention with two types of MLP operations: token-mixing (across patches) and channel-mixing (across features).

```mermaid
graph TB
    Input["Input Tokens<br/>[B, N, C]"]
    
    subgraph "MixerBlock (mixer.py:27-94)"
        LN1["LayerNorm"]
        Transpose1["Transpose(1,2)<br/>[B, C, N]"]
        TokenMLP["Token Mixing MLP<br/>sequence_mlp_dim<br/>mixer.py:68-73"]
        Transpose2["Transpose(1,2)<br/>[B, N, C]"]
        LayerScale1["Optional LayerScale<br/>mixer.py:75-76"]
        StochDep1["StochasticDepth<br/>mixer.py:78"]
        Add1["Residual Add<br/>mixer.py:79"]
        
        LN2["LayerNorm"]
        ChannelMLP["Channel Mixing MLP<br/>channels_mlp_dim<br/>mixer.py:83-88"]
        LayerScale2["Optional LayerScale<br/>mixer.py:89-90"]
        StochDep2["StochasticDepth<br/>mixer.py:92"]
        Add2["Residual Add<br/>mixer.py:93"]
    end
    
    Output["Output Tokens<br/>[B, N, C]"]
    
    Input --> LN1
    LN1 --> Transpose1
    Transpose1 --> TokenMLP
    TokenMLP --> Transpose2
    Transpose2 --> LayerScale1
    LayerScale1 --> StochDep1
    StochDep1 --> Add1
    Input --> Add1
    
    Add1 --> LN2
    LN2 --> ChannelMLP
    ChannelMLP --> LayerScale2
    LayerScale2 --> StochDep2
    StochDep2 --> Add2
    Add1 --> Add2
    Add2 --> Output
```

**Key Differences from ViT:**
- **No Self-Attention**: Token mixing via MLP on transposed tokens
- **Two MLP Stages**: Separate token-mixing and channel-mixing MLPs
- **Simpler Architecture**: No attention heads or query-key-value projections
- **Layer Scale**: Optional per-layer scaling for improved training stability

**Sources:** [scenic/projects/baselines/mixer.py:27-94, 96-155]()

The `MixerMultiLabelClassificationModel` follows the same pattern as ViT, extending `MultiLabelClassificationModel` and implementing `build_flax_model()` to construct the Mixer architecture.

**Sources:** [scenic/projects/baselines/mixer.py:157-186]()

### Model Variants and Checkpoints

Scenic provides pretrained checkpoints for various ViT and ResNet configurations:

| Model | Dataset | Pretraining | ImageNet Accuracy | Checkpoint |
|-------|---------|-------------|-------------------|------------|
| ViT-B/16 | ImageNet | - | 73.7 | gs://scenic-bucket/baselines/ViT_B_16_ImageNet1k |
| ViT-AugReg-B/16 | ImageNet | - | 79.7 | gs://scenic-bucket/baselines/ViT-AugReg_B_16_ImageNet1k |
| ViT-B/16 | - | ImageNet-21K | - | gs://scenic-bucket/baselines/ViT_B_16_ImageNet21k |
| ViT-AugReg-B/16 | - | ImageNet-21K | 84.0 | gs://vit_models/augreg/B_16-i21k-300ep... |
| ResNet50 | ImageNet | - | 76.1 | gs://scenic-bucket/baselines/ResNet50_ImageNet1k |
| BiT-ResNet50 | ImageNet | - | 77.0 | gs://scenic-bucket/baselines/BiTResNet50_ImageNet1k |

**Sources:** [scenic/projects/baselines/README.md:23-75]()

---

## Object Detection Models

Scenic implements several transformer-based object detection architectures, moving beyond traditional region proposal methods to end-to-end learnable detection.

### DETR (Detection Transformer)

DETR reformulates object detection as a direct set prediction problem, eliminating hand-crafted components like non-maximum suppression and anchor generation.

```mermaid
graph TB
    subgraph "DETR Architecture"
        Image["Input Image"]
        Backbone["CNN Backbone<br/>ResNet-50/101"]
        PosEmbed["2D Positional Encoding"]
        TEncoder["Transformer Encoder<br/>Self-attention on image features"]
        ObjQueries["Object Queries<br/>Learned embeddings (100 queries)"]
        TDecoder["Transformer Decoder<br/>Cross-attention to encoder output"]
        
        FFNClass["FFN: Classification Head<br/>num_classes + 1 (background)"]
        FFNBox["FFN: Bounding Box Head<br/>4 coordinates (center, w, h)"]
        
        HungarianMatcher["Hungarian Matcher<br/>model_lib/matchers/<br/>Bipartite matching"]
        
        Loss["Set Prediction Loss<br/>Classification + L1 + GIoU"]
    end
    
    Image --> Backbone
    Backbone --> PosEmbed
    PosEmbed --> TEncoder
    TEncoder --> TDecoder
    ObjQueries --> TDecoder
    TDecoder --> FFNClass
    TDecoder --> FFNBox
    
    FFNClass --> HungarianMatcher
    FFNBox --> HungarianMatcher
    HungarianMatcher --> Loss
```

**Key Innovations:**
- **Set Prediction**: Predicts fixed-size set of N predictions (typically 100)
- **Bipartite Matching**: Hungarian algorithm matches predictions to ground truth
- **No NMS**: Direct prediction eliminates post-processing
- **Transformer Decoder**: Object queries cross-attend to encoder features

**Sources:** [README.md:83-84](), [scenic/projects/baselines/README.md:8-9, 77-79]()

### OWL-ViT (Open-Vocabulary Detection)

OWL-ViT extends CLIP to open-vocabulary object detection, enabling detection of arbitrary object categories described in natural language.

```mermaid
graph TB
    subgraph "OWL-ViT Architecture (projects/owl_vit/)"
        Image["Input Image"]
        TextQueries["Text Queries<br/>Free-form descriptions"]
        
        ViTBackbone["Vision Transformer<br/>ViT-B/16 or ViT-L/14"]
        TextEncoder["CLIP Text Encoder<br/>Transformer-based"]
        
        ImageEmbed["Image Patch Embeddings<br/>[B, num_patches, D]"]
        TextEmbed["Text Query Embeddings<br/>[B, num_queries, D]"]
        
        ObjectHead["Object Classification Head<br/>Dot product similarity"]
        BoxHead["Box Prediction Head<br/>Per-patch box regression"]
        
        ZeroShot["Zero-Shot Detection<br/>Match text to patches"]
        OneShot["One-Shot Detection<br/>Image exemplar queries"]
    end
    
    Image --> ViTBackbone
    TextQueries --> TextEncoder
    ViTBackbone --> ImageEmbed
    TextEncoder --> TextEmbed
    
    ImageEmbed --> ObjectHead
    TextEmbed --> ObjectHead
    ImageEmbed --> BoxHead
    
    ObjectHead --> ZeroShot
    BoxHead --> ZeroShot
    ObjectHead --> OneShot
    BoxHead --> OneShot
```

**Key Features:**
- **Open-Vocabulary**: Detect objects from free-text descriptions
- **CLIP Initialization**: Uses pretrained CLIP embeddings
- **Zero-Shot + One-Shot**: Support both text and image queries
- **Vision Transformer Backbone**: Replaces CNN with ViT for better scaling

**Sources:** [README.md:59](), [scenic/projects/README.md:106-112]()

The OWL-ViT project demonstrates Scenic's "heavy customization" pattern with custom training loops supporting differential privacy and per-example gradient clipping.

**Sources:** [scenic/projects/owl_vit/]() (directory reference from README)

---

## Point Cloud Models

Scenic implements Point Cloud Transformer (PCT) for processing 3D point cloud data without voxelization.

### PCT Architecture

PCT applies transformer attention directly to 3D point coordinates for classification and segmentation tasks.

```mermaid
graph TB
    subgraph "PCT Pipeline (projects/baselines/pointcloud/)"
        PointCloud["Input Point Cloud<br/>[B, N, 3]<br/>xyz coordinates"]
        
        InputEmbed["Input Embedding<br/>MLP projection"]
        Neighbors["K-Nearest Neighbors<br/>Local structure"]
        
        SABlock1["Self-Attention Block 1<br/>Local + global attention"]
        SABlock2["Self-Attention Block 2"]
        SABlock3["Self-Attention Block 3"]
        SABlock4["Self-Attention Block 4"]
        
        Performer["Performer Attention<br/>performer.py<br/>Sub-quadratic complexity"]
        
        ClassHead["Classification Head<br/>Global pooling + MLP"]
        SegHead["Segmentation Head<br/>Per-point classification"]
    end
    
    PointCloud --> InputEmbed
    InputEmbed --> Neighbors
    Neighbors --> SABlock1
    SABlock1 --> SABlock2
    SABlock2 --> SABlock3
    SABlock3 --> SABlock4
    
    SABlock1 -.->|uses| Performer
    SABlock2 -.->|uses| Performer
    SABlock3 -.->|uses| Performer
    SABlock4 -.->|uses| Performer
    
    SABlock4 --> ClassHead
    SABlock4 --> SegHead
```

**Key Techniques:**
- **Direct Point Processing**: No voxelization or 3D convolutions
- **Neighborhood Attention**: K-NN for local structure
- **Performer Attention**: Sub-quadratic attention for efficiency on large point clouds
- **Multi-Task**: Supports classification, segmentation, and normal estimation

**Sources:** [README.md:92](), [scenic/projects/README.md:121-125](), [scenic/projects/baselines/README.md:17]()

---

## Video Models

Scenic extends image models to video through temporal modeling, with ViViT as the flagship video architecture.

### ViViT (Video Vision Transformer)

ViViT explores multiple strategies for incorporating temporal information into Vision Transformers.

```mermaid
graph TB
    subgraph "ViViT Variants (projects/vivit/)"
        Video["Input Video<br/>[B, T, H, W, C]"]
        
        Tubelet["Tubelet Embedding<br/>3D conv (t×h×w)"]
        
        Model1["Model 1: Spatio-temporal<br/>Joint space-time attention"]
        Model2["Model 2: Factorized<br/>Spatial then temporal attention"]
        Model3["Model 3: Factorized Pool<br/>Spatial ViT + temporal transformer"]
        Model4["Model 4: Late Fusion<br/>Per-frame ViT + temporal fusion"]
        
        ClassHead["Classification Head<br/>Action recognition"]
    end
    
    Video --> Tubelet
    Tubelet --> Model1
    Tubelet --> Model2
    Tubelet --> Model3
    Tubelet --> Model4
    
    Model1 --> ClassHead
    Model2 --> ClassHead
    Model3 --> ClassHead
    Model4 --> ClassHead
```

**Factorization Strategies:**
1. **Spatio-temporal**: Single transformer with joint attention over space and time
2. **Factorized Encoder**: Separate spatial and temporal attention within each block
3. **Factorized Pool**: Spatial ViT followed by temporal transformer on pooled features
4. **Late Fusion**: Independent per-frame processing with late temporal aggregation

**Temporal Augmentation**: ViViT uses video-specific augmentations that maintain temporal consistency:
- SimCLR-style augmentation applied consistently across frames
- Random erasing with temporal coherence
- Crop-resize with temporal alignment

**Sources:** [README.md:46](), [scenic/projects/README.md:41-45](), [Diagram 1]()

---

## Multimodal Models

Scenic implements CLIP and extensions for vision-language learning and zero-shot transfer.

### CLIP Architecture

CLIP learns aligned vision and language representations through contrastive learning on image-text pairs.

```mermaid
graph TB
    subgraph "CLIP (projects/baselines/clip/)"
        Image["Images<br/>[B, H, W, C]"]
        Text["Text Descriptions<br/>[B, seq_len]"]
        
        VisionEncoder["Vision Encoder<br/>ViT or ResNet"]
        TextEncoder["Text Encoder<br/>Transformer"]
        
        ImageEmbed["Image Embeddings<br/>[B, D]<br/>L2 normalized"]
        TextEmbed["Text Embeddings<br/>[B, D]<br/>L2 normalized"]
        
        Similarity["Cosine Similarity Matrix<br/>[B, B]"]
        
        ContrastiveLoss["Contrastive Loss<br/>Symmetric cross-entropy"]
        
        ZeroShot["Zero-Shot Classification<br/>Match to class descriptions"]
        Retrieval["Image-Text Retrieval<br/>Nearest neighbor search"]
    end
    
    Image --> VisionEncoder
    Text --> TextEncoder
    VisionEncoder --> ImageEmbed
    TextEncoder --> TextEmbed
    
    ImageEmbed --> Similarity
    TextEmbed --> Similarity
    Similarity --> ContrastiveLoss
    
    ImageEmbed --> ZeroShot
    TextEmbed --> ZeroShot
    ImageEmbed --> Retrieval
    TextEmbed --> Retrieval
```

**Key Components:**
- **Dual Encoders**: Separate vision and text encoders (no early fusion)
- **Contrastive Learning**: Maximize similarity for positive pairs, minimize for negatives
- **Temperature Scaling**: Learnable temperature parameter for similarity scaling
- **L2 Normalization**: Embeddings normalized to unit sphere

**Applications:**
- **Zero-Shot Classification**: Match images to class name embeddings
- **Image-Text Retrieval**: Nearest neighbor search in joint embedding space
- **Transfer Learning**: Initialize downstream models (e.g., OWL-ViT)

**Sources:** [README.md:85](), [scenic/projects/baselines/README.md:11, 86-88](), [Diagram 3]()

### CLIP-Based Extensions

Several projects build on CLIP:
- **OWL-ViT**: Open-vocabulary object detection
- **UniVRD**: Visual relationship detection using CLIP embeddings
- **UnLoc**: Video localization with CLIP initialization

**Sources:** [scenic/projects/univrd/README.md:1-19](), [scenic/projects/README.md:163-167]()

---

## Common Architectural Components

Scenic models share common building blocks implemented in `model_lib/layers/`.

### Attention Layers

Transformer architectures rely on multi-head self-attention and MLP blocks:

```mermaid
graph LR
    subgraph "Standard Transformer Block Components"
        Input["Input [B, N, D]"]
        
        LN1["LayerNorm"]
        MHSA["MultiHeadDotProductAttention<br/>nn.MultiHeadDotProductAttention"]
        Dropout1["Dropout"]
        
        Add1["Residual Add"]
        
        LN2["LayerNorm"]
        MLP["MlpBlock<br/>attention_layers.MlpBlock<br/>Dense → Activation → Dropout → Dense"]
        Dropout2["Dropout"]
        
        Add2["Residual Add"]
        Output["Output [B, N, D]"]
    end
    
    Input --> LN1
    LN1 --> MHSA
    MHSA --> Dropout1
    Dropout1 --> Add1
    Input --> Add1
    
    Add1 --> LN2
    LN2 --> MLP
    MLP --> Dropout2
    Dropout2 --> Add2
    Add1 --> Add2
    Add2 --> Output
```

**Sources:** [scenic/projects/baselines/vit.py:82-141]()

### Regularization Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **StochasticDepth** | Layer dropout (drop entire residual paths) | [nn_layers.py:230-266]() |
| **Dropout** | Standard neuron dropout | Flax `nn.Dropout` |
| **LayerScale** | Per-layer learnable scaling (for MLP-Mixer) | [nn_layers.py:206-228]() |
| **SqueezeAndExcite** | Channel-wise feature recalibration | [nn_layers.py:152-185]() |

**Stochastic Depth**: Increasingly popular for training deep transformers, randomly dropping entire layers during training:

```python
# From nn_layers.py:247-265
@nn.compact
def __call__(self, x: jnp.ndarray, deterministic: Optional[bool] = None):
    broadcast_dims = range(1, x.ndim)
    return nn.Dropout(rate=self.rate, broadcast_dims=broadcast_dims)(x, deterministic)
```

The rate typically increases linearly with layer depth in ViT and Mixer implementations.

**Sources:** [scenic/model_lib/layers/nn_layers.py:230-266](), [scenic/projects/baselines/vit.py:154-156, 225-226]()

### Residual Connections

Scenic implements multiple residual connection types beyond simple addition:

```mermaid
graph TB
    subgraph "Residual Types (nn_layers.py:29-150)"
        Add["add: x + y<br/>Standard residual"]
        Highway["highway: gate·y + (1-gate)·x<br/>Learned gating"]
        ReZero["rezero: x + α·y<br/>Learnable scalar α"]
        SigTanh["sigtanh: x + σ(W_g·y)·tanh(U_g·y)<br/>Gated with tanh"]
        Gated["gated: (1-z)·x + z·h<br/>GRU-style gating"]
    end
```

Most models use standard `add` residuals, but these variants can improve training stability for very deep networks.

**Sources:** [scenic/model_lib/layers/nn_layers.py:29-150]()

---

## Model Implementation Patterns

### Extending Base Classes

All Scenic models follow a consistent pattern:

```mermaid
graph TB
    ConfigDict["ml_collections.ConfigDict<br/>Hyperparameters"]
    MetaData["Dataset Metadata<br/>num_classes, etc."]
    
    BaseModelClass["Task-Specific Base Class<br/>e.g., MultiLabelClassificationModel"]
    
    CustomModel["Custom Model Class<br/>e.g., ViTMultiLabelClassificationModel"]
    
    BuildMethod["build_flax_model()<br/>Constructs nn.Module"]
    LossMethod["loss_function()<br/>From base class"]
    MetricsMethod["get_metrics_fn()<br/>From base class"]
    
    FlaxModule["Flax nn.Module<br/>e.g., ViT class"]
    
    ConfigDict --> CustomModel
    MetaData --> CustomModel
    BaseModelClass --> CustomModel
    
    CustomModel --> BuildMethod
    CustomModel --> LossMethod
    CustomModel --> MetricsMethod
    
    BuildMethod --> FlaxModule
```

**Required Methods:**
- `build_flax_model()`: Returns a Flax `nn.Module` implementing the architecture
- `default_flax_model_config()`: (Optional) Provides default hyperparameters

**Inherited Methods from Base Classes:**
- `loss_function()`: Task-specific loss (e.g., cross-entropy for classification)
- `get_metrics_fn()`: Task-specific metrics (e.g., accuracy, precision)

**Sources:** [scenic/model_lib/README.md:1-62](), [scenic/projects/baselines/vit.py:332-441]()

### Parameter Initialization

Models support multiple initialization strategies:

1. **Random Initialization**: Default JAX/Flax initialization
2. **Pretrained Checkpoints**: Load from Scenic checkpoints
3. **AugReg Checkpoints**: Load ViT AugReg pretrained models
4. **Cross-Framework**: Initialize from TensorFlow, PyTorch, or other frameworks

Example loading AugReg parameters:

```python
# From vit.py:396-414
def load_augreg_params(self, train_state, params_path, model_cfg):
    """Loads parameters from an AugReg checkpoint."""
    restored_model_cfg = _get_augreg_cfg(params_path)
    # Validate configurations match
    assert tuple(restored_model_cfg.patches.size) == tuple(model_cfg.patches.size)
    
    # Load and unflatten parameters
    flattened = np.load(gfile.GFile(params_path, 'rb'))
    restored_params = flax.traverse_util.unflatten_dict(
        {tuple(k.split('/')): v for k, v in flattened.items()})
    restored_params['output_projection'] = restored_params.pop('head')
    
    # Merge with current parameters (handles classifier head, pos embeddings)
    params = flax.core.unfreeze(train_state.params)
    _merge_params(params, restored_params, model_cfg, restored_model_cfg)
    return train_state.replace(params=flax.core.freeze(params))
```

**Sources:** [scenic/projects/baselines/vit.py:396-441, 462-542]()

### Transfer Learning Surgery

When fine-tuning at different resolutions, position embeddings must be interpolated:

```mermaid
graph TB
    PretrainedPosEmb["Pretrained Pos Embeddings<br/>[1, 196, 768]<br/>14×14 grid at 224px"]
    
    ExtractGrid["Extract Spatial Grid<br/>Remove CLS token if present"]
    Reshape["Reshape to 2D<br/>[14, 14, 768]"]
    Interpolate["Scipy Zoom Interpolation<br/>Bilinear upsampling"]
    ReshapeBack["Reshape to 1D<br/>[1, 784, 768]"]
    AddCLS["Concatenate CLS Token<br/>If target uses CLS"]
    
    FinetuneModel["Fine-tune Model<br/>28×28 grid at 448px"]
    
    PretrainedPosEmb --> ExtractGrid
    ExtractGrid --> Reshape
    Reshape --> Interpolate
    Interpolate --> ReshapeBack
    ReshapeBack --> AddCLS
    AddCLS --> FinetuneModel
```

This enables smooth transfer across resolutions without retraining from scratch.

**Sources:** [scenic/projects/baselines/vit.py:483-542]()

---

## Model Testing

Scenic includes comprehensive tests for model architectures:

```mermaid
graph LR
    subgraph "Test Coverage"
        ForwardPass["Forward Pass Test<br/>test_vit.py:41-94<br/>test_mixer.py:59-99"]
        ShapeCheck["Output Shape Validation"]
        TrainMode["Training Mode (dropout)"]
        EvalMode["Evaluation Mode"]
        PosEmbedVariants["Position Embedding Variants<br/>learned_1d, sinusoidal_1d/2d, none"]
    end
    
    ForwardPass --> ShapeCheck
    ForwardPass --> TrainMode
    ForwardPass --> EvalMode
    ForwardPass --> PosEmbedVariants
```

Tests verify:
- Correct output shapes
- Training vs. evaluation mode differences
- Different positional embedding configurations
- Parameter count and memory usage

**Sources:** [scenic/projects/baselines/tests/test_vit.py:1-98](), [scenic/projects/baselines/tests/test_mixer.py:1-103](), [scenic/model_lib/layers/tests/test_nn_layers.py:1-103]()

---

## Summary

Scenic's model architecture system provides:

1. **Two-Tier Organization**: Well-tested baselines for standard architectures, flexible project structure for research
2. **Common Base Classes**: Task-specific abstractions (classification, segmentation, detection) with shared losses and metrics
3. **Modular Components**: Reusable layers (attention, MLP, regularization) across models
4. **Transfer Learning Support**: Position embedding interpolation, checkpoint format conversion, parameter surgery
5. **Production Readiness**: Pretrained checkpoints, comprehensive tests, documented best practices

This design enables rapid prototyping of new architectures while maintaining code quality and reproducibility.

**Sources:** [README.md:1-218](), [scenic/projects/README.md:199-249](), [Diagram 3 (Model System Architecture)]()

---

