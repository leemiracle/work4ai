<!-- source: DeepWiki mcp.deepwiki.com · repo DrewThomasson/ebook2audiobook · page 3 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_manager.py
- lib/conf.py

</details>



The ebook2audiobook system provides two primary user interfaces for converting ebooks to audiobooks: a **Command-Line Interface (CLI)** for automated and batch processing, and a **Web Interface** built with Gradio for interactive, visual operation. Both interfaces interact with the same core conversion pipeline but differ in their interaction patterns, input methods, and progress reporting mechanisms.

This page covers the architecture and usage of both interfaces. For information about the underlying conversion process, see [eBook Processing Pipeline](#2.5). For details on deployment and environment setup that affects interface availability, see [Deployment Options](#5).

## Interface Architecture and Mode Selection

The application entry point in `app.py` determines which interface to activate based on command-line arguments. The system supports three execution modes: **Native** (direct Python execution on host OS), **Full Docker** (containerized execution), and can operate in either **GUI** or **Headless** mode within those environments.

### Mode Selection Flow

```mermaid
flowchart TD
    Start["User Execution"]
    EntryCheck{"Entry Method"}
    
    Start --> EntryCheck
    
    EntryCheck -->|"ebook2audiobook.sh/cmd"| ShellScript["Platform Shell Script<br/>ebook2audiobook.sh (Linux/Mac)<br/>ebook2audiobook.cmd (Windows)"]
    EntryCheck -->|"python app.py"| DirectPython["Direct Python Execution<br/>app.py:main()"]
    EntryCheck -->|"docker run"| DockerExec["Docker Container<br/>Passes args to app.py"]
    
    ShellScript --> AppMain["app.py:main()<br/>line 82-354"]
    DirectPython --> AppMain
    DockerExec --> AppMain
    
    AppMain --> ParseArgs["argparse.ArgumentParser<br/>app.py:84-198"]
    
    ParseArgs --> CheckHeadless{"--headless flag?"}
    
    CheckHeadless -->|"No"| GUIMode["GUI Mode<br/>is_gui_process=True<br/>line 316"]
    CheckHeadless -->|"Yes"| HeadlessMode["Headless Mode<br/>is_gui_process=False<br/>line 243"]
    
    GUIMode --> CheckShare{"--share flag?"}
    CheckShare -->|"Yes"| PublicLink["Gradio Public Link<br/>share=True<br/>line 332"]
    CheckShare -->|"No"| LocalLink["Local Interface<br/>share=False<br/>localhost:7860"]
    
    PublicLink --> BuildGradio["lib.gradio.build_interface()<br/>line 322"]
    LocalLink --> BuildGradio
    
    BuildGradio --> LaunchGradio["app.queue().launch()<br/>line 325-334"]
    
    HeadlessMode --> CheckEbookArg{"Input Type"}
    
    CheckEbookArg -->|"--ebook path"| SingleFile["Single File Processing<br/>convert_ebook(args)<br/>line 306"]
    CheckEbookArg -->|"--ebooks_dir path"| BatchFiles["Batch Processing<br/>convert_ebook_batch(args)<br/>line 295"]
    
    SingleFile --> CoreConversion["lib.core Conversion Pipeline"]
    BatchFiles --> CoreConversion
    
    style AppMain fill:#fff3cd
    style BuildGradio fill:#d1ecf1
    style CoreConversion fill:#d4edda
```

**Sources:** [app.py:82-354](), [README.md:183-366]()

### Entry Point Resolution

The system provides three platform-specific entry points that all converge on `app.py:main()`:

| Entry Method | Platform | Script Location | Mode Support |
|-------------|----------|-----------------|--------------|
| Shell Script | Linux/macOS | `ebook2audiobook.sh` | Native: GUI + Headless |
| Batch Script | Windows | `ebook2audiobook.cmd` | Native: GUI + Headless |
| Direct Python | All | `python app.py` | Native: GUI + Headless |
| Docker | All | `docker run ... ebook2audiobook:*` | Docker: GUI + Headless |

The `--script_mode` argument (hidden from users) distinguishes between `NATIVE` and `FULL_DOCKER` execution contexts. In native mode, hardware detection and PyTorch installation occur automatically [app.py:228-236](). In Docker mode, the environment is pre-configured during image build.

**Port Conflict Detection:** Before launching the GUI, the system checks if port 7860 is already in use using `is_port_in_use()` [app.py:58-60](). If occupied, execution terminates with an error [app.py:216-219](), preventing multiple interface instances from conflicting.

**Sources:** [app.py:27-60](), [app.py:208-236](), [README.md:145-177]()

## Command-Line Interface (Headless Mode)

The headless CLI enables scriptable, non-interactive conversion of ebooks to audiobooks. It operates without a graphical interface and is designed for automation, batch processing, and server deployments.

### Activation and Core Arguments

Headless mode is activated by the `--headless` flag [app.py:157](). Once activated, the system requires either `--ebook` for single-file conversion or `--ebooks_dir` for batch processing, but not both [app.py:269-273]().

```mermaid
flowchart LR
    subgraph "Required Arguments"
        Headless["--headless<br/>Activates CLI mode"]
        EbookPath["--ebook PATH<br/>Single file input"]
        EbooksDir["--ebooks_dir PATH<br/>Batch directory input"]
    end
    
    subgraph "Optional Core Arguments"
        Language["--language CODE<br/>ISO-639-1/3 code<br/>default: eng"]
        Voice["--voice PATH<br/>Voice cloning file<br/>default: builtin"]
        Device["--device TYPE<br/>CPU|CUDA|MPS|ROCM|XPU<br/>default: CPU"]
        Engine["--tts_engine NAME<br/>XTTSv2|BARK|VITS|etc<br/>default: language-dependent"]
    end
    
    subgraph "Optional Model Arguments"
        CustomModel["--custom_model PATH<br/>Custom model ZIP"]
        FineTuned["--fine_tuned NAME<br/>Preset model name"]
    end
    
    subgraph "Optional Output Arguments"
        OutputFormat["--output_format EXT<br/>m4b|mp3|wav|etc<br/>default: m4b"]
        OutputChannel["--output_channel TYPE<br/>mono|stereo<br/>default: mono"]
        OutputDir["--output_dir PATH<br/>Output directory<br/>default: audiobooks/cli"]
    end
    
    Headless --> EbookPath
    Headless --> EbooksDir
    
    EbookPath --> Language
    EbooksDir --> Language
    
    Language --> Voice
    Voice --> Device
    Device --> Engine
    
    Engine --> CustomModel
    Engine --> FineTuned
    
    CustomModel --> OutputFormat
    FineTuned --> OutputFormat
    OutputFormat --> OutputChannel
    OutputChannel --> OutputDir
```

**Sources:** [app.py:156-196](), [README.md:232-314]()

### Argument Processing and Validation

When headless mode is activated, `app.py` performs extensive argument validation and transformation [app.py:242-314]():

1. **Mode Flags:** Sets `is_gui_process=False` and `chapters_preview=False` [app.py:243-244]()
2. **Path Resolution:** Converts relative paths to absolute paths for `--ebook`, `--voice`, `--custom_model`, and `--ebooks_dir` [app.py:274-289]()
3. **Device Mapping:** Translates device strings to internal processor names via `devices` dictionary [app.py:247]()
4. **Engine Resolution:** Maps engine names from both keys and values of `TTS_ENGINES` [app.py:248]()
5. **Output Directory:** Defaults to `audiobooks_cli_dir` if not specified [app.py:246]()
6. **Engine Parameters:** Renames engine-specific arguments (e.g., `--temperature` → `xtts_temperature`) [app.py:251-267]()

**Mutual Exclusion Enforcement:** The system prevents simultaneous use of `--ebook` and `--ebooks_dir` [app.py:269-273]():

```python
if args['ebook'] and args['ebooks_dir']:
    error = 'Error: You cannot specify both --ebook and --ebooks_dir in headless mode.'
    print(error)
    sys.exit(1)
```

**Sources:** [app.py:242-314]()

### Single File vs Batch Processing

#### Single File Processing

When `--ebook` is provided, the system validates the file path and invokes `convert_ebook()` [app.py:300-310]():

```mermaid
sequenceDiagram
    participant CLI as CLI Arguments
    participant Validate as Path Validation<br/>app.py:301-305
    participant Convert as convert_ebook()<br/>lib.core
    participant Output as Output Handler
    
    CLI->>Validate: --ebook "/path/file.epub"
    Validate->>Validate: os.path.abspath()
    Validate->>Validate: os.path.exists()
    
    alt File Not Found
        Validate->>CLI: Error: File does not exist<br/>sys.exit(1)
    end
    
    Validate->>Convert: convert_ebook(args)
    Convert->>Convert: Process ebook pipeline
    Convert->>Output: progress_status, passed
    
    alt Conversion Failed
        Output->>CLI: Error: Conversion failed<br/>sys.exit(1)
    else Success
        Output->>CLI: Exit 0
    end
```

**Sources:** [app.py:300-310]()

#### Batch Processing

When `--ebooks_dir` is provided, the system scans for all supported ebook formats and processes them sequentially [app.py:284-299]():

```python
args['ebook_list'] = []
for file in os.listdir(args['ebooks_dir']):
    if any(file.endswith(ext) for ext in ebook_formats):
        full_path = os.path.abspath(os.path.join(args['ebooks_dir'], file))
        args['ebook_list'].append(full_path)
progress_status, passed = c.convert_ebook_batch(args)
```

The `ebook_formats` list supports 23 file types [lib/conf.py:172-176]():
- Document formats: `.epub`, `.mobi`, `.azw3`, `.fb2`, `.pdf`, `.txt`, `.rtf`, `.doc`, `.docx`, `.html`, `.odt`
- Image formats: `.tiff`, `.tif`, `.png`, `.jpg`, `.jpeg`, `.bmp` (processed via OCR)
- Proprietary formats: `.lrf`, `.rb`, `.snb`, `.tcr`, `.azw`

**Sources:** [app.py:284-299](), [lib/conf.py:172-176]()

### Engine-Specific Parameters

The CLI exposes engine-specific tuning parameters that are validated and renamed based on the selected TTS engine:

#### XTTSv2 Parameters

| CLI Argument | Internal Name | Default | Description |
|-------------|---------------|---------|-------------|
| `--temperature` | `xtts_temperature` | 0.75 | Creativity level (higher = more varied) |
| `--length_penalty` | `xtts_length_penalty` | 1.0 | Decoder length penalty |
| `--num_beams` | `xtts_num_beams` | 1 | Beam search width |
| `--repetition_penalty` | `xtts_repetition_penalty` | 5.0 | Anti-repetition strength |
| `--top_k` | `xtts_top_k` | 50 | Top-K sampling |
| `--top_p` | `xtts_top_p` | 0.85 | Top-P (nucleus) sampling |
| `--speed` | `xtts_speed` | 1.0 | Speech speed multiplier |
| `--enable_text_splitting` | `xtts_enable_text_splitting` | False | TTS text splitting |

**Sources:** [app.py:175-191](), [lib/conf_models.py]()

#### BARK Parameters

| CLI Argument | Internal Name | Default | Description |
|-------------|---------------|---------|-------------|
| `--text_temp` | `bark_text_temp` | 0.7 | Text generation temperature |
| `--waveform_temp` | `bark_waveform_temp` | 0.7 | Waveform generation temperature |

**Sources:** [app.py:192-195]()

### Usage Examples from CLI

The README provides comprehensive usage examples [README.md:316-365]():

**Basic Single File Conversion:**
```bash
# Linux/macOS
./ebook2audiobook.sh --headless --ebook '/path/to/book.epub' --language eng

# Windows
ebook2audiobook.cmd --headless --ebook 'C:\path\to\book.epub' --language eng
```

**With Voice Cloning:**
```bash
./ebook2audiobook.sh --headless --ebook book.epub --voice my_voice.mp3 --language eng
```

**Batch Processing:**
```bash
./ebook2audiobook.sh --headless --ebooks_dir './my_ebooks' --language eng
```

**Docker Headless with Volume Mounts:**
```bash
docker run --gpus all --rm -it \
  -v "/host/ebooks:/app/ebooks" \
  -v "/host/output:/app/audiobooks" \
  ebook2audiobook:cu128 \
  --headless --ebook "/app/ebooks/book.pdf" --voice /app/ebooks/voice.mp3
```

**Sources:** [README.md:183-365](), [app.py:86-136]()

### Session Resumption in CLI

The `--session` argument allows resuming interrupted conversions or reusing custom models and voices [app.py:152-153]():

```bash
./ebook2audiobook.sh --headless --session "ba800d22-ee51-11ef-ac34-d4ae52cfd9ce" \
  --ebook book.epub --language eng
```

When a session UUID is provided, the system attempts to restore state from `SessionContext` (see [Session Management](#2.3) for details). This enables:
- Resuming after crashes or interruptions
- Reusing uploaded custom models without re-uploading
- Reusing processed voice files without re-processing

**Sources:** [app.py:152-153](), [app.py:222]()

## Web Interface (Gradio)

The Gradio web interface provides an interactive, visual environment for ebook-to-audiobook conversion. It runs on `localhost:7860` by default and offers real-time progress monitoring, file uploads, parameter configuration, and audiobook playback.

### Interface Launch and Configuration

When not in headless mode, `app.py` imports and launches the Gradio interface [app.py:315-350]():

```mermaid
flowchart TD
    GUIMode["GUI Mode Detection<br/>is_gui_process=True<br/>app.py:316"]
    
    ValidateArgs["Validate Arguments<br/>Only --share allowed<br/>app.py:318-321"]
    
    ImportGradio["Import lib.gradio<br/>build_interface(args)<br/>app.py:322"]
    
    BuildInterface["Build Gradio Components<br/>Returns gr.Blocks app<br/>app.py:323"]
    
    QueueConfig["Configure Queue<br/>concurrency_limit=1<br/>app.py:325-326"]
    
    LaunchConfig["Launch Configuration<br/>app.py:327-334"]
    
    ServerRun["Server Running<br/>http://0.0.0.0:7860"]
    
    GUIMode --> ValidateArgs
    ValidateArgs --> ImportGradio
    ImportGradio --> BuildInterface
    BuildInterface --> QueueConfig
    QueueConfig --> LaunchConfig
    
    LaunchConfig --> ServerParams["Server Parameters:<br/>host=0.0.0.0<br/>port=7860<br/>share=args['share']<br/>max_file_size=6GB"]
    
    ServerParams --> ServerRun
    
    style BuildInterface fill:#d1ecf1
    style ServerRun fill:#d4edda
```

**Launch Parameters** [app.py:327-334]():
- `debug`: Controlled by `GRADIO_DEBUG` environment variable (default: 0)
- `show_error`: Set to `debug_mode` from configuration (default: False)
- `favicon_path`: `'./favicon.ico'`
- `server_name`: `'0.0.0.0'` (all network interfaces)
- `server_port`: `7860`
- `share`: True if `--share` flag provided (generates public URL)
- `max_file_size`: `'6GB'` (configured via `max_upload_size`)

**Concurrency Control:** The interface queue is configured with `default_concurrency_limit=1` [app.py:326](), matching `interface_concurrency_limit` from configuration [lib/conf.py:151](). This prevents multiple simultaneous conversions that could exhaust system resources.

**Sources:** [app.py:315-334](), [lib/conf.py:148-151]()

### Interface Component Architecture

The Gradio interface is constructed by `lib.gradio.build_interface()`, which returns a `gr.Blocks` application. While the complete implementation is in `lib/gradio.py` (not fully provided), the README shows the interface structure [README.md:32-40]():

```mermaid
graph TB
    subgraph "Gradio Interface Components"
        UploadSection["File Upload Section<br/>Ebook upload<br/>Voice upload (optional)<br/>Custom model upload (optional)"]
        
        ConfigSection["Configuration Section<br/>Language selection<br/>TTS engine selection<br/>Device selection<br/>Output format/channel<br/>Engine-specific parameters"]
        
        ActionSection["Action Section<br/>Convert button<br/>Cancel button (X on upload)"]
        
        ProgressSection["Progress Display<br/>Real-time conversion status<br/>Sentence count/progress<br/>Status messages"]
        
        OutputSection["Output Section<br/>Audiobook player<br/>Download button<br/>VTT subtitle download"]
    end
    
    subgraph "Optional Parameter Tabs"
        XTTSParams["XTTS Parameters Tab<br/>temperature, speed<br/>num_beams, penalties"]
        BARKParams["BARK Parameters Tab<br/>text_temp<br/>waveform_temp"]
    end
    
    UploadSection --> ConfigSection
    ConfigSection --> ActionSection
    ActionSection --> ProgressSection
    ProgressSection --> OutputSection
    
    ConfigSection --> XTTSParams
    ConfigSection --> BARKParams
```

**Component Visibility:** Configuration [lib/conf.py:153-158]() controls which interface components are displayed:

```python
interface_component_options = {
    "gr_tab_xtts_params": True,
    "gr_tab_bark_params": True,
    "gr_group_voice_file": True,
    "gr_group_custom_model": True
}
```

These options can be modified to hide advanced parameter tabs for simplified user experiences.

**Sources:** [README.md:32-40](), [lib/conf.py:153-158]()

### File Upload and Validation

The interface accepts three types of file uploads:

1. **Ebook Upload** (required): Supports 23 formats defined in `ebook_formats` [lib/conf.py:172-176]()
2. **Voice Upload** (optional): Supports 16 audio formats defined in `voice_formats` [lib/conf.py:177-180]()
3. **Custom Model Upload** (optional): ZIP file containing model files (structure varies by engine)

**Maximum Upload Size:** Set to `6GB` via `max_upload_size` [lib/conf.py:64](), enforced in launch configuration [app.py:333]().

**Cancellation Mechanism:** Users can cancel running conversions by clicking the [X] button on the ebook upload component [README.md:368](). This sets the `cancellation_requested` flag in the session state, which is polled by the conversion loop.

**Sources:** [lib/conf.py:64,172-180](), [app.py:333](), [README.md:368]()

### Progress Monitoring and Real-Time Updates

The Gradio interface uses multiprocessing queues for real-time progress updates (see [Session Management](#2.3) for implementation details):

```mermaid
sequenceDiagram
    participant User as User Browser
    participant Gradio as Gradio Interface
    participant Core as Conversion Core<br/>lib.core
    participant Queue as Progress Queue<br/>multiprocessing.Queue
    participant Session as SessionContext
    
    User->>Gradio: Click Convert
    Gradio->>Session: Create session UUID
    Gradio->>Queue: Create progress queue
    Gradio->>Core: Start convert_ebook(args)
    
    activate Core
    
    Core->>Session: Update status: "converting"
    Core->>Queue: Enqueue: "Extracting chapters..."
    Queue->>Gradio: Yield progress update
    Gradio->>User: Display: "Extracting chapters..."
    
    loop For each sentence
        Core->>Queue: Enqueue: "Processing X/Y"
        Queue->>Gradio: Yield progress update
        Gradio->>User: Display: "Processing X/Y"
        
        Core->>Session: Check cancellation_requested
        alt Cancellation Requested
            Session-->>Core: cancellation_requested=True
            Core->>Queue: Enqueue: "Cancelled"
            Core->>Core: Clean up and exit
        end
    end
    
    Core->>Queue: Enqueue: "Assembling audiobook..."
    Queue->>Gradio: Yield progress update
    Gradio->>User: Display: "Assembling..."
    
    Core->>Session: Update status: "ready"
    Core->>Queue: Enqueue: Final audiobook path
    deactivate Core
    
    Queue->>Gradio: Final result
    Gradio->>User: Enable download/playback
```

**Progress Message Types:**
- Status updates: "Extracting chapters...", "Converting to EPUB...", "Processing sentences..."
- Sentence progress: "Processing sentence X of Y"
- Completion: Audiobook file path and VTT subtitle path
- Errors: Exception messages with traceback

**Sources:** [Session Management](#2.3), [lib/gradio.py]()

### Session Restoration

The interface supports session restoration, allowing users to reuse previous configurations, custom models, and voice files without re-uploading. This is particularly useful when:
- Re-running the same book with different parameters
- Testing multiple configurations on the same content
- Recovering from browser crashes or network disconnections

The session UUID is managed by `SessionContext` and `SessionTracker` (see [Session Management](#2.3)). Each session maintains:
- Uploaded ebook file
- Processed voice file (after extraction and normalization)
- Extracted custom model files
- User-selected parameters
- Conversion state and progress

**Sources:** [Session Management](#2.3)

### Public Sharing with --share Flag

When the `--share` flag is provided, Gradio creates a publicly accessible URL via Gradio's sharing infrastructure [app.py:332]():

```bash
# Linux/macOS
./ebook2audiobook.sh --share

# Windows
ebook2audiobook.cmd --share

# Direct Python
python app.py --share
```

This generates a temporary URL (e.g., `https://xxxxx.gradio.live`) that:
- Expires after a period of inactivity (controlled by `interface_shared_tmp_expire` = 3 days [lib/conf.py:150]())
- Routes through Gradio's proxy servers
- Allows remote access without port forwarding or VPN setup
- Suitable for demonstrations and remote assistance

**Security Warning:** Public links expose the interface to the internet. Consider authentication mechanisms if deploying production services.

**Sources:** [app.py:332](), [lib/conf.py:150](), [README.md:174-177]()

## Interface Comparison Matrix

| Feature | Command-Line Interface | Web Interface (Gradio) |
|---------|------------------------|------------------------|
| **Activation** | `--headless` flag | Default (no `--headless`) |
| **Input Method** | Command-line arguments | File upload + form fields |
| **Progress Visibility** | Terminal output | Real-time web UI updates |
| **Batch Processing** | Native via `--ebooks_dir` | Manual, one-at-a-time |
| **Session Management** | Optional via `--session` | Automatic per conversion |
| **Cancellation** | SIGINT (Ctrl+C) | UI button (X on upload) |
| **Output Location** | Configurable via `--output_dir` | Fixed: `audiobooks/gui/gradio` |
| **Automation** | Fully scriptable | Manual interaction required |
| **Remote Access** | SSH/Docker required | `--share` for public URL |
| **Concurrent Users** | Multiple processes | Single queue (limit=1) |
| **Parameter Validation** | Immediate on launch | Interactive, per-field |
| **Ideal Use Cases** | CI/CD, batch jobs, servers | Interactive testing, demos |

**Sources:** [app.py:242-350](), [lib/conf.py:148-166]()

## Integration with Core System

Both interfaces share the same underlying conversion infrastructure but differ in their interaction patterns with the core system:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["Command-Line Interface<br/>Headless Mode<br/>app.py:242-314"]
        GUI["Web Interface<br/>Gradio Mode<br/>app.py:315-350"]
    end
    
    subgraph "Session Management Layer"
        SessionCreate["SessionContext Creation<br/>lib.core.SessionContext<br/>app.py:238"]
        SessionTracker["SessionTracker<br/>Prevent Duplicates<br/>app.py:239"]
    end
    
    subgraph "Core Conversion Functions"
        ConvertSingle["convert_ebook(args)<br/>Single file processing"]
        ConvertBatch["convert_ebook_batch(args)<br/>Batch processing"]
    end
    
    subgraph "Progress Reporting"
        ProgressQueue["multiprocessing.Queue<br/>GUI progress updates"]
        TerminalOut["Terminal Output<br/>CLI progress logs"]
    end
    
    subgraph "Output Management"
        CLIOutput["CLI Output Directory<br/>audiobooks/cli<br/>default_output_dir"]
        GUIOutput["GUI Output Directory<br/>audiobooks/gui/gradio<br/>fixed location"]
    end
    
    CLI --> SessionCreate
    GUI --> SessionCreate
    
    SessionCreate --> SessionTracker
    
    CLI --> ConvertSingle
    CLI --> ConvertBatch
    GUI --> ConvertSingle
    
    ConvertSingle --> ProgressQueue
    ConvertBatch --> ProgressQueue
    ConvertSingle --> TerminalOut
    ConvertBatch --> TerminalOut
    
    ProgressQueue --> GUI
    TerminalOut --> CLI
    
    ConvertSingle --> CLIOutput
    ConvertBatch --> CLIOutput
    ConvertSingle --> GUIOutput
    
    style SessionCreate fill:#fff3cd
    style ConvertSingle fill:#d4edda
    style ConvertBatch fill:#d4edda
```

**Key Integration Points:**

1. **Session Initialization** [app.py:238-240](): Both interfaces create or reuse `SessionContext` instances, which store all conversion parameters and state.

2. **Argument Transformation**: CLI arguments are transformed into the same dictionary structure used by GUI form submissions, enabling code reuse.

3. **Progress Reporting**: The conversion core writes to both `multiprocessing.Queue` (for GUI) and direct terminal output (for CLI), allowing simultaneous progress tracking in both modes.

4. **Output Directories**: CLI uses `audiobooks_cli_dir` [lib/conf.py:166]() while GUI uses `audiobooks_gradio_dir` [lib/conf.py:164](), preventing output conflicts between modes.

5. **Device Detection**: In Native mode, hardware detection occurs before either interface launches [app.py:228-236](), ensuring consistent device availability across modes.

**Sources:** [app.py:228-350](), [lib/conf.py:164-166]()

---

