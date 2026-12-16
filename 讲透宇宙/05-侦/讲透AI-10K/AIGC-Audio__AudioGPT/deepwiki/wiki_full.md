# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



AudioGPT is a comprehensive audio processing and generation platform that integrates multiple AI foundation models into a unified interface. It enables users to perform a wide range of audio-related tasks through natural language interactions, including speech synthesis, audio generation, sound analysis, singing voice synthesis, and visual-audio conversions.

This document provides a high-level overview of the AudioGPT system. For more detailed information about specific components, please refer to the [System Architecture](#2) and [Audio Processing Tools](#3) sections.

## Purpose and Scope

AudioGPT serves as an orchestration layer that coordinates various specialized audio processing models through a chat-like interface. The system is designed to:

1. Provide a unified interface for interacting with diverse audio AI models
2. Enable complex workflows by chaining multiple audio processing tools
3. Support multimodal interactions involving text, audio, and images
4. Process natural language instructions to perform various audio-related tasks

Sources: [README.md:1-15](), [audio-chatgpt.py:37-42]()

## System Architecture Overview

AudioGPT uses a Langchain agent architecture to coordinate tool selection and execution based on user input. The system can process textual queries, audio files, and images, selecting the appropriate specialized tool for each task.

### High-Level Architecture

```mermaid
graph TD
    User["User"] <--> |"Queries & Files"| GradioUI["Gradio UI Interface"]
    GradioUI <--> AudioChatGPT["audio-chatgpt.py"]
    AudioChatGPT --> |"Routes Requests"| LangchainAgent["Langchain Agent"]
    
    subgraph "Agent System"
        LangchainAgent --> ToolSelection["Tool Selection"]
        ToolSelection --> Tools["Specialized Audio Tools"]
    end
    
    subgraph "Audio Processing Tools"
        Tools --> SpeechTools["Speech Processing Tools"]
        Tools --> AudioGenTools["Audio Generation Tools"]
        Tools --> AudioAnalysisTools["Audio Analysis Tools"]
        Tools --> VisualAudioTools["Visual-Audio Tools"]
    end
    
    subgraph "Foundation Models"
        SpeechTools --> TTS_Models["PortaSpeech (TTS)"]
        SpeechTools --> Whisper["Whisper (ASR)"]
        AudioGenTools --> Make_An_Audio["Make-An-Audio"]
        AudioGenTools --> DiffSinger["DiffSinger (Singing)"]
        AudioAnalysisTools --> CLAP["CLAP"]
        VisualAudioTools --> GeneFace["GeneFace"]
    end
```

Sources: [audio-chatgpt.py:9-17](), [audio-chatgpt.py:37-73](), [README.md:17-56]()

## Core Components

### LangChain Agent

The central component of AudioGPT is a Langchain agent that processes user queries and determines which specialized tool to use. It maintains conversation context and provides a natural language interface to the underlying audio tools.

```mermaid
flowchart TD
    subgraph "Langchain Agent System"
        Input["User Input"] --> Agent["LangChain Agent"]
        Agent --> Memory["ConversationBufferMemory"]
        Agent --> ToolRegistry["Tool Registry"]
        ToolRegistry --> |"Selects"| Tool["Appropriate Tool"]
        Tool --> |"Returns"| Result["Processing Result"]
        Result --> Agent
        Agent --> Response["User Response"]
    end
```

Sources: [audio-chatgpt.py:13-15](), [audio-chatgpt.py:37-73]()

### Tool Registry

AudioGPT implements a variety of specialized audio processing tools, each encapsulated as a class with an initialization method and an inference method. These tools are registered with the Langchain agent and can be invoked based on user queries.

```mermaid
classDiagram
    class Tool {
        __init__(device)
        inference(input)
    }
    
    Tool <|-- TTS
    Tool <|-- ASR
    Tool <|-- T2A
    Tool <|-- SoundDetection
    Tool <|-- I2A
    
    class TTS {
        __init__(device)
        inference(text)
        set_model_hparams()
    }
    
    class ASR {
        __init__(device)
        inference(audio_path)
        translate_english(audio_path)
    }
    
    class T2A {
        __init__(device)
        inference(text)
        txt2audio(text, seed, scale)
    }
```

Sources: [audio-chatgpt.py:104-773]()

## Supported Capabilities

AudioGPT supports a wide range of audio-related tasks across multiple domains:

| Domain | Tasks | Foundation Models |
|--------|-------|------------------|
| Speech | Text-to-Speech, Speech Recognition, Style Transfer, Mono-to-Binaural | PortaSpeech, GenerSpeech, Whisper, NeuralWarp |
| Audio | Text-to-Audio, Audio Inpainting, Image-to-Audio, Sound Detection | Make-An-Audio, Audio Transformer, LASSNet |
| Singing | Text-to-Singing | DiffSinger, VISinger |
| Visual-Audio | Text-to-Image, Image-to-Audio, Image Captioning, Talking Head | Stable Diffusion, CLIP, GeneFace |

Sources: [README.md:17-56](), [audio-chatgpt.py:100-610]()

### Audio Processing Pipeline

The typical flow of data through AudioGPT involves several stages:

```mermaid
flowchart LR
    UserInput["User Input"] --> InputProcessing["Input Processing"]
    InputProcessing --> |"Text Query"| AgentThinking["Agent Thinking"]
    InputProcessing --> |"Audio File"| AudioProcessing["Audio Preprocessing"]
    InputProcessing --> |"Image File"| ImageProcessing["Image Preprocessing"]
    
    AudioProcessing --> |"Transcription/Features"| AgentThinking
    ImageProcessing --> |"Caption/Features"| AgentThinking
    
    AgentThinking --> ToolSelection["Tool Selection"]
    ToolSelection --> ToolExecution["Tool Execution"]
    ToolExecution --> |"Generate Output"| OutputFile["Output File"]
    OutputFile --> ResponseFormulation["Response Formulation"]
    ResponseFormulation --> UserOutput["Response to User"]
```

Sources: [audio-chatgpt.py:76-90](), [audio-chatgpt.py:91-103]()

## Foundation Models Integration

AudioGPT integrates various foundation models to power its capabilities. These models are downloaded using the provided download script and loaded when initializing each tool.

Key foundation models include:

- **Make-An-Audio**: Text-to-audio and image-to-audio generation
- **BigVGAN**: High-quality vocoder for audio synthesis
- **Whisper**: Speech recognition
- **PortaSpeech**: Text-to-speech synthesis
- **DiffSinger**: Singing voice synthesis
- **CLIP**: Used for target sound detection and image understanding
- **Stable Diffusion**: Text-to-image generation

Sources: [download.sh:1-43](), [audio-chatgpt.py:140-190](), [audio-chatgpt.py:275-297](), [audio-chatgpt.py:560-573]()

## Implementation Details

### Tool Structure

Most tools in AudioGPT follow a similar implementation pattern:

1. **Initialization**: Load the required models and set up configurations
2. **Inference**: Process the input and generate the output
3. **File Management**: Generate unique filenames for output files

For example, the text-to-audio tool initializes the Make-An-Audio model and BigVGAN vocoder, and its inference method processes text input to generate audio files.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Langchain Agent"
    participant Tool as "Audio Tool"
    participant Model as "Foundation Model"
    participant FileSystem
    
    User->>Agent: Query (text/audio/image)
    Agent->>Tool: Select & Invoke Tool
    Tool->>Model: Initialize & Run Inference
    Model->>Tool: Return Processed Output
    Tool->>FileSystem: Save Output File
    Tool->>Agent: Return File Path
    Agent->>User: Respond with Results
```

Sources: [audio-chatgpt.py:140-148](), [audio-chatgpt.py:201-212](), [audio-chatgpt.py:275-297]()

## Conclusion

AudioGPT represents a powerful integration of multiple audio AI technologies into a single, user-friendly interface. By leveraging large language models for orchestration and specialized foundation models for specific tasks, it enables complex audio processing workflows through natural language interaction.

For more detailed information about the system architecture and individual components, please refer to the [System Architecture](#2) section and the specific tool documentation in [Audio Processing Tools](#3).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the overall system architecture of AudioGPT, including the key components, their interactions, and the data flow through the system. It provides a technical overview of how AudioGPT integrates multiple audio processing models under a unified interface.

For specific details about individual audio tools, see [Audio Processing Tools](#3). For installation and usage information, see [Usage Guide](#5).

## High-Level Architecture Overview

AudioGPT uses a modular architecture centered around a Langchain agent that orchestrates various specialized tools for different audio-related tasks.

### Architecture Diagram

```mermaid
graph TD
    User["User"] <--> GradioUI["Gradio UI"]
    GradioUI <--> AudioGPT["audio-chatgpt.py"]
    AudioGPT --> LangchainAgent["Langchain Agent"]
    LangchainAgent --> ToolSelector["Tool Selection"]
    
    subgraph "Audio Processing Tools"
        ToolSelector --> SpeechTools["Speech Processing"]
        ToolSelector --> AudioGenTools["Audio Generation"]
        ToolSelector --> AudioAnalysisTools["Audio Analysis"]
        ToolSelector --> VisualAudioTools["Visual-Audio Conversion"]
    end
    
    subgraph "Speech Processing"
        SpeechTools --> TTS["Text-to-Speech (TTS)"]
        SpeechTools --> ASR["Speech Recognition (ASR)"]
        SpeechTools --> TTS_OOD["Style Transfer TTS"]
        SpeechTools --> MonoBinaural["Mono-to-Binaural"]
    end
    
    subgraph "Audio Generation"
        AudioGenTools --> T2A["Text-to-Audio (T2A)"]
        AudioGenTools --> T2S["Text-to-Singing (T2S)"]
        AudioGenTools --> Inpaint["Audio Inpainting"]
    end
    
    subgraph "Audio Analysis"
        AudioAnalysisTools --> A2T["Audio-to-Text (A2T)"]
        AudioAnalysisTools --> SoundDetect["Sound Detection"]
        AudioAnalysisTools --> TargetSoundDetect["Target Sound Detection"]
        AudioAnalysisTools --> SoundExtract["Sound Extraction"]
    end
    
    subgraph "Visual-Audio Conversion"
        VisualAudioTools --> T2I["Text-to-Image (T2I)"]
        VisualAudioTools --> I2A["Image-to-Audio (I2A)"]
        VisualAudioTools --> ImageCaption["Image Captioning"]
        VisualAudioTools --> GeneFace["Audio to Talking Head"]
    end
```

Sources: [audio-chatgpt.py:1-774](), [README.md:1-67]()

The system is built around a central Langchain agent that coordinates various specialized tools. Users interact with the system through a Gradio interface, and their requests are processed by the agent which selects the appropriate tool for the task.

## Core Components

### Langchain Agent

The Langchain agent is the orchestration component that:
- Interprets user requests
- Selects the appropriate tool
- Executes the tool with the provided inputs
- Formulates responses based on tool outputs

This agent is initialized with a specific prompt format defined in `AUDIO_CHATGPT_PREFIX`, `AUDIO_CHATGPT_FORMAT_INSTRUCTIONS`, and `AUDIO_CHATGPT_SUFFIX` [audio-chatgpt.py:37-73](). 

The agent configuration uses a conversation buffer memory to maintain context across interactions:

```python
agent = initialize_agent(
    tools,
    llm,
    agent="conversational-react-description",
    verbose=True,
    memory=ConversationBufferMemory(memory_key="chat_history"),
    agent_kwargs=PREFIX_KWARGS
)
```

Sources: [audio-chatgpt.py:13-16]()

### Tool Registry

Each audio processing tool is registered with the Langchain agent as a Tool object with:
- A name
- A description of its functionality
- A function pointer to the tool's implementation

Tools are implemented as Python classes with standardized interfaces for consistent integration.

### Tool Implementation Pattern

```mermaid
graph TD
    subgraph "Tool Implementation Structure"
        Tool["Generic Tool Class"] --> Init["__init__(device)"]
        Tool --> InferenceMethod["inference(input_params)"]
        Init --> LoadModels["Load Foundation Models"]
        Init --> SetupVocoder["Setup Vocoder (if needed)"]
        InferenceMethod --> ProcessInput["Process Inputs"]
        ProcessInput --> RunModelInference["Run Model Inference"]
        RunModelInference --> FormatOutput["Format & Save Output"]
        FormatOutput --> ReturnFilePath["Return File Path"]
    end
```

Sources: [audio-chatgpt.py:104-772]()

Each tool in AudioGPT follows a similar implementation pattern:

1. **Initialization (`__init__`)**: 
   - Loads the necessary foundation models
   - Sets up the processing pipeline
   - Configures the device (CPU/GPU)

2. **Inference Method**:
   - Processes input parameters
   - Runs model inference
   - Formats and saves outputs (typically as audio or image files)
   - Returns the file path to the generated output

For example, the Text-to-Audio (T2A) implementation:

```python
class T2A:
    def __init__(self, device):
        # Initialize Make-An-Audio model and vocoder
        self.device = device
        self.sampler = self._initialize_model('text_to_audio/Make_An_Audio/configs/text_to_audio/txt2audio_args.yaml', 
                                             'text_to_audio/Make_An_Audio/useful_ckpts/ta40multi_epoch=000085.ckpt', 
                                             device=device)
        self.vocoder = VocoderBigVGAN('text_to_audio/Make_An_Audio/vocoder/logs/bigv16k53w', device=device)

    def inference(self, text, seed=55, scale=1.5, ddim_steps=100, n_samples=3, W=624, H=80):
        # Generate audio from text and return file path
        with torch.no_grad():
            result = self.txt2audio(text=text, H=H, W=W)
        audio_filename = os.path.join('audio', str(uuid.uuid4())[0:8] + ".wav")
        soundfile.write(audio_filename, result[1], samplerate=16000)
        return audio_filename
```

Sources: [audio-chatgpt.py:140-212]()

## Data Flow Through the System

### Data Flow Diagram

```mermaid
flowchart TD
    UserInput["User Input"] --> |"Text Query"| LangchainAgent["Langchain Agent"]
    UserInput --> |"Audio File"| AudioInput["Audio Input Processing"]
    UserInput --> |"Image File"| ImageInput["Image Input Processing"]
    
    AudioInput --> ASR["Speech Recognition (ASR)"]
    ASR --> |"Transcribed Text"| LangchainAgent
    
    ImageInput --> ImageCaptioning["Image Captioning"]
    ImageCaptioning --> |"Image Caption"| LangchainAgent
    
    LangchainAgent --> ToolSelection["Tool Selection"]
    ToolSelection --> Tools{"Selected Tool"}
    
    Tools --> |"Text-to-Audio"| T2A["T2A Processing"]
    Tools --> |"Text-to-Speech"| TTS["TTS Processing"]
    Tools --> |"Image-to-Audio"| I2A["I2A Processing"]
    Tools --> |"Other Tools"| OtherTools["Other Tool Processing"]
    
    T2A --> |"Generated Audio"| FileOutput["Output Files"]
    TTS --> |"Generated Speech"| FileOutput
    I2A --> |"Generated Audio"| FileOutput
    OtherTools --> |"Various Outputs"| FileOutput
    
    FileOutput --> |"File Path"| LangchainAgent
    LangchainAgent --> |"Response to User"| UserOutput["User Output"]
```

Sources: [audio-chatgpt.py:140-772]()

The data flow through the AudioGPT system follows these stages:

1. **Input Processing**:
   - Text queries are sent directly to the Langchain agent
   - Audio files are processed by ASR (Whisper model) to extract text content
   - Images are processed by captioning (BLIP model) to extract text descriptions

2. **Tool Selection and Execution**:
   - The Langchain agent selects the appropriate tool based on the user's request
   - The selected tool processes the input and generates output
   - Outputs are typically saved as files (audio, image, etc.) with UUID-based filenames

3. **Response Generation**:
   - The file paths of generated outputs are returned to the Langchain agent
   - The agent incorporates these file paths into its response
   - The response is presented to the user through the Gradio UI

## Foundation Model Integration

AudioGPT integrates multiple AI foundation models to power its various tools. The system downloads model checkpoints and loads them on demand.

### Foundation Model Architecture

```mermaid
graph LR
    AudioGPT["AudioGPT System"] --> |"loads"| ModelRegistry["Tool Classes"]
    ModelRegistry --> |"initialize"| FoundationModels["Foundation Models"]
    
    subgraph "Tool Classes"
        T2A["T2A Class"]
        TTS["TTS Class"]
        ASR["ASR Class"]
        T2S["T2S Class"]
        T2I["T2I Class"]
        I2A["I2A Class"]
        A2T["A2T Class"]
        SoundDetection["SoundDetection Class"]
    end
    
    subgraph "Foundation Models"
        MakeAnAudio["Make-An-Audio"]
        PortaSpeech["PortaSpeech"]
        Whisper["Whisper"]
        DiffSinger["DiffSinger"]
        VISinger["VISinger"]
        StableDiffusion["Stable Diffusion"]
        BigVGAN["BigVGAN Vocoder"]
    end
    
    T2A --> MakeAnAudio
    T2A --> BigVGAN
    TTS --> PortaSpeech
    ASR --> Whisper
    T2S --> DiffSinger
    T2S --> VISinger
    T2I --> StableDiffusion
    I2A --> MakeAnAudio
    I2A --> BigVGAN
```

Sources: [audio-chatgpt.py:140-772](), [download.sh:1-43]()

Key aspects of the foundation model integration:

1. **Model Download**: The `download.sh` script fetches pre-trained foundation models
2. **Tool-Model Mapping**: Each tool class initializes and uses specific foundation models
3. **Common Components**: Multiple tools share common components like the BigVGAN vocoder

### Audio Processing Pipeline

A typical audio generation pipeline in AudioGPT involves:

```mermaid
graph TD
    TextInput["Text Input"] --> FoundationModel["Foundation Model (e.g., Make-An-Audio)"]
    FoundationModel --> MelSpectrogram["Mel-Spectrogram"]
    MelSpectrogram --> VocoderBigVGAN["BigVGAN Vocoder"]
    VocoderBigVGAN --> AudioOutput["Audio Waveform"]
```

Sources: [audio-chatgpt.py:26](), [audio-chatgpt.py:145-146]()

Many audio generation tools use the BigVGAN vocoder to convert mel-spectrograms into high-quality audio waveforms.

## Supported Capabilities

AudioGPT supports a wide range of conversions between different modalities:

| Input Modality | Output Modality | Tool | Foundation Model | Implementation Class |
|----------------|-----------------|------|------------------|----------------------|
| Text | Speech | Text-to-Speech | PortaSpeech | `TTS` [audio-chatgpt.py:275-296]() |
| Text | Audio | Text-to-Audio | Make-An-Audio | `T2A` [audio-chatgpt.py:140-212]() |
| Text | Singing Voice | Text-to-Singing | DiffSinger, VISinger | `T2S`, `t2s_VISinger` [audio-chatgpt.py:298-381]() |
| Text | Image | Text-to-Image | Stable Diffusion | `T2I` [audio-chatgpt.py:104-124]() |
| Audio | Text | Audio-to-Text | Custom model | `A2T` [audio-chatgpt.py:578-587]() |
| Audio | Text | Speech Recognition | Whisper | `ASR` [audio-chatgpt.py:560-576]() |
| Audio | Audio | Audio Inpainting | Make-An-Audio | `Inpaint` [audio-chatgpt.py:418-558]() |
| Audio | Audio | Mono-to-Binaural | NeuralWarp | `Binaural` [audio-chatgpt.py:713-773]() |
| Audio | Video | Talking Head | GeneFace | `GeneFace` [audio-chatgpt.py:589-610]() |
| Image | Text | Image Captioning | BLIP | `ImageCaptioning` [audio-chatgpt.py:126-138]() |
| Image | Audio | Image-to-Audio | Make-An-Audio | `I2A` [audio-chatgpt.py:214-273]() |

Sources: [README.md:19-54](), [audio-chatgpt.py:104-772]()

This table summarizes the various conversions between modalities supported by AudioGPT, highlighting its versatility as a multi-modal system.

## Summary

AudioGPT's architecture employs a modular design centered around a Langchain agent that orchestrates various specialized audio processing tools. Each tool integrates one or more foundation models to provide specific capabilities, following a consistent implementation pattern with initialization and inference stages. The system supports a wide range of audio-related tasks, from speech synthesis and recognition to audio generation and analysis, unified under a natural language interface.

For more detailed information about specific components, refer to the following wiki pages:
- Core Components [#2.1]
- Data Flow [#2.2]
- Audio Processing Tools [#3]
- Foundation Models [#4]
- Usage Guide [#5]

Sources: [audio-chatgpt.py:1-774](), [README.md:1-67](), [download.sh:1-43]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This document provides a detailed overview of the main components that make up the AudioGPT system and how they interact with each other. It focuses on the architecture's core building blocks rather than specific audio processing tools. For information about the individual audio tools, see [Audio Processing Tools](#3).

## Introduction to AudioGPT's Component Structure

AudioGPT is built as a language agent system that can understand natural language requests about audio tasks and execute them using specialized tools. The system comprises several key components organized in a hierarchical structure:

```mermaid
graph TD
    User["User"] <--> GradioUI["Gradio UI"]
    GradioUI <--> AudioChatGPT["audio-chatgpt.py"]
    AudioChatGPT --> LangchainAgent["Langchain Agent"]
    LangchainAgent --> ToolSelector["Tool Selection"]
    
    subgraph "Core Components"
        AudioChatGPT
        LangchainAgent
        ToolSelector
        ConversationMemory["Conversation Memory"]
        AudioChatGPT --> ConversationMemory
        LangchainAgent --> ConversationMemory
    end
    
    subgraph "Tool Implementations"
        ToolSelector --> ToolSystem["Tool System"]
        ToolSystem --> SpeechTools["Speech Processing Tools"]
        ToolSystem --> AudioGenTools["Audio Generation Tools"]
        ToolSystem --> AudioAnalysisTools["Audio Analysis Tools"]
        ToolSystem --> VisualAudioTools["Visual-Audio Tools"]
    end
    
    subgraph "Foundation Models"
        SpeechTools --> TTS_Models["TTS Models"]
        SpeechTools --> ASR_Models["ASR Models"]
        AudioGenTools --> T2A_Models["Text-to-Audio Models"]
        AudioAnalysisTools --> A2T_Models["Audio-to-Text Models"]
        VisualAudioTools --> CLIP["CLIP"]
        VisualAudioTools --> StableDiffusion["Stable Diffusion"]
    end
```

Sources: [audio-chatgpt.py:37-66](), [audio-chatgpt.py:13-16]()

## Central Orchestration Component

The main entry point for AudioGPT is the `audio-chatgpt.py` file, which orchestrates all other components. This component:

1. Sets up the system dependencies and import paths
2. Initializes all the specialized audio tools
3. Configures the Langchain agent with these tools
4. Provides the conversational interface definition for how the system should respond

The orchestration component uses a specific prompt template that instructs the agent on how to handle audio files and tool usage:

```
AudioGPT
AudioGPT can not directly read audios, but it has a list of tools to finish different speech, audio, and singing voice tasks. Each audio will have a file name formed as "audio/xxx.wav". When talking about audios, AudioGPT is very strict to the file name and will never fabricate nonexistent files.
AudioGPT is able to use tools in a sequence, and is loyal to the tool observation outputs rather than faking the audio content and audio file name...
```

The format instructions define a specific pattern for tool usage, maintaining a structured thought process:

```
Thought: Do I need to use a tool? Yes
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
```

Sources: [audio-chatgpt.py:1-73]()

## Langchain Agent System

The core intelligence of AudioGPT comes from the Langchain agent framework. This component:

1. Takes user input and determines if a tool needs to be used
2. Selects the appropriate audio tool for the task
3. Passes inputs to the tool and incorporates the tool's output into its response
4. Maintains conversation context through a memory buffer

```mermaid
sequenceDiagram
    participant User
    participant LangchainAgent as "Langchain Agent"
    participant ToolSystem as "Tool System"
    participant Memory as "Conversation Memory"
    
    User->>LangchainAgent: Input query
    LangchainAgent->>Memory: Retrieve conversation history
    LangchainAgent->>LangchainAgent: Determine if tool needed
    
    alt Tool needed
        LangchainAgent->>ToolSystem: Select appropriate tool
        ToolSystem->>ToolSystem: Run tool inference
        ToolSystem->>LangchainAgent: Return tool observation
        LangchainAgent->>User: Formulate response with tool output
    else No tool needed
        LangchainAgent->>User: Direct response
    end
    
    LangchainAgent->>Memory: Update conversation history
```

The agent is implemented using OpenAI's language model, initialized with:

```python
def initialize_agent(
    tools: List[Tool],
    llm: OpenAI,
    agent_type: str,
    memory: ConversationBufferMemory,
    ...
)
```

Sources: [audio-chatgpt.py:13-16](), [audio-chatgpt.py:37-73]()

## Tool System Architecture

The tool system is a key component that enables AudioGPT to perform specialized audio tasks. Each tool follows a consistent implementation pattern:

```mermaid
classDiagram
    class GenericTool {
        +__init__(device)
        +inference(input)
        -_initialize_model(config, ckpt)
    }
    
    class T2A {
        +__init__(device)
        +inference(text)
        -_initialize_model(config, ckpt)
        -txt2audio(text, seed, scale, steps)
        -select_best_audio(prompt, wav_list)
    }
    
    class TTS {
        +__init__(device)
        +inference(text)
        -set_model_hparams()
    }
    
    class ASR {
        +__init__(device)
        +inference(audio_path)
        +translate_english(audio_path)
    }
    
    GenericTool <|-- T2A
    GenericTool <|-- TTS
    GenericTool <|-- ASR
```

Each tool class follows these common patterns:

1. An `__init__` method that loads the necessary models onto the specified device
2. An `inference` method that takes input specific to the tool's function
3. Helper methods for model initialization and processing
4. Output as either a file path (for audio/image outputs) or direct text (for transcriptions)

Sources: [audio-chatgpt.py:104-774]()

### Tool Categories

The tools in AudioGPT can be grouped into four main categories:

| Category | Purpose | Example Tools |
|----------|---------|---------------|
| Speech Processing | Process speech audio | TTS, ASR, TTS_OOD, Binaural |
| Audio Generation | Create audio content | T2A, T2S, Inpaint |
| Audio Analysis | Extract information from audio | A2T, SoundDetection, TargetSoundDetection, SoundExtraction |
| Visual-Audio Conversion | Convert between audio and visual modalities | T2I, I2A, ImageCaptioning, GeneFace |

Sources: [audio-chatgpt.py:104-774]()

## Foundation Model Integration

AudioGPT leverages several state-of-the-art foundation models, which are loaded by each specialized tool. These models are downloaded during system setup using the download script:

```mermaid
graph TD
    subgraph "Model Management"
        Download["download.sh"] --> ModelCheckpoints["Model Checkpoints"]
        ModelCheckpoints --> ToolLoading["Tool Loading"]
    end
    
    subgraph "Key Foundation Models"
        ModelCheckpoints --> MakeAnAudio["Make-An-Audio"]
        ModelCheckpoints --> PortaSpeech["PortaSpeech"]
        ModelCheckpoints --> DiffSinger["DiffSinger"]
        ModelCheckpoints --> Whisper["Whisper ASR"]
        ModelCheckpoints --> BigVGAN["BigVGAN Vocoder"]
        ModelCheckpoints --> CLAP["CLAP"]
    end
    
    subgraph "Tool to Model Mapping"
        T2A["T2A Tool"] --> MakeAnAudio
        TTS["TTS Tool"] --> PortaSpeech
        T2S["T2S Tool"] --> DiffSinger
        ASR["ASR Tool"] --> Whisper
        MultipleTools["Audio Generation Tools"] --> BigVGAN
        TargetSoundTool["Target Sound Detection"] --> CLAP
    end
```

The foundation models are initialized during tool creation and share a common pattern of:
1. Loading model configurations (typically with OmegaConf)
2. Loading model weights from checkpoints
3. Moving models to the appropriate device (CPU/GPU)

Sources: [audio-chatgpt.py:144-156](), [audio-chatgpt.py:219-231](), [download.sh:1-43]()

## Data Flow and File Management

AudioGPT handles data through a file-based approach, where audio files and images are saved to disk and referenced by path:

```mermaid
flowchart TD
    UserInput["User Input"] --> |"Text Query"| LangchainAgent
    AudioInput["Audio Input"] --> |"Save to disk"| AudioFile["audio/xxxx.wav"]
    ImageInput["Image Input"] --> |"Save to disk"| ImageFile["image/xxxx.png"]
    
    LangchainAgent --> ToolSystem
    AudioFile --> ToolSystem
    ImageFile --> ToolSystem
    
    ToolSystem --> |"Process"| OutputFile["Generated File"]
    OutputFile --> |"File Path"| LangchainAgent
    LangchainAgent --> |"Response with file reference"| UserOutput["User Output"]
    
    subgraph "File Management System"
        AudioFile
        ImageFile
        OutputFile
        UUID["UUID Generation\nfor file naming"]
        UUID --> AudioFile
        UUID --> ImageFile
        UUID --> OutputFile
    end
```

Each tool:
1. Receives input data (text, audio path, image path)
2. Processes it using the appropriate model
3. Generates output data
4. Saves the output to a file with a UUID-based name
5. Returns the file path to the agent

This pattern enables a consistent interface while handling different types of media.

Sources: [audio-chatgpt.py:92-101](), [audio-chatgpt.py:118-124](), [audio-chatgpt.py:207-212]()

## Voice Processing Pipeline

For audio generation tools, AudioGPT typically follows this processing pipeline:

```mermaid
flowchart LR
    Input["Input (Text/Audio/Image)"] --> Model["Foundation Model"]
    Model --> MelSpec["Mel-Spectrogram"]
    MelSpec --> Vocoder["BigVGAN Vocoder"]
    Vocoder --> AudioWaveform["Audio Waveform"]
    AudioWaveform --> OutputFile["Output File (audio/xxxx.wav)"]
    
    subgraph "Vocoder Process"
        MelSpec
        Vocoder
        AudioWaveform
    end
```

The vocoder component (particularly BigVGAN) is a critical shared resource that converts mel-spectrograms to waveforms across multiple tools.

Sources: [audio-chatgpt.py:144-146](), [audio-chatgpt.py:177-182]()

## Component Initialization Process

When AudioGPT starts, it follows a specific initialization sequence:

1. Import all necessary libraries
2. Set up system paths
3. Initialize the LLM (OpenAI)
4. Initialize each tool with the appropriate device
5. Register tools with the Langchain agent
6. Set up the conversation memory
7. Configure the Gradio UI

This initialization process ensures that all components are properly loaded and connected before the system begins accepting user input.

Sources: [audio-chatgpt.py:1-9](), [audio-chatgpt.py:13-36]()

## Conversation Memory Management

AudioGPT includes a conversation memory system that:

1. Stores the chat history
2. Truncates the history when it gets too long
3. Provides context for the agent's responses

```python
def cut_dialogue_history(history_memory, keep_last_n_words = 500):
    tokens = history_memory.split()
    n_tokens = len(tokens)
    print(f"history_memory:{history_memory}, n_tokens: {n_tokens}")
    if n_tokens < keep_last_n_words:
        return history_memory
    else:
        paragraphs = history_memory.split('\n')
        last_n_tokens = n_tokens
        while last_n_tokens >= keep_last_n_words:
            last_n_tokens = last_n_tokens - len(paragraphs[0].split(' '))
            paragraphs = paragraphs[1:]
        return '\n' + '\n'.join(paragraphs)
```

This function ensures that the conversation context doesn't exceed a certain size, which helps maintain performance.

Sources: [audio-chatgpt.py:77-89]()

## Summary

AudioGPT's core architecture consists of:

1. A central orchestration component (audio-chatgpt.py)
2. A Langchain agent that drives the interaction
3. A comprehensive tool system with specialized audio processing capabilities
4. Foundation models that provide the underlying AI capabilities
5. A file-based approach to data management
6. A conversation memory system for context preservation

These components work together to create a powerful audio processing assistant that can understand natural language requests and execute a wide range of audio tasks.

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This page documents how data flows through the AudioGPT system, from user input to final output. It provides a technical overview of the processing steps, data transformations, and interactions between components. For detailed information about the specific components themselves, see [Core Components](#2.1).

## Overview of Data Flow

The AudioGPT system processes three types of input (text, audio, and images), selects appropriate tools using a LangChain agent, executes tool-specific operations, and returns results to the user.

```mermaid
flowchart TD
    subgraph "Input Processing"
        UserInput["User Input"] --> TextInput["Text Query"]
        UserInput --> AudioInput["Audio File"]
        UserInput --> ImageInput["Image File"]
    end

    subgraph "Conversion Layer"
        AudioInput --> ASR["ASR (Whisper)"]
        ImageInput --> ImgCap["ImageCaptioning"]
        
        ASR --> |"Transcribed Text"| NormalizedInput["Normalized Text Input"]
        ImgCap --> |"Image Caption"| NormalizedInput
        TextInput --> NormalizedInput
    end

    subgraph "Agent Processing"
        NormalizedInput --> LangChain["LangChain Agent"]
        LangChain --> ToolSelection["Tool Selection"]
    end

    subgraph "Tool Execution"
        ToolSelection --> T2A["Text-to-Audio"]
        ToolSelection --> TTS["Text-to-Speech"]
        ToolSelection --> T2S["Text-to-Singing"]
        ToolSelection --> I2A["Image-to-Audio"]
        ToolSelection --> SoundDet["Sound Detection"]
        ToolSelection --> OtherTools["Other Tools..."]
    end

    subgraph "Output Generation"
        T2A --> |".wav file"| FileOutput["Output Files"]
        TTS --> |".wav file"| FileOutput
        T2S --> |".wav file"| FileOutput
        I2A --> |".wav file"| FileOutput
        SoundDet --> |".png file"| FileOutput
        OtherTools --> |"Various files"| FileOutput
        
        FileOutput --> |"File paths"| LangChain
        LangChain --> |"Natural language response"| UserOutput["User Output"]
    end
```

Sources: [audio-chatgpt.py:36-73](), [audio-chatgpt.py:140-273](), [audio-chatgpt.py:275-297]()

## Input Processing

The AudioGPT system accepts three types of input, each processed differently before being handed to the LangChain agent:

| Input Type | Processing | Implementation |
|------------|------------|----------------|
| Text Query | Passed directly to LangChain agent | Direct string handling |
| Audio File | Processed by ASR to extract text content | Whisper model |
| Image File | Processed by ImageCaptioning to generate description | BLIP model |

### Text Input Flow

Text queries are passed directly to the LangChain agent without preprocessing. The agent uses the OpenAI API to understand the request and determine which tool to use.

### Audio Input Flow

When an audio file is uploaded:

1. It is passed to the Automatic Speech Recognition (ASR) tool
2. The Whisper model transcribes the audio to text
3. The transcribed text is passed to the LangChain agent

```mermaid
sequenceDiagram
    participant User
    participant System as "AudioGPT"
    participant ASR as "ASR (Whisper)"
    participant Agent as "LangChain Agent"
    
    User->>System: Upload audio file
    System->>ASR: Process audio
    ASR->>ASR: Load audio
    ASR->>ASR: Generate mel spectrogram
    ASR->>ASR: Run Whisper model
    ASR->>Agent: Return transcribed text
    Agent->>Agent: Process text request
```

Sources: [audio-chatgpt.py:560-577]()

### Image Input Flow

When an image file is uploaded:

1. It is passed to the ImageCaptioning tool
2. The BLIP model generates a text description
3. The caption is passed to the LangChain agent

```mermaid
sequenceDiagram
    participant User
    participant System as "AudioGPT"
    participant ImgCap as "ImageCaptioning"
    participant Agent as "LangChain Agent"
    
    User->>System: Upload image file
    System->>ImgCap: Process image
    ImgCap->>ImgCap: Load image
    ImgCap->>ImgCap: Run BLIP model
    ImgCap->>Agent: Return image caption
    Agent->>Agent: Process text request
```

Sources: [audio-chatgpt.py:126-138]()

## Tool Selection

Once the input is normalized to text, the LangChain agent uses a formatted prompt to decide which tool to use. The agent follows a specific prompt format defined in the system:

1. The prompt starts with `AUDIO_CHATGPT_PREFIX` which introduces the system capabilities
2. It includes `AUDIO_CHATGPT_FORMAT_INSTRUCTIONS` which explains how to use tools
3. It ends with `AUDIO_CHATGPT_SUFFIX` which provides additional guidelines

The LangChain agent uses these prompts with the OpenAI API to:
- Analyze the user request
- Decide which tool is appropriate
- Format the input for the selected tool
- Interpret the tool's output

```mermaid
flowchart TD
    subgraph "LangChain Agent Processing"
        Input["Normalized Text Input"] --> AgentThinking["Agent Reasoning"]
        AgentThinking --> ToolChoice["Tool Selection Decision"]
        ToolChoice --> |"Choose appropriate tool"| ToolExecution["Tool Execution"]
        ToolExecution --> ToolOutput["Tool Output"]
        ToolOutput --> ResponseFormulation["Response Formulation"]
        ResponseFormulation --> FinalResponse["Final Response to User"]
    end
```

Sources: [audio-chatgpt.py:13-73]()

## Tool Execution Flow

Each tool in the system has a similar pattern of data flow:

1. **Initialization**: Load models and resources
2. **Input Processing**: Format input for the specific model
3. **Model Inference**: Run the core model operation
4. **Output Generation**: Create and save output files
5. **Return Value**: Return file path(s) to the agent

Below is a typical data flow in the Text-to-Audio (T2A) tool:

```mermaid
flowchart TD
    subgraph "T2A Tool Flow"
        TextInput["Text Input"] --> CondProcess["Conditioning Processing"]
        CondProcess --> DiffusionSampling["DDIM Sampling"]
        DiffusionSampling --> MelSpec["Mel-Spectrogram"]
        MelSpec --> VocoderProcess["BigVGAN Vocoder"]
        VocoderProcess --> WavGen["Waveform Generation"]
        WavGen --> FileSave["Save .wav File"]
        FileSave --> ReturnPath["Return File Path"]
    end
```

Sources: [audio-chatgpt.py:140-212]()

Similarly, the Image-to-Audio (I2A) tool processes image data:

```mermaid
flowchart TD
    subgraph "I2A Tool Flow"
        ImageInput["Image Input"] --> ImgProcess["Image Processing"]
        ImgProcess --> ImgEmbed["Image Embedding"]
        ImgEmbed --> DiffusionSampling["DDIM Sampling"]
        DiffusionSampling --> MelSpec["Mel-Spectrogram"]
        MelSpec --> VocoderProcess["BigVGAN Vocoder"]
        VocoderProcess --> WavGen["Waveform Generation"]
        WavGen --> FileSave["Save .wav File"]
        FileSave --> ReturnPath["Return File Path"]
    end
```

Sources: [audio-chatgpt.py:214-273]()

## File Output Management

A key aspect of the data flow is how the system manages output files:

1. Each tool generates unique filenames using UUID for their outputs
2. Files are saved in specific directories:
   - Audio files in `/audio/`
   - Image files in `/image/`
   - Video files in `/video/`
3. File paths are returned to the LangChain agent
4. The agent incorporates these paths in its response to the user

```mermaid
flowchart TD
    subgraph "File Generation Flow"
        Tool["Tool Processing"] --> GenerateUUID["Generate UUID"]
        GenerateUUID --> CreatePath["Create File Path"]
        CreatePath --> SaveOutput["Save Output File"]
        SaveOutput --> ReturnPath["Return Path to Agent"]
    end
```

The standard pattern for generating a unique audio filename is:

```
audio_filename = os.path.join('audio', str(uuid.uuid4())[0:8] + ".wav")
```

This is consistent across tools, ensuring unique filenames for each output.

Sources: [audio-chatgpt.py:100-102](), [audio-chatgpt.py:209-211](), [audio-chatgpt.py:270-272](), [audio-chatgpt.py:294-296]()

## Complete System Data Flow

The following diagram illustrates the complete data flow through the AudioGPT system, from initial user input to final response:

```mermaid
flowchart TD
    User["User"] --> |"Provides Input"| UI["Gradio UI"]
    UI --> |"Text Query"| Agent["LangChain Agent"]
    UI --> |"Audio File"| ASRTool["ASR"]
    UI --> |"Image File"| ImgCapTool["ImageCaptioning"]
    
    ASRTool --> |"Transcribed Text"| Agent
    ImgCapTool --> |"Image Caption"| Agent
    
    Agent --> |"Tool Selection"| Tools["Tool Selection"]
    
    Tools --> |"Text-to-Audio Request"| T2A["T2A Tool"]
    Tools --> |"Text-to-Speech Request"| TTS["TTS Tool"]
    Tools --> |"Image-to-Audio Request"| I2A["I2A Tool"]
    Tools --> |"Text-to-Singing Request"| T2S["T2S Tool"]
    Tools --> |"Sound Detection Request"| SoundDet["Sound Detection Tool"]
    Tools --> |"Other Requests"| OtherTools["Other Tools"]
    
    T2A --> |"Generate Audio"| MelGen1["Generate Mel-Spectrogram"]
    MelGen1 --> Vocoder1["BigVGAN Vocoder"]
    Vocoder1 --> AudioFile1["Audio File (.wav)"]
    
    TTS --> |"Generate Speech"| MelGen2["Generate Mel-Spectrogram"]
    MelGen2 --> Vocoder2["HiFiGAN Vocoder"]
    Vocoder2 --> AudioFile2["Audio File (.wav)"]
    
    I2A --> |"Generate Audio from Image"| ImgEmbed["Image Embedding"]
    ImgEmbed --> MelGen3["Generate Mel-Spectrogram"]
    MelGen3 --> Vocoder3["BigVGAN Vocoder"]
    Vocoder3 --> AudioFile3["Audio File (.wav)"]
    
    T2S --> |"Generate Singing Voice"| DiffSinger["DiffSinger/VISinger"]
    DiffSinger --> AudioFile4["Audio File (.wav)"]
    
    SoundDet --> |"Detect Sounds"| DetModel["Detection Model"]
    DetModel --> ImgFile["Visualization (.png)"]
    
    OtherTools --> |"Process Request"| OtherFiles["Various Output Files"]
    
    AudioFile1 --> |"File Path"| FileOutput["File Output Paths"]
    AudioFile2 --> |"File Path"| FileOutput
    AudioFile3 --> |"File Path"| FileOutput
    AudioFile4 --> |"File Path"| FileOutput
    ImgFile --> |"File Path"| FileOutput
    OtherFiles --> |"File Path"| FileOutput
    
    FileOutput --> |"File References"| Agent
    Agent --> |"Formulate Response"| Response["Response with File References"]
    Response --> UI
    UI --> |"Display Results"| User
```

Sources: [audio-chatgpt.py:9-585](), [download.sh:1-43]()

## Data Flow Between Components

The data flow between components is facilitated through file paths rather than in-memory data structures. This design choice enables:

1. **Component Isolation**: Each tool operates independently
2. **Persistence**: Generated content persists beyond the tool's execution
3. **Simple Interface**: File paths provide a uniform interface between components

The primary directories involved in data flow are:

| Directory | Purpose | Created By |
|-----------|---------|------------|
| `/audio/` | Audio output files (.wav) | Audio generation tools |
| `/image/` | Image output files (.png) | Visualization tools |
| `/video/` | Video output files (.mp4) | Video generation tools |
| `/checkpoints/` | Pre-trained model files | Download script |

Sources: [download.sh:1-5](), [audio-chatgpt.py:100-102]()

## Memory Management

The LangChain agent manages conversation context through `ConversationBufferMemory`. For longer conversations, the `cut_dialogue_history` function trims the conversation history to keep only the most recent and relevant parts.

```mermaid
flowchart TD
    subgraph "Memory Management"
        Conversation["Conversation History"] --> CheckLength["Check Length"]
        CheckLength --> |"Exceeds limit"| Trim["Trim History"]
        CheckLength --> |"Within limit"| Keep["Keep Full History"]
        Trim --> UpdatedHistory["Updated History"]
        Keep --> UpdatedHistory
    end
```

Sources: [audio-chatgpt.py:77-89]()

## Conclusion

The AudioGPT data flow is characterized by a modular design where a central LangChain agent coordinates specialized audio tools. The flow follows these key steps:

1. User input is normalized to text through appropriate preprocessing
2. The LangChain agent selects the appropriate tool based on the request
3. The tool processes the input and generates output files
4. Output file paths are returned to the agent
5. The agent incorporates these file references in its response to the user

This design allows the system to handle diverse audio processing tasks while maintaining a consistent user experience and interaction pattern.

---

# Page: Audio Processing Tools

# Audio Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [assets/README.md](assets/README.md)
- [assets/detection.png](assets/detection.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/tsd.png](assets/tsd.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of the various audio processing tools available in the AudioGPT system. These tools enable users to perform a wide range of audio-related tasks including speech synthesis, audio generation, audio analysis, singing voice synthesis, and conversion between visual and audio modalities. For information about how these tools fit into the overall system architecture, see [System Architecture](#2).

## Tool Categories

The audio processing tools in AudioGPT are organized into five main categories, each containing specialized tools for different audio-related tasks.

```mermaid
graph TD
    AudioTools["Audio Processing Tools"] --> SpeechTools["Speech Processing Tools"]
    AudioTools --> GenTools["Audio Generation Tools"]
    AudioTools --> AnalysisTools["Audio Analysis Tools"]
    AudioTools --> SingingTools["Singing Voice Synthesis"]
    AudioTools --> VisualAudioTools["Visual-Audio Conversion Tools"]
    
    SpeechTools --> TTS["TTS (PortaSpeech)"]
    SpeechTools --> StyleTTS["TTS_OOD (GenerSpeech)"]
    SpeechTools --> ASR["ASR (Whisper)"]
    SpeechTools --> Binaural["Binaural (NeuralWarp)"]
    
    GenTools --> T2A["T2A (Make-An-Audio)"]
    GenTools --> Inpaint["Inpaint (Make-An-Audio)"]
    
    AnalysisTools --> A2T["A2T (AudioCap)"]
    AnalysisTools --> SD["SoundDetection (PVT)"]
    AnalysisTools --> TSD["TargetSoundDetection (CLIP+TSDNet)"]
    AnalysisTools --> SE["SoundExtraction (LASSNet)"]
    
    SingingTools --> T2S["T2S (DiffSinger)"]
    SingingTools --> VISinger["t2s_VISinger (VISinger)"]
    
    VisualAudioTools --> I2A["I2A (Make-An-Audio)"]
    VisualAudioTools --> GeneFace["GeneFace (GeneFace)"]
```

Sources: [audio-chatgpt.py:1-773](), [README.md:19-55]()

## Speech Processing Tools

### Text-to-Speech (TTS)

The Text-to-Speech tool converts written text into spoken words. It uses the PortaSpeech model to generate high-quality speech.

Implementation:
- Class: `TTS` defined in [audio-chatgpt.py:275-296]()
- Foundation model: PortaSpeech
- Input: Text string
- Output: Audio file with synthetic speech (.wav format)

Example usage:
```python
tts = TTS(device)
audio_filename = tts.inference("Here is some text to be converted to speech.")
```

Sources: [audio-chatgpt.py:275-296](), [README.md:22-26]()

### Style Transfer TTS (GenerSpeech)

This tool allows transferring the speaking style from a reference audio to a new piece of text, enabling style-controlled speech synthesis.

Implementation:
- Class: `TTS_OOD` defined in [audio-chatgpt.py:383-416]()
- Foundation model: GenerSpeech
- Input: Reference audio path and text, comma-separated
- Output: Audio file with style-transferred speech (.wav format)

Example usage:
```python
tts_ood = TTS_OOD(device)
audio_filename = tts_ood.inference("reference_audio.wav,Text to be spoken in the style of the reference audio.")
```

Sources: [audio-chatgpt.py:383-416](), [README.md:22-26]()

### Automatic Speech Recognition (ASR)

This tool converts spoken language into written text. It uses the Whisper model for accurate speech recognition.

Implementation:
- Class: `ASR` defined in [audio-chatgpt.py:560-576]()
- Foundation model: OpenAI's Whisper
- Input: Audio file path
- Output: Transcribed text

Example usage:
```python
asr = ASR(device)
text = asr.inference("speech_audio.wav")
```

Sources: [audio-chatgpt.py:560-576](), [README.md:22-26]()

### Mono-to-Binaural Conversion

This tool converts mono audio to binaural, creating a 3D audio effect that simulates how we naturally hear sounds.

Implementation:
- Class: `Binaural` defined in [audio-chatgpt.py:713-773]()
- Foundation model: NeuralWarp
- Input: Mono audio file path
- Output: Binaural audio file (.wav format)

Example usage:
```python
binaural = Binaural(device)
binaural_audio = binaural.inference("mono_audio.wav")
```

Sources: [audio-chatgpt.py:713-773](), [README.md:22-26]()

## Audio Generation Tools

### Text-to-Audio (T2A)

This tool generates audio based on textual descriptions. It can create various sounds from simple descriptions.

Implementation:
- Class: `T2A` defined in [audio-chatgpt.py:140-212]()
- Foundation model: Make-An-Audio
- Input: Text description
- Output: Audio file (.wav format)

Example usage:
```python
t2a = T2A(device)
audio_filename = t2a.inference("A piano playing a gentle melody.")
```

Sources: [audio-chatgpt.py:140-212](), [README.md:40-44]()

### Audio Inpainting

This tool fills in missing or corrupted portions of audio. It's useful for restoring audio quality by replacing damaged or unwanted sections.

Implementation:
- Class: `Inpaint` defined in [audio-chatgpt.py:418-558]()
- Foundation model: Make-An-Audio inpainting model
- Input: Audio file and a mask indicating regions to inpaint
- Output: Inpainted audio file (.wav format) and visualization (.png format)

Example usage:
```python
inpaint = Inpaint(device)
image_filename, audio_filename = inpaint.inference(input_audio, mel_and_mask)
```

Sources: [audio-chatgpt.py:418-558](), [README.md:40-44](), [assets/README.md:44-51]()

## Audio Analysis Tools

### Audio-to-Text (A2T)

This tool generates textual descriptions of audio content. It's useful for understanding what's happening in an audio clip.

Implementation:
- Class: `A2T` defined in [audio-chatgpt.py:578-587]()
- Foundation model: AudioCap
- Input: Audio file path
- Output: Textual description

Example usage:
```python
a2t = A2T(device)
caption = a2t.inference("audio_sample.wav")
```

Sources: [audio-chatgpt.py:578-587](), [README.md:45-47](), [assets/README.md:61-67]()

### Sound Detection

This tool identifies different sounds present in an audio clip. It can detect a wide range of sound events across the duration of the audio.

Implementation:
- Class: `SoundDetection` defined in [audio-chatgpt.py:612-673]()
- Foundation model: PVT (Pyramid Vision Transformer)
- Input: Audio file path
- Output: Visualization of detected sounds over time (.png format)

Example usage:
```python
sd = SoundDetection(device)
image_filename = sd.inference("audio_sample.wav")
```

Sources: [audio-chatgpt.py:612-673](), [README.md:45-47](), [assets/README.md:70-76]()

### Target Sound Detection

This tool detects specific sounds in audio based on textual descriptions. It's useful for finding particular sounds of interest.

Implementation:
- Class: `TargetSoundDetection` defined in [audio-chatgpt.py:775-805]()
- Foundation models: CLIP for text encoding + TSDNet for sound detection
- Input: Audio file path and textual description
- Output: Visualization showing where the target sound occurs (.png format)

Example usage:
```python
tsd = TargetSoundDetection(device)
result = tsd.inference("audio_sample.wav", "barking dog")
```

Sources: [audio-chatgpt.py:775-805](), [README.md:45-47](), [assets/README.md:86-90]()

### Sound Extraction

This tool extracts specific sounds from audio based on textual descriptions. It's useful for isolating sounds of interest from a mixed audio source.

Implementation:
- Class: `SoundExtraction` defined in [audio-chatgpt.py:675-711]()
- Foundation model: LASSNet
- Input: Audio file path and textual description, comma-separated
- Output: Extracted audio file (.wav format)

Example usage:
```python
se = SoundExtraction(device)
audio_filename = se.inference("audio_sample.wav,bird singing")
```

Sources: [audio-chatgpt.py:675-711](), [README.md:45-47](), [assets/README.md:92-97]()

## Singing Voice Synthesis

### Text-to-Singing (T2S)

This tool converts text and musical notation into singing. It generates a singing voice with the specified lyrics and melody.

Implementation:
- Class: `T2S` defined in [audio-chatgpt.py:298-339]()
- Foundation model: DiffSinger
- Input: Text, notes, and note durations, comma-separated
- Output: Audio file with singing (.wav format)

Example usage:
```python
t2s = T2S(device)
audio_filename = t2s.inference("Text to sing,C4 D4 E4,0.5 0.5 1.0")
```

Sources: [audio-chatgpt.py:298-339](), [README.md:33-37](), [NeuralSeq/inference/svs/ds_e2e.py:1-67]()

### VISinger

An alternative singing voice synthesis tool that offers different voice characteristics.

Implementation:
- Class: `t2s_VISinger` defined in [audio-chatgpt.py:341-381]()
- Foundation model: VISinger
- Input: Text, notes, and note durations, comma-separated
- Output: Audio file with singing (.wav format)

Example usage:
```python
visinger = t2s_VISinger(device)
audio_filename = visinger.inference("Text to sing,C4 D4 E4,0.5 0.5 1.0")
```

Sources: [audio-chatgpt.py:341-381](), [README.md:33-37]()

## Visual-Audio Conversion Tools

### Image-to-Audio (I2A)

This tool generates audio based on images. It can create sounds that match the content of an image.

Implementation:
- Class: `I2A` defined in [audio-chatgpt.py:214-273]()
- Foundation model: Make-An-Audio
- Input: Image file path
- Output: Audio file (.wav format)

Example usage:
```python
i2a = I2A(device)
audio_filename = i2a.inference("image.png")
```

Sources: [audio-chatgpt.py:214-273](), [README.md:53-54](), [assets/README.md:53-59]()

### GeneFace (Audio to Talking Head)

This tool animates a face to match a given audio clip, creating a talking head video.

Implementation:
- Class: `GeneFace` defined in [audio-chatgpt.py:589-611]()
- Foundation model: GeneFace
- Input: Audio file path
- Output: Video file with talking head (.mp4 format)

Example usage:
```python
geneface = GeneFace(device)
video_filename = geneface.inference("speech_audio.wav")
```

Sources: [audio-chatgpt.py:589-611](), [README.md:52-54]()

## Tool Implementation Architecture

Each audio processing tool in AudioGPT follows a similar implementation pattern, making it easy to understand and extend the system.

```mermaid
classDiagram
    class "AudioTool" {
        +__init__(device: str)
        +inference(input: str) -> str
    }
    
    class "T2A" {
        -sampler: DDIMSampler
        -vocoder: VocoderBigVGAN
        +__init__(device: str)
        +_initialize_model(config: str, ckpt: str, device: str) -> DDIMSampler
        +txt2audio(text: str, seed: int, scale: float, ddim_steps: int, n_samples: int, W: int, H: int) -> tuple
        +select_best_audio(prompt: str, wav_list: list) -> tuple
        +inference(text: str, seed: int, scale: float, ddim_steps: int, n_samples: int, W: int, H: int) -> str
    }
    
    class "ASR" {
        -model: WhisperModel
        +__init__(device: str)
        +inference(audio_path: str) -> str
        +translate_english(audio_path: str) -> str
    }
    
    class "SoundDetection" {
        -device: str
        -sample_rate: int
        -window_size: int
        -hop_size: int
        -model: PVT
        +__init__(device: str)
        +inference(audio_path: str) -> str
    }
    
    "AudioTool" <|-- "T2A"
    "AudioTool" <|-- "ASR"
    "AudioTool" <|-- "SoundDetection"
```

The typical implementation includes:
1. An `__init__` method that initializes the necessary models and device settings
2. An `inference` method that processes inputs and returns outputs (typically file paths)
3. Helper methods for preprocessing inputs and postprocessing outputs
4. Model loading and configuration code

Sources: [audio-chatgpt.py:140-805]()

## Data Flow in Audio Processing

The typical data flow when using audio processing tools is shown in the diagram below. It illustrates how user inputs are processed through the system and how outputs are generated.

```mermaid
flowchart TD
    User["User"] --> |"Request (text/audio/image)"| LangchainAgent["Langchain Agent"]
    LangchainAgent --> |"Selects appropriate tool"| AudioTool["Audio Processing Tool"]
    
    subgraph "Tool Execution Flow"
        AudioTool --> |"Loads input"| Preprocessing["Input Preprocessing"]
        Preprocessing --> |"Prepared input"| FoundationModel["Foundation Model"]
        FoundationModel --> |"Raw output"| Postprocessing["Output Postprocessing"]
        Postprocessing --> |"Saves output"| OutputFile["Output File"]
    end
    
    OutputFile --> |"File path"| LangchainAgent
    LangchainAgent --> |"Response with file reference"| User
```

The flow typically involves:
1. User submits a request through the Gradio interface
2. The Langchain agent analyzes the request and selects the appropriate tool
3. The tool preprocesses the input (e.g., loading audio, text tokenization)
4. The foundation model generates the output (e.g., audio waveform, text)
5. The output is postprocessed and saved to a file
6. The file path is returned to the agent
7. The agent formulates a response to the user with a reference to the file

Sources: [audio-chatgpt.py:37-73]()

## Tool Class Structure and Relationships

The following diagram shows the relationship between the different tool classes in the codebase and their foundation models.

```mermaid
graph TD
    subgraph "Speech Processing"
        TTS["TTS Class\n[audio-chatgpt.py:275-296]"] --> PortaSpeech["PortaSpeech Model"]
        TTS_OOD["TTS_OOD Class\n[audio-chatgpt.py:383-416]"] --> GenerSpeech["GenerSpeech Model"]
        ASR["ASR Class\n[audio-chatgpt.py:560-576]"] --> Whisper["Whisper Model"]
        Binaural["Binaural Class\n[audio-chatgpt.py:713-773]"] --> NeuralWarp["NeuralWarp Model"]
    end
    
    subgraph "Audio Generation"
        T2A["T2A Class\n[audio-chatgpt.py:140-212]"] --> MakeAnAudio["Make-An-Audio Model"]
        Inpaint["Inpaint Class\n[audio-chatgpt.py:418-558]"] --> MakeAnAudioInpaint["Make-An-Audio Inpaint Model"]
        
        T2A --> VocoderBigVGAN["BigVGAN Vocoder"]
        Inpaint --> VocoderBigVGAN
    end
    
    subgraph "Audio Analysis"
        A2T["A2T Class\n[audio-chatgpt.py:578-587]"] --> AudioCap["AudioCap Model"]
        SoundDetection["SoundDetection Class\n[audio-chatgpt.py:612-673]"] --> PVT["PVT Model"]
        TargetSoundDetection["TargetSoundDetection Class\n[audio-chatgpt.py:775-805]"] --> CLIP["CLIP Model"]
        TargetSoundDetection --> TSDNet["TSDNet Model"]
        SoundExtraction["SoundExtraction Class\n[audio-chatgpt.py:675-711]"] --> LASSNet["LASSNet Model"]
    end
    
    subgraph "Singing Voice Synthesis"
        T2S["T2S Class\n[audio-chatgpt.py:298-339]"] --> DiffSinger["DiffSinger Model"]
        t2s_VISinger["t2s_VISinger Class\n[audio-chatgpt.py:341-381]"] --> VISinger["VISinger Model"]
    end
    
    subgraph "Visual-Audio Conversion"
        I2A["I2A Class\n[audio-chatgpt.py:214-273]"] --> MakeAnAudio
        GeneFace["GeneFace Class\n[audio-chatgpt.py:589-611]"] --> GeneFaceModel["GeneFace Model"]
    end
```

This diagram shows how each tool class is connected to its underlying foundation models. Note that some tools share the same foundation models, such as T2A and I2A both using Make-An-Audio.

Sources: [audio-chatgpt.py:140-805](), [README.md:19-55](), [download.sh:1-43]()

## Vocoder Architecture

Many of the audio generation tools rely on the BigVGAN vocoder to convert spectrograms into waveforms. The vocoder is a critical component for high-quality audio synthesis.

```mermaid
graph LR
    ToolOutput["Tool Output\n(Mel Spectrogram)"] --> Vocoder["VocoderBigVGAN\n[audio-chatgpt.py:26]"]
    Vocoder --> WaveformOutput["Audio Waveform\n(.wav file)"]
    
    subgraph "BigVGAN Components"
        UpsampleLayers["Upsample Layers"]
        AMPBlocks["Anti-aliased Multi-Period Blocks"]
        SnakeActivation["Snake Activation Functions"]
        MPD["Multi-Period Discriminator"]
    end
    
    Vocoder --> UpsampleLayers
    UpsampleLayers --> AMPBlocks
    AMPBlocks --> SnakeActivation
    SnakeActivation --> MPD
```

The vocoder transforms mel-spectrograms (frequency-time representations) into audio waveforms. It's used by multiple tools including:
- Text-to-Audio (T2A)
- Image-to-Audio (I2A)
- Audio Inpainting (Inpaint)

Sources: [audio-chatgpt.py:26, 145, 146, 423, 424]()

## Supported Formats and Capabilities

The following table summarizes the input and output formats for each audio processing tool:

| Tool | Input Format | Output Format | Key Capability |
|------|-------------|--------------|----------------|
| TTS | Text string | .wav audio file | Convert text to natural speech |
| TTS_OOD | Reference audio + text | .wav audio file | Style-controlled speech synthesis |
| ASR | .wav audio file | Text string | Transcribe speech to text |
| Binaural | Mono .wav audio | Binaural .wav audio | Create 3D audio effect |
| T2A | Text description | .wav audio file | Generate sounds from text descriptions |
| Inpaint | Audio + mask | .wav audio + .png visualization | Fill missing or unwanted audio sections |
| A2T | .wav audio file | Text description | Describe audio content |
| SoundDetection | .wav audio file | .png visualization | Detect multiple sound events |
| TargetSoundDetection | .wav audio + text | .png visualization | Detect specific sounds |
| SoundExtraction | .wav audio + text | .wav audio file | Extract specific sounds |
| T2S | Text + notes + durations | .wav audio file | Generate singing voice |
| t2s_VISinger | Text + notes + durations | .wav audio file | Alternative singing voice synthesis |
| I2A | .png/.jpg image | .wav audio file | Generate audio from images |
| GeneFace | .wav audio file | .mp4 video file | Create talking head animation |

Sources: [audio-chatgpt.py:140-805](), [README.md:19-55](), [assets/README.md:1-97]()

## Conclusion

The audio processing tools in AudioGPT provide a comprehensive suite of capabilities for working with audio data. Whether you need to generate speech, create realistic sounds, analyze audio content, synthesize singing voices, or convert between visual and audio modalities, these tools offer powerful solutions built on state-of-the-art foundation models. The consistent implementation pattern across tools makes the system easy to understand and extend with new capabilities.

Sources: [audio-chatgpt.py:1-805](), [README.md:1-67]()

---

# Page: Speech Processing Tools

# Speech Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [NeuralSeq/README.md](NeuralSeq/README.md)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [assets/README.md](assets/README.md)
- [assets/detection.png](assets/detection.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/tsd.png](assets/tsd.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This page documents the speech processing capabilities within AudioGPT, covering text-to-speech synthesis, speech recognition, speech style transfer, and spatial audio conversion tools. For information about audio generation tools (text-to-audio, audio inpainting, etc.), see [Audio Generation Tools](#3.2).

## Overview

The Speech Processing module provides four primary tools for working with speech audio:

1. **Text-to-Speech (TTS)** - Converts text to natural-sounding speech using the PortaSpeech model
2. **Speech Recognition (ASR)** - Transcribes speech to text using the Whisper model
3. **Style Transfer TTS** - Generates speech with the style/voice of a reference audio using GenerSpeech
4. **Mono-to-Binaural Conversion** - Transforms mono audio into spatial (binaural) audio using NeuralWarp

### Speech Processing Components

```mermaid
graph TD
    subgraph "Speech Processing Tools"
        TTS["class TTS\nPortaSpeech-based"]
        StyleTTS["class TTS_OOD\nGenerSpeech-based"]
        ASR["class ASR\nWhisper-based"]
        Binaural["class Binaural\nNeuralWarp-based"]
    end
    
    TTS -->|"inference(text)"| TTSOutput["Generated Speech\n.wav file"]
    StyleTTS -->|"inference(ref_audio,text)"| StyleOutput["Styled Speech\n.wav file"]
    ASR -->|"inference(audio_path)"| ASROutput["Transcribed Text"]
    Binaural -->|"inference(audio_path)"| BinauralOutput["Binaural Audio\n.wav file"]
```

Sources: [audio-chatgpt.py:275-296](audio-chatgpt.py:275-296), [audio-chatgpt.py:383-416](audio-chatgpt.py:383-416), [audio-chatgpt.py:560-577](audio-chatgpt.py:560-577), [audio-chatgpt.py:712-773](audio-chatgpt.py:712-773)

## Text-to-Speech (TTS)

The Text-to-Speech system converts plain text into natural-sounding speech audio using the PortaSpeech model. It's implemented as a Python class that handles model initialization and inference.

### TTS Architecture and Implementation

```mermaid
graph LR
    TextInput["Text Input"] --> TTS_class["class TTS"]
    
    subgraph "TTS Implementation"
        TTS_class --> TTSInference["TTSInference"]
        TTSInference --> PortaSpeech["PortaSpeech Model\ncheckpoints/ps_adv_baseline"]
        PortaSpeech --> AudioOutput["Audio Signal"]
        AudioOutput --> SoundfileWrite["soundfile.write()"]
        SoundfileWrite --> OutputFile["audio/{uuid}.wav"]
    end
```

The TTS system is implemented in the `TTS` class with these key components:

- **Initialization**: Loads the PortaSpeech model and hyperparameters from `checkpoints/ps_adv_baseline`
- **Model**: Utilizes `TTSInference` from `inference.tts.PortaSpeech` module
- **Inference Method**: Takes text input, generates audio at 22050Hz sample rate
- **Output**: Creates WAV file with a UUID-based filename in the `audio/` directory

Example usage in AudioGPT:

```python
tts = TTS(device='cuda')  # Initialize with GPU if available
audio_path = tts.inference("Generate a speech with this text")
```

Sources: [audio-chatgpt.py:275-296](audio-chatgpt.py:275-296), [README.md:25-26](README.md:25-26), [download.sh:25-26](download.sh:25-26)

## Speech Recognition (ASR)

The Automatic Speech Recognition system transcribes speech from audio files into text using OpenAI's Whisper model. It supports multiple languages and can perform translation to English.

### ASR Architecture and Implementation

```mermaid
graph LR
    AudioInput["Audio Input"] --> ASR_class["class ASR"]
    
    subgraph "ASR Implementation"
        ASR_class --> WhisperLoad["whisper.load_audio()"]
        WhisperLoad --> AudioProcess["Audio Preprocessing\npad_or_trim()"]
        AudioProcess --> MelSpec["log_mel_spectrogram()"]
        MelSpec --> WhisperModel["Whisper Model\n'base' variant"]
        WhisperModel --> LangDetect["detect_language()"]
        LangDetect --> Decode["whisper.decode()"]
        Decode --> TextOutput["Transcribed Text"]
    end
```

The ASR system is implemented in the `ASR` class with these key components:

- **Initialization**: Loads the Whisper "base" model
- **Audio Processing**: Preprocesses audio using Whisper's utilities
- **Language Detection**: Automatically detects the audio language
- **Two Main Methods**: 
  - `inference(audio_path)`: Standard transcription
  - `translate_english(audio_path)`: Transcribe and translate to English

Example usage in AudioGPT:

```python
asr = ASR(device='cuda')
transcription = asr.inference("audio/speech.wav")
```

Sources: [audio-chatgpt.py:560-577](audio-chatgpt.py:560-577), [README.md:27](README.md:27)

## Style Transfer TTS (TTS_OOD)

The Style Transfer TTS system generates speech with the voice characteristics and emotion of a reference audio sample. This enables voice cloning or emotion transfer in speech synthesis.

### Style Transfer TTS Architecture and Implementation

```mermaid
graph TD
    Inputs["'ref_audio.wav,Text to synthesize'"] --> Split["inputs.split(',')"]
    Split --> RefAudio["Reference Audio Path"]
    Split --> TextInput["Text Input"]
    
    subgraph "TTS_OOD Implementation"
        RefAudio --> GenerSpeechInfer["GenerSpeechInfer\n(hp, device)"]
        TextInput --> GenerSpeechInfer
        GenerSpeechInfer --> EmotionEncoder["Emotion Encoder\ncheckpoints/Emotion_encoder.pt"]
        GenerSpeechInfer --> ModelInference["pipe.infer_once(inp)"]
        ModelInference --> ProcessOutput["Scale Output\nwav *= 32767"]
        ProcessOutput --> WavfileWrite["wavfile.write()"]
        WavfileWrite --> OutputFile["audio/{uuid}.wav"]
    end
```

The Style Transfer TTS is implemented in the `TTS_OOD` class with these key components:

- **Initialization**: Loads the GenerSpeech model and configurations
- **Emotion Encoder**: Extracts style/voice characteristics from reference audio
- **Inference Method**: Takes comma-separated string with reference audio path and text
- **Configuration**: Uses `NeuralSeq/modules/GenerSpeech/config/generspeech.yaml`
- **Output**: Creates 16-bit WAV file with scaled audio data

Example usage in AudioGPT:

```python
style_tts = TTS_OOD(device='cuda')
inputs = "reference.wav,Speak using the voice from the reference"
audio_path = style_tts.inference(inputs)
```

Sources: [audio-chatgpt.py:383-416](audio-chatgpt.py:383-416), [README.md:26](README.md:26), [download.sh:15-17](download.sh:15-17)

## Mono-to-Binaural Conversion

The Mono-to-Binaural conversion system transforms mono (single-channel) audio into binaural (spatial) audio, creating an immersive 3D listening experience using the NeuralWarp model.

### Mono-to-Binaural Architecture and Implementation

```mermaid
graph TD
    AudioInput["Mono Audio Input"] --> Binaural_class["class Binaural"]
    
    subgraph "Binaural Implementation"
        Binaural_class --> LibrosaLoad["librosa.load(path, sr=48000, mono=True)"]
        LibrosaLoad --> TorchTensor["torch.from_numpy(mono)"]
        TorchTensor --> PositionSelect["Random Position Selection\nFrom 5 position files"]
        PositionSelect --> DataPrep["Prepare Audio and View"]
        DataPrep --> ChunkProcessing["Process in Chunks\nchunk_size=48000"]
        ChunkProcessing --> BinauralNetwork["BinauralNetwork()\nNeural model inference"]
        BinauralNetwork --> ConcatChunks["Concatenate Chunks"]
        ConcatChunks --> ClampOutput["Clamp values (-1,1)"]
        ClampOutput --> TorchAudioSave["torchaudio.save()"]
        TorchAudioSave --> OutputFile["audio/{uuid}.wav"]
    end
```

The Mono-to-Binaural conversion is implemented in the `Binaural` class with these key components:

- **Initialization**: Loads the BinauralNetwork model and position files
- **Model**: Configured with `view_dim=7`, `warpnet_layers=4`, `warpnet_channels=64` 
- **Position Files**: Five different spatial position profiles randomly selected during inference
- **Processing**: Handles audio in chunks for memory efficiency
- **Sample Rate**: Operates at 48000Hz
- **Output**: Stereo WAV file with spatial audio characteristics

Example usage in AudioGPT:

```python
binaural = Binaural(device='cuda')
spatial_audio_path = binaural.inference("mono_audio.wav")
```

Sources: [audio-chatgpt.py:712-773](audio-chatgpt.py:712-773), [README.md:31](README.md:31)

## Data Flow in Speech Processing Tools

The following diagram illustrates how data flows through the speech processing tools in AudioGPT:

```mermaid
flowchart TD
    User["User"] --> LangchainAgent["Langchain Agent"]
    
    subgraph "Speech Processing Tools Selection"
        LangchainAgent --> |Text Query| ToolSelection["Tool Selection"]
        ToolSelection --> |"Text input"| TTS["TTS\n(Text-to-Speech)"]
        ToolSelection --> |"Reference audio + Text"| StyleTTS["TTS_OOD\n(Style Transfer)"]
        ToolSelection --> |"Audio input"| ASR["ASR\n(Speech Recognition)"]
        ToolSelection --> |"Mono audio"| Binaural["Binaural\n(Mono-to-Binaural)"]
    end
    
    TTS --> |"audio/{uuid}.wav"| TTSOutput["Generated Speech\n(WAV File)"]
    StyleTTS --> |"audio/{uuid}.wav"| StyleOutput["Styled Speech\n(WAV File)"]
    ASR --> |"Transcribed text"| ASROutput["Text Output"]
    Binaural --> |"audio/{uuid}.wav"| BinauralOutput["Spatial Audio\n(WAV File)"]
    
    TTSOutput --> ResponseFormulation["Response Formulation"]
    StyleOutput --> ResponseFormulation
    ASROutput --> ResponseFormulation
    BinauralOutput --> ResponseFormulation
    
    ResponseFormulation --> User
```

Sources: [audio-chatgpt.py:36-73](audio-chatgpt.py:36-73), [audio-chatgpt.py:275-773](audio-chatgpt.py:275-773)

## Model Checkpoints and Dependencies

All speech processing tools require pretrained model checkpoints to function. These are downloaded during system setup via the `download.sh` script:

| Tool | Model Checkpoint(s) | Configuration |
|------|---------------------|--------------|
| TTS (PortaSpeech) | `checkpoints/ps_adv_baseline/model_ckpt_steps_160000.ckpt` | `checkpoints/ps_adv_baseline/config.yaml` |
| Style Transfer (GenerSpeech) | `checkpoints/GenerSpeech/model_ckpt_steps_300000.ckpt`<br>`checkpoints/Emotion_encoder.pt` | `NeuralSeq/modules/GenerSpeech/config/generspeech.yaml` |
| ASR (Whisper) | Loaded via Whisper package | N/A (managed by Whisper library) |
| Binaural (NeuralWarp) | `mono2binaural/useful_ckpts/m2b/binaural_network.net` | 5 position files: `tx_positions[1-5].txt` |

The models generally require PyTorch, and many leverage librosa for audio processing, soundfile/wavfile for I/O operations, and specialized audio transformation libraries.

Sources: [download.sh:15-42](download.sh:15-42), [requirements.txt:12-67](requirements.txt:12-67)

## Usage in AudioGPT System

Speech processing tools are accessed in the AudioGPT system through Langchain tools that are registered with the agent:

1. The user provides a query or uploads an audio file
2. The Langchain agent parses the query and determines which tool to use
3. The appropriate speech processing tool is invoked with relevant inputs
4. The output (audio file path or transcribed text) is returned to the agent
5. The agent formulates a natural language response incorporating the tool's output

These tools handle a wide range of speech-related tasks, from generating speech from text to analyzing and manipulating existing speech recordings.

Sources: [audio-chatgpt.py:36-73](audio-chatgpt.py:36-73), [assets/README.md:2-32](assets/README.md:2-32)

---

# Page: Audio Generation Tools

# Audio Generation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [assets/README.md](assets/README.md)
- [assets/detection.png](assets/detection.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/tsd.png](assets/tsd.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/__init__.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/__init__.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/activations.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/activations.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/__init__.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/__init__.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/act.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/act.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/filter.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/filter.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/resample.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/resample.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py)

</details>



This page documents the audio generation tools available in the AudioGPT system. These tools allow users to create audio content from text descriptions, repair damaged audio files, and convert images to audio. Unlike speech synthesis tools which focus on human speech (covered in [Speech Processing Tools](#3.1)), these tools generate a wide variety of natural and artificial sounds.

## Overview of Audio Generation Tools

AudioGPT provides three main audio generation tools:

1. **Text-to-Audio (T2A)**: Converts text descriptions into audio clips
2. **Audio Inpainting**: Fills in missing or damaged parts of audio files
3. **Image-to-Audio (I2A)**: Generates audio based on image content

These tools are implemented as Python classes that wrap foundation models and expose them through a common interface used by the AudioGPT system.

```mermaid
flowchart TD
    User["User Request"] --> Agent["Langchain Agent"]
    Agent --> ToolSelection["Tool Selection"]
    
    subgraph "Audio Generation Tools"
        ToolSelection --> T2A["Text-to-Audio (T2A)"]
        ToolSelection --> Inpaint["Audio Inpainting"]
        ToolSelection --> I2A["Image-to-Audio (I2A)"]
        
        T2A --> MakeAnAudio["Make-An-Audio Model"]
        Inpaint --> MakeAnAudio
        I2A --> MakeAnAudio
        
        MakeAnAudio --> Vocoder["BigVGAN Vocoder"]
    end
    
    Vocoder --> AudioOutput["Audio Output Files"]
    AudioOutput --> Agent
```

Sources: [audio-chatgpt.py:140-213](), [audio-chatgpt.py:214-273](), [audio-chatgpt.py:418-558]()

## Common Components

### Mel-Spectrogram Representation

All audio generation tools use mel-spectrograms as an intermediate representation before generating actual audio waveforms.

```mermaid
flowchart LR
    subgraph "Audio Generation Process"
        direction LR
        Input["Input (Text/Image)"] --> Model["Foundation Model"]
        Model --> MelSpec["Mel-Spectrogram"]
        MelSpec --> Vocoder["BigVGAN Vocoder"]
        Vocoder --> AudioWaveform["Audio Waveform"]
    end
```

Sources: [audio-chatgpt.py:156-182](), [audio-chatgpt.py:232-261](), [audio-chatgpt.py:435-472]()

### BigVGAN Vocoder

The BigVGAN vocoder is a critical component shared by all audio generation tools. It converts mel-spectrograms into high-quality audio waveforms.

```mermaid
flowchart TD
    subgraph "BigVGAN Vocoder Architecture"
        MelSpec["Mel-Spectrogram"] --> ConvPre["Pre Conv Layer"]
        ConvPre --> UpsampleBlocks["Upsampling Blocks"]
        UpsampleBlocks --> AMPBlocks["AMP Residual Blocks"]
        AMPBlocks --> ActivationPost["Snake Activation"]
        ActivationPost --> ConvPost["Post Conv Layer"]
        ConvPost --> Tanh["Tanh Activation"]
        Tanh --> Waveform["Audio Waveform"]
    end
```

The BigVGAN vocoder features several innovative components:

1. **Snake Activation**: A periodic non-linear activation function that improves audio quality
2. **Anti-Aliased Multi-Periodicity (AMP) blocks**: Special residual blocks that handle different frequency patterns
3. **Alias-Free Processing**: Techniques to reduce artifacts in the generated audio

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:133-214](), [audio-chatgpt.py:145-146](), [audio-chatgpt.py:423-424](), [audio-chatgpt.py:219-220]()

## Text-to-Audio (T2A)

The Text-to-Audio tool converts text descriptions into corresponding audio clips. It uses the Make-An-Audio foundation model to generate mel-spectrograms, which are then converted to audio using the BigVGAN vocoder.

### Implementation

The T2A class is implemented in `audio-chatgpt.py` and follows this workflow:

```mermaid
flowchart TD
    subgraph "T2A Workflow"
        TextInput["Text Input"] --> MakeAnAudio["Make-An-Audio Model"]
        MakeAnAudio --> MelSpecs["Multiple Mel-Spectrograms"]
        MelSpecs --> CLAP["CLAP Model for Quality Assessment"]
        CLAP --> BestSpec["Best Mel-Spectrogram"]
        BestSpec --> BigVGAN["BigVGAN Vocoder"]
        BigVGAN --> AudioWaveform["Audio Waveform"]
        AudioWaveform --> SaveAudio["Save Audio File"]
    end
```

Key components:

1. **Text input processing**: Takes a text description as input
2. **Make-An-Audio model**: Generates multiple candidate mel-spectrograms (usually 3)
3. **CLAP (Contrastive Language-Audio Pretraining) model**: Assesses the quality of generated spectrograms and selects the best match for the text
4. **BigVGAN vocoder**: Converts the selected mel-spectrogram to an audio waveform
5. **File output**: Saves the audio to a file with a unique identifier

Sources: [audio-chatgpt.py:140-213](), [audio-chatgpt.py:182-199]()

### Example Usage

The T2A tool can be used to generate a wide variety of sounds, from natural environments to musical instruments or abstract sound effects.

Example input: "Generate an audio of birds chirping in a forest"

Sources: [assets/README.md:33-39]()

## Audio Inpainting

Audio inpainting allows users to repair or modify audio by filling in missing or selected parts with generated content. This tool uses a specialized version of the Make-An-Audio model designed for conditional generation.

### Implementation

The Inpaint class is implemented with these key components:

```mermaid
flowchart TD
    subgraph "Audio Inpainting Workflow"
        AudioInput["Original Audio"] --> MelGen["Mel-Spectrogram Generation"]
        MelVisualization["Mel Visualization"] --> UserMask["User Draws Mask"]
        MelGen --> MaskApplication["Apply Mask to Mel-Spectrogram"]
        UserMask --> MaskApplication
        MaskApplication --> InpaintModel["Make-An-Audio Inpainting Model"]
        InpaintModel --> CompletedMel["Completed Mel-Spectrogram"]
        CompletedMel --> BigVGAN["BigVGAN Vocoder"]
        BigVGAN --> AudioOutput["Repaired Audio"]
    end
```

Key steps:

1. **Original audio processing**: Convert the input audio to a mel-spectrogram
2. **Mel visualization**: Generate a visual representation of the mel-spectrogram for user interaction
3. **Mask creation**: The user identifies regions to inpaint by drawing a mask
4. **Inpainting model**: Process the masked mel-spectrogram to fill in the masked regions
5. **Vocoding**: Convert the completed mel-spectrogram back to audio

Sources: [audio-chatgpt.py:418-558](), [audio-chatgpt.py:532-558]()

### Example Usage

Audio inpainting is useful for removing unwanted sounds, repairing damaged recordings, or creatively modifying existing audio.

Example workflow:
1. User uploads an audio file with unwanted sections
2. System displays the mel-spectrogram visualization
3. User identifies regions to be inpainted
4. System generates replacement audio content for those regions

Sources: [assets/README.md:40-52]()

## Image-to-Audio (I2A)

The Image-to-Audio tool generates audio content based on visual images. It uses a version of the Make-An-Audio model that's been trained to associate visual features with corresponding sounds.

### Implementation

```mermaid
flowchart TD
    subgraph "I2A Workflow"
        ImageInput["Image Input"] --> ImageEncoder["Image Encoder"]
        ImageEncoder --> EmbeddingSpace["Image Embedding"]
        EmbeddingSpace --> AudioGenerator["Audio Generator"]
        AudioGenerator --> MelSpec["Mel-Spectrogram"]
        MelSpec --> BigVGAN["BigVGAN Vocoder"]
        BigVGAN --> AudioOutput["Audio Output"]
    end
```

Key components:

1. **Image input processing**: Takes an image file as input
2. **Image encoding**: Extracts visual features and creates embeddings
3. **Audio generation**: Maps image embeddings to audio features in mel-spectrogram format
4. **Vocoding**: Converts the mel-spectrogram to an audio waveform

Sources: [audio-chatgpt.py:214-273](), [audio-chatgpt.py:232-261]()

### Example Usage

I2A can generate sound effects that match a visual scene, create audio for silent videos, or produce ambient sounds based on images.

Example input: A user uploads an image of a beach scene, and the system generates the corresponding ocean and beach ambient sounds.

Sources: [assets/README.md:53-59]()

## Foundation Models and Training

The audio generation tools in AudioGPT are built on foundation models that have been trained on large datasets of audio-text and audio-visual pairs.

### Make-An-Audio

Make-An-Audio is the primary foundation model behind the audio generation tools. It uses a diffusion-based approach to generate mel-spectrograms from text or image inputs.

```mermaid
flowchart TD
    subgraph "Make-An-Audio Architecture"
        Input["Input (Text/Image)"] --> ConditioningEncoder["Conditioning Encoder"]
        ConditioningEncoder --> Conditioning["Conditioning Vector"]
        Noise["Random Noise"] --> DiffusionModel["Diffusion Model"]
        Conditioning --> DiffusionModel
        DiffusionModel --> RefinedNoise["Refined Noise"]
        RefinedNoise --> Decoder["Decoder"]
        Decoder --> MelSpec["Mel-Spectrogram"]
    end
```

Different versions of Make-An-Audio are used for different tools:
- Text-to-Audio uses `ta40multi_epoch=000085.ckpt`
- Image-to-Audio uses `ta54_epoch=000216.ckpt`
- Audio Inpainting uses `inpaint7_epoch00047.ckpt`

Sources: [audio-chatgpt.py:144](), [audio-chatgpt.py:218](), [audio-chatgpt.py:422](), [download.sh:10-14]()

## Integration with AudioGPT

The audio generation tools are integrated into the AudioGPT system through the Langchain agent. This allows them to be invoked based on natural language requests and combined with other tools in multi-step processes.

```mermaid
flowchart LR
    subgraph "Tool Integration"
        UserInput["User Input"] --> LangchainAgent["Langchain Agent"]
        LangchainAgent --> ToolSelector["Tool Selector"]
        ToolSelector --> AudioGenTools["Audio Generation Tools"]
        AudioGenTools --> OutputFiles["Output Files"]
        OutputFiles --> LangchainAgent
        LangchainAgent --> Response["Response to User"]
    end
```

Each tool follows a similar pattern:
1. An `__init__` method that loads the necessary models
2. An `inference` method that processes inputs and returns file paths to generated audio

Sources: [audio-chatgpt.py:37-73](), [audio-chatgpt.py:140-213](), [audio-chatgpt.py:418-558](), [audio-chatgpt.py:214-273]()

## Technical Reference

### Key Classes and Methods

| Class | Purpose | Key Methods | File Location |
|-------|---------|-------------|--------------|
| `T2A` | Text-to-Audio conversion | `__init__`, `txt2audio`, `select_best_audio`, `inference` | [audio-chatgpt.py:140-213]() |
| `I2A` | Image-to-Audio conversion | `__init__`, `img2audio`, `inference` | [audio-chatgpt.py:214-273]() |
| `Inpaint` | Audio inpainting | `__init__`, `make_batch_sd`, `gen_mel`, `inpaint`, `inference` | [audio-chatgpt.py:418-558]() |
| `VocoderBigVGAN` | Audio synthesis from spectrograms | `__init__`, `vocode` | [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:393-415]() |

### Model Checkpoint Locations

The foundation models used by the audio generation tools are automatically downloaded during setup:

```bash
# Text-to-Audio models
wget -P text_to_audio/Make_An_Audio/useful_ckpts/ -i https://huggingface.co/spaces/DiffusionSpeech/Make_An_Audio/resolve/main/useful_ckpts/ta40multi_epoch=000085.ckpt
wget -P text_to_audio/Make_An_Audio/useful_ckpts/CLAP/ -i https://huggingface.co/spaces/DiffusionSpeech/Make_An_Audio/resolve/main/useful_ckpts/CLAP/CLAP_weights_2022.pth
wget -P text_to_audio/Make_An_Audio/useful_ckpts/ -i https://huggingface.co/spaces/DiffusionSpeech/Make_An_Audio_img/resolve/main/useful_ckpts/ta54_epoch=000216.ckpt
wget -P text_to_audio/Make_An_Audio/useful_ckpts/ -i https://huggingface.co/spaces/DiffusionSpeech/Make_An_Audio_inpaint/resolve/main/useful_ckpts/inpaint7_epoch00047.ckpt
```

Sources: [download.sh:10-14]()

### Output Format

All audio generation tools produce:
1. WAV audio files (16kHz sample rate)
2. Unique filenames in the format `audio/{UUID}.wav`

Sources: [audio-chatgpt.py:209-212](), [audio-chatgpt.py:270-272](), [audio-chatgpt.py:556-557]()

---

# Page: Audio Analysis Tools

# Audio Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [assets/README.md](assets/README.md)
- [assets/detection.png](assets/detection.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/tsd.png](assets/tsd.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [audio_detection/__init__.py](audio_detection/__init__.py)
- [audio_detection/audio_infer/__init__.py](audio_detection/audio_infer/__init__.py)
- [audio_detection/audio_infer/metadata/black_list/groundtruth_weak_label_evaluation_set.csv](audio_detection/audio_infer/metadata/black_list/groundtruth_weak_label_evaluation_set.csv)
- [audio_detection/audio_infer/metadata/black_list/groundtruth_weak_label_testing_set.csv](audio_detection/audio_infer/metadata/black_list/groundtruth_weak_label_testing_set.csv)
- [audio_detection/audio_infer/metadata/class_labels_indices.csv](audio_detection/audio_infer/metadata/class_labels_indices.csv)
- [audio_detection/audio_infer/pytorch/evaluate.py](audio_detection/audio_infer/pytorch/evaluate.py)
- [audio_detection/audio_infer/pytorch/finetune_template.py](audio_detection/audio_infer/pytorch/finetune_template.py)
- [audio_detection/audio_infer/pytorch/inference.py](audio_detection/audio_infer/pytorch/inference.py)
- [audio_detection/audio_infer/pytorch/losses.py](audio_detection/audio_infer/pytorch/losses.py)
- [audio_detection/audio_infer/pytorch/main.py](audio_detection/audio_infer/pytorch/main.py)
- [audio_to_text/__init__.py](audio_to_text/__init__.py)
- [audio_to_text/captioning/__init__.py](audio_to_text/captioning/__init__.py)
- [audio_to_text/captioning/utils/__init__.py](audio_to_text/captioning/utils/__init__.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This page documents the audio analysis capabilities within AudioGPT, providing a detailed overview of tools designed to process, analyze, and extract information from audio files. These tools serve as critical components that enable understanding of audio content, detecting specific sounds, and transforming audio into text descriptions.

For information about speech recognition and transcription, see [Speech Processing Tools](#3.1).

## Overview of Audio Analysis Tools

AudioGPT incorporates four main audio analysis tools:

1. **Audio-to-Text (A2T)** - Generates textual descriptions of audio content
2. **Sound Detection** - Identifies and visualizes various sounds present in audio files
3. **Target Sound Detection** - Detects specific sounds based on textual descriptions
4. **Sound Extraction** - Isolates and extracts specific sounds from audio files based on descriptions

These tools enable users to analyze audio content through a conversational interface, providing insights about audio files and extracting valuable information.

```mermaid
graph TD
    subgraph "AudioGPT System"
        User["User"] --> |"Audio Files"| GradioUI["Gradio UI"]
        GradioUI --> LangchainAgent["Langchain Agent"]
        LangchainAgent --> ToolSelector["Tool Selection"]
    end

    subgraph "Audio Analysis Tools"
        ToolSelector --> A2T["Audio-to-Text (A2T)"]
        ToolSelector --> SoundDetect["Sound Detection"]
        ToolSelector --> TargetSoundDetect["Target Sound Detection"]
        ToolSelector --> SoundExtract["Sound Extraction"]
    end
    
    subgraph "Foundation Models"
        A2T --> AudioCapModel["AudioCapModel"]
        SoundDetect --> PVTModel["PVT Model"]
        TargetSoundDetect --> |"Text Understanding"| CLIPModel["CLIP Model"]
        TargetSoundDetect --> |"Sound Detection"| TSDModel["TSD Model"]
        SoundExtract --> LASSModel["LASSNet"]
    end
    
    SoundDetect --> |"Generate"| SpecImage["Spectrogram Visualization"]
    TargetSoundDetect --> |"Generate"| TargetImage["Target Detection Visualization"]
    SoundExtract --> |"Generate"| ExtractedAudio["Extracted Audio File"]
    A2T --> |"Generate"| TextDescription["Text Description"]
```

Sources: [audio-chatgpt.py:578-711](), [README.md:40-47]()

## Audio Analysis Data Flow

The following diagram illustrates the typical data flow when using audio analysis tools in AudioGPT:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant Agent as "Langchain Agent"
    participant Tool as "Audio Analysis Tool"
    participant Model as "Pre-trained Model"
    
    User->>GradioUI: Upload Audio & Make Request
    GradioUI->>Agent: Forward Request with Audio Path
    Agent->>Tool: Select & Invoke Appropriate Tool
    Tool->>Model: Load Audio & Run Inference
    Model->>Tool: Return Analysis Results
    
    alt Audio-to-Text
        Tool->>Agent: Return Text Description
    else Sound Detection/Target Sound Detection
        Tool->>Agent: Return Visualization Image Path
    else Sound Extraction
        Tool->>Agent: Return Extracted Audio File Path
    end
    
    Agent->>GradioUI: Format Response with Results
    GradioUI->>User: Display Results (Text/Image/Audio)
```

Sources: [audio-chatgpt.py:36-73]()

## Audio-to-Text (A2T)

The Audio-to-Text tool generates natural language descriptions of audio content, effectively "captioning" the audio. It uses a neural network model to analyze audio features and produce descriptive text.

### Implementation

The A2T tool is implemented in the `A2T` class, which loads a pre-trained `AudioCapModel` and provides an `inference` method to process audio files.

```python
def inference(self, audio_path):
    audio = whisper.load_audio(audio_path)
    caption_text = self.model(audio)
    return caption_text[0]
```

The model is loaded from the path `audio_to_text/audiocaps_cntrstv_cnn14rnn_trm`, suggesting it's trained on the AudioCaps dataset and uses contrastive learning approaches.

Sources: [audio-chatgpt.py:578-587](), [download.sh:27-30]()

## Sound Detection

The Sound Detection tool identifies various sound events present in an audio file. It uses a Pyramid Vision Transformer (PVT) model to analyze audio spectrograms and detect a wide range of sound categories.

### Implementation

The Sound Detection tool is implemented in the `SoundDetection` class. The model processes audio into spectrograms and outputs probabilities for various sound classes over time.

```mermaid
graph LR
    Audio["Audio File"] --> |"librosa.load"| Waveform["Audio Waveform"]
    Waveform --> |"Process"| Spectrogram["STFT Spectrogram"]
    Spectrogram --> |"Input to"| PVTModel["PVT Model"]
    PVTModel --> |"Output"| FramewiseOutput["Framewise Output (time × classes)"]
    FramewiseOutput --> |"Sort & Select"| TopK["Top K Sound Classes"]
    TopK --> |"Visualize"| ResultImage["Visualization Image"]
```

The tool generates a visualization showing the detected sounds over time, with a spectrogram display and corresponding sound event detections.

Sources: [audio-chatgpt.py:612-673](), [audio_detection/audio_infer/pytorch/models.py](), [download.sh:31-37]()

## Target Sound Detection

The Target Sound Detection tool goes beyond general sound detection by focusing on specific target sounds described by the user. It combines language understanding with audio analysis to detect sounds that match textual descriptions.

### Implementation

The Target Sound Detection tool is implemented in the `TargetSoundDetection` class. It uses CLIP (Contrastive Language-Image Pre-training) to understand textual descriptions and a specialized sound detection model.

```mermaid
graph TD
    AudioFile["Audio File"] --> Preprocessing["Audio Preprocessing"]
    TextDescription["Text Description"] --> |"Encode with CLIP"| TextEmbeddings["Text Embeddings"]
    
    Preprocessing --> |"Extract Features"| MelSpectrogram["Mel Spectrogram"]
    MelSpectrogram --> TSDModel["TSD Model"]
    TextEmbeddings --> TSDModel
    
    TSDModel --> |"Target Sound Detection"| Detection["Detection Results"]
    Detection --> Visualization["Create Visualization"]
    Visualization --> ResultImage["Result Image"]
```

The tool visualizes where in the audio file the described sound occurs, using the text description to guide the detection process.

Sources: [audio-chatgpt.py:775-796](), [download.sh:38-41]()

## Sound Extraction

The Sound Extraction tool isolates specific sounds from an audio file based on textual descriptions. This tool enables users to extract relevant audio segments that match a specified description.

### Implementation

The Sound Extraction tool is implemented in the `SoundExtraction` class. It uses a Language-Audio Scene Separation Network (LASSNet) to generate masks that isolate the described sounds.

```mermaid
graph TD
    AudioFile["Audio File"] --> |"Load"| Waveform["Audio Waveform"]
    TextDescription["Text Description"] --> |"Format Query"| TextQuery["'[CLS] ' + text"]
    
    Waveform --> |"STFT Transform"| MixedMag["Mixed Magnitude"]
    MixedMag --> LASSModel["LASSNet Model"]
    TextQuery --> LASSModel
    
    LASSModel --> |"Generate"| EstMask["Estimation Mask"]
    EstMask --> |"Apply to"| MaskedMag["Masked Magnitude"]
    MixedMag --> |"Original Phase"| MixedPhase["Mixed Phase"]
    
    MaskedMag --> |"Inverse STFT"| ExtractedWaveform["Extracted Waveform"]
    MixedPhase --> ExtractedWaveform
    
    ExtractedWaveform --> |"Save"| OutputFile["Output Audio File"]
```

The tool performs the following steps:
1. Loads the audio file and converts it to a waveform
2. Applies Short-Time Fourier Transform (STFT) to get magnitude and phase
3. Uses LASSNet to generate a mask based on the text description
4. Applies the mask to isolate the described sound
5. Performs inverse STFT to convert back to audio
6. Saves the extracted audio to a new file

Sources: [audio-chatgpt.py:675-711](), [download.sh:42-43]()

## Usage Examples

### Audio-to-Text (A2T)

To get a text description of an audio file:

1. Upload an audio file
2. Ask: "Please tell me the text description of this audio."

Example response: "A group of sheep are baaing."

### Sound Detection

To detect sounds in an audio file:

1. Upload an audio file
2. Ask: "What events does this audio include?"

The response will include a visualization image showing the detected sounds over time, with a spectrogram display on top and sound event detections below.

### Target Sound Detection

To detect a specific sound:

1. Upload an audio file
2. Ask: "Please help me detect the target sound in the audio based on description: 'I want to detect Applause event'"

The response will include a visualization showing where in the audio the target sound (applause) occurs.

### Sound Extraction

To extract specific sounds:

1. Upload an audio file
2. Ask: "Please help me extract the sound events from the audio based on the description: 'a person shouts nearby and then emergency vehicle sirens sounds'"

The response will include an extracted audio file containing only the described sounds.

Sources: [assets/README.md:61-97]()

## Technical Implementation Details

### Model Loading and Initialization

All audio analysis tools follow a similar pattern for initialization:

1. Each tool is implemented as a Python class with `__init__` and `inference` methods
2. The `__init__` method initializes the model with a specified device (CPU or GPU)
3. Pre-trained model weights are loaded from checkpoint files
4. The `inference` method processes input audio and returns results

For example, the Sound Detection initialization:

```python
def __init__(self, device):
    self.device = device
    self.sample_rate = 32000
    self.window_size = 1024
    self.hop_size = 320
    self.mel_bins = 64
    self.fmin = 50
    self.fmax = 14000
    self.model_type = 'PVT'
    self.checkpoint_path = 'audio_detection/audio_infer/useful_ckpts/audio_detection.pth'
    self.classes_num = detection_config.classes_num
    self.labels = detection_config.labels
    self.frames_per_second = self.sample_rate // self.hop_size
    self.model = PVT(sample_rate=self.sample_rate, window_size=self.window_size, 
        hop_size=self.hop_size, mel_bins=self.mel_bins, fmin=self.fmin, fmax=self.fmax, 
        classes_num=self.classes_num)
    checkpoint = torch.load(self.checkpoint_path, map_location=self.device)
    self.model.load_state_dict(checkpoint['model'])
    self.model.to(device)
```

### Audio Processing Pipeline

Most audio analysis tools follow a common processing pipeline:

1. **Audio Loading**: Audio files are loaded using libraries like librosa or custom loaders
2. **Audio Preprocessing**: Conversion to appropriate format (sample rate, channels)
3. **Feature Extraction**: Conversion to features like spectrograms or mel-spectrograms
4. **Model Inference**: Running the preprocessed audio through neural network models
5. **Post-processing**: Converting model outputs into usable results (text, visualizations, extracted audio)

For Sound Detection, the inference pipeline is:

```python
def inference(self, audio_path):
    # Load and preprocess audio
    (waveform, _) = librosa.core.load(audio_path, sr=self.sample_rate, mono=True)
    waveform = waveform[None, :]    # (1, audio_length)
    waveform = torch.from_numpy(waveform)
    waveform = waveform.to(self.device)
    
    # Run model inference
    with torch.no_grad():
        self.model.eval()
        batch_output_dict = self.model(waveform, None)
    
    # Post-process results
    framewise_output = batch_output_dict['framewise_output'].data.cpu().numpy()[0]
    # Create visualization
    # ...
    
    return image_filename
```

Sources: [audio-chatgpt.py:612-673](), [audio-chatgpt.py:775-796](), [audio-chatgpt.py:675-711]()

## Model Architectures

### AudioCapModel (A2T)

The AudioCapModel used for Audio-to-Text is based on a contrastive learning approach, likely using CNN features for audio processing combined with a transformer-based language model for text generation.

### Pyramid Vision Transformer (Sound Detection)

The PVT model used for Sound Detection is a transformer-based architecture adapted for processing spectrograms. It treats audio spectrograms similarly to images, applying self-attention mechanisms to detect patterns associated with different sound events.

### TSDNet with CLIP (Target Sound Detection)

The Target Sound Detection system combines:
- CLIP: A model trained to understand both images and text
- TSDNet: A specialized model for detecting sounds in audio based on text descriptions

### LASSNet (Sound Extraction)

LASSNet is a Language-Audio Scene Separation Network that generates masks to separate specific sounds from audio mixtures based on textual descriptions. It likely uses:
- Audio encoder to process spectrograms
- Text encoder to understand descriptions
- Mask prediction network to generate separation masks

Sources: [audio-chatgpt.py:578-796](), [download.sh:27-43]()

---

# Page: Singing Voice Synthesis

# Singing Voice Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/egs/egs_bases/svs/base.yaml](NeuralSeq/egs/egs_bases/svs/base.yaml)
- [NeuralSeq/egs/egs_bases/svs/lj_ds_beta6.yaml](NeuralSeq/egs/egs_bases/svs/lj_ds_beta6.yaml)
- [NeuralSeq/egs/egs_bases/svs/midi/cascade/opencs/aux_rel.yaml](NeuralSeq/egs/egs_bases/svs/midi/cascade/opencs/aux_rel.yaml)
- [NeuralSeq/egs/egs_bases/svs/midi/cascade/opencs/ds60_rel.yaml](NeuralSeq/egs/egs_bases/svs/midi/cascade/opencs/ds60_rel.yaml)
- [NeuralSeq/egs/egs_bases/svs/midi/e2e/opencpop/ds1000-10dil.yaml](NeuralSeq/egs/egs_bases/svs/midi/e2e/opencpop/ds1000-10dil.yaml)
- [NeuralSeq/egs/egs_bases/svs/midi/e2e/opencpop/ds1000.yaml](NeuralSeq/egs/egs_bases/svs/midi/e2e/opencpop/ds1000.yaml)
- [NeuralSeq/egs/egs_bases/svs/midi/e2e/opencpop/ds100_adj_rel.yaml](NeuralSeq/egs/egs_bases/svs/midi/e2e/opencpop/ds100_adj_rel.yaml)
- [NeuralSeq/egs/egs_bases/svs/midi/e2e/popcs/ds100_adj_rel.yaml](NeuralSeq/egs/egs_bases/svs/midi/e2e/popcs/ds100_adj_rel.yaml)
- [NeuralSeq/egs/egs_bases/svs/midi/pe.yaml](NeuralSeq/egs/egs_bases/svs/midi/pe.yaml)
- [NeuralSeq/egs/egs_bases/svs/popcs_ds_beta6.yaml](NeuralSeq/egs/egs_bases/svs/popcs_ds_beta6.yaml)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



Singing Voice Synthesis (SVS) is a component of AudioGPT that converts text lyrics, musical notes, and note durations into realistic singing voice performances. This page details the implementation of SVS in AudioGPT, focusing on the two foundation models used: DiffSinger and VISinger.

## System Overview

Singing Voice Synthesis sits within the Audio Generation tools category of AudioGPT, providing the ability to generate singing voices from textual inputs and musical notation.

```mermaid
graph TD
    User["User"] --> |"Text query"| AudioGPT["audio-chatgpt.py"]
    AudioGPT --> |"Tool selection"| LangchainAgent["Langchain Agent"]
    
    subgraph "Audio Generation Tools"
        LangchainAgent --> T2A["Text-to-Audio"]
        LangchainAgent --> T2S["Text-to-Singing"]
        LangchainAgent --> Inpaint["Audio Inpainting"]
    end
    
    T2S --> DiffSinger["DiffSinger (T2S class)"]
    T2S --> VISinger["VISinger (t2s_VISinger class)"]
    
    DiffSinger --> |"Generate mel-spectrogram"| HifiGAN["HifiGAN Vocoder"]
    VISinger --> |"Generate mel-spectrogram"| ESPnetVocoder["ESPnet Vocoder"]
    
    HifiGAN --> AudioFile1["Audio File (.wav)"]
    ESPnetVocoder --> AudioFile2["Audio File (.wav)"]
    
    AudioFile1 --> LangchainAgent
    AudioFile2 --> LangchainAgent
    LangchainAgent --> |"Response with audio file path"| AudioGPT
    AudioGPT --> |"Response"| User
```

Sources: [audio-chatgpt.py:37-73](), [README.md:33-37]()

## Foundation Models

AudioGPT incorporates two primary singing voice synthesis models:

### DiffSinger

DiffSinger is a diffusion-based singing voice synthesis model that leverages probabilistic diffusion to generate high-quality singing voices. It is implemented through the `T2S` class in AudioGPT.

```mermaid
graph TD
    subgraph "DiffSinger Architecture"
        Input["Input (text, notes, durations)"] --> Parsing["Input Parsing"]
        Parsing --> PhoneEncoder["Phone Encoder"]
        Parsing --> MIDIProc["MIDI Processing"]
        PhoneEncoder --> GaussianDiffusion["GaussianDiffusion Model"]
        MIDIProc --> GaussianDiffusion
        GaussianDiffusion --> MelSpec["Mel-Spectrogram"]
        MelSpec --> PitchExtractor["Pitch Extractor (optional)"]
        MelSpec --> Vocoder["HifiGAN Vocoder"]
        PitchExtractor --> |"f0 prediction"| Vocoder
        Vocoder --> Audio["Audio Waveform"]
    end
```

Sources: [audio-chatgpt.py:298-339](), [NeuralSeq/inference/svs/ds_e2e.py:13-47](), [NeuralSeq/egs/egs_bases/svs/midi/e2e/opencpop/ds1000.yaml]()

### VISinger

VISinger employs a different approach based on ESPNet's singing voice synthesis framework. It is implemented through the `t2s_VISinger` class in AudioGPT.

```mermaid
graph TD
    subgraph "VISinger Architecture"
        Input["Input (text, notes, durations)"] --> Parsing["Input Parsing"]
        Parsing --> ESPnetModel["ESPnet SingingGenerate Model"]
        ESPnetModel --> MelSpec["Mel-Spectrogram"]
        MelSpec --> Vocoder["ESPnet Vocoder"]
        Vocoder --> Audio["Audio Waveform"]
    end
```

Sources: [audio-chatgpt.py:341-381]()

## Implementation Details

### T2S Class (DiffSinger)

The `T2S` class initializes and manages the DiffSinger model for singing voice synthesis:

```mermaid
classDiagram
    class T2S {
        +device: str
        +exp_name: str = 'checkpoints/0831_opencpop_ds1000'
        +config: str = '...ds1000.yaml'
        +hp: hparams
        +pipe: DiffSingerE2EInfer
        +default_inp: dict
        +__init__(device)
        +set_model_hparams()
        +inference(inputs) str
    }
    class DiffSingerE2EInfer {
        +build_model()
        +forward_model(inp)
    }
    T2S --> DiffSingerE2EInfer: uses
```

Key features:
- Initializes a `DiffSingerE2EInfer` instance with specified configuration
- Processes comma-separated input of text, notes, and note durations
- Falls back to default input if parsing errors occur
- Returns the path to the generated audio file

Sources: [audio-chatgpt.py:298-339](), [NeuralSeq/inference/svs/ds_e2e.py:13-47]()

### t2s_VISinger Class

The `t2s_VISinger` class implements singing synthesis using the ESPNet framework:

```mermaid
classDiagram
    class t2s_VISinger {
        +model: SingingGenerate
        +default_inp: dict
        +__init__(device)
        +inference(inputs) str
    }
    t2s_VISinger --> SingingGenerate: uses
```

Key features:
- Uses the ESPNet `SingingGenerate` class with a pretrained model
- Similar input format to DiffSinger (text, notes, durations)
- Includes error handling with fallback to default input
- Returns the path to the generated audio file

Sources: [audio-chatgpt.py:341-381]()

## Input Format and Processing

Both models accept input in the following format:
```
text,notes,notes_duration
```

Where:
- `text`: The lyrics to be sung (e.g., "你 说 你 不 SP 懂 为 何 在 这 时 牵 手 AP")
- `notes`: Musical notes in standard notation (e.g., "D#4/Eb4 | D#4/Eb4 | D4 | rest")
- `notes_duration`: Duration of each note in seconds (e.g., "0.113740 | 0.329060 | 0.287950")

### DiffSinger Processing Flow

```mermaid
flowchart TD
    Input["Input string"] --> |"Split by commas"| Parsing["Parse text,notes,durations"]
    Parsing --> |"Success"| Model["DiffSingerE2EInfer"]
    Parsing --> |"Failure"| Default["Use default input"]
    Default --> Model
    Model --> |"Forward pass"| MelSpec["Generate mel-spectrogram"]
    MelSpec --> Vocoder["Apply HifiGAN vocoder"]
    Vocoder --> WAV["Generate WAV file"]
    WAV --> |"Return path"| Output["Output: audio file path"]
```

Sources: [audio-chatgpt.py:298-339](), [NeuralSeq/inference/svs/ds_e2e.py:32-47]()

### VISinger Processing Flow

```mermaid
flowchart TD
    Input["Input string"] --> |"Split by commas"| Parsing["Parse text,notes,durations"]
    Parsing --> |"Success"| Model["ESPnet SingingGenerate"]
    Parsing --> |"Failure"| Default["Use default input"]
    Default --> Model
    Model --> |"Forward pass"| WAV["Generate WAV file"]
    WAV --> |"Return path"| Output["Output: audio file path"]
```

Sources: [audio-chatgpt.py:341-381]()

## Configuration and Model Training

DiffSinger uses a configuration-driven approach with several key parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `timesteps` | 1000 | Total number of diffusion steps |
| `K_step` | 1000 | Number of steps at inference time |
| `max_beta` | 0.02 | Maximum noise level |
| `use_midi` | true | Indicates model uses MIDI input |
| `use_gt_dur` | false | Model predicts durations rather than using ground truth |
| `pe_enable` | true | Enables pitch extraction |
| `pe_ckpt` | 'checkpoints/0102_xiaoma_pe' | Checkpoint for pitch extractor |
| `vocoder_ckpt` | 'checkpoints/0109_hifigan_bigpopcs_hop128' | Checkpoint for HifiGAN vocoder |

Sources: [NeuralSeq/egs/egs_bases/svs/midi/e2e/opencpop/ds1000.yaml](), [NeuralSeq/egs/egs_bases/svs/popcs_ds_beta6.yaml]()

## Integration with AudioGPT

The SVS functionality is integrated into AudioGPT through the Langchain agent framework:

1. AudioGPT initializes the T2S and t2s_VISinger classes on startup
2. The Langchain agent selects the appropriate tool based on user queries
3. When Text-to-Singing is selected, the agent passes the input to the appropriate model
4. The model generates an audio file and returns the file path
5. The agent includes the file path in its response to the user

Sources: [audio-chatgpt.py:37-73](), [audio-chatgpt.py:298-339](), [audio-chatgpt.py:341-381]()

## Model Resources

The model checkpoints and dependencies are downloaded during setup via the download script:

```bash
# DiffSinger checkpoints
wget -P checkpoints/0831_opencpop_ds1000/ -i https://huggingface.co/spaces/Silentlin/DiffSinger/resolve/main/checkpoints/0831_opencpop_ds1000/config.yaml https://huggingface.co/spaces/Silentlin/DiffSinger/resolve/main/checkpoints/0831_opencpop_ds1000/model_ckpt_steps_320000.ckpt

# HifiGAN vocoder checkpoint
wget -P checkpoints/0109_hifigan_bigpopcs_hop128/ -i https://huggingface.co/spaces/Silentlin/DiffSinger/blob/main/checkpoints/0109_hifigan_bigpopcs_hop128/config.yaml https://huggingface.co/spaces/Silentlin/DiffSinger/resolve/main/checkpoints/0109_hifigan_bigpopcs_hop128/model_ckpt_steps_1512000.ckpt

# Pitch extractor checkpoint
wget -P checkpoints/0102_xiaoma_pe/ -i https://huggingface.co/spaces/Silentlin/DiffSinger/blob/main/checkpoints/0102_xiaoma_pe/config.yaml https://huggingface.co/spaces/Silentlin/DiffSinger/resolve/main/checkpoints/0102_xiaoma_pe/model_ckpt_steps_60000.ckpt
```

Sources: [download.sh:5-8]()

## Usage Example

To generate a singing voice using AudioGPT, a user can provide a prompt like:

```
Generate a singing voice with lyrics "你 说 你 不 SP 懂 为 何 在 这 时 牵 手 AP", notes "D#4/Eb4 | D#4/Eb4 | D#4/Eb4 | D#4/Eb4 | rest | D#4/Eb4 | D4 | D4 | D4 | D#4/Eb4 | F4 | D#4/Eb4 | D4 | rest", and durations "0.113740 | 0.329060 | 0.287950 | 0.133480 | 0.150900 | 0.484730 | 0.242010 | 0.180820 | 0.343570 | 0.152050 | 0.266720 | 0.280310 | 0.633300 | 0.444590"
```

The Langchain agent will:
1. Identify this as a Text-to-Singing task
2. Format the input as `text,notes,notes_duration`
3. Call the T2S tool (DiffSinger by default)
4. Return the generated audio file path in the response

Sources: [audio-chatgpt.py:298-339](), [NeuralSeq/inference/svs/ds_e2e.py:49-56]()

---

# Page: Visual-Audio Conversion Tools

# Visual-Audio Conversion Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [assets/README.md](assets/README.md)
- [assets/asr.png](assets/asr.png)
- [assets/detection.png](assets/detection.png)
- [assets/i2a-1.png](assets/i2a-1.png)
- [assets/i2a-2.png](assets/i2a-2.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/t2a.png](assets/t2a.png)
- [assets/t2i.png](assets/t2i.png)
- [assets/t2s.png](assets/t2s.png)
- [assets/tsd.png](assets/tsd.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This document details the components and functionality of the Visual-Audio Conversion Tools in AudioGPT. These tools enable conversion between different modalities, specifically between visual and audio content. For information about pure audio generation or analysis, see [Audio Generation Tools](#3.2) and [Audio Analysis Tools](#3.3).

## Overview

The Visual-Audio Conversion Tools module bridges the gap between different types of media by supporting these conversion paths:

- Text to Image (T2I): Converting textual descriptions into images
- Image to Text (Image Captioning): Generating textual descriptions of images
- Image to Audio (I2A): Converting images into corresponding audio
- Audio to Video (GeneFace): Creating talking head videos from audio inputs

## Architecture

### Component Structure and Relationships

```mermaid
graph TD
    subgraph "Visual-Audio Conversion Tools"
        T2I["Text-to-Image (T2I)"]
        I2A["Image-to-Audio (I2A)"]
        ImageCaption["Image Captioning"]
        GeneFace["Audio to Talking Head (GeneFace)"]
    end
    
    Text["Text Input"] --> T2I
    T2I --> Image["Image File (.png)"]
    
    Image --> ImageCaption
    ImageCaption --> Caption["Text Caption"]
    
    Image --> I2A
    I2A --> Audio["Audio File (.wav)"]
    
    Audio --> GeneFace
    GeneFace --> Video["Video File (.mp4)"]
```

Sources: [audio-chatgpt.py:104-124](), [audio-chatgpt.py:126-138](), [audio-chatgpt.py:214-273](), [audio-chatgpt.py:589-611]()

### Integration with AudioGPT

```mermaid
graph TD
    User["User"] <--> GradioUI["Gradio UI"]
    GradioUI <--> AudioGPT["AudioGPT System"]
    AudioGPT --> LangchainAgent["Langchain Agent"]
    LangchainAgent --> ToolSelector["Tool Selection"]
    
    ToolSelector --> VisualAudioTools["Visual-Audio Conversion"]
    
    subgraph "Visual-Audio Conversion"
        VisualAudioTools --> T2I["T2I Class"]
        VisualAudioTools --> I2A["I2A Class"]
        VisualAudioTools --> ImageCaption["ImageCaptioning Class"]
        VisualAudioTools --> GeneFace["GeneFace Class"]
    end
```

Sources: [audio-chatgpt.py:13-73]()

## Text-to-Image (T2I)

The T2I component converts text descriptions into images using the Stable Diffusion model.

### Implementation Details

- **Foundation Model**: Stable Diffusion v1-5
- **Text Enhancement**: MagicPrompt-Stable-Diffusion (GPT-2 based)
- **Main Method**: `inference(text)` - Takes a text prompt and returns a path to the generated image

```mermaid
graph TD
    subgraph "T2I Implementation"
        TextInput["Text Input"] --> TextRefine["Text Refinement (GPT-2)"]
        TextRefine --> RefinedText["Refined Text Prompt"]
        RefinedText --> StableDiffusion["Stable Diffusion v1-5"]
        StableDiffusion --> ImageOutput["Image Output (.png)"]
    end
```

The T2I class first refines the input text using a GPT-2 based model to enhance the prompt quality before passing it to Stable Diffusion:

```python
refined_text = self.text_refine_gpt2_pipe(text)[0]["generated_text"]
image = self.pipe(refined_text).images[0]
```

The class saves the generated image to a file with a UUID-based filename and returns the path.

Sources: [audio-chatgpt.py:104-124]()

## Image Captioning

The Image Captioning component generates textual descriptions of images using the BLIP model.

### Implementation Details

- **Foundation Model**: BLIP (Bootstrapping Language-Image Pre-training)
- **Main Method**: `inference(image_path)` - Takes an image path and returns a textual caption

```mermaid
graph TD
    subgraph "Image Captioning Implementation"
        ImageInput["Image Input (.png/.jpg)"] --> BLIPProcessor["BLIP Processor"]
        BLIPProcessor --> ProcessedImage["Processed Image Tensors"]
        ProcessedImage --> BLIPModel["BLIP Model"]
        BLIPModel --> CaptionOutput["Caption Output (Text)"]
    end
```

The ImageCaptioning class uses the BLIP model from Salesforce to analyze images and generate descriptive captions:

```python
inputs = self.processor(Image.open(image_path), return_tensors="pt").to(self.device)
out = self.model.generate(**inputs)
captions = self.processor.decode(out[0], skip_special_tokens=True)
```

Sources: [audio-chatgpt.py:126-138]()

## Image-to-Audio (I2A)

The I2A component converts images into audio using the Make-An-Audio model and BigVGAN vocoder.

### Implementation Details

- **Foundation Model**: Make-An-Audio for image-to-audio conversion
- **Vocoder**: BigVGAN for high-quality audio generation
- **Main Methods**: 
  - `_initialize_model(config, ckpt, device)` - Initializes the Make-An-Audio model
  - `img2audio(image, seed, scale, ddim_steps, W, H)` - Core conversion function
  - `inference(image, seed, scale, ddim_steps, W, H)` - Public interface

```mermaid
graph TD
    subgraph "I2A Implementation"
        ImageInput["Image Input"] --> ImageProcessing["Image Processing"]
        ImageProcessing --> ImageEmbedding["Image Embedding"]
        ImageEmbedding --> DDIMSampler["DDIM Sampler"]
        DDIMSampler --> MelSpec["Mel-Spectrogram"]
        MelSpec --> BigVGAN["BigVGAN Vocoder"]
        BigVGAN --> AudioOutput["Audio Output (.wav)"]
    end
```

The I2A class processes images through these steps:
1. Loads and preprocesses the image
2. Extracts image embeddings
3. Uses the DDIM sampler to generate a mel-spectrogram
4. Converts the mel-spectrogram to audio using the BigVGAN vocoder
5. Saves the audio to a file with a UUID-based filename

Sources: [audio-chatgpt.py:214-273]()

## Audio to Talking Head (GeneFace)

The GeneFace component creates talking head videos from audio inputs.

### Implementation Details

- **Foundation Model**: GeneFace for audio-to-video conversion
- **Main Method**: `inference(audio_path)` - Takes an audio path and returns a video path

```mermaid
graph TD
    subgraph "GeneFace Implementation"
        AudioInput["Audio Input (.wav)"] --> GeneFaceModel["GeneFace Model"]
        GeneFaceModel --> IntermediateFiles["Intermediate Files (.npy)"]
        IntermediateFiles --> VideoGeneration["Video Generation"]
        VideoGeneration --> VideoOutput["Video Output (.mp4)"]
    end
```

The GeneFace class handles audio-to-video conversion by:
1. Processing the input audio file
2. Generating intermediate representation files
3. Rendering a talking head video synchronized with the audio
4. Saving the video to a file in the video directory

Sources: [audio-chatgpt.py:589-611]()

## User Interaction Flow

The following diagram illustrates how users interact with Visual-Audio Conversion Tools:

```mermaid
sequenceDiagram
    participant User
    participant AudioGPT as "AudioGPT System"
    participant T2I as "T2I Class"
    participant ImageCaption as "ImageCaptioning Class"
    participant I2A as "I2A Class"
    participant GeneFace as "GeneFace Class"
    
    User->>AudioGPT: "Generate an image of a cat"
    AudioGPT->>T2I: inference("a cat")
    T2I-->>AudioGPT: image_filename (UUID-based .png)
    AudioGPT-->>User: "Generated image: [image_filename]"
    
    User->>AudioGPT: "Describe this image"
    AudioGPT->>ImageCaption: inference(image_filename)
    ImageCaption-->>AudioGPT: caption (text string)
    AudioGPT-->>User: "The image shows: [caption]"
    
    User->>AudioGPT: "Generate audio for this image"
    AudioGPT->>I2A: inference(image_filename)
    I2A-->>AudioGPT: audio_filename (UUID-based .wav)
    AudioGPT-->>User: "Generated audio: [audio_filename]"
    
    User->>AudioGPT: "Create a talking head from this audio"
    AudioGPT->>GeneFace: inference(audio_filename)
    GeneFace-->>AudioGPT: video_filename (.mp4)
    AudioGPT-->>User: "Generated video: [video_filename]"
```

Sources: [audio-chatgpt.py:104-611]()

## Supported Conversion Paths and File Formats

| Component | Input Format | Output Format | Conversion Path | Implementation Class |
|-----------|--------------|---------------|----------------|---------------------|
| T2I | Text (string) | Image (PNG) | Text → Image | `T2I` |
| Image Captioning | Image (PNG/JPG) | Text (string) | Image → Text | `ImageCaptioning` |
| I2A | Image (PNG/JPG) | Audio (WAV) | Image → Audio | `I2A` |
| GeneFace | Audio (WAV) | Video (MP4) | Audio → Video | `GeneFace` |

Sources: [audio-chatgpt.py:104-611]()

## Foundation Models and Dependencies

| Component | Models and Libraries | Source Files |
|-----------|----------------------|--------------|
| T2I | - Stable Diffusion v1-5<br>- MagicPrompt-Stable-Diffusion<br>- Hugging Face Transformers | [audio-chatgpt.py:104-124]() |
| Image Captioning | - BLIP (Salesforce/blip-image-captioning-base)<br>- Hugging Face Transformers | [audio-chatgpt.py:126-138]() |
| I2A | - Make-An-Audio<br>- BigVGAN Vocoder<br>- OmegaConf<br>- Torch | [audio-chatgpt.py:214-273]() |
| GeneFace | - GeneFace<br>- audio_to_face.GeneFace_binding | [audio-chatgpt.py:589-611]() |

Sources: [audio-chatgpt.py:104-611](), [requirements.txt:1-71](), [download.sh:1-43]()

## Example Usage Prompts

| User Prompt | Tool Used | Example Response |
|-------------|-----------|------------------|
| "Generate an image of a mountain landscape" | T2I | "I've generated an image of a mountain landscape: [image_filename.png]" |
| "Describe this image" | Image Captioning | "The image shows a mountain landscape with snow-capped peaks and a clear blue sky." |
| "Generate audio based on this image" | I2A | "I've generated audio that corresponds to this image: [audio_filename.wav]" |
| "Create a talking head video from this audio" | GeneFace | "I've created a talking head video from the audio: [video_filename.mp4]" |

Sources: [assets/README.md:1-98]()

---

# Page: Foundation Models

# Foundation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document details the foundation models integrated into AudioGPT. These models provide the core AI capabilities that power the various audio processing, generation, and analysis features. For information about how these models connect within the overall system, see [System Architecture](#2).

## Overview of Model Integration

AudioGPT integrates numerous pre-trained AI models, each specialized for specific audio-related tasks. These models are downloaded and managed through a dedicated script and are initialized when their corresponding tool classes are instantiated.

```mermaid
graph TD
    AudioGPT["AudioGPT System"] -->|downloads| ModelCheckpoints["Model Checkpoints"]
    
    subgraph "Foundation Models"
        SpeechModels["Speech Processing Models"]
        AudioGenModels["Audio Generation Models"]
        AudioAnalysisModels["Audio Analysis Models"]
        VisualAudioModels["Visual-Audio Models"]
    end
    
    ModelCheckpoints -->|loaded by| SpeechModels
    ModelCheckpoints -->|loaded by| AudioGenModels
    ModelCheckpoints -->|loaded by| AudioAnalysisModels
    ModelCheckpoints -->|loaded by| VisualAudioModels
    
    SpeechModels -->|includes| TTS["Text-to-Speech"]
    SpeechModels -->|includes| ASR["Speech Recognition"]
    SpeechModels -->|includes| Binaural["Mono-to-Binaural"]
    
    AudioGenModels -->|includes| T2A["Text-to-Audio"]
    AudioGenModels -->|includes| I2A["Image-to-Audio"]
    AudioGenModels -->|includes| T2S["Text-to-Singing"]
    AudioGenModels -->|includes| Inpainting["Audio Inpainting"]
    
    AudioAnalysisModels -->|includes| A2T["Audio-to-Text"]
    AudioAnalysisModels -->|includes| SoundDetect["Sound Detection"]
    AudioAnalysisModels -->|includes| TargetDetect["Target Sound Detection"]
    AudioAnalysisModels -->|includes| SoundExtract["Sound Extraction"]
    
    VisualAudioModels -->|includes| T2I["Text-to-Image"]
    VisualAudioModels -->|includes| ImgCaption["Image Captioning"]
    VisualAudioModels -->|includes| TalkingHead["Talking Head Generation"]
```

Sources: [README.md:21-55](), [audio-chatgpt.py:37-46](), [download.sh:1-43]()

## Speech Processing Models

### Text-to-Speech (TTS) Models

AudioGPT incorporates multiple TTS models for different speech synthesis tasks:

1. **PortaSpeech**: A high-quality TTS model for general speech synthesis
   - Implemented in: `TTS` class
   - Checkpoint path: `checkpoints/ps_adv_baseline`

2. **GenerSpeech**: A style transfer TTS model that synthesizes speech in the style of a reference audio
   - Implemented in: `TTS_OOD` class
   - Checkpoint path: `checkpoints/GenerSpeech`
   - Uses an emotion encoder for style extraction

```mermaid
graph TD
    TTS["TTS Tool"] -->|uses| PortaSpeech["PortaSpeech Model"]
    PortaSpeech -->|loads from| PSCheckpoint["ps_adv_baseline Checkpoint"]
    
    TTS_OOD["TTS_OOD Tool"] -->|uses| GenerSpeech["GenerSpeech Model"]
    GenerSpeech -->|loads from| GSCheckpoint["GenerSpeech Checkpoint"]
    GenerSpeech -->|uses| EmotionEncoder["Emotion Encoder"]
    EmotionEncoder -->|loads from| EECheckpoint["Emotion_encoder.pt"]
```

Sources: [audio-chatgpt.py:275-296](), [audio-chatgpt.py:383-416](), [download.sh:16-24]()

### Speech Recognition (ASR) Models

1. **Whisper**: OpenAI's advanced speech recognition model used for transcribing speech to text
   - Implemented in: `ASR` class
   - Uses the "base" variant of the Whisper model
   - Supports both transcription and translation to English

Sources: [audio-chatgpt.py:560-577](), [README.md:27]()

### Mono-to-Binaural Conversion

1. **NeuralWarp**: Converts mono audio to binaural audio for spatial sound experience
   - Implemented in: `Binaural` class using `BinauralNetwork`
   - Checkpoint path: `mono2binaural/useful_ckpts/m2b/binaural_network.net`

Sources: [audio-chatgpt.py:713-773](), [README.md:31](), [download.sh:34-37]()

## Audio Generation Models

### Text-to-Audio (T2A) Models

1. **Make-An-Audio**: Generates realistic audio from textual descriptions
   - Implemented in: `T2A` class
   - Checkpoint path: `text_to_audio/Make_An_Audio/useful_ckpts/ta40multi_epoch=000085.ckpt`
   - Uses BigVGAN vocoder for high-quality audio synthesis
   - Uses CLAP for selecting the best generated sample

```mermaid
graph TD
    T2A["T2A Tool"] -->|uses| MakeAnAudio["Make-An-Audio Model"]
    MakeAnAudio -->|loads| MAACheckpoint["ta40multi Checkpoint"]
    
    MakeAnAudio -->|generates| MelSpectrogram["Mel Spectrogram"]
    MelSpectrogram -->|converted by| BigVGAN["BigVGAN Vocoder"]
    BigVGAN -->|produces| AudioWaveform["Audio Waveform"]
    
    T2A -->|creates multiple samples| MultipleAudios["Multiple Audio Samples"]
    MultipleAudios -->|evaluated by| CLAP["CLAP Model"]
    CLAP -->|selects| BestAudio["Best Audio Match"]
```

Sources: [audio-chatgpt.py:140-212](), [README.md:42](), [download.sh:10-14]()

### Image-to-Audio (I2A) Models

1. **Make-An-Audio (I2A variant)**: A variant of the text-to-audio model adapted for generating audio from images
   - Implemented in: `I2A` class
   - Checkpoint path: `text_to_audio/Make_An_Audio/useful_ckpts/ta54_epoch=000216.ckpt`
   - Also uses BigVGAN vocoder

Sources: [audio-chatgpt.py:214-273](), [README.md:44](), [download.sh:13]()

### Audio Inpainting Models

1. **Make-An-Audio Inpainting**: Fills in missing or corrupted segments in audio clips
   - Implemented in: `Inpaint` class
   - Checkpoint path: `text_to_audio/Make_An_Audio/useful_ckpts/inpaint7_epoch00047.ckpt`
   - Uses BigVGAN vocoder

Sources: [audio-chatgpt.py:418-558](), [README.md:43](), [download.sh:14]()

## Singing Voice Synthesis Models

1. **DiffSinger**: A diffusion-based singing voice synthesis model
   - Implemented in: `T2S` class 
   - Checkpoint path: `checkpoints/0831_opencpop_ds1000`
   - Uses a specialized end-to-end diffusion process described in `DiffSingerE2EInfer`

2. **VISinger**: An alternative singing voice synthesis model
   - Implemented in: `t2s_VISinger` class
   - Model tag: `AQuarterMile/opencpop_visinger1`
   - Uses ESPNet framework for singing generation

```mermaid
graph TD
    T2S["T2S Tool"] -->|uses| DiffSinger["DiffSinger Model"]
    DiffSinger -->|loads| DSCheckpoint["opencpop_ds1000 Checkpoint"]
    DiffSinger -->|uses| GaussianDiffusion["Gaussian Diffusion Process"]
    
    t2s_VISinger["t2s_VISinger Tool"] -->|uses| VISinger["VISinger Model"]
    VISinger -->|loads from| ESPNetModel["ESPNet Pretrained Model"]
```

Sources: [audio-chatgpt.py:298-339](), [audio-chatgpt.py:341-381](), [README.md:37](), [NeuralSeq/inference/svs/ds_e2e.py:13-47](), [NeuralSeq/inference/svs/opencpop/map.py:1-8](), [download.sh:5-8]()

## Audio Analysis Models

### Audio-to-Text (A2T) Models

1. **AudioCapModel**: Generates textual descriptions of audio content
   - Implemented in: `A2T` class
   - Checkpoint path: `audio_to_text/audiocaps_cntrstv_cnn14rnn_trm`

Sources: [audio-chatgpt.py:578-587](), [download.sh:27-30]()

### Sound Detection Models

1. **PVT (Pyramid Vision Transformer)**: Detects and classifies sounds in audio
   - Implemented in: `SoundDetection` class
   - Checkpoint path: `audio_detection/audio_infer/useful_ckpts/audio_detection.pth`
   - Outputs a classification matrix showing sound types over time

Sources: [audio-chatgpt.py:612-673](), [README.md:45](), [download.sh:32-33]()

### Target Sound Detection Models

1. **TSDNet**: Detects specific target sounds in audio based on textual descriptions
   - Implemented in: `TargetSoundDetection` class
   - Uses CLIP for cross-modal understanding between text and audio
   - Checkpoint path: `audio_detection/target_sound_detection/useful_ckpts/tsd/run_model_7_loss=-0.0724.pt`

Sources: [audio-chatgpt.py:775-802](), [README.md:46](), [download.sh:38-41]()

### Sound Extraction Models

1. **LASSNet**: Extracts specific sounds from audio based on textual descriptions
   - Implemented in: `SoundExtraction` class
   - Checkpoint path: `sound_extraction/useful_ckpts/LASSNet.pt`
   - Uses text query to guide the extraction process

Sources: [audio-chatgpt.py:675-711](), [README.md:47](), [download.sh:42-43]()

## Visual-Audio Conversion Models

### Text-to-Image (T2I) Models

1. **Stable Diffusion**: Generates images from textual descriptions
   - Implemented in: `T2I` class
   - Model path: `runwayml/stable-diffusion-v1-5`
   - Uses MagicPrompt for text refinement

Sources: [audio-chatgpt.py:104-124]()

### Image Captioning Models

1. **BLIP**: Generates textual descriptions of images
   - Implemented in: `ImageCaptioning` class
   - Model path: `Salesforce/blip-image-captioning-base`

Sources: [audio-chatgpt.py:126-138]()

### Talking Head Generation Models

1. **GeneFace**: Generates talking head videos synchronized to audio
   - Implemented in: `GeneFace` class
   - Custom implementation in `audio_to_face/GeneFace_binding.py`

Sources: [audio-chatgpt.py:589-610](), [README.md:54]()

## Common Model Components

### Vocoder Architecture

AudioGPT uses BigVGAN, a high-quality neural vocoder, to convert spectrograms to audio waveforms across multiple tools:

```mermaid
graph TD
    subgraph "BigVGAN Vocoder Architecture"
        InputMel["Mel Spectrogram"] -->|input to| UpsampleLayers["Upsample Layers"]
        UpsampleLayers -->|processed by| AMPBlocks["Anti-aliased Multi-Period Blocks"]
        AMPBlocks -->|activated with| SnakeActivation["Snake Activation Function"]
        SnakeActivation -->|produces| AudioWaveform["Audio Waveform"]
    end
    
    T2A["T2A Tool"] -->|uses| BigVGAN
    I2A["I2A Tool"] -->|uses| BigVGAN
    Inpaint["Inpaint Tool"] -->|uses| BigVGAN
```

Sources: [audio-chatgpt.py:145](), [audio-chatgpt.py:219](), [audio-chatgpt.py:423](), [audio-chatgpt.py:26]()

### Cross-Modal Understanding with CLIP

CLIP (Contrastive Language-Image Pre-training) is used for cross-modal understanding in several components:

```mermaid
graph TD
    CLIP["CLIP Model"] -->|provides| TextEmbeddings["Text Embeddings"]
    CLIP -->|provides| AudioEmbeddings["Audio Embeddings"]
    TextEmbeddings -->|compared with| AudioEmbeddings
    Comparison["Similarity Calculation"] -->|enables| CrossModalTasks["Cross-Modal Tasks"]
    
    CrossModalTasks -->|powers| TargetSoundDetection["Target Sound Detection"]
    CrossModalTasks -->|powers| AudioQualityEvaluation["Audio Quality Evaluation in T2A"]
```

Sources: [audio-chatgpt.py:186-196](), [audio-chatgpt.py:788]()

## Model Acquisition and Management

Foundation models are acquired through the `download.sh` script, which:

1. Creates necessary directories (`checkpoints`, `audio`, `image`, etc.)
2. Downloads model checkpoints from various sources (primarily Hugging Face)
3. Places them in the appropriate directories for use by the tools

The typical model initialization pattern in AudioGPT involves:

1. Loading model architecture definition
2. Loading weights from a checkpoint
3. Moving the model to the specified device (CPU or GPU)
4. Providing an inference interface through the tool's `inference` method

```mermaid
sequenceDiagram
    participant User
    participant AudioGPT
    participant Tool
    participant FoundationModel
    participant ModelCheckpoint
    
    User->>AudioGPT: Request
    AudioGPT->>Tool: Select appropriate tool
    Tool->>FoundationModel: Initialize model
    FoundationModel->>ModelCheckpoint: Load weights
    Tool->>FoundationModel: Process input
    FoundationModel->>Tool: Return output
    Tool->>AudioGPT: Return result
    AudioGPT->>User: Respond with result
```

Sources: [download.sh:1-43](), [audio-chatgpt.py:140-146]()

## Integration into the AudioGPT System

The foundation models are integrated into AudioGPT through a layered architecture:

```mermaid
graph TD
    User["User"] -->|interacts with| GradioUI["Gradio UI"]
    GradioUI -->|passes requests to| LangchainAgent["Langchain Agent"]
    LangchainAgent -->|selects| Tool["Appropriate Tool"]
    
    Tool -->|uses| FoundationModel["Foundation Model"]
    FoundationModel -->|processes| Input["Input Data"]
    FoundationModel -->|produces| Output["Output Data"]
    Output -->|returned to| Tool
    Tool -->|returns results to| LangchainAgent
    LangchainAgent -->|formulates response for| User
    
    subgraph "Foundation Model Management"
        download.sh["download.sh"] -->|downloads| ModelCheckpoints["Model Checkpoints"]
        ModelCheckpoints -->|loaded by| FoundationModel
    end
```

Sources: [audio-chatgpt.py:37-73](), [README.md:21-55]()

## Model Capabilities Matrix

The foundation models in AudioGPT support a wide range of transformations between different modalities:

| Model | Input Type | Output Type | Implemented In |
|-------|------------|-------------|----------------|
| PortaSpeech | Text | Speech | `TTS` class |
| GenerSpeech | Text + Reference Audio | Styled Speech | `TTS_OOD` class |
| Whisper | Speech | Text | `ASR` class |
| Make-An-Audio | Text | Audio | `T2A` class |
| Make-An-Audio | Image | Audio | `I2A` class |
| Make-An-Audio | Audio + Mask | Inpainted Audio | `Inpaint` class |
| DiffSinger | Text + Notes + Duration | Singing Voice | `T2S` class |
| VISinger | Text + Notes + Duration | Singing Voice | `t2s_VISinger` class |
| AudioCapModel | Audio | Text Description | `A2T` class |
| PVT | Audio | Sound Classification | `SoundDetection` class |
| TSDNet | Audio + Text | Target Sound Detection | `TargetSoundDetection` class |
| LASSNet | Audio + Text | Extracted Sound | `SoundExtraction` class |
| NeuralWarp | Mono Audio | Binaural Audio | `Binaural` class |
| Stable Diffusion | Text | Image | `T2I` class |
| BLIP | Image | Text Description | `ImageCaptioning` class |
| GeneFace | Audio | Talking Head Video | `GeneFace` class |

Sources: [README.md:21-55](), [audio-chatgpt.py:104-802]()

---

# Page: Vocoder Architecture

# Vocoder Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [text_to_audio/Make_An_Audio/vocoder/bigvgan/__init__.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/__init__.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/activations.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/activations.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/__init__.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/__init__.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/act.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/act.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/filter.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/filter.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/resample.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/resample.py)
- [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py](text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py)

</details>



## Introduction

This document details the vocoder architecture used in the AudioGPT system, specifically focusing on the BigVGAN (Big Vector Generative Adversarial Network) vocoder. The vocoder is a critical component responsible for converting spectral representations (primarily mel-spectrograms) into high-quality audio waveforms. BigVGAN extends previous neural vocoder designs with anti-aliased periodic activation functions and improved residual blocks to produce higher-fidelity audio outputs.

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:133-214]()

## BigVGAN Architecture Overview

The BigVGAN vocoder employs a generator-discriminator architecture typical of GANs, though for inference only the generator is used. The generator transforms mel-spectrograms into raw audio waveforms through a series of upsampling operations and residual blocks.

```mermaid
flowchart TD
    MelSpec["Mel-Spectrogram Input"] --> ConvPre["Conv Pre Layer"]
    ConvPre --> UpsampleBlocks["Upsampling Blocks"]
    UpsampleBlocks --> AMPBlocks["AMP Residual Blocks"]
    AMPBlocks --> ActivationPost["Anti-aliased Activation"]
    ActivationPost --> ConvPost["Conv Post Layer"]
    ConvPost --> TanhActivation["Tanh Activation"]
    TanhActivation --> AudioWaveform["Audio Waveform Output"]

    subgraph "Model Components"
    direction TB
        UpsampleBlock["Transposed Conv Upsampler"]
        AMPBlock["Anti-aliased Multi-Periodicity Block"]
        SnakeActivation["Snake/SnakeBeta Activation"]
        AliasFreeProcessing["Alias-Free Processing"]
    end
```

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:133-203]()

## Key Components

### Main Generator Architecture

The BigVGAN generator consists of:

1. **Pre-convolution layer**: Initial processing of mel-spectrograms
2. **Upsampling stages**: Series of transposed convolutions for upsampling
3. **Residual blocks**: AMP (Anti-aliased Multi-Periodicity) blocks 
4. **Post-processing**: Final convolution and activation

The model is instantiated and used through the `VocoderBigVGAN` wrapper class, which handles loading of pre-trained weights and provides a simple interface for vocoding operations.

```mermaid
classDiagram
    class BigVGAN {
        +conv_pre: Conv1d
        +ups: ModuleList(ConvTranspose1d)
        +resblocks: ModuleList(AMPBlock)
        +activation_post: Activation1d
        +conv_post: Conv1d
        +forward(x)
        +remove_weight_norm()
    }
    
    class VocoderBigVGAN {
        +generator: BigVGAN
        +device: str
        +vocode(spec)
        +__call__(wav)
    }
    
    VocoderBigVGAN --* BigVGAN
```

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:133-214](), [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:393-414]()

### AMPBlock (Anti-aliased Multi-Periodicity Block)

AMPBlock is a core component of BigVGAN that provides anti-aliased processing with multi-periodicity characteristics. Two variants exist:

- **AMPBlock1**: Uses a configuration of three dilated convolutions followed by three standard convolutions
- **AMPBlock2**: Simplified version with two dilated convolutions

Both block types incorporate anti-aliased activation functions and residual connections.

```mermaid
flowchart LR
    Input["Input"] --> Activation1["Activation1d (Snake)"]
    Activation1 --> DilatedConv["Dilated Conv1d"]
    DilatedConv --> Activation2["Activation1d (Snake)"]
    Activation2 --> StandardConv["Standard Conv1d"]
    StandardConv --> Sum(("+"))
    Input --> Sum
    Sum --> Output["Output"]

    subgraph "Activation1d Detail"
        direction TB
        ActIn["Input"] --> Upsample["Upsample (2x)"]
        Upsample --> SnakeAct["Snake Activation"]
        SnakeAct --> Downsample["Downsample (2x)"]
        Downsample --> ActOut["Output"]
    end
```

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:30-126](), [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/act.py:8-27]()

### Snake Activation Functions

BigVGAN implements two specialized activation functions:

1. **Snake**: A sine-based periodic activation function
   ```
   Snake(x) = x + (1/α) * sin²(xα)
   ```

2. **SnakeBeta**: An extension with separate parameters for frequency and magnitude
   ```
   SnakeBeta(x) = x + (1/β) * sin²(xα)
   ```

These activation functions provide better frequency modeling capabilities than traditional ReLU-based activations, which is critical for audio quality.

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/activations.py:9-120]()

### Alias-Free Processing

To prevent aliasing artifacts in the generated audio, BigVGAN uses alias-free processing techniques:

1. **Up/Down Sampling**: Carefully designed filters for aliasing-free resampling
2. **Activation1d**: Wrapper that applies upsampling before activation and downsampling after
3. **LowPassFilter1d**: Kaiser-windowed sinc filter implementation

This approach helps maintain high audio quality, especially in high-frequency components.

```mermaid
flowchart TD
    subgraph "Alias-Free Activation Path"
        Input["Signal Input"] --> Upsample["UpSample1d (2x)"]
        Upsample --> NonLinearity["Snake/SnakeBeta Activation"]
        NonLinearity --> Downsample["DownSample1d (2x)"]
        Downsample --> Output["Signal Output"]
    end
    
    subgraph "Filter Implementation"
        KaiserWindow["Kaiser Window"] --> SincFilter["Sinc Filter Design"]
        SincFilter --> LowPassFilter["LowPassFilter1d"]
    end
```

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/resample.py:10-49](), [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/filter.py:28-94](), [text_to_audio/Make_An_Audio/vocoder/bigvgan/alias_free_torch/act.py:8-27]()

## Data Flow through the Vocoder

The vocoder processes data through the following steps:

1. Input mel-spectrogram (shape: `[B, num_mels, T]`) enters the model
2. Initial convolution (`conv_pre`) processes the mel-spectrogram
3. Sequential upsampling stages increase the temporal resolution
4. AMP residual blocks refine the signal at each resolution level
5. Final activation and convolution shape the output waveform
6. Tanh activation constrains the output to the range [-1, 1]
7. Output audio waveform (shape: `[B, 1, T*total_upsampling_factor]`)

```mermaid
flowchart LR
    MelSpec["Mel-Spectrogram\n[B, num_mels, T]"] --> ConvPre["Conv Pre\n[B, C, T]"]
    ConvPre --> Upsample1["Upsample 1\n[B, C/2, T*u1]"]
    Upsample1 --> ResBlocks1["AMP Blocks\n[B, C/2, T*u1]"]
    ResBlocks1 --> Upsample2["Upsample 2\n[B, C/4, T*u1*u2]"]
    Upsample2 --> ResBlocks2["AMP Blocks\n[B, C/4, T*u1*u2]"]
    
    ResBlocks2 --> MoreLayers["..."]
    MoreLayers --> ActivationPost["Activation Post"]
    ActivationPost --> ConvPost["Conv Post\n[B, 1, T*total_factor]"]
    ConvPost --> Tanh["Tanh"]
    Tanh --> Waveform["Audio Waveform\n[B, 1, T*total_factor]"]
```

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:181-203]()

## Integration with AudioGPT

The BigVGAN vocoder is integrated into the AudioGPT system through the `VocoderBigVGAN` wrapper class, which provides a simple interface for vocoding operations:

```python
# Instantiation
vocoder = VocoderBigVGAN(ckpt_vocoder, device='cuda')

# Usage
waveform = vocoder.vocode(mel_spectrogram)
```

This vocoder is a critical component for multiple audio generation tasks in AudioGPT, including:

- Text-to-Audio generation
- Text-to-Speech synthesis
- Text-to-Singing conversion

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:393-414]()

## Architecture Configuration 

BigVGAN's behavior can be customized through configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `num_mels` | Number of mel channels in input | 100 |
| `upsample_rates` | Upsampling factors for each stage | [8, 8, 2, 2] |
| `upsample_kernel_sizes` | Kernel sizes for upsampling | [16, 16, 4, 4] |
| `upsample_initial_channel` | Initial number of channels | 512 |
| `resblock_kernel_sizes` | Kernel sizes for resblocks | [3, 7, 11] |
| `resblock_dilation_sizes` | Dilation factors for AMPBlocks | [[1,3,5], [1,3,5], [1,3,5]] |
| `resblock` | Type of residual block ('1' or '2') | '1' |
| `activation` | Activation function ('snake' or 'snakebeta') | 'snake' |
| `snake_logscale` | Whether to use log scale for alpha | False |

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:133-202]()

## Performance Considerations

The BigVGAN vocoder offers several advantages over traditional vocoders:

1. **Superior audio quality**: The anti-aliased activations and multi-periodicity blocks produce cleaner audio with better high-frequency components
2. **Efficiency**: Despite its sophisticated architecture, inference is relatively efficient
3. **Stability**: The architecture is designed to produce stable outputs with minimal artifacts

The vocoder is typically run on GPU for optimal performance.

Sources: [text_to_audio/Make_An_Audio/vocoder/bigvgan/models.py:393-414]()

---

# Page: Style Transfer Models

# Style Transfer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [assets/2bf90e35.wav](assets/2bf90e35.wav)
- [assets/5d67d1b9.wav](assets/5d67d1b9.wav)
- [assets/Track 4.wav](assets/Track 4.wav)
- [assets/a-group-of-sheep-are-baaing.wav](assets/a-group-of-sheep-are-baaing.wav)
- [assets/a2i.png](assets/a2i.png)
- [assets/b973e878.wav](assets/b973e878.wav)
- [assets/fd5cf55e.wav](assets/fd5cf55e.wav)
- [assets/tts.png](assets/tts.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This page documents the style transfer models used in AudioGPT, focusing on how the system transfers stylistic characteristics from one audio to another, particularly in speech synthesis. Style transfer in this context refers to the ability to maintain the linguistic content of speech while adopting acoustic properties from a reference sample. For information about general audio generation models, see [Foundation Models](#4).

## 1. Overview of Style Transfer in AudioGPT

AudioGPT incorporates style transfer capabilities primarily through the `TTS_OOD` (Text-to-Speech Out-Of-Distribution) component, which enables the system to generate speech with stylistic characteristics (emotion, speaking style, accent) derived from a reference audio sample. This feature allows users to create speech that maintains the content of their input text while adopting the acoustic properties of a reference recording.

The primary implementation in AudioGPT uses the GenerSpeech model, which can effectively transfer speaking style between speakers while preserving linguistic content.

Sources: [audio-chatgpt.py:383-416]()

## 2. System Architecture

Style transfer models are integrated into the AudioGPT framework as specialized tools within the speech processing toolset. The following diagram illustrates how style transfer models fit within the larger AudioGPT architecture:

```mermaid
flowchart TD
    User["User"] --> AudioGPT["audio-chatgpt.py"]
    AudioGPT --> LangchainAgent["Langchain Agent"]
    LangchainAgent --> ToolSelector["Tool Selection"]
    
    subgraph "Speech Processing Tools"
        ToolSelector --> TTS["Text-to-Speech\n(PortaSpeech)"]
        ToolSelector --> ASR["Speech Recognition\n(Whisper)"]
        ToolSelector --> TTS_OOD["Style Transfer TTS\n(GenerSpeech)"]
        ToolSelector --> MonoBinaural["Mono-to-Binaural"]
    end
    
    TTS_OOD --> GenerSpeech["GenerSpeech Model"]
    GenerSpeech --> EmotionEncoder["Emotion Encoder"]
    GenerSpeech --> Vocoder["HiFiGAN Vocoder"]
    
    TTS_OOD --> OutputAudio["Stylized Audio Output"]
```

Style transfer is positioned as a specialized extension of text-to-speech synthesis, allowing for more expressive and context-specific speech generation.

Sources: [audio-chatgpt.py:383-416](), [download.sh:16-18]()

## 3. Key Components

### 3.1 GenerSpeech Model

GenerSpeech is the core model for speech style transfer in AudioGPT. It works by:

1. Encoding a reference audio to extract style information
2. Taking input text and converting it to phonetic representation
3. Combining the style information with the phonetic content to generate stylized speech

```mermaid
flowchart LR
    subgraph "GenerSpeech Model"
        ReferenceAudio["Reference Audio"] --> StyleEncoder["Style Encoder"]
        StyleEncoder --> StyleEmbedding["Style Embedding"]
        
        InputText["Input Text"] --> PhoneticEncoder["Phonetic Encoder"]
        PhoneticEncoder --> PhoneticRepresentation["Phonetic Representation"]
        
        StyleEmbedding --> Generator["Speech Generator"]
        PhoneticRepresentation --> Generator
        Generator --> MelSpectrogram["Mel Spectrogram"]
        MelSpectrogram --> Vocoder["HiFiGAN Vocoder"]
        Vocoder --> StylizedSpeech["Stylized Speech"]
    end
```

### 3.2 Emotion Encoder

The Emotion Encoder is a critical component for style transfer, responsible for extracting expressive features from the reference audio. It captures prosodic elements like:

- Pitch variations
- Energy patterns
- Speaking rate
- Emotional tone

This encoding is then used to guide the generation process, ensuring that the synthesized speech adopts the style characteristics of the reference audio.

Sources: [audio-chatgpt.py:383-416](), [download.sh:18]()

## 4. Data Flow Process

The following diagram illustrates the data flow through the style transfer system:

```mermaid
sequenceDiagram
    participant User
    participant LangchainAgent as "Langchain Agent"
    participant TTS_OOD as "TTS_OOD Tool"
    participant GenerSpeech as "GenerSpeech Model"
    participant EmotionEncoder as "Emotion Encoder"
    participant Vocoder as "HiFiGAN Vocoder"
    
    User->>LangchainAgent: "Generate speech in this style [reference audio]"
    LangchainAgent->>TTS_OOD: Reference audio path, Target text
    TTS_OOD->>GenerSpeech: Forward inputs
    GenerSpeech->>EmotionEncoder: Extract style from reference audio
    EmotionEncoder->>GenerSpeech: Style embedding
    GenerSpeech->>Vocoder: Generated mel spectrogram
    Vocoder->>TTS_OOD: Synthesized waveform
    TTS_OOD->>LangchainAgent: Path to generated audio
    LangchainAgent->>User: Response with audio file reference
```

The process shows how a reference audio and target text travel through the system to produce a stylized speech output that maintains the content of the text but adopts the style of the reference audio.

Sources: [audio-chatgpt.py:383-416]()

## 5. Implementation Details

### 5.1 TTS_OOD Class

The `TTS_OOD` class in AudioGPT serves as the interface to the GenerSpeech style transfer model:

```python
class TTS_OOD:
    def __init__(self, device):
        from inference.tts.GenerSpeech import GenerSpeechInfer
        # Initialize the GenerSpeech model
        self.exp_name = 'checkpoints/GenerSpeech'
        self.config = 'NeuralSeq/modules/GenerSpeech/config/generspeech.yaml'
        self.pipe = GenerSpeechInfer(self.hp, device)
        
    def inference(self, inputs):
        # Parse reference audio and target text
        key = ['ref_audio', 'text']
        val = inputs.split(",")
        inp = {k: v for k, v in zip(key, val)}
        
        # Generate stylized speech
        wav = self.pipe.infer_once(inp)
        
        # Save and return the output file path
        audio_filename = os.path.join('audio', str(uuid.uuid4())[0:8] + ".wav")
        return audio_filename
```

Key parameters:
- `ref_audio`: Path to the reference audio file containing the desired style
- `text`: The text content to be synthesized with the reference style

Sources: [audio-chatgpt.py:383-416]()

### 5.2 Model Configuration

The GenerSpeech model is configured with the following components:

1. **Configuration file**: Located at `NeuralSeq/modules/GenerSpeech/config/generspeech.yaml`
2. **Model checkpoint**: Stored in `checkpoints/GenerSpeech/model_ckpt_steps_300000.ckpt`
3. **Emotion encoder**: Loaded from `checkpoints/Emotion_encoder.pt`
4. **Vocoder**: HiFiGAN vocoder from `checkpoints/trainset_hifigan/model_ckpt_steps_1000000.ckpt`

The configuration specifies parameters for the feature extraction, style encoding, and speech generation processes.

Sources: [download.sh:16-18]()

## 6. Usage

To use the style transfer functionality in AudioGPT, users can provide a reference audio and target text in the following format:

```
I want to say "Hello, how are you doing today?" in the style of the speaker in audio/reference.wav
```

The system will:
1. Identify that this is a style transfer request
2. Route it to the TTS_OOD tool
3. Process the reference audio to extract the style
4. Generate a new speech output with the requested text in the reference style
5. Return a path to the generated audio file

This enables flexible style control without requiring explicit specification of style parameters.

Sources: [audio-chatgpt.py:383-416]()

## 7. Comparison with Standard TTS

The following table compares the standard Text-to-Speech (TTS) and Style Transfer TTS capabilities in AudioGPT:

| Feature | Standard TTS (PortaSpeech) | Style Transfer TTS (GenerSpeech) |
|---------|----------------------------|----------------------------------|
| Input | Text only | Text + Reference audio |
| Style control | Limited, predefined styles | Flexible, based on reference audio |
| Voice characteristics | Fixed speaker identity | Adaptable to reference style |
| Emotion expression | Limited | Rich, extracted from reference |
| Use case | General text reading | Expressive, context-specific speech |

The style transfer capability significantly extends the expressiveness and adaptability of speech synthesis in AudioGPT.

Sources: [audio-chatgpt.py:275-296](), [audio-chatgpt.py:383-416]()

## 8. Technical Limitations

Current limitations of the style transfer models in AudioGPT include:

1. Quality of style transfer depends on the clarity and quality of the reference audio
2. Limited ability to disentangle speaker identity from speaking style
3. May struggle with extreme emotional states or highly unusual speaking patterns
4. Reference audio needs to be sufficiently long to extract robust style features

Future improvements may address these limitations through more advanced disentanglement of style factors and improved encoder architectures.

Sources: [audio-chatgpt.py:383-416]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [assets/README.md](assets/README.md)
- [assets/detection.png](assets/detection.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/tsd.png](assets/tsd.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive instructions for installing, setting up, and utilizing AudioGPT. It covers the basic usage patterns, available capabilities, and troubleshooting information to help you effectively interact with this multimodal AI system for audio processing tasks.

For installation instructions, please refer to the [Installation](#5.1) page which covers all requirements and setup procedures.

## System Overview

AudioGPT is a conversational AI system that provides access to various audio processing tools through a natural language interface. The system uses a Langchain agent to interpret user requests and route them to appropriate specialized tools for tasks like speech synthesis, audio generation, sound analysis, and visual-audio conversion.

### Architecture Diagram

```mermaid
graph TD
    User["User"] <--> UI["Gradio Interface"]
    UI --> Agent["Langchain Agent"]
    Agent --> ToolSelector["Tool Selection Logic"]
    
    subgraph "Audio Tools"
        ToolSelector --> SpeechTools["Speech Processing Tools"]
        ToolSelector --> AudioGenTools["Audio Generation Tools"]
        ToolSelector --> AnalysisTools["Audio Analysis Tools"]
        ToolSelector --> VisualTools["Visual-Audio Tools"]
    end
    
    SpeechTools --> TTS["Text-to-Speech (PortaSpeech)"]
    SpeechTools --> ASR["Speech Recognition (Whisper)"]
    SpeechTools --> StyleTTS["Style Transfer TTS (GenerSpeech)"]
    SpeechTools --> Binaural["Mono-to-Binaural (NeuralWarp)"]
    
    AudioGenTools --> T2A["Text-to-Audio (Make-An-Audio)"]
    AudioGenTools --> T2S["Text-to-Singing (DiffSinger/VISinger)"]
    AudioGenTools --> Inpaint["Audio Inpainting"]
    
    AnalysisTools --> A2T["Audio-to-Text"]
    AnalysisTools --> SoundDetect["Sound Detection"]
    AnalysisTools --> TargetDetect["Target Sound Detection (TSDNet)"]
    AnalysisTools --> Extract["Sound Extraction (LASSNet)"]
    
    VisualTools --> T2I["Text-to-Image (Stable Diffusion)"]
    VisualTools --> I2A["Image-to-Audio (Make-An-Audio)"]
    VisualTools --> Caption["Image Captioning (BLIP)"]
    VisualTools --> GeneFace["Audio to Talking Head (GeneFace)"]
    
    TTS --> OutputFiles["Output Files (.wav, .png, .mp4)"]
    ASR --> OutputFiles
    StyleTTS --> OutputFiles
    Binaural --> OutputFiles
    T2A --> OutputFiles
    T2S --> OutputFiles
    Inpaint --> OutputFiles
    A2T --> OutputFiles
    SoundDetect --> OutputFiles
    TargetDetect --> OutputFiles
    Extract --> OutputFiles
    T2I --> OutputFiles
    I2A --> OutputFiles
    Caption --> OutputFiles
    GeneFace --> OutputFiles
    
    OutputFiles --> UI
```

Sources: [audio-chatgpt.py:9-73](), [README.md:18-57]()

### User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio Interface"
    participant Agent as "Langchain Agent"
    participant Tool as "Selected Audio Tool"
    
    User->>UI: Enter text query
    User->>UI: Upload file (if needed)
    UI->>Agent: Forward input
    Agent->>Agent: Analyze request
    Note over Agent: Uses OpenAI model to understand request
    Agent->>Tool: Select and invoke appropriate tool
    Tool->>Tool: Process request
    Note over Tool: Generates output files in audio/image/video directories
    Tool->>Agent: Return result/file path
    Agent->>UI: Format response with file references
    UI->>User: Display results and output files
```

Sources: [audio-chatgpt.py:36-73]()

## Basic Usage

### Launching AudioGPT

Start the system by running:

```bash
python audio-chatgpt.py
```

This launches a Gradio web interface, typically accessible at `http://127.0.0.1:7860/` in your web browser.

Sources: [audio-chatgpt.py:9-35]()

### Interface Components

The AudioGPT interface consists of:

1. **Chat area**: Where you type requests and view responses
2. **File upload buttons**: For audio and image inputs
3. **Output displays**: For viewing generated audio, images, and text

### General Interaction Pattern

1. Type your request in natural language, describing what you want to do
2. Upload files if your task requires input audio or images
3. Wait for processing - the system will select and run the appropriate tools
4. View the response and access any generated files

## Available Capabilities

AudioGPT provides access to numerous audio processing capabilities organized into four main categories:

### Speech Processing Tools

#### Text-to-Speech (TTS)
Converts text to natural-sounding speech.

**Example:** "Generate a speech with text 'hello world'"

Sources: [audio-chatgpt.py:275-296]()

#### Speech Recognition (ASR)
Transcribes speech from audio files.

**Example:** [Upload audio] "Transcribe this speech"

Sources: [audio-chatgpt.py:560-577]()

#### Style Transfer TTS
Generates speech in the style of a reference audio.

**Example:** [Upload reference audio] "Speak using the voice of this audio. The text is 'hello world'"

Sources: [audio-chatgpt.py:383-416]()

#### Mono-to-Binaural Conversion
Converts mono audio to binaural (3D) audio.

**Example:** [Upload mono audio] "Transfer the mono speech to a binaural one audio"

Sources: [audio-chatgpt.py:713-773]()

### Audio Generation Tools

#### Text-to-Audio (T2A)
Generates realistic audio from text descriptions.

**Example:** "Generate an audio of birds chirping"

Sources: [audio-chatgpt.py:140-212]()

#### Text-to-Singing (T2S)
Converts text and musical notations to singing voice.

**Example:** "Please generate a piece of singing voice. Text sequence is '小酒窝长睫毛AP是你最美的记号'. Note sequence is C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4. Note duration sequence is 0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340."

Sources: [audio-chatgpt.py:298-339](), [audio-chatgpt.py:341-381](), [NeuralSeq/inference/svs/ds_e2e.py:13-47]()

#### Audio Inpainting
Fills in missing or corrupted parts of audio.

**Example:** [Upload audio] "I want to inpaint this audio"

Sources: [audio-chatgpt.py:418-558]()

### Audio Analysis Tools

#### Audio-to-Text (A2T)
Generates textual descriptions of audio content.

**Example:** [Upload audio] "Please tell me the text description of this audio"

Sources: [audio-chatgpt.py:578-587]()

#### Sound Detection
Identifies various sounds in audio.

**Example:** [Upload audio] "What events does this audio include?"

Sources: [audio-chatgpt.py:612-673]()

#### Target Sound Detection
Detects specific sounds described by the user.

**Example:** [Upload audio] "Please help me detect the target sound in the audio based on description: 'I want to detect Applause event'"

Sources: [audio-chatgpt.py:775-816]()

#### Sound Extraction
Extracts specific sounds from audio.

**Example:** [Upload audio] "Please help me extract the sound events from the audio based on the description: 'a person shouts nearby and then emergency vehicle sirens sounds'"

Sources: [audio-chatgpt.py:675-712]()

### Visual-Audio Conversion Tools

#### Text-to-Image (T2I)
Generates images from text descriptions.

**Example:** "Generate an image of a sunset over the ocean"

Sources: [audio-chatgpt.py:104-124]()

#### Image-to-Audio (I2A)
Creates audio that represents an image.

**Example:** [Upload image] "Generate the audio of this image"

Sources: [audio-chatgpt.py:214-273]()

#### Image Captioning
Describes the content of images.

**Example:** [Upload image] "Describe this image"

Sources: [audio-chatgpt.py:126-138]()

#### Audio to Talking Head (GeneFace)
Generates a talking face video synchronized with audio.

**Example:** [Upload audio] "Generate a talking face video for this audio"

Sources: [audio-chatgpt.py:589-610]()

## Detailed Usage Examples

### Example 1: Text-to-Speech Generation

```mermaid
sequenceDiagram
    participant User
    participant System as "AudioGPT"
    participant TTS as "TTS Tool (PortaSpeech)"
    
    User->>System: "Generate a speech with text 'hello world'"
    System->>TTS: Select TTS tool and pass text
    TTS->>TTS: Process text through PortaSpeech model
    TTS->>TTS: Generate audio file with UUID name
    TTS->>System: Return audio file path (e.g. audio/fd5cf55e.wav)
    System->>User: "I've generated speech saying 'hello world'. Here's the audio: [audio playback widget]"
```

1. Type: "Generate a speech with text 'hello world'"
2. AudioGPT selects the TTS tool (PortaSpeech model)
3. The system generates a .wav file with a unique ID
4. You can play the audio directly in the interface or access it in the `audio/` directory

Sources: [audio-chatgpt.py:275-296](), [assets/README.md:1-9]()

### Example 2: Sound Detection

```mermaid
sequenceDiagram
    participant User
    participant System as "AudioGPT"
    participant SoundDetect as "Sound Detection Tool"
    
    User->>System: Upload audio file
    User->>System: "What events does this audio include?"
    System->>SoundDetect: Pass audio for analysis
    SoundDetect->>SoundDetect: Extract features and detect sounds
    SoundDetect->>SoundDetect: Generate spectrogram visualization
    SoundDetect->>System: Return visualization image with detected events
    System->>User: "I detected the following sounds: [list]. Here's a visualization: [image]"
```

1. Upload an audio file using the upload button
2. Type: "What events does this audio include?"
3. AudioGPT analyzes the audio using the Sound Detection tool
4. The system provides a visualization showing detected sounds over time

Sources: [audio-chatgpt.py:612-673](), [assets/README.md:69-76]()

### Example 3: Audio Inpainting

```mermaid
sequenceDiagram
    participant User
    participant System as "AudioGPT"
    participant Inpaint as "Audio Inpainting Tool"
    
    User->>System: Upload audio file
    User->>System: "I want to inpaint this audio"
    System->>Inpaint: Process audio for visualization
    Inpaint->>System: Return mel-spectrogram visualization
    System->>User: "Here's the audio visualization. Press 'Predict Masked Place' to continue"
    User->>System: Press "Predict Masked Place" button
    System->>Inpaint: Process inpainting request with mask
    Inpaint->>System: Return inpainted audio and visualization
    System->>User: "I've inpainted the audio. Here's the result: [audio file]"
```

1. Upload an audio file
2. Type: "I want to inpaint this audio"
3. AudioGPT visualizes the audio as a mel-spectrogram
4. Press the "Predict Masked Place" button
5. The system generates an inpainted version of the audio

Sources: [audio-chatgpt.py:418-558](), [assets/README.md:40-52]()

## Understanding Output Files

AudioGPT generates various types of output files that are stored in specific directories:

| File Type | Directory | Format | Description |
|-----------|-----------|--------|-------------|
| Audio     | `audio/`  | .wav   | Generated or processed audio files |
| Images    | `image/`  | .png   | Visualizations or generated images |
| Videos    | `video/`  | .mp4   | Talking head animations from GeneFace |

File names are typically randomized UUIDs to ensure uniqueness, such as `audio/fd5cf55e.wav`. The system will reference these files in its responses, allowing you to access and download them.

Sources: [audio-chatgpt.py:77-102](), [audio-chatgpt.py:208-212](), [audio-chatgpt.py:270-273]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Model loading errors | Missing checkpoints | Run `download.sh` again to download missing model files |
| CUDA errors | GPU compatibility issues | Check CUDA installation with `nvidia-smi`; some models can run on CPU by setting `device='cpu'` |
| Slow processing | Large models loading | Initial loading of models takes time; subsequent runs are faster |
| File upload issues | Incompatible format | Use .wav for audio files, .png/.jpg for images |
| "No module named..." errors | Missing dependencies | Run `pip install -r requirements.txt` again |

### General Troubleshooting Steps

1. **Check model downloads**: Ensure all checkpoints were downloaded correctly
2. **Verify GPU availability**: Run `nvidia-smi` to check GPU status
3. **Check available disk space**: Generated files require adequate storage
4. **Restart the application**: Sometimes simply restarting can resolve issues
5. **Check console output**: Look for error messages in the terminal running AudioGPT

Sources: [README.md:12-14](), [download.sh:1-43](), [requirements.txt:1-71]()

## Model Capabilities and Limitations

AudioGPT combines multiple foundation models, each with its own capabilities and limitations:

- **Text-to-Speech**: PortaSpeech model supports English text primarily
- **Text-to-Audio**: Make-An-Audio requires detailed text descriptions for best results
- **Speech Recognition**: Whisper supports multiple languages but works best with clear audio
- **Text-to-Singing**: DiffSinger works with specific notation format (text, notes, durations)
- **Style Transfer TTS**: GenerSpeech requires good quality reference audio

Be aware that some tasks (like GeneFace talking head generation or audio inpainting) require significant computational resources and may run slowly on systems without powerful GPUs.

Sources: [audio-chatgpt.py:140-816](), [README.md:18-57]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for installing AudioGPT, a comprehensive system for audio processing, generation, and analysis. This guide covers the setup of dependencies, downloading required model checkpoints, and verifying the installation. For information about using AudioGPT after installation, refer to [Example Usage](#5.2).

## System Requirements

### Hardware Requirements

- **GPU**: CUDA-compatible GPU with at least 8GB VRAM (16GB+ recommended)
- **RAM**: 16GB+ system RAM
- **Storage**: Minimum 50GB free disk space for model checkpoints and outputs
- **CPU**: Modern multi-core processor

### Software Requirements

- **Operating System**: Linux (recommended), macOS, or Windows with WSL
- **Python**: 3.8 or higher
- **CUDA**: 11.3 (based on PyTorch requirements in [requirements.txt:1]())
- **FFmpeg**: Required for audio/video processing

## Installation Process

### Installation Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Set Up Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Model Checkpoints"]
    D --> E["Configure OpenAI API"]
    E --> F["Verify Installation"]
```

Sources: [README.md:12-14]()

### Step 1: Clone the Repository

```bash
git clone https://github.com/AIGC-Audio/AudioGPT.git
cd AudioGPT
```

### Step 2: Set Up Python Environment

```bash
# Create a virtual environment
python -m venv audiogpt_env
source audiogpt_env/bin/activate  # On Windows: audiogpt_env\Scripts\activate

# Update pip
pip install --upgrade pip
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

The `requirements.txt` file lists all necessary packages. Key dependencies include:

| Category | Key Packages |
|----------|-------------|
| Core ML Frameworks | PyTorch 1.12.1, TorchAudio 0.12.1 |
| Audio Processing | Librosa, SoundFile, PyWorld |
| Language Models | LangChain 0.0.101, OpenAI |
| Speech Processing | Whisper, ESPNet |
| Diffusion Models | Diffusers |
| Web Interface | Gradio |
| Visual Processing | OpenCV, CLIP |

Sources: [requirements.txt:1-71]()

### Step 4: Download Model Checkpoints

AudioGPT requires multiple foundation models for different audio tasks. Run the provided script to download all necessary checkpoints:

```bash
# Make the download script executable
chmod +x download.sh

# Run the download script
./download.sh
```

Sources: [download.sh:1-43]()

#### Model Download Process

```mermaid
flowchart TD
    A["download.sh"] --> B["Create Directories"]
    B --> C["Download Foundation Models"]
    
    subgraph "Created Directories"
        dir1["checkpoints/"]
        dir2["audio/"]
        dir3["image/"]
        dir4["text_to_audio/"]
    end
    
    subgraph "Foundation Models"
        C --> M1["Text-to-Sing Models (DiffSinger, VISinger)"]
        C --> M2["Text-to-Audio Models (Make-An-Audio)"]
        C --> M3["Text-to-Speech Models (PortaSpeech, GenerSpeech)"]
        C --> M4["Speech Recognition (Whisper)"]
        C --> M5["Audio Analysis Models"]
        C --> M6["Mono-to-Binaural (NeuralWarp)"]
        C --> M7["Sound Extraction (LASSNet)"]
    end
```

Sources: [download.sh:1-43](), [audio-chatgpt.py:140-273]()

The download script retrieves the following foundation models:

| Task | Models | Location |
|------|--------|----------|
| Text-to-Sing | DiffSinger, VISinger | checkpoints/0831_opencpop_ds1000/ |
| Text-to-Audio | Make-An-Audio | text_to_audio/Make_An_Audio/useful_ckpts/ |
| Text-to-Speech | PortaSpeech, GenerSpeech | checkpoints/ps_adv_baseline/, checkpoints/GenerSpeech/ |
| Speech Recognition | Whisper | (Downloaded on first run) |
| Audio Analysis | Audio detection models | audio_detection/audio_infer/useful_ckpts/ |
| Mono-to-Binaural | NeuralWarp | mono2binaural/useful_ckpts/m2b/ |
| Sound Extraction | LASSNet | sound_extraction/useful_ckpts/ |

Sources: [download.sh:5-43]()

### Step 5: Configure OpenAI API (Required)

AudioGPT uses the OpenAI API through LangChain for its agent functionality. Set up your API key:

```bash
# Set your OpenAI API key
export OPENAI_API_KEY=your_api_key_here

# For Windows PowerShell
$env:OPENAI_API_KEY="your_api_key_here"
```

Sources: [audio-chatgpt.py:13-16]()

## AudioGPT Component Architecture

After installation, AudioGPT's components are organized as follows:

```mermaid
graph TD
    AudioChatGPT["audio-chatgpt.py"] --> LangChain["LangChain Agent"]
    LangChain --> Tools["Audio Processing Tools"]
    
    subgraph "Audio Tools"
        Tools --> TTS["TTS (Text-to-Speech)"]
        Tools --> T2A["T2A (Text-to-Audio)"]
        Tools --> T2S["T2S (Text-to-Singing)"]
        Tools --> ASR["ASR (Speech Recognition)"]
        Tools --> A2T["A2T (Audio-to-Text)"]
        Tools --> SoundDetection["SoundDetection"]
        Tools --> TargetSoundDetection["TargetSoundDetection"]
        Tools --> SoundExtraction["SoundExtraction"]
        Tools --> Binaural["Binaural (Mono-to-Binaural)"]
        Tools --> Inpaint["Inpaint (Audio Inpainting)"]
        Tools --> I2A["I2A (Image-to-Audio)"]
        Tools --> T2I["T2I (Text-to-Image)"]
        Tools --> GeneFace["GeneFace (Audio to Talking Head)"]
    end
    
    subgraph "Model Files"
        ModelFiles["Downloaded Checkpoints"] --> TTS
        ModelFiles --> T2A
        ModelFiles --> T2S
        ModelFiles --> SoundDetection
        ModelFiles --> TargetSoundDetection
        ModelFiles --> SoundExtraction
        ModelFiles --> Binaural
        ModelFiles --> Inpaint
    end
```

Sources: [audio-chatgpt.py:104-773]()

## Directory Structure

The installation creates the following directory structure:

```
AudioGPT/
├── checkpoints/       # Foundation model weights
├── audio/             # Audio output files (created at runtime)
├── image/             # Image output files (created at runtime)
├── text_to_audio/     # Text-to-audio models and utilities
├── audio_detection/   # Sound detection models
├── mono2binaural/     # Mono-to-binaural conversion models
└── sound_extraction/  # Sound extraction models
```

Sources: [download.sh:1-4](), [.gitignore:38]()

## OS-Specific Notes

### Windows

For Windows users:
1. We recommend using Windows Subsystem for Linux (WSL) with Ubuntu
2. If using Windows directly, modify paths in scripts accordingly
3. Use `py -m venv` instead of `python -m venv` for virtual environments

### macOS

For macOS users:
1. Install required system packages: `brew install ffmpeg`
2. Some packages may require additional compiler tools: `xcode-select --install`

## Verifying Installation

To verify that AudioGPT is installed correctly:

```bash
python audio-chatgpt.py
```

This starts the Gradio web interface. The system will initialize all models, which may take several minutes. Successful initialization shows messages like:

```
Initializing Make-An-Audio to cuda
Initializing PortaSpeech to cuda
Initializing DiffSinger to cuda
...
```

Sources: [audio-chatgpt.py:142](), [audio-chatgpt.py:276](), [audio-chatgpt.py:298]()

## Troubleshooting

### Common Issues

#### CUDA-related Errors

**Issue**: `RuntimeError: CUDA error: CUBLAS_STATUS_ALLOC_FAILED`  
**Solution**: Your GPU may not have enough memory. Close other applications or reduce batch sizes.

#### Missing Model Files

**Issue**: `FileNotFoundError: [Errno 2] No such file or directory: 'checkpoints/...'`  
**Solution**: The model checkpoints were not downloaded correctly. Try running the download script again.

#### OpenAI API Key Issues

**Issue**: `openai.error.AuthenticationError: No API key provided`  
**Solution**: Make sure you've set the `OPENAI_API_KEY` environment variable correctly.

#### Python Package Conflicts

**Issue**: Dependency conflicts when installing requirements  
**Solution**: 
1. Create a fresh virtual environment
2. Install PyTorch separately following instructions from the PyTorch website
3. Install remaining packages with `pip install -r requirements.txt`

Sources: [requirements.txt:1-71](), [audio-chatgpt.py:13-16]()

## Additional Resources

For information on using AudioGPT after installation, see [Example Usage](#5.2).
For understanding the system architecture, refer to [System Architecture](#2).

---

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/2bf90e35.wav](assets/2bf90e35.wav)
- [assets/5d67d1b9.wav](assets/5d67d1b9.wav)
- [assets/7cb0d24f.wav](assets/7cb0d24f.wav)
- [assets/README.md](assets/README.md)
- [assets/Track 4.wav](assets/Track 4.wav)
- [assets/a-group-of-sheep-are-baaing.wav](assets/a-group-of-sheep-are-baaing.wav)
- [assets/a2i.png](assets/a2i.png)
- [assets/asr.png](assets/asr.png)
- [assets/b973e878.wav](assets/b973e878.wav)
- [assets/detection.png](assets/detection.png)
- [assets/drums-and-music-playing-with-a-man-speaking.wav](assets/drums-and-music-playing-with-a-man-speaking.wav)
- [assets/fd5cf55e.wav](assets/fd5cf55e.wav)
- [assets/i2a-1.png](assets/i2a-1.png)
- [assets/i2a-2.png](assets/i2a-2.png)
- [assets/inpaint-1.png](assets/inpaint-1.png)
- [assets/inpaint-2.png](assets/inpaint-2.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/t2a.png](assets/t2a.png)
- [assets/t2i.png](assets/t2i.png)
- [assets/t2s.png](assets/t2s.png)
- [assets/tsd.png](assets/tsd.png)
- [assets/tts.png](assets/tts.png)

</details>



This page provides practical examples for using AudioGPT across its various audio processing capabilities. It demonstrates how to interact with the system to perform tasks such as speech synthesis, audio generation, sound analysis, and cross-modal conversions. For installation instructions, see [Installation](#5.1).

## Interaction Patterns

AudioGPT provides a chat interface powered by a Langchain agent that selects appropriate tools based on your requests. The typical interaction flow is illustrated below:

```mermaid
graph TD
    User["User"] -- "Text Prompt" --> GradioUI["Gradio UI"]
    User -- "Upload Audio/Image" --> GradioUI
    GradioUI -- "Forward Request" --> LangchainAgent["Langchain Agent"]
    LangchainAgent -- "Select Tool" --> Tools["Audio Processing Tool"]
    Tools -- "Generate Output" --> OutputFiles["Output Files (.wav, text)"]
    OutputFiles --> LangchainAgent
    LangchainAgent --> GradioUI
    GradioUI --> User
```

Sources: assets/README.md

There are four main patterns for interacting with AudioGPT:

| Interaction Type | Description | Examples |
|------------------|-------------|----------|
| Text-only | Provide only a text prompt | Text-to-Speech, Text-to-Audio |
| Audio Upload | Upload audio with a text prompt | Speech Recognition, Sound Detection |
| Image Upload | Upload image with a text prompt | Image-to-Audio |
| Advanced Parameters | Provide specific technical parameters | Text-to-Singing, Style Transfer TTS |

## Speech Processing Examples

### Text-to-Speech (TTS)

Convert plain text to a spoken voice output.

**Example prompt:**
```
Generate a speech with text "here we go"
```

**Output:**
An audio file containing the synthesized speech. The system handles the text processing, mel-spectrogram generation, and vocoding as shown in the sequence diagram:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Gradio UI" as UI
    participant "Langchain Agent" as Agent
    participant "TTS_Tool" as TTS
    participant "PortaSpeech" as PortaSpeech
    participant "BigVGAN Vocoder" as BigVGAN
    
    User->>UI: "Generate a speech with text 'here we go'"
    UI->>Agent: Forward request
    Agent->>TTS: Select TTS tool
    TTS->>PortaSpeech: Process text
    PortaSpeech->>PortaSpeech: Generate mel-spectrogram
    PortaSpeech->>BigVGAN: Convert to waveform
    BigVGAN->>TTS: Return audio
    TTS->>Agent: Return file path
    Agent->>UI: Format response
    UI->>User: Display audio player
```

Sources: assets/README.md, assets/fd5cf55e.wav, assets/tts.png

### Style Transfer Text-to-Speech

Generate speech that mimics the voice characteristics of a reference audio sample.

**Example prompt:**
```
Speak using the voice of this audio. The text is "here we go".
```
(Upload a .wav file containing the reference voice)

Sources: assets/README.md, assets/style_transfer_tts.png

### Speech Recognition (ASR)

Transcribe spoken content from audio to text.

**Example prompt:**
```
Generate the text of this speech
```
(Upload a .wav file containing speech)

The system uses the Whisper model to transcribe the audio and returns the text.

Sources: assets/README.md, assets/Track 4.wav, assets/asr.png

### Mono to Binaural Audio

Transform mono audio into binaural audio with spatial characteristics.

**Example prompt:**
```
Transfer the mono speech to a binaural one audio.
```
(Upload a .wav file)

Sources: assets/README.md, assets/m2b.png

## Audio Generation Examples

### Text-to-Audio

Generate non-speech audio based on a text description.

**Example prompt:**
```
Generate an audio of a piano playing
```

The system uses the Make-An-Audio model to generate the audio based on the text description.

Sources: assets/README.md, assets/b973e878.wav, assets/t2a.png

### Audio Inpainting

Fill in missing or masked portions of audio.

**Example prompt:**
```
I want to inpaint this audio.
```
(Upload a .wav file)

After uploading, you can specify which parts of the audio to inpaint by pressing the "Predict Masked Place" button.

Sources: assets/README.md, assets/inpaint-1.png, assets/inpaint-2.png

## Audio Analysis Examples

### Audio-to-Text

Generate a text description of an audio sample.

**Example prompt:**
```
Please tell me the text description of this audio.
```
(Upload a .wav file, e.g., sheep baaing sounds)

**Output:**
A text description of the audio content and events.

Sources: assets/README.md, assets/a-group-of-sheep-are-baaing.wav, assets/a2i.png

### Sound Detection

Identify various sound events present in an audio clip.

**Example prompt:**
```
What events does this audio include?
```
(Upload a .wav file)

**Output:**
A list of detected sound events with their timestamps.

Sources: assets/README.md, assets/mix.wav, assets/detection.png

### Target Sound Detection

Detect specific sounds mentioned in your description.

**Example prompt:**
```
Please help me detect the target sound in the audio based on description: "I want to detect Applause event"
```
(Upload a .wav file)

The system will specifically look for the described sound event.

Sources: assets/README.md, assets/tsd.png

### Sound Extraction

Extract specific sounds from an audio clip based on your description.

**Example prompt:**
```
Please help me extract the sound events from the audio based on the description: "a person shouts nearby and then emergency vehicle sirens sounds"
```
(Upload a .wav file)

The system will isolate and extract the described sounds from the audio.

Sources: assets/README.md, assets/sound_extraction.png

## Cross-Modal Examples

### Image-to-Audio

Generate audio that represents or is associated with the content of an image.

**Example prompt:**
```
Generate the audio of this image
```
(Upload an image file)

The system analyzes the image content and generates representative audio.

Sources: assets/README.md, assets/5d67d1b9.wav, assets/i2a-2.png

### Text-to-Singing

Generate singing voice from lyrics, musical notes, and duration specifications.

**Example prompt:**
```
Please generate a piece of singing voice. Text sequence is 小酒窝长睫毛AP是你最美的记号. Note sequence is C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4. Note duration sequence is 0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340.
```

The system uses DiffSinger/VISinger models to synthesize a singing voice that follows the specified notes and durations for the given lyrics.

Sources: assets/README.md, assets/2bf90e35.wav, assets/t2s.png

## Tool and Model Relationships

The following diagram illustrates how different user requests map to the underlying tools and foundation models in AudioGPT:

```mermaid
graph TD
    subgraph "User Requests"
        TTS["Text-to-Speech Request"]
        STTS["Style Transfer TTS Request"]
        ASR["Speech Recognition Request"]
        T2A["Text-to-Audio Request"]
        AInp["Audio Inpainting Request"]
        A2T["Audio-to-Text Request"]
        SD["Sound Detection Request"]
        TSD["Target Sound Detection Request"]
        SE["Sound Extraction Request"]
        I2A["Image-to-Audio Request"]
        T2S["Text-to-Singing Request"]
        M2B["Mono-to-Binaural Request"]
    end
    
    subgraph "AudioGPT Tools"
        TTSTool["TTS_Tool"]
        STTSTool["StyleTransferTTS_Tool"]
        ASRTool["ASR_Tool"]
        T2ATool["T2A_Tool"]
        AInpTool["AudioInpainting_Tool"]
        A2TTool["A2T_Tool"]
        SDTool["SoundDetection_Tool"]
        TSDTool["TargetSoundDetection_Tool"]
        SETool["SoundExtraction_Tool"]
        I2ATool["I2A_Tool"]
        T2STool["T2Sing_Tool"]
        M2BTool["MonoBinaural_Tool"]
    end
    
    subgraph "Foundation Models"
        PortaSpeech["PortaSpeech"]
        Whisper["OpenAI Whisper"]
        MakeAnAudio["Make-An-Audio"]
        DiffSinger["DiffSinger/VISinger"]
        BigVGAN["BigVGAN Vocoder"]
        CLIP["CLIP"]
    end
    
    TTS --> TTSTool
    STTS --> STTSTool
    ASR --> ASRTool
    T2A --> T2ATool
    AInp --> AInpTool
    A2T --> A2TTool
    SD --> SDTool
    TSD --> TSDTool
    SE --> SETool
    I2A --> I2ATool
    T2S --> T2STool
    M2B --> M2BTool
    
    TTSTool --> PortaSpeech
    STTSTool --> PortaSpeech
    ASRTool --> Whisper
    T2ATool --> MakeAnAudio
    T2STool --> DiffSinger
    TSDTool --> CLIP
    
    PortaSpeech --> BigVGAN
    MakeAnAudio --> BigVGAN
    DiffSinger --> BigVGAN
```

Sources: assets/README.md

## Usage Summary Table

The following table summarizes the different tasks, their required inputs, and outputs:

| Task | Tool Class | Input Requirements | Output Format | Foundation Model |
|------|------------|-------------------|---------------|------------------|
| Text-to-Speech | TTS_Tool | Text prompt | Audio (.wav) | PortaSpeech + BigVGAN |
| Style Transfer TTS | StyleTransferTTS_Tool | Text prompt + Reference audio | Audio (.wav) | PortaSpeech (adapted) |
| Speech Recognition | ASR_Tool | Audio file | Text | OpenAI Whisper |
| Text-to-Audio | T2A_Tool | Text description | Audio (.wav) | Make-An-Audio + BigVGAN |
| Audio Inpainting | AudioInpainting_Tool | Audio file + Mask selection | Audio (.wav) | Audio inpainting model |
| Audio-to-Text | A2T_Tool | Audio file | Text description | Audio captioning model |
| Sound Detection | SoundDetection_Tool | Audio file | List of events | Sound event detection model |
| Target Sound Detection | TargetSoundDetection_Tool | Audio file + Target description | Detected events | Target sound detection + CLIP |
| Sound Extraction | SoundExtraction_Tool | Audio file + Sound description | Extracted audio (.wav) | Sound separation model |
| Image-to-Audio | I2A_Tool | Image file | Audio (.wav) | Image-to-audio model |
| Text-to-Singing | T2Sing_Tool | Lyrics + Notes + Durations | Singing voice (.wav) | DiffSinger/VISinger + BigVGAN |
| Mono to Binaural | MonoBinaural_Tool | Mono audio file | Binaural audio (.wav) | Mono-to-binaural model |

Sources: assets/README.md

This overview covers the main usage examples for AudioGPT. Each tool can be accessed through natural language prompts in the chat interface, with the system automatically selecting the appropriate tool based on your request.