<!-- source: DeepWiki mcp.deepwiki.com · repo kaldi-asr/kaldi · page 4 GPU Acceleration · fetched 2026-11-19 -->

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cudafeat/feature-online-cmvn-cuda.cu](src/cudafeat/feature-online-cmvn-cuda.cu)
- [src/cudamatrix/cu-allocator.cc](src/cudamatrix/cu-allocator.cc)
- [src/cudamatrix/cu-allocator.h](src/cudamatrix/cu-allocator.h)
- [src/cudamatrix/cu-array-test.cc](src/cudamatrix/cu-array-test.cc)
- [src/cudamatrix/cu-array.h](src/cudamatrix/cu-array.h)
- [src/cudamatrix/cu-block-matrix-test.cc](src/cudamatrix/cu-block-matrix-test.cc)
- [src/cudamatrix/cu-block-matrix.cc](src/cudamatrix/cu-block-matrix.cc)
- [src/cudamatrix/cu-common.cc](src/cudamatrix/cu-common.cc)
- [src/cudamatrix/cu-common.h](src/cudamatrix/cu-common.h)
- [src/cudamatrix/cu-compressed-matrix.cc](src/cudamatrix/cu-compressed-matrix.cc)
- [src/cudamatrix/cu-device-test.cc](src/cudamatrix/cu-device-test.cc)
- [src/cudamatrix/cu-device.cc](src/cudamatrix/cu-device.cc)
- [src/cudamatrix/cu-device.h](src/cudamatrix/cu-device.h)
- [src/cudamatrix/cu-kernels-ansi.h](src/cudamatrix/cu-kernels-ansi.h)
- [src/cudamatrix/cu-kernels.cu](src/cudamatrix/cu-kernels.cu)
- [src/cudamatrix/cu-kernels.h](src/cudamatrix/cu-kernels.h)
- [src/cudamatrix/cu-math-test.cc](src/cudamatrix/cu-math-test.cc)
- [src/cudamatrix/cu-math.cc](src/cudamatrix/cu-math.cc)
- [src/cudamatrix/cu-math.h](src/cudamatrix/cu-math.h)
- [src/cudamatrix/cu-matrix-inl.h](src/cudamatrix/cu-matrix-inl.h)
- [src/cudamatrix/cu-matrix-speed-test.cc](src/cudamatrix/cu-matrix-speed-test.cc)
- [src/cudamatrix/cu-matrix-test.cc](src/cudamatrix/cu-matrix-test.cc)
- [src/cudamatrix/cu-matrix.cc](src/cudamatrix/cu-matrix.cc)
- [src/cudamatrix/cu-matrix.h](src/cudamatrix/cu-matrix.h)
- [src/cudamatrix/cu-packed-matrix-test.cc](src/cudamatrix/cu-packed-matrix-test.cc)
- [src/cudamatrix/cu-packed-matrix.cc](src/cudamatrix/cu-packed-matrix.cc)
- [src/cudamatrix/cu-sp-matrix-speed-test.cc](src/cudamatrix/cu-sp-matrix-speed-test.cc)
- [src/cudamatrix/cu-sp-matrix-test.cc](src/cudamatrix/cu-sp-matrix-test.cc)
- [src/cudamatrix/cu-sp-matrix.cc](src/cudamatrix/cu-sp-matrix.cc)
- [src/cudamatrix/cu-sp-matrix.h](src/cudamatrix/cu-sp-matrix.h)
- [src/cudamatrix/cu-sparse-matrix.cc](src/cudamatrix/cu-sparse-matrix.cc)
- [src/cudamatrix/cu-tp-matrix-test.cc](src/cudamatrix/cu-tp-matrix-test.cc)
- [src/cudamatrix/cu-tp-matrix.cc](src/cudamatrix/cu-tp-matrix.cc)
- [src/cudamatrix/cu-tp-matrix.h](src/cudamatrix/cu-tp-matrix.h)
- [src/cudamatrix/cu-vector-speed-test.cc](src/cudamatrix/cu-vector-speed-test.cc)
- [src/cudamatrix/cu-vector-test.cc](src/cudamatrix/cu-vector-test.cc)
- [src/cudamatrix/cu-vector.cc](src/cudamatrix/cu-vector.cc)
- [src/cudamatrix/cu-vector.h](src/cudamatrix/cu-vector.h)
- [src/cudamatrix/cublas-wrappers.h](src/cudamatrix/cublas-wrappers.h)
- [src/hip/hipify.h](src/hip/hipify.h)
- [src/makefiles/hip_64bit.mk](src/makefiles/hip_64bit.mk)
- [src/matrix/cblas-wrappers.h](src/matrix/cblas-wrappers.h)
- [src/matrix/kaldi-matrix.cc](src/matrix/kaldi-matrix.cc)
- [src/matrix/kaldi-matrix.h](src/matrix/kaldi-matrix.h)
- [src/matrix/kaldi-vector.cc](src/matrix/kaldi-vector.cc)
- [src/matrix/kaldi-vector.h](src/matrix/kaldi-vector.h)
- [src/matrix/matrix-lib-test.cc](src/matrix/matrix-lib-test.cc)
- [src/matrix/optimization.cc](src/matrix/optimization.cc)
- [src/matrix/optimization.h](src/matrix/optimization.h)
- [src/matrix/packed-matrix.cc](src/matrix/packed-matrix.cc)
- [src/matrix/packed-matrix.h](src/matrix/packed-matrix.h)
- [src/matrix/qr.cc](src/matrix/qr.cc)
- [src/matrix/sp-matrix-inl.h](src/matrix/sp-matrix-inl.h)
- [src/matrix/sp-matrix.cc](src/matrix/sp-matrix.cc)
- [src/matrix/sp-matrix.h](src/matrix/sp-matrix.h)
- [src/matrix/tp-matrix.cc](src/matrix/tp-matrix.cc)
- [src/nnet2/nnet-component-test.cc](src/nnet2/nnet-component-test.cc)
- [src/nnet2/nnet-component.cc](src/nnet2/nnet-component.cc)
- [src/nnet2/nnet-component.h](src/nnet2/nnet-component.h)

</details>



This document provides an overview of the GPU acceleration infrastructure in Kaldi, which enables significant performance improvements for computationally intensive operations, particularly for neural network training and decoding. The GPU acceleration system in Kaldi primarily uses NVIDIA's CUDA platform, with support for HIP (AMD's Heterogeneous-Compute Interface for Portability) as well.

For information about specific neural network implementations that benefit from this acceleration, see [Neural Network Framework](#3).

## Architecture Overview

The GPU acceleration in Kaldi is built around several key components that work together to provide efficient GPU-based computation while maintaining compatibility with CPU-only environments.

```mermaid
flowchart TB
    subgraph "CUDA Memory Management"
        CuDevice["CuDevice Singleton"] --> CuAllocator["CuAllocator (Memory Cache)"]
        CuDevice --> ThreadLocal["Thread-Local CUDA Handles"]
        CuAllocator --> CudaMalloc["CUDA Memory Management"]
    end
    
    subgraph "Matrix Operations"
        CuMatrixBase["CuMatrixBase (Abstract Base)"]
        CuMatrix["CuMatrix"]
        CuVector["CuVector"]
        
        CuMatrixBase --> CuMatrix
        CuMatrixBase --> CuVector
        
        CuMatrix --> CUDAKernels["CUDA Kernels"]
        CuVector --> CUDAKernels
        
        CuMatrix --> CUBLASWrappers["cuBLAS API Wrappers"]
        CuMatrix --> CUSPARSEWrappers["cuSPARSE API Wrappers"]
    end
    
    subgraph "CPU Fallback"
        CPUMatrix["Matrix Operations"]
        CPUWrappers["BLAS Wrappers"]
        
        CPUMatrix --> CPUWrappers
    end
    
    CuDevice --> |"CUDA available?"| CuMatrix
    CuDevice -->|"No CUDA"| CPUMatrix
    NnetComponent["Neural Network Components"] --> CuMatrix
```

Sources:
- [src/cudamatrix/cu-device.cc]()
- [src/cudamatrix/cu-matrix.cc]()
- [src/cudamatrix/cu-kernels.cu]()
- [src/cudamatrix/cu-common.h]()

### Key Components

The GPU acceleration system consists of several primary components:

1. **CuDevice**: A singleton class that manages GPU device selection, initialization, and handles to CUDA libraries
2. **CuMatrix/CuVector**: GPU-accelerated matrix and vector classes 
3. **CUDA Kernels**: Custom CUDA implementations of matrix operations
4. **Memory Management**: Efficient allocation and caching of GPU memory
5. **Fallback Mechanism**: Automatic fallback to CPU implementations when GPU is unavailable

Sources:
- [src/cudamatrix/cu-device.h]()
- [src/cudamatrix/cu-matrix.h]()
- [src/cudamatrix/cu-kernels.h]()

## Device Management

The `CuDevice` class is responsible for managing the GPU device, including selection, initialization, and providing access to CUDA libraries.

```mermaid
classDiagram
    class CuDevice {
        -static int32 device_id_
        -static bool multi_threaded_
        -static unordered_map~string,double~ profile_map_
        -static int64 free_memory_at_startup_
        -static cudaDeviceProp properties_
        -thread_local static CuDevice this_thread_device_
        +static CuDevice& Instantiate()
        +bool Enabled()
        +void SelectGpuId(std::string use_gpu)
        +void AllowMultithreading()
        +void FinalizeActiveGpu()
        +cublasHandle_t GetCublasHandle()
        +cusparseHandle_t GetCusparseHandle()
        +curandGenerator_t GetCurandHandle()
        +void Free(void* ptr)
        +void* Malloc(size_t size)
        +void SynchronizeGpu()
        +void PrintProfile()
    }
```

Sources:
- [src/cudamatrix/cu-device.h:72-192]()
- [src/cudamatrix/cu-device.cc]()

### Device Selection

Device selection logic handles different scenarios:

- **"yes"**: Requires a GPU, will throw an error if none is available
- **"optional"**: Will use a GPU if available, falls back to CPU if not
- **"no"**: Explicitly runs on CPU
- **"wait"**: Will wait until a GPU becomes available

The selection process prioritizes GPUs with the most free memory to ensure optimal performance.

Sources:
- [src/cudamatrix/cu-device.cc:166-278]()

### Initialization Sequence

The initialization process:

1. Gets the number of available CUDA devices
2. Attempts to create a CUDA context for a selected device
3. Initializes handles for cuBLAS, cuSPARSE, cuRAND, and cuSOLVER (if available)
4. Sets up tensor cores if supported and requested
5. Seeds the random number generator
6. Logs information about the selected device

Sources:
- [src/cudamatrix/cu-device.cc:90-164]()
- [src/cudamatrix/cu-device.cc:281-354]()

## Matrix Operations

The GPU-accelerated matrix operations are implemented through the `CuMatrix` and `CuVector` classes, which provide GPU-accelerated versions of the CPU `Matrix` and `Vector` classes.

```mermaid
classDiagram
    class MatrixBase~Real~ {
        #Real* data_
        #MatrixIndexT num_rows_
        #MatrixIndexT num_cols_
        #MatrixIndexT stride_
    }
    
    class CuMatrixBase~Real~ {
        #Real* data_
        #MatrixIndexT num_rows_
        #MatrixIndexT num_cols_
        #MatrixIndexT stride_
        +void AddMatMat(...)
        +void CopyFromMat(...)
        +void AddDiagVecMat(...)
        +void Sigmoid(...)
        +void Tanh(...)
        +void Scale(Real value)
        +void SetZero()
    }
    
    class CuMatrix~Real~ {
        +CuMatrix()
        +CuMatrix(MatrixIndexT r, MatrixIndexT c)
        +void Resize(MatrixIndexT r, MatrixIndexT c)
        +void Destroy()
        +void Swap(CuMatrix<Real> *mat)
    }
    
    CuMatrixBase~Real~ <|-- CuMatrix~Real~
```

Sources:
- [src/cudamatrix/cu-matrix.h:79-1062]()
- [src/cudamatrix/cu-matrix.cc]()

### Operation Flow

When a matrix operation is called:

1. Check if CUDA is available and enabled
2. If yes, perform the operation on the GPU using CUDA kernels or cuBLAS calls
3. If no, fall back to the CPU implementation

Example for matrix multiplication from [src/cudamatrix/cu-matrix.cc]:

```cpp
template<typename Real>
void CuMatrixBase<Real>::AddMatMat(const Real alpha,
                                   const CuMatrixBase<Real>& A,
                                   MatrixTransposeType transA,
                                   const CuMatrixBase<Real>& B,
                                   MatrixTransposeType transB,
                                   const Real beta) {
#if HAVE_CUDA == 1
  if (CuDevice::Instantiate().Enabled()) {
    // GPU implementation using cublas
    // ...
  } else
#endif
  {
    // CPU implementation
    Mat().AddMatMat(alpha, A.Mat(), transA, B.Mat(), transB, beta);
  }
}
```

Sources:
- [src/cudamatrix/cu-matrix.cc:170-185]()
- [src/cudamatrix/cu-kernels.cu]()

### CUDA Kernels

Custom CUDA kernels implement operations not efficiently handled by standard CUDA libraries. These kernels are in the `cu-kernels.cu` file and wrapped by C++ template functions in `cu-kernels.h`.

The kernels implement functionality such as:
- Element-wise operations (add, scale, sigmoid, etc.)
- Specialized matrix operations (add diagonal, multiply by diagonal, etc.)
- Reduction operations (sum, trace, etc.)

Sources:
- [src/cudamatrix/cu-kernels.cu:50-1002]()
- [src/cudamatrix/cu-kernels.h:41-205]()

## Memory Management

Efficient memory management is critical for GPU performance. Kaldi uses a sophisticated memory management system with caching to reduce the overhead of frequent allocations.

### Memory Allocation

The `CuDevice` class provides methods for memory allocation:
- `Malloc`: Allocates memory on the GPU
- `MallocPitch`: Allocates pitched memory for 2D arrays
- `Free`: Frees allocated memory

These methods use a memory caching system to avoid frequent calls to `cudaMalloc` and `cudaFree`, which can be expensive.

Sources:
- [src/cudamatrix/cu-device.cc]()
- [src/cudamatrix/cu-allocator.cc]()

### Thread Safety

The GPU acceleration system in Kaldi is designed to be thread-safe, with each thread having its own CUDA stream and device context. This allows multiple threads to use the GPU concurrently.

```mermaid
flowchart TB
    MainThread["Main Application Thread"] --> Initialize["Initialize CuDevice"]
    Initialize --> SelectGPU["Select GPU Device"]
    
    subgraph "Thread 1"
        Thread1["Worker Thread 1"] --> Instance1["Get CuDevice Instance"]
        Instance1 --> Stream1["Use Thread-Local CUDA Stream"]
        Stream1 --> Operation1["Perform Matrix Operations"]
    end
    
    subgraph "Thread 2"
        Thread2["Worker Thread 2"] --> Instance2["Get CuDevice Instance"]
        Instance2 --> Stream2["Use Thread-Local CUDA Stream"]
        Stream2 --> Operation2["Perform Matrix Operations"]
    end
    
    SelectGPU --> Thread1
    SelectGPU --> Thread2
```

Sources:
- [src/cudamatrix/cu-device.h:634]()
- [src/cudamatrix/cu-device.cc:91-115]()

## Performance Profiling

Kaldi includes built-in profiling capabilities to help identify bottlenecks in GPU operations.

### Profiling Features

- `AccuProfile`: Records time spent in GPU operations
- `PrintProfile`: Outputs profiling information
- `PrintMemoryUsage`: Outputs GPU memory usage information

Example profiling output:
```
[cudevice profile]
AddMatMat   0.352s
Sigmoid     0.210s
Scale       0.088s
Total GPU time: 0.650s
```

Sources:
- [src/cudamatrix/cu-device.cc:527-577]()

## Integration with Neural Networks

The GPU acceleration system is particularly important for neural network training and decoding, which involve intensive matrix operations. The neural network components in Kaldi use `CuMatrix` and `CuVector` for their computations.

### Neural Network Component Integration

Neural network components use the GPU-accelerated matrix operations for:
- Forward propagation
- Backward propagation
- Parameter updates

This provides significant speedups for training and decoding neural networks.

Sources:
- [src/nnet2/nnet-component.h]()
- [src/nnet2/nnet-component.cc]()

## Advanced Features

### Tensor Core Support

For newer NVIDIA GPUs with Tensor Cores, Kaldi includes support for these accelerated operations:

```cpp
#if CUDA_VERSION >= 11000
    cublas_compute_type_ = CUBLAS_COMPUTE_32F;
    cublas_gemm_algo_ = CUBLAS_GEMM_DEFAULT;
    // Enable tensor cores in CUBLAS
    if ((properties_.major >= 8) && (device_options_.use_tf32_compute)) {
      // Use TF32 compute for Ampere Tensor Cores
      cublas_compute_type_ = CUBLAS_COMPUTE_32F_FAST_TF32;
      cublas_gemm_algo_ = CUBLAS_GEMM_DEFAULT_TENSOR_OP;
    }
    if (device_options_.use_tensor_cores) {
      // Use FP16 compute for pre-Ampere Tensor Cores
      cublas_compute_type_ = CUBLAS_COMPUTE_32F_FAST_16F;
      cublas_gemm_algo_ = CUBLAS_GEMM_DEFAULT_TENSOR_OP;
    }
#endif
```

Sources:
- [src/cudamatrix/cu-device.cc:310-324]()

### HIP Support

Kaldi includes support for AMD GPUs through the HIP platform, which allows the same code to run on both NVIDIA and AMD hardware. This is conditional on the __IS_HIP_COMPILE__ flag.

Sources:
- [src/cudamatrix/cu-common.h:34-42]()
- [src/cudamatrix/cu-device.cc:26-36]()

## Best Practices and Troubleshooting

### GPU Usage Best Practices

1. **Batch Processing**: Process data in batches to maximize GPU utilization
2. **Minimize Host-Device Transfers**: Avoid frequent transfers between CPU and GPU
3. **Use Appropriate Matrix Dimensions**: Dimensions that are multiples of warp size (32) often perform better
4. **Compute Exclusive Mode**: When possible, run in compute-exclusive mode for best performance

### Troubleshooting

Common issues and solutions:
- **No CUDA GPU detected**: Ensure CUDA drivers are installed and GPU is recognized
- **Out of memory errors**: Reduce batch sizes or model size
- **Performance issues**: Use profiling to identify bottlenecks

Sources:
- [src/cudamatrix/cu-device.cc:187-194]()
- [src/cudamatrix/cu-device.cc:249-255]()

## Conclusion

The GPU acceleration system in Kaldi provides significant performance improvements for computationally intensive operations, particularly for neural network training and decoding. It is designed to be flexible, thread-safe, and to gracefully fall back to CPU implementations when GPU is unavailable.

---

