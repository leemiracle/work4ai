<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · page 6 FAQ · fetched 2026-11-24 -->

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/faq.md](docs/faq.md)

</details>



This page addresses frequently asked questions and common issues encountered when using RoboPianist. It covers installation problems, configuration options, and troubleshooting tips. For general information about the project, see [Overview](#1).

## Installation and Setup

### I get an `ImportError("Couldn't find the FluidSynth library.")`

This error occurs when the Python bindings cannot locate the FluidSynth library on your system.

**Solution**: Install the FluidSynth library for your operating system:

- **Ubuntu/Debian**: `sudo apt-get install fluidsynth libfluidsynth-dev`
- **macOS**: `brew install fluid-synth`
- **Windows**: Download and install from [FluidSynth's website](http://www.fluidsynth.org/)

For Python-specific configuration, see [this StackOverflow answer](https://stackoverflow.com/a/75339618).

Sources: [docs/faq.md:11-13]()

### OSError: undefined symbol ffi_type_uint32

This error typically occurs due to library conflicts with libffi.

**Solution**: Add the following to your `~/.bashrc` or `~/.zshrc`:

```bash
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libffi.so.7
```

After adding this line, restart your terminal or run `source ~/.bashrc`.

Sources: [docs/faq.md:15-21]()

### How do I verify my installation is working correctly?

You can run a simple test by using the MIDI player utility:

```bash
python -m robopianist.cli.player --midi_file path/to/your/midi_file.mid
```

If you hear audio and see the visualization, your installation is working properly.

## Audio and Soundfonts

### Can I use my own custom soundfont?

Yes, you can use a custom soundfont by updating the `SF2_PATH` in the configuration:

1. Place your `.sf2` soundfont file in a location accessible to the application
2. Update `SF2_PATH` in `robopianist/__init__.py` to point to your soundfont

Note that only `.sf2` format soundfonts are currently supported.

Sources: [docs/faq.md:7-9]()

### How do I adjust the audio volume?

The audio volume can be adjusted through the FluidSynth settings. You can modify the gain parameter in your code:

```python
from robopianist.music import synthesize

# Adjust gain (default is 0.8)
synthesize.FLUIDSYNTH_GAIN = 1.2  # Increase volume
```

### Why is there no sound when I run the simulation?

No sound issues could be caused by:

1. Missing or incorrectly installed FluidSynth
2. Invalid soundfont path
3. Audio device configuration problems

Check that FluidSynth is properly installed and that the soundfont path (`SF2_PATH`) is correct. You can also try using headphones or different audio outputs.

## Tasks and Environment

### What's the difference between the different piano tasks?

```mermaid
graph TD
    A["PianoOnlyTask (Base Class)"] --> B["SelfActuatedPiano"]
    A --> C["PianoTask"]
    C --> D["PianoWithOneShadowHand"]
    C --> E["PianoWithShadowHands"]
    
    B["SelfActuatedPiano
    (Keys move automatically)"]
    D["PianoWithOneShadowHand
    (Single hand control)"]
    E["PianoWithShadowHands
    (Two hand control)"]
```

- **SelfActuatedPiano**: Keys move automatically according to the MIDI file. Useful for testing and visualization.
- **PianoWithOneShadowHand**: A single robotic hand (left or right) plays the piano. Simpler than the two-hand version but still challenging.
- **PianoWithShadowHands**: Two robotic hands play the piano. The most complex and realistic scenario.

### How do I select which pieces of music to play?

You can select music from the built-in datasets or provide your own MIDI files:

```python
from robopianist.music import load
from robopianist.tasks import piano_with_shadow_hands

# Using a built-in MIDI
midi = load("rousseau_bach_prelude")

# Or load your own MIDI file
# midi = load("/path/to/your/midi_file.mid")

# Create a task with this MIDI
task = piano_with_shadow_hands.PianoWithShadowHands(midi=midi)
```

### Can I adjust the difficulty of the tasks?

Yes, you can adjust difficulty through several parameters:

1. **MIDI selection**: Choose simpler or more complex pieces
2. **Tempo adjustment**: Slow down complex pieces using the `stretch` method
3. **Task configuration**: Modify reward weights, observation spaces, and termination conditions

Example for slowing down a piece:

```python
midi = load("rousseau_chopin_ballade")
slower_midi = midi.stretch(factor=1.5)  # 50% slower
```

## MIDI and Music Processing

### How do I use my own MIDI files?

You can load custom MIDI files using the `load` function:

```python
from robopianist.music import load

# Load a custom MIDI file
midi = load("/path/to/your/midi_file.mid")

# Use it in a task
from robopianist.tasks import piano_with_shadow_hands
task = piano_with_shadow_hands.PianoWithShadowHands(midi=midi)
```

### How can I preprocess MIDI files for better performance?

You can preprocess MIDI files in several ways:

```python
from robopianist.music import load

midi = load("your_midi_file")

# Adjust speed
slower_midi = midi.stretch(factor=1.5)  # 50% slower

# Transpose to a different key
transposed_midi = midi.transpose(amount=2)  # Up 2 semitones

# Remove silence at the beginning and end
trimmed_midi = midi.trim_silence()
```

### What MIDI datasets are included with RoboPianist?

RoboPianist includes:

1. **Rousseau performances**: High-quality piano performances
2. **PIG dataset**: Piano performances with fingering annotations
3. **Debug MIDIs**: Simple examples for testing

```mermaid
graph TD
    A["MIDI Sources in RoboPianist"] --> B["Rousseau MIDIs
    (music.DEBUG_MIDIS)"]
    A --> C["PIG Dataset
    (music.PIG_MIDIS)"]
    A --> D["Custom MIDIs
    (User Provided)"]
    
    C --> E["PIG Dataset Preprocessing
    (CLI tools)"]
    E --> F["pig_single_finger"]
    
    B --> G["music.load()"]
    F --> G
    D --> G
    
    G --> H["MidiFile Object
    (Can be manipulated)"]
    H --> I["Used by Piano Tasks"]
```

## Shadow Hands and Control

### Can I modify the shadow hand model?

Yes, you can modify several aspects of the shadow hand models:

```python
from robopianist.models.hands import ShadowHand
from robopianist.models.hands.hand import HandSide

# Create a custom shadow hand
hand = ShadowHand(
    side=HandSide.RIGHT,  # RIGHT or LEFT
    primitive_fingertip_collisions=True,  # Simplified collision geometry
    reduced_action_space=True  # Fewer degrees of freedom
)
```

### Why are the shadow hands not reaching the keys properly?

Poor key reaching could be due to:

1. **Action scaling**: Make sure your actions are properly scaled to the hand's range
2. **Initial position**: Check if the hand's initial position is appropriate
3. **Reward function**: Ensure your reward function encourages proper key pressing

You can visualize the expected hand positions using the fingering trajectory:

```python
from robopianist.music import NoteTrajectory
trajectory = NoteTrajectory.from_midi(midi)
# Then inspect trajectory.notes and trajectory.fingerings
```

## Advanced Usage

### How do I record videos of the piano playing?

You can record videos using the DMC video wrapper:

```python
from robopianist.wrappers import DMCVideoRecorder

# Create your environment first
# env = ...

# Wrap it with the video recorder
video_env = DMCVideoRecorder(
    env,
    save_dir="/path/to/save/videos",
    filename_prefix="piano_performance",
    record_every=1
)
```

### Can I use RoboPianist with reinforcement learning frameworks?

Yes, RoboPianist environments follow the standard DM Control interface and can be used with frameworks like:

- JAX + Flax
- PyTorch
- TensorFlow

Each environment provides standardized `action_spec()` and `observation_spec()` methods that define the interface for RL algorithms.

### How do I access pixel observations for vision-based agents?

Use the pixel observations wrapper:

```python
from robopianist.wrappers import PixelObservationWrapper

# Create your environment first
# env = ...

# Wrap it with the pixel observation wrapper
pixel_env = PixelObservationWrapper(
    env,
    pixels_only=False,  # Set to True to discard non-pixel observations
    render_kwargs={
        "width": 640,
        "height": 480,
        "camera_id": 0
    }
)
```

## Troubleshooting

```mermaid
flowchart TD
    A["Error or Issue"] --> B{"Installation Error?"}
    B -- Yes --> C{"FluidSynth Error?"}
    B -- No --> D{"Runtime Error?"}
    
    C -- Yes --> E["Install FluidSynth:
    apt-get/brew install fluidsynth"]
    C -- No --> F{"ffi_type_uint32 Error?"}
    
    F -- Yes --> G["Add LD_PRELOAD to .bashrc"]
    F -- No --> H["Check Dependencies"]
    
    D -- Yes --> I{"No Sound?"}
    D -- No --> J{"Performance Issue?"}
    
    I -- Yes --> K["Check Soundfont Path
    and Audio Device"]
    I -- No --> L{"Shadow Hand Issues?"}
    
    L -- Yes --> M["Check Action Scaling
    and Initial Position"]
    L -- No --> N["Check MIDI File"]
    
    J -- Yes --> O["Try Stretching MIDI
    or Simplifying Task"]
    J -- No --> P["Check Documentation
    for Specific Issue"]
```

### Common errors and their solutions

| Error | Possible Cause | Solution |
|-------|----------------|----------|
| `ImportError: Couldn't find the FluidSynth library` | FluidSynth not installed | Install FluidSynth for your OS |
| `OSError: undefined symbol ffi_type_uint32` | Library conflict with libffi | Add LD_PRELOAD to your .bashrc |
| No sound output | Incorrect soundfont path or audio device | Check `SF2_PATH` and audio output device |
| Shadow hands not pressing keys correctly | Action scaling or initial position issues | Verify action ranges and hand positioning |
| `KeyError` when loading MIDI | MIDI file not found in built-in datasets | Use full path for custom MIDIs |
| Poor simulation performance | Resource limitations | Try reducing rendering quality or using headless mode |

### How do I report bugs or request features?

If you encounter bugs or want to request features:

1. Check the existing [GitHub issues](https://github.com/google-research/robopianist/issues)
2. Create a new issue with a detailed description
3. For bug reports, include:
   - Your operating system and Python version
   - Steps to reproduce the issue
   - Any error messages (full traceback)

For contributing code, see the [Development Guide](#5).