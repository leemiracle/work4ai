<!-- source: DeepWiki mcp.deepwiki.com · repo Kedreamix/Linly-Talker · page 7 Talking Face Generation (TFG) · fetched 2026-11-12 -->

# Talking Face Generation (TFG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LLM/GPT4Free.py
- LLM/Qwen.py
- TFG/NeRFTalk.py
- TFG/SadTalker.py
- TFG/Wav2Lip.py
- TFG/Wav2Lipv2.py
- TFG/__init__.py
- app_talk.py
- inputs/first_frame_dir_boy/boy.mat
- inputs/first_frame_dir_boy/boy.png
- inputs/first_frame_dir_boy/boy_landmarks.txt
- inputs/first_frame_dir_girl/girl.mat
- inputs/first_frame_dir_girl/girl.png
- inputs/first_frame_dir_girl/girl_landmarks.txt

</details>



## Purpose and Scope

This document details the Talking Face Generation (TFG) component of the Linly-Talker system. TFG is responsible for generating animated talking face videos synchronized with speech audio. It transforms static images or reference videos into realistic talking face animations, creating the visual output for the digital human dialogue system.

For information about other components of the Linly-Talker system, refer to:
- Large Language Models [LLM](#4)
- Automatic Speech Recognition [ASR](#5)
- Text-to-Speech [TTS](#6)
- Voice Cloning [Voice Cloning with VITS](#6.1)

Sources: [TFG/__init__.py:1-13](), [app_talk.py:1-239]()

## TFG Component Architecture

The TFG module in Linly-Talker supports multiple talking face generation methods, each with different capabilities and quality characteristics.

```mermaid
graph TD
    subgraph "TFG Component Architecture"
        TFG["TFG Module"] --> ST["SadTalker"]
        TFG --> W2L["Wav2Lip"]
        TFG --> W2L2["Wav2Lipv2"]
        TFG --> NERF["NeRFTalk"]
        TFG --> MUSE["MuseTalk"]
        
        subgraph "Common Process Flow"
            Input["Inputs (Image/Video + Audio)"]
            Process["Processing Pipeline"]
            Output["Output (Talking Face Video)"]
            
            Input --> Process
            Process --> Output
        end
        
        ST --> Process
        W2L --> Process
        W2L2 --> Process
        NERF --> Process
        MUSE --> Process
    end
```

Sources: [TFG/__init__.py:1-13]()

## Supported TFG Models

The TFG module provides several face animation methods with different approaches and capabilities:

| Model | Description | Key Features | Initialization File |
|-------|-------------|--------------|---------------------|
| SadTalker | Single image talking face generation | Expressive face motion, supports pose variation | [TFG/SadTalker.py]() |
| Wav2Lip | Lip synchronization model | Efficient lip sync with audio | [TFG/Wav2Lip.py]() |
| Wav2Lipv2 | Improved Wav2Lip model | Better lip synchronization and facial details | [TFG/Wav2Lipv2.py]() |
| NeRFTalk | Neural Radiance Field-based model | High-quality 3D-aware face animation | [TFG/NeRFTalk.py]() |
| MuseTalk | Real-time talking face generation | Optimized for real-time applications | Optional, requires additional setup |

The module uses conditional imports to handle optional components that require additional setup:

```python
try:
    from .NeRFTalk import NeRFTalk
except Exception as e:
    print("NeRFTalk导入失败，原因：", e)
    print("使用NeRFTalk前需要安装对应的环境")
try:
    from .MuseTalk import MuseTalk_RealTime
except Exception as e:
    print("MuseTalk导入失败，原因：", e)
    print("使用MuseTalk前需要安装对应的环境")
```

Sources: [TFG/__init__.py:1-13](), [app_talk.py:58-89]()

## General TFG Process Flow

```mermaid
sequenceDiagram
    participant User
    participant App as "Application Interface"
    participant TFG as "TFG Module"
    participant Image as "Image Processing"
    participant Audio as "Audio Processing"
    participant Render as "Video Rendering"
    
    User->>App: Upload image & audio
    App->>TFG: Invoke selected TFG method
    TFG->>Image: Process source image
    Note over Image: Face detection & alignment
    TFG->>Audio: Process audio input
    Note over Audio: Extract audio features
    Image-->>TFG: Return processed image
    Audio-->>TFG: Return audio features
    TFG->>Render: Generate synchronized animation
    Note over Render: Map audio to facial movements
    Render-->>TFG: Render final video
    TFG-->>App: Return generated video
    App-->>User: Display talking face video
```

Sources: [TFG/SadTalker.py:40-179](), [TFG/Wav2Lip.py:52-169](), [TFG/Wav2Lipv2.py:295-415]()

## SadTalker Implementation

SadTalker generates talking face animations from a single image by mapping audio to facial movements. It uses a more complex pipeline that handles pose variations and facial expressions.

```mermaid
graph TD
    subgraph "SadTalker Pipeline"
        input["Input (Image + Audio)"]
        preprocess["Preprocess Module (CropAndExtract)"]
        audio2coeff["Audio2Coeff Module"]
        animate["AnimateFromCoeff Module"]
        output["Output Video"]
        
        input --> preprocess
        preprocess --> |"first_coeff_path, crop_pic_path, crop_info"| audio2coeff
        input --> |"driven_audio"| audio2coeff
        audio2coeff --> |"coeff (facial coefficients)"| animate
        preprocess --> |"crop_pic_path, crop_info"| animate
        animate --> output
    end
```

Key components:
- `CropAndExtract`: Detects and processes faces from input images
- `Audio2Coeff`: Converts audio to facial coefficients
- `AnimateFromCoeff`: Generates animation from coefficients

The main generation method is `test2` which handles the complete pipeline:

```python
def test2(self, source_image, driven_audio, preprocess='crop', 
    still_mode=False, use_enhancer=False, batch_size=1, size=256, 
    pose_style=0, facerender='facevid2vid', exp_scale=1.0, 
    use_ref_video=False, ref_video=None, ref_info=None,
    use_idle_mode=False, length_of_audio=0, use_blink=True, fps=20,
    result_dir='./results/'):
    # Implementation details...
```

The method follows these steps:
1. Initialize paths and settings
2. Process the source image to extract face landmarks and 3D coefficients
3. Process the audio input
4. Generate facial coefficients based on audio
5. Render the final animation by mapping coefficients to visual changes
6. Return the path to the generated video

Sources: [TFG/SadTalker.py:19-180](), [TFG/SadTalker.py:181-298]()

## Wav2Lip Implementation

Wav2Lip focuses specifically on lip synchronization, generating realistic lip movements that match the input audio.

```mermaid
graph TD
    subgraph "Wav2Lip Pipeline"
        input["Input (Image/Video + Audio)"]
        face_detect["Face Detection"]
        mel_extract["Mel Spectrogram Extraction"]
        batch_process["Batch Processing"]
        model_infer["Model Inference"]
        vid_output["Video Output"]
        audio_merge["Audio+Video Merge"]
        output["Final Output"]
        
        input --> face_detect
        input --> mel_extract
        face_detect --> |"face regions"| batch_process
        mel_extract --> |"mel chunks"| batch_process
        batch_process --> model_infer
        model_infer --> vid_output
        vid_output --> audio_merge
        audio_merge --> output
    end
```

The main prediction method takes source face (image or video), audio, and additional parameters:

```python
def predict(self, face, audio_file, batch_size, fps=25,
            enhance=False, resize_factor=1, rotate=False, crop=[-1, -1, -1, -1]):
    # Implementation details...
```

Key processing steps:
1. Process the input face (image or video)
2. Extract audio features as mel spectrograms
3. Detect and crop faces from input
4. Process data in batches for efficient inference
5. Apply the Wav2Lip model to generate synchronized lip movements
6. Merge audio with generated video
7. Optionally enhance the output quality

Sources: [TFG/Wav2Lip.py:13-169](), [TFG/Wav2Lip.py:172-276]()

## Wav2Lipv2 Implementation

Wav2Lipv2 is an improved version of Wav2Lip with better lip synchronization and additional features for facial landmark detection and processing.

```mermaid
graph TD
    subgraph "Wav2Lipv2 Pipeline"
        input["Input (Image/Video + Audio)"]
        build_avatar["Build Avatar"]
        process_audio["Process Audio"]
        face_detect["Face Detection (YOLO)"]
        lmk_detect["Landmark Detection"]
        batch_process["Batch Processing"]
        model_infer["Model Inference"]
        face_warp["Face Warping"]
        enhance["Optional Enhancement"]
        output["Final Output"]
        
        input --> build_avatar
        input --> process_audio
        build_avatar --> |"frame_info_list"| batch_process
        process_audio --> |"wav_mel"| batch_process
        batch_process --> model_infer
        model_infer --> face_warp
        face_warp --> enhance
        enhance --> output
    end
```

Key improvements over original Wav2Lip:
- Uses YOLO for face detection (`yolov8n-face`)
- Implements advanced facial landmark detection
- Supports audio smoothing for more natural transitions
- Includes face warping and enhancement options

The main method is `run()` which processes inputs and generates the output video:

```python
def run(self, video_path, audio_path, batch_size=4, enhance=False, outfile=None, fps=25):
    # Implementation details...
```

Sources: [TFG/Wav2Lipv2.py:74-415]()

## NeRFTalk Implementation

NeRFTalk uses Neural Radiance Fields (NeRF) technology to create high-quality 3D-aware face animations.

```mermaid
graph TD
    subgraph "NeRFTalk Pipeline"
        init["Initialize Model"]
        load_ckpt["Load Checkpoint"]
        test_loader["Create Test Loader"]
        predict["Generate Prediction"]
        render["Neural Rendering"]
        output["Output Video"]
        
        init --> load_ckpt
        load_ckpt --> test_loader
        test_loader --> predict
        predict --> render
        render --> output
    end
```

NeRFTalk requires:
- A pretrained model (`Obama_ave.pth` in the example)
- A pose configuration file (`Obama.json`)
- Audio input for driving the animation

The implementation is more specialized and may need additional setup to work properly:

```python
def predict(self, asr_wav):
    opt.aud = asr_wav
    
    self.test_loader = NeRFDataset_Test(opt, device=self.device).dataloader()
    self.model.aud_features = self.test_loader._data.auds
    self.model.eye_areas = self.test_loader._data.eye_area
    
    self.trainer.test(self.test_loader, 
                      save_path=opt.workspace,
                      name="test")
    return os.path.join(opt.workspace, f"test_audio.mp4")
```

Sources: [TFG/NeRFTalk.py:1-137]()

## Integration with Linly-Talker

The TFG component integrates with the broader Linly-Talker system through the `Talker_response` function in the application interface.

```mermaid
graph TD
    subgraph "Linly-Talker TFG Integration"
        input["User Input"]
        UI["Gradio Web UI"]
        
        subgraph "TFG Method Selection"
            method["TFG Method"]
            ST["SadTalker"]
            W2L["Wav2Lip"]
            NERF["NeRFTalk"]
            
            method --> ST
            method --> W2L
            method --> NERF
        end
        
        process["Talker_response()"]
        output["Generated Video"]
        
        input --> UI
        UI --> method
        UI --> |"source_image, audio"| process
        method --> process
        process --> output
        output --> UI
    end
```

The integration function handles different TFG methods:

```python
@calculate_time
def Talker_response(source_image, source_video, method='SadTalker', driven_audio='', batch_size=2):
    if source_video:
        source_image = source_video
    print(source_image, method, driven_audio, batch_size)
    pose_style = random.randint(0, 45)
    if method == 'SadTalker':
        video = sadtalker.test2(source_image,
                        driven_audio,
                        preprocess_type,
                        is_still_mode,
                        enhancer,
                        batch_size,                            
                        size_of_image,
                        pose_style,
                        facerender,
                        exp_weight,
                        use_ref_video,
                        ref_video,
                        ref_info,
                        use_idle_mode,
                        length_of_audio,
                        blink_every,
                        fps=20)
    elif method == 'Wav2Lip':
        video = wav2lip.predict(source_image, driven_audio, batch_size)
    elif method == 'NeRFTalk':
        video = nerftalk.predict(driven_audio)
    else:
        gr.Warning("不支持的方法：" + method)
        return None
    return video
```

The system initializes TFG models during startup:

```python
try:
    from TFG import SadTalker
    sadtalker = SadTalker(lazy_load=True)
except Exception as e:
    print("SadTalker Error: ", e)
    print("如果使用SadTalker，请先下载SadTalker模型")

try:
    from TFG import Wav2Lip
    wav2lip = Wav2Lip("checkpoints/wav2lip_gan.pth")
except Exception as e:
    print("Wav2Lip Error: ", e)
    print("如果使用Wav2Lip，请先下载Wav2Lip模型")
    
try:
    from TFG import NeRFTalk
    nerftalk = NeRFTalk()
    nerftalk.init_model('checkpoints/Obama_ave.pth', 'checkpoints/Obama.json')
except Exception as e:
    print("ERNeRF Error: ", e)
    print("如果使用ERNeRF，请先下载ERNeRF模型")
```

Sources: [app_talk.py:58-89](), [app_talk.py:147-155](), [app_talk.py:193-213]()

## User Interface for TFG

The Linly-Talker system provides a Gradio-based web interface for interacting with TFG components. Users can:
1. Choose a source image/video
2. Upload or record audio
3. Select a TFG method
4. Generate talking face video

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio Web UI"
    participant TTS as "TTS Component"
    participant TFG as "TFG Component"
    
    User->>UI: Upload image/video
    User->>UI: Enter text or upload audio
    User->>UI: Select TFG method
    opt Text input provided
        UI->>TTS: Convert text to speech
        TTS-->>UI: Return audio file
    end
    User->>UI: Submit request
    UI->>TFG: Call Talker_response()
    Note over TFG: Process with selected method
    TFG-->>UI: Return generated video
    UI-->>User: Display talking face video
```

Sources: [app_talk.py:92-190]()

## Performance and Technical Considerations

When using TFG components, consider the following technical aspects:

1. **Resource Requirements**:
   - Most models require GPU acceleration for reasonable performance
   - Batch size affects memory usage and processing speed
   - Different methods have different resource requirements

2. **Model Selection Guidelines**:
   - SadTalker: Best for expressive animations with pose variation
   - Wav2Lip: Efficient for simpler lip synchronization tasks
   - Wav2Lipv2: Improved quality but higher resource usage
   - NeRFTalk: Highest quality but specialized to specific identities

3. **Common Parameters**:
   - `batch_size`: Controls memory usage vs. speed tradeoff
   - `enhance`: Apply optional enhancement to improve output quality
   - `fps`: Frame rate of output video
   - `preprocess`: Method for preprocessing input images

4. **Output Handling**:
   - All methods return a file path to the generated video
   - Videos are typically saved in the `results/` directory
   - Clean up temporary files for production deployments

Sources: [TFG/SadTalker.py:181-298](), [TFG/Wav2Lip.py:52-169](), [TFG/Wav2Lipv2.py:295-415](), [TFG/NeRFTalk.py:119-129]()

## Error Handling and Fallbacks

The TFG implementation includes error handling mechanisms:

1. **Model Initialization**:
   - Try-except blocks for loading optional components
   - Error messages indicate required model files

2. **Runtime Errors**:
   - Face detection failures generate appropriate errors
   - Resource exhaustion is handled gracefully

3. **Method Selection Fallback**:
   - The system warns if an unsupported method is requested
   - Returns None instead of failing completely

Sources: [app_talk.py:193-213](), [TFG/__init__.py:4-13]()

---

