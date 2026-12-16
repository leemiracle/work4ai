<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · extra page Sound Classification · fetched 2026-11-19 -->

# Sound Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/turicreate/test/test_audio_functionality.py](src/python/turicreate/test/test_audio_functionality.py)
- [src/python/turicreate/toolkits/_image_feature_extractor.py](src/python/turicreate/toolkits/_image_feature_extractor.py)
- [src/python/turicreate/toolkits/_tf_utils.py](src/python/turicreate/toolkits/_tf_utils.py)
- [src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py](src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py](src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py)
- [src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py](src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py)
- [src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py](src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py](src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py)
- [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py)
- [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/sound_classifier.py)
- [src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py](src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py)
- [userguide/sound_classifier/README.md](userguide/sound_classifier/README.md)
- [userguide/sound_classifier/advanced-usage.md](userguide/sound_classifier/advanced-usage.md)
- [userguide/sound_classifier/export-coreml.md](userguide/sound_classifier/export-coreml.md)
- [userguide/sound_classifier/how-it-works.md](userguide/sound_classifier/how-it-works.md)

</details>



This page documents the Sound Classification toolkit in Turi Create, which enables the creation of machine learning models that can classify audio samples into predefined categories. This toolkit is designed for general sound classification tasks such as identifying environmental sounds (dog barking, car horn, etc.) and is not intended for speech recognition.

For information about other audio analysis capabilities, see [Audio Analysis](#4.3).

## Overview

The Sound Classifier takes audio data as input and outputs classification predictions. The model processes audio through a three-stage pipeline:

1. **Signal preprocessing** - Converts raw audio into a standardized format
2. **Deep feature extraction** - Uses a pre-trained neural network (VGGish) to extract audio features
3. **Custom neural network** - Trains a classifier on these features to predict class labels

This architecture enables high-quality audio classification while allowing for relatively fast training times.

```mermaid
flowchart TD
    subgraph "Sound Classification Pipeline"
        direction LR
        
        A[/"Input Audio Data"/] --> B["Signal Preprocessing"]
        B --> C["VGGish Feature Extraction"]
        C --> D["Custom Neural Network"]
        D --> E[/"Classification Result"/]
    end
    
    classDef inputs fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,E inputs;
```

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:234-233](). [userguide/sound_classifier/how-it-works.md:1-58]()

## Creating a Sound Classifier

### Basic Usage

The simplest way to create a sound classifier is to provide an SFrame with audio data and corresponding labels:

```python
import turicreate as tc

# Load audio data
data = tc.load_audio('path/to/audio_files/')

# Create the model
model = tc.sound_classifier.create(data, target='label', feature='audio')

# Make predictions
predictions = model.predict(test_data)
```

The `create` function handles all stages of the pipeline automatically, making it easy to get started.

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:235-479](). [userguide/sound_classifier/README.md:1-55]()

### Input Data Format

The Sound Classifier expects audio data in a specific format:

- Audio data should be provided as an SFrame column of dictionaries
- Each dictionary contains `sample_rate` (integer) and `data` (numpy array) keys
- The `load_audio()` function automatically loads audio files into this format

Example of correctly formatted audio data:
```
{'sample_rate': 16000, 'data': array([-12, 24, 36, ...], dtype=int16)}
```

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:192-199](), [src/python/turicreate/test/test_audio_functionality.py:28-119]()

## Sound Classifier Architecture

The Sound Classifier implements a three-stage pipeline for audio classification:

```mermaid
flowchart LR
    subgraph "Signal Processing Stage"
        direction TB
        SP1["Raw PCM Data"] --> SP2["Normalize to [-1.0, +1.0]"]
        SP2 --> SP3["Convert to Mono"]
        SP3 --> SP4["Resample to 16kHz"]
        SP4 --> SP5["Apply Hamming Window"]
        SP5 --> SP6["Compute Power Spectrum (FFT)"]
        SP6 --> SP7["Apply Mel Filter Banks"]
        SP7 --> SP8["Log Scaling"]
    end
    
    subgraph "VGGish Feature Extraction"
        VGG["Pre-trained CNN\n(modified VGGish)"]
    end
    
    subgraph "Custom Neural Network"
        CL1["Dense Layer (100 units)"] --> CL2["Dense Layer (100 units)"]
        CL2 --> CL3["Softmax Layer"]
    end
    
    SP8 --> VGG
    VGG --> CL1
```

Sources: [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:1-196](), [userguide/sound_classifier/how-it-works.md:1-58](), [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py:1-275]()

### 1. Signal Preprocessing

The first stage transforms raw audio data into a format suitable for neural networks:

- Converts PCM data to floating-point values normalized to [-1.0, +1.0]
- Converts stereo audio to mono by averaging channels
- Resamples audio to 16,000 Hz
- Divides audio into overlapping windows
- Applies a Hamming window function to each segment
- Computes the power spectrum using Fast Fourier Transform
- Applies Mel frequency filter banks
- Takes the natural logarithm of the resulting values

This preprocessing stage produces a 2D array of shape (96, 64) for each 975ms of audio.

Sources: [userguide/sound_classifier/how-it-works.md:12-32](), [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:29-72]()

### 2. VGGish Feature Extraction

The second stage uses a pre-trained convolutional neural network called VGGish:

- Developed by Google for audio analysis
- Architecture inspired by VGG image classification networks
- Consists of a series of convolution, activation, and pooling layers
- The original network is modified by removing the last three layers
- Outputs a feature vector of length 12,288 for each preprocessed audio segment
- These features capture high-level audio characteristics

This stage is not trained on the user's data; it uses pre-trained weights.

Sources: [userguide/sound_classifier/how-it-works.md:34-48](), [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:73-160]()

### 3. Custom Neural Network

The final stage is a fully-connected neural network that performs the classification:

- By default, consists of two dense layers with 100 units each
- Uses ReLU activation for hidden layers
- Final layer is a softmax layer with one unit per class
- This is the only part of the pipeline that is trained on the user's data
- Layer sizes can be customized via the `custom_layer_sizes` parameter

The output is a probability distribution over the class labels.

Sources: [userguide/sound_classifier/how-it-works.md:49-58](), [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py:15-115]()

## API Reference

### Creating a Model

The primary function for creating a sound classifier is:

```python
tc.sound_classifier.create(dataset, target, feature='audio', 
                          max_iterations=10, custom_layer_sizes=[100, 100],
                          validation_set='auto', batch_size=64)
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | SFrame | Input data containing audio and labels |
| `target` | string | Name of column with target labels |
| `feature` | string | Name of column with audio data or deep features |
| `max_iterations` | int | Maximum number of training iterations |
| `custom_layer_sizes` | list | List of integers specifying neural network layer sizes |
| `validation_set` | SFrame/string/None | Validation data, 'auto' to use 5% of training data |
| `batch_size` | int | Training batch size |

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:235-349]()

### Extracting Deep Features

For advanced usage or to improve performance when training multiple models:

```python
tc.sound_classifier.get_deep_features(audio_data, verbose=True)
```

This function performs the first two stages of the pipeline (signal preprocessing and VGGish feature extraction), allowing you to reuse these computationally expensive steps when training multiple models.

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:202-232](), [userguide/sound_classifier/advanced-usage.md:1-66]()

### Model Methods

The `SoundClassifier` class provides the following key methods:

| Method | Description |
|--------|-------------|
| `predict(dataset, output_type='class')` | Predicts class labels or probabilities |
| `classify(dataset)` | Returns predicted class label and probability |
| `evaluate(dataset, metric='auto')` | Evaluates model performance on test data |
| `export_coreml(filename)` | Exports the model for use with Core ML |
| `save(filename)` | Saves the model for later use with Turi Create |

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:625-978]()

## Model Evaluation

The `evaluate` method returns various performance metrics:

```python
metrics = model.evaluate(test_data)
```

The returned metrics include:

| Metric | Description |
|--------|-------------|
| `accuracy` | Overall classification accuracy |
| `auc` | Area under the ROC curve (macro average) |
| `precision` | Precision score (macro average) |
| `recall` | Recall score (macro average) |
| `f1_score` | F1 score (macro average) |
| `log_loss` | Log loss |
| `confusion_matrix` | Confusion matrix as an SFrame |
| `roc_curve` | ROC curve information as an SFrame |

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:673-821](), [src/python/turicreate/test/test_audio_functionality.py:360-375]()

## Integration with TensorFlow

The Sound Classifier uses TensorFlow under the hood for model training and inference:

```mermaid
flowchart TD
    subgraph "Sound Classifier Architecture"
        direction TB
        SC["tc.sound_classifier.create()"] --> SCP["SoundClassifier Class"]
        SCP -- "Feature Extraction" --> AFE["VGGishFeatureExtractor"]
        SCP -- "Model Training/Inference" --> SCTF["SoundClassifierTensorFlowModel"]
    end
    
    subgraph "TensorFlow Backend"
        SCTF --> TF["TensorFlow Graph\nCustom Neural Network"]
        AFE --> VGGTF["VGGish TensorFlow Model"]
    end
    
    subgraph "Core ML Export"
        SCP -- "export_coreml()" --> CMLP["CoreML Pipeline Model"]
        CMLP --> PP["Preprocessing Model"]
        CMLP --> FE["VGGish Feature Extractor"]
        CMLP --> NN["Custom Neural Network"]
    end
```

The implementation uses TensorFlow for:
- Running the VGGish model for feature extraction
- Training the custom neural network
- Making predictions with the trained model

On macOS 10.14+, the VGGish feature extraction uses Core ML instead of TensorFlow for faster performance.

Sources: [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py:1-275](), [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:73-196]()

## Core ML Export

The Sound Classifier can be exported to Core ML format for deployment to iOS or macOS applications:

```python
model.export_coreml('MySoundClassifier.mlmodel')
```

The exported model is a pipeline with three components:
1. A preprocessing model that converts raw audio to the required format
2. The VGGish feature extractor
3. The custom neural network for classification

Requirements for using the exported model:
- iOS 12+ or macOS 10.14+
- Input must be 975ms of audio data at 16kHz sample rate (15,600 samples)
- Audio must be mono (single channel)

You must also include the `libAudioPreprocessing.dylib` file in your application for the preprocessing stage.

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:823-977](), [userguide/sound_classifier/export-coreml.md:1-147]()

## Advanced Usage

### Reusing Deep Features

For tasks like cross-validation or hyperparameter tuning, you can extract deep features once and reuse them:

```python
# Extract deep features once
data['deep_features'] = tc.sound_classifier.get_deep_features(data['audio'])

# Train multiple models using these features
model1 = tc.sound_classifier.create(data, target='label', feature='deep_features')
model2 = tc.sound_classifier.create(data, target='label', feature='deep_features', 
                                  custom_layer_sizes=[200, 200])
```

This approach is significantly faster than repeatedly extracting features for each model.

Sources: [userguide/sound_classifier/advanced-usage.md:1-66](), [src/python/turicreate/test/test_audio_functionality.py:606-670]()

### Customizing the Neural Network

You can customize the architecture of the neural network by adjusting the `custom_layer_sizes` parameter:

```python
# A deeper network with three layers
model = tc.sound_classifier.create(data, target='label', feature='audio',
                                 custom_layer_sizes=[100, 100, 100])

# A wider network
model = tc.sound_classifier.create(data, target='label', feature='audio',
                                 custom_layer_sizes=[500, 500])
```

Larger networks can capture more complex patterns but require more data and training time. They also result in larger exported models.

Sources: [userguide/sound_classifier/advanced-usage.md:37-66](), [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:271-278]()

## Performance Considerations

- Audio preprocessing and feature extraction are computationally intensive
- Using `get_deep_features()` can save time when training multiple models
- Larger `custom_layer_sizes` increase model capacity but also training time
- On macOS 10.14+, feature extraction uses Core ML for faster performance
- The default batch size is 64, which can be adjusted based on available memory
- Clips shorter than 975ms cannot be classified and will return `None`

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:290-292](), [src/python/turicreate/test/test_audio_functionality.py:504-556]()

## Limitations

- Input audio must be at least 975ms in length for classification
- Not designed for speech recognition tasks
- Exported Core ML models only run on iOS 12+ and macOS 10.14+
- Performance depends on the quality and quantity of training data
- The pre-trained VGGish model cannot be fine-tuned on the user's data

Sources: [userguide/sound_classifier/how-it-works.md:34-48](), [src/python/turicreate/test/test_audio_functionality.py:504-556]()

---

