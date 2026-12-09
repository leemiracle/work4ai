<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 14 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/gui.md](docs/gui.md)
- [gui/tutorial_screenshot.jpg](gui/tutorial_screenshot.jpg)
- [gui/wx_msst_screen.png](gui/wx_msst_screen.png)

</details>



This page documents the user interfaces available in the Music Source Separation Training repository. The system provides both a command-line interface and a graphical user interface for training models and performing inference. This page covers how to use each interface and when to choose one over the other.

For information about specific model architectures, see [Model Architectures](#4), and for details about training pipelines, see [Training Pipeline](#3.1).

## Interface Overview

The Music Source Separation Training repository provides two methods for user interaction:

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface"]
    User --> GUI["Graphical User Interface<br>gui-wx.py"]
    
    CLI --> Train["train.py"]
    CLI --> Inference["inference.py"]
    
    GUI --> Train
    GUI --> Inference
    
    Train --> Models["Models<br>(mdx23c, htdemucs, etc.)"]
    Inference --> Models
    
    Train --> TrainConfig["Training Configuration<br>(configs/*.yaml)"]
    Inference --> InferConfig["Inference Configuration<br>(configs/*.yaml)"]
```

Sources: [README.md:105-107](), [docs/gui.md](), [gui-wx.py]()

## Command Line Interface

The command line interface provides direct access to the training and inference capabilities through the `train.py` and `inference.py` scripts.

### Training Command Line Interface

The training interface allows for configuring and executing model training via the command line.

```mermaid
flowchart LR
    CLI["Command Line"] --> Train["train.py"]
    Train --> ModelType["--model_type<br>mdx23c, htdemucs, etc."]
    Train --> ConfigPath["--config_path<br>Path to YAML config"]
    Train --> StartCheckpoint["--start_check_point<br>Optional pre-trained weights"]
    Train --> ResultsPath["--results_path<br>Where to save results"]
    Train --> DataPath["--data_path<br>Training dataset location"]
    Train --> ValidPath["--valid_path<br>Validation dataset location"]
    Train --> NumWorkers["--num_workers<br>Dataloader workers"]
    Train --> DeviceIDs["--device_ids<br>GPU IDs to use"]
```

Example training command:

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model.ckpt \
    --results_path results/ \
    --data_path 'datasets/dataset1' 'datasets/dataset2' \
    --valid_path datasets/musdb18hq/test \
    --num_workers 4 \
    --device_ids 0
```

Sources: [README.md:31-52]()

### Inference Command Line Interface

The inference interface allows for applying trained models to separate audio sources.

```mermaid
flowchart LR
    CLI["Command Line"] --> Inference["inference.py"]
    Inference --> ModelType["--model_type<br>mdx23c, htdemucs, etc."]
    Inference --> ConfigPath["--config_path<br>Path to YAML config"]
    Inference --> StartCheckpoint["--start_check_point<br>Model weights"]
    Inference --> InputFolder["--input_folder<br>Audio files to process"]
    Inference --> StoreDir["--store_dir<br>Where to save outputs"]
    Inference --> ExtractInst["--extract_instrumental<br>Optional flag"]
```

Example inference command:

```bash
python inference.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c_musdb18.yaml \
    --start_check_point results/last_mdx23c.ckpt \
    --input_folder input/wavs/ \
    --store_dir separation_results/
```

Sources: [README.md:60-71]()

## Graphical User Interface

The GUI provides a user-friendly way to access the system's functionality without using the command line. It was developed by Bas Curtiz using wxPython.

### GUI Installation and Setup

Before using the GUI, ensure you have:
1. Python 3.11+ installed
2. Microsoft Visual C++ 2015-2022 (x64)
3. Microsoft C++ Build Tools
4. PyTorch installed
5. Required dependencies (`pip install -r requirements.txt`)

Launch the GUI by running:
```bash
python gui-wx.py
```

Alternatively, on Windows, you can use the provided EXE file placed in the root folder.

Sources: [docs/gui.md:7-26]()

### GUI Structure and Components

The GUI is organized into collapsible panels for training and inference configuration.

```mermaid
flowchart TD
    MainWindow["GUI Main Window<br>MainFrame"] --> Header["Header<br>Logo and Links"]
    MainWindow --> DownloadBtn["Download Models Button"]
    MainWindow --> TrainingPanel["Training Configuration Panel<br>CollapsiblePanel"]
    MainWindow --> InferencePanel["Inference Configuration Panel<br>CollapsiblePanel"]
    
    TrainingPanel --> ModelType["Model Type Selection"]
    TrainingPanel --> ConfigFile["Config File Browser"]
    TrainingPanel --> Checkpoint["Checkpoint Browser"]
    TrainingPanel --> ResultsPath["Results Path Browser"]
    TrainingPanel --> DataPaths["Data Paths Browser"]
    TrainingPanel --> ValidPaths["Validation Paths Browser"]
    TrainingPanel --> Workers["Number of Workers"]
    TrainingPanel --> DeviceIDs["Device IDs"]
    TrainingPanel --> RunBtn["Run Training Button"]
    
    InferencePanel --> InferModelType["Model Type Selection"]
    InferencePanel --> PresetDropdown["Preset Selection Dropdown"]
    InferencePanel --> SavePresetBtn["Save Preset Button"]
    InferencePanel --> InferConfigFile["Config File Browser"]
    InferencePanel --> InferCheckpoint["Checkpoint Browser"]
    InferencePanel --> InputFolder["Input Folder Browser"]
    InferencePanel --> OutputFolder["Output Folder Browser"]
    InferencePanel --> ExtractInstr["Extract Instrumental Checkbox"]
    InferencePanel --> RunInferBtn["Run Inference Button"]
    
    DownloadBtn --> DownloadFrame["Download Models Frame<br>WebView"]
```

Sources: [gui-wx.py:115-185](), [gui-wx.py:211-261](), [gui-wx.py:262-347](), [gui-wx.py:575-630]()

### GUI Training Workflow

The training panel in the GUI provides a user-friendly interface to configure and run model training:

1. Select a model type from the dropdown
2. Browse for a configuration file (YAML)
3. Optionally browse for a starting checkpoint
4. Specify the results path where outputs will be saved
5. Specify data paths and validation paths
6. Set the number of workers and device IDs
7. Click "Run Training" to start the process

When training is started, a new output window appears showing the real-time output from the training process.

Sources: [gui-wx.py:211-261](), [gui-wx.py:403-450]()

### GUI Inference Workflow

The inference panel allows for applying trained models to audio files:

1. Select a model type or choose a saved preset
2. Browse for configuration file and checkpoint
3. Specify input folder containing audio files
4. Specify output folder for separated stems
5. Optionally check "Extract Instrumental"
6. Click "Run Inference" to start the process

An output window shows real-time progress and allows opening the output folder when complete.

Sources: [gui-wx.py:262-347](), [gui-wx.py:452-494]()

### Model Management in GUI

The GUI includes a "Download Models" feature that facilitates finding and downloading pre-trained models:

```mermaid
flowchart TD
    DownloadBtn["Download Models Button"] --> DownloadFrame["Download Models Window"]
    DownloadFrame --> WebView["WebView Component<br>Shows Model List"]
    WebView --> ModelConfig["Config Files<br>.yaml"]
    WebView --> ModelWeights["Model Weights<br>.ckpt, .bin, .th"]
    ModelConfig --> SaveConfig["Save Config File"]
    ModelWeights --> SaveWeights["Save Weights File"]
    SaveConfig --> PresetCreation["Create Model Preset"]
    SaveWeights --> PresetCreation
    PresetCreation --> PresetDropdown["Add to Presets Dropdown"]
```

The Download Models window displays a web page with available pre-trained models. Users can right-click to save configuration files and model weights, then create presets for easy reuse in the inference panel.

Sources: [gui-wx.py:168-169](), [gui-wx.py:543-630](), [gui-wx.py:276-305]()

### GUI Settings Persistence

The GUI automatically saves settings between sessions, including:
- Model types and paths
- Configuration paths
- Data and validation paths
- Saved model presets

This allows for convenient reuse of configurations without needing to rebrowse for files each time.

Sources: [gui-wx.py:496-516](), [gui-wx.py:517-542]()

## Interface Data Flow

The following diagram illustrates how data flows through the interfaces to the core system components:

```mermaid
flowchart TD
    subgraph "User Input"
        CLI["Command Line Arguments"]
        GUIInput["GUI Input Fields"]
    end

    subgraph "Interface Layer"
        TrainScript["train.py"]
        InferScript["inference.py"]
        GUIHandler["gui-wx.py Handlers"]
    end

    subgraph "Configuration Processing"
        ConfigLoader["Configuration Loading<br>YAML Parsing"]
        ModelInstantiation["Model Instantiation"]
    end

    subgraph "Core Operations"
        Training["Training Loop"]
        Validation["Validation"]
        InferenceProc["Inference Processing"]
    end

    subgraph "Output"
        TrainResults["Training Results<br>Models & Metrics"]
        SeparatedAudio["Separated Audio Files"]
        GUIOutput["GUI Output Window"]
    end

    CLI -->|Training Args| TrainScript
    CLI -->|Inference Args| InferScript
    GUIInput -->|Training Config| GUIHandler
    GUIInput -->|Inference Config| GUIHandler
    
    GUIHandler -->|Execute with Args| TrainScript
    GUIHandler -->|Execute with Args| InferScript
    
    TrainScript --> ConfigLoader
    InferScript --> ConfigLoader
    
    ConfigLoader --> ModelInstantiation
    ModelInstantiation --> Training
    ModelInstantiation --> InferenceProc
    
    Training --> Validation
    Training --> TrainResults
    Validation --> TrainResults
    InferenceProc --> SeparatedAudio
    
    TrainResults -->|Console Output| CLI
    SeparatedAudio -->|Files| CLI
    TrainResults -->|Captured Output| GUIOutput
    SeparatedAudio -->|File Paths| GUIOutput
```

Sources: [gui-wx.py:14-39](), [gui-wx.py:403-450](), [gui-wx.py:452-494](), [README.md:78-89]()

## Choosing an Interface

The following table compares the two interfaces to help users choose the most suitable one for their needs:

| Feature | Command Line Interface | Graphical User Interface |
|---------|------------------------|--------------------------|
| Learning curve | Steeper - requires command knowledge | Gentler - visual and intuitive |
| Flexibility | Full access to all parameters | Access to most common parameters |
| Automation | Easy to script and automate | Manual operation required |
| Visualization | Terminal output only | Integrated output display |
| Model management | Manual download and organization | Built-in model download interface |
| Preset handling | Requires manual script modification | Built-in preset saving and loading |
| Resource usage | Lower overhead | Slightly higher due to GUI elements |
| Ideal for | Experienced users, batch processing, remote servers | New users, local experimentation |

Sources: [README.md:78-107](), [docs/gui.md:1-30](), [gui-wx.py]()

## Advanced Interface Usage

### Scripting with the CLI

For batch processing or complex workflows, you can create shell scripts or Python scripts that call the CLI with different parameters. For example:

```bash
# Process a batch of files with different models
for MODEL in mdx23c htdemucs bs_roformer; do
  python inference.py \
    --model_type $MODEL \
    --config_path configs/config_${MODEL}_vocals.yaml \
    --start_check_point pretrained/${MODEL}_vocals.ckpt \
    --input_folder batch_input/ \
    --store_dir results_${MODEL}/
done
```

### Creating Custom GUI Presets

To streamline your workflow, create presets for commonly used model configurations:

1. Set up the inference panel with your preferred model type, config, and checkpoint
2. Click the "+" button next to the preset dropdown
3. Enter a descriptive name for the preset
4. The preset will be saved and available in the dropdown for future use

Sources: [gui-wx.py:546-574](), [gui-wx.py:561-574]()

---

