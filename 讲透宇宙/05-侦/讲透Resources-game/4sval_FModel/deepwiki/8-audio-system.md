<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 8 Audio System · fetched 2026-11-16 -->

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/ViewModels/AudioPlayerViewModel.cs](FModel/ViewModels/AudioPlayerViewModel.cs)
- [FModel/Views/AudioPlayer.xaml](FModel/Views/AudioPlayer.xaml)
- [FModel/Views/AudioPlayer.xaml.cs](FModel/Views/AudioPlayer.xaml.cs)
- [FModel/Views/Resources/Controls/Aed/HexColorVisualLineText.cs](FModel/Views/Resources/Controls/Aed/HexColorVisualLineText.cs)
- [FModel/Views/Resources/Controls/Aup/SourcePropertyChangedEventArgs.cs](FModel/Views/Resources/Controls/Aup/SourcePropertyChangedEventArgs.cs)
- [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs](FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs)
- [FModel/Views/Resources/Controls/Aup/Timeclock.cs](FModel/Views/Resources/Controls/Aup/Timeclock.cs)

</details>



## Purpose and Scope

The Audio System provides audio extraction, conversion, and playback capabilities for FModel. It handles multiple audio middleware formats (Wwise, FMod, CriWare), converts proprietary formats to standard WAV files, and provides an integrated audio player with spectrum visualization. This document covers audio file detection, extraction, conversion, and playback. For 3D audio events in the scene viewer, see [Animation System](#5.5). For general asset extraction, see [Loading & Extraction Pipeline](#3.3).

---

## Architecture Overview

The audio system consists of three primary subsystems: **Audio Providers** for parsing audio middleware formats, **Audio Extraction** for extracting and converting audio data, and **Audio Player** for playback and visualization.

### System Component Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        Extract["CUE4ParseViewModel.Extract()"]
        CheckExport["CUE4ParseViewModel.CheckExport()"]
        AudioFolder["MainWindow.OnFolderAudioClick()"]
    end
    
    subgraph "Audio Providers"
        WwiseProvider["WwiseProvider<br/>Wwise Audio Banks"]
        FModProvider["FModProvider<br/>FMod Audio Banks"]
        CriWareProvider["CriWareProvider<br/>CriWare Audio Banks"]
    end
    
    subgraph "Format Parsers"
        WwiseReader["WwiseReader<br/>.bnk/.pck"]
        FModReader["FModReader<br/>.bank"]
        AwbReader["AwbReader<br/>.awb"]
        AcbReader["AcbReader<br/>.acb"]
    end
    
    subgraph "Export Types"
        UAkAudioEvent["UAkAudioEvent<br/>Wwise Events"]
        UFMODEvent["UFMODEvent<br/>FMod Events"]
        UFMODBank["UFMODBank<br/>FMod Banks"]
        USoundWave["USoundWave<br/>UE Sound Wave"]
        AtomTypes["USoundAtomCueSheet<br/>UAtomCueSheet<br/>USoundAtomCue<br/>UAtomWaveBank"]
    end
    
    subgraph "Conversion & Output"
        SaveAndPlaySound["SaveAndPlaySound()<br/>Convert & Save"]
        SoundConverter["SoundConverter<br/>Format Conversion"]
        AudioPlayerVM["AudioPlayerViewModel<br/>Playback & UI"]
    end
    
    subgraph "External Tools"
        VgmStream["vgmstream-cli.exe<br/>Multi-format Decoder"]
        CriwareDecoders["AdxDecoder<br/>HcaWaveStream"]
        RadaDec["radadec.exe<br/>binkadec.exe"]
    end
    
    Extract --> WwiseReader
    Extract --> FModReader
    Extract --> AwbReader
    Extract --> AcbReader
    Extract --> SaveAndPlaySound
    
    CheckExport --> UAkAudioEvent
    CheckExport --> UFMODEvent
    CheckExport --> UFMODBank
    CheckExport --> USoundWave
    CheckExport --> AtomTypes
    
    AudioFolder --> Extract
    
    UAkAudioEvent --> WwiseProvider
    UFMODEvent --> FModProvider
    UFMODBank --> FModProvider
    AtomTypes --> CriWareProvider
    
    WwiseProvider --> SaveAndPlaySound
    FModProvider --> SaveAndPlaySound
    CriWareProvider --> SaveAndPlaySound
    
    WwiseReader --> WwiseProvider
    FModReader --> FModProvider
    AwbReader --> CriWareProvider
    AcbReader --> CriWareProvider
    
    USoundWave --> SoundConverter
    SoundConverter --> SaveAndPlaySound
    
    SaveAndPlaySound --> AudioPlayerVM
    
    AudioPlayerVM --> VgmStream
    AudioPlayerVM --> CriwareDecoders
    AudioPlayerVM --> RadaDec
```

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:161-238](), [FModel/Views/AudioPlayer.xaml.cs:25-29]()

---

## Audio Format Support

FModel supports a wide range of audio formats through three categories: **audio middleware formats**, **raw audio formats**, and **Unreal Engine export types**. Detailed information on decoders and the conversion pipeline can be found in [Audio Format Support](#8.2).

### Supported Audio Formats Table

| Category | Format | Extension | Handler | Notes |
|----------|--------|-----------|---------|-------|
| **Wwise** | Sound Bank | `.bnk` | WwiseReader | Audio banks with media files |
| **FMod** | Sound Bank | `.bank` | FModReader | FMod audio banks |
| **CriWare** | AWB Archive | `.awb` | AwbReader | Audio Wave Bank |
| **CriWare** | ADX | `.adx` | AdxDecoder | ADPCM encoded |
| **CriWare** | HCA | `.hca` | HcaWaveStream | High Compression Audio |
| **Raw** | WEM | `.wem` | vgmstream | Wwise encoded media |
| **Standard** | WAV | `.wav` | Native | PCM/ADPCM wave files |
| **Standard** | OGG | `.ogg` | NVorbis | Ogg Vorbis |
| **UE** | Sound Wave | - | USoundWave | Unreal Engine sound export |

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:226-226](), [FModel/Views/AudioPlayer.xaml.cs:62-62](), [FModel/ViewModels/AudioPlayerViewModel.cs:17-19]()

---

## Audio Player System

The `AudioPlayerViewModel` is the central hub for audio playback, managing the current playlist, output devices, and real-time spectrum analysis. For details on the UI and controls, see [Audio Player](#8.1).

### AudioPlayer Architecture

```mermaid
graph TB
    subgraph "AudioPlayerViewModel"
        Playlist["ObservableCollection<AudioFile><br/>_audioFiles"]
        SelectedFile["SelectedAudioFile<br/>Current selection"]
        PlayedFile["PlayedFile<br/>Currently playing"]
        
        AudioCommand["AudioCommand<br/>UI Commands"]
        
        SelectedDevice["SelectedAudioDevice<br/>MMDevice output"]
        
        Spectrum["SpectrumProvider<br/>FFT Analysis"]
        FftData["float[] FftData<br/>4096 samples"]
    end
    
    subgraph "CSCore Integration"
        WaveSource["IWaveSource<br/>_waveSource"]
        SoundOut["ISoundOut<br/>_soundOut (WasapiOut)"]
    end
    
    subgraph "Codec Factory"
        CustomCodec["CustomCodecFactory<br/>GetCodec(data, extension)"]
    end
    
    Playlist --> SelectedFile
    SelectedFile --> CustomCodec
    CustomCodec --> WaveSource
    WaveSource --> SoundOut
    WaveSource --> PlayedFile
    
    SelectedDevice --> SoundOut
```

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:161-217](), [FModel/ViewModels/AudioPlayerViewModel.cs:33-159]()

### AudioFile Model

The `AudioFile` class represents a single audio file in the playlist, tracking its metadata and playback status.

| Property | Type | Purpose |
|----------|------|---------|
| `Id` | int | Unique identifier in playlist |
| `FileName` | string | Display name |
| `Duration` | TimeSpan | Audio duration |
| `Position` | TimeSpan | Current playback position |
| `Encoding` | AudioEncoding | WAV format tag |
| `PlaybackState` | PlaybackState | Stopped/Playing/Paused |
| `Data` | byte[] | Raw audio bytes |

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:33-159]()

---

## Spectrum Visualization

The audio player provides real-time spectrum analysis. This is implemented via the `SpectrumProvider` which processes audio samples into FFT data for the UI.

### Spectrum Pipeline

```mermaid
graph LR
    WaveSource["IWaveSource<br/>Audio samples"]
    Notification["NotificationStream<br/>Callback on block read"]
    SpectrumAdd["SpectrumProvider.Add<br/>Accumulate samples"]
    TimerTick["TimerTick (10ms)<br/>UI update"]
    GetFft["Spectrum.GetFftData<br/>4096 float array"]
    UI["SpectrumAnalyzer<br/>UI Visualization"]
    
    WaveSource --> Notification
    Notification --> SpectrumAdd
    TimerTick --> GetFft
    GetFft --> UI
```

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:173-174](), [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:129-146](), [FModel/ViewModels/AudioPlayerViewModel.cs:210-210]()

---

## Integration Points

The audio system integrates with several other FModel subsystems:

| Subsystem | Integration | Description |
|-----------|-------------|-------------|
| **User Settings** | `UserSettings.Default` | Persists volume, device ID, and keybindings [FModel/Views/AudioPlayer.xaml.cs:42-57]() |
| **Discord RPC** | `DiscordService` | Updates presence with currently playing track [FModel/Views/AudioPlayer.xaml.cs:34-34]() |
| **UI System** | `AdonisWindow` | The player is a dedicated window with search and playlist filtering [FModel/Views/AudioPlayer.xaml:1-13]() |
| **CriWare** | `CUE4Parse.UE4.CriWare` | Decoders for proprietary ADX/HCA formats [FModel/ViewModels/AudioPlayerViewModel.cs:17-19]() |

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:163-163](), [FModel/Views/AudioPlayer.xaml.cs:34-42]()

---

