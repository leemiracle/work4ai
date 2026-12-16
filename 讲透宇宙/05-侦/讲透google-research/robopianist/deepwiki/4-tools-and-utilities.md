<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · page 4 Tools and Utilities · fetched 2026-11-24 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [examples/play_midi_file.py](examples/play_midi_file.py)
- [robopianist/cli.py](robopianist/cli.py)

</details>



This page documents the supporting tools and utilities in the RoboPianist ecosystem that enable users to interact with the system, process data, and extend functionality. For information about core simulation components like the Piano Model and Shadow Hands, see [Core Components](#2), and for details on music processing and representation, see [Music Processing](#3).

## Command-Line Interface

RoboPianist provides a command-line interface (CLI) for common operations like playing MIDI files, preprocessing datasets, and managing soundfonts. The CLI is implemented in the `robopianist` package and can be accessed through the `robopianist` command.

### CLI Structure

```mermaid
flowchart TD
    A["robopianist CLI\n(cli.py:main)"] --> B["player"]
    A --> C["preprocess"]
    A --> D["soundfont"]
    A --> E["Utility Options"]
    
    B --> B1["--midi-file: MIDI path"]
    B --> B2["--stretch: Speed factor"]
    B --> B3["--shift: Semitone shift"]
    
    C --> C1["--dataset-dir: PIG dataset location"]
    C --> C2["--save-dir: Output directory"]
    
    D --> D1["--list: List soundfonts"]
    D --> D2["--change-default: Set default soundfont"]
    D --> D3["--download: Download new soundfonts"]
    
    E --> E1["--version: Print version"]
    E --> E2["--check-pig-exists: Verify PIG dataset"]
```

Sources: [robopianist/cli.py:47-132]()

### Player Command

The `player` command allows users to play MIDI files using FluidSynth for audio synthesis.

```bash
robopianist player --midi-file path/to/midi.mid --stretch 1.5 --shift 2
```

This command loads the specified MIDI file, stretches it by a factor of 1.5 (making it 1.5x faster), shifts it up by 2 semitones, and plays it through the default soundfont.

Sources: [robopianist/cli.py:120-121](), [examples/play_midi_file.py:15-38]()

### Preprocess Command

The `preprocess` command processes the PIG (Piano Fingering) dataset for use with RoboPianist. It converts the dataset's fingering files into protocol buffer format.

```bash
robopianist preprocess --dataset-dir path/to/pig --save-dir path/to/output
```

The preprocessing workflow:

```mermaid
flowchart TD
    A["_preprocess_pig()"] --> B["Read fingering files\nfrom PIG dataset"]
    B --> C["Parse note information\n(Line class)"]
    C --> D["Convert to NoteSequence\nprotobuf format"]
    D --> E["Save as .proto files\nto specified directory"]
    
    B --> F["Filter for first fingering\nversion of each piece"]
    C --> G["Extract onset/offset times,\npitch, velocity, finger"]
    D --> H["Add metadata\n(title, total time)"]
    E --> I["Final filename format:\n{piece}-{number}.proto"]
```

Sources: [robopianist/cli.py:231-289]()

### Soundfont Management

The `soundfont` command provides utilities for managing soundfonts used for MIDI synthesis.

```mermaid
flowchart TD
    A["Soundfont\nManagement"] --> B["--list\n_list_soundfonts()"]
    A --> C["--change-default\n_change_default_soundfont()"]
    A --> D["--download\n_download_soundfont()"]
    
    B --> B1["Scan _SOUNDFONT_DIR\nfor .sf2 files"]
    B --> B2["Display with current\ndefault marked"]
    
    C --> C1["List available soundfonts"]
    C --> C2["Get user selection"]
    C --> C3["_set_default_soundfont()"]
    C3 --> C4["Update .robopianistrc file\nin user's home directory"]
    
    D --> D1["Display available\nsoundfonts to download"]
    D --> D2["_download_file() from URL"]
    D --> D3["Extract and install to\n_SOUNDFONT_DIR"]
```

The CLI provides three operations for soundfont management:

1. **List Soundfonts**: Shows all available soundfonts in the system
   ```bash
   robopianist soundfont --list
   ```

2. **Change Default Soundfont**: Interactively allows changing the default soundfont
   ```bash
   robopianist soundfont --change-default
   ```

3. **Download Soundfonts**: Downloads additional soundfonts from their sources
   ```bash
   robopianist soundfont --download
   ```

Available soundfonts include:
- `TimGM6mb`: A general MIDI soundfont
- `SalamanderGrandPiano`: A high-quality piano soundfont

Sources: [robopianist/cli.py:135-356]()

## Tools Integration

The tools in RoboPianist integrate with the core components of the system to provide a complete workflow for interacting with the piano simulation and music processing.

```mermaid
flowchart TD
    A["CLI Tools"] --> B["Player Command"]
    A --> C["Preprocess Command"]
    A --> D["Soundfont Management"]
    
    B --> E["music.load()"]
    E --> F["MidiFile object"]
    F --> G["FluidSynth"]
    G --> H["Audio Output"]
    
    C --> I["PIG Dataset Processing"]
    I --> J["Protocol Buffers"]
    J --> K["MidiFile objects"]
    K --> L["RoboPianist Tasks"]
    
    D --> M["SF2_PATH"]
    M --> G
    
    L --> N["Piano Model"]
    L --> O["Shadow Hands"]
    
    F --> P["NoteTrajectory"]
    P --> L
```

The CLI tools form a bridge between the raw music data (MIDI files and the PIG dataset) and the simulation components (Piano Model and Shadow Hands). The player command allows direct playback of MIDI files, while the preprocess command converts the PIG dataset into a format that can be used by the piano tasks. The soundfont management ensures that the appropriate soundfonts are available for MIDI synthesis.

Sources: [robopianist/cli.py:15-44](), [examples/play_midi_file.py:15-38]()

## Visualization Tools

RoboPianist includes visualization components for rendering the simulation and visualizing various aspects of the system. The visualization system is built on top of MuJoCo's rendering capabilities and provides different camera views and rendering modes.

The visualization system allows users to:
- View the piano and shadow hands from different angles
- Track key presses and fingering in real-time
- Visualize reward components during training

## Environment Wrappers

Environment wrappers provide additional functionality to the core RoboPianist environments while maintaining the same interface. These wrappers follow a standard pattern where each wrapper takes an environment as input and returns a modified environment with additional features.

Common wrappers include:
- **Pixel Observation Wrappers**: Render the environment as images for vision-based agents
- **Video Recording Wrappers**: Save videos of the environment during execution
- **Logging Wrappers**: Capture additional metrics during environment execution

For more details on how these wrappers integrate with the task framework, see [Task Framework](#2.3).

## Utility Functions Table

| Utility | Description | Location |
|---------|-------------|----------|
| `music.load()` | Loads a MIDI file and returns a `MidiFile` object | `robopianist/music` |
| `MidiFile.play()` | Plays a MIDI file using FluidSynth | `robopianist/music/midi_file.py` |
| `_preprocess_pig()` | Processes the PIG dataset into protocol buffer format | `robopianist/cli.py` |
| `_list_soundfonts()` | Lists available soundfonts | `robopianist/cli.py` |
| `_set_default_soundfont()` | Changes the default soundfont | `robopianist/cli.py` |
| `_download_soundfont()` | Downloads additional soundfonts | `robopianist/cli.py` |

These utilities provide the foundation for interacting with the RoboPianist system, processing music data, and configuring the audio synthesis capabilities.

---

