<!-- source: DeepWiki mcp.deepwiki.com · repo AUTOMATIC1111/stable-diffusion-webui · page 3 Web UI Guide · fetched 2026-11-19 -->

# Web UI Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js](extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js)
- [javascript/extraNetworks.js](javascript/extraNetworks.js)
- [javascript/hints.js](javascript/hints.js)
- [javascript/progressbar.js](javascript/progressbar.js)
- [javascript/ui.js](javascript/ui.js)
- [modules/call_queue.py](modules/call_queue.py)
- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/progress.py](modules/progress.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_extra_networks.py](modules/ui_extra_networks.py)
- [script.js](script.js)
- [style.css](style.css)

</details>



This guide provides a comprehensive overview of the Stable Diffusion Web UI interface, focusing on its layout, components, and core functionality. It explains how to interact with the main features of the interface to generate and manipulate images using the Stable Diffusion model.

For installation instructions, see [Installation and Setup](#2). For detailed information about the image generation process, see [Image Generation Pipeline](#4). For specific information about model management, see [Model Management](#5).

## 1. Interface Overview

The Stable Diffusion Web UI is built using Gradio, providing a browser-based graphical interface to Stable Diffusion. The interface is organized into several main tabs, each with a specific purpose:

```mermaid
graph TD
    subgraph "Main Tabs"
        txt2img["Text to Image"]
        img2img["Image to Image"]
        extras["Extras"]
        settings["Settings"]
        extensions["Extensions"]
    end

    subgraph "Interface Components"
        prompts["Prompt Input"]
        params["Generation Parameters"]
        gallery["Image Gallery"]
        buttons["Action Buttons"]
        progress["Progress Indicators"]
        extranet["Extra Networks Panel"]
    end

    txt2img --> prompts
    txt2img --> params
    txt2img --> gallery
    txt2img --> buttons
    txt2img --> progress
    txt2img --> extranet

    img2img --> prompts
    img2img --> params
    img2img --> gallery
    img2img --> buttons
    img2img --> progress
    img2img --> extranet
```

### 1.1 Common Interface Elements

All main generation tabs (txt2img and img2img) share several common interface elements:

1. **Prompts Area**: Contains text fields for entering positive and negative prompts
2. **Parameters Area**: Contains sliders, dropdowns, and checkboxes for configuring generation
3. **Generate Button**: Starts the image generation process
4. **Gallery**: Displays generated images
5. **Extra Networks Panel**: Provides access to extra networks like LoRAs, embeddings, etc.
6. **Progress Bar**: Shows generation progress and ETA

Sources: 
- [modules/ui.py:253-497](modules/ui.py:253-497)
- [modules/img2img.py:152-253](modules/img2img.py:152-253)
- [modules/txt2img.py:14-120](modules/txt2img.py:14-120)

### 1.2 Navigation and Tab Structure

The UI uses a tab-based navigation system with top-level tabs and subtabs within certain sections:

```mermaid
graph TD
    root["Web UI Root"]
    txt2img["txt2img Tab"]
    img2img["img2img Tab"]
    extras["Extras Tab"]
    settings["Settings Tab"]
    
    root --> txt2img
    root --> img2img
    root --> extras
    root --> settings
    
    subgraph "img2img Modes"
        mode_img2img["img2img"]
        mode_sketch["Sketch"]
        mode_inpaint["Inpaint"]
        mode_inpaint_sketch["Inpaint Sketch"]
        mode_inpaint_upload["Inpaint Upload"]
        mode_batch["Batch"]
    end
    
    img2img --> mode_img2img
    img2img --> mode_sketch
    img2img --> mode_inpaint
    img2img --> mode_inpaint_sketch
    img2img --> mode_inpaint_upload
    img2img --> mode_batch
```

Sources:
- [modules/ui.py:267-497](modules/ui.py:267-497)
- [modules/ui.py:502-615](modules/ui.py:502-615)
- [javascript/ui.js:57-91](javascript/ui.js:57-91)

## 2. Text to Image (txt2img) Interface

The txt2img tab allows you to generate images from text prompts. This is the primary interface for creating new images with Stable Diffusion.

```mermaid
flowchart TD
    subgraph "txt2img Interface"
        prompt["Prompt Input"]
        neg_prompt["Negative Prompt"]
        params["Generation Parameters"]
        generate["Generate Button"]
        gallery["Output Gallery"]
    end
    
    subgraph "Generation Parameters"
        sampling["Sampling Settings"]
        dimensions["Image Dimensions"]
        batch["Batch Settings"]
        cfg["CFG Scale"]
        seed["Seed Control"]
        hr_fix["Hires Fix Options"]
    end
    
    prompt --> generate
    neg_prompt --> generate
    params --> generate
    
    sampling --> params
    dimensions --> params
    batch --> params
    cfg --> params
    seed --> params
    hr_fix --> params
    
    generate --> gallery
```

### 2.1 Prompt Fields

The prompt area consists of:

1. **Positive Prompt**: What you want to see in the image
2. **Negative Prompt**: What you want to avoid in the image
3. **Styles**: Dropdown to apply predefined prompt styles
4. **Token Counter**: Shows the number of tokens in your prompt

Sources:
- [modules/ui.py:282-286](modules/ui.py:282-286)
- [extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js:1-42](extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js:1-42)

### 2.2 Generation Parameters

The parameters section includes controls for:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| Width/Height | Image dimensions in pixels | 512×512, 768×512, etc. |
| Batch count | Number of batches to generate | 1-10 |
| Batch size | Number of images per batch | 1-8 |
| CFG Scale | How closely to follow the prompt | 7.0 (higher = more faithful) |
| Sampling steps | Iterations of denoising | 20-50 |
| Sampling method | Algorithm used for generation | Euler a, DPM++ 2M Karras, etc. |
| Seed | Controls randomness | -1 for random or specific number |

The interface also includes advanced options like Highres. fix, which provides a two-pass generation process for higher resolution outputs.

Sources:
- [modules/ui.py:289-347](modules/ui.py:289-347)
- [modules/ui.py:379-380](modules/ui.py:379-380)
- [modules/processing.py:137-217](modules/processing.py:137-217)

### 2.3 Generation Controls

The generate button and associated controls include:

1. **Generate Button**: Starts the generation process
2. **Interrupt**: Stops the current generation
3. **Skip**: Skips the current image and moves to the next
4. **Restore Progress**: Resumes a previously interrupted generation

Keyboard shortcuts are also available:
- Ctrl+Enter: Start/restart generation
- Alt/Option+Enter: Skip generation
- Esc: Interrupt generation

Sources:
- [modules/ui.py:414-423](modules/ui.py:414-423)
- [script.js:139-191](script.js:139-191)
- [javascript/ui.js:150-160](javascript/ui.js:150-160)

## 3. Image to Image (img2img) Interface

The img2img tab allows you to modify existing images using Stable Diffusion. It has several modes, each with specific capabilities.

### 3.1 img2img Modes

The img2img tab contains several modes, accessible through subtabs:

| Mode | Description |
|------|-------------|
| img2img | Transforms an uploaded image using text prompts |
| Sketch | Transforms a sketch into a detailed image |
| Inpaint | Regenerates only the masked part of an image |
| Inpaint sketch | Combines sketching and inpainting |
| Inpaint upload | Separate upload fields for image and mask |
| Batch | Process multiple images at once |

Sources:
- [modules/ui.py:537-591](modules/ui.py:537-591)
- [modules/img2img.py:152-176](modules/img2img.py:152-176)

### 3.2 img2img-Specific Parameters

In addition to the parameters shared with txt2img, img2img has several unique controls:

| Parameter | Description |
|-----------|-------------|
| Denoising strength | How much to change the input (0-1) |
| Resize mode | How to handle image resizing |
| Mask blur | Blur amount for inpainting masks |
| Masking mode | How to fill the masked area before processing |
| Inpaint at full resolution | Whether to process just the masked area at high resolution |

Sources:
- [modules/ui.py:617-673](modules/ui.py:617-673)
- [modules/processing.py:375-396](modules/processing.py:375-396)

### 3.3 Image Input Methods

Different img2img modes provide different ways to input images:

```mermaid
flowchart TD
    img2img["img2img Mode"]
    sketch["Sketch Mode"]
    inpaint["Inpaint Mode"]
    inpaint_sketch["Inpaint Sketch Mode"]
    inpaint_upload["Inpaint Upload Mode"]
    batch["Batch Mode"]
    
    img2img --> upload["Upload Image"]
    sketch --> draw["Draw from Scratch"]
    inpaint --> mask_draw["Draw Mask on Image"]
    inpaint_sketch --> cs["Color Sketch with Auto-mask"]
    inpaint_upload --> sep["Separate Image & Mask Upload"]
    batch --> multi["Multiple Image Upload or Directory"]
    
    upload --> processing["Image Processing"]
    draw --> processing
    mask_draw --> processing
    cs --> processing
    sep --> processing
    multi --> processing
    
    processing --> results["Generated Results"]
```

Sources:
- [modules/ui.py:537-591](modules/ui.py:537-591)
- [modules/img2img.py:20-149](modules/img2img.py:20-149)

## 4. Extra Networks Panel

The Extra Networks panel provides access to additional models and embeddings that can be used to enhance generation. It appears as a collapsible section below the main interface in both txt2img and img2img tabs.

### 4.1 Accessing Extra Networks

The Extra Networks panel can be toggled with the 🎴 button in the interface. It contains tabs for different types of additional networks:

```mermaid
flowchart TD
    en["Extra Networks Panel"]
    
    lora["LoRA Tab"]
    embeddings["Textual Inversions Tab"]
    hypernetworks["Hypernetworks Tab"]
    checkpoints["Checkpoints Tab"]
    
    en --> lora
    en --> embeddings
    en --> hypernetworks
    en --> checkpoints
    
    lora --> cards["Card View"]
    lora --> tree["Tree View"]
    
    cards --> apply["Apply to Prompt"]
    tree --> apply
```

Sources:
- [modules/ui_extra_networks.py:186-353](modules/ui_extra_networks.py:186-353)
- [modules/ui.py:494-497](modules/ui.py:494-497)
- [javascript/extraNetworks.js:18-129](javascript/extraNetworks.js:18-129)

### 4.2 Using Extra Networks

Extra networks can be used by:

1. **Clicking a card**: Adds the network trigger to your prompt
2. **Navigating the tree view**: Organizes networks by folder structure
3. **Searching**: Use the search field to find specific networks
4. **Sorting**: Sort networks by name, date, or other criteria

To add an extra network to your prompt, simply click on its card or entry in the tree view. The appropriate syntax will be added to your prompt automatically.

Sources:
- [javascript/extraNetworks.js:204-264](javascript/extraNetworks.js:204-264)
- [modules/ui_extra_networks.py:154-183](modules/ui_extra_networks.py:154-183)

## 5. Progress and Status Tracking

The Web UI provides detailed feedback about the generation process, including progress indicators, live previews, and performance statistics.

### 5.1 Progress Bar

During generation, a progress bar appears above the output gallery, showing:

1. **Completion percentage**
2. **ETA** (Estimated Time of Arrival)
3. **Step information** (current step/total steps)

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Backend
    participant Model
    
    User->>UI: Click Generate
    UI->>Backend: Send generation request
    Backend->>Model: Start generation
    Backend->>UI: Create progress tracking task
    activate Model
    
    loop Progress Updates
        Model->>Backend: Update progress state
        Backend->>UI: Send progress update
        UI->>User: Update progress bar and preview
    end
    
    Model->>Backend: Complete generation
    deactivate Model
    Backend->>UI: Send completed images
    UI->>User: Display results in gallery
```

Sources:
- [javascript/progressbar.js:12-215](javascript/progressbar.js:12-215)
- [modules/progress.py:75-141](modules/progress.py:75-141)
- [javascript/ui.js:156-187](javascript/ui.js:156-187)

### 5.2 Live Preview

If enabled in settings, a live preview of the image being generated will appear during the generation process. This preview updates periodically, showing the current state of the image.

The live preview feature:

1. Updates at a rate specified in settings
2. Shows the actual in-progress image from the generation process
3. Can be disabled for performance reasons

Sources:
- [javascript/progressbar.js:178-207](javascript/progressbar.js:178-207)
- [modules/progress.py:119-140](modules/progress.py:119-140)

### 5.3 Performance Metrics

After generation completes, performance statistics are displayed below the gallery:

| Metric | Description |
|--------|-------------|
| Time taken | Total generation time |
| VRAM usage | Active, reserved, and system memory used |
| Profile | Link to a performance profile (if enabled) |

Sources:
- [modules/call_queue.js:92-129](modules/call_queue.js:92-129)
- [style.css:272-301](style.css:272-301)

## 6. Settings and Configuration

The Web UI provides extensive settings to customize its behavior and appearance.

### 6.1 Accessing Settings

Settings can be accessed through:

1. The Settings tab in the main interface
2. The Quick Settings bar at the top of the UI

### 6.2 Settings Categories

Settings are organized into categories:

```mermaid
flowchart TD
    settings["Settings Panel"]
    
    user_interface["User Interface"]
    live_previews["Live Previews"]
    sampler_params["Sampler Parameters"]
    token_merging["Token Merging"]
    performance["Performance"]
    saving["Saving"]
    prompting["Prompting"]
    
    settings --> user_interface
    settings --> live_previews
    settings --> sampler_params
    settings --> token_merging
    settings --> performance
    settings --> saving
    settings --> prompting
```

Important settings include:

| Category | Setting | Description |
|----------|---------|-------------|
| User Interface | Theme | Light/Dark mode selection |
| User Interface | Extra Networks Height | Controls card height in Extra Networks panel |
| Live Previews | Enable | Toggles live preview during generation |
| Performance | VRAM Usage Level | Controls memory optimization strategies |
| Saving | Samples Format | Image format for saved outputs (PNG, JPG, WEBP) |
| Prompting | Prompt Style | How prompt styles are applied |

Sources:
- [style.css:430-556](style.css:430-556)
- [modules/shared.py:77-85](modules/shared.py:77-85)
- [javascript/ui.js:299-331](javascript/ui.js:299-331)

## 7. Keyboard Shortcuts and Quick Actions

The Web UI provides several keyboard shortcuts to enhance user productivity:

| Shortcut | Action |
|----------|--------|
| Ctrl+Enter | Start/restart generation |
| Alt/Option+Enter | Skip current generation |
| Esc | Interrupt generation |
| Paste (in width/height) | Parse "WxH" format and fill both fields |
| Click 🎲 | Randomize seed |
| Click ♻️ | Reuse last seed |
| Click ↙ | Load settings from last generation |

Sources:
- [script.js:144-191](script.js:144-191)
- [javascript/ui.js:248-269](javascript/ui.js:248-269)
- [javascript/ui.js:398-404](javascript/ui.js:398-404)

## 8. Common Workflows

### 8.1 Basic Text to Image Generation

1. Enter a prompt describing the image you want
2. (Optional) Enter a negative prompt with elements to avoid
3. Adjust parameters (dimensions, CFG scale, sampling steps, etc.)
4. Click Generate
5. Images appear in the gallery below

### 8.2 Image to Image Modification

1. Switch to the img2img tab
2. Upload or draw an image (depending on mode)
3. Enter prompts to guide the transformation
4. Adjust the denoising strength (higher = more change)
5. Click Generate
6. Modified images appear in the gallery

### 8.3 Using Extra Networks

1. Click the 🎴 button to show the Extra Networks panel
2. Browse or search for the desired network
3. Click on a card to add it to your prompt
4. Adjust the weight if needed (e.g., `<lora:network:0.7>`)
5. Generate as normal

## 9. Troubleshooting and Tips

### 9.1 Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| VRAM errors | Reduce image dimensions, batch size, or enable memory optimizations in Settings |
| Slow generation | Consider using fewer sampling steps or a faster sampler like Euler a |
| Bracket errors | Check prompt for unmatched brackets (shown by red token counter) |
| Images not changing | Make sure denoising strength is high enough in img2img mode |

### 9.2 Performance Tips

1. **Batch size vs. batch count**: Increase batch size for better performance, batch count for more variations
2. **Sampler selection**: DPM++ family samplers often provide good quality/speed balance
3. **VRAM optimization**: Settings like "Xformers" can significantly reduce memory usage
4. **Live preview**: Disable for better performance on lower-end systems

Sources:
- [modules/processing.py:617-687](modules/processing.py:617-687)
- [modules/sd_samplers.py:11-132](modules/sd_samplers.py:11-132)
- [extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js:6-26](extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js:6-26)

## 10. Advanced Features

### 10.1 Highres. fix

Highres. fix is a two-step process that:
1. Generates a low-resolution image first
2. Upscales and refines it to create a higher-resolution result

This is useful for creating larger images while maintaining quality. Enable it in the txt2img interface under the Highres. fix accordion.

### 10.2 Restore Progress

If generation is interrupted (by browser refresh, crash, etc.), you can often restore progress using the 🌀 button. This retrieves the last in-progress generation.

### 10.3 Inpainting Techniques

In the inpainting modes, you can:
1. Use a brush to mask areas to regenerate
2. Adjust mask blur to control the transition between original and new content
3. Choose how to fill the masked area before processing (original content, fill, latent noise, etc.)

Sources:
- [modules/ui.py:309-340](modules/ui.py:309-340)
- [javascript/ui.js:214-241](javascript/ui.js:214-241)
- [modules/ui.py:548-570](modules/ui.py:548-570)

This guide covers the core aspects of the Stable Diffusion Web UI interface. For more detailed information about specific features or advanced usage, refer to the other sections of the documentation.

---

