<!-- source: DeepWiki mcp.deepwiki.com · repo VAST-AI-Research/TripoSR · page 6 Troubleshooting · fetched 2026-11-12 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



This page provides solutions to common issues encountered when using TripoSR for 3D object reconstruction from images. It covers installation problems, runtime errors, and techniques for improving output quality. For information on how to use the system, refer to the [Quick Start Guide](#1.2) or [User Interfaces](#2).

## Common Issues Flowchart

The following flowchart guides you through diagnosing and resolving the most common TripoSR issues:

```mermaid
flowchart TD
    Start["Encountered an Issue"] --> IssueType{"What type of issue?"}
    
    IssueType -->|"Installation Error"| InstallIssue["Installation Issue"]
    IssueType -->|"Runtime Error"| RuntimeIssue["Runtime Issue"]
    IssueType -->|"Output Quality"| QualityIssue["Output Quality Issue"]
    
    InstallIssue --> TorchMCubes{"torchmcubes CUDA\nerror?"}
    TorchMCubes -->|"Yes"| FixTorchMCubes["Fix torchmcubes installation"]
    TorchMCubes -->|"No"| OtherDep{"Other dependency\nissue?"}
    OtherDep -->|"Yes"| FixDep["Install missing dependency"]
    OtherDep -->|"No"| CheckReqs["Check requirements.txt\nfor version conflicts"]
    
    RuntimeIssue --> MemoryIssue{"Out of memory?"}
    MemoryIssue -->|"Yes"| ReduceRes["Reduce resolution or\nimage size"]
    MemoryIssue -->|"No"| ModelIssue{"Model loading\nissue?"}
    ModelIssue -->|"Yes"| FixModel["Verify model path\nand download"]
    ModelIssue -->|"No"| PipelineIssue["Check specific stage\nwhere error occurs"]
    
    QualityIssue --> MeshQuality{"Poor mesh\nquality?"}
    MeshQuality -->|"Yes"| IncreaseMCRes["Increase MC resolution"]
    MeshQuality -->|"No"| TextureQuality{"Poor texture\nquality?"}
    TextureQuality -->|"Yes"| TextureOptions["Try texture baking\nor increase resolution"]
    TextureQuality -->|"No"| InputIssue["Improve input image\nquality"]
```

Sources: [README.md:50-67]()

## Installation Issues

### torchmcubes CUDA Support

The most frequently reported issue is with the `torchmcubes` package not being compiled with CUDA support, which results in these errors:

```
AttributeError: module 'torchmcubes_module' has no attribute 'mcubes_cuda'
```

or 

```
torchmcubes was not compiled with CUDA support, use CPU version instead.
```

**Solution:**

1. Ensure your local CUDA version matches the PyTorch CUDA version
2. Update setuptools to the latest version
3. Reinstall torchmcubes from GitHub

```bash
pip install --upgrade setuptools
pip uninstall torchmcubes
pip install git+https://github.com/tatsy/torchmcubes.git
```

Sources: [README.md:50-67]()

### Other Common Installation Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| PyTorch CUDA mismatch | Import errors with CUDA functions | Install PyTorch matching your CUDA version |
| Missing dependencies | ModuleNotFoundError | Run `pip install -r requirements.txt` |
| xatlas installation failure | Error during installation | Install system OpenGL libraries first |
| rembg model download fails | Network error during first run | Check internet connection and firewall settings |

Sources: [requirements.txt:1-13](), [README.md:27-34]()

## Runtime Error Points

The following diagram shows where errors commonly occur in the TripoSR pipeline:

```mermaid
flowchart LR
    Input["Input Image"] --> PreProcess["Image\nPreprocessing"]
    PreProcess --> BGRemoval["Background\nRemoval"]
    BGRemoval --> ModelInference["TripoSR Model\nInference"]
    ModelInference --> MeshExtract["Mesh\nExtraction"]
    MeshExtract --> TextureBaking["Texture\nBaking"]
    TextureBaking --> Export["File\nExport"]
    
    ErrorImage["Common Errors:\n- Invalid format\n- File not found\n- Image too large"]:::error -.-> Input
    ErrorPreprocess["Common Errors:\n- Library import issues\n- Image transformation failure"]:::error -.-> PreProcess
    ErrorBG["Common Errors:\n- rembg model missing\n- Segmentation failure"]:::error -.-> BGRemoval
    ErrorInference["Common Errors:\n- CUDA out of memory\n- Model not found\n- CUDA device errors"]:::error -.-> ModelInference
    ErrorMesh["Common Errors:\n- torchmcubes CUDA error\n- Resolution too high\n- Empty mesh result"]:::error -.-> MeshExtract
    ErrorTexture["Common Errors:\n- xatlas failure\n- UV mapping issues\n- OpenGL errors"]:::error -.-> TextureBaking
    ErrorExport["Common Errors:\n- Permission denied\n- Disk full\n- Invalid file path"]:::error -.-> Export
    
    classDef error fill:#fff,stroke:#333
```

Sources: [README.md:35-44]()

## Memory Issues

TripoSR requires significant GPU memory for operation. If you encounter "CUDA out of memory" errors:

1. **Reduce input image size** - Large images require more memory to process
2. **Lower mesh resolution** - Use a smaller value for the `--mc-resolution` parameter
3. **Skip texture baking** - Omit the `--bake-texture` flag to use vertex colors instead
4. **Process one image at a time** - Avoid batch processing multiple images
5. **Close other GPU applications** - Free up GPU resources from other programs

Sources: [README.md:39-40]()

## Mesh Quality Issues

If the generated mesh has quality issues:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Low detail mesh | Default MC resolution too low | Increase `--mc-resolution` value |
| Holes or artifacts | Poor segmentation | Improve input image or disable background removal |
| Missing parts | Object not fully visible in image | Use an image showing the complete object |
| Jagged surfaces | Insufficient resolution | Increase mesh resolution |
| Empty or minimal mesh | Object not recognized | Try a different image with clearer object |

Sources: [README.md:42-43]()

## Texture Issues

For problems with texture quality:

1. **Enable texture baking** - Use the `--bake-texture` flag for higher quality textures
2. **Increase texture resolution** - Set higher `--texture-resolution` value
3. **Check UV mapping** - Complex meshes may have UV mapping issues
4. **Input image quality** - Better input images yield better textures
5. **Lighting conditions** - Uniform lighting in the input image improves texture quality

Sources: [README.md:42-43]()

## Web Interface (Gradio) Issues

When using the Gradio web interface:

| Issue | Solution |
|-------|----------|
| Interface fails to start | Check port availability and Gradio installation |
| Upload errors | Verify image file format (PNG/JPG) and size |
| Browser display issues | Ensure WebGL is enabled in your browser |
| 3D model viewer problems | Try a different browser (Chrome/Firefox recommended) |
| Slow response | Reduce image size or try the command-line interface instead |

Sources: [README.md:45-48]()

## Command-Line Interface Issues

For CLI troubleshooting:

| Issue | Solution |
|-------|----------|
| Invalid arguments | Check syntax with `python run.py --help` |
| Output path errors | Ensure the output directory exists and is writable |
| Multiple image processing fails | Process images individually to identify problematic ones |
| Process hangs | Check system resources and consider lower resolution settings |

Sources: [README.md:35-44]()

## System Requirements and Performance

The following diagram illustrates how system specifications affect TripoSR performance:

```mermaid
flowchart TD
    System["System Configuration"] --> GPU["GPU Capabilities"]
    System --> RAM["System RAM"]
    System --> CPU["CPU Power"]
    System --> Disk["Disk Space/Speed"]
    
    GPU --> VRAM["VRAM Amount"]
    VRAM --> VRAMPerf["Performance Impact:\n- <6GB: May not work\n- 6-8GB: Minimal settings\n- 8-12GB: Standard operation\n- >12GB: High resolution"]
    
    GPU --> Compute["CUDA Compute\nCapability"]
    Compute --> ComputePerf["Performance Impact:\n- Older GPUs: Slow inference\n- Newer GPUs: Faster inference"]
    
    RAM --> RAMPerf["Performance Impact:\n- <8GB: May experience swapping\n- 8-16GB: Adequate\n- >16GB: Comfortable"]
    
    CPU --> CPUPerf["Performance Impact:\n- Affects preprocessing\n- Affects mesh extraction\n- Secondary to GPU"]
    
    Disk --> DiskPerf["Performance Impact:\n- Affects model loading\n- Affects output saving"]
```

Sources: [README.md:39-40]()

## Key Parameters for Troubleshooting

When experiencing issues, try adjusting these key parameters:

| Parameter | Effect | Troubleshooting Use |
|-----------|--------|---------------------|
| `--mc-resolution` | Controls mesh detail | Lower to reduce memory usage, increase for better quality |
| `--bake-texture` | Enables texture baking | Disable to troubleshoot texture issues or reduce memory usage |
| `--texture-resolution` | Controls texture detail | Lower for faster processing, increase for better textures |
| `--output-dir` | Sets output directory | Change if experiencing permission or path issues |

Sources: [README.md:35-44]()

## Known Limitations

TripoSR has some inherent limitations to be aware of:

1. **Single object focus** - Works best with clearly defined single objects
2. **Material limitations** - Transparent or highly reflective objects may not reconstruct well
3. **Geometric complexity** - Very thin structures or intricate details may be lost
4. **Viewpoint dependency** - Objects partially visible in the input image may have incomplete reconstructions
5. **Domain specificity** - Performance varies across different object categories

Sources: [README.md:7-9]()

## Getting Help

If you continue to experience issues after trying the solutions in this guide:

1. Check if your issue is already addressed in the project's GitHub repository
2. Provide detailed information when reporting issues:
   - Complete error messages
   - System specifications
   - Input image (if possible)
   - Command-line arguments used
3. For specific installation challenges, consult the documentation for individual dependencies

Sources: [README.md:27-34]()

---

