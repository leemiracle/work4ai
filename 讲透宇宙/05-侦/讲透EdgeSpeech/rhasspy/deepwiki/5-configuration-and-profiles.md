<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 5 Configuration and Profiles · fetched 2026-11-25 -->

# Configuration and Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/about.md](docs/about.md)
- [docs/command-listener.md](docs/command-listener.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/master-plan.md](docs/master-plan.md)
- [docs/profiles.md](docs/profiles.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [mkdocs.yml](mkdocs.yml)
- [requirements.txt](requirements.txt)

</details>



Rhasspy utilizes a profile-based configuration system that allows users to customize various aspects of the voice assistant. This document explains how profiles work, how they're structured, and how to configure Rhasspy for different languages and use cases. For information about training custom voice commands within a profile, see [Training](#5.1).

## What Is a Profile?

A profile in Rhasspy is a collection of settings and files required for all aspects of voice assistant functionality, including:

- Wake word detection
- Speech transcription (speech-to-text)
- Intent recognition
- Text-to-speech synthesis
- Audio input/output configuration
- Custom voice commands

Each profile corresponds to a specific language (like English, German, or French) and contains optimized settings for that language.

```mermaid
graph TD
    Profile["Rhasspy Profile"] --> WakeWord["Wake Word Detection"]
    Profile --> STT["Speech to Text"]
    Profile --> NLU["Intent Recognition"]
    Profile --> TTS["Text to Speech"]
    Profile --> AudioIO["Audio Input/Output"]
    Profile --> Training["Training Data"]
    
    Training --> Sentences["sentences.ini"]
    Training --> Slots["Slot Lists"]
    Training --> CustomWords["custom_words.txt"]
    
    WakeWord --> WakeSettings["Wake Word Settings"]
    STT --> SpeechSettings["Speech Recognition Settings"]
    NLU --> IntentSettings["Intent Recognition Settings"]
    TTS --> SpeechSynthSettings["Text-to-Speech Settings"]
    AudioIO --> AudioSettings["Audio Device Settings"]
    
    class Profile,WakeWord,STT,NLU,TTS,AudioIO,Training emphasis
```

Sources: 
- [docs/profiles.md:1-9]()
- [README.md:67-72]()

## Profile Directory Structure

Rhasspy maintains two separate profile directories:

1. **System profile directory** (read-only) - Contains default profile files
2. **User profile directory** (read/write) - Contains user modifications and overrides

When a configuration setting is requested, Rhasspy first checks the user profile directory. If not found, it falls back to the system profile directory.

```mermaid
graph TD
    subgraph "Configuration Lookup"
        Start["Request Setting\n(e.g., wake word model)"] --> CheckUser["Check User Profile"]
        CheckUser -- "Found" --> UseUser["Use User Setting"]
        CheckUser -- "Not Found" --> CheckSystem["Check System Profile"]
        CheckSystem -- "Found" --> UseSystem["Use System Setting"]
        CheckSystem -- "Not Found" --> UseDefault["Use Default Setting"]
    end
```

Sources:
- [docs/profiles.md:9-36]()

### Default Profile Locations

The default locations for profile directories depend on how Rhasspy is installed:

| Installation Method | System Profile Location | User Profile Location |
|---------------------|-------------------------|----------------------|
| Virtual Environment | `rhasspy-profile/rhasspyprofile/profiles` | `$HOME/.config/rhasspy/profiles` |
| Docker | `/usr/lib/rhasspy-voltron/rhasspy-profile/rhasspyprofile/profiles` | Must be explicitly mapped with `-v /path/to/profiles:/profiles` |

Sources:
- [docs/profiles.md:20-28]()
- [docs/installation.md:27-35]()

## Profile Selection and Startup

When starting Rhasspy, you must specify a profile name with the `--profile` flag. This indicates which language and configuration set to use:

```
rhasspy --profile en   # Use English profile
```

In Docker, this is specified in the command line:

```
docker run -d -p 12101:12101 \
      --name rhasspy \
      --restart unless-stopped \
      -v "$HOME/.config/rhasspy/profiles:/profiles" \
      -v "/etc/localtime:/etc/localtime:ro" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
```

When Rhasspy starts with a specific profile, it:

1. Loads the global `defaults.json` configuration
2. Overlays the profile-specific `profile.json` on top
3. Overlays user-specific profile settings (if any)
4. Downloads required profile files if they don't exist locally

```mermaid
graph TD
    Start["Start Rhasspy\n--profile en"] --> LoadDefaults["Load defaults.json"]
    LoadDefaults --> LoadProfile["Load profile.json\n(e.g., en/profile.json)"]
    LoadProfile --> LoadUserProfile["Load User Profile\n(if exists)"]
    LoadUserProfile --> CheckFiles["Check Required Files"]
    CheckFiles -- "Missing" --> Download["Download Required Files"]
    CheckFiles -- "Present" --> Ready["Rhasspy Ready"]
    Download --> Ready
```

Sources:
- [docs/profiles.md:7-9]()
- [docs/installation.md:21-37]()
- [docs/profiles.md:34-49]()

## Profile Configuration Structure

A profile's configuration is stored in JSON format. The `profiles/defaults.json` contains default settings for all profiles, while each profile's `profile.json` (e.g., `profiles/en/profile.json`) contains language-specific overrides.

The profile configuration structure is organized by service area:

```mermaid
graph TD
    ProfileJson["profile.json"] --> WakeWord["wake.system"]
    ProfileJson --> STT["speech_to_text.system"]
    ProfileJson --> Intent["intent.system"]
    ProfileJson --> TTS["text_to_speech.system"]
    ProfileJson --> Dialog["dialogue.system"]
    ProfileJson --> Audio["microphone/sounds"]
    
    WakeWord --> WakeSettings["wake.*\n(wake word settings)"]
    STT --> STTSettings["speech_to_text.*\n(speech recognition settings)"]
    Intent --> IntentSettings["intent.*\n(intent recognition settings)"]
    TTS --> TTSSettings["text_to_speech.*\n(text-to-speech settings)"]
    Dialog --> DialogSettings["dialogue.*\n(dialogue management settings)"]
    Audio --> AudioSettings["Audio settings"]
    
    class ProfileJson emphasis
```

Sources:
- [docs/profiles.md:6-7]()
- [docs/reference.md:7-8]()

## Downloading Profile Artifacts

The first time Rhasspy loads a profile, it needs to download binary artifacts such as:

- Acoustic models for speech recognition
- Base dictionaries for pronunciation
- Pre-trained wake word models
- Text-to-speech voice models

These downloads are specified in each profile's `profile.json` file in the `download` section. After initial download, Rhasspy can operate completely offline.

Some files are compressed or split into multiple parts for GitHub hosting:

- Gzipped files need to be unzipped (`unzip = true`)
- Split files need to be recombined (`split` command)

Sources:
- [docs/profiles.md:35-50]()

## Main Profile Components

Each profile can configure different systems for each part of the voice assistant pipeline:

### Wake Word Detection

Available systems:
- Raven (all platforms)
- Pocketsphinx (most languages)
- Mycroft Precise (English)
- Porcupine (English)
- Snowboy (requires account)

```json
"wake": {
  "system": "raven",
  "raven": {
    "probability_threshold": 0.5
  }
}
```

### Speech to Text

Available systems:
- Pocketsphinx (most languages)
- Kaldi (selected languages)
- DeepSpeech (selected languages)
- Remote HTTP Server

```json
"speech_to_text": {
  "system": "pocketsphinx",
  "pocketsphinx": {
    "acoustic_model": "acoustic_model",
    "base_dictionary": "base_dictionary.txt",
    "custom_words": "custom_words.txt",
    "dictionary": "dictionary.txt",
    "language_model": "language_model.txt"
  }
}
```

### Intent Recognition

Available systems:
- Fsticuffs (all languages)
- Fuzzywuzzy (all languages)
- Adapt (all languages)
- Flair (selected languages)
- Rasa NLU (requires extra software)

```json
"intent": {
  "system": "fsticuffs",
  "fsticuffs": {
    "intent_graph": "intent.pickle.gz"
  }
}
```

### Text to Speech

Available systems:
- eSpeak (all languages)
- Flite (English, Hindi)
- PicoTTS (selected languages)
- NanoTTS (selected languages)
- MaryTTS (requires server)
- OpenTTS (requires server)
- Google WaveNet (requires internet)
- Larynx (selected languages)

```json
"text_to_speech": {
  "system": "espeak",
  "espeak": {
    "voice": "en"
  }
}
```

Sources:
- [docs/reference.md:10-36]()
- [docs/speech-to-text.md:5-11]()
- [docs/wake-word.md:16-20]()
- [docs/text-to-speech.md:5-25]()

## Modifying a Profile

There are two main ways to modify a profile:

1. **Web Interface**: Settings can be adjusted through Rhasspy's web UI
2. **Manual Editing**: Edit the profile's JSON file directly

When you modify settings through the web UI, Rhasspy saves them to the user profile directory. For example, adding custom sentences through the web interface saves them to `$HOME/.config/rhasspy/profiles/<language>/sentences.ini`.

```mermaid
graph TD
    subgraph "Profile Modification Flow"
        UI["Web Interface Settings\n(e.g., Wake Word Sensitivity)"] --> SaveSettings["Save Settings"]
        SaveSettings --> CheckUserDir["Check User Profile Directory"]
        CheckUserDir -- "Exists" --> WriteFile["Write profile.json"]
        CheckUserDir -- "Doesn't Exist" --> CreateDir["Create User Profile Directory"]
        CreateDir --> WriteFile
        
        Manual["Manual File Editing"] --> UserProfileFiles["Edit Files in User Profile Directory"]
    end
```

Sources:
- [docs/profiles.md:29-33]()
- [docs/installation.md:35-37]()

## Profiles and Multi-Site Architecture

Rhasspy supports a multi-site architecture where one central server handles the heavy processing while satellite devices handle audio input/output and wake word detection. Profiles play a key role in this setup:

```mermaid
graph TD
    subgraph "Central Server"
        ServerProfile["Server Profile\n--profile en"] --> STT["Speech Recognition"]
        ServerProfile --> Intent["Intent Recognition"]
        ServerProfile --> TTS["Text to Speech"]
    end
    
    subgraph "Satellite Site 1"
        SatProfile1["Satellite Profile\n--profile en"] --> Wake1["Wake Word Detection"]
        SatProfile1 --> Audio1["Audio Input/Output"]
    end
    
    subgraph "Satellite Site 2"
        SatProfile2["Satellite Profile\n--profile de"] --> Wake2["Wake Word Detection"]
        SatProfile2 --> Audio2["Audio Input/Output"]
    end
    
    Wake1 -- "Wake Word Detected\nMQTT" --> ServerProfile
    Audio1 -- "Audio Stream\nMQTT" --> STT
    TTS -- "Audio Response\nMQTT" --> Audio1
    
    Wake2 -- "Wake Word Detected\nMQTT" --> ServerProfile
    Audio2 -- "Audio Stream\nMQTT" --> STT
    TTS -- "Audio Response\nMQTT" --> Audio2
    
    class ServerProfile,SatProfile1,SatProfile2 emphasis
```

In this architecture, both the server and satellites use profiles, but they can be configured differently:

- Server: Full profile with speech recognition, intent recognition, and TTS
- Satellites: Minimal profile with just wake word and audio I/O settings

Sources:
- [README.md:133-136]()

## Common Profile Settings

These are some of the most frequently adjusted profile settings:

| Setting | Description | Example |
|---------|-------------|---------|
| `wake.system` | Wake word detection system | `"porcupine"` |
| `speech_to_text.system` | Speech recognition system | `"kaldi"` |
| `intent.system` | Intent recognition system | `"fsticuffs"` |
| `text_to_speech.system` | Text-to-speech system | `"nanotts"` |
| `microphone.system` | Microphone system | `"pyaudio"` |
| `sounds.system` | Sound output system | `"aplay"` |
| `dialogue.system` | Dialogue management system | `"rhasspy"` |

For a complete list of available settings, refer to the [Reference](#5) documentation.

Sources:
- [docs/reference.md:7-440]()

## Core Profile Files

Every profile contains several key files:

| File | Purpose |
|------|---------|
| `profile.json` | Profile-specific settings |
| `sentences.ini` | Voice command templates |
| `slots/` | Directory containing slot list files |
| `slot_programs/` | Directory containing slot generator programs |
| `converters/` | Directory containing custom converters |
| `custom_words.txt` | Custom word pronunciations |
| `dictionary.txt` | Full pronunciation dictionary |
| `intent.json` | Intent examples for some systems |

Custom voice commands are defined in `sentences.ini` using a template language. For more details on creating voice commands, see [Training](#5.1).

Sources:
- [docs/training.md:1-4]()
- [docs/profiles.md:39-40]()

## Profile Implementation

Under the hood, Rhasspy's profile system is implemented primarily in the `rhasspy-profile` component. The profile management code handles loading, merging, and saving profile settings.

```mermaid
graph TD
    subgraph "Code Architecture"
        Profile["RhasspyProfile Class"] --> LoadDefaults["Load defaults.json"]
        Profile --> LoadProfiles["Load profile.json"]
        Profile --> MergeSettings["Merge Settings"]
        Profile --> GetSetting["Get Setting Value"]
        Profile --> SetSetting["Set Setting Value"]
        Profile --> SaveProfile["Save Profile"]
        Profile --> DownloadFiles["Download Profile Files"]
        
        GetSetting --> SiteID["Get Site ID"]
        GetSetting --> ProfileVar["Get Profile-Specific Variable"]
        
        SetSetting --> WriteVar["Write Profile-Specific Variable"]
        SetSetting --> TriggerReload["Trigger System Reload"]
    end
```

Sources:
- [docs/profiles.md:35-50]()
- [README.md:177-178]()

## Language-Specific Considerations

Rhasspy supports many languages, each with varying levels of component support. When configuring a profile for a specific language, keep in mind:

1. Not all speech-to-text systems support all languages
2. Wake word systems have different language capabilities
3. Text-to-speech voices vary in quality across languages
4. Some languages require special handling for text processing

The table below shows component support for different languages:

| Language | Supported Wake Word Systems | Supported STT Systems | Supported TTS Systems |
|----------|----------------------------|----------------------|----------------------|
| English  | All                        | All                  | All                  |
| German   | Most                       | All                  | Most                 |
| French   | Most                       | All                  | Most                 |
| Italian  | Most                       | All                  | Several              |
| Spanish  | Most                       | All                  | Several              |
| Dutch    | Most                       | Pocketsphinx, Kaldi  | Several              |
| Russian  | Most                       | Pocketsphinx, Kaldi  | Several              |
| ... (other languages) | Varies       | Varies               | Varies               |

Sources:
- [docs/reference.md:10-36]()
- [README.md:78-128]()

## Conclusion

Rhasspy's profile system is fundamental to its flexibility across different languages and hardware platforms. By understanding how profiles work, you can customize Rhasspy to your specific needs, whether you're setting up a single device or a multi-site voice assistant network.

For more detailed information about specific components that are configured through profiles, see:
- [Wake Word Detection](#4.1)
- [Speech-to-Text](#4.2)
- [Intent Recognition](#4.3)
- [Text-to-Speech](#4.4)
- [Audio Input](#4.5)

---

