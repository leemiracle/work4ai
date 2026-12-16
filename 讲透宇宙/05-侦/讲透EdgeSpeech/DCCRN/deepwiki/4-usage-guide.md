<!-- source: DeepWiki mcp.deepwiki.com · repo maggie0830/DCCRN · page 4 Usage Guide · fetched 2026-11-25 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This document provides detailed instructions on how to use the DCCRN (Deep Complex Convolutional Recurrent Network) speech enhancement system for both training and inference purposes. For a general overview of the system architecture, refer to [System Architecture](#2), and for details about the training pipeline internals, see [Training Pipeline](#3).

## 1. Installation and Setup

### 1.1 Dependencies

The DCCRN system requires the following dependencies:

```
numpy==1.19.0
librosa==0.8.0
torch==1.6.0
torchaudio-contrib==0.1 (git+https://github.com/keunwoochoi/torchaudio-contrib@61fc6a804c941dec3cf8a06478704d19fc5e415a)
```

### 1.2 Environment Setup

1. Clone the repository
2. Install the dependencies using pip:
   ```bash
   pip install numpy==1.19.0 librosa==0.8.0 torch==1.6.0
   pip install git+https://github.com/keunwoochoi/torchaudio-contrib@61fc6a804c941dec3cf8a06478704d19fc5e415a
   ```

Sources: [README.md:4-9]()

## 2. Data Preparation

The DCCRN model is designed to work with the DNS Challenge dataset, which should be organized in the following directory structure:

```
-dns_datas/
    -clean/    # Contains clean speech audio files
    -noise/    # Contains noise audio files
    -noisy/    # Contains noisy speech audio files
```

Sources: [README.md:10-16]()

## 3. Training the Model

### 3.1 Configuration Parameters

Before running the training script, you need to modify key parameters in `train.py`:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dns_home` | Path to the DNS Challenge dataset directory | `r"F:\Traindata\DNS-Challenge\make_data"` |
| `save_file` | Directory to save model checkpoints | `"./logs"` |
| `batch_size` | Number of inputs to calculate | `400` |
| `load_batch` | Number of sounds loaded into memory | `100` |
| `device` | Computing device | `torch.device("cuda:0")` |
| `lr` | Learning rate | `0.001` |

**Note on batch_size and load_batch:**
Each speech file (16000*30 samples) is divided into 800 frames of 600 samples each (37.5ms per frame). The `load_batch` parameter defines how many audio files to load into memory at once, while `batch_size` defines how many frames to process in a single batch. Ensure that 800 is divisible by `batch_size` (i.e., use 800, 400, 200, 100, or 50).

Sources: [train.py:14-22](), [README.md:18-23]()

### 3.2 Training Process Diagram

```mermaid
graph TD
    A["Set Configuration Parameters"] --> B["Prepare Dataset"]
    B --> C["Initialize DCCRN Model"]
    C --> D["Set Up Optimizer and Loss"]
    D --> E["Run Training Loop"]
    E --> F["Save Trained Model"]
    
    subgraph "DataPreparation"
        B1["Split Train/Test Data<br>train_utils.get_train_test_name()"] --> B2["Load File Names<br>train_utils.get_all_names()"]
        B2 --> B3["Create Datasets<br>loader.WavDataset()"]
        B3 --> B4["Create DataLoaders"]
    end
    
    B --> B1
```

Sources: [train.py:25-37]()

### 3.3 Running the Training

1. Modify the configuration parameters in `train.py` to match your setup
2. Execute the training script:
   ```bash
   python train.py
   ```

The training process will:
1. Load and split the data (80% training, 20% testing)
2. Initialize the DCCRN model with the specified parameters
3. Train the model for up to 500 epochs
4. Save model checkpoints during training

Sources: [train.py:38-47]()

## 4. Model Configuration

The DCCRN model is configured through several parameters that control its architecture and behavior.

### 4.1 DCCRN Model Configuration Diagram

```mermaid
graph TD
    A["DCCRN_ Model"] --> B["STFT Parameters"]
    A --> C["Network Parameters"]
    A --> D["Runtime Settings"]
    
    subgraph "STFT_Parameters"
        B1["n_fft=512"]
        B2["hop_len=100 samples"]
        B3["win_length=400 samples"]
    end
    
    subgraph "Network_Parameters"
        C1["net_params from net_config.py"]
        C1 --> C2["Encoder/Decoder Structure"]
        C1 --> C3["LSTM Configuration"]
    end
    
    subgraph "Runtime_Settings"
        D1["batch_size"]
        D2["device (CPU/GPU)"]
    end
```

Sources: [train.py:39-41]()

### 4.2 Network Parameters

The DCCRN model architecture is configured through a dictionary returned by `net_config.get_net_params()`, which includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `filters` | Number of filters in each encoder/decoder layer | `[32, 64, 128, 256, 256, 256]` |
| `kernel_size` | Kernel size for each layer | `[5, 4, 4, 4, 4, 4]` |
| `stride` | Stride for each layer | `[2, 2, 2, 2, 2, 2]` |
| `padding` | Padding for each layer | `[2, 1, 1, 1, 1, 1]` |
| `padding_mode` | Type of padding | `'reflect'` |
| `rnn_layers` | Number of LSTM layers | `2` |
| `rnn_dims` | Dimension of LSTM hidden states | `128` |

Sources: [train.py:39-41]()

## 5. Inference with Trained Model

Once the model is trained, you can use it for speech enhancement. Here's the typical data flow during inference:

### 5.1 Inference Data Flow

```mermaid
flowchart LR
    A["Noisy Audio Input"] --> B["STFT Processing<br>(Short-Time Fourier Transform)"]
    B --> C["DCCRN Model"]
    C --> D["Complex Mask Generation"]
    D --> E["Apply Mask to Noisy STFT"]
    E --> F["ISTFT Processing<br>(Inverse STFT)"]
    F --> G["Enhanced Audio Output"]
```

### 5.2 Inference Code Example

To use the trained model for inference:

1. Load the trained model
2. Process your noisy audio through the model
3. Save or play the enhanced audio

```python
import torch
import module as model_cov_bn
import net_config
import librosa
import soundfile as sf

# Load the trained model
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
model = model_cov_bn.DCCRN_(
    n_fft=512, 
    hop_len=int(6.25 * 16000 / 1000), 
    net_params=net_config.get_net_params(), 
    batch_size=1,  # For inference, batch size is typically 1
    device=device, 
    win_length=int((25 * 16000 / 1000))
).to(device)

# Load the model weights
model.load_state_dict(torch.load('path/to/saved/model.pth'))
model.eval()

# Load noisy audio file
noisy_audio, sr = librosa.load('path/to/noisy/audio.wav', sr=16000)
noisy_tensor = torch.FloatTensor(noisy_audio).unsqueeze(0).to(device)

# Process through the model
with torch.no_grad():
    enhanced_audio = model(noisy_tensor).squeeze(0).cpu().numpy()

# Save the enhanced audio
sf.write('enhanced_audio.wav', enhanced_audio, sr)
```

## 6. Practical Considerations

### 6.1 Memory Requirements

The training process loads audio files in batches to manage memory usage. If you encounter memory issues:

1. Reduce the `load_batch` parameter to load fewer audio files at once
2. Reduce the `batch_size` parameter (ensure it divides 800 evenly)

Sources: [README.md:18-23]()

### 6.2 GPU Acceleration

DCCRN training benefits significantly from GPU acceleration:

1. Ensure your system has a CUDA-compatible GPU
2. Install the appropriate CUDA toolkit and cuDNN libraries for your PyTorch version
3. Verify GPU detection by checking the output of `torch.cuda.is_available()`

### 6.3 Data Splitting

By default, the system splits the DNS Challenge dataset into 80% training and 20% testing sets. This split is saved to `train_test_names.data` to ensure consistent splits across multiple training runs.

Sources: [train.py:25-31]()

## 7. Troubleshooting

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| Out of memory error | Reduce `load_batch` and/or `batch_size` |
| Slow training | Ensure you're using GPU acceleration; consider reducing network complexity |
| Poor enhancement results | Increase training epochs; ensure proper data preprocessing |
| CUDA errors | Check CUDA/PyTorch compatibility; update GPU drivers |

For more advanced development and modification of the DCCRN system, refer to the [Development Guide](#5).

---

