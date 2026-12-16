<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 9 Benchmarking · fetched 2026-11-17 -->

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)
- [doc/docs_en/benchmark/benchmark_tools.md](doc/docs_en/benchmark/benchmark_tools.md)
- [doc/docs_zh/benchmark/benchmark_tools.md](doc/docs_zh/benchmark/benchmark_tools.md)
- [doc/docs_zh/user_guides/visual_tool.md](doc/docs_zh/user_guides/visual_tool.md)
- [examples/common/tengine_operations.h](examples/common/tengine_operations.h)
- [examples/tm_efficientdet_uint8.c](examples/tm_efficientdet_uint8.c)
- [examples/tm_mobilefacenet.cpp](examples/tm_mobilefacenet.cpp)
- [examples/tm_mobilefacenet_uint8.cpp](examples/tm_mobilefacenet_uint8.cpp)
- [examples/tm_openpose.cpp](examples/tm_openpose.cpp)
- [examples/tm_yolov5.cpp](examples/tm_yolov5.cpp)

</details>



## Purpose and Scope

The benchmarking system in Tengine provides a standardized way to evaluate the performance of neural network models across different hardware platforms. It focuses specifically on measuring inference speed, allowing developers to compare model execution times across different hardware configurations, threading options, and precision modes. This information is essential for optimizing deployments in resource-constrained edge devices.

This page covers the official benchmarking tools provided with Tengine, how to use them, and how to interpret their results. For information about model quantization which can significantly impact benchmarking results, see the [Quantization](#4) page.

## Overview of the Benchmarking Process

The Tengine benchmarking process typically follows this workflow:

```mermaid
flowchart TD
    A["Original Model\n(ONNX, Caffe, TF, etc.)"] --> B["Convert to Benchmark .tmfile\nwith TM_FOR_BENCHMARK=1"]
    B --> C["tm_benchmark Tool"]
    D["Hardware Settings\n(threads, affinity, precision)"] --> C
    C --> E["Performance Metrics Report\n(min/max/avg execution times)"]
```

Sources: [benchmark/README.md:3-23](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

## Preparing Models for Benchmarking

While complete model files (with weights) can be used for benchmarking, Tengine provides a way to create specialized benchmark-only model files that contain just the network structure without parameters. These files are smaller and faster to transfer, making them ideal for benchmarking purposes.

To create benchmark-specific model files:

1. Set the environment variable before model conversion:
   ```bash
   export TM_FOR_BENCHMARK=1
   ```

2. Use the Tengine conversion tools to create a benchmark .tmfile:
   ```bash
   ./convert_tm_tool -f caffe -p mobilenet_v1.prototxt -m mobilenet_v1.caffemodel -o mobilenet_v1_benchmark.tmfile
   ```

Several pre-converted benchmark models are available in the `benchmark/models` directory for immediate testing.

Sources: [benchmark/README.md:3-21](https://github.com/OAID/Tengine/blob/main/benchmark/README.md), [doc/docs_en/benchmark/benchmark_tools.md:1-21](https://github.com/OAID/Tengine/blob/main/doc/docs_en/benchmark/benchmark_tools.md)

## The tm_benchmark Tool

The main benchmarking tool in Tengine is `tm_benchmark`, which is compiled as part of the Tengine build process and located at `build/install/bin/tm_benchmark`.

### Architecture of the Benchmark Tool

```mermaid
flowchart TD
    A["tm_benchmark"] --> B["Create Graph from .tmfile"]
    B --> C["Set Hardware Options\n(threads, affinity, precision)"]
    C --> D["Prerun Graph"]
    D --> E["Run Inference Loop\n(repeat_count times)"]
    E --> F["Measure Min/Max/Avg\nExecution Times"]
    F --> G["Report Performance Metrics"]
```

Sources: [benchmark/README.md:25-47](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### Command Line Options

| Option | Description |
|--------|-------------|
| `-h` | Display help information |
| `-r repeat_count` | Number of times to repeat inference (default: 1) |
| `-t thread_count` | Number of threads to use (default: 1) |
| `-p cpu_affinity` | CPU affinity setting (0:auto, 1:big, 2:middle, 3:little) |
| `-s net` | Select specific network to benchmark |

Sources: [benchmark/README.md:42-47](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### Example Usage

```bash
# Run with 5 repeats, 4 threads, on big cores
./tm_benchmark -r 5 -t 4 -p 1
```

Sources: [benchmark/README.md:49-56](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

## Example Output and Interpretation

The benchmark tool outputs the following information:
- Tengine library version
- Configuration settings (loop count, thread count, CPU affinity)
- For each model:
  - Minimum execution time (ms)
  - Maximum execution time (ms)
  - Average execution time (ms)

Example output:

```
loop_counts = 5
num_threads = 4
power       = 1
tengine-lite library version: 1.0-dev
     squeezenet_v1.1  min =   22.10 ms   max =   22.33 ms   avg =   22.24 ms
         mobilenetv1  min =   32.07 ms   max =   32.68 ms   avg =   32.49 ms
         mobilenetv2  min =   40.16 ms   max =   40.59 ms   avg =   40.32 ms
...
```

Sources: [benchmark/README.md:180-198](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

## Performance Optimization Factors

### Thread Count

Thread count controls how many CPU threads are used for parallel computation. It can be set with the `-t` option. Increasing thread count often improves performance until it matches the number of available CPU cores:

```mermaid
flowchart LR
    A["Single Thread"] --> B["Multiple Threads"]
    B --> C["Optimal Thread Count\n(matches hardware cores)"]
    
    subgraph "Performance Improvement"
    direction LR
    D["Lower Latency"] --- E["Higher Throughput"]
    end
```

Sources: [benchmark/README.md:90-110](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### CPU Affinity

CPU affinity controls which CPU cores are used for execution. This is especially important for heterogeneous architectures like big.LITTLE:

- `0`: Auto selection (system decides)
- `1`: Use big cores (high performance, higher power)
- `2`: Use middle cores (when available)
- `3`: Use little cores (power efficient, lower performance)

Sources: [benchmark/README.md:199-241](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### Precision Modes

Tengine supports different precision modes for inference:

- `FP32`: Full precision floating point (default)
- `UINT8`: 8-bit quantized integers (higher performance, some accuracy loss)

When benchmarking quantized models, the precision mode should be set accordingly in the application code using the `opt.precision` parameter:

```c
opt.precision = TENGINE_MODE_UINT8;
```

Sources: [examples/tm_mobilefacenet_uint8.cpp:50-55](https://github.com/OAID/Tengine/blob/main/examples/tm_mobilefacenet_uint8.cpp), [examples/tm_efficientdet_uint8.c:236-238](https://github.com/OAID/Tengine/blob/main/examples/tm_efficientdet_uint8.c)

## Benchmarking Results Analysis

### Impact of Hardware Configuration

The table below shows how performance varies across different hardware platforms for the same model (MobileNetV1):

| Platform | CPU Configuration | 1 Thread | Max Threads |
|----------|------------------|----------|-------------|
| Khadas VIM3 | Cortex-A73 2.2GHz x 4 + A53 1.8GHz x 2 | 104.26 ms | 32.49 ms (4 threads) |
| Raspberry Pi 4B | Cortex-A72 1.5GHz x 4 | 126.30 ms | 54.84 ms (4 threads) |
| Raspberry Pi 3B | Cortex-A53 1.2GHz x 4 | 364.92 ms | 123.29 ms (4 threads) |
| Loongson-3A4000 | 1.8GHz x 4 | 180.75 ms | 61.13 ms (4 threads) |

Sources: [benchmark/README.md:154-198](https://github.com/OAID/Tengine/blob/main/benchmark/README.md), [benchmark/README.md:316-358](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### Comparing Model Architectures

Different model architectures have different computational characteristics. The benchmark tool tests a variety of common models to provide a comprehensive performance profile:

| Model | Description | Typical Use Case |
|-------|-------------|------------------|
| squeezenet_v1.1 | Small model with fire modules | Resource-constrained classification |
| mobilenetv1/v2/v3 | Efficient models using depthwise convolutions | Mobile vision applications |
| shufflenetv2 | Uses channel shuffle operations | Mobile vision applications |
| resnet18/50 | Residual networks of different depths | Higher accuracy classification |
| googlenet, inceptionv3 | Networks with inception modules | High-accuracy classification |
| vgg16 | Large model with many parameters | High-accuracy classification |
| mssd, retinaface, yolov3_tiny | Object detection models | Localization and detection |
| mobilefacenets | Face recognition model | Face identification/verification |

Sources: [benchmark/README.md:65-89](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

## Implementing Custom Benchmarking

You can implement custom benchmarking in your applications using the same approach as the benchmark tool. Here's a typical pattern:

```c
// Measure inference time
double min_time = DBL_MAX;
double max_time = -DBL_MAX;
double total_time = 0.;

for (int i = 0; i < repeat_count; i++)
{
    double start = get_current_time();
    if (run_graph(graph, 1) < 0)
    {
        fprintf(stderr, "Run graph failed\n");
        return -1;
    }
    double end = get_current_time();
    double cur = end - start;
    total_time += cur;
    min_time = std::min(min_time, cur);
    max_time = std::max(max_time, cur);
}

fprintf(stderr, "Repeat %d times, thread %d, avg time %.2f ms, max_time %.2f ms, min_time %.2f ms\n",
        repeat_count, num_thread, total_time / repeat_count, max_time, min_time);
```

Sources: [examples/tm_yolov5.cpp:385-404](https://github.com/OAID/Tengine/blob/main/examples/tm_yolov5.cpp), [examples/tm_openpose.cpp:225-245](https://github.com/OAID/Tengine/blob/main/examples/tm_openpose.cpp)

## Benchmarking Integration in the CI/CD Pipeline

Tengine incorporates benchmarking into its continuous integration and delivery pipeline to ensure performance regressions are caught early. The process typically includes:

```mermaid
flowchart TD
    A["Code Changes"] --> B["Automated Build"]
    B --> C["Functional Tests"]
    C --> D["Performance Benchmarks"]
    D --> E["Compare with Baseline"]
    E -->|Performance Regression| F["Alert Developers"]
    E -->|Performance Acceptable| G["Approve Changes"]
```

Sources: Based on the architecture diagram provided in the input.

## Conclusion

The Tengine benchmarking system provides developers with a standardized way to measure and compare neural network inference performance across different hardware platforms, threading configurations, and precision modes. By understanding these benchmarking tools and results, developers can make informed decisions about model selection, optimization, and deployment for their specific use cases.