<!-- source: DeepWiki mcp.deepwiki.com · repo renpy/renpy · page 4 Audio System · fetched 2026-11-12 -->

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/audio/audio.py](renpy/audio/audio.py)
- [renpy/audio/filter.pxd](renpy/audio/filter.pxd)
- [renpy/audio/filter.pyx](renpy/audio/filter.pyx)
- [renpy/audio/music.py](renpy/audio/music.py)
- [renpy/audio/renpysound.pyx](renpy/audio/renpysound.pyx)
- [renpy/audio/sound.py](renpy/audio/sound.py)
- [renpy/audio/webaudio.py](renpy/audio/webaudio.py)
- [renpy/common/_audio.js](renpy/common/_audio.js)
- [renpy/common/_audio_filter.js](renpy/common/_audio_filter.js)
- [renpy/display/video.py](renpy/display/video.py)
- [sphinx/source/movie.rst](sphinx/source/movie.rst)

</details>



## Purpose and Scope

The Audio System manages all audio, voice, and video-synchronized sound playback within Ren'Py. It provides a robust, channel-based mixing architecture supporting multi-channel audio streams, real-time volume scaling, panning, fade transitions, queue management, and audio filtering. The system seamlessly abstracts platform differences, routing calls through desktop backends (SDL and FFmpeg) or web backends (WebAudio API and Emscripten bindings) [renpy/audio/audio.py:22-103](), [renpy/audio/renpysound.pyx:23-47]().

As a parent page, this document provides a high-level architectural overview of Ren'Py's audio infrastructure. For deep technical details, implementations, and API references, please refer to the following child pages:
- For channel setup, queue operations, and backend bindings, see [Channel Management and Playback](#4.1).
- For filter definitions, signal chains, and effect nodes, see [Audio Filters](#4.2).

Sources: [renpy/audio/audio.py:22-103](), [renpy/audio/renpysound.pyx:23-47]()

---

## System Architecture

The audio system bridges high-level script execution with low-level platform sound drivers through several modular layers:

```mermaid
graph TB
    subgraph "HighLevelAPI [renpy/audio/]"
        MusicModule["music.py<br/>renpy.audio.music"]
        SoundModule["sound.py<br/>renpy.audio.sound"]
    end
    
    subgraph "CoreLayer [renpy/audio/audio.py]"
        AudioClass["Channel<br/>class"]
        ContextClass["MusicContext<br/>class"]
        QueueClass["QueueEntry<br/>class"]
    end
    
    subgraph "BackendLayer"
        RenpySound["renpysound.pyx<br/>Desktop Backend"]
        WebAudio["webaudio.py<br/>Web Backend"]
    end
    
    subgraph "PlatformNative"
        SDLStream["SDL_IOStream<br/>renpy/pygame/iostream.pyx"]
        JSAudioAPI["_audio.js<br/>renpyAudio"]
    end
    
    MusicModule --> AudioClass
    SoundModule --> MusicModule
    AudioClass --> ContextClass
    AudioClass --> QueueClass
    AudioClass --> RenpySound
    AudioClass --> WebAudio
    RenpySound --> SDLStream
    WebAudio --> JSAudioAPI
```

**Architecture Overview**

Sources: [renpy/audio/music.py:22-46](), [renpy/audio/sound.py:22-46](), [renpy/audio/audio.py:133-214](), [renpy/audio/renpysound.pyx:55-80](), [renpy/audio/webaudio.py:30-43]()

---

## 4.1. Channel Management and Playback

Ren'Py organizes audio playback around named channels (such as `"music"`, `"sound"`, and `"voice"`). Each channel operates independently with its own queue of audio files, loop settings, volume modifiers, and rollback-aware states (`MusicContext`) [renpy/audio/audio.py:149-214](), [renpy/audio/audio.py:227-388](). Channels can be registered via `register_channel()` or configured automatically through `config.auto_channels` [renpy/audio/audio.py:884-1033](). Playback functions like `play()`, `queue()`, and `stop()` coordinate state transitions, handle synchronization flags such as `synchro_start`, and interface with underlying platform implementations [renpy/audio/music.py:36-196]().

Platform abstraction is achieved by routing commands either through the Cython/SDL desktop backend (`renpysound.pyx` and `renpysound_core.h`) or the Emscripten/WebAudio JavaScript bridge (`webaudio.py` and `_audio.js`) [renpy/audio/renpysound.pyx:58-96](), [renpy/audio/webaudio.py:37-129](). Video integration handles frame synchronizations and audio extraction for movie displayables [renpy/display/video.py:158-218]().

For comprehensive details on channel registration, the `Channel` class, playback methods, the `webaudio` module, FFmpeg/SDL integration, and `synchro_start`, see [Channel Management and Playback](#4.1).

```mermaid
graph LR
    UserCall["renpy.music.play()"] --> ChannelObj["Channel.enqueue()"]
    ChannelObj --> CheckBackend{Platform?}
    CheckBackend -->|Desktop| DesktopBackend["renpysound.play()<br/>renpy/audio/renpysound.pyx"]
    CheckBackend -->|Web| WebBackend["webaudio.play()<br/>renpy/audio/webaudio.py"]
    DesktopBackend --> SDL["SDL_IOStream<br/>renpy/pygame/iostream.pyx"]
    WebBackend --> JS["renpyAudio<br/>renpy/common/_audio.js"]
```

**Playback Routing Diagram**

Sources: [renpy/audio/music.py:36-154](), [renpy/audio/audio.py:227-388](), [renpy/audio/renpysound.pyx:118-163](), [renpy/audio/webaudio.py:133-204]()

---

## 4.2. Audio Filters

Audio filters allow real-time digital signal processing on audio channels, introducing effects like equalization, delays, comb filtering, crossfading, and reverberation [renpy/audio/filter.pyx:143-587](), [renpy/common/_audio_filter.js:130-265](). Filters operate on interleaved float sample buffers via the `AudioFilter` base class and its specialized subclasses, or map directly to WebAudio graph nodes (`BiquadFilterNode`, `DelayNode`, `GainNode`) in browser builds [renpy/audio/filter.pyx:42-141](), [renpy/common/_audio_filter.js:159-224]().

The `set_audio_filter()` API allows filters to be applied immediately or queued for subsequent tracks, utilizing an internal `Crossfade` mechanism to prevent audio popping artifacts during transitions [renpy/audio/music.py:659-694](), [renpy/audio/audio.py:729-756](). Multiple filters can be chained sequentially or mixed in parallel [renpy/audio/filter.pyx:194-213](), [renpy/common/_audio_filter.js:173-200]().

For deep technical coverage of the `AudioFilter` class, built-in filter types, filter application mechanics, JavaScript filter bridging, and filter chaining, see [Audio Filters](#4.2).

```mermaid
graph LR
    PythonFilter["AudioFilter<br/>renpy/audio/filter.pyx"] --> FilterList["FilterList<br/>renpy/audio/filter.pyx"]
    FilterList --> Sequence["Sequence / Biquad<br/>renpy/audio/filter.pyx"]
    PythonFilter --> JSBridge["renpyAudio.connectFilter<br/>renpy/common/_audio_filter.js"]
    JSBridge --> WebNodes["BiquadFilterNode / GainNode<br/>renpy/common/_audio_filter.js"]
```

**Filter Processing Architecture**

Sources: [renpy/audio/filter.pyx:102-141](), [renpy/audio/filter.pyx:162-213](), [renpy/common/_audio_filter.js:52-94](), [renpy/common/_audio_filter.js:159-172]()

---

## Summary and Configuration

The audio system is configured through engine variables like `config.sound`, `config.sound_sample_rate`, `config.fadeout_audio`, and `config.auto_channels` [renpy/audio/audio.py:1004-1096](). It integrates deeply with Ren'Py's rollback mechanism via `MusicContext` [renpy/audio/audio.py:149-214]() and the save/load pipeline.

Sources: [renpy/audio/audio.py:149-214](), [renpy/audio/audio.py:1004-1096]()

---

