<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page Vision Models and Transfer Learning · fetched 2026-11-19 -->

# Vision Models and Transfer Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/all.py](fastai/vision/all.py)
- [fastai/vision/learner.py](fastai/vision/learner.py)
- [fastai/vision/models/__init__.py](fastai/vision/models/__init__.py)
- [fastai/vision/models/all.py](fastai/vision/models/all.py)
- [fastai/vision/models/tvm.py](fastai/vision/models/tvm.py)
- [fastai/vision/models/unet.py](fastai/vision/models/unet.py)
- [fastai/vision/models/xresnet.py](fastai/vision/models/xresnet.py)
- [nbs/11_vision.models.xresnet.ipynb](nbs/11_vision.models.xresnet.ipynb)
- [nbs/15a_vision.models.unet.ipynb](nbs/15a_vision.models.unet.ipynb)
- [nbs/21_vision.learner.ipynb](nbs/21_vision.learner.ipynb)

</details>



This document details how fastai implements vision models and transfer learning, covering the architecture, components, and key functions that enable effective transfer learning for computer vision tasks. This includes how models are structured, modified, and trained with pretrained weights.

For information on vision data loading, see [Vision Data Loading](#3.1.1), and for image augmentation techniques, see [Image Augmentation](#3.1.2).

## Core Architecture

The vision model architecture in fastai follows a modular body-head design that facilitates transfer learning [fastai/vision/learner.py:74-87]():

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        input["InputImages"] --> body["ModelBody"]
        body --> features["ExtractedFeatures"]
        features --> head["TaskSpecificHead"]
        head --> output["ModelOutput"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        pretrained["models.resnet34"] --> cut["cut_model()"]
        cut --> model_body["create_body()"]
        model_body --> combined["nn.Sequential"]
        custom_head["create_head()"] --> combined
        combined --> learner["Learner"]
    end
```

The architecture separates feature extraction (`create_body`) from task-specific layers (`create_head`), allowing you to reuse pretrained knowledge while adapting models to new tasks [fastai/vision/learner.py:82-110]().

Sources:
- [fastai/vision/learner.py:74-110]()

---

## Creating Model Bodies and Transfer Learning

The `create_body` function cuts a pretrained model to create a feature extraction body and updates its first layer when necessary [fastai/vision/learner.py:82-88]():

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        create_body["create_body(model, n_in, pretrained, cut)"] --> update["_update_first_layer(model, n_in, pretrained)"]
        update --> check_cut["Determine cut point via has_pool_type()"]
        check_cut --> cut["cut_model(model, cut)"]
        cut --> return["Return Model Body"]
    end
```

### Handling Different Input Channels

When working with non-RGB images (e.g., single-channel grayscale or multi-spectral images), `_update_first_layer` automatically adapts the first `nn.Conv2d` layer while intelligently transferring or adjusting pretrained weights [fastai/vision/learner.py:60-72]():

- **1 channel**: Sums weights across the channel dimension (`dim=1`) [fastai/vision/learner.py:48-50]().
- **2 channels**: Multiplies the first 2 channels by `1.5` [fastai/vision/learner.py:51-53]().
- **4+ channels**: Keeps the first 3 channel weights and zero-initializes the remaining channels [fastai/vision/learner.py:54-57]().

Sources:
- [fastai/vision/learner.py:44-88]()

---

## Custom Heads and Model Assembly

The `create_head` function builds a custom head for specific tasks using pooling, flattening, dropout, and linear layers [fastai/vision/learner.py:90-110]():

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        create_head["create_head(nf, n_out, lin_ftrs, ps, ...)"] --> pool_chk{"pool?"}
        pool_chk -->|Yes| pool_layer["AdaptiveConcatPool2d / AdaptiveAvgPool2d"]
        pool_chk -->|No| flat["Flatten()"]
        pool_layer --> flat
        flat --> lin_first_chk{"lin_first?"}
        lin_first_chk -->|Yes| lin_block["LinBnDrop with Dropout"]
        lin_first_chk -->|No| std_block["Standard Linear / BatchNorm / Dropout"]
        lin_block --> final_layer["Final nn.Linear & SigmoidRange"]
        std_block --> final_layer
    end
```

Models are assembled by combining the body and head via `add_head`, which initializes the head parameters using `apply_init` [fastai/vision/learner.py:154-162]().

Sources:
- [fastai/vision/learner.py:90-110]()

---

## XResNet Models

fastai implements `XResNet` inside [nbs/11_vision.models.xresnet.ipynb:81-114](), incorporating improvements from the "Bag of Tricks for Image Classification" paper:

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        XResNet["XResNet(nn.Sequential)"] --> stem["Stem Layers (3 ConvLayers)"]
        stem --> pool["MaxPool"]
        pool --> blocks["_make_blocks() (ResBlocks)"]
        blocks --> adaptive["AdaptiveAvgPool"]
        adaptive --> flat["Flatten"]
        flat --> drop["nn.Dropout"]
        drop --> linear["nn.Linear"]
    end
```

Key features of `XResNet`:
- Modified stem convolutions replacing a single large stride-2 convolution [nbs/11_vision.models.xresnet.ipynb:83-90]().
- Support for Squeeze-and-Excitation (`SEBlock`) and ResNeXt blocks (`SEResNeXtBlock`) [nbs/11_vision.models.xresnet.ipynb:169]().

Sources:
- [nbs/11_vision.models.xresnet.ipynb:31-114]()

---

## Dynamic UNet and Segmentation Models

For image segmentation tasks, fastai provides `DynamicUnet` in [nbs/15a_vision.models.unet.ipynb:57-97](), which builds a U-Net architecture on top of any pretrained encoder [nbs/15a_vision.models.unet.ipynb:53-56]():

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        encoder["Pretrained Encoder"] --> hooks["hook_outputs() on size-changing layers"]
        encoder --> middle["middle_conv (Bottleneck)"]
        middle --> unet_blocks["UnetBlock (PixelShuffle_ICNR + Skip Connections)"]
        unet_blocks --> resize["ResizeToOrig()"]
        resize --> final_conv["ConvLayer + ToTensorBase"]
    end
```

`UnetBlock` utilizes `PixelShuffle_ICNR` upsampling combined with feature maps captured via hooks from the encoder backbone [nbs/15a_vision.models.unet.ipynb:22-46]().

Sources:
- [nbs/15a_vision.models.unet.ipynb:22-97]()

---

## Timm Integration

fastai integrates with the `timm` library via `create_timm_model` and `TimmBody` [fastai/vision/learner.py:181-198]():

- `TimmBody` inspects the timm model configuration (`default_cfg`) to determine pooling requirements and calls `forward_features` if appropriate [fastai/vision/learner.py:181-198]().
- Passing a string architecture identifier to `vision_learner` automatically triggers timm model creation [fastai/vision/learner.py:218-246]().

Sources:
- [fastai/vision/learner.py:181-198]()

---

## Transfer Learning and Freezing Strategies

To facilitate transfer learning, fastai utilizes architecture-specific splitters that divide model parameters into groups for discriminative learning rates [fastai/vision/learner.py:116-151]():

```python
def _resnet_split(m): return L(m[0][:6], m[0][6:], m[1:]).map(params)
def _xresnet_split(m): return L(m[0][:3], m[0][3:], m[1:]).map(params)
```
[fastai/vision/learner.py:121-122]()

When `vision_learner` is invoked with `pretrained=True`, the model is automatically frozen via `learn.freeze()`, allowing training of only the head parameters before unfreezing the entire network for fine-tuning [fastai/vision/learner.py:218-246]().

Sources:
- [fastai/vision/learner.py:116-151]()
- [fastai/vision/learner.py:218-246]()

---

