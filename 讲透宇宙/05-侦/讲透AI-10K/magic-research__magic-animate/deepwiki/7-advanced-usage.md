<!-- source: DeepWiki mcp.deepwiki.com · repo magic-research/magic-animate · page 7 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/animate_dist.py](demo/animate_dist.py)
- [demo/gradio_animate_dist.py](demo/gradio_animate_dist.py)

</details>



This page covers advanced features and techniques for power users who want to leverage MagicAnimate's full capabilities beyond basic animation generation. For standard usage information, please refer to the [Usage](#3) page.

## Multi-GPU Execution

MagicAnimate supports distributed processing across multiple GPUs to significantly speed up animation generation, especially for longer sequences or when processing multiple animations.

### Distributed Architecture

MagicAnimate implements distributed processing using PyTorch's distributed computing capabilities, allowing the animation workload to be split across available GPUs.

```mermaid
flowchart TD
    subgraph "Distributed Processing Flow"
        Input["Input Data<br>(Source Image & Motion Sequence)"]
        CP["Command Processor<br>animate_dist.py"]
        
        subgraph "GPU Workers"
            GPU1["GPU 0<br>(Master Process)"]
            GPU2["GPU 1<br>(Worker Process)"]
            GPUn["GPU n<br>(Worker Process)"]
        end
        
        Output["Animation Output"]
        
        Input --> CP
        CP --> GPU1
        CP --> GPU2
        CP --> GPUn
        GPU1 --> Output
        GPU2 --> Output
        GPUn --> Output
    end
```

Sources: [demo/animate_dist.py:190-216]()

### Command-Line Multi-GPU Execution

To run MagicAnimate with multiple GPUs from the command line, use the `animate_dist.py` script:

```bash
python -m demo.animate_dist \
    --reference_image path/to/reference.png \
    --motion_sequence path/to/motion.mp4 \
    --random_seed 1 \
    --step 25 \
    --guidance_scale 7.5 \
    --save_path path/to/output.mp4 \
    --dist True
```

The `--dist` flag enables distributed processing, automatically using all available GPUs.

Key parameters:
- `--reference_image`: Source image path
- `--motion_sequence`: Motion sequence (DensePose video) path
- `--random_seed`: Seed for reproducibility (default: 1)
- `--step`: Number of sampling steps (default: 25)
- `--guidance_scale`: Controls adherence to the source image (default: 7.5)
- `--save_path`: Output video path
- `--dist`: Enable distributed processing (default: True)

Sources: [demo/animate_dist.py:218-231]()

### Web Interface for Multi-GPU Processing

MagicAnimate provides a Gradio-based web interface for distributed processing that offers the same multi-GPU benefits with a visual interface:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Web Interface<br>gradio_animate_dist.py"
    participant AnimateScript as "Animation Script<br>animate_dist.py"
    participant DistributedSystem as "Distributed System<br>Multiple GPUs"
    
    User->>GradioUI: Upload reference image
    User->>GradioUI: Upload motion sequence
    User->>GradioUI: Set parameters
    User->>GradioUI: Click "Animate"
    GradioUI->>AnimateScript: Execute with parameters
    AnimateScript->>DistributedSystem: Initialize distributed process
    DistributedSystem->>DistributedSystem: Process animation in parallel
    DistributedSystem->>AnimateScript: Return results
    AnimateScript->>GradioUI: Return animation
    GradioUI->>User: Display animation
```

To launch the multi-GPU web interface:

```bash
python -m demo.gradio_animate_dist
```

Sources: [demo/gradio_animate_dist.py:39-118]()

### Distribution Implementation Details

MagicAnimate's distributed processing relies on PyTorch's distributed capabilities using the following key components:

1. **Process Spawning**: The system spawns multiple processes, one per GPU, using `torch.multiprocessing.spawn`
2. **Communication**: Processes communicate via TCP using randomly assigned ports
3. **Work Distribution**: Animation frames are processed in parallel across GPUs
4. **Result Collection**: The master process (rank 0) collects and assembles the final animation

The system automatically handles:
- GPU allocation and initialization
- Inter-process communication
- Load balancing across GPUs
- Result synchronization

Sources: [demo/animate_dist.py:190-216]()

## Performance Optimization

### Batch Size Considerations

When running on multiple GPUs, MagicAnimate automatically divides work across available devices. The system processes animation frames in chunks of size `L` as defined in the configuration file. For optimal performance:

- Increase `L` for GPUs with more VRAM
- Decrease `L` for GPUs with less VRAM
- For heterogeneous GPU setups, set `L` based on the lowest-spec GPU

### Memory Optimization

MagicAnimate uses several memory optimization techniques:

1. **xFormers Optimization**: The system uses xFormers for memory-efficient attention computation
   ```python
   unet.enable_xformers_memory_efficient_attention()
   self.appearance_encoder.enable_xformers_memory_efficient_attention()
   controlnet.enable_xformers_memory_efficient_attention()
   ```

2. **Mixed Precision**: Models are converted to half-precision (FP16) to reduce memory usage
   ```python
   vae.to(torch.float16)
   unet.to(torch.float16)
   text_encoder.to(torch.float16)
   controlnet.to(torch.float16)
   self.appearance_encoder.to(torch.float16)
   ```

Sources: [demo/animate_dist.py:74-82]()

## Advanced Configuration

MagicAnimate uses YAML configuration files to control animation parameters and model loading. The main configuration files are:

1. `configs/prompts/animation.yaml`: Controls model paths and animation parameters
2. `configs/inference.yaml`: Controls inference-specific settings

Advanced users can modify these configurations to:
- Use custom model weights
- Adjust fusion blocks for appearance control
- Modify scheduler parameters
- Change temporal consistency settings

The system loads these configurations through:
```python
config = OmegaConf.load(config)
inference_config = OmegaConf.load(config.inference_config)
```

Sources: [demo/animate_dist.py:50-52]()

## Custom Integration

### API-Like Usage

Advanced users can integrate MagicAnimate into other applications by using the `MagicAnimate` class directly:

```python
from demo.animate_dist import MagicAnimate

# Initialize arguments
args = argparse.Namespace()
args.config = "configs/prompts/animation.yaml"
args.dist = True
args.rank = 0
args.world_size = torch.cuda.device_count()
args.reference_image = "path/to/reference.png"
args.motion_sequence = "path/to/motion.mp4"
args.random_seed = 1
args.step = 25
args.guidance_scale = 7.5
args.save_path = "path/to/output.mp4"

# Initialize and run the animator
animator = MagicAnimate(args)
```

This pattern allows MagicAnimate to be embedded in larger applications or workflow systems.

Sources: [demo/animate_dist.py:42-127]()

## Troubleshooting Multi-GPU Execution

Common issues with distributed processing and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| CUDA out of memory | Input resolution too high or batch size too large | Reduce input image/video size or decrease `L` value in config |
| Process hangs | Communication issue between GPUs | Check that all GPUs are available with `nvidia-smi` and restart |
| Different results across runs | Random seed not set | Explicitly set `--random_seed` to a fixed value |
| GPU underutilization | Uneven work distribution | Ensure video length is divisible by number of GPUs × batch size |
| "NCCL" errors | Network communication issues | Set environment variable `NCCL_DEBUG=INFO` to diagnose |

## License and Attribution

MagicAnimate is released under a custom license from ByteDance that requires attribution and prohibits unauthorized distribution:

```
Copyright 2023 ByteDance and/or its affiliates.
Copyright (2023) MagicAnimate Authors

ByteDance, its affiliates and licensors retain all intellectual
property and proprietary rights in and to this material, related
documentation and any modifications thereto. Any use, reproduction,
disclosure or distribution of this material and related documentation
without an express license agreement from ByteDance or
its affiliates is strictly prohibited.
```

When using MagicAnimate:

1. **Required Attribution**: Cite the original paper "MagicAnimate: Temporally Consistent Human Image Animation using Diffusion Model"
2. **Usage Restrictions**: Commercial use requires explicit permission from ByteDance
3. **Distribution**: Do not redistribute the code or models without permission
4. **Derivative Works**: Modifications must maintain the original license header

For the most up-to-date licensing information, refer to the license headers in the source code and the repository's LICENSE file.

Sources: [demo/animate_dist.py:1-10](), [demo/gradio_animate_dist.py:1-10]()

---

