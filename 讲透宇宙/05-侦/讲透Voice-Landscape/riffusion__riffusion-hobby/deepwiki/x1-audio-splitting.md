<!-- source: DeepWiki mcp.deepwiki.com · repo riffusion/riffusion-hobby · extra page Audio Splitting · fetched 2026-12-09 -->

# Audio Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riffusion/audio_splitter.py](riffusion/audio_splitter.py)

</details>



## Purpose and Overview

The Audio Splitting feature allows users to decompose audio files into separate instrumental stems (such as drums, bass, vocals, and other instruments) using the Streamlit web interface. This capability leverages source separation technology to extract individual components from mixed audio tracks.

For information about audio transformation rather than splitting, see [Audio to Audio Transformation](#3.2.2).

Sources: [riffusion/audio_splitter.py:16-65]()

## Technical Implementation

Riffusion implements audio splitting through integration with the Demucs source separation model. The primary implementation uses a command-line interface to the Demucs tool, while a deprecated PyTorch-based implementation is also maintained in the codebase.

```mermaid
graph TD
    subgraph "Audio Splitting Architecture"
        AudioInput["Input Audio"]
        SplitFunction["split_audio() Function"]
        DemucsCmd["Demucs Command"]
        TempStorage["Temporary Storage"]
        StemOutput["Separated Stems Dictionary"]
        
        AudioInput --> SplitFunction
        SplitFunction --> |"Export to temp MP3"| TempStorage
        SplitFunction --> |"Execute command"| DemucsCmd
        DemucsCmd --> |"Process audio"| TempStorage
        TempStorage --> |"Load stems"| StemOutput
    end
```

Sources: [riffusion/audio_splitter.py:16-65]()

### Primary Implementation: `split_audio` Function

The main audio splitting functionality is provided by the `split_audio` function, which:

1. Takes a pydub AudioSegment as input
2. Temporarily saves the audio file
3. Invokes the Demucs command-line tool
4. Loads the resulting separated stems
5. Returns a dictionary of stem names mapped to audio segments

Key parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_name` | "htdemucs_6s" | The Demucs model to use for separation |
| `extension` | "wav" | Output file format |
| `jobs` | 4 | Number of parallel jobs for processing |
| `device` | "cuda" | Processing device (CUDA for GPU acceleration) |

Sources: [riffusion/audio_splitter.py:16-65]()

### Alternate Implementation: `AudioSplitter` Class

The repository also contains a deprecated `AudioSplitter` class that implements source separation directly using PyTorch and the HDemucs model.

```mermaid
classDiagram
    class AudioSplitter {
        +segment_length_s: float
        +overlap_s: float
        +device: str
        +model: HDemucs
        +load_model() HDemucs
        +split(audio) Dict[str, AudioSegment]
        +separate_sources(waveform, sample_rate) Tensor
    }
```

Sources: [riffusion/audio_splitter.py:68-187]()

## Data Flow

The audio splitting process follows a specific data flow that processes the original audio into separate stems:

```mermaid
graph LR
    subgraph "Audio Splitting Data Flow"
        InputAudio["Input Audio File"]
        TempDir["Temporary Directory"]
        DemucsProcess["Demucs Process"]
        StemFiles["Stem Files"]
        StemDict["Stem Dictionary"]
        
        InputAudio -->|"1. Export to MP3"| TempDir
        TempDir -->|"2. Process with model"| DemucsProcess
        DemucsProcess -->|"3. Generate stem files"| StemFiles
        StemFiles -->|"4. Load into memory"| StemDict
        StemDict -->|"5. Return to UI"| OutputStems["Output Stems:\n- drums\n- bass\n- vocals\n- other"]
    end
```

Sources: [riffusion/audio_splitter.py:16-65]()

## Using Audio Splitting in Streamlit

The Audio Splitting feature is available as a dedicated page in the Streamlit web interface. While the exact UI code isn't provided in the excerpts, based on the system architecture, users can:

1. Upload an audio file
2. Select splitting parameters (model, quality, etc.)
3. Process the audio
4. Download individual stems

```mermaid
sequenceDiagram
    participant User
    participant StreamlitUI as "Streamlit UI"
    participant AudioSplitterModule as "Audio Splitter Module"
    participant Demucs as "Demucs Engine"
    
    User->>StreamlitUI: Upload audio file
    User->>StreamlitUI: Configure splitting parameters
    User->>StreamlitUI: Initiate splitting
    StreamlitUI->>AudioSplitterModule: Call split_audio()
    AudioSplitterModule->>Demucs: Invoke via subprocess
    Demucs->>AudioSplitterModule: Return separated stems
    AudioSplitterModule->>StreamlitUI: Return stem dictionary
    StreamlitUI->>User: Display playback controls
    StreamlitUI->>User: Provide stem download options
```

Sources: [riffusion/audio_splitter.py:16-65]()

## Technical Details

### Demucs Implementation

The `split_audio` function uses the Demucs command-line tool, which must be installed separately. The function:

1. Creates a temporary directory
2. Exports the audio segment to this directory
3. Calls the Demucs command with specified parameters
4. Loads the resulting stems into memory
5. Cleans up temporary files

Example command structure:
```
demucs audio.mp3 --name htdemucs_6s --out /tmp/dir --jobs 4 --device cuda
```

Sources: [riffusion/audio_splitter.py:32-54]()

### Stem Handling

After processing, the system collects the separate audio stems:

```python
# Load the stems
stems = {}
for stem_path in tmp_dir.glob(f"{model_name}/audio/*.{extension}"):
    stem = pydub.AudioSegment.from_file(stem_path)
    stems[stem_path.stem] = stem
```

Typical stems produced include:
- Drums
- Bass
- Vocals
- Other (remaining instruments)

Some models may produce additional stems depending on their configuration.

Sources: [riffusion/audio_splitter.py:56-61]()

## Usage Notes

1. **Hardware Requirements**: Audio splitting is computationally intensive. GPU acceleration (CUDA) is recommended for reasonable processing times.

2. **Quality Considerations**: Separation quality varies based on:
   - The complexity of the original audio
   - The selected model
   - The audio quality of the source file

3. **Model Selection**: The default "htdemucs_6s" model provides a good balance of quality and speed. Other models may be available depending on your Demucs installation.

4. **Limitations**: Perfect separation is not always possible, especially for complex mixes or recordings with heavy effects.

Sources: [riffusion/audio_splitter.py:16-65]()

---

