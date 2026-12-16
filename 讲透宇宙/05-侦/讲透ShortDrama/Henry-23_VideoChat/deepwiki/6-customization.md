<!-- source: DeepWiki mcp.deepwiki.com · repo Henry-23/VideoChat · page 6 Customization · fetched 2026-11-12 -->

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md

</details>



This document provides technical details for customizing the VideoChat digital human system. It covers two primary customization areas: avatar appearances and voice characteristics. For information about system setup and initial deployment, see [Setup and Deployment](#5).

The VideoChat system is designed to allow flexible customization of both the digital human's appearance and voice, which can be configured independently to create various avatar-voice combinations.

## Avatar Customization

The system uses MuseTalk for talking head generation (THG), which animates pre-recorded videos based on generated audio responses. Custom avatars can be added through a straightforward process.

### Avatar Customization Workflow

```mermaid
graph TD
    RecordVideo["Record Video"] --> AddToDirectory["Add to /data/video/"]
    AddToDirectory --> UpdateTHG["Update avatar_list in src/thg.py"]
    UpdateTHG --> UpdateGradio["Add to avatar_name in app.py"]
    UpdateGradio --> Restart["Restart Service"]
    Restart --> UseAvatar["Select Avatar in UI"]
```

### Steps to Add a Custom Avatar

1. **Prepare a video file** of your digital human avatar:
   - Record with good lighting and a neutral expression
   - Clear frontal view of the face is recommended
   - Consistent background (preferably plain)

2. **Add the video file** to the `/data/video/` directory

3. **Update the avatar configuration** in the `Muse_Talk` class in `src/thg.py`:
   ```python
   avatar_list = [
       ("original", 0),
       ("yourNewAvatar", [x1, y1, x2, y2])  # Add your avatar with bbox_shift
   ]
   ```

4. **Add the avatar to the Gradio interface** in `app.py`:
   ```python
   avatar_name = gr.Dropdown(
       ["original", "yourNewAvatar"],  # Add your avatar name here
       value="original",
       label="Avatar"
   )
   ```

5. **Restart the service** and wait for initialization to complete

Sources: [README.md:131-133]()

### Understanding the bbox_shift Parameter

The `bbox_shift` parameter is crucial for adjusting how MuseTalk crops and positions the face:
- Format: `[x1, y1, x2, y2]` - adjusts bounding box coordinates
- Positive values move the bounding box right/down, negative values move left/up
- Default value is `0` (no adjustment)
- Proper tuning improves visual quality and reduces artifacts

Sources: [README.md:132]()

### Avatar Integration in the System

```mermaid
graph TB
    subgraph "THG Module (src/thg.py)"
        MuseTalk["Muse_Talk class"]
        AvatarList["avatar_list parameter"]
        BboxShift["bbox_shift parameter"]
        ProcessVideo["process_video() method"]
    end
    
    subgraph "Data Storage"
        VideoDir["/data/video/"]
        VideoFiles["Avatar Video Files"]
    end
    
    subgraph "Gradio Interface (app.py)"
        AvatarDropdown["avatar_name dropdown"]
        UserSelection["User Selection"]
    end
    
    VideoDir --> VideoFiles
    VideoFiles --> MuseTalk
    MuseTalk --> AvatarList
    AvatarList --> BboxShift
    AvatarDropdown --> UserSelection
    UserSelection --> ProcessVideo
    ProcessVideo --> AnimatedVideo["Animated Avatar"]
```

Sources: [README.md:131-133](), [docs/README_en.md:119-122]()

## Voice Customization

VideoChat supports multiple Text-to-Speech (TTS) options with different capabilities, including voice cloning through GPT-SoVITS.

### Voice Options Overview

| TTS System | Type | Voice Cloning? | Requirements | Best For |
|------------|------|----------------|--------------|----------|
| GPT-SoVITS | Local | Yes | Reference audio (3-10s) | Custom voices, cloning |
| CosyVoice | API | Limited | DashScope API key | Production quality |
| Edge-TTS | API | No | Internet connection | Quick testing |

Sources: [README.md:26-27](), [README.md:136-139](), [README.md:121-122]()

### Voice Customization Workflow

```mermaid
graph TD
    subgraph "Temporary Voice Cloning"
        RecordAudio["Record Reference Audio (3-10s)"] --> UploadUI["Upload in Gradio UI"]
        UploadUI --> UseTemp["Use For Current Session"]
    end
    
    subgraph "Permanent Voice Addition"
        RecordRefAudio["Record Reference Audio (3-10s)"] --> AddToAudioDir["Add to /data/audio/ as x.wav"]
        AddToAudioDir --> UpdateGradioVoice["Add 'x (GPT-SoVits)' to avatar_voice in app.py"]
        UpdateGradioVoice --> RestartService["Restart Service"]
        RestartService --> SelectVoice["Select Voice in UI"]
    end
```

Sources: [README.md:136-139](), [docs/README_en.md:124-128]()

### Steps to Add a Permanent Custom Voice

1. **Prepare a reference audio file**:
   - 3-10 seconds of clear speech in WAV format
   - Save as `x.wav` (where "x" is your desired voice name)

2. **Add the audio file** to the `/data/audio/` directory

3. **Update the voice options** in the Gradio interface in `app.py`:
   ```python
   avatar_voice = gr.Dropdown(
       [...existing voices..., "x (GPT-SoVits)"],  # Add your new voice here
       value="default",
       label="Voice"
   )
   ```

4. **Restart the service** and select the voice in the UI

Sources: [README.md:137-139](), [docs/README_en.md:125-128]()

### Using Temporary Voice Cloning

For temporary voice cloning during a session:

1. Select `GPT-SoVITS` as the TTS system in the Gradio interface
2. Upload a reference audio file (3-10s) using the reference audio upload component
3. Begin the conversation - the system will use the cloned voice for this session

Sources: [README.md:136](), [docs/README_en.md:124-128]()

### TTS Component Integration

```mermaid
graph TB
    subgraph "TTS Module (src/tts.py)"
        GptSovits["GPT_SoVits_TTS class"]
        EdgeTts["Edge_TTS class"]
        CosyVoice["CosyVoice_API class"]
        VoiceCloning["voice_clone() method"]
    end
    
    subgraph "Data Storage"
        AudioDir["/data/audio/"]
        RefAudio["Reference Audio Files"]
    end
    
    subgraph "Gradio Interface (app.py)"
        VoiceDropdown["avatar_voice dropdown"]
        TTSSelection["tts_method selection"]
        RefUpload["reference_audio upload"]
    end
    
    AudioDir --> RefAudio
    RefAudio --> GptSovits
    GptSovits --> VoiceCloning
    RefUpload --> VoiceCloning
    
    VoiceDropdown --> SelectedVoice["Selected Voice"]
    TTSSelection --> SelectedTTS["Selected TTS System"]
    
    SelectedVoice --> SelectedTTS
    SelectedTTS --> GeneratedAudio["Generated Audio"]
    GeneratedAudio --> THG["Talking Head Generation"]
```

Sources: [README.md:26-27](), [README.md:136-139](), [README.md:121-122]()

## TTS Configuration Options

Beyond voice selection, the TTS component can be configured in several ways:

### API-based TTS (CosyVoice)

If using the DashScope API-based TTS:

1. Set your API key in `app.py`:
   ```python
   os.environ["DASHSCOPE_API_KEY"] = "YOUR_API_KEY_HERE"
   ```

2. Select "CosyVoice" as the TTS method in the UI

Sources: [README.md:98-105](), [docs/README_en.md:90-94]()

### Edge-TTS Configuration

For using Microsoft Edge TTS service (free, but requires internet):

1. No API key required
2. Select "Edge-TTS" as the TTS method in the UI
3. Choose from available Edge-TTS voices

Sources: [README.md:122](), [docs/README_en.md:113]()

### Local TTS with GPT-SoVITS

For fully local voice generation with voice cloning:

1. Ensure GPT-SoVITS weights are properly downloaded (see [Model Weights and Resources](#5.2))
2. Select "GPT-SoVITS" as the TTS method in the UI
3. Either select a preconfigured voice or upload a reference audio file

Sources: [README.md:84-85](), [docs/README_en.md:75-76]()

## System Integration

The customization options integrate with both available pipelines in the VideoChat system:

```mermaid
graph TD
    subgraph "Customization Options"
        AvatarCust["Avatar Customization"]
        VoiceCust["Voice Customization"]
    end
    
    subgraph "Processing Pipelines"
        CascadePipeline["Cascaded Pipeline (ASR-LLM-TTS-THG)"]
        E2EPipeline["End-to-End Pipeline (MLLM-THG)"]
    end
    
    subgraph "Component Configuration"
        AvatarVideo["/data/video/ files"]
        VoiceAudio["/data/audio/ files"]
        AvatarConfig["avatar_list in src/thg.py"]
        VoiceConfig["TTS selection in src/tts.py"]
    end
    
    AvatarCust --> AvatarVideo
    AvatarCust --> AvatarConfig
    VoiceCust --> VoiceAudio
    VoiceCust --> VoiceConfig
    
    AvatarConfig --> THG["MuseTalk THG Component"]
    VoiceConfig --> TTS["TTS Component"]
    
    TTS --> CascadePipeline
    THG --> CascadePipeline
    THG --> E2EPipeline
    
    CascadePipeline --> DigitalHuman["Generated Digital Human"]
    E2EPipeline --> DigitalHuman
```

Sources: [README.md:22-27](), [README.md:130-139]()

## Example Customization Configurations

| Use Case | Avatar | Voice | TTS Method | Notes |
|----------|--------|-------|------------|-------|
| Default setup | original | default | GPT-SoVITS | Basic configuration |
| Custom avatar | yourNewAvatar | default | GPT-SoVITS | Custom appearance only |
| Custom voice | original | x (GPT-SoVITS) | GPT-SoVITS | Custom voice only |
| Temporary voice clone | original | N/A | GPT-SoVITS | Upload reference audio |
| API-based voice | original | Any | CosyVoice | Requires API key |
| Low-resource setup | original | Any | Edge-TTS | Minimal local resources |

Sources: [README.md:130-139](), [docs/README_en.md:119-128]()

By following these customization procedures, you can create a wide variety of digital human configurations with different appearances and voices to suit your specific needs.

---

