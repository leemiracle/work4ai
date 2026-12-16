<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/clone-voice · page 4 Configuration · fetched 2026-11-12 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env
- README.md
- clone/cfg.py
- clone/character.json
- runapp.bat

</details>



This page documents the configuration options available in the Clone Voice system and explains how they affect system behavior. Clone Voice uses a combination of environment variables, configuration files, and directory structures to control its operation. For information about model management, see [Model Management](#4.2).

## Environment Variables

The primary configuration file is `.env` located in the root directory, which contains essential environment variables that control core system behaviors:

| Variable | Description | Default | Possible Values |
|----------|-------------|---------|----------------|
| `HTTP_PROXY` | Proxy server for downloading models | Empty | `http://address:port` |
| `WEB_ADDRESS` | Web interface address and port | `127.0.0.1:9988` | Any valid address:port |
| `ENABLE_STS` | Enable/disable speech-to-speech functionality | `0` (disabled) | `0` (disabled), `1` (enabled) |
| `DEVICE` | Hardware acceleration setting | `CUDA` | `CUDA` (for GPU), any other value for CPU |

```mermaid
flowchart TD
    subgraph "Environment Variables (.env file)"
        HTTP_PROXY["HTTP_PROXY"]
        WEB_ADDRESS["WEB_ADDRESS"]
        ENABLE_STS["ENABLE_STS"]
        DEVICE["DEVICE"]
    end
    
    subgraph "System Components"
        setorget_proxy["setorget_proxy() function"]
        Flask["Flask web server"]
        q_sts["q_sts queue"]
        device["device variable"]
    end
    
    HTTP_PROXY --> setorget_proxy
    WEB_ADDRESS --> Flask
    ENABLE_STS --> q_sts
    DEVICE --> device
```

Sources: [.env:1-4](), [clone/cfg.py:9-11](), [clone/cfg.py:24-30](), [clone/cfg.py:77]()

## Directory Configuration

The system uses several directories for storing voice samples, TTS outputs, and models, configured in `clone/cfg.py`:

| Directory | Purpose | Variable Name | 
|-----------|---------|---------------|
| `static/voicelist` | Voice samples storage | `VOICE_DIR` |
| `static/ttslist` | TTS output files | `TTS_DIR` |
| `static/tmp` | Temporary files | `TMP_DIR` |
| `tts/mymodels` | Custom trained models | `MYMODEL_DIR` |

```mermaid
flowchart TD
    ROOT_DIR["ROOT_DIR (current working directory)"]
    ROOT_DIR --> Static["static/"]
    ROOT_DIR --> TTS["tts/"]
    
    Static --> VOICE_DIR["voicelist/ (VOICE_DIR)"]
    Static --> TTS_DIR["ttslist/ (TTS_DIR)"]
    Static --> TMP_DIR["tmp/ (TMP_DIR)"]
    
    TTS --> XTTS_MODEL["xtts_models--multilingual--multi-dataset--xtts_v2/"]
    TTS --> VOICE_MODEL["voice_conversion_models--multilingual--vctk--freevc24/"]
    TTS --> MYMODEL_DIR["mymodels/ (MYMODEL_DIR)"]
    
    VOICE_DIR -->|"Stores"| VoiceSamples["Voice sample files (.wav, .mp3, .flac)"]
    TTS_DIR -->|"Stores"| TTSOutput["Generated audio files"]
    TMP_DIR -->|"Stores"| TempFiles["Temporary processing files"]
    MYMODEL_DIR -->|"Contains"| MYMODEL_OBJS["Custom trained models"]
```

Sources: [clone/cfg.py:12-13](), [clone/cfg.py:34-38](), [clone/cfg.py:70-72]()

## Character Limits Configuration

The system has character limits for different languages defined in `clone/character.json`. These limits determine the maximum length of text that can be processed in a single segment for each language:

| Language | Character Limit |
|----------|-----------------|
| English (en) | 250 |
| German (de) | 253 |
| French (fr) | 273 |
| Spanish (es) | 239 |
| Chinese (zh) | 82 |
| Japanese (ja) | 71 |
| Korean (ko) | 95 |
| Russian (ru) | 182 |

If your text exceeds these limits, you'll receive an error message like:
```
The text length exceeds the character limit of 182/82 for language
```

You can modify these limits by editing the `clone/character.json` file.

Sources: [clone/character.json:1-18](), [README.md:140-142]()

## Processing Queue Configuration

The system uses multiple queues for task processing, configured in `clone/cfg.py`:

| Queue | Variable Name | Purpose | Configuration |
|-------|---------------|---------|---------------|
| Text-to-speech queue | `q` | Holds TTS tasks | Maximum size: 2000 |
| Speech-to-speech queue | `q_sts` | Holds STS tasks | Maximum size: 2000 |
| TTS results dictionary | `global_tts_result` | Stores TTS results | Dictionary |
| STS results dictionary | `global_sts_result` | Stores STS results | Dictionary |

```mermaid
flowchart TD
    subgraph "Task Queuing System"
        q["q (TTS queue)"]
        q_sts["q_sts (STS queue)"]
        global_tts_result["global_tts_result dictionary"]
        global_sts_result["global_sts_result dictionary"]
        exit_event["exit_event (Threading.Event)"]
    end
    
    subgraph "User Interface"
        WebUI["Web Interface"]
    end
    
    subgraph "Processing"
        TTSThread["TTS Worker Thread"]
        STSThread["STS Worker Thread"]
    end
    
    WebUI -->|"Add TTS task"| q
    WebUI -->|"Add STS task"| q_sts
    
    q -->|"Process task"| TTSThread
    q_sts -->|"Process task"| STSThread
    
    TTSThread -->|"Store result"| global_tts_result
    STSThread -->|"Store result"| global_sts_result
    
    exit_event -->|"Signal shutdown"| TTSThread
    exit_event -->|"Signal shutdown"| STSThread
```

Sources: [clone/cfg.py:78-85]()

## Model Existence Detection

The system checks for the existence of required models on startup and sets configuration flags:

```mermaid
flowchart TD
    Start["System Startup"]
    
    Start --> CheckTTSModel["Check if TTS model exists
    os.path.exists(ROOT_DIR/tts/tts_models--multilingual--multi-dataset--xtts_v2/model.pth)"]
    
    Start --> CheckSTSModel["Check if STS model exists
    os.path.exists(ROOT_DIR/tts/voice_conversion_models--multilingual--vctk--freevc24/model.pth)"]
    
    CheckTTSModel --> TTSExists{"Model exists?"}
    CheckSTSModel --> STSExists{"Model exists?"}
    
    TTSExists -->|"Yes"| SetTTSTrue["TEXT_MODEL_EXITS = True"]
    TTSExists -->|"No"| SetTTSFalse["TEXT_MODEL_EXITS = False"]
    
    STSExists -->|"Yes"| SetSTSTrue["VOICE_MODEL_EXITS = True"]
    STSExists -->|"No"| SetSTSFalse["VOICE_MODEL_EXITS = False"]
```

Sources: [clone/cfg.py:40-48]()

## Hardware Acceleration Configuration

The system determines whether to use GPU acceleration based on the `DEVICE` environment variable and CUDA availability:

```mermaid
flowchart TD
    Start["Determine device for processing"]
    
    Start --> DeviceCheck{"DEVICE env var == 'CUDA'?"}
    DeviceCheck -->|"Yes"| CUDACheck{"torch.cuda.is_available()?"}
    DeviceCheck -->|"No"| SetCPU["device = 'cpu'"]
    
    CUDACheck -->|"Yes"| SetCUDA["device = 'cuda'"]
    CUDACheck -->|"No"| SetCPU
```

This configuration is crucial for performance, as GPU acceleration can significantly speed up processing.

Sources: [clone/cfg.py:77]()

## Proxy Configuration

For users behind firewalls or in regions with limited access to model repositories, the proxy configuration is essential:

```mermaid
flowchart TD
    Start["Configure proxy with setorget_proxy()"]
    
    Start --> CheckProxy{"HTTP_PROXY set in environment?"}
    
    CheckProxy -->|"Yes"| SetProxyVars["Set:
    AIOHTTP_PROXY
    HTTPS_PROXY"]
    
    CheckProxy -->|"No"| NoProxy["Return None"]
    
    SetProxyVars --> ReturnProxy["Return proxy address"]
```

Without proper proxy configuration, users in certain regions may be unable to download models from Hugging Face or GitHub.

Sources: [clone/cfg.py:24-30](), [README.md:0-14](), [README.md:63]()

## Language Settings

The system automatically detects the system language and sets the interface language based on locale settings:

```python
LANG = "en" if locale.getdefaultlocale()[0].split('_')[0].lower() != 'zh' else "zh"
```

This affects the language of system messages and the web interface.

Sources: [clone/cfg.py:16](), [clone/cfg.py:91-134]()

## Custom Model Configuration

Custom models are detected and registered during system initialization:

```mermaid
flowchart TD
    Start["Custom model initialization"]
    
    Start --> CheckDir["Check if MYMODEL_DIR exists"]
    
    CheckDir -->|"No"| ReturnEmpty["Return empty dict"]
    CheckDir -->|"Yes"| ListDir["List directories in MYMODEL_DIR"]
    
    ListDir --> ScanModels["For each directory in MYMODEL_DIR"]
    
    ScanModels --> CheckName{"Directory name matches pattern?"}
    ScanModels --> NextDir["Next directory"]
    
    CheckName -->|"No"| NextDir
    
    CheckName -->|"Yes"| CheckExists{"model.pth exists?"}
    
    CheckExists -->|"No"| NextDir
    CheckExists -->|"Yes"| AddToDict["Add to MYMODEL_OBJS dictionary"]
    
    AddToDict --> NextDir
```

The `get_models()` function scans the `MYMODEL_DIR` directory for valid models and registers them in the `MYMODEL_OBJS` dictionary.

Sources: [clone/cfg.py:57-67](), [clone/cfg.py:70-72]()

## Configuration Troubleshooting

### Common Issues

1. **Model Download Failures**
   - Ensure `HTTP_PROXY` is properly set in `.env` file
   - For source code deployment, global proxy must be configured
   - Check connection to Hugging Face and GitHub

2. **Speech-to-Speech Functionality Not Working**
   - Verify that `ENABLE_STS=1` is set in `.env`
   - Check if the STS model exists in the correct location
   - For missing models, download from the release page mentioned in the README

3. **Character Limit Errors**
   - Break text into smaller segments using periods
   - Edit `clone/character.json` to increase limits for specific languages

4. **CUDA Acceleration Not Working**
   - Ensure `DEVICE=CUDA` is set in `.env`
   - Verify CUDA is properly installed
   - Check NVIDIA drivers are up to date
   - For source code deployment, install the CUDA-enabled PyTorch version

Sources: [README.md:109-146](), [README.md:150-164]()

## Overall Configuration Flow

This diagram illustrates how configuration settings are loaded and applied during system startup:

```mermaid
sequenceDiagram
    participant ENV as .env file
    participant CFG as clone/cfg.py
    participant APP as app.py
    participant TTS as TTS System
    participant STS as STS System
    
    Note over ENV,APP: System Initialization
    
    APP->>CFG: Import configuration
    CFG->>ENV: load_dotenv()
    ENV-->>CFG: Environment variables
    
    CFG->>CFG: Set ROOT_DIR
    CFG->>CFG: Determine LANG
    CFG->>CFG: Setup directory paths
    
    CFG->>CFG: Check model existence
    CFG->>CFG: Configure device (CPU/CUDA)
    CFG->>CFG: Setup processing queues
    
    CFG-->>APP: Return configuration
    
    APP->>TTS: Initialize TTS thread if TEXT_MODEL_EXITS
    APP->>STS: Initialize STS thread if VOICE_MODEL_EXITS and ENABLE_STS=1
    
    Note over ENV,APP: System Ready
```

Sources: [clone/cfg.py:1-135](), [README.md:62-85]()

## Changing Configuration

To modify the system configuration:

1. **For environment variables**: Edit the `.env` file in the root directory
2. **For character limits**: Edit `clone/character.json`
3. **For custom model settings**: Place trained models in the `tts/mymodels` directory
4. **For training parameters**: Edit `param.json` before running training

After changing configuration files, restart the application for changes to take effect.

Sources: [README.md:140-142](), [README.md:62-87]()

---

