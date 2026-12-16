<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tflite-support · page 5 Audio Tasks · fetched 2026-11-17 -->

# Audio Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/python/task/audio/audio_classifier.py](tensorflow_lite_support/python/task/audio/audio_classifier.py)
- [tensorflow_lite_support/python/task/audio/audio_embedder.py](tensorflow_lite_support/python/task/audio/audio_embedder.py)
- [tensorflow_lite_support/python/task/text/text_embedder.py](tensorflow_lite_support/python/task/text/text_embedder.py)
- [tensorflow_lite_support/python/task/vision/image_classifier.py](tensorflow_lite_support/python/task/vision/image_classifier.py)
- [tensorflow_lite_support/python/task/vision/image_embedder.py](tensorflow_lite_support/python/task/vision/image_embedder.py)
- [tensorflow_lite_support/python/task/vision/object_detector.py](tensorflow_lite_support/python/task/vision/object_detector.py)
- [tensorflow_lite_support/python/test/task/audio/BUILD](tensorflow_lite_support/python/test/task/audio/BUILD)
- [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py](tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py)
- [tensorflow_lite_support/python/test/task/text/text_embedder_test.py](tensorflow_lite_support/python/test/task/text/text_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py](tensorflow_lite_support/python/test/task/vision/image_classifier_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_embedder_test.py](tensorflow_lite_support/python/test/task/vision/image_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py](tensorflow_lite_support/python/test/task/vision/object_detector_test.py)

</details>



This page provides an overview of the audio-related task libraries in the TensorFlow Lite Support repository. The audio tasks are specialized implementations that allow developers to easily integrate audio processing machine learning models into their applications across multiple platforms.

## Overview of Audio Tasks

The TensorFlow Lite Support repository provides two main audio task implementations:
1. **Audio Classifier** - For classifying audio samples into predefined categories
2. **Audio Embedder** - For extracting feature vectors (embeddings) from audio samples

These tasks follow the same architecture pattern as other modality-specific tasks in the repository (Vision Tasks and Text Tasks) by building on a common Base Task API.

```mermaid
graph TD
    subgraph "TFLite Support Architecture"
        BaseTaskAPI["Base Task API"]
        TFLiteEngine["TFLite Engine"]
        ProcessorSystem["Processor System"]
        
        TFLiteEngine --> BaseTaskAPI
        ProcessorSystem --> BaseTaskAPI
        
        BaseTaskAPI --> AudioTasks["Audio Tasks"]
        
        AudioTasks --> AudioClassifier["AudioClassifier"]
        AudioTasks --> AudioEmbedder["AudioEmbedder"]
    end
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py](), [tensorflow_lite_support/python/task/audio/audio_embedder.py]()

## Audio Task Components

Both audio tasks share common components and patterns for processing audio data. The following diagram shows the key components involved in audio tasks:

```mermaid
graph TD
    subgraph "Audio Task Components"
        AudioModel["TFLite Audio Model"]
        
        subgraph "Input Processing"
            TensorAudio["TensorAudio"]
            AudioRecord["AudioRecord"]
            AudioBuffer["AudioBuffer"]
        end
        
        subgraph "Task Classes"
            AudioClassifier["AudioClassifier"]
            AudioEmbedder["AudioEmbedder"]
        end
        
        subgraph "Options"
            BaseOptions["BaseOptions"]
            ClassificationOptions["ClassificationOptions"]
            EmbeddingOptions["EmbeddingOptions"]
        end
        
        subgraph "Results"
            ClassificationResult["ClassificationResult"]
            EmbeddingResult["EmbeddingResult"]
        end
        
        AudioRecord -->|"Provides data to"| TensorAudio
        TensorAudio -->|"Input for"| AudioClassifier
        TensorAudio -->|"Input for"| AudioEmbedder
        AudioBuffer -->|"C++ representation"| TensorAudio
        
        BaseOptions -->|"Configures"| AudioClassifier
        BaseOptions -->|"Configures"| AudioEmbedder
        ClassificationOptions -->|"Configures"| AudioClassifier
        EmbeddingOptions -->|"Configures"| AudioEmbedder
        
        AudioModel -->|"Loaded by"| AudioClassifier
        AudioModel -->|"Loaded by"| AudioEmbedder
        
        AudioClassifier -->|"Produces"| ClassificationResult
        AudioEmbedder -->|"Produces"| EmbeddingResult
    end
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py](), [tensorflow_lite_support/python/task/audio/audio_embedder.py](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py]()

## Audio Classifier

The AudioClassifier performs audio classification using a TensorFlow Lite model. It processes audio input and returns classification results, typically containing a list of categories with confidence scores.

### Key Components

| Component | Description |
|-----------|-------------|
| `AudioClassifier` | Main class that performs classification on audio |
| `AudioClassifierOptions` | Configuration options for the classifier |
| `ClassificationResult` | Output containing classification categories and scores |
| `TensorAudio` | Container for audio data compatible with TFLite models |
| `AudioRecord` | Utility for recording audio from device microphone |

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py]()

### Creating and Using an AudioClassifier

The AudioClassifier can be created either from a model file path or from options:

```python
# Method 1: Create from file
classifier = AudioClassifier.create_from_file(model_path)

# Method 2: Create from options
base_options = BaseOptions(file_name=model_path)
options = AudioClassifierOptions(base_options=base_options)
classifier = AudioClassifier.create_from_options(options)
```

To classify audio, you first need to create a TensorAudio object using the classifier's specifications, then load audio data into it, and finally call the classify method:

```python
# Create a TensorAudio instance with the required specifications
tensor_audio = classifier.create_input_tensor_audio()

# Load audio data into tensor_audio (e.g., from a file or recording)
# ...

# Classify the audio
result = classifier.classify(tensor_audio)

# Process the classification results
for classification in result.classifications:
    for category in classification.categories:
        print(f"Label: {category.category_name}, Score: {category.score}")
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:58-150]()

### Recording Audio for Classification

AudioClassifier provides convenient methods to create an AudioRecord instance configured with the correct parameters for the model:

```python
# Create an AudioRecord instance for recording audio
record = classifier.create_audio_record()

# Start recording
record.start_recording()

# Wait for sufficient data
# ...

# Stop recording
record.stop_recording()

# Get the recorded audio
tensor_audio = classifier.create_input_tensor_audio()
record.load_audio_data(tensor_audio)

# Classify
result = classifier.classify(tensor_audio)
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:97-115]()

## Audio Embedder

The AudioEmbedder extracts feature vectors (embeddings) from audio input using a TensorFlow Lite model. These embeddings capture semantic information from the audio and can be used for various downstream tasks such as similarity matching, clustering, or search.

### Key Components

| Component | Description |
|-----------|-------------|
| `AudioEmbedder` | Main class that performs embedding extraction from audio |
| `AudioEmbedderOptions` | Configuration options for the embedder |
| `EmbeddingResult` | Output containing embedding vectors |
| `FeatureVector` | Representation of the embedding feature vector |
| `TensorAudio` | Container for audio data compatible with TFLite models |
| `AudioRecord` | Utility for recording audio from device microphone |

Sources: [tensorflow_lite_support/python/task/audio/audio_embedder.py]()

### Creating and Using an AudioEmbedder

The AudioEmbedder can be created either from a model file path or from options:

```python
# Method 1: Create from file
embedder = AudioEmbedder.create_from_file(model_path)

# Method 2: Create from options
base_options = BaseOptions(file_name=model_path)
embedding_options = EmbeddingOptions(l2_normalize=True, quantize=False)
options = AudioEmbedderOptions(
    base_options=base_options,
    embedding_options=embedding_options
)
embedder = AudioEmbedder.create_from_options(options)
```

To extract embeddings from audio:

```python
# Create a TensorAudio instance with the required specifications
tensor_audio = embedder.create_input_tensor_audio()

# Load audio data into tensor_audio (e.g., from a file or recording)
# ...

# Extract embedding
result = embedder.embed(tensor_audio)

# Access the embedding vectors
embedding = result.embeddings[0]
feature_vector = embedding.feature_vector
```

Sources: [tensorflow_lite_support/python/task/audio/audio_embedder.py:57-132](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:101-146]()

### Computing Similarity Between Audio Samples

A common use case for audio embeddings is to compute the similarity between different audio samples:

```python
# Extract embeddings from two audio samples
result1 = embedder.embed(tensor_audio1)
result2 = embedder.embed(tensor_audio2)

# Compute cosine similarity between the embeddings
similarity = embedder.cosine_similarity(
    result1.embeddings[0].feature_vector,
    result2.embeddings[0].feature_vector
)

# Similarity score between -1 (completely different) and 1 (identical)
print(f"Similarity: {similarity}")
```

Sources: [tensorflow_lite_support/python/task/audio/audio_embedder.py:133-136](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:147-162]()

### Embedding Options

The AudioEmbedder supports additional configuration options that affect how embeddings are generated:

| Option | Description | Default |
|--------|-------------|---------|
| `l2_normalize` | Normalize embedding vectors to unit length (L2 norm = 1) | `False` |
| `quantize` | Quantize embedding values from float to uint8 for more efficient storage and comparison | `False` |

Sources: [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:101-129]()

## Audio Data Handling

Both audio tasks rely on common classes for handling audio data. The following diagram illustrates the audio data processing pipeline:

```mermaid
graph LR
    subgraph "Audio Processing Pipeline"
        AudioSource["Audio Source"]
        AudioRecord["AudioRecord"]
        TensorAudio["TensorAudio"]
        AudioBuffer["AudioBuffer"]
        Task["AudioClassifier/AudioEmbedder"]
        TFLiteModel["TFLite Model"]
        Result["ClassificationResult/EmbeddingResult"]
        
        AudioSource -->|"Recording"| AudioRecord
        AudioRecord -->|"Fills"| TensorAudio
        TensorAudio -->|"Contains"| AudioBuffer
        AudioBuffer -->|"Input to"| Task
        Task -->|"Uses"| TFLiteModel
        TFLiteModel -->|"Produces"| Result
    end
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:97-115](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:95-113]()

### TensorAudio

TensorAudio is a container class for audio data that is compatible with TensorFlow Lite models. It stores the audio data in a format that can be directly used by the model.

```python
# Create a TensorAudio instance with specific format and buffer size
audio_format = AudioFormat(channels=1, sample_rate=16000)
tensor_audio = TensorAudio(audio_format, buffer_size=16000)  # 1 second of audio at 16kHz

# Load audio data from a file
tensor_audio.load_from_file("audio.wav")

# Or load from an AudioRecord
record = AudioRecord(channels=1, sampling_rate=16000, buffer_size=16000)
record.start_recording()
# ... wait for recording ...
record.stop_recording()
record.load_audio_data(tensor_audio)
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:97-106](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:95-104]()

### AudioRecord

AudioRecord provides a convenient way to record audio from the device microphone with the specific configuration required by the model:

```python
# Create an AudioRecord instance
record = AudioRecord(channels=1, sampling_rate=16000, buffer_size=16000)

# Start recording
record.start_recording()

# Wait for sufficient data
# ...

# Stop recording
record.stop_recording()

# Load the recorded audio into a TensorAudio instance
tensor_audio = TensorAudio(audio_format, buffer_size=16000)
record.load_audio_data(tensor_audio)
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:107-115](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:105-113]()

## Integration with Other TFLite Support Components

Audio Tasks are designed to integrate seamlessly with other components in the TensorFlow Lite Support repository:

```mermaid
graph TD
    subgraph "Cross-Platform Integration"
        CppCore["C++ Core Implementation"]
        AudioClassifierCpp["C++ AudioClassifier"]
        AudioEmbedderCpp["C++ AudioEmbedder"]
        
        PyBindings["Python Bindings"]
        AudioClassifierPy["Python AudioClassifier"]
        AudioEmbedderPy["Python AudioEmbedder"]
        
        JNILayer["JNI Layer"]
        AudioClassifierJava["Java/Android AudioClassifier"]
        AudioEmbedderJava["Java/Android AudioEmbedder"]
        
        iOSLayer["iOS Layer"]
        AudioClassifieriOS["iOS AudioClassifier"]
        AudioEmbedderiOS["iOS AudioEmbedder"]
        
        CppCore --> AudioClassifierCpp
        CppCore --> AudioEmbedderCpp
        
        AudioClassifierCpp --> PyBindings
        AudioEmbedderCpp --> PyBindings
        
        PyBindings --> AudioClassifierPy
        PyBindings --> AudioEmbedderPy
        
        AudioClassifierCpp --> JNILayer
        AudioEmbedderCpp --> JNILayer
        
        JNILayer --> AudioClassifierJava
        JNILayer --> AudioEmbedderJava
        
        AudioClassifierCpp --> iOSLayer
        AudioEmbedderCpp --> iOSLayer
        
        iOSLayer --> AudioClassifieriOS
        iOSLayer --> AudioEmbedderiOS
    end
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py](), [tensorflow_lite_support/python/task/audio/audio_embedder.py]()

The Audio Tasks are implemented as part of the cross-platform architecture of TensorFlow Lite Support:

1. The core implementation is in C++
2. Python bindings provide the Python API (shown in this document)
3. JNI implementations provide the Java/Android API
4. Objective-C++ bridges provide the iOS API

This allows the same underlying implementation to be used across different platforms while providing idiomatic APIs for each platform.

## Key Considerations for Using Audio Tasks

When working with Audio Tasks, consider the following:

1. **Model Requirements**: Audio models have specific input requirements (channels, sample rate, buffer size). The `required_audio_format` and `required_input_buffer_size` properties help you determine these requirements.

2. **Audio Format Compatibility**: Make sure your audio data matches the format required by the model. The `create_input_tensor_audio()` method creates a TensorAudio instance with the correct format.

3. **Memory Management**: Audio data can be large. Be mindful of memory usage, especially on mobile devices.

4. **Real-time Processing**: For real-time applications, consider using smaller models or processing in chunks to reduce latency.

5. **Post-processing**: Results may need additional processing to be useful in your application (e.g., filtering based on confidence scores).

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:139-150](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:155-167]()

## Summary

Audio Tasks in TensorFlow Lite Support provide ready-to-use, cross-platform implementations for common audio processing tasks. The AudioClassifier allows you to classify audio into categories, while the AudioEmbedder extracts feature vectors that capture semantic information from audio. Both tasks share common components for handling audio data and follow the same pattern for creation and usage.

By using these task libraries, you can easily integrate audio processing capabilities into your applications without having to implement the complex pre/post-processing typically required for audio ML models.

---

