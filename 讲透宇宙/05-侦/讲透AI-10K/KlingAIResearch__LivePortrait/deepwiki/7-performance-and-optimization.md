<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 7 Performance and Optimization · fetched 2026-11-19 -->

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/changelog/2024-07-10.md](assets/docs/changelog/2024-07-10.md)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [speed.py](speed.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)

</details>



This document outlines the various strategies implemented in LivePortrait to enhance performance and optimize inference speed. It covers techniques such as half-precision inference, `torch.compile` for model optimization, and the use of motion templates. For details on the overall system architecture and data flow, refer to [Core Animation Pipeline](#4).

## 1. Half-Precision Inference

LivePortrait supports half-precision (FP16) inference, which can significantly reduce memory usage and speed up computations on compatible hardware (e.g., NVIDIA GPUs). This is controlled by the `flag_use_half_precision` parameter in the `InferenceConfig` [src/config/inference_config.py:38]().

When `flag_use_half_precision` is set to `True`, models are loaded and computations are performed using `torch.float16` where possible. This is managed by `torch.autocast` within the `LivePortraitWrapper.inference_ctx()` method [src/live_portrait_wrapper.py:70-76]().

**Usage:**
Half-precision inference is enabled by default. To disable it, for example, if encountering issues like a "black box problem" as noted in the changelog [assets/docs/changelog/2024-07-10.md:21-23](), you can set the flag to `False`:

```bash
python inference.py --no_flag_use_half_precision
```

**Considerations:**
*   **Compatibility:** Half-precision inference is most effective on NVIDIA GPUs with Tensor Cores. While it may work on other devices, performance gains might vary or issues could arise.
*   **Accuracy:** In rare cases, half-precision can lead to minor numerical inaccuracies. If visual artifacts or unexpected behavior occur, disabling half-precision is a recommended troubleshooting step.

Sources:
*   [src/config/inference_config.py:38]()
*   [src/live_portrait_wrapper.py:70-76]()
*   [assets/docs/changelog/2024-07-10.md:21-23]()

## 2. `torch.compile` for Model Optimization

LivePortrait leverages `torch.compile` to optimize the underlying PyTorch models for faster inference. This feature, introduced in PyTorch 2.0, can provide significant speedups by compiling parts of the model into optimized kernels.

The `flag_do_torch_compile` parameter in `InferenceConfig` [src/config/inference_config.py:51]() controls whether this optimization is applied.

**Implementation:**
The `warping_module` and `spade_generator` are compiled using `torch.compile(model, mode='max-autotune')` during the initialization of `LivePortraitWrapper` [src/live_portrait_wrapper.py:63-66]() and `LivePortraitWrapperAnimal` [src/live_portrait_wrapper.py:379-382](). The `max-autotune` mode attempts to find the best possible compilation strategy for the given hardware.

**Usage:**
To enable `torch.compile` for the Gradio UI:

```bash
python app.py --flag_do_torch_compile
```

**Considerations:**
*   **First-time Overhead:** The first inference run with `torch.compile` enabled will incur an initial optimization process, which can take approximately one minute. Subsequent inferences will benefit from the compiled models.
*   **Performance Gains:** Speedups typically range from 20-30%, but can vary depending on the CUDA version and specific hardware configuration.
*   **Platform Support:** `torch.compile` is primarily supported on Linux systems with NVIDIA GPUs. It is explicitly noted as not supported on Windows and macOS [readme.md:252]().
*   **Error Suppression:** `torch._dynamo.config.suppress_errors = True` is used to ensure that if compilation fails for any reason, the system falls back to eager execution without crashing [src/live_portrait_wrapper.py:64]().

Sources:
*   [src/config/inference_config.py:51]()
*   [src/live_portrait_wrapper.py:63-66]()
*   [src/live_portrait_wrapper.py:379-382]()
*   [readme.md:252]()

## 3. Motion Templates

Motion templates (`.pkl` files) are a key optimization feature that also enhances privacy. Instead of processing the driving video repeatedly, its extracted motion information can be saved as a template.

**Benefits:**
*   **Accelerated Inference:** Once a motion template is generated from a driving video, it can be reused for subsequent animations, eliminating the need to re-extract motion features from the video each time. This significantly speeds up the animation process.
*   **Privacy Protection:** Motion templates contain only the motion data (keypoints, pose, expression) and do not store any visual information from the original driving video. This allows users to share or reuse motion without exposing the original driving subject's identity.

**Generation and Usage:**
Motion templates are automatically generated and saved as `.pkl` files with the same base name as the driving video (e.g., `d0.mp4` -> `d0.pkl`). These templates can then be used as input for the driving video argument (`-d` or `--driving`).

```bash
# Generate a motion template (happens automatically when using a video as driving input)
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d0.mp4

# Use a pre-generated motion template for animation
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d5.pkl
```

Sources:
*   [readme.md:216-220]()
*   [assets/docs/changelog/2024-07-10.md:12-14]()

## 4. Hardware Considerations

The choice of hardware significantly impacts performance.

*   **NVIDIA GPUs:** Provide the best performance due to CUDA acceleration and support for half-precision inference and `torch.compile`.
*   **Apple Silicon (macOS):** Supported for human mode, but performance is considerably slower (e.g., 20x slower than an RTX 4090) [readme.md:158](). Animal mode is not supported on macOS due to `X-Pose` dependency limitations [readme.md:125]().
*   **CPU:** Supported as a fallback (`--flag_force_cpu`), but inference will be substantially slower.

Sources:
*   [readme.md:158]()
*   [readme.md:125]()

## 5. Inference Speed Evaluation

A dedicated script, `speed.py`, is provided to benchmark the inference speed of individual modules within the LivePortrait system. This script measures the average inference time for the Appearance Feature Extractor, Motion Extractor, Warping Network, SPADE Decoder, and the Stitching and Retargeting Modules.

**Execution:**

```bash
python speed.py
```

**Process:**
1.  **Initialization:** Random input tensors are generated and moved to the specified device (GPU by default) [speed.py:20-46]().
2.  **Model Loading and Compilation:** Models are loaded and compiled using `torch.compile` in `max-autotune` mode, and set to evaluation mode (`.eval()`) [speed.py:49-80]().
3.  **Warm-up:** Models are run for a few iterations to allow for JIT compilation and GPU warm-up before actual measurements begin [speed.py:83-97]().
4.  **Measurement:** Inference times are recorded for each module over 100 runs, with `torch.cuda.synchronize()` ensuring accurate timing [speed.py:100-143]().
5.  **Results:** Average and standard deviation of inference times (in milliseconds) are printed, along with the number of parameters for each model [speed.py:146-166]().

**Diagram: Inference Speed Evaluation Flow**
```mermaid
graph TD
    A[Start speed.py] --> B{Initialize Inputs<br/>(Random Tensors, GPU)}
    B --> C{Load Models<br/>(F, M, W, G, S, R)}
    C --> D{Compile Models<br/>(torch.compile, max-autotune)}
    D --> E{Warm-up Models<br/>(10 runs)}
    E --> F{Measure Inference Times<br/>(100 runs, cuda.synchronize)}
    F --> G{Calculate Averages & Std Dev}
    G --> H[Print Benchmark Results]
    H --> I[End]
```

Sources:
*   [speed.py]()
*   [speed.py:20-46]()
*   [speed.py:49-80]()
*   [speed.py:83-97]()
*   [speed.py:100-143]()
*   [speed.py:146-166]()

## 6. Other Optimizations

*   **Video Auto-Cropping:** The `--flag_crop_driving_video` option automatically crops driving videos to a 1:1 aspect ratio, focusing on the head area. This ensures consistent input dimensions for the models, which can contribute to more stable and efficient processing [readme.md:201-217]().
*   **Input Resizing:** Source images and videos are resized to a consistent `input_shape` (default 256x256) during preparation, ensuring uniform input to the neural networks [src/live_portrait_wrapper.py:88-90]().

Sources:
*   [readme.md:201-217]()
*   [src/live_portrait_wrapper.py:88-90]()

---

