<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · page 3 Music Processing · fetched 2026-11-24 -->

# Music Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/music/data/README.md](robopianist/music/data/README.md)
- [robopianist/music/midi_file.py](robopianist/music/midi_file.py)

</details>



This page provides an overview of the music processing subsystem in RoboPianist. We'll cover how musical data is represented, processed, and utilized throughout the system. The music processing subsystem is a core component that bridges musical data (MIDI files) with the simulation environment, enabling robotic hands to play piano pieces.

For information about the piano simulation model, see [Piano Model](#2.1). For details on task definitions that use musical data, see [Task Framework](#2.3).

## Overview

The music processing subsystem is responsible for:

1. Loading and parsing MIDI files
2. Converting MIDI data into usable formats for the simulation
3. Supporting musical manipulations (transposition, tempo changes)
4. Sound synthesis for playback and feedback

```mermaid
flowchart TB
    subgraph "Music Processing Subsystem"
        A["MidiFile"] --> B["NoteTrajectory"]
        A -->|"synthesize()"| C["FluidSynth"]
        C --> D["Audio Output"]
        
        E["MIDI Sources"] --> A
        E --> E1["PIG Dataset"]
        E --> E2["Rousseau MIDIs"]
        
        B --> F["Task System"]
        F --> F1["SelfActuatedPiano"]
        F --> F2["PianoWithShadowHands"]
    end
```

**Music Processing Subsystem Overview**

Sources: [robopianist/music/midi_file.py:167-284](), [robopianist/music/midi_file.py:286-387]()

## MIDI Representation

At the core of the music processing subsystem is the `MidiFile` class, which provides an abstraction for working with MIDI files.

### MidiFile Class

The `MidiFile` class encapsulates a NoteSequence (from the `note_seq` library) and provides methods for loading, saving, and manipulating MIDI data.

```mermaid
classDiagram
    class MidiFile {
        +seq: NoteSequence
        +from_file(filename): MidiFile
        +save(filename): None
        +stretch(factor): MidiFile
        +transpose(amount): MidiFile
        +trim_silence(): MidiFile
        +synthesize(): np.ndarray
        +play(): None
        +has_fingering(): bool
        +duration: float
        +n_notes: int
        +title: str
        +artist: str
    }
```

**MidiFile Class Structure**

Key features of the `MidiFile` class include:

- **Loading and saving**: Load MIDI files (`.mid` or `.proto`) from disk and save them back
- **Musical manipulations**:
  - `stretch`: Adjust the tempo by a factor (>1 makes it slower, <1 makes it faster)
  - `transpose`: Shift all notes up or down by a specified number of semitones
  - `trim_silence`: Remove silence from the beginning and end of the MIDI file
- **Audio synthesis**: Convert MIDI data to audio using FluidSynth
- **Metadata access**: Get duration, note count, title, and artist information

Sources: [robopianist/music/midi_file.py:167-284]()

### PianoNote Class

The `PianoNote` class represents a single piano note with all its relevant attributes.

```mermaid
classDiagram
    class PianoNote {
        +number: int
        +velocity: int
        +key: int
        +name: str
        +fingering: int
        +create(number, velocity, fingering): PianoNote
    }
```

**PianoNote Class Structure**

Attributes of a `PianoNote`:
- `number`: MIDI pitch number (21-108 for piano)
- `velocity`: Note velocity (0-127, representing how hard the key was struck)
- `key`: Piano key number (0-87, mapping to the keys on a standard piano)
- `name`: Note name in scientific pitch notation (e.g., "C4")
- `fingering`: Finger to use for this note (-1 if not specified)

Sources: [robopianist/music/midi_file.py:120-163]()

### Note Name and Number Conversion

The system provides utility functions for converting between different note representations:

1. **MIDI number ↔ Note name** (e.g., 60 ↔ "C4")
2. **Key number ↔ MIDI number** (e.g., 0 ↔ 21, which is A0 on a piano)
3. **Key number ↔ Note name** (e.g., 0 ↔ "A0")

These conversion functions allow different parts of the system to work with the most convenient representation for their needs.

```mermaid
flowchart LR
    subgraph "Note Representation Conversions"
        A["MIDI Number"] <-->|"midi_number_to_note_name()\nnote_name_to_midi_number()"| B["Note Name"]
        A <-->|"midi_number_to_key_number()\nkey_number_to_midi_number()"| C["Key Number"]
        B <-->|"note_name_to_key_number()\nkey_number_to_note_name()"| C
    end
```

**Note Representation Conversion Functions**

Sources: [robopianist/music/midi_file.py:39-117]()

## Note Trajectories

While the `MidiFile` class represents the static musical score, the `NoteTrajectory` class translates it into a time series format that can be directly used by the simulation environment.

### NoteTrajectory Class

The `NoteTrajectory` class discretizes a MIDI file into a sequence of timesteps, each containing the active notes and the sustain pedal state at that moment.

```mermaid
classDiagram
    class NoteTrajectory {
        +dt: float
        +notes: List[List[PianoNote]]
        +sustains: List[int]
        +from_midi(midi, dt): NoteTrajectory
        +seq_to_trajectory(seq, dt): Tuple
        +trim_silence(): NoteTrajectory
        +add_initial_buffer_time(time): NoteTrajectory
        +to_piano_roll(): np.ndarray
    }
    NoteTrajectory --> PianoNote: contains
```

**NoteTrajectory Class Structure**

Key attributes and methods:
- `dt`: Time step interval in seconds
- `notes`: List of lists of `PianoNote` objects, where the outer list is indexed by time step
- `sustains`: List indicating whether the sustain pedal is active at each time step
- `from_midi`: Static method to create a trajectory from a `MidiFile`
- `to_piano_roll`: Converts the trajectory to a 2D piano roll representation

The `NoteTrajectory` is particularly important for the robotic tasks as it provides a clear sequence of notes to be played at specific time steps, which directly informs the desired state for the robotic hands.

Sources: [robopianist/music/midi_file.py:286-414]()

## Music Data Flow

The following diagram illustrates how musical data flows through the RoboPianist system:

```mermaid
flowchart TB
    subgraph "Data Sources"
        A1["Rousseau MIDIs"]
        A2["PIG Dataset"]
    end
    
    subgraph "Music Processing"
        B["MidiFile"] --> C["Manipulation"]
        C --> C1["stretch()"]
        C --> C2["transpose()"]
        C --> C3["trim_silence()"]
        
        B --> D["NoteTrajectory"]
        B --> E["Audio Synthesis"]
    end
    
    subgraph "Task System"
        F["Task Classes"]
        F1["SelfActuatedPiano"]
        F2["PianoWithShadowHands"]
        F3["PianoWithOneShadowHand"]
        D --> F
    end
    
    A1 --> B
    A2 --> B
    E -->|"FluidSynth"| G["Audio Output"]
    F1 --> H["Simulation"]
    F2 --> H
    F3 --> H
```

**Music Data Flow in RoboPianist**

1. **Data Sources**:
   - The system includes built-in MIDI files from Rousseau performances
   - The Piano Fingering (PIG) dataset can be preprocessed for use with the system

2. **Processing Pipeline**:
   - MIDI files are loaded into the `MidiFile` class
   - They can be manipulated (stretched, transposed, trimmed)
   - Converted to `NoteTrajectory` for use in tasks
   - Synthesized to audio for playback

3. **Integration with Tasks**:
   - Note trajectories inform the desired state for various piano tasks
   - They provide the sequence of keys to be pressed and when

Sources: [robopianist/music/midi_file.py](), [robopianist/music/data/README.md]()

## MIDI Data Sources

RoboPianist uses MIDI data from two main sources:

### Built-in Rousseau MIDIs

The system includes two MIDI files containing short snippets from Rousseau performances. These MIDIs are used for debugging and demonstration purposes.

### PIG Dataset

The Piano Fingering (PIG) dataset contains MIDI files with detailed fingering information, which is valuable for training agents with proper finger technique. The dataset needs to be:

1. Downloaded from the official website
2. Preprocessed using the `robopianist preprocess` command
3. The processed files are stored as `.proto` files in the `pig_single_finger` directory

```mermaid
flowchart TB
    A["Raw PIG Dataset"] -->|"Download"| B["Original MIDI Files"]
    B -->|"robopianist preprocess"| C["Processed .proto Files"]
    C --> D["MidiFile.from_file()"]
    D --> E["Use in RoboPianist Tasks"]
```

**PIG Dataset Processing Pipeline**

Sources: [robopianist/music/data/README.md]()

## Integration with Sound Generation

The `MidiFile` class integrates with FluidSynth for audio synthesis using soundfonts:

```mermaid
flowchart LR
    A["MidiFile"] -->|"synthesize()"| B["midi_synth.fluidsynth()"]
    B --> C["waveform"]
    A -->|"play()"| D["audio.play_sound()"]
    B --> D
    E["SF2_PATH"] --> B
```

**Sound Synthesis Flow**

The system uses:
- FluidSynth for converting MIDI to audio
- Configurable soundfonts (specified by the `SF2_PATH` variable)
- A simple audio playback system for immediate feedback

For more details on soundfonts and audio generation, see [Soundfonts](#3.2).

Sources: [robopianist/music/midi_file.py:239-250]()

## Usage in Task Definitions

The music processing components, particularly `MidiFile` and `NoteTrajectory`, are central to the task definitions in RoboPianist:

1. **SelfActuatedPiano**: Uses a `MidiFile` to determine which keys should be actuated at each step
2. **PianoWithShadowHands**: Converts a `MidiFile` to a `NoteTrajectory` to define target notes for the shadow hands
3. **PianoWithOneShadowHand**: Uses similar logic but for a single hand

For more details on how these music processing components integrate with tasks, see [Task Framework](#2.3).

Sources: [robopianist/music/midi_file.py:167-284](), [robopianist/music/midi_file.py:286-414]()

## Conclusion

The music processing subsystem serves as the bridge between musical data and the simulation environment in RoboPianist. It provides classes and utilities for loading, manipulating, and representing MIDI data in formats that can be directly used by the piano tasks. The system's modular design allows for flexibility in how musical data is processed and utilized throughout the simulation.

For more detailed information on specific aspects of music processing, see:
- [MIDI Files and Note Trajectories](#3.1)
- [Soundfonts](#3.2)
- [PIG Dataset](#3.3)

---

