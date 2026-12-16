<!-- source: DeepWiki mcp.deepwiki.com · repo d2l-ai/d2l-en · page 9 Applications and Case Studies · fetched 2026-11-19 -->

# Applications and Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_computer-vision/anchor.md](chapter_computer-vision/anchor.md)
- [chapter_computer-vision/bounding-box.md](chapter_computer-vision/bounding-box.md)
- [chapter_computer-vision/fcn.md](chapter_computer-vision/fcn.md)
- [chapter_computer-vision/fine-tuning.md](chapter_computer-vision/fine-tuning.md)
- [chapter_computer-vision/image-augmentation.md](chapter_computer-vision/image-augmentation.md)
- [chapter_computer-vision/multiscale-object-detection.md](chapter_computer-vision/multiscale-object-detection.md)
- [chapter_computer-vision/neural-style.md](chapter_computer-vision/neural-style.md)
- [chapter_computer-vision/object-detection-dataset.md](chapter_computer-vision/object-detection-dataset.md)
- [chapter_computer-vision/rcnn.md](chapter_computer-vision/rcnn.md)
- [chapter_computer-vision/semantic-segmentation-and-dataset.md](chapter_computer-vision/semantic-segmentation-and-dataset.md)
- [chapter_computer-vision/ssd.md](chapter_computer-vision/ssd.md)
- [chapter_multilayer-perceptrons/backprop.md](chapter_multilayer-perceptrons/backprop.md)
- [chapter_multilayer-perceptrons/dropout.md](chapter_multilayer-perceptrons/dropout.md)
- [chapter_multilayer-perceptrons/kaggle-house-price.md](chapter_multilayer-perceptrons/kaggle-house-price.md)
- [chapter_multilayer-perceptrons/mlp-implementation.md](chapter_multilayer-perceptrons/mlp-implementation.md)
- [chapter_multilayer-perceptrons/mlp.md](chapter_multilayer-perceptrons/mlp.md)
- [chapter_multilayer-perceptrons/numerical-stability-and-init.md](chapter_multilayer-perceptrons/numerical-stability-and-init.md)
- [chapter_natural-language-processing-applications/finetuning-bert.md](chapter_natural-language-processing-applications/finetuning-bert.md)
- [chapter_natural-language-processing-applications/index.md](chapter_natural-language-processing-applications/index.md)
- [chapter_natural-language-processing-applications/natural-language-inference-bert.md](chapter_natural-language-processing-applications/natural-language-inference-bert.md)
- [chapter_natural-language-processing-pretraining/bert-dataset.md](chapter_natural-language-processing-pretraining/bert-dataset.md)
- [chapter_natural-language-processing-pretraining/bert-pretraining.md](chapter_natural-language-processing-pretraining/bert-pretraining.md)
- [chapter_natural-language-processing-pretraining/bert.md](chapter_natural-language-processing-pretraining/bert.md)
- [chapter_natural-language-processing-pretraining/index.md](chapter_natural-language-processing-pretraining/index.md)

</details>



This page provides an overview of practical applications and case studies that demonstrate how the deep learning techniques covered in the D2L.ai book can be applied to real-world problems. We'll explore implementations of models across different domains including computer vision, natural language processing, and tabular data analysis.

These applications showcase both the breadth of deep learning capabilities and specific implementation details that make them work in practice. For foundational concepts and model architectures, see other sections of the documentation. For distributed training and performance optimization, see [Computational Performance](#7.3).

## Application Domains Overview

The D2L.ai codebase implements applications across three major domains:

```mermaid
flowchart TD
    Applications["Applications & Case Studies"]
    Applications --> TabularData["Tabular Data Analysis"]
    Applications --> ComputerVision["Computer Vision Applications"]
    Applications --> NLP["Natural Language Processing"]
    
    TabularData --> HousePrices["House Price Prediction"]
    
    ComputerVision --> ImageClass["Image Classification"]
    ComputerVision --> ObjDetection["Object Detection"]
    ComputerVision --> Segmentation["Semantic Segmentation"]
    ComputerVision --> StyleTransfer["Neural Style Transfer"]
    
    NLP --> NLI["Natural Language Inference"]
    NLP --> BERT["BERT Applications"]
    
    style Applications stroke-width:2px
```

Sources:
- [chapter_multilayer-perceptrons/kaggle-house-price.md]()
- [chapter_computer-vision/fine-tuning.md]()
- [chapter_computer-vision/object-detection-dataset.md]()
- [chapter_computer-vision/neural-style.md]()
- [chapter_natural-language-processing-applications/natural-language-inference-bert.md]()
- [chapter_natural-language-processing-applications/finetuning-bert.md]()

## Tabular Data Analysis: House Price Prediction

### The Kaggle House Prices Competition

One common business application of machine learning is predicting house prices based on features like square footage, neighborhood, number of bedrooms, etc. The D2L.ai codebase demonstrates this with the Kaggle House Prices competition, showing how to:

1. Process heterogeneous data with missing values 
2. Build and train models to predict continuous values
3. Submit predictions to the Kaggle platform
4. Use K-fold cross-validation for model evaluation

The implementation uses a custom `KaggleHouse` data module that handles data preprocessing, including:
- Standardizing numerical features
- Handling missing values
- Converting categorical features to one-hot encoding
- Transforming price predictions to logarithmic scale

```mermaid
flowchart LR
    RawData["Raw Housing Data"] --> Preprocess["Preprocess\nStandardize Features\nHandle Missing Values\nOne-hot Encoding"]
    Preprocess --> TrainModel["Train Linear Model\nwith K-fold Validation"]
    TrainModel --> LogTransform["Log Transform\nPredictions"]
    LogTransform --> KaggleSubmission["Kaggle\nSubmission"]
```

Sources:
- [chapter_multilayer-perceptrons/kaggle-house-price.md:125-169]()
- [chapter_multilayer-perceptrons/kaggle-house-price.md:175-201]()

### Implementation and Evaluation

The implementation defines a `KaggleHouse` class that:
1. Loads and preprocesses the data
2. Applies logarithmic transformation to price values to focus on relative errors
3. Provides data loaders for training and validation

The model evaluation utilizes K-fold cross-validation to get a more robust estimate of model performance. The final predictions for the test set are made by averaging predictions from all K models trained during cross-validation.

```python
def k_fold(trainer, data, k, lr):
    val_loss, models = [], []
    for i, data_fold in enumerate(k_fold_data(data, k)):
        model = d2l.LinearRegression(lr)
        model.board.yscale='log'
        if i != 0: model.board.display = False
        trainer.fit(model, data_fold)
        val_loss.append(float(model.board.data['val_loss'][-1].y))
        models.append(model)
    print(f'average validation log mse = {sum(val_loss)/len(val_loss)}')
    return models
```

Sources:
- [chapter_multilayer-perceptrons/kaggle-house-price.md:333-361]()
- [chapter_multilayer-perceptrons/kaggle-house-price.md:393-418]()

## Computer Vision Applications

### Object Detection

Object detection extends image classification by not only identifying what objects are present in an image but also locating them with bounding boxes. The D2L.ai codebase implements several object detection techniques:

1. **Single Shot Multibox Detection (SSD)**: A one-stage detector that directly predicts object classes and bounding box locations.
2. **Region-based CNNs (R-CNNs)**: Two-stage detectors that first propose regions of interest, then classify them.

#### Banana Detection Dataset

For demonstration purposes, the codebase includes a simple banana detection dataset with:
- 1000 training images with labeled banana locations
- Annotations in the form of bounding box coordinates and class labels

The dataset is implemented through the `BananasDataset` class that handles loading images and their corresponding labels.

```mermaid
flowchart TD
    subgraph "Object Detection Components"
        Anchors["Anchor Box Generation\n(multibox_prior)"]
        IoU["Intersection over Union\n(box_iou)"]
        LabelAssign["Anchor Box Labeling\n(assign_anchor_to_bbox)"]
        BboxPredict["Bounding Box Prediction\n(cls_predictor, bbox_predictor)"]
        
        Anchors --> IoU
        IoU --> LabelAssign
        LabelAssign --> BboxPredict
    end
    
    subgraph "Object Detection Models"
        TinySSD["TinySSD Model"]
        RCNN["R-CNN Family"]
        
        TinySSD --> Evaluate["Model Evaluation\n(Detection Accuracy)"]
        RCNN --> Evaluate
    end
    
    Anchors --> TinySSD
    BboxPredict --> TinySSD
```

Sources:
- [chapter_computer-vision/object-detection-dataset.md:15-145]()
- [chapter_computer-vision/anchor.md:41-119]()
- [chapter_computer-vision/ssd.md:82-128]()

#### Implementation Details

The object detection implementations use several important components:

1. **Anchor boxes**: Predefined boxes of different sizes and aspect ratios used as references for object prediction.
2. **Intersection over Union (IoU)**: A metric to measure the overlap between predicted and ground truth boxes.
3. **Class and bounding box predictors**: Network components that predict object classes and box coordinates.

The SSD implementation defines a `TinySSD` class that combines these components:

```python
class TinySSD(nn.Module):
    def __init__(self, num_classes, **kwargs):
        super(TinySSD, self).__init__(**kwargs)
        self.num_classes = num_classes
        # Initialize layers for feature extraction and prediction
        # ...
    
    def forward(self, X):
        anchors, cls_preds, bbox_preds = [None] * 5, [None] * 5, [None] * 5
        # Forward pass through each block
        # ...
        # Concatenate predictions from different scales
        # ...
        return anchors, cls_preds, bbox_preds
```

Sources:
- [chapter_computer-vision/ssd.md:476-531]()
- [chapter_computer-vision/anchor.md:234-256]()
- [chapter_computer-vision/rcnn.md:22-34]()

### Semantic Segmentation

Semantic segmentation is a computer vision task that assigns a class label to each pixel in an image, allowing for precise object localization and shape delineation.

#### Pascal VOC2012 Dataset

The D2L.ai codebase uses the Pascal VOC2012 dataset for semantic segmentation, which:
- Contains 20 foreground object classes and a background class
- Provides pixel-level annotations for each image
- Includes 1,464 images for training and 1,449 for validation

The dataset is processed by:
1. Reading RGB images and their corresponding segmentation masks
2. Converting segmentation masks to class indices
3. Resizing images and masks to a consistent size

```mermaid
flowchart LR
    VOCData["Pascal VOC2012 Dataset"] --> ReadImages["Read Images\nand Masks"]
    ReadImages --> Preprocess["Preprocess\nResize\nNormalize"]
    Preprocess --> VOCSegDataset["VOCSegDataset"]
    VOCSegDataset --> FCN["Fully Convolutional Network"]
    
    subgraph "FCN Architecture"
        Encoder["CNN Encoder\n(pretrained)"]
        FCL["1x1 Conv Layer\n(classes)"]
        TransConv["Transposed Conv\n(upsampling)"]
        
        Encoder --> FCL
        FCL --> TransConv
    end
```

Sources:
- [chapter_computer-vision/semantic-segmentation-and-dataset.md:40-144]()
- [chapter_computer-vision/fcn.md:49-67]()

#### Fully Convolutional Networks

The semantic segmentation implementation uses a Fully Convolutional Network (FCN) that:
1. Uses a pretrained CNN to extract image features
2. Transforms the number of channels to match the number of classes
3. Uses transposed convolution to upsample features back to the original image size

The model outputs predictions at the same resolution as the input image, where each pixel is assigned a class.

```python
class FCN(nn.Module):
    def __init__(self, num_classes):
        super(FCN, self).__init__()
        self.num_classes = num_classes
        # Use pretrained ResNet-34 as the encoder
        pretrained_net = torchvision.models.resnet34(pretrained=True)
        self.net = nn.Sequential(*list(pretrained_net.children())[:-2])
        # 1x1 convolution to change the number of channels
        self.conv_trans = nn.Conv2d(512, num_classes, kernel_size=1)
        # Transposed convolution for upsampling
        self.upsample = nn.ConvTranspose2d(
            num_classes, num_classes, kernel_size=64, padding=16,
            stride=32)
```

Sources:
- [chapter_computer-vision/fcn.md:128-168]()
- [chapter_computer-vision/fcn.md:178-210]()

### Neural Style Transfer

Neural style transfer is a technique that applies the stylistic elements of a style image to a content image while preserving the content's structure.

#### Principle and Implementation

The implementation uses a pretrained CNN (like VGG) to:
1. Extract content features from a content image
2. Extract style features (Gram matrices) from a style image
3. Optimize a generated image to match both content and style features

The loss function has three components:
- Content loss: Measures difference in content features
- Style loss: Measures difference in style features (Gram matrices)
- Total variation loss: Promotes smoothness in the generated image

```mermaid
flowchart TD
    ContentImg["Content Image"] --> PretrainedCNN["Pretrained CNN\n(VGG)"]
    StyleImg["Style Image"] --> PretrainedCNN
    PretrainedCNN --> ContentFeatures["Content Features"]
    PretrainedCNN --> StyleFeatures["Style Features\n(Gram Matrices)"]
    
    SynthesizedImg["Synthesized Image\n(Trainable Parameter)"] --> PretrainedCNN
    
    ContentFeatures --> ContentLoss["Content Loss"]
    StyleFeatures --> StyleLoss["Style Loss"]
    SynthesizedImg --> TVLoss["Total Variation Loss"]
    
    ContentLoss --> TotalLoss["Total Loss"]
    StyleLoss --> TotalLoss
    TVLoss --> TotalLoss
    
    TotalLoss --> Optimization["Optimization"]
    Optimization --> SynthesizedImg
```

Sources:
- [chapter_computer-vision/neural-style.md:42-67]()
- [chapter_computer-vision/neural-style.md:111-138]()

#### Case Study: Mount Rainier Landscape

The codebase demonstrates neural style transfer with a landscape photo of Mount Rainier and a style image of autumn oak trees. The implementation:
1. Initializes the synthesized image with the content image
2. Extracts features using a pretrained VGG-19 network
3. Iteratively updates the synthesized image to minimize the loss function

The result is a landscape image with the painterly style of the autumn oak trees painting.

Sources:
- [chapter_computer-vision/neural-style.md:30-39]()
- [chapter_computer-vision/neural-style.md:286-333]()

### Fine-Tuning for Image Classification

The D2L.ai codebase demonstrates fine-tuning, a transfer learning technique, with a hot dog recognition case study. The implementation:

1. Takes a pretrained model (like ResNet)
2. Replaces the final layer with a new layer for the target task
3. Trains the new layer from scratch while fine-tuning the pretrained layers

This approach is particularly effective when the target dataset is small compared to the source dataset used for pretraining.

```python
def get_net(devices):
    finetune_net = nn.Sequential()
    # Use pretrained ResNet-34 (without the final layer)
    finetune_net.features = torchvision.models.resnet34(pretrained=True)
    # Replace the final fully-connected layer for hot dog classification
    finetune_net.output_new = nn.Linear(
        finetune_net.features.fc.in_features, 2)
    finetune_net.features.fc = nn.Identity()
    # Copy parameters to devices
    finetune_net = finetune_net.to(devices[0])
    # Freeze feature layers or use a smaller learning rate
    for param in finetune_net.features.parameters():
        param.requires_grad = False
    return finetune_net
```

Sources:
- [chapter_computer-vision/fine-tuning.md:53-63]()
- [chapter_computer-vision/fine-tuning.md:172-234]()

## Natural Language Processing Applications

### BERT for Natural Language Inference

Natural Language Inference (NLI) is the task of determining the relationship between a premise and a hypothesis (entailment, contradiction, or neutral). The D2L.ai codebase demonstrates fine-tuning BERT for NLI:

1. Load a pretrained BERT model (smaller version for demonstration)
2. Add task-specific layers for NLI classification
3. Fine-tune the model on the Stanford Natural Language Inference (SNLI) dataset

```mermaid
flowchart TD
    BERTPretraining["BERT Pretraining\nMLM & NSP"]
    BERTPretraining --> PretrainedBERT["Pretrained BERT Model"]
    
    PretrainedBERT --> NLITask["BERT for NLI"]
    PretrainedBERT --> QATask["BERT for QA"]
    PretrainedBERT --> ClassTask["BERT for Text Classification"]
    
    NLITask --> BERTEncoder["BERT Encoder"]
    BERTEncoder --> MLPClassifier["MLP Classifier\n(3 classes)"]
    
    subgraph "Input Representation"
        Tokenization["Tokenizer"]
        Segments["Segment IDs"]
        Position["Position Encoding"]
        
        Tokenization --> BERT["BERT Input"]
        Segments --> BERT
        Position --> BERT
    end
```

Sources:
- [chapter_natural-language-processing-applications/natural-language-inference-bert.md:45-112]()
- [chapter_natural-language-processing-pretraining/bert.md:129-186]()

#### Implementation Details

The NLI with BERT implementation includes:

1. Loading a pretrained BERT model
2. Creating a custom dataset for SNLI that formats data for BERT input
3. Adding a classifier layer on top of BERT for the 3-class NLI task
4. Fine-tuning the entire model on the SNLI dataset

```python
class BERTClassifier(nn.Module):
    def __init__(self, bert):
        super(BERTClassifier, self).__init__()
        self.encoder = bert.encoder
        self.hidden = bert.hidden
        self.output = nn.Linear(self.hidden, 3)
        
    def forward(self, inputs):
        tokens_X, segments_X, valid_lens_x = inputs
        encoded_X = self.encoder(tokens_X, segments_X, valid_lens_x)
        return self.output(encoded_X[:, 0, :])
```

Sources:
- [chapter_natural-language-processing-applications/natural-language-inference-bert.md:278-310]()
- [chapter_natural-language-processing-applications/natural-language-inference-bert.md:338-358]()

### BERT Pretraining and Fine-Tuning

The D2L.ai codebase also covers BERT pretraining and how to fine-tune it for various NLP tasks:

#### Pretraining Tasks

BERT is pretrained on two tasks:
1. **Masked Language Modeling (MLM)**: Predict randomly masked tokens based on their context
2. **Next Sentence Prediction (NSP)**: Predict whether two sentences appear consecutively in the original text

The codebase implements these tasks using the WikiText-2 dataset:

```python
def _get_batch_loss_bert(net, loss, vocab_size, tokens_X,
                         segments_X, valid_lens_x,
                         pred_positions_X, mlm_weights_X,
                         mlm_Y, nsp_y):
    # Forward pass
    _, mlm_Y_hat, nsp_Y_hat = net(tokens_X, segments_X,
                                  valid_lens_x.reshape(-1),
                                  pred_positions_X)
    # Compute masked language model loss
    mlm_l = loss(mlm_Y_hat.reshape(-1, vocab_size), mlm_Y.reshape(-1)) *\
    mlm_weights_X.reshape(-1, 1)
    mlm_l = mlm_l.sum() / (mlm_weights_X.sum() + 1e-8)
    # Compute next sentence prediction loss
    nsp_l = loss(nsp_Y_hat, nsp_y)
    l = mlm_l + nsp_l
    return mlm_l, nsp_l, l
```

Sources:
- [chapter_natural-language-processing-pretraining/bert.md:306-325]()
- [chapter_natural-language-processing-pretraining/bert-pretraining.md:71-120]()
- [chapter_natural-language-processing-pretraining/bert-dataset.md:116-162]()

#### Fine-Tuning BERT for Various Tasks

The codebase demonstrates how to fine-tune BERT for different NLP applications:

1. **Sequence-Level Tasks** (e.g., text classification, NLI):
   - Use the `[CLS]` token representation
   - Add a task-specific classification layer

2. **Token-Level Tasks** (e.g., named entity recognition):
   - Use token representations from BERT
   - Add token-level classification layers

```python
def get_bert_encoding(net, tokens_a, tokens_b=None):
    tokens, segments = d2l.get_tokens_and_segments(tokens_a, tokens_b)
    token_ids = torch.tensor(vocab[tokens], device=devices[0]).unsqueeze(0)
    segments = torch.tensor(segments, device=devices[0]).unsqueeze(0)
    valid_len = torch.tensor(len(tokens), device=devices[0]).unsqueeze(0)
    encoded_X, _, _ = net(token_ids, segments, valid_len)
    return encoded_X
```

Sources:
- [chapter_natural-language-processing-applications/finetuning-bert.md:230-281]()
- [chapter_natural-language-processing-pretraining/bert.md:129-186]()

## Implementation Patterns and Best Practices

Across these applications, several implementation patterns and best practices emerge:

### Data Module Pattern

The codebase consistently uses a data module pattern to encapsulate data loading and preprocessing:

```python
class CustomDataset:
    def __init__(self, data_source, transform=None):
        # Initialize and preprocess data
        
    def __getitem__(self, index):
        # Return a specific example
        
    def __len__(self):
        # Return the dataset size
```

This pattern can be seen in `KaggleHouse`, `BananasDataset`, `VOCSegDataset`, and `SNLIBERTDataset` implementations.

### Model Architecture Patterns

The codebase uses consistent patterns for model architecture:

1. **Modular Design**: Models are broken down into reusable components
2. **Forward Method Pattern**: Clear separation of the forward pass logic
3. **Initialization Strategy**: Careful initialization to ensure training stability

### Training and Evaluation

Common training and evaluation patterns include:

1. **K-fold Cross-validation**: For robust model evaluation
2. **Fine-tuning Strategy**: Freezing or using different learning rates for different layers
3. **Loss Function Design**: Custom loss functions for specific tasks

These consistent patterns make it easier to understand and adapt the code for new applications.

Sources:
- [chapter_multilayer-perceptrons/kaggle-house-price.md:157-173]()
- [chapter_computer-vision/object-detection-dataset.md:108-140]()
- [chapter_computer-vision/ssd.md:476-531]()
- [chapter_natural-language-processing-applications/natural-language-inference-bert.md:278-310]()
- [chapter_multilayer-perceptrons/numerical-stability-and-init.md:292-319]()

## Summary

This page has provided an overview of the applications and case studies implemented in the D2L.ai codebase, covering:

1. **Tabular Data Analysis**: House price prediction using the Kaggle dataset
2. **Computer Vision Applications**: Object detection, semantic segmentation, neural style transfer, and fine-tuning for image classification
3. **Natural Language Processing**: BERT for natural language inference, BERT pretraining, and fine-tuning for various NLP tasks

These applications demonstrate how to apply deep learning techniques to practical problems, with complete implementations that cover data preprocessing, model architecture, training, and evaluation. The code follows consistent patterns and best practices that can be adapted to new applications.

Sources:
- All files reviewed in this document

---

