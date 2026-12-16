<!-- source: DeepWiki mcp.deepwiki.com · repo babysor/MockingBird · page 7 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .vscode/launch.json
- Dockerfile
- datasets_download/CN.txt
- datasets_download/EU.txt
- datasets_download/US.txt
- datasets_download/datasets.sha256sum
- datasets_download/default.txt
- datasets_download/download.sh
- datasets_download/extract.sh
- docker-compose.yml
- models/synthesizer/vits_dataset.py
- utils/audio_utils.py
- vits.ipynb

</details>



This document provides guidance for developers who want to contribute to or modify the MockingBird voice cloning system. It covers development environment setup, workflow, debugging tools, and best practices. For information about using the system as an end-user, please refer to the [User Interfaces](#6) documentation.

## Development Environment Setup

MockingBird can be developed either locally or using Docker. The Docker approach is recommended for consistent environments across different platforms.

### Local Development Environment

To set up a local development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/babysor/MockingBird.git
   cd MockingBird
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install additional development dependencies:
   ```bash
   pip install webrtcvad-wheels
   ```

4. Configure your development environment to use the appropriate paths for datasets and models.

Sources: [Dockerfile:3-7]()

### Docker Development Environment

MockingBird provides a Docker environment for development, which ensures all dependencies are properly configured regardless of the host system.

```mermaid
flowchart TD
    subgraph "Docker Development Environment"
        A["Dockerfile"] --> B["Build Image"]
        B --> C["Docker Container"]
        D["docker-compose.yml"] --> E["Configure Services"]
        E --> C
        C --> F["Development Environment"]
        G[".dockerignore"] --> B
        H["Host Directories"] --> I["Volume Mounts"]
        I --> C
    end
    
    F --> J["Web Server"]
    F --> K["Training Processes"]
    F --> L["Model Inference"]
    
    H --> M["datasets/"]
    H --> N["synthesizer/saved_models/"]
```

To use the Docker environment:

1. Build the Docker image:
   ```bash
   docker build -t mockingbird .
   ```

2. Run a container with the appropriate volumes:
   ```bash
   docker run -it --gpus all -v ./datasets:/datasets -v ./synthesizer/saved_models:/workspace/synthesizer/saved_models -p 8080:8080 mockingbird
   ```

Alternatively, use docker-compose:
   ```bash
   docker-compose up
   ```

The Docker environment includes all required dependencies and GPU support for model training and inference.

Sources: [Dockerfile:1-17](), [docker-compose.yml:1-24](), [.dockerignore:1-4]()

## Development Workflow

### Code Structure Overview

```mermaid
graph TD
    subgraph "Code Organization"
        A["models/"] --> B["encoder/"]
        A --> C["synthesizer/"]
        A --> D["vocoder/"]
        E["utils/"] --> F["audio_utils.py"]
        E --> G["hparams.py"]
        E --> H["util.py"]
        I["web.py"] --> J["Web Interface"]
        K["demo_toolbox.py"] --> L["GUI Toolbox"]
        M["gen_voice.py"] --> N["CLI Interface"]
        O["train.py"] --> P["Model Training"]
    end
```

### Development Workflow

The typical development workflow for MockingBird involves:

1. **Code modification**: Implement new features or fix bugs
2. **Local testing**: Test changes using appropriate interfaces
3. **Model experimentation**: Use Jupyter notebooks for experimentation
4. **Training**: Train models with new code changes
5. **Validation**: Verify results with test cases

### Jupyter Notebook Development

Jupyter notebooks are a convenient way to experiment with model architectures, preprocessing, and inference. The repository includes example notebooks like `vits.ipynb` that demonstrate:

1. Loading models and configurations
2. Performing inference with different parameters
3. Visualizing outputs
4. Testing emotion embeddings
5. Preprocessing datasets

```python
# Example notebook usage for experimentation
from models.synthesizer.models.vits import Vits
import torch

# Load model configuration
hps = load_hparams_json("data/ckpt/synthesizer/vits5/config.json")

# Initialize model
model = Vits(
    len(symbols),
    hps["data"]["filter_length"] // 2 + 1,
    hps["train"]["segment_size"] // hps["data"]["hop_length"],
    n_speakers=hps["data"]["n_speakers"],
    **hps["model"])
```

Sources: [vits.ipynb:3-37]()

## Dataset Management

The development workflow often requires working with various datasets. MockingBird provides utilities for downloading, extracting, and preprocessing audio datasets.

```mermaid
flowchart LR
    subgraph "Dataset Processing Pipeline"
        A["download.sh"] --> B["Dataset Downloads"]
        B --> C["extract.sh"]
        C --> D["Extracted Audio Files"]
        D --> E["Preprocessing Scripts"]
        E --> F["Processed Features"]
        F --> G["Training Data"]
    end
    
    subgraph "Dataset Sources"
        H["CN Mirror"] --> A
        I["US Mirror"] --> A
        J["EU Mirror"] --> A
        K["Default Mirror"] --> A
    end
    
    subgraph "Processed Features"
        F --> L["Mel Spectrograms"]
        F --> M["Speaker Embeddings"]
        F --> N["Emotion Embeddings"]
    end
```

The repository includes scripts for downloading common datasets:

1. **Download**: Scripts in `datasets_download/` for different mirrors (CN, US, EU)
2. **Extraction**: `extract.sh` extracts downloaded archives correctly
3. **Preprocessing**: Convert raw audio to model-ready features

Environment variables control dataset handling:
- `DATASET_MIRROR`: Selects download mirror (default, CN, US, EU)
- `FORCE_RETRAIN`: Whether to force retraining regardless of existing models
- `TRAIN_DATASETS`: Space-separated list of datasets to use for training
- `TRAIN_SKIP_EXISTING`: Whether to skip already processed data

Sources: [datasets_download/download.sh:1-9](), [datasets_download/extract.sh:1-30](), [datasets_download/US.txt:1-8](), [Dockerfile:13-13]()

## Debugging Tools and Techniques

### VSCode Debugging Configurations

The repository contains VSCode launch configurations for common development tasks:

```mermaid
flowchart TD
    subgraph "VSCode Debugging"
        A[".vscode/launch.json"] --> B["Python: Web"]
        A --> C["Python: Demo Box"]
        A --> D["Python: Demo Box VC"]
        A --> E["Python: Vocoder Preprocess"]
        A --> F["Python: Vocoder Train"]
        A --> G["Python: Synth Train"]
        A --> H["Python: PPG Convert"]
        A --> I["Python: Vits Train"]
    end
    
    B --> J["web.py"]
    C --> K["demo_toolbox.py"]
    D --> L["demo_toolbox.py -vc"]
    E --> M["control/cli/vocoder_preprocess.py"]
    F --> N["control/cli/vocoder_train.py"]
    G --> O["train.py --type vits"]
    H --> P["run.py for PPG conversion"]
    I --> Q["train.py --type vits"]
```

You can use these configurations to:
1. Launch the web interface with debugger
2. Debug the toolbox interface
3. Debug model training processes
4. Debug preprocessing steps

For example, to debug the web interface:
1. Open VSCode
2. Select the "Python: Web" configuration
3. Start debugging with F5
4. Set breakpoints in `web.py` to examine variables and flow

Sources: [.vscode/launch.json:1-77]()

### Audio Processing Debugging

When developing audio processing features, you can use utility functions for visualizing and debugging:

```python
# Example for debugging audio processing
import matplotlib.pyplot as plt
import librosa.display
import numpy as np
from utils.audio_utils import load_wav_to_torch, spectrogram, spec_to_mel

# Load and visualize waveform
x = np.load("path/to/audio.npy")
plt.figure(figsize=(14, 5))
librosa.display.waveplot(x)

# Generate and visualize spectrogram
audio = torch.from_numpy(x.astype(np.float32))
audio_norm = audio.unsqueeze(0)
spec = spectrogram(audio_norm, 1024, 256, 1024, center=False)
spec = torch.squeeze(spec, 0)
mel = spec_to_mel(spec, 1024, 80, 16000, 0, None)

# Visualize mel spectrogram
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111)
im = ax.imshow(mel, interpolation="none")
```

The audio utilities in `utils/audio_utils.py` provide functions for loading, processing, and visualizing audio data, which are essential for debugging audio-related issues.

Sources: [utils/audio_utils.py:1-99](), [vits.ipynb:410-442]()

### Dataset Debugging

When debugging dataset issues, you can:

1. Examine dataset samples:
```python
dataset = VitsDataset("path/to/metadata.txt", hparams)
text, spec, wav, sid, emo = dataset[0]  # Get first sample
```

2. Inspect data loading and collation:
```python
collate_fn = VitsDatasetCollate()
batch = collate_fn([dataset[i] for i in range(4)])
text_padded, text_lengths, spec_padded, spec_lengths, wav_padded, wav_lengths, sid, emo = batch
```

Sources: [models/synthesizer/vits_dataset.py:1-264]()

## Contributing Best Practices

When contributing to MockingBird:

1. **Test thoroughly**: Use the provided debugging tools to validate your changes
2. **Respect code structure**: Follow the existing modular architecture
3. **Document changes**: Add comments and update documentation
4. **Performance considerations**: Audio processing and machine learning are resource-intensive, so optimize where possible
5. **Backward compatibility**: Ensure your changes don't break existing functionality

## Experimentation with Model Parameters

For model development, the Jupyter notebooks provide an excellent environment for experimentation:

```python
# Example for experimenting with different emotions
txt = "我们将其拓展到文本驱动数字人形象领域"

# Test with different emotion embeddings
tts(txt, emotion='emo-T0055G4906S0052.wav_00.npy', sid=100)  # Normal
tts(txt, emotion='emo-15_4581_20170825202626.wav_00.npy', sid=100)  # Sad
tts(txt, emotion='emo-T0055G2412S0498.wav_00.npy', sid=100)  # Happy
tts(txt, emotion='emo-T0055G1344S0160.wav_00.npy', sid=100)  # Angry
```

Sources: [vits.ipynb:89-109]()

## Conclusion

This document provides an overview of the development process for MockingBird. For more specific information about individual components, refer to the relevant documentation pages:

- [Encoder](#2.1) for details on the encoder component
- [Synthesizer](#2.2) for details on the synthesizer component
- [Vocoder](#2.3) for details on the vocoder component
- [Docker Environment](#7.1) for more detailed Docker setup instructions
- [Debugging](#7.2) for more detailed debugging techniques

---

