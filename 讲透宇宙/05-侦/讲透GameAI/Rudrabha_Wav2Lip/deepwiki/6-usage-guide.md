<!-- source: DeepWiki mcp.deepwiki.com · repo Rudrabha/Wav2Lip · page 6 Usage Guide · fetched 2026-11-12 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference.py

</details>



This guide provides practical instructions for using Wav2Lip to create accurately lip-synced videos. It covers installation, setting up the environment, using pre-trained models, and running inference on your videos. For information about the system architecture, see [Architecture and Components](#2).

## Installation and Setup

Before using Wav2Lip, you need to set up your environment with the necessary prerequisites and dependencies.

### Prerequisites

Based on the repository requirements:

- Python 3.6
- ffmpeg
- Various Python packages
- Pre-trained face detection model

### Installation Steps

```mermaid
flowchart TD
    A["Install Python 3.6"] --> B["Install ffmpeg"]
    B --> C["Clone Repository"]
    C --> D["Install Dependencies"]
    D --> E["Download Face Detection Model"]
    E --> F["Place Model in face_detection/detection/sfd/s3fd.pth"]
    F --> G["Download Wav2Lip Model Weights"]
```

1. Install Python 3.6
2. Install ffmpeg:
   ```bash
   sudo apt-get install ffmpeg
   ```
3. Clone the repository and install required packages:
   ```bash
   git clone https://github.com/Rudrabha/Wav2Lip
   cd Wav2Lip
   pip install -r requirements.txt
   ```
4. Download the pre-trained face detection model and place it in the correct path:
   ```
   face_detection/detection/sfd/s3fd.pth
   ```

Sources: [README.md:29-33]()

## Using Pre-trained Models

Wav2Lip provides several pre-trained models with different strengths.

### Model Types

| Model | Description | Purpose |
|-------|-------------|---------|
| Wav2Lip | Highly accurate lip-sync | Best for precision lip synchronization |
| Wav2Lip + GAN | Better visual quality with slightly lower lip-sync accuracy | Better for visual appearance |
| Expert Discriminator | Evaluates lip-sync accuracy | Used during training |
| Visual Quality Discriminator | Evaluates visual quality | Used in GAN training |

### Getting the Model Weights

Download the required model weights from the links provided in the repository and save them to a location of your choice. You'll reference these paths when running inference.

```mermaid
graph TD
    subgraph "Model Selection Guide"
        A["Choose Model Based on Requirements"]
        B["Wav2Lip"]
        C["Wav2Lip + GAN"]
        
        A --> B
        A --> C
        
        B -->|"Prefer if"| D["High Lip-Sync Accuracy is Priority"]
        C -->|"Prefer if"| E["Visual Quality is Priority"]
    end
```

Sources: [README.md:34-41]()

## Running Inference

Inference is the process of applying Wav2Lip to your videos. The basic workflow involves passing a face video and an audio source to the model.

### Basic Usage

The fundamental command for running inference:

```bash
python inference.py --checkpoint_path <model_weights_path> --face <video.mp4> --audio <audio_file>
```

The result will be saved (by default) in `results/result_voice.mp4`.

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        A["Input Video"] --> B["Face Detection"]
        C["Input Audio"] --> D["Mel Spectrogram Generation"]
        
        B --> E["Face Extraction & Processing"]
        D --> F["Audio Chunk Preparation"]
        
        E --> G["Wav2Lip Model"]
        F --> G
        
        G --> H["Face Reconstruction"]
        H --> I["Video Assembly"]
        I --> J["Final Output Video"]
    end
```

Sources: [inference.py:11-53](), [inference.py:181-278]()

### Command-line Options

Wav2Lip provides numerous parameters to fine-tune the inference process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--checkpoint_path` | Path to model weights | Required |
| `--face` | Video file with face to lip-sync | Required |
| `--audio` | Audio source for lip-syncing | Required |
| `--outfile` | Output video path | `results/result_voice.mp4` |
| `--static` | Use only first video frame | `False` |
| `--fps` | FPS for output (only for static images) | `25.0` |
| `--pads` | Padding for detected face (top, bottom, left, right) | `[0, 10, 0, 0]` |
| `--face_det_batch_size` | Batch size for face detection | `16` |
| `--wav2lip_batch_size` | Batch size for Wav2Lip model | `128` |
| `--resize_factor` | Factor to reduce resolution | `1` |
| `--crop` | Crop video region (top, bottom, left, right) | `[0, -1, 0, -1]` |
| `--box` | Manual face bounding box | `[-1, -1, -1, -1]` |
| `--rotate` | Rotate video by 90 degrees | `False` |
| `--nosmooth` | Disable face detection smoothing | `False` |

Sources: [inference.py:11-53]()

### Detailed Process Flow

```mermaid
flowchart TB
    subgraph "Inference Process Internals"
        A["Video Input"] --> B["Extract Frames"]
        C["Audio Input"] --> D["Convert to WAV if needed"]
        D --> E["audio.load_wav()"]
        E --> F["audio.melspectrogram()"]
        
        B --> G["face_detect() Function"]
        G --> H["Apply Padding & Smoothing"]
        
        F --> I["Create mel_chunks"]
        H --> J["datagen() Generator"]
        I --> J
        
        J --> K["Wav2Lip Model Inference"]
        K --> L["Overlay Generated Mouth Region"]
        L --> M["Write Frames to Output Video"]
        M --> N["Combine with Audio"]
    end
```

Sources: [inference.py:59-155](), [inference.py:181-278]()

### Tips for Better Results

For optimal results with Wav2Lip:

1. **Adjust face padding**: Experiment with `--pads` to improve face detection. Including the chin area is important (e.g., `--pads 0 20 0 0`).

2. **Try without smoothing**: If you see dislocated mouth positions or artifacts like double mouths, use `--nosmooth`.

3. **Reduce resolution**: Lower resolution videos sometimes produce better results since the models were trained on lower-resolution faces. Try `--resize_factor 2` for 720p or 1080p videos.

4. **Compare models**: Test both Wav2Lip and Wav2Lip+GAN models to see which gives better results for your specific video.

5. **Manual face box**: For difficult videos where face detection fails, specify the face location manually with `--box`.

Sources: [README.md:49-53](), [inference.py:108-119]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Face not detected | Poor lighting, unusual angle, or face occlusion | Use `--box` to manually specify face location |
| Out of memory error | Image resolution too high for GPU | Increase `--resize_factor` or decrease batch sizes |
| Poor lip-sync quality | Suboptimal face padding | Experiment with different `--pads` values |
| Distorted mouth region | Smoothing issues | Try with `--nosmooth` flag |
| "Mel contains nan" error | Issue with TTS-generated voices | Add small noise to the audio file |
| Mouth drifting | Face movement too rapid | Try manual face box or adjust padding |

If face detection fails on a frame, the system will save the problematic frame to `temp/faulty_frame.jpg` for inspection.

```mermaid
flowchart TD
    A["Issue Detected"] --> B{"Face Detection Problem?"}
    B -->|"Yes"| C["Check temp/faulty_frame.jpg"]
    C --> D["Try --box parameter"]
    
    B -->|"No"| E{"Memory Issues?"}
    E -->|"Yes"| F["Increase resize_factor"]
    E -->|"No"| G{"Quality Issues?"}
    
    G -->|"Yes"| H["Try different model"]
    G --> I["Adjust --pads values"]
    G --> J["Toggle --nosmooth"]
```

Sources: [inference.py:90-92](), [inference.py:79-83](), [README.md:49-53]()

## Working with Different Input Types

### Static Images

Wav2Lip can generate videos from a single static image:

```bash
python inference.py --checkpoint_path <model_weights> --face image.jpg --audio audio.wav --fps 25
```

When using a static image, specify the desired output FPS with the `--fps` parameter.

### Using Video from Audio

You can extract audio from a video file directly:

```bash
python inference.py --checkpoint_path <model_weights> --face face_video.mp4 --audio audio_source.mp4
```

The system will automatically extract the audio from `audio_source.mp4`.

Sources: [inference.py:56-57](), [inference.py:217-222]()

By following this guide, you should be able to successfully use Wav2Lip to create realistic lip-synced videos. For more advanced topics like training your own models, refer to [Training Pipeline](#3).

---

