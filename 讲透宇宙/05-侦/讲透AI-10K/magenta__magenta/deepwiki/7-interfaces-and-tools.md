<!-- source: DeepWiki mcp.deepwiki.com · repo magenta/magenta · page 7 Interfaces and Tools · fetched 2026-11-19 -->

# Interfaces and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/interfaces/midi/README.md](magenta/interfaces/midi/README.md)
- [magenta/interfaces/midi/magenta_midi.py](magenta/interfaces/midi/magenta_midi.py)
- [magenta/interfaces/midi/midi_clock.py](magenta/interfaces/midi/midi_clock.py)
- [magenta/interfaces/midi/midi_hub.py](magenta/interfaces/midi/midi_hub.py)
- [magenta/interfaces/midi/midi_hub_test.py](magenta/interfaces/midi/midi_hub_test.py)
- [magenta/interfaces/midi/midi_interaction.py](magenta/interfaces/midi/midi_interaction.py)

</details>



This section documents the interfaces and tools provided by Magenta for working with its generative models in real-time, with a particular focus on MIDI integration. These components enable musicians and developers to interact with Magenta models in live performance, creative applications, and experimental settings.

## Overview of Magenta Interfaces

Magenta provides several interfaces for interacting with its generative models, with MIDI being the primary real-time interface. The interfaces allow for capturing musical input, processing it through Magenta models, and outputting the generated responses.

```mermaid
graph TD
    A["Magenta Interfaces"] --> B["MIDI Interface"]
    A --> C["API/Library Integration"]
    A --> D["Command Line Tools"]
    
    B --> B1["MidiHub"]
    B --> B2["Interaction Patterns"]
    B --> B3["MIDI I/O"]
    
    C --> C1["Python API"]
    C --> C2["TensorFlow Integration"]
    
    D --> D1["magenta_midi"]
    D --> D2["midi_clock"]
    
    B2 --> B2a["Call and Response"]
    B3 --> B3a["Physical MIDI Devices"]
    B3 --> B3b["Virtual MIDI Ports"]
```

Sources: [magenta/interfaces/midi/README.md:1-20](), [magenta/interfaces/midi/magenta_midi.py:15-30]()

## MIDI Interface Architecture

The MIDI interface is built around a core set of classes that handle different aspects of MIDI communication and processing. The central component is the `MidiHub` class, which coordinates MIDI I/O operations, message routing, and interaction patterns.

```mermaid
classDiagram
    MidiHub --> MidiCaptor
    MidiHub --> MidiPlayer
    MidiHub --> Metronome
    MidiCaptor <|-- MonophonicMidiCaptor
    MidiCaptor <|-- PolyphonicMidiCaptor
    MidiSignal -- MidiHub
    MidiInteraction <|-- CallAndResponseMidiInteraction
    CallAndResponseMidiInteraction -- MidiHub
    
    class MidiHub {
      +input_ports
      +output_ports
      +texture_type
      +start_capture()
      +start_playback()
      +start_metronome()
    }
    
    class MidiCaptor {
      +captured_sequence
      +capture_message()
      +iterate()
      +register_callback()
    }
    
    class MidiPlayer {
      +update_sequence()
      +stop()
    }
    
    class Metronome {
      +update()
      +stop()
    }
    
    class MidiSignal {
      +to_message()
    }
    
    class MidiInteraction {
      +run()
      +stop()
    }
    
    class CallAndResponseMidiInteraction {
      +_generate()
    }
```

Sources: [magenta/interfaces/midi/midi_hub.py:15-30](), [magenta/interfaces/midi/midi_hub.py:854-936]()

### MidiHub

The `MidiHub` class is the central component that manages all MIDI communication. It handles:

- Connecting to input and output MIDI ports
- Capturing MIDI input
- Playing back generated sequences
- Handling signal processing
- Managing texture types (monophonic or polyphonic)

```python
hub = midi_hub.MidiHub(
    input_midi_ports,  # List of input ports
    output_midi_ports,  # List of output ports
    texture_type,      # TextureType.MONOPHONIC or TextureType.POLYPHONIC
    passthrough=True,  # Whether to pass input through to output
    playback_channel=0, # MIDI channel for playback
    playback_offset=0.0 # Time offset for playback
)
```

The `MidiHub` provides methods for capturing sequences, playing back sequences, and managing timing through a metronome:

```python
# Start capturing MIDI input
captor = hub.start_capture(qpm, start_time)

# Play a sequence
player = hub.start_playback(sequence, allow_updates=False)

# Start a metronome
hub.start_metronome(qpm, start_time)
```

Sources: [magenta/interfaces/midi/midi_hub.py:854-936](), [magenta/interfaces/midi/midi_hub.py:58-66]()

### MidiSignal

The `MidiSignal` class represents MIDI events that can be used as signals for controlling interactions. It provides a way to match specific MIDI messages like control changes or note events:

```python
# Create a signal for a specific note on event
note_on_signal = MidiSignal(type='note_on', note=60)

# Create a signal for a control change
control_signal = MidiSignal(type='control_change', control=1, value=127)

# Create a signal from an existing MIDI message
message_signal = MidiSignal(msg=mido_message)
```

Sources: [magenta/interfaces/midi/midi_hub.py:68-176]()

### MidiCaptor

The `MidiCaptor` class and its subclasses (`MonophonicMidiCaptor` and `PolyphonicMidiCaptor`) handle the capture of MIDI input into `NoteSequence` objects. They run as separate threads and process incoming MIDI messages according to different texture rules:

```mermaid
flowchart TD
    A["MIDI Input"] --> B["MidiHub"]
    B --> C["MidiCaptor"]
    C --> D["Capture Messages"]
    D --> E["Process by Texture Type"]
    E --> F1["MonophonicMidiCaptor\n(One note at a time)"]
    E --> F2["PolyphonicMidiCaptor\n(Multiple notes at a time)"]
    F1 --> G["NoteSequence"]
    F2 --> G
```

The `MidiCaptor` can be configured to:
- Stop on a specific signal
- Stop at a specific time
- Provide callbacks on specific signals
- Iterate over captured sequences at regular intervals

Sources: [magenta/interfaces/midi/midi_hub.py:432-773](), [magenta/interfaces/midi/midi_hub.py:776-845]()

### MidiPlayer

The `MidiPlayer` class handles the playback of `NoteSequence` objects through MIDI output. It:

- Runs as a separate thread
- Sends MIDI messages based on the timing information in the sequence
- Can update the sequence being played in real-time (if `allow_updates=True`)
- Handles proper note-off events for clean playback

Sources: [magenta/interfaces/midi/midi_hub.py:280-429]()

### Metronome

The `Metronome` class provides timing functionality:

```mermaid
sequenceDiagram
    participant H as "MidiHub"
    participant M as "Metronome"
    participant O as "MIDI Output"
    
    H->>M: start_metronome(qpm, start_time)
    activate M
    loop Until stopped
        M->>M: Calculate next tick time
        M->>M: Sleep until tick time
        M->>O: Send tick message
        M->>M: Sleep for duration
        M->>O: Send note-off message
    end
    H->>M: stop()
    deactivate M
```

The metronome can be customized with:
- Different QPM (quarters per minute)
- Custom start time
- Different signals for different beat positions
- Channel selection

Sources: [magenta/interfaces/midi/midi_hub.py:179-277]()

## Call and Response Interaction

The primary interaction pattern supported by Magenta's MIDI interfaces is "Call and Response," implemented in the `CallAndResponseMidiInteraction` class. This pattern allows a user to play a phrase (the "call"), which is then used as input to a model that generates a response.

```mermaid
flowchart LR
    A["Human\nPerformer"] -->|"Play 'Call' Phrase"| B["MidiHub"]
    B -->|"Capture Input"| C["MidiCaptor"]
    C -->|"Captured NoteSequence"| D["CallAndResponseMidiInteraction"]
    D -->|"Input Sequence"| E["SequenceGenerator"]
    E -->|"Generated Response"| D
    D -->|"Response Sequence"| F["MidiPlayer"]
    F -->|"MIDI Output"| G["Synthesizer/DAW"]
```

The Call and Response interaction:

1. Captures MIDI input ("call") from the performer
2. Detects when the call has ended (via silence, signal, or max duration)
3. Passes the captured sequence to a SequenceGenerator model
4. Receives a generated response sequence
5. Plays back the response sequence
6. Returns to the listening state for the next call

This cycle can be controlled with various parameters:
- Minimum/maximum listen duration
- Response duration
- Temperature for generation
- Looping behavior
- Clock synchronization

Sources: [magenta/interfaces/midi/midi_interaction.py:142-521](), [magenta/interfaces/midi/README.md:173-192]()

## Command Line Tools

Magenta provides command-line tools for working with MIDI interfaces:

### magenta_midi

The `magenta_midi` tool provides a command-line interface for setting up Call and Response interactions with Magenta models:

```
magenta_midi \
  --input_ports=YOUR_MIDI_INPUT \
  --output_ports=YOUR_MIDI_OUTPUT \
  --bundle_files=PATH_TO_BUNDLE.mag
```

Key parameters include:

| Parameter | Description |
|-----------|-------------|
| `--input_ports` | Comma-separated list of MIDI input ports |
| `--output_ports` | Comma-separated list of MIDI output ports |
| `--bundle_files` | Comma-separated list of bundle file paths |
| `--qpm` | Quarters per minute (tempo) |
| `--allow_overlap` | Allow call to overlap with response |
| `--enable_metronome` | Enable the metronome |
| `--passthrough` | Pass input messages to output port |
| `--generator_select_control_number` | Control number for model selection |

Sources: [magenta/interfaces/midi/magenta_midi.py:15-394](), [magenta/interfaces/midi/README.md:107-159]()

### midi_clock

The `midi_clock` tool provides a standalone MIDI clock that can synchronize multiple `magenta_midi` instances or other MIDI applications:

```
midi_clock \
  --output_ports=YOUR_MIDI_OUTPUT \
  --qpm=120 \
  --clock_control_number=42
```

The clock sends control change messages that can be used by `magenta_midi` to synchronize timing.

Sources: [magenta/interfaces/midi/midi_clock.py:15-79]()

## Integration with Generative Models

The MIDI interfaces connect to Magenta's generative models through the `SequenceGenerator` interface. The generative models include:

```mermaid
flowchart TD
    A["MIDI Interfaces"] --> B["MidiInteraction"]
    B --> C["SequenceGenerator"]
    
    C --> D1["MusicVAE"]
    C --> D2["Performance RNN"]
    C --> D3["Melody RNN"]
    C --> D4["Drums RNN"]
    C --> D5["Polyphony RNN"]
    C --> D6["Pianoroll RNN-NADE"]
    
    B --- E["NoteSequence"]
    E --- F["Capture"]
    E --- G["Generation"]
    E --- H["Playback"]
```

The integration process:
1. MIDI input is captured as a `NoteSequence`
2. The `NoteSequence` is passed to a `SequenceGenerator`
3. The model generates a response `NoteSequence`
4. The response is played back via MIDI output

Sources: [magenta/interfaces/midi/magenta_midi.py:177-182](), [magenta/interfaces/midi/midi_interaction.py:307-348]()

## Setup and Usage

Setting up the MIDI interfaces involves:

1. Install dependencies:
   - Magenta
   - MIDI controller (hardware or software like VMPK)
   - MIDI synthesizer (hardware or software like FluidSynth)
   - MIDI connection utilities (like QjackCtl on Linux)

2. Configure MIDI connections:
   - List available ports: `magenta_midi --list_ports`
   - Connect controller to synthesizer
   - Set up virtual ports if needed

3. Prepare model bundles:
   - Download pre-trained models or train your own
   - Note the paths to the .mag bundle files

4. Launch the interface:
   ```
   magenta_midi \
     --input_ports=YOUR_CONTROLLER \
     --output_ports=YOUR_SYNTHESIZER \
     --bundle_files=PATH_TO_MODEL.mag
   ```

5. Begin the Call and Response interaction:
   - Play a melody on your controller (call)
   - Wait for the model to generate and play a response
   - Continue with the next call

Advanced configuration options include:
- Control mappings (`--learn_controls`)
- Custom clock signals
- Parameter adjustment via MIDI control changes

Sources: [magenta/interfaces/midi/README.md:25-105](), [magenta/interfaces/midi/README.md:160-172]()

## Example Use Cases

The MIDI interfaces can be used in various musical scenarios:

1. **Live Performance**: A performer plays phrases and Magenta responds, creating a duet between human and AI.

2. **Composition Assistance**: Generate variations and ideas based on musical seeds.

3. **Education**: Learn about musical styles and patterns through interactive examples.

4. **Installation Art**: Create interactive musical experiences for public spaces.

5. **Multi-model Exploration**: Switch between different models to explore various styles and generation approaches.

Sources: [magenta/interfaces/midi/README.md:1-10](), [magenta/interfaces/midi/magenta_midi.py:265-307]()

---

