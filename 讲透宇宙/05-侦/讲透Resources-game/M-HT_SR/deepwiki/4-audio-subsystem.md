<!-- source: DeepWiki mcp.deepwiki.com · repo M-HT/SR · page 4 Audio Subsystem · fetched 2026-11-16 -->

# Audio Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/Albion-music-midiplugin.c](games/Albion/SR-Main/Albion-music-midiplugin.c)
- [games/Albion/SR-Main/Albion-music-midiplugin2.c](games/Albion/SR-Main/Albion-music-midiplugin2.c)
- [games/Albion/SR-Main/midi-plugins.h](games/Albion/SR-Main/midi-plugins.h)
- [games/Battle Isle 3/SR-BI3/SDImidi.c](games/Battle Isle 3/SR-BI3/SDImidi.c)
- [games/Battle Isle 3/SR-BI3/main.c](games/Battle Isle 3/SR-BI3/main.c)
- [games/Battle Isle 3/SR-BI3/midi-plugins.h](games/Battle Isle 3/SR-BI3/midi-plugins.h)
- [games/Warcraft/SR-War/Warcraft-music-midiplugin.c](games/Warcraft/SR-War/Warcraft-music-midiplugin.c)
- [games/Warcraft/SR-War/Warcraft-music-midiplugin2.c](games/Warcraft/SR-War/Warcraft-music-midiplugin2.c)
- [games/Warcraft/SR-War/midi-plugins.h](games/Warcraft/SR-War/midi-plugins.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin2.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin2.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/midi-plugins.h](games/X-Com - Terror from the Deep/SR-Xcom2/midi-plugins.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin2.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin2.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/midi-plugins.h](games/X-Com - Ufo Defense/SR-Xcom1/midi-plugins.h)
- [midi-plugins/midi-plugins.h](midi-plugins/midi-plugins.h)
- [midi-plugins/xcom12/include/emu_x86.h](midi-plugins/xcom12/include/emu_x86.h)
- [midi-plugins/xcom12/src/dosbox_opl/opl.cpp](midi-plugins/xcom12/src/dosbox_opl/opl.cpp)

</details>



The Audio Subsystem provides a modular architecture for MIDI and digital audio playback across all recompiled games. Because the original games relied on a variety of DOS-era sound drivers (Miles Sound System, HMI, etc.), the runtime layer abstracts these into a plugin-based system. This allows the games to support modern backends like BASSMIDI, WildMIDI, ALSA, and Windows MIDI Services, as well as specialized emulators for OPL3 and Roland MT-32 hardware.

### High-Level Architecture

The system is divided into two primary plugin generations and a set of game-specific emulated drivers. Games load these plugins as dynamic libraries (`.so` or `.dll`) at runtime based on the user's configuration in the `.cfg` file.

Title: Audio Architecture Overview
```mermaid
graph TD
    subgraph "Game Runtime"
        G[Game Logic] --> |"MidiPlugin_Startup"| ML["Plugin Loader"]
        G --> |"MidiPlugin_MusicPlayer"| AT["Audio Thread / SDL_callback"]
    end

    subgraph "Plugin Interface v1 (midi-plugins)"
        ML --> |"initialize_midi_plugin"| P1["General MIDI Plugins"]
        P1 --> |"midi_plugin_functions"| AT
    end

    subgraph "Plugin Interface v2 (midi-plugins2)"
        ML --> |"midi_plugin2_initialize"| P2["Platform MIDI Plugins"]
        P2 --> |"midi_plugin2_functions"| AT
    end

    subgraph "Specialized Drivers"
        ML --> |"emu_x86"| P3["X-Com DOS Driver Plugins"]
    end

    P1 --- W[WildMIDI]
    P1 --- B[BASSMIDI]
    P1 --- A[ADLMIDI]
    
    P2 --- AL[ALSA]
    P2 --- WM[Windows MIDI]
    P2 --- CM[CoreMIDI]

    P3 --- OPL[Nuked OPL3]
    P3 --- MT[Munt MT-32]
```
**Sources:** [games/Battle Isle 3/SR-BI3/SDImidi.c:72-81](), [games/Albion/SR-Main/Albion-music-midiplugin.c:87-93](), [midi-plugins/midi-plugins.h:48-58]()

---

### Plugin Interfaces

The system utilizes two distinct interfaces to handle different audio output strategies.

#### 1. General MIDI Interface (v1)
The `midi_plugin_functions` struct defines a stream-based interface. The plugin is responsible for synthesizing MIDI data into PCM audio buffers, which the game then mixes or sends to the host audio device (usually via SDL2).

| Function | Purpose |
| :--- | :--- |
| `open_buffer` | Loads MIDI data from memory into the plugin. |
| `get_data` | Renders a chunk of PCM audio from the loaded MIDI. |
| `set_master_volume` | Adjusts the synthesis volume (0-127). |
| `rewind_midi` | Resets playback to the beginning for looping. |

**Sources:** [midi-plugins/midi-plugins.h:48-56](), [games/Battle Isle 3/SR-BI3/SDImidi.c:129-132]()

#### 2. Platform MIDI Interface (v2)
The `midi_plugin2_functions` interface is designed for native OS MIDI sequencers. Unlike v1, these plugins do not return PCM data; they send MIDI events directly to system ports (e.g., ALSA sequencer or Windows MIDI Mapper). This is primarily used for external hardware or system-level software synths.

**Sources:** [games/Warcraft/SR-War/Warcraft-music-midiplugin2.c:132-157](), [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin2.c:250-280]()

---

### Plugin Categories

#### [General MIDI Plugins (WildMIDI, BASSMIDI, ADLMIDI)](#4.1)
These plugins implement the v1 interface. They are used when the user wants the game to handle its own synthesis using SoundFonts (`.sf2`), GUS patches, or OPL3 emulation. 
*   **WildMIDI:** Uses Gravis UltraSound patches.
*   **BASSMIDI:** Uses high-quality SoundFonts via the BASS library.
*   **ADLMIDI:** Provides OPL3 FM synthesis via libADLMIDI.

For details, see [General MIDI Plugins (WildMIDI, BASSMIDI, ADLMIDI)](#4.1).

#### [Platform MIDI Plugins (ALSA, Windows, CoreMIDI)](#4.2)
These plugins implement the v2 interface. They allow the recompiled games to communicate with the host operating system's MIDI infrastructure. They include features for MT-32 SysEx handling and "GM-on-MT32" mapping for games like X-Com that have specific Roland MT-32 soundtracks.

For details, see [Platform MIDI Plugins (ALSA, Windows, CoreMIDI)](#4.2).

#### [X-Com Game-Specific Audio Plugins (OPL3, MT-32, AWE32)](#4.3)
Unique to the X-Com recompiled binaries, these plugins utilize a lightweight 16-bit x86 emulator (`emu_x86`) to execute the original DOS `.ADV` or `.MDI` sound drivers. This ensures 100% bit-perfect reproduction of the original game's audio behavior, including specific OPL3 register writes and AWE32 initialization sequences.

For details, see [X-Com Game-Specific Audio Plugins (OPL3, MT-32, AWE32)](#4.3).

---

### Runtime Selection and Loading

At startup, the game runtime checks the `Game_MidiSubsystem` variable (derived from the configuration file) to determine which plugin to load.

Title: MIDI Plugin Selection Logic
```mermaid
graph LR
    Start["MidiPlugin_Startup"] --> Subsys{Game_MidiSubsystem}
    Subsys -->|1-10| V1["Load midi-plugins (v1)"]
    Subsys -->|11-23| V2["Load midi-plugins2 (v2)"]
    
    V1 --> Name1{Plugin ID}
    Name1 -->|1| WM1["midi-wildmidi"]
    Name1 -->|2| BM1["midi-bassmidi"]
    Name1 -->|3| AM1["midi-adlmidi"]
    
    V2 --> Platform{OS / ID}
    Platform -->|11/21| Win["midi2-windows"]
    Platform -->|12/22| Lin["midi2-alsa"]
    Platform -->|13/23| Mac["midi2-coremidi"]
```

**Sources:** [games/Warcraft/SR-War/Warcraft-music-midiplugin2.c:94-122](), [games/Battle Isle 3/SR-BI3/SDImidi.c:2038-2080]()

---

