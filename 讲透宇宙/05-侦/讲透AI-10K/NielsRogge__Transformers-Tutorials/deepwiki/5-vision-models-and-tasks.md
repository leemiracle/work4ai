<!-- source: DeepWiki mcp.deepwiki.com · repo NielsRogge/Transformers-Tutorials · page 5 Vision Models and Tasks · fetched 2026-11-19 -->

# Vision Models and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb](SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb)

</details>



## Purpose and Scope

This page provides an overview of the computer vision models and tasks covered in the Transformers-Tutorials repository. It documents the various vision transformer architectures, their capabilities, and how to use them for tasks like image segmentation, object detection, depth estimation, and image classification. For information about natural language processing models, see [NLP Models and Tasks](#4), and for multimodal vision-language models, see [Multimodal Models and Tasks](#7).

Sources: [README.md:1-141]()</code>

## Vision Models Overview

The repository includes tutorials and examples for a diverse range of vision transformer models, each designed for specific computer vision tasks. These models leverage the attention mechanism to process image data in novel ways compared to traditional convolutional approaches.

```mermaid
flowchart TD
    subgraph "Vision Models in Repository"
        segmentation["Segmentation Models"]
        detection["Object Detection Models"]
        depth["Depth Estimation Models"]
        classification["Classification Models"]
        other["Other Vision Models"]
    end

    segmentation --> segformer["SegFormer
    (Semantic Segmentation)"]
    segmentation --> maskformer["MaskFormer
    (Semantic/Panoptic Segmentation)"]
    segmentation --> mask2former["Mask2Former
    (Universal Image Segmentation)"]
    segmentation --> oneformer["OneFormer
    (Universal Image Segmentation)"]
    segmentation --> upernet["UPerNet
    (Semantic Segmentation)"]
    segmentation --> sam["SAM
    (Segment Anything Model)"]
    segmentation --> groupvit["GroupViT
    (Zero-shot Segmentation)"]
    segmentation --> clipseg["CLIPSeg
    (Zero-shot Segmentation)"]

    detection --> detr["DETR
    (Object Detection)"]
    detection --> cdetr["Conditional DETR
    (Object Detection)"]
    detection --> ddetr["Deformable DETR
    (Object Detection)"]
    detection --> yolos["YOLOS
    (Object Detection)"]

    depth --> dpt["DPT
    (Depth Estimation)"]
    depth --> glpn["GLPN
    (Depth Estimation)"]

    classification --> vit["Vision Transformer
    (Image Classification)"]
    classification --> convnext["ConvNeXT
    (Image Classification)"]
    classification --> dino["DINO
    (Self-supervised Vision)"]

    other --> videomae["VideoMAE
    (Video Classification)"]
    other --> vitmae["ViTMAE
    (Self-supervised Vision)"]
    other --> imagegpt["ImageGPT
    (Image Generation)"]
    other --> perceiver["Perceiver
    (Generic Transformer)"]
```

Sources: [README.md:21-137]()</code>

## Key Vision Tasks

The tutorials in the repository cover a wide range of computer vision tasks, each addressed by specific models. Below is a breakdown of the main tasks and the corresponding models:

| Task | Description | Key Models |
|------|-------------|------------|
| Semantic Segmentation | Classifying each pixel in an image into a predefined category | SegFormer, UPerNet |
| Instance Segmentation | Detecting and delineating each distinct object of interest | MaskFormer, Mask2Former |
| Panoptic Segmentation | Combining semantic and instance segmentation | MaskFormer, OneFormer |
| Object Detection | Identifying objects in images and locating them with bounding boxes | DETR, Conditional DETR, Deformable DETR, YOLOS |
| Depth Estimation | Predicting the distance of each pixel from the camera | DPT, GLPN |
| Image Classification | Assigning a class label to an entire image | Vision Transformer (ViT), ConvNeXT |
| Zero-shot Segmentation | Segmenting objects without specific training on target classes | GroupViT, CLIPSeg |
| Video Classification | Classifying the content of video sequences | VideoMAE, X-CLIP |

Sources: [README.md:21-137]()</code>

## Model Architectures and Capabilities

### Segmentation Models

Segmentation models in the repository are primarily transformer-based architectures that excel at pixel-level predictions.

```mermaid
flowchart LR
    subgraph "Segmentation Model Architecture"
        input["Input Image"] --> backbone["Transformer Backbone"]
        backbone --> decoder["Segmentation Decoder"]
        decoder --> output["Prediction Map"]
    end

    subgraph "Model Types"
        segformer["SegFormerForSemanticSegmentation
        Hierarchical Transformer + Lightweight MLP"]
        maskformer["MaskFormer
        Per-segment Mask Classification"]
        oneformer["OneFormer
        Unified Architecture for All Segmentation Types"]
    end

    segformer -.- backbone
    maskformer -.- decoder
    oneformer -.- output
```

#### SegFormer

SegFormer is a hierarchical Transformer-based model designed for semantic segmentation. It combines the strengths of Transformers for global context modeling with an efficient design for dense prediction.

Key features:
- Hierarchical Transformer encoder that produces multi-scale features
- Lightweight MLP decoder that aggregates information from different layers
- Efficient architecture for real-time segmentation tasks

Tutorial examples:
- Inference with SegFormer for semantic segmentation
- Fine-tuning SegFormer on custom datasets

Sources: [README.md:99-101]()</code>

#### MaskFormer and Mask2Former

MaskFormer reframes segmentation as a mask classification problem. Instead of predicting a class for each pixel, it predicts a set of binary masks, each associated with a class label.

Key features:
- Per-segment mask prediction rather than per-pixel classification
- Capable of unified approach to semantic, instance, and panoptic segmentation
- Mask2Former extends this approach with improved performance

Tutorial examples:
- Inference with MaskFormer for semantic and panoptic segmentation
- Fine-tuning MaskFormer on custom datasets
- Inference with Mask2Former for universal image segmentation

Sources: [README.md:83-87]()</code>

### Object Detection Models

The repository includes several Transformer-based object detection models, primarily built around the DETR (DEtection TRansformer) architecture.

```mermaid
flowchart TD
    subgraph "DETR Architecture Family"
        input["Input Image"] --> backbone["CNN Backbone + Position Embedding"]
        backbone --> transformer["Transformer Encoder-Decoder"]
        transformer --> prediction["Prediction Heads"]
        prediction --> boxes["Bounding Boxes"]
        prediction --> classes["Class Predictions"]
    end

    subgraph "Variants"
        detr["DetrForObjectDetection
        Original DETR Architecture"]
        cdetr["ConditionalDetrForObjectDetection
        Conditional Cross-attention"]
        ddetr["DeformableDetrForObjectDetection
        Multi-scale Deformable Attention"]
        yolos["YolosForObjectDetection
        Pure Transformer Approach"]
    end

    detr -.- transformer
    cdetr -.- transformer
    ddetr -.- transformer
    yolos -.- backbone
```

#### DETR and Variants

DETR (DEtection TRansformer) introduced an end-to-end approach to object detection using Transformers, eliminating the need for hand-designed components like non-maximum suppression.

Key variants:
- Original DETR: First end-to-end Transformer model for object detection
- Conditional DETR: Improves convergence with conditional cross-attention
- Deformable DETR: Enhances efficiency with deformable attention mechanisms
- YOLOS: A pure Transformer approach inspired by Vision Transformer

Tutorial examples:
- Inference with various DETR models
- Fine-tuning DETR variants on custom datasets
- Evaluating performance on benchmark datasets

Sources: [README.md:30-35]()</code>

### Depth Estimation Models

The repository includes transformer-based models for monocular depth estimation, which predict the distance of each pixel from the camera in a single image.

Key models:
- DPT (Dense Prediction Transformer): Utilizes Vision Transformer features for dense depth prediction
- GLPN (Global-Local Path Network): Combines global context with local details for accurate depth estimation

Tutorial examples:
- Inference with DPT for monocular depth estimation
- Inference with GLPN for depth estimation

Sources: [README.md:36-38]()</code>

### Image Classification Models

Vision Transformer (ViT) and related models demonstrate the application of transformer architectures to image classification tasks.

Key models:
- Vision Transformer (ViT): Pure transformer approach for image classification
- ConvNeXT: Modernized CNN inspired by transformer designs
- DINO: Self-supervised Vision Transformer

Tutorial examples:
- Inference with ViT for image classification
- Fine-tuning ViT on CIFAR-10 using PyTorch Lightning
- Fine-tuning ViT using the 🤗 Trainer

Sources: [README.md:127-130]()</code>

## Common Usage Patterns

### Inference Workflow

Most vision models in the repository follow a similar inference pattern:

```mermaid
flowchart LR
    subgraph "Vision Model Inference Pipeline"
        img["Load Image"] --> feature["Feature Extractor/Processor"]
        feature --> model["Load Pre-trained Model"]
        model --> infer["Make Predictions"]
        infer --> post["Post-processing"]
        post --> vis["Visualization"]
    end

    subgraph "Model-specific Components"
        segprocessor["SegformerImageProcessor"]
        maskprocessor["MaskFormerImageProcessor"]
        detrprocessor["DetrImageProcessor"]
        vitprocessor["ViTImageProcessor"]
    end

    segprocessor -.- feature
    maskprocessor -.- feature
    detrprocessor -.- feature
    vitprocessor -.- feature
```

Key components:
1. **Image Loading**: Reading the image from file using PIL, OpenCV, or similar libraries
2. **Image Processing**: Converting the image to the format expected by the model using the appropriate feature extractor or processor
3. **Model Loading**: Instantiating the pre-trained model from the Hugging Face Hub
4. **Inference**: Passing the processed image through the model to get predictions
5. **Post-processing**: Converting raw model outputs to a usable format (e.g., segmentation masks, bounding boxes)
6. **Visualization**: Displaying or saving the results

Sources: [README.md:99-100]()</code>

### Fine-tuning Workflow

Fine-tuning vision models follows a common pattern across the repository:

```mermaid
flowchart TD
    subgraph "Fine-tuning Pipeline"
        data["Prepare Dataset"] --> preprocess["Define Preprocessing"]
        preprocess --> loader["Create DataLoader"]
        loader --> model["Initialize Pre-trained Model"]
        model --> train["Train/Fine-tune Model"]
        train --> eval["Evaluate Model"]
        eval --> save["Save Model"]
    end

    subgraph "Training Frameworks"
        pytorch["Native PyTorch"]
        lightning["PyTorch Lightning"]
        trainer["🤗 Trainer"]
    end

    pytorch -.- train
    lightning -.- train
    trainer -.- train
```

Key steps:
1. **Dataset Preparation**: Creating a custom dataset class that inherits from `torch.utils.data.Dataset`
2. **Preprocessing**: Defining transformations using the appropriate processor for the model
3. **DataLoader Creation**: Setting up mini-batch loading and processing
4. **Model Initialization**: Loading a pre-trained model with a modified head if necessary
5. **Training Loop**: Implementing the training code using native PyTorch, PyTorch Lightning, or the Hugging Face Trainer
6. **Evaluation**: Measuring performance on a validation set
7. **Model Saving**: Persisting the fine-tuned model for later use

Sources: [README.md:171-300]()</code>

## Example: Fine-tuning SegFormer

The repository includes a detailed example of fine-tuning SegFormer on a custom dataset, which demonstrates many of the common patterns for vision model fine-tuning.

```mermaid
flowchart TD
    subgraph "SegFormer Fine-tuning Workflow"
        data["Custom Dataset"] --> preprocess["Data Preprocessing"]
        preprocess --> split["Train/Val Split"]
        split --> processor["SegformerImageProcessor"]
        processor --> dataset["Create Dataset Class"]
        dataset --> loader["DataLoader Creation"]
        loader --> model["Initialize SegformerForSemanticSegmentation"]
        model --> optimizer["Define Optimizer/Scheduler"]
        optimizer --> train["Training Loop"]
        train --> eval["Evaluation"]
        eval --> save["Save Model"]
    end

    subgraph "Dataset Components"
        images["Image Files"]
        masks["Segmentation Masks"]
        classes["Class Mapping"]
    end

    images -.- data
    masks -.- data
    classes -.- preprocess
```

Key implementation aspects:
1. **Custom Dataset**: A PyTorch Dataset class handling image-mask pairs
2. **Preprocessing**: Using `SegformerImageProcessor` to normalize images and resize masks
3. **Model Initialization**: Loading pre-trained SegFormer with a task-specific segmentation head
4. **Training Loop**: Implementing forward pass, loss calculation, backward pass, and optimization
5. **Evaluation**: Computing performance metrics like mean IoU (Intersection over Union)

This pattern can be adapted to other vision models by substituting the appropriate model class and processor.

Sources: [README.md:99-101]()</code>

## Data Processing for Vision Models

Vision models in the repository utilize specific data processing techniques to handle image data effectively.

### Feature Extractors and Processors

Each vision model family typically has its own processor class that handles the transformation of raw images into the format expected by the model:

| Model Family | Processor Class | Key Functions |
|--------------|----------------|--------------|
| SegFormer | `SegformerImageProcessor` | Normalization, resizing, pixel masking |
| MaskFormer | `MaskFormerImageProcessor` | Image preprocessing, mask format conversion |
| DETR | `DetrImageProcessor` | Image normalization, target formatting |
| Vision Transformer | `ViTImageProcessor` | Resizing, normalization, pixel scaling |

The processors handle:
- Resizing images to the expected resolution
- Normalizing pixel values
- Converting segmentation masks to the appropriate format
- Preparing target labels for training
- Batching images for efficient processing

Sources: [README.md:171-234]()</code>

### Custom Dataset Implementation

Vision models typically use a PyTorch Dataset implementation that:
1. Manages access to image and annotation files
2. Applies the appropriate processor to images
3. Formats annotations (segmentation masks, bounding boxes, labels) for training
4. Handles image-annotation pairs during loading

Example of a typical dataset class structure:

```python
class SegmentationDataset(Dataset):
    def __init__(self, image_files, mask_files, processor):
        self.image_files = image_files
        self.mask_files = mask_files
        self.processor = processor

    def __len__(self):
        return len(self.image_files)

    def __getitem__(self, idx):
        image = Image.open(self.image_files[idx])
        mask = Image.open(self.mask_files[idx])
        
        # Apply processor to prepare inputs for the model
        processed = self.processor(
            images=image, 
            segmentation_maps=mask, 
            return_tensors="pt"
        )
        
        # Remove batch dimension
        inputs = {k: v.squeeze(0) for k, v in processed.items()}
        
        return inputs
```

Sources: [README.md:175-199]()</code>

## Training Approaches

The repository demonstrates three main approaches to training vision models:

1. **Native PyTorch**: Full control over the training loop with manual implementation of forward pass, loss calculation, gradient calculation, and parameter updates.

2. **PyTorch Lightning**: A more organized approach that abstracts the training loop into a LightningModule, handling device placement, distributed training, and other training utilities.

3. **Hugging Face Trainer**: A high-level API specifically designed for fine-tuning transformer models, which abstracts most of the training boilerplate while supporting features like mixed precision training.

The choice depends on the level of control needed and the complexity of the training setup.

Sources: [README.md:246-300]()</code>

## Performance Considerations

When working with vision transformer models, consider these performance aspects:

1. **Memory Usage**: Vision transformers often have high memory requirements due to self-attention operations on image patches. Use batch size appropriately based on available GPU memory.

2. **Inference Speed**: Many vision transformers are computationally intensive. For real-time applications, consider using efficient variants or models specifically designed for inference speed.

3. **Training Resources**: Fine-tuning vision transformers typically requires GPU acceleration. The repository examples are designed to work on standard GPU resources like those available in Google Colab.

4. **Model Size**: Vision transformer model sizes vary widely. Choose an appropriate model based on your resource constraints and accuracy requirements:
   - Smaller models: SegFormer-B0, MaskFormer with ResNet backbone
   - Larger models: SegFormer-B5, Mask2Former with Swin Transformer backbone

Sources: [README.md:1-141]()</code>

## Conclusion

The Transformers-Tutorials repository provides comprehensive examples of working with transformer-based vision models for a variety of tasks. The tutorials cover both inference and fine-tuning, making them valuable resources for applying these models to custom datasets and problems. For more detailed information about specific vision models, see the dedicated pages like [SegFormer for Image Segmentation](#5.1) and [MaskFormer for Segmentation Tasks](#5.2).

Sources: [README.md:1-141]()</code>

---

