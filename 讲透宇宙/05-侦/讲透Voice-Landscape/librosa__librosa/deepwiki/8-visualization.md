<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 8 Visualization · fetched 2026-12-09 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/display.py](librosa/display.py)
- [tests/test_display.py](tests/test_display.py)

</details>



The visualization module in librosa provides tools for displaying audio data, features, and other analytical results through intuitive visualizations. This module serves as the bridge between librosa's audio processing capabilities and matplotlib's plotting functionality, enabling users to create informative visualizations of audio analysis results.

This document covers the visualization capabilities in librosa, including spectrogram displays, waveform visualization, axis formatting, and utility functions. For information about specific audio feature extraction see [Feature Extraction](#4).

## Core Components

The visualization system in librosa is centered around two main display functions, along with specialized formatters for axis labels and utility functions:

```mermaid
graph TD
    Display["librosa.display"] --> VisFunc["Visualization Functions"]
    Display --> AxisFormat["Axis Formatters"]
    Display --> Misc["Miscellaneous"]
    
    VisFunc --> specshow["specshow()"]
    VisFunc --> waveshow["waveshow()"]
    
    AxisFormat --> TimeAxis["Time Formatters"]
    AxisFormat --> FreqAxis["Frequency Formatters"]
    AxisFormat --> NoteAxis["Note Formatters"]
    AxisFormat --> OtherAxis["Other Formatters"]
    
    TimeAxis --> TimeFormatter["TimeFormatter"]
    
    FreqAxis --> LogHzFormatter["LogHzFormatter"]
    
    NoteAxis --> NoteFormatter["NoteFormatter"]
    NoteAxis --> SvaraFormatter["SvaraFormatter"]
    NoteAxis --> FJSFormatter["FJSFormatter"]
    NoteAxis --> ChromaFormatter["ChromaFormatter"]
    NoteAxis --> ChromaSvaraFormatter["ChromaSvaraFormatter"]
    NoteAxis --> ChromaFJSFormatter["ChromaFJSFormatter"]
    
    OtherAxis --> TonnetzFormatter["TonnetzFormatter"]
    
    Misc --> cmap["cmap()"]
    Misc --> AdaptiveWaveplot["AdaptiveWaveplot"]
```

Sources: [librosa/display.py:1-79]()

## Data Flow for Visualization

Librosa's visualization functions work with various types of audio data, from raw waveforms to complex spectral features:

```mermaid
flowchart LR
    Audio["Audio Signal (y, sr)"] --> A["Time-Domain Processing"]
    Audio --> B["Frequency-Domain Processing"]
    
    A --> A1["Raw Waveform"]
    A --> A2["Temporal Features"]
    
    B --> B1["STFT / CQT / Mel"]
    B --> B2["Spectral Features"]
    
    A1 --> C1["waveshow()"]
    A2 --> C2["specshow()"]
    B1 --> C2
    B2 --> C2
    
    C1 --> D["Matplotlib Figure"]
    C2 --> D
```

Sources: [librosa/display.py:924-1258](), [librosa/display.py:1834-2096]()

## Main Visualization Functions

### specshow

The `specshow` function is the primary tool for visualizing spectrogram-like data. It handles a wide variety of spectral representations including STFTs, mel spectrograms, chromagrams, and other feature matrices.

```python
librosa.display.specshow(data, x_axis=None, y_axis=None, sr=22050, hop_length=512, ...)
```

Key features:
- Flexible axis formatting with time, frequency, note, and other scales
- Automatic colormap selection based on data characteristics
- Rich customization options to control visual appearance
- Seamless integration with matplotlib

#### Axis Types

The `specshow` function supports multiple axis types through the `x_axis` and `y_axis` parameters:

| Category | Axis Types | Description |
|----------|------------|-------------|
| Time | `'time'`, `'h'`, `'m'`, `'s'`, `'ms'`, `'lag'` | Time displays in hours, minutes, seconds, milliseconds, or lag |
| Frequency | `'linear'`, `'log'`, `'hz'`, `'mel'`, `'cqt_hz'` | Frequency displays in linear or logarithmic scales |
| Pitch | `'chroma'`, `'cqt_note'`, `'fft_note'`, `'svara'` | Pitch displays using note names, svara names, or chroma classes |
| Other | `'tempo'`, `'frames'`, `'tonnetz'` | Specialized displays for other features |

Sources: [librosa/display.py:924-1258](), [librosa/display.py:879-913]()

### waveshow

The `waveshow` function visualizes audio waveforms in the time domain, with adaptive resolution based on the zoom level:

```python
librosa.display.waveshow(y, sr=22050, max_points=11025, axis='time', ...)
```

Key features:
- Adaptive display that shows individual samples when zoomed in
- Envelope display when zoomed out to maintain performance
- Support for both mono and stereo audio signals
- Time axis formatting options

Sources: [librosa/display.py:1834-2096]()

## Axis Formatters

Librosa includes specialized formatter classes that control how axis ticks are labeled. These formatters are automatically selected by `specshow` based on the axis type, but can also be used directly with matplotlib.

```mermaid
graph TD
    specshow["specshow()"] --> xaxis["x_axis parameter"]
    specshow --> yaxis["y_axis parameter"]
    
    xaxis --> xt["Time formatters"]
    xaxis --> xf["Frequency formatters"]
    xaxis --> xn["Note formatters"]
    xaxis --> xo["Other formatters"]
    
    yaxis --> yt["Time formatters"]
    yaxis --> yf["Frequency formatters"]
    yaxis --> yn["Note formatters"]
    yaxis --> yo["Other formatters"]
    
    xt --> TimeFormatter["TimeFormatter"]
    yt --> TimeFormatter["TimeFormatter"]
    
    xf --> LogHzFormatter["LogHzFormatter"]
    yf --> LogHzFormatter["LogHzFormatter"]
    
    xn --> ChromaFormatter["ChromaFormatter"]
    yn --> NoteFormatter["NoteFormatter"] 
    yn --> ChromaFormatter["ChromaFormatter"]
    
    xo --> TonnetzFormatter["TonnetzFormatter"]
    yo --> TonnetzFormatter["TonnetzFormatter"]
```

### Time Formatters

The `TimeFormatter` class handles time-based axis labels, automatically adjusting between milliseconds, seconds, minutes, and hours depending on the time scale:

```python
ax.xaxis.set_major_formatter(librosa.display.TimeFormatter(lag=False, unit=None))
```

Sources: [librosa/display.py:83-184]()

### Note and Frequency Formatters

Several formatters exist for musical representations:

- `NoteFormatter`: Formats frequency in musical note notation (e.g., C4, A#5)
- `SvaraFormatter`: Formats frequencies using Hindustani or Carnatic svara names
- `FJSFormatter`: Formats frequencies using Functional Just System notation
- `LogHzFormatter`: Formats logarithmic frequency axes in Hz
- `ChromaFormatter`: Formats pitch class (chroma) axes with note names
- `ChromaSvaraFormatter`: Formats chroma axes with svara names
- `ChromaFJSFormatter`: Formats chroma axes with FJS notation

Sources: [librosa/display.py:187-634]()

## Utility Functions and Classes

### cmap

The `cmap` function automatically selects appropriate matplotlib colormaps based on data characteristics:

```python
cmap = librosa.display.cmap(data, robust=True)
```

- Boolean data: grayscale colormap
- Data with both positive and negative values: diverging colormap
- Data with only positive or only negative values: sequential colormap

Sources: [librosa/display.py:804-861]()

### AdaptiveWaveplot

The `AdaptiveWaveplot` class manages dynamic waveform visualization, automatically switching between sample-based display (when zoomed in) and envelope-based display (when zoomed out):

```python
adaptive_plot = librosa.display.waveshow(y, sr=sr)  # Returns an AdaptiveWaveplot instance
```

This class is automatically created and managed by the `waveshow` function, providing efficient visualization regardless of the zoom level.

Sources: [librosa/display.py:638-802]()

## Example Usage

Below are common usage patterns for librosa's visualization functions:

### Basic Spectrogram Display

```python
import matplotlib.pyplot as plt
import librosa
import librosa.display

# Load audio and compute spectrogram
y, sr = librosa.load('audio_file.wav')
D = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)

# Display spectrogram
plt.figure(figsize=(10, 4))
librosa.display.specshow(D, y_axis='log', x_axis='time', sr=sr)
plt.colorbar(format='%+2.0f dB')
plt.title('Spectrogram')
plt.tight_layout()
```

### Mel Spectrogram with Note Axis

```python
# Compute mel spectrogram
S = librosa.feature.melspectrogram(y=y, sr=sr)
S_dB = librosa.amplitude_to_db(S, ref=np.max)

# Display with specific axis formatting
plt.figure(figsize=(10, 4))
librosa.display.specshow(S_dB, y_axis='mel', x_axis='time', sr=sr)
plt.colorbar(format='%+2.0f dB')
plt.title('Mel Spectrogram')
plt.tight_layout()
```

### Waveform Display

```python
# Basic waveform display
plt.figure(figsize=(10, 3))
librosa.display.waveshow(y, sr=sr)
plt.title('Waveform')
plt.tight_layout()

# Zoomed waveform to see samples
plt.figure(figsize=(10, 3))
ax = plt.axes()
librosa.display.waveshow(y, sr=sr, ax=ax)
ax.set(xlim=[1.0, 1.02])  # Zoom to 20ms section
plt.title('Waveform (Zoomed)')
plt.tight_layout()
```

## Integration with Matplotlib

Librosa's visualization functions integrate seamlessly with matplotlib, allowing for:

- Multiple plots in the same figure using subplots
- Customization of plot appearance using matplotlib parameters
- Integration with interactive matplotlib backends
- Creation of complex visualization layouts

All visualization functions accept an optional `ax` parameter to specify the matplotlib axes for drawing, allowing for precise control over plot placement and composition.

Sources: [librosa/display.py:924-1258](), [librosa/display.py:1834-2096](), [tests/test_display.py:726-761]()

---

