<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 9 Evaluation · fetched 2026-11-12 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eval/detectors/s3fd/__init__.py
- eval/eval_fvd.py
- eval/fvd.py
- eval/syncnet/syncnet_eval.py

</details>



This page documents the evaluation system used to assess the quality and performance of LatentSync's lip synchronization outputs. It covers the metrics, tools, and methodologies for quantitatively measuring lip-sync accuracy, visual quality, and temporal consistency.

## Overview of Evaluation Metrics

LatentSync employs several complementary metrics to comprehensively evaluate different aspects of lip synchronization:

```mermaid
flowchart TD
    subgraph "Evaluation Metrics"
        SyncConf["Sync Confidence Score"]
        SyncNetAcc["SyncNet Accuracy"]
        FVD["Fréchet Video Distance (FVD)"]
    end

    subgraph "Measured Aspects"
        LipSync["Lip-Sync Accuracy"]
        VisualQ["Visual Quality"]
        TempCons["Temporal Consistency"]
    end

    SyncConf --> LipSync
    SyncNetAcc --> LipSync
    FVD --> VisualQ
    FVD --> TempCons
```

Sources: [README.md:185-199]()

## SyncNet Evaluation

The SyncNet evaluation system measures audio-visual synchronization quality using the `SyncNetEval` class, which provides both confidence scoring and offset detection capabilities.

### SyncNetEval Implementation

```mermaid
flowchart TD
    VideoInput["Input Video"] --> FFMPEGExtract["FFmpeg Frame & Audio Extraction"]
    FFMPEGExtract --> FrameProc["Frame Processing (224x224)"]
    FFMPEGExtract --> AudioProc["Audio Processing (16kHz, MFCC)"]
    
    FrameProc --> VisualFeat["Visual Feature Extraction"]
    AudioProc --> AudioFeat["Audio Feature Extraction"]
    
    VisualFeat --> DistCalc["Distance Calculation"]
    AudioFeat --> DistCalc
    
    DistCalc --> Results["Offset, Min Distance, Confidence"]
    
    subgraph "SyncNet Model Components"
        SyncNetS["S Model (forward_lip, forward_aud)"]
        Batching["Batch Processing"]
    end
    
    VisualFeat --> SyncNetS
    AudioFeat --> SyncNetS
    SyncNetS --> Batching
```

### Core Evaluation Methods

The `SyncNetEval` class provides several key methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `evaluate()` | Full video evaluation | offset, min_dist, confidence |
| `extract_feature()` | Feature extraction only | visual features |
| `loadParameters()` | Load model weights | - |

### Evaluation Process

The evaluation process involves:

1. **Video/Audio Extraction**: Uses FFmpeg to extract frames as JPEGs and audio as 16kHz WAV
2. **Feature Processing**: Processes video frames in 5-frame windows and audio in 20-frame MFCC windows
3. **Batch Processing**: Handles videos in configurable batch sizes for efficiency
4. **Distance Calculation**: Uses `calc_pdist()` function to compute pairwise distances across temporal shifts
5. **Confidence Scoring**: Derives confidence from median distance minus minimum distance

### Usage Example

```python
from eval.syncnet.syncnet_eval import SyncNetEval

# Initialize evaluator
evaluator = SyncNetEval(device="cuda")
evaluator.loadParameters("checkpoints/syncnet_model.pth")

# Evaluate a video
offset, min_dist, confidence = evaluator.evaluate(
    video_path="path/to/video.mp4",
    temp_dir="temp_eval",
    batch_size=20,
    vshift=15
)

print(f"AV Offset: {offset}")
print(f"Min Distance: {min_dist}")
print(f"Confidence: {confidence}")
```

Sources: [eval/syncnet/syncnet_eval.py:40-221]()

## Audio-Visual Offset Detection

The SyncNet evaluation system provides precise audio-visual offset detection capabilities through the `calc_pdist()` function, which measures temporal alignment between audio and visual features.

### Offset Calculation Implementation

```mermaid
flowchart LR
    VisualFeat["Visual Features"] --> PadAudio["Pad Audio Features"]
    AudioFeat["Audio Features"] --> PadAudio
    PadAudio --> WindowedDist["Windowed Distance Calculation"]
    WindowedDist --> MeanDist["Mean Distance per Shift"]
    MeanDist --> MinIndex["Find Minimum Distance Index"]
    MinIndex --> OffsetCalc["Calculate AV Offset"]
    
    subgraph "Parameters"
        VShift["vshift=15 (default)"]
        WinSize["window_size = 2*vshift + 1"]
    end
    
    VShift --> WindowedDist
    WinSize --> WindowedDist
```

### Distance Calculation Process

The offset detection uses a sliding window approach:

1. **Feature Padding**: Audio features are padded with `vshift` frames on each side
2. **Windowed Comparison**: For each video frame, compare against a window of audio features
3. **Distance Computation**: Calculate pairwise distances using L2 norm
4. **Offset Determination**: The shift that minimizes distance indicates the optimal offset

### Technical Details

- **Default vshift**: 15 frames (configurable)
- **Window size**: 31 frames (2*vshift + 1)
- **Distance metric**: L2 pairwise distance via `torch.nn.functional.pairwise_distance`
- **Optimization**: Uses batch processing for efficiency

Sources: [eval/syncnet/syncnet_eval.py:21-34](), [eval/syncnet/syncnet_eval.py:143-158]()

## Fréchet Video Distance (FVD) Evaluation

FVD measures visual quality and temporal consistency by comparing feature distributions between real and generated videos using an I3D model.

### FVD Implementation Architecture

```mermaid
flowchart TD
    RealVideos["Real Videos Directory"]
    FakeVideos["Generated Videos Directory"]
    
    subgraph "FVD Class Pipeline"
        FaceDetectMP["MediaPipe Face Detection"]
        FrameExtract["Extract Frames 20-36 (16 frames)"]
        FaceResize["Resize Faces to 224x224"]
        Normalize["Normalize to [0,1]"]
        StackVideos["Stack Video Tensors"]
    end
    
    subgraph "Core FVD Computation"
        I3DModel["I3D TorchScript Model"]
        FeatureExtract["Extract Features"]
        ComputeStats["Compute Statistics (μ, Σ)"]
        FVDCalc["Calculate FVD Score"]
    end
    
    RealVideos --> FaceDetectMP
    FakeVideos --> FaceDetectMP
    FaceDetectMP --> FrameExtract
    FrameExtract --> FaceResize
    FaceResize --> Normalize
    Normalize --> StackVideos
    StackVideos --> I3DModel
    I3DModel --> FeatureExtract
    FeatureExtract --> ComputeStats
    ComputeStats --> FVDCalc
```

### FVD Class Methods

The `FVD` class provides the following methods:

| Method | Purpose | Input/Output |
|--------|---------|--------------|
| `detect_face()` | Face detection in single image | image → cropped face |
| `detect_video()` | Face detection in video frames | video_path → face tensor |
| `detect_videos()` | Batch video processing | directory → stacked video tensors |

### Core FVD Computation

The FVD calculation uses two main functions from `eval/fvd.py`:

#### compute_our_fvd()
```python
def compute_our_fvd(videos_fake, videos_real, device="cuda"):
    # Load I3D model
    i3d_model = torch.jit.load("checkpoints/auxiliary/i3d_torchscript.pt")
    
    # Extract features
    feats_fake = i3d_model(videos_fake, return_features=True)
    feats_real = i3d_model(videos_real, return_features=True)
    
    # Compute FVD
    return compute_fvd(feats_fake, feats_real)
```

#### compute_fvd()
The FVD score is calculated using the Fréchet distance formula:
- **Mean difference**: `m = ||μ_fake - μ_real||²`
- **Covariance term**: `s = sqrt(Σ_fake * Σ_real)`
- **FVD score**: `m + trace(Σ_fake + Σ_real - 2*s)`

### Usage Example

```python
from eval.eval_fvd import eval_fvd

# Evaluate FVD between real and generated videos
eval_fvd("path/to/real/videos", "path/to/generated/videos")
# Output: FVD: 123.456
```

### Technical Specifications

- **Frame extraction**: Frames 20-36 (16 consecutive frames)
- **Face resolution**: 224×224 pixels
- **Model**: I3D TorchScript model (`checkpoints/auxiliary/i3d_torchscript.pt`)
- **Tensor format**: (batch, channels, frames, height, width)
- **Lower scores**: Indicate better quality

Sources: [eval/eval_fvd.py:25-98](), [eval/fvd.py:28-46](), [eval/fvd.py:10-25]()

## Face Detection Systems

The evaluation pipeline uses two distinct face detection systems depending on the evaluation task.

### S3FD Face Detector

The `S3FD` class provides robust face detection for evaluation tasks requiring high accuracy:

```mermaid
flowchart TB
    InputImage["Input Image"] --> Preprocessing["Multi-scale Preprocessing"]
    
    subgraph "S3FD Processing"
        ScaleLoop["Scale Loop (scales=[1])"]
        ImageNorm["Image Normalization"]
        S3FDNet["S3FDNet Forward Pass"]
        ConfThresh["Confidence Threshold (0.8)"]
        NMSFilter["Non-Maximum Suppression"]
    end
    
    Preprocessing --> ScaleLoop
    ScaleLoop --> ImageNorm
    ImageNorm --> S3FDNet
    S3FDNet --> ConfThresh
    ConfThresh --> NMSFilter
    NMSFilter --> BBoxes["Face Bounding Boxes"]
```

#### S3FD Implementation Details

- **Model path**: `checkpoints/auxiliary/sfd_face.pth`
- **Confidence threshold**: 0.8 (default)
- **Image preprocessing**: Mean subtraction with `[104.0, 117.0, 123.0]`
- **Color channel order**: BGR → RGB → BGR conversion
- **NMS threshold**: 0.1 for overlap filtering

#### S3FD Usage

```python
from eval.detectors.s3fd import S3FD

detector = S3FD(device="cuda")
bboxes = detector.detect_faces(image, conf_th=0.8, scales=[1])
# Returns: array of [x1, y1, x2, y2, confidence]
```

### MediaPipe Face Detector

The FVD evaluation uses MediaPipe for efficient face detection:

```mermaid
flowchart LR
    VideoFrame["Video Frame"] --> MPDetection["MediaPipe Detection"]
    MPDetection --> RelativeBBox["Relative Bounding Box"]
    RelativeBBox --> AbsoluteCoords["Convert to Absolute Coordinates"]
    AbsoluteCoords --> CropFace["Crop Face Region"]
    CropFace --> ResizedFace["Resized Face (224x224)"]
```

#### MediaPipe Configuration

- **Model selection**: 0 (short-range model)
- **Minimum confidence**: 0.5
- **Processing**: Uses first detected face only
- **Coordinate system**: Relative coordinates converted to absolute

#### Error Handling

Both detectors implement robust error handling:
- **S3FD**: Returns empty array if no faces detected
- **MediaPipe**: Raises `RuntimeError("Face not detected")` if no faces found

Sources: [eval/detectors/s3fd/__init__.py:14-63](), [eval/eval_fvd.py:25-52]()

## Evaluation Workflow and Integration

The evaluation system integrates multiple metrics to provide comprehensive assessment of lip-sync quality.

### Complete Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Input Data"
        RealVideos["Real Videos"]
        GeneratedVideos["Generated Videos"]
        AudioTracks["Audio Tracks"]
    end
    
    subgraph "Evaluation Metrics"
        SyncNetEval["SyncNetEval.evaluate()"]
        FVDEval["eval_fvd()"]
        FeatureExtract["SyncNetEval.extract_feature()"]
    end
    
    subgraph "Evaluation Results"
        SyncMetrics["AV Offset, Confidence, Min Distance"]
        FVDScore["FVD Score"]
        VisualFeatures["Visual Features"]
    end
    
    GeneratedVideos --> SyncNetEval
    AudioTracks --> SyncNetEval
    SyncNetEval --> SyncMetrics
    
    RealVideos --> FVDEval
    GeneratedVideos --> FVDEval
    FVDEval --> FVDScore
    
    GeneratedVideos --> FeatureExtract
    FeatureExtract --> VisualFeatures
```

### Evaluation Metrics Summary

| Metric | Implementation | Output | Interpretation |
|--------|----------------|--------|----------------|
| **Sync Confidence** | `SyncNetEval.evaluate()` | confidence score | Higher = better sync |
| **AV Offset** | `SyncNetEval.evaluate()` | frame offset | 0 = perfect alignment |
| **Min Distance** | `SyncNetEval.evaluate()` | minimum distance | Lower = better sync |
| **FVD Score** | `eval_fvd()` | FVD value | Lower = better quality |

### Batch Evaluation Example

```python
# Evaluate multiple videos
from eval.eval_fvd import eval_fvd
from eval.syncnet.syncnet_eval import SyncNetEval

# Initialize SyncNet evaluator
sync_evaluator = SyncNetEval(device="cuda")
sync_evaluator.loadParameters("checkpoints/syncnet_model.pth")

# Evaluate individual videos
for video_path in video_list:
    offset, min_dist, conf = sync_evaluator.evaluate(
        video_path, 
        temp_dir=f"temp_{video_idx}",
        batch_size=20
    )
    print(f"Video {video_idx}: Offset={offset}, Confidence={conf:.3f}")

# Evaluate FVD on directories
eval_fvd("real_videos/", "generated_videos/")
```

### Performance Considerations

- **SyncNet Evaluation**: Uses temporary directories for FFmpeg extraction; cleanup handled automatically
- **FVD Evaluation**: Requires sufficient GPU memory for I3D model inference
- **Batch Processing**: Configurable batch sizes for memory management
- **Face Detection**: May fail on extreme poses or poor lighting conditions

### Model Dependencies

The evaluation system requires several pre-trained models:

| Model | Path | Purpose |
|-------|------|---------|
| **SyncNet** | `checkpoints/syncnet_model.pth` | Audio-visual sync evaluation |
| **S3FD** | `checkpoints/auxiliary/sfd_face.pth` | Face detection |
| **I3D** | `checkpoints/auxiliary/i3d_torchscript.pt` | FVD feature extraction |

Sources: [eval/eval_fvd.py:87-98](), [eval/syncnet/syncnet_eval.py:47-158](), [eval/detectors/s3fd/__init__.py:16-27]()

## Important Considerations

- **Data Processing Requirements**: Test data must be processed through LatentSync's pipeline before evaluation to ensure fair comparison.
- **Face Detection Reliability**: Evaluation metrics depend on reliable face detection, which may be affected by extreme pose, lighting, or occlusion.
- **Batch Size for FVD**: When computing FVD, ensure that a sufficiently large batch of videos is used to get statistically meaningful results.
- **Subjectivity of Lip-Sync**: While these metrics provide quantitative measures, human perception of lip-sync quality may vary, so subjective evaluation can be a valuable complement.

Sources: [README.md:197-199](), [eval/eval_fvd.py:54-68]()

---

