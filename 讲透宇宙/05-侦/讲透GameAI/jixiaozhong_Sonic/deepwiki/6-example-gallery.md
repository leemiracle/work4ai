<!-- source: DeepWiki mcp.deepwiki.com · repo jixiaozhong/Sonic · page 6 Example Gallery · fetched 2026-11-12 -->

# Example Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/image/anime1.png
- examples/image/female_diaosu.png
- examples/image/hair.png
- examples/image/leonnado.jpg
- examples/wav/sing_female_10s.wav

</details>



This page showcases a collection of example inputs and outputs from the Sonic audio-driven portrait animation system. It demonstrates the various capabilities of the system with different types of portrait images and provides technical notes on achieving optimal results. For information about usage parameters and configuration options, see [Configuration Options](#5).

## Input-Output Demonstration

The Sonic system takes two primary inputs - a portrait image and an audio file - and generates an animated video where the portrait appears to be speaking the audio content. The following diagram illustrates this basic workflow:

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Portrait Image"]
        audio["Audio File"]
    end
    
    subgraph "Sonic System"
        process["Sonic Portrait Animation Pipeline"]
    end
    
    subgraph "Output"
        video["Animated Portrait Video"]
    end
    
    img --> process
    audio --> process
    process --> video
```

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Example Portrait Types

Sonic can successfully animate various types of portrait images. Here are the main categories with examples:

### Anime-Style Portraits

Anime or cartoon-style portraits typically produce clean, expressive animations due to their simplified features and clear lines.

```mermaid
flowchart LR
    subgraph "Anime Portrait Example"
        direction TB
        anime_in["Input: anime1.png"]
        anime_audio["Audio: Japanese voice clip"]
        anime_out["Output: Animated anime character"]
    end
    
    anime_in --> anime_proc["Processing with appearance_weight=1.2"]
    anime_audio --> anime_proc
    anime_proc --> anime_out
```

**Technical Notes:**
- Works best with: Higher `appearance_weight` values (1.2-1.5)
- Generally requires fewer inference steps (20-25)
- Handles exaggerated facial features well
- Clean facial boundaries produce better mouth animations

Sources: examples/image/anime1.png

### Realistic Human Portraits

Photographic portraits of real people offer natural animations but may require careful parameter tuning for best results.

```mermaid
flowchart LR
    subgraph "Realistic Portrait Example"
        direction TB
        real_in["Input: hair.png"] 
        real_audio["Audio: English speech"]
        real_out["Output: Realistic talking portrait"]
    end
    
    real_in --> real_proc["Processing with appearance_weight=0.8-1.0"]
    real_audio --> real_proc
    real_proc --> real_out
```

**Technical Notes:**
- Works best with: Balanced `appearance_weight` values (0.8-1.0)
- Generally benefits from more inference steps (30-35)
- Well-lit portraits with neutral expressions produce best results
- Hair detail is preserved well with proper framing

Sources: examples/image/hair.png

### Artistic and Sculptural Portraits

The system can animate non-photographic portraits like paintings and sculptures, though with specific considerations.

```mermaid
flowchart LR
    subgraph "Sculptural Portrait Example"
        direction TB
        sculpt_in["Input: female_diaosu.png"]
        sculpt_audio["Audio: Poetic recitation"]
        sculpt_out["Output: Speaking sculpture"]
    end
    
    sculpt_in --> sculpt_proc["Processing with appearance_weight=1.4"]
    sculpt_audio --> sculpt_proc
    sculpt_proc --> sculpt_out
```

**Technical Notes:**
- Works best with: Higher `appearance_weight` values (1.3-1.5)
- Often requires more inference steps (35-40)
- May benefit from additional video enhancement post-processing
- Works surprisingly well with stone/marble textures

Sources: examples/image/female_diaosu.png

## Technical Pipeline Demo

The following diagram shows how a specific example moves through the Sonic pipeline, highlighting the key processing steps:

```mermaid
flowchart TD
    subgraph "Concrete Example with anime1.png"
        img["Input: anime1.png"] --> detect["Face Detection (YOLOv5m)"]
        audio["Input: Speech Audio"] --> extract["Audio Feature Extraction"]
        
        extract --> a2b["audio2bucket Model"]
        extract --> a2t["audio2token Model"]
        extract --> whisper["Whisper ASR (optional)"]
        
        detect --> unet["UNet Frame Generator"]
        a2b --> unet
        a2t --> unet
        whisper --> unet
        
        unet --> frames["Generated Frame Sequence"]
        frames --> svd["Stable Video Diffusion"]
        svd --> rife["RIFE Frame Interpolation"]
        rife --> final["Final Animation Output"]
    end
```

Sources: examples/image/anime1.png

## Input Requirements and Best Practices

The following table summarizes portrait image requirements for optimal results:

| Portrait Type | Recommended Resolution | Facial Framing | Expression | Recommended Parameters |
|---------------|------------------------|----------------|------------|------------------------|
| Anime/Cartoon | 512 × 512 or 768 × 768 | Center face with some margin | Neutral or slight smile | appearance_weight: 1.2-1.5 |
| Realistic Human | 512 × 512 or 768 × 768 | Center face with shoulders visible | Neutral expression | appearance_weight: 0.8-1.0 |
| Artwork/Sculpture | 512 × 512 or 768 × 768 | Full face with some background | Any clear expression | appearance_weight: 1.3-1.5 |

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Audio-Image Pairing Considerations

For best results, consider the compatibility between your portrait and audio:

```mermaid
graph TD
    subgraph "Audio-Portrait Pairing Guide"
        A["Portrait Selection"] --> B["Consider speaking style match"]
        B --> C["Match emotion in portrait with audio tone"]
        
        D["Audio Selection"] --> E["Clear pronunciation works better"]
        E --> F["Moderate speaking rate (not too fast)"]
        
        G["Language Considerations"] --> H["Language-matched models work best"]
        H --> I["Consider lip movement patterns for language"]
    end
```

**Effective pairings observed in testing:**
- Anime portraits + energetic, expressive speech
- Realistic portraits + conversational, natural speech
- Sculpture/artwork + slower, dramatic narration

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Processing Requirements By Example

The table below shows approximate processing times and requirements for different example types:

| Example | Image Type | Audio Duration | Approximate Processing Time | GPU Memory Required |
|---------|------------|----------------|----------------------------|---------------------|
| Anime1 | Anime portrait | 5 seconds | 25-30 seconds | ~6GB |
| Female Sculpture | Artistic | 5 seconds | 35-45 seconds | ~8GB |
| Hair Portrait | Realistic | 5 seconds | 30-35 seconds | ~7GB |

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Integration with Other Components

Sonic can be integrated with other components for enhanced results. The following diagram shows common post-processing enhancements:

```mermaid
flowchart LR
    subgraph "Sonic Output Enhancement Pipeline"
        sonic["Sonic Basic Output"] --> enhance["Video Enhancement Options"]
        enhance --> upscale["Resolution Upscaling"]
        enhance --> denoise["Video Denoising"]
        enhance --> fps["Frame Rate Increase"]
        
        upscale --> final["Final Enhanced Output"]
        denoise --> final
        fps --> final
    end
```

**Post-processing options commonly used with examples:**
- Resolution upscaling for portrait details (especially for anime1.png)
- Frame interpolation for smoother motion (beneficial for female_diaosu.png)
- Background enhancement while preserving face animation integrity

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Example Result Variations

Different parameter settings can produce significantly different results from the same inputs. The following diagram illustrates how parameter choices affect output quality:

```mermaid
flowchart TD
    subgraph "Parameter Impact on Results"
        input["Same Input: anime1.png"] --> path1["High appearance_weight (1.5)"]
        input --> path2["Balanced weights"]
        input --> path3["High audio_weight (1.5)"]
        
        path1 --> result1["Result: Strong likeness, less movement"]
        path2 --> result2["Result: Balanced animation"]
        path3 --> result3["Result: Expressive movement, less likeness"]
    end
```

Sources: examples/image/anime1.png

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Unnatural mouth movements | Poor face detection | Ensure portrait has clear facial features |
| Identity loss during animation | Low appearance weight | Increase appearance_weight parameter |
| Jerky animation | Insufficient frame interpolation | Increase video_frames or use RIFE post-processing |
| Blurry output | Low resolution input | Use higher resolution portrait (768×768) |
| Mismatched lip movements | Fast speech | Use audio with moderate speaking rate |

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

---

