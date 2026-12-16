<!-- source: DeepWiki mcp.deepwiki.com · repo f4exb/dsdcc · page 4 Audio Processing · fetched 2026-11-16 -->

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_decoder.cpp](dsd_decoder.cpp)
- [dsd_mbe.cpp](dsd_mbe.cpp)
- [dsd_mbe.h](dsd_mbe.h)

</details>



This document covers the audio processing pipeline in dsdcc, which transforms decoded digital voice frames into PCM audio output. The system handles Multi-Band Excitation (MBE) voice decoding, audio post-processing, and output generation.

For information about specific MBE voice decoding implementation details, see [MBE Voice Decoding](#4.1). For protocol-specific voice frame handling, see [Digital Radio Protocols](#3).

## Audio Processing Architecture

The audio processing system centers around the `DSDMBEDecoder` class, which handles voice synthesis from digital radio protocols. Two decoder instances operate in parallel to support TDMA protocols like DMR that transmit multiple voice streams simultaneously.

```mermaid
graph TB
    subgraph "Protocol Decoders"
        DMR["DSDDMR"]
        NXDN["DSDNXDN"] 
        DPMR["DSDdPMR"]
        DSTAR["DSDDstar"]
        YSF["DSDYSF"]
    end
    
    subgraph "Audio Processing Core"
        MBE1["DSDMBEDecoder m_mbeDecoder1"]
        MBE2["DSDMBEDecoder m_mbeDecoder2"]
        MBELIB["mbelib Integration"]
    end
    
    subgraph "Audio Post-Processing"
        GAIN["Auto Gain Control"]
        UPSAMPLE["Upsampling Filter"]
        STEREO["Stereo Processing"]
    end
    
    subgraph "Output"
        BUFFER["Audio Buffer"]
        PCM["PCM S16LE Output"]
    end
    
    DMR --> MBE1
    DMR --> MBE2
    NXDN --> MBE1
    DPMR --> MBE1
    DSTAR --> MBE1
    YSF --> MBE1
    
    MBE1 --> MBELIB
    MBE2 --> MBELIB
    
    MBELIB --> GAIN
    GAIN --> UPSAMPLE
    UPSAMPLE --> STEREO
    STEREO --> BUFFER
    BUFFER --> PCM
```

Sources: [dsd_decoder.cpp:28-44](), [dsd_mbe.h:29-99]()

## MBE Voice Decoding Process

The `DSDMBEDecoder` class processes voice frames using the mbelib library when available. Different MBE rates are supported depending on the protocol:

| Protocol | MBE Rate | Frame Size | Sample Rate |
|----------|----------|------------|-------------|
| DMR | 3600x2450 | 4x24 bits | 8 kHz |
| D-Star | 3600x2400 | 4x24 bits | 8 kHz |
| NXDN | 3600x2450 | 4x24 bits | 8 kHz |
| P25 | 7200x4400 | 8x23 bits | 8 kHz |

The decoder handles two main voice processing paths:

```mermaid
graph TD
    VOICE_FRAME["Voice Frame Data"]
    FRAME_CHECK{"Frame Type?"}
    FRAME_PROC["processFrame()"]
    DATA_PROC["processData()"]
    MBE_LIB["mbelib Processing"]
    AUDIO_POST["processAudio()"]
    SAMPLES["160 Audio Samples @ 8kHz"]
    
    VOICE_FRAME --> FRAME_CHECK
    FRAME_CHECK -->|"Structured Frame"| FRAME_PROC
    FRAME_CHECK -->|"Raw Data"| DATA_PROC
    FRAME_PROC --> MBE_LIB
    DATA_PROC --> MBE_LIB
    MBE_LIB --> AUDIO_POST
    AUDIO_POST --> SAMPLES
```

Sources: [dsd_mbe.cpp:86-127](), [dsd_mbe.cpp:129-165]()

## Audio Post-Processing Pipeline

After MBE decoding produces 160 samples at 8 kHz, several post-processing stages enhance the audio output:

### Automatic Gain Control

The system implements adaptive gain control to maintain consistent audio levels across different signal conditions:

```mermaid
graph LR
    SAMPLES["160 Audio Samples"]
    DETECT["Peak Detection"]
    HISTORY["25-Frame History Buffer"]
    CALC["Gain Calculation"]
    APPLY["Gain Application"]
    OUTPUT["Gain-Adjusted Samples"]
    
    SAMPLES --> DETECT
    DETECT --> HISTORY
    HISTORY --> CALC
    CALC --> APPLY
    SAMPLES --> APPLY
    APPLY --> OUTPUT
```

The gain control algorithm maintains a history buffer (`m_aout_max_buf[25]`) to track peak levels and applies gradual gain adjustments to prevent audio artifacts.

Sources: [dsd_mbe.cpp:172-254]()

### Upsampling and Filtering

Audio can be upsampled from 8 kHz to higher sample rates (up to 7x upsampling for 56 kHz output):

```mermaid
graph TD
    INPUT["8kHz Audio Sample"]
    FILTER_HP["High-Pass Filter (optional)"]
    INTERP["Triangle Interpolation"]
    FILTER_LP["Low-Pass Filter"]
    OUTPUT["Upsampled Samples"]
    
    INPUT --> FILTER_HP
    FILTER_HP --> INTERP
    INTERP --> FILTER_LP
    FILTER_LP --> OUTPUT
```

The upsampling uses triangle interpolation with configurable low-pass and high-pass filtering via the `DSDMBEAudioInterpolatorFilter` class.

Sources: [dsd_mbe.cpp:264-285](), [dsd_mbe.cpp:364-487]()

### Stereo Processing

For TDMA protocols like DMR, the system can output separate audio streams to left and right channels:

```mermaid
graph LR
    DECODER1["m_mbeDecoder1 (Slot 1)"]
    DECODER2["m_mbeDecoder2 (Slot 2)"]
    CHANNEL_CTRL["Channel Control m_channels"]
    STEREO_OUT["Stereo PCM Output"]
    
    DECODER1 --> CHANNEL_CTRL
    DECODER2 --> CHANNEL_CTRL
    CHANNEL_CTRL --> STEREO_OUT
```

Channel routing is controlled by the `m_channels` bitmask: bit 0 for left channel, bit 1 for right channel.

Sources: [dsd_mbe.cpp:299-321](), [dsd_decoder.cpp:1198-1210]()

## Audio Configuration Interface

The `DSDDecoder` class provides methods to configure audio processing parameters:

### Gain Control Configuration

Audio gain can be set to automatic mode (value 0.0) or manual mode with specific gain values:

- `setAudioGain(0.0f)` - Enable automatic gain control
- `setAudioGain(value)` - Set manual gain factor

Sources: [dsd_decoder.cpp:222-250]()

### Upsampling Configuration

Upsampling factors from 0 (no upsampling) to 7 (56 kHz output):

- `setUpsampling(factor)` - Configure upsampling multiplier
- Output sample rates: 8k, 16k, 24k, 32k, 40k, 48k, 56k Hz

Sources: [dsd_decoder.cpp:265-278]()

### Stereo and TDMA Configuration

For protocols supporting multiple simultaneous voice streams:

- `setStereo(bool)` - Enable stereo output mode
- `setTDMAStereo(bool)` - Configure TDMA slot-to-channel mapping

Sources: [dsd_decoder.cpp:280-284](), [dsd_decoder.cpp:1198-1210]()

## Integration with Protocol Decoders

Protocol decoders feed voice data to the MBE decoders through the main decoder orchestration. The `DSDDecoder` maintains decoder states and routes voice frames appropriately:

```mermaid
graph TB
    PROTOCOL["Protocol Decoder"]
    VOICE_STATE["m_voice1On / m_voice2On"]
    MBE_READY["m_mbeDVReady1"]
    DECODER_SEL{"Select Decoder"}
    MBE1["m_mbeDecoder1"]
    MBE2["m_mbeDecoder2"]
    
    PROTOCOL --> VOICE_STATE
    VOICE_STATE --> MBE_READY
    MBE_READY --> DECODER_SEL
    DECODER_SEL -->|"Slot 1"| MBE1
    DECODER_SEL -->|"Slot 2"| MBE2
```

The system tracks voice activity states and manages decoder availability to ensure proper audio output continuity.

Sources: [dsd_decoder.cpp:1194-1196](), [dsd_decoder.cpp:34-35]()

---

