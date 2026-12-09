<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/Resemblyzer · page 6 Visualization Utilities · fetched 2026-12-09 -->

# Visualization Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_utils.py](demo_utils.py)

</details>



## Purpose and Scope

This page documents the visualization utilities included in the Resemblyzer library, which provide tools for visualizing voice embeddings, similarity matrices, speaker diarization results, and other voice analysis outputs. These utilities are primarily used in the demo applications to illustrate the capabilities of Resemblyzer's voice analysis features.

For information about the applications that use these utilities, see [Applications](#5). For details about voice embeddings that are being visualized, see [Voice Embeddings](#4).

## Overview of Visualization Functions

Resemblyzer includes several visualization functions in the `demo_utils.py` file:

| Function | Description | Primary Use Cases |
|----------|-------------|------------------|
| `plot_similarity_matrix()` | Visualizes similarity matrices between voice embeddings | Voice similarity comparison |
| `plot_histograms()` | Creates histogram visualizations of similarity scores | Fake speech detection, similarity distribution analysis |
| `plot_projections()` | Projects voice embeddings to 2D space using UMAP | Speaker clustering, embedding visualization |
| `interactive_diarization()` | Provides an interactive visualization of speaker diarization | Speaker diarization with audio playback |
| `plot_embedding_as_heatmap()` | Visualizes voice embeddings as heatmaps | Voice embedding analysis |
| `play_wav()` | Utility for playing audio WAV files | Supporting other visualizations |

Sources: [demo_utils.py:41-201]()

## Function Details

### Similarity Matrix Visualization

The `plot_similarity_matrix` function creates a visual representation of a similarity matrix between voice embeddings, allowing for quick identification of speakers and utterance similarities.

```python
plot_similarity_matrix(matrix, labels_a=None, labels_b=None, ax=None, title="")
```

Key parameters:
- `matrix`: 2D numpy array containing similarity scores
- `labels_a`: Optional labels for the x-axis (columns)
- `labels_b`: Optional labels for the y-axis (rows)
- `ax`: Matplotlib axis to plot on (creates new one if None)
- `title`: Plot title

The function uses a heat map visualization with the "inferno" colormap and a fixed color scale from 0.4 to 1.0 to emphasize meaningful differences in similarity scores.

Sources: [demo_utils.py:41-63]()

### Histogram Visualization

The `plot_histograms` function visualizes distributions of similarity scores, which is particularly useful for comparing similarity distributions between different speakers or for real vs. fake speech detection.

```python
plot_histograms(all_samples, ax=None, names=None, title="")
```

Key parameters:
- `all_samples`: List of arrays containing similarity scores
- `names`: Labels for each distribution
- `ax`: Matplotlib axis to plot on
- `title`: Plot title

The function plots overlapping histograms with density normalization and marks the median of each distribution with a dashed line.

Sources: [demo_utils.py:66-87]()

### Embedding Projections

The `plot_projections` function is used to visualize voice embeddings in a 2D space using UMAP dimensionality reduction.

```python
plot_projections(embeds, speakers, ax=None, colors=None, markers=None, 
                 legend=True, title="", **kwargs)
```

Key parameters:
- `embeds`: Voice embeddings to project
- `speakers`: Speaker labels for each embedding
- `colors`: Optional custom colors for different speakers
- `markers`: Optional marker styles for different speakers
- `legend`: Whether to show a legend
- `**kwargs`: Additional parameters passed to UMAP

The function reduces the high-dimensional embeddings to 2D coordinates and creates a scatter plot with different colors and markers for each speaker.

Sources: [demo_utils.py:90-116]()

### Interactive Diarization

The `interactive_diarization` function creates an animated visualization of speaker diarization results synchronized with audio playback.

```python
interactive_diarization(similarity_dict, wav, wav_splits, x_crop=5, show_time=False)
```

Key parameters:
- `similarity_dict`: Dictionary mapping speaker names to similarity arrays
- `wav`: The audio waveform
- `wav_splits`: Time segments for the visualization
- `x_crop`: Width of the visible window in seconds
- `show_time`: Whether to show time on the x-axis

This function provides a real-time visualization of who is speaking when, with confidence indicators based on similarity scores.

Sources: [demo_utils.py:119-182]()

### Embedding Heatmap Visualization

The `plot_embedding_as_heatmap` function visualizes a voice embedding as a 2D heatmap.

```python
plot_embedding_as_heatmap(embed, ax=None, title="", shape=None, color_range=(0, 0.30))
```

Key parameters:
- `embed`: Voice embedding to visualize
- `shape`: Optional shape to reshape the embedding to
- `color_range`: Range of values for the colormap
- `title`: Plot title

This visualization helps to interpret patterns in voice embeddings by representing the embedding values as colors in a grid.

Sources: [demo_utils.py:185-201]()

### Audio Playback Utility

The `play_wav` function is a utility for playing audio WAV files, used to support interactive visualizations.

```python
play_wav(wav, blocking=True)
```

Key parameters:
- `wav`: Audio waveform to play
- `blocking`: Whether to block execution until playback completes

The function uses the sounddevice library to play audio and includes error handling for environments where audio playback is not available.

Sources: [demo_utils.py:30-38]()

## Visualization Components and Relationships

The following diagram illustrates the relationships between visualization functions and the data they visualize:

```mermaid
graph TD
    subgraph "Voice Embedding Pipeline"
        AudioInput["Audio Input"]
        ProcessedWAV["Processed Waveform"]
        VoiceEmbedding["Voice Embedding"]
        SimilarityMatrix["Similarity Matrix"]
        
        AudioInput --> ProcessedWAV
        ProcessedWAV --> VoiceEmbedding
        VoiceEmbedding --> SimilarityMatrix
    end
    
    subgraph "Visualization Utilities (demo_utils.py)"
        playWav["play_wav()"]
        plotSimilarityMatrix["plot_similarity_matrix()"]
        plotHistograms["plot_histograms()"]
        plotProjections["plot_projections()"]
        interactiveDiarization["interactive_diarization()"]
        plotEmbeddingAsHeatmap["plot_embedding_as_heatmap()"]
    end
    
    AudioInput --> playWav
    VoiceEmbedding --> plotProjections
    VoiceEmbedding --> plotEmbeddingAsHeatmap
    SimilarityMatrix --> plotSimilarityMatrix
    SimilarityMatrix --> plotHistograms
    VoiceEmbedding --> interactiveDiarization
    playWav --> interactiveDiarization
```

Sources: [demo_utils.py:30-201]()

## Application-Visualization Integration

This diagram shows how the visualization utilities are integrated with the demo applications:

```mermaid
graph TD
    subgraph "Demo Applications"
        demo01["demo01_similarity.py"]
        demo02["demo02_diarization.py"]
        demo03["demo03_projection.py"]
        demo04["demo04_clustering.py"]
        demo05["demo05_fake_speech_detection.py"]
    end
    
    subgraph "Visualization Functions"
        plotSimilarityMatrix["plot_similarity_matrix()"]
        plotHistograms["plot_histograms()"]
        plotProjections["plot_projections()"]
        interactiveDiarization["interactive_diarization()"]
        plotEmbeddingAsHeatmap["plot_embedding_as_heatmap()"]
        playWav["play_wav()"]
    end
    
    subgraph "Core Components"
        voiceEncoder["VoiceEncoder"]
        audioProcessing["Audio Processing"]
    end
    
    voiceEncoder --> demo01
    voiceEncoder --> demo02
    voiceEncoder --> demo03
    voiceEncoder --> demo04
    voiceEncoder --> demo05
    
    audioProcessing --> demo01
    audioProcessing --> demo02
    audioProcessing --> demo03
    audioProcessing --> demo04
    audioProcessing --> demo05
    
    demo01 --> plotSimilarityMatrix
    demo02 --> interactiveDiarization
    demo03 --> plotProjections
    demo04 --> plotProjections
    demo05 --> plotHistograms
    
    interactiveDiarization --> playWav
```

Sources: [demo_utils.py:30-201]()

## Customization Options

Most visualization functions accept optional parameters for customization:

| Function | Customization Options |
|----------|----------------------|
| `plot_similarity_matrix()` | Custom axis labels, colormap range, title |
| `plot_histograms()` | Distribution names, color customization, title |
| `plot_projections()` | Markers, colors, legend visibility, UMAP parameters |
| `interactive_diarization()` | Time window width, time axis visibility |
| `plot_embedding_as_heatmap()` | Shape of the heatmap, color range, title |

Sources: [demo_utils.py:41-201]()

## Color Handling

The visualization utilities include predefined color schemes:

1. Default Matplotlib colors accessed via `plt.rcParams["axes.prop_cycle"].by_key()["color"]`
2. Custom color array defined in `_my_colors` with 14 distinct colors

These color schemes are used consistently across different visualizations to maintain uniformity in the visual representation of speakers and other categorical data.

Sources: [demo_utils.py:11-27]()

## Integration with External Libraries

The visualization utilities leverage several external libraries:

- **Matplotlib**: For creating all static visualizations
- **Matplotlib Animation**: For creating interactive diarization animation
- **UMAP**: For dimensionality reduction in `plot_projections()`
- **Numpy**: For data manipulation
- **Sounddevice**: For audio playback in `play_wav()`

Sources: [demo_utils.py:1-9]()

---

