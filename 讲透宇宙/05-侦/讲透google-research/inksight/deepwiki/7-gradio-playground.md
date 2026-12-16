<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/inksight · page 7 Gradio Playground · fetched 2026-11-24 -->

# Gradio Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colab.ipynb](colab.ipynb)

</details>



## Purpose and Scope

The Gradio Playground provides an interactive web interface for experimenting with the InkSight handwriting conversion system. It allows users to upload images of handwritten text and see the resulting digital ink output in real-time without needing to write code. This document covers how to set up, access, and use the Gradio Playground locally or through the hosted version on Hugging Face. For detailed information about the underlying InkSight model architecture, see [System Architecture](#3).

Sources: [README.md:102-119]()

## Overview

The Gradio Playground builds on the [Gradio](https://github.com/gradio-app/gradio) framework to create a web-based user interface for the InkSight system. It allows users to:

1. Upload handwritten text images
2. Process them through the InkSight model 
3. Visualize the resulting digital ink output
4. Experiment with different model settings and inference modes

```mermaid
graph TD
    subgraph "Gradio Playground"
        Upload["Upload Image Interface"] --> Preprocessing["Preprocessing"]
        Preprocessing --> ModelInference["InkSight Model Inference"]
        ModelInference --> Visualization["Digital Ink Visualization"]
        Settings["Settings Panel"] --> ModelInference
    end

    User["User"] --> Upload
    Visualization --> User
    Settings --> User
```

Sources: [README.md:102-119]()

## Access Options

### Online Access

The Gradio Playground is hosted on Hugging Face, providing the easiest way to experiment with InkSight without any local setup:

- URL: https://huggingface.co/spaces/Derendering/Model-Output-Playground
- Accessible through web browsers
- No installation required

### Local Installation

For those who prefer to run the playground locally or need offline access, the README provides installation instructions:

1. Clone the Hugging Face space repository
2. Install the required dependencies
3. Run the application locally

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Run app.py"]
    C --> D["Access via Browser\nhttp://localhost:7860"]

    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D step
```

Sources: [README.md:107-119]()

## Setup Instructions

To set up and run the Gradio Playground locally, follow these steps:

1. Clone the Hugging Face space repository:

```
git clone https://huggingface.co/spaces/Derendering/Model-Output-Playground
```

2. Navigate to the cloned directory:

```
cd Model-Output-Playground
```

3. Install the required dependencies:

```
pip install -r requirements.txt
```

4. Launch the application:

```
python app.py
```

5. The playground will be accessible at `http://localhost:7860` in your web browser.

Sources: [README.md:107-119]()

## System Integration

The Gradio Playground serves as a user-friendly interface to the core InkSight functionality, integrating with various components of the system. It acts as a wrapper around the model inference process, handling image uploads, preprocessing, model execution, and visualization of results.

```mermaid
graph TD
    subgraph "InkSight System"
        subgraph "Core Components"
            TextDetection["Text Detection"]
            InkSightModel["InkSight Model"]
            IO["I/O Utilities"]
            Viz["Visualization Tools"]
        end

        subgraph "Gradio App"
            AppPy["app.py"]
            Gradio["Gradio Interface"]
            UIComponents["Interface Components"]
        end
    end

    Gradio --> AppPy
    AppPy --> TextDetection
    AppPy --> InkSightModel
    AppPy --> IO
    InkSightModel --> Viz
    Viz --> Gradio
    
    User["User"] --> Gradio
    Gradio --> User
```

Sources: [README.md:102-119]()

## Interface Components

The Gradio Playground interface typically includes the following components:

| Component | Purpose |
|-----------|---------|
| Image Upload | Allows users to upload handwritten text images |
| Model Settings | Configure model variant and inference mode |
| Process Button | Initiates the conversion process |
| Output Display | Shows the resulting digital ink |
| Animation Controls | Controls for viewing the ink animation |
| Download Options | Export the digital ink in various formats |

Sources: [README.md:102-119]()

## Workflow Process

When using the Gradio Playground, the typical workflow follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant Preprocessing
    participant TextDetection
    participant InkSightModel as "InkSight Model"
    participant Visualization

    User->>GradioUI: Upload handwritten image
    User->>GradioUI: Select model settings
    User->>GradioUI: Click "Process"
    GradioUI->>Preprocessing: Prepare image
    Preprocessing->>TextDetection: Detect text regions
    TextDetection->>InkSightModel: Process regions
    InkSightModel->>GradioUI: Return digital ink
    GradioUI->>Visualization: Render ink output
    Visualization->>User: Display result
    User->>GradioUI: Download digital ink
```

Sources: [README.md:102-119]()

## Model Settings

The Gradio Playground likely exposes several configuration options that users can adjust:

### Model Variants

The playground might support selecting between different model variants:

- Small-p: The publicly available model optimized for general use
- Small-i/Large-i: May be available in some versions of the playground

### Inference Modes

Users can experiment with different inference modes:

- Vanilla Mode: Direct conversion without text guidance
- Derender with Text (d+t): Uses OCR text to guide the conversion
- Recognize and Derender (r+d): Uses model's internal text recognition

Sources: [README.md:102-119]()

## Output Formats

The Gradio Playground likely supports exporting the generated digital ink in various formats:

```mermaid
graph LR
    InkOutput["Digital Ink Output"] --> InkML["InkML Format"]
    InkOutput --> SVG["SVG Format"]
    InkOutput --> GIF["Animated GIF"]
    
    style InkOutput fill:#f9f9f9,stroke:#333,stroke-width:1px
    style InkML fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SVG fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GIF fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:102-119]()

## Connection to Colab Example

The Gradio Playground provides a user-friendly alternative to the Colab notebook example. While the Colab allows for more programmatic control and customization, the Gradio interface offers a more accessible way to try out the InkSight system without coding experience.

| Feature | Gradio Playground | Colab Notebook |
|---------|------------------|----------------|
| Interface | Web GUI | Code cells & output |
| Setup | Simple clone & run | Requires Python knowledge |
| Customization | Limited to UI options | Fully customizable |
| Target Users | General users | Developers & researchers |
| Integration Options | Fixed | Extensible |

Sources: [README.md:37-39](), [README.md:102-119]()

## Troubleshooting

When running the Gradio Playground locally, you might encounter these common issues:

1. **Dependency conflicts**: Ensure you're using TensorFlow and tensorflow-text between versions 2.15.0 and 2.17.0 as specified in the warning in the README.

2. **Port conflicts**: If port 7860 is already in use, Gradio will attempt to use a different port. Check your terminal output for the correct URL.

3. **Memory issues**: Processing large images might require significant memory. Consider using smaller images or increasing your system's available memory.

Sources: [README.md:65-66](), [README.md:102-119]()

## Summary

The Gradio Playground offers an accessible way to interact with the InkSight offline-to-online handwriting conversion system. Whether accessed through the Hugging Face space or installed locally, it provides a user-friendly interface for experimenting with the system's capabilities without requiring programming skills. The playground bridges the gap between the technical complexity of the InkSight architecture and end-user application, making the technology accessible to a wider audience.

Sources: [README.md:102-119]()

---

