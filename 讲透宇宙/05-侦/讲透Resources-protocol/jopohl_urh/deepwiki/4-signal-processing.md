<!-- source: DeepWiki mcp.deepwiki.com · repo jopohl/urh · page 4 Signal Processing · fetched 2026-11-16 -->

# Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/widgets/SignalFrame.py](src/urh/controller/widgets/SignalFrame.py)
- [src/urh/signalprocessing/Signal.py](src/urh/signalprocessing/Signal.py)
- [src/urh/ui/ui_signal_frame.py](src/urh/ui/ui_signal_frame.py)
- [src/urh/ui/views/TextEditProtocolView.py](src/urh/ui/views/TextEditProtocolView.py)
- [src/urh/util/FileOperator.py](src/urh/util/FileOperator.py)

</details>



This page documents the signal processing capabilities within Universal Radio Hacker (URH), focusing on how signals are acquired, visualized, and processed. This section covers the core signal processing functionality, while detailed information about specific representation formats can be found in [Signal Representation](#4.1) and details about demodulation methods are available in [Demodulation](#4.2).

## Signal Processing Overview

Signal processing in URH centers around the `Signal` class, which provides the foundation for loading, manipulating, and analyzing wireless signals. The application supports various input formats and offers multiple visualization and analysis tools.

```mermaid
flowchart TD
    subgraph "Signal Sources"
        SDR["SDR Hardware"]
        Files["Signal Files"]
        Network["Network Socket"]
    end

    subgraph "Signal Processing Core"
        Signal["Signal Class"]
        IQArray["IQArray"]
        SignalFrame["SignalFrame UI"]
    end

    subgraph "Signal Operations"
        Filter["Filtering"]
        Demod["Demodulation"]
        AutoDetect["Auto Detection"]
        Save["Save/Export"]
    end

    SDR --> Signal
    Files --> Signal
    Network --> Signal
    
    Signal --> |"Contains"| IQArray
    Signal --> |"Displayed in"| SignalFrame
    
    SignalFrame --> Filter
    SignalFrame --> Demod
    SignalFrame --> AutoDetect
    SignalFrame --> Save

    Filter --> Signal
    Demod --> |"quad_demod()"| Signal
    AutoDetect --> |"auto_detect()"| Signal
    Save --> |"save/save_as"| Signal
```

Sources: [src/urh/signalprocessing/Signal.py](), [src/urh/controller/widgets/SignalFrame.py]()

## Signal Class

The `Signal` class is the fundamental component for signal processing in URH. It encapsulates the raw signal data and provides methods for manipulating and analyzing the signal.

```mermaid
classDiagram
    class Signal {
        +IQArray iq_array
        +String name
        +float sample_rate
        +float noise_threshold
        +String modulation_type
        +int samples_per_symbol
        +int bits_per_symbol
        +float center
        +float center_spacing
        +quad_demod()
        +auto_detect()
        +filter_range()
        +save()
        +create_new()
    }
    
    class IQArray {
        +data
        +dtype
        +real
        +imag
        +magnitudes
        +from_file()
        +export_to_wav()
        +export_to_sub()
    }
    
    Signal --> "1" IQArray: contains
```

Sources: [src/urh/signalprocessing/Signal.py:21-665]()

The `Signal` class has several key attributes:

| Attribute | Description |
|-----------|-------------|
| `iq_array` | An `IQArray` containing the I/Q samples |
| `sample_rate` | The sample rate in Hz |
| `modulation_type` | The modulation type (ASK, FSK, PSK) |
| `samples_per_symbol` | Number of samples per symbol |
| `bits_per_symbol` | Number of bits per symbol (for higher-order modulations) |
| `noise_threshold` | Threshold for noise elimination |
| `center` | Center value for demodulation |

Sources: [src/urh/signalprocessing/Signal.py:41-104]()

## Signal Loading and File Formats

URH supports loading signals from various file formats:

```mermaid
flowchart TD
    Signal["Signal Constructor"] --> Complex["Complex File\n(.complex/.complex16s/etc.)"]
    Signal --> WAV["WAV File\n(.wav/.wave)"]
    Signal --> SUB["Flipper Zero RAW\n(.sub)"]
    Signal --> COCO["Compressed Complex\n(.coco)"]
    
    Complex --> |"__load_complex_file()"| IQArray["IQArray.from_file()"]
    WAV --> |"__load_wav_file()"| IQProcessing["Process WAV data"]
    SUB --> |"__load_sub_file()"| OOKProcessing["Process OOK data"]
    COCO --> |"__load_compressed_complex()"| TarExtract["Extract and load"]
```

Sources: [src/urh/signalprocessing/Signal.py:84-214](), [src/urh/util/FileOperator.py:19-59]()

The supported file formats include:

| Format | File Extension | Description |
|--------|----------------|-------------|
| Complex16 signed | .complex16s, .cs8 | 8-bit I/Q samples (int8) |
| Complex16 unsigned | .complex16u, .cu8 | 8-bit I/Q samples (uint8) |
| Complex32 signed | .complex32s, .cs16 | 16-bit I/Q samples (int16) |
| Complex32 unsigned | .complex32u, .cu16 | 16-bit I/Q samples (uint16) |
| Complex | .complex | 32-bit float I/Q samples |
| WAV | .wav, .wave | Waveform Audio File Format |
| SUB | .sub | Flipper Zero SubGHz RAW format |
| Compressed | .coco | Compressed complex file |

Sources: [src/urh/util/FileOperator.py:19-51]()

## Signal Visualization

URH provides multiple ways to visualize signals through the `SignalFrame` component:

```mermaid
flowchart LR
    SignalFrame["SignalFrame UI"] --> Views["View Selection"]
    Views --> Analog["Analog View"]
    Views --> Demodulated["Demodulated View"]
    Views --> Spectrogram["Spectrogram View"]
    Views --> IQ["I/Q View"]
    
    SignalFrame --> Controls["Signal Controls"]
    Controls --> Parameters["Parameter Controls\n- Modulation Type\n- Samples per Symbol\n- Center\n- Noise Threshold"]
    Controls --> ViewOptions["View Options\n- Y-Scale\n- X-Zoom\n- Selection"]
    Controls --> Processing["Processing Buttons\n- Filter\n- Auto-detect\n- Replay"]
```

Sources: [src/urh/controller/widgets/SignalFrame.py:58-187](), [src/urh/ui/ui_signal_frame.py:728-733]()

The signal visualization modes include:

1. **Analog View**: Shows the analog waveform of the signal
2. **Demodulated View**: Shows the demodulated signal
3. **Spectrogram View**: Shows a time-frequency representation
4. **I/Q View**: Shows the I and Q components separately

Sources: [src/urh/ui/ui_signal_frame.py:728-733](), [src/urh/controller/widgets/SignalFrame.py:952-975]()

## Signal Processing Operations

### Automatic Detection

URH can automatically detect signal parameters using the `auto_detect()` method:

```mermaid
flowchart TD
    AutoDetect["auto_detect()"] --> DetectModulation{"Detect\nModulation?"}
    AutoDetect --> DetectNoise{"Detect\nNoise?"}
    
    DetectModulation -->|"Yes"| ModulationEstimation["Estimate modulation type"]
    DetectNoise -->|"Yes"| NoiseEstimation["Estimate noise threshold"]
    
    ModulationEstimation --> Parameters["Update Signal Parameters"]
    NoiseEstimation --> Parameters
    
    Parameters --> Center["Set center"]
    Parameters --> Tolerance["Set tolerance"]
    Parameters --> BitLength["Set samples_per_symbol"]
```

Sources: [src/urh/signalprocessing/Signal.py:537-571](), [src/urh/controller/widgets/SignalFrame.py:978-1002]()

### Demodulation

The signal is demodulated using the `quad_demod()` method, which applies the appropriate demodulation algorithm based on the modulation type:

```mermaid
flowchart TD
    QuadDemod["quad_demod()"] --> CheckNoise{"Noise threshold\n< max_magnitude?"}
    
    CheckNoise -->|"Yes"| AFPDemod["afp_demod()\nCythonized function"]
    CheckNoise -->|"No"| ZeroArray["Return zero array"]
    
    AFPDemod --> ModulationType{"Modulation Type"}
    ModulationType -->|"ASK"| ASKDemod["ASK Demodulation"]
    ModulationType -->|"FSK"| FSKDemod["FSK Demodulation"]
    ModulationType -->|"PSK"| PSKDemod["PSK Demodulation"]
```

Sources: [src/urh/signalprocessing/Signal.py:474-484]()

### Filtering

The `filter_range()` method allows applying filtering to a specific range of the signal:

```mermaid
flowchart LR
    FilterRange["filter_range()"] --> ApplyFilter["Apply FIR filter\nto selected range"]
    ApplyFilter --> Redemodulate["Redemodulate\nfiltered range"]
    Redemodulate --> UpdateSignal["Update signal\nand UI"]
```

Sources: [src/urh/signalprocessing/Signal.py:642-651](), [src/urh/controller/widgets/SignalFrame.py:425-452]()

## Signal Manipulation

URH provides several methods for manipulating signals:

```mermaid
flowchart TD
    Signal["Signal"] --> Create["create_new()\nCreate new signal\nfrom selection"]
    Signal --> Delete["delete_range()\nDelete samples"]
    Signal --> Mute["mute_range()\nSet samples to zero"]
    Signal --> Crop["crop_to_range()\nKeep only selection"]
    Signal --> Insert["insert_data()\nInsert samples"]
```

Sources: [src/urh/signalprocessing/Signal.py:508-651]()

Each manipulation operation invalidates the signal cache and triggers UI updates to reflect the changes:

Sources: [src/urh/signalprocessing/Signal.py:653-657](), [src/urh/controller/widgets/SignalFrame.py:564-569]()

## Signal Export and Playback

URH allows saving signals in various formats and replaying them through SDR devices:

```mermaid
flowchart TD
    Export["Export Options"] --> SaveSignal["save_signal()\nSave in original format"]
    Export --> SaveAs["save_signal_as()\nSave with new name/format"]
    Export --> ExportDemod["export_demodulated()\nExport demodulated signal"]
    
    SaveSignal --> FileOperator["FileOperator.save_signal()"]
    SaveAs --> FileDialog["Ask file name and format"]
    FileDialog --> FileOperator
    ExportDemod --> WAVExport["Export as WAV"]
    ExportDemod --> SUBExport["Export as Flipper SUB"]
    
    Replay["btn_replay_clicked()"] --> SendDialog["Open Send Dialog"]
    SendDialog --> SDRDevice["Transmit via SDR device"]
```

Sources: [src/urh/controller/widgets/SignalFrame.py:594-638](), [src/urh/controller/widgets/SignalFrame.py:1004-1022](), [src/urh/util/FileOperator.py:183-208]()

## Signal Parameters

The `Signal` class contains various parameters that affect signal processing:

| Parameter | Method | Description |
|-----------|--------|-------------|
| `noise_threshold` | `set_noise_threshold()` | Threshold for noise elimination |
| `center` | `set_center()` | Center value for demodulation |
| `tolerance` | `set_tolerance()` | Error tolerance for pulse length detection |
| `samples_per_symbol` | `set_samples_per_symbol()` | Number of samples per symbol |
| `bits_per_symbol` | `set_bits_per_symbol()` | Number of bits per symbol |
| `center_spacing` | `set_center_spacing()` | Spacing between centers for higher-order modulations |
| `modulation_type` | `set_modulation_type()` | Modulation type (ASK, FSK, PSK) |

Sources: [src/urh/signalprocessing/Signal.py:215-330](), [src/urh/controller/widgets/SignalFrame.py:387-413]()

## Signal Frame UI Interaction

The `SignalFrame` class provides the UI for interacting with signals. It connects user actions to signal processing functions:

```mermaid
flowchart TD
    SignalFrame["SignalFrame"] --> GVSignal["gvSignal\nGraphicsView"]
    SignalFrame --> Controls["Parameter Controls"]
    SignalFrame --> Operations["Signal Operations"]
    
    GVSignal --> SelectionChanged["Selection changed"]
    GVSignal --> ZoomChanged["Zoom changed"]
    GVSignal --> SetCenter["Set center"]
    
    Controls --> ModulationChanged["Modulation changed"]
    Controls --> ParametersChanged["Parameters changed"]
    
    Operations --> FilterClicked["Filter clicked"]
    Operations --> AutoDetectClicked["Auto-detect clicked"]
    Operations --> ReplayClicked["Replay clicked"]
    
    SelectionChanged --> UpdateUI["Update UI"]
    ZoomChanged --> UpdateUI
    SetCenter --> UpdateSignal["Update Signal"]
    
    ModulationChanged --> UpdateSignal
    ParametersChanged --> UpdateSignal
    
    FilterClicked --> ApplyFilter["Apply filter"]
    AutoDetectClicked --> DetectParams["Detect parameters"]
    ReplayClicked --> SendSignal["Send signal"]
    
    ApplyFilter --> UpdateSignal
    DetectParams --> UpdateSignal
    SendSignal --> OpenSendDialog["Open Send Dialog"]
```

Sources: [src/urh/controller/widgets/SignalFrame.py:223-385](), [src/urh/controller/widgets/SignalFrame.py:978-1022]()

## Conclusion

The signal processing subsystem in URH provides comprehensive tools for loading, visualizing, manipulating, and analyzing wireless signals. The `Signal` class forms the core of this subsystem, with the `SignalFrame` providing the user interface for interaction. Through this interface, users can perform various signal processing operations, including demodulation, filtering, parameter detection, and signal manipulation.

For more detailed information about specific aspects of signal processing, refer to [Signal Representation](#4.1) and [Demodulation](#4.2).

---

