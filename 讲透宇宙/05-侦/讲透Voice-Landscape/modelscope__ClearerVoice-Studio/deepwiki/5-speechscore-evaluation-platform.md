<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ClearerVoice-Studio · page 5 SpeechScore Evaluation Platform · fetched 2026-12-09 -->

# SpeechScore Evaluation Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechscore/README.md](speechscore/README.md)

</details>



## Overview

SpeechScore is the speech quality assessment component of the ClearerVoice-Studio toolkit. It provides researchers and developers with a comprehensive set of speech quality metrics to evaluate and compare the performance of various speech processing algorithms and models. This wiki page documents the architecture, features, and usage of the SpeechScore platform.

For information about using pre-trained models for speech processing tasks, see [ClearVoice Inference Platform](#2).

Sources: [README.md:52-60]()

## Architecture

SpeechScore is designed as a modular evaluation platform that supports multiple speech quality metrics. The platform follows a simple yet flexible architecture that allows for easy extension with new metrics.

### System Architecture

```mermaid
graph TD
    subgraph "ClearerVoice-Studio"
        CV["ClearVoice"]
        TR["Train"]
        SS["SpeechScore"]
        
        CV --- TR
        CV --- SS
        TR --- SS
    end
    
    User(["User"]) --> SS
    
    subgraph "Inputs"
        Test["Test Audio"]
        Ref["Reference Audio"]
    end
    
    Test --> SS
    Ref --> SS
    
    subgraph "SpeechScore Components"
        SCore["SpeechScore Class"]
        SBase["ScoreBasis Class"]
        Metrics["Speech Quality Metrics"]
    end
    
    SCore --> SBase
    SBase --> Metrics
    
    SS --> Results["Evaluation Results"]
```

Sources: [README.md:52-60](), [speechscore/basis.py:1-42]()

### Core Components

The SpeechScore platform consists of three main components:

1. **SpeechScore Class**: The main interface that users interact with to evaluate speech quality metrics.
2. **ScoreBasis Class**: The base class for all speech quality metrics.
3. **Metric Implementations**: Individual implementations of speech quality metrics that inherit from ScoreBasis.

```mermaid
classDiagram
    class SpeechScore {
        +__init__(metrics_list)
        +__call__(test_path, reference_path, window, score_rate, return_mean)
    }
    
    class ScoreBasis {
        +score_rate: int
        +intrusive: bool
        +name: str
        +windowed_scoring(audios, score_rate)
        +scoring(data, window, score_rate)
    }
    
    class MetricImplementations {
        SNR
        PESQ
        STOI
        DNSMOS
        SISDR
        etc...
    }
    
    SpeechScore --> ScoreBasis: uses
    ScoreBasis <|-- MetricImplementations: implements
```

Sources: [speechscore/basis.py:1-42](), [speechscore/demo.py:1-38]()

## Supported Metrics

SpeechScore supports a comprehensive set of speech quality metrics, each designed to evaluate different aspects of speech quality. The supported metrics can be categorized as follows:

| Category | Metrics | Description |
|----------|---------|-------------|
| Signal Quality | SNR, SSNR | Signal-to-Noise Ratio metrics that measure the level of desired signal relative to background noise |
| Perceptual Quality | PESQ, NB_PESQ, DNSMOS | Metrics that correlate with human perception of speech quality |
| Intelligibility | STOI | Short-Time Objective Intelligibility measure |
| Source Separation | SISDR, BSSEval | Metrics for evaluating source separation performance |
| Spectral Distortion | LSD, MCD | Measures of spectral distance between reference and processed speech |
| Speech Quality | CSIG, CBAK, COVL | Composite measures of signal quality, background noise, and overall quality |
| Log-likelihood | LLR | Log-Likelihood Ratio measure |
| Reverb Quality | SRMR | Speech-to-Reverberation Modulation energy Ratio |
| Frame-wise | FWSEGSNR | Frame-wise Segmental Signal-to-Noise Ratio |

Sources: [README.md:52-60](), [speechscore/demo.py:10-15]()

## Usage Guide

### Basic Usage

Using SpeechScore involves two steps:
1. Initialize a SpeechScore object with the metrics you want to evaluate
2. Call the object with test and reference audio paths

Here's a simple example:

```python
from speechscore import SpeechScore

# Initialize SpeechScore with desired metrics
my_speech_score = SpeechScore([
    'PESQ', 'STOI', 'SNR', 'DNSMOS'
])

# Evaluate a single audio file
scores = my_speech_score(
    test_path='path/to/processed.wav', 
    reference_path='path/to/clean.wav'
)

# Print the results
print(scores)
```

This will output a dictionary containing the scores for each specified metric.

### Advanced Configuration

SpeechScore provides several advanced configuration options:

```mermaid
graph LR
    subgraph "SpeechScore Configuration"
        A["metrics_list"]
        B["test_path"]
        C["reference_path"]
        D["window"]
        E["score_rate"]
        F["return_mean"]
    end
    
    A --> SpeechScore["SpeechScore"]
    B --> SpeechScore
    C --> SpeechScore
    D --> SpeechScore
    E --> SpeechScore
    F --> SpeechScore
    
    SpeechScore --> Results["Evaluation Results"]
```

- **metrics_list**: List of metrics to evaluate (e.g., `['PESQ', 'STOI', 'SNR']`)
- **test_path**: Path to the processed audio file or directory
- **reference_path**: Path to the clean reference audio file or directory
- **window**: Time window in seconds for segmented evaluation (None for whole file)
- **score_rate**: Sample rate at which to compute the metrics
- **return_mean**: Whether to return the mean score across all files in a directory

Sources: [speechscore/demo.py:1-38]()

### Batch Processing

SpeechScore supports batch processing of multiple audio files by providing directories instead of single file paths:

```python
# Evaluate all audio files in directories
scores = my_speech_score(
    test_path='path/to/processed_files/', 
    reference_path='path/to/clean_files/',
    return_mean=True
)

# Print the mean scores
print(scores['Mean_Score'])
```

This will process all matching audio files in the directories and return the results. If `return_mean=True`, it will also include the mean scores across all files.

Sources: [speechscore/demo.py:30-37]()

## Implementation Details

### ScoreBasis Class

The `ScoreBasis` class serves as the foundation for all metric implementations. It provides common functionality such as resampling and windowing, and defines the interface that metric implementations must follow.

Key elements of the `ScoreBasis` class:

- **score_rate**: The sampling rate at which the metric operates
- **intrusive**: Boolean indicating whether the metric requires a reference signal
- **name**: Name of the metric
- **windowed_scoring()**: Abstract method to be implemented by metric subclasses
- **scoring()**: Method that handles resampling and windowing before calling `windowed_scoring()`

```mermaid
graph TD
    subgraph "ScoreBasis Processing Flow"
        Input["Input Audio Data"] --> Resampling["Resampling<br>(if needed)"]
        Resampling --> Windowing["Windowing<br>(if specified)"]
        Windowing --> MetricComputation["Metric Computation<br>(windowed_scoring)"]
        MetricComputation --> Results["Results"]
    end
```

Sources: [speechscore/basis.py:1-42]()

### Audio Format Support

SpeechScore works with audio files in WAV or FLAC format. When loaded, audio data is represented as a dictionary with the following structure:

```
{
    'audio': [array_of_test_audio, array_of_reference_audio],
    'rate': sample_rate
}
```

The `audio` field contains numpy arrays representing the audio samples, while the `rate` field indicates the sample rate of the audio.

Sources: [speechscore/basis.py:16-42]()

## Integration with ClearerVoice-Studio

SpeechScore is designed to work seamlessly with other components of ClearerVoice-Studio:

- **With ClearVoice**: Evaluate the quality of processed speech from pre-trained models
- **With Train**: Assess model performance during training and validation

This integration enables users to develop, train, and evaluate speech processing models in a unified framework.

```mermaid
graph TD
    subgraph "ClearerVoice-Studio Workflow"
        A["1. Train Models<br>(Train Platform)"] --> B["2. Process Speech<br>(ClearVoice)"]
        B --> C["3. Evaluate Results<br>(SpeechScore)"]
        C --> D["4. Refine Models<br>(Train Platform)"]
        D --> B
    end
```

Sources: [README.md:32-60]()

## Summary

The SpeechScore Evaluation Platform provides a comprehensive suite of speech quality metrics for evaluating speech processing algorithms and models. Its modular design allows for easy extension with new metrics, and its integration with other components of ClearerVoice-Studio enables a seamless workflow for speech processing research and development.

By using SpeechScore, researchers and developers can objectively compare the performance of different speech processing methods and make informed decisions about which approaches are most suitable for their applications.

Sources: [README.md:52-60](), [speechscore/demo.py:1-38](), [speechscore/basis.py:1-42]()

---

