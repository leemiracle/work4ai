<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/TNN · page 7 Examples and Demos · fetched 2026-11-17 -->

# Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cn/user/compile.md](doc/cn/user/compile.md)
- [doc/cn/user/demo.md](doc/cn/user/demo.md)
- [doc/en/user/compile_en.md](doc/en/user/compile_en.md)
- [doc/en/user/demo_en.md](doc/en/user/demo_en.md)
- [examples/android/demo/CMakeLists.txt](examples/android/demo/CMakeLists.txt)
- [examples/android/demo/build.gradle](examples/android/demo/build.gradle)
- [platforms/windows/CMakeLists.txt](platforms/windows/CMakeLists.txt)
- [scripts/build_cuda_msvc.bat](scripts/build_cuda_msvc.bat)
- [source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu](source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu)
- [source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc)

</details>



This page provides a comprehensive guide to the examples and demos included in the TNN framework. These demos showcase TNN's capabilities across various platforms and serve as reference implementations for common computer vision and AI tasks. For information about model conversion, see [Model Conversion](#4), and for deployment details, see [Deployment](#5).

## Overview of TNN Demos

TNN provides pre-built demos across multiple platforms:

1. **iOS** - Face detection and image classification demos
2. **Android** - Face detection (image/video) and image classification with optional NPU acceleration
3. **Linux/macOS/Windows** - Various demos including image classification, face detection, object detection, etc.
4. **Cross-platform** - Specialized demos for ARM Linux and CUDA-enabled environments

These demos demonstrate how to use TNN for real-world AI applications and can serve as templates for your own projects.

## Demo Architecture

The TNN demos follow a consistent architecture pattern across platforms:

```mermaid
graph TD
    subgraph "Demo Application Layer"
        iOSDemo["iOS Demo<br>(TNNExamples)"]
        AndroidDemo["Android Demo<br>(tnn_wrapper.so)"]
        LinuxDemo["Linux/Mac/Windows Demo<br>(demo_x86_*)"]
        ArmLinuxDemo["ARM Linux Demo<br>(demo_arm_linux_*)"]
        CudaDemo["CUDA Demo<br>(demo_cuda_*)"]
    end
    
    subgraph "TNN SDK Layer"
        TNNSDKSample["TNNSDKSample<br>Base Class"]
        ImageClassifier["ImageClassifier"]
        UltraFaceDetector["UltraFaceDetector"]
        ObjectDetector["ObjectDetector"]
        PoseDetector["PoseDetector"]
        OCRDetector["OCRDetector"]
    end
    
    subgraph "TNN Core Layer"
        TNNInstance["TNN::Instance"]
        NetworkExec["Network Execution"]
        BlobManager["Blob Management"]
        MatConverter["Mat Conversion"]
    end
    
    subgraph "Hardware Acceleration"
        CPU["CPU Backend"]
        ARM["ARM NEON"]
        GPU["GPU/Metal/OpenCL"]
        NPU["Huawei NPU"]
        TensorRT["TensorRT"]
        OpenVINO["OpenVINO"]
    end
    
    iOSDemo --> TNNSDKSample
    AndroidDemo --> TNNSDKSample
    LinuxDemo --> TNNSDKSample
    ArmLinuxDemo --> TNNSDKSample
    CudaDemo --> TNNSDKSample
    
    TNNSDKSample --> ImageClassifier
    TNNSDKSample --> UltraFaceDetector
    TNNSDKSample --> ObjectDetector
    TNNSDKSample --> PoseDetector
    TNNSDKSample --> OCRDetector
    
    TNNSDKSample --> TNNInstance
    TNNInstance --> NetworkExec
    NetworkExec --> BlobManager
    TNNInstance --> MatConverter
    
    NetworkExec --> CPU
    NetworkExec --> ARM
    NetworkExec --> GPU
    NetworkExec --> NPU
    NetworkExec --> TensorRT
    NetworkExec --> OpenVINO
```

Sources: [doc/en/user/demo_en.md:557-621](), [examples/android/demo/CMakeLists.txt:1-132]()

## Demo Execution Flow

The typical execution flow across all demos follows this pattern:

```mermaid
sequenceDiagram
    participant App as "Demo App"
    participant SDK as "TNNSDKSample"
    participant TNN as "TNN::Instance"
    participant Network as "Network"
    participant Backend as "Hardware Backend"
    
    App->>SDK: Create predictor (e.g., ImageClassifier)
    SDK->>TNN: Init(protoPath, modelPath, computeUnits)
    TNN->>Network: Create Network
    Network->>Backend: Select Backend (CPU/GPU/NPU)
    
    App->>SDK: Create input Mat
    App->>SDK: Predict(input, output)
    SDK->>TNN: Forward()
    TNN->>Network: Execute Network
    Network->>Backend: Execute Layers
    Backend-->>Network: Return Results
    Network-->>TNN: Return Output
    TNN-->>SDK: Convert to Output Mat
    SDK-->>App: Return Processed Results
    
    App->>App: Visualize Results
```

Sources: [doc/en/user/demo_en.md:557-621]()

## iOS Demos

The iOS demos showcase TNN running on Apple mobile devices.

### Features
- Face detection - Using Ultra-Light-Fast-Generic-Face-Detector-1MB model
- Image classification - Using SqueezeNet model
- Support for both CPU and GPU (Metal) backends

### Running the iOS Demo
1. Download demo models:
   ```
   cd <path_to_tnn>/model
   sh download_model.sh
   ```
   
2. Open the TNNExamples project in Xcode (located at `examples/ios/`)

3. Set up your developer account and run on a real device

### Sample Results
- Face detection: ~6.3ms on iPhone 7 with ARM single thread
- Image classification: ~13.8ms on iPhone 7 with ARM single thread

Sources: [doc/en/user/demo_en.md:5-105]()

## Android Demos

The Android demos demonstrate TNN's capabilities on Android devices, with special support for Huawei NPU acceleration.

### Features
- Face detection (images) - Using Ultra-Light-Fast-Generic-Face-Detector-1MB model
- Face detection (video streams) - Real-time camera feed processing
- Image classification - Using SqueezeNet model
- Optional Huawei NPU acceleration (for supported devices)
- Optional OpenCL GPU acceleration

### Setup Requirements
- Android Studio 3.5 or above
- NDK version >= 18, <= 21 (NDK 22/23 may cause linking errors with third-party libraries)

### Running the Android Demo
1. Download demo models:
   ```
   cd <path_to_tnn>/model
   sh download_model.sh
   ```
   
2. For Huawei NPU support, modify `examples/android/demo/CMakeLists.txt`:
   ```
   set(TNN_HUAWEI_NPU_ENABLE ON CACHE BOOL "" FORCE)
   ```

3. Open the project in Android Studio and run on a connected device

### Performance Examples
- Face detection: ~32ms on Huawei P40 with ARM, ~9ms with NPU
- Face detection (video): ~122ms on Huawei P40 with ARM, ~28ms with NPU
- Image classification: ~81ms on Huawei P40 with ARM, ~2.5ms with NPU

Sources: [doc/en/user/demo_en.md:107-210](), [examples/android/demo/build.gradle:1-72](), [examples/android/demo/CMakeLists.txt:1-132]()

## Linux/macOS/Windows Demos

The desktop platform demos provide a variety of examples running on standard computing platforms.

### Available Demos
- **Image classification** (`demo_x86_imageclassify`) - Classifies objects in images
- **Face detection** (`demo_x86_facedetector`) - Detects faces in images
- **Object detection** (`demo_x86_objectdetector`) - Detects objects using models like YOLOv5
- **Reading comprehension** (`demo_x86_readingcomprehension`) - NLP demo for question answering
- **Pose detection** (`demo_x86_posedetector`) - Human pose estimation
- **Blazepose** (`demo_x86_blazepose`) - Google's BlazePose implementation
- **OCR detector** (`demo_x86_ocrdetector`) - Text detection and recognition
- **Webcam** (`demo_x86_webcam`) - Real-time face alignment using webcam feed

### Backend Options
- Native CPU execution
- OpenVINO acceleration (Intel platforms)
- CUDA/TensorRT acceleration (NVIDIA GPUs)

### Running the Desktop Demos
1. Install dependencies (OpenCV 3 for webcam-based demos)

2. Build the demos:
   - Linux: `cd examples/linux/x86 && ./build_linux_native.sh`
   - macOS: `cd examples/mac/x86 && ./build_macos_native.sh`
   - Windows: `cd examples\windows\x86 && .\build_msvc_native.bat`

3. Run a demo (example for image classification):
   ```
   ./demo_x86_imageclassify -p ../../../../model/SqueezeNet/squeezenet_v1.1.tnnproto -m ../../../../model/SqueezeNet/squeezenet_v1.1.tnnmodel -i ../../../assets/tiger_cat.jpg
   ```

Sources: [doc/en/user/demo_en.md:212-432]()

## Cross-Platform Demos

TNN includes specialized demos for ARM Linux and CUDA Linux environments.

### ARM Linux Demos
- Similar to the desktop demos but optimized for ARM architecture
- Suitable for embedded systems and edge devices
- Supports ARM NEON acceleration

### CUDA Linux Demos
- Optimized for NVIDIA GPUs using CUDA and TensorRT
- Provides high-performance inference
- Requires CUDA 10.2+ and TensorRT 7.1+

### Building Cross-Platform Demos
- ARM Linux: Configure toolchain in `build_aarch64_linux.sh` or `build_armhf_linux.sh`
- CUDA Linux: Configure CUDA and TensorRT paths in environment variables

Sources: [doc/en/user/demo_en.md:432-541](), [scripts/build_cuda_msvc.bat:1-88](), [platforms/windows/CMakeLists.txt:1-54]()

## Demo Code Structure

The demo code follows a consistent pattern across platforms:

### Demo Class Hierarchy
```mermaid
graph TD
    TNNSDKSample["TNNSDKSample<br>Base class for all demos"]
    
    ImageClassifier["ImageClassifier<br>Image classification demo"]
    UltraFaceDetector["UltraFaceDetector<br>Face detection demo"]
    ObjectDetector["ObjectDetector<br>Object detection demo"]
    ReadingComp["ReadingComprehension<br>NLP demo"]
    PoseDetector["PoseDetector<br>Pose estimation demo"]
    OCRDetector["OCRDetector<br>Text recognition demo"]
    
    TNNSDKInput["TNNSDKInput<br>Input wrapper"]
    TNNSDKOutput["TNNSDKOutput<br>Output wrapper"]
    
    TNNSDKSample --> ImageClassifier
    TNNSDKSample --> UltraFaceDetector
    TNNSDKSample --> ObjectDetector
    TNNSDKSample --> ReadingComp
    TNNSDKSample --> PoseDetector
    TNNSDKSample --> OCRDetector
    
    TNNSDKSample --> TNNSDKInput
    TNNSDKSample --> TNNSDKOutput
```

Sources: [doc/en/user/demo_en.md:557-621]()

### Common Code Pattern
All demos follow a similar coding pattern:

1. **Create a predictor**:
   ```cpp
   auto predictor = std::make_shared<ImageClassifier>();
   ```

2. **Initialize the predictor**:
   ```cpp
   option->compute_units = TNN_NS::TNNComputeUnitsCPU; // or GPU/NPU
   CHECK_TNN_STATUS(predictor->Init(option));
   ```

3. **Create input Mat**:
   ```cpp
   auto image_mat = std::make_shared<TNN_NS::Mat>(TNN_NS::DEVICE_NAIVE, TNN_NS::N8UC3, nchw, data);
   ```

4. **Run prediction**:
   ```cpp
   CHECK_TNN_STATUS(predictor->Predict(std::make_shared<TNNSDKInput>(image_mat), sdk_output));
   ```

5. **Process output** (example for face detection):
   ```cpp
   TNN_NS::Rectangle((void *)ifm_buf, image_height, image_width, face.x1, face.y1, face.x2, face.y2, scale_x, scale_y);
   ```

Sources: [doc/en/user/demo_en.md:557-621]()

## Models Used in Demos

The demos use a variety of pre-trained models:

| Demo Type | Model | Source |
|-----------|-------|--------|
| Face Detection | Ultra-Light-Fast-Generic-Face-Detector-1MB | https://github.com/Linzaer/Ultra-Light-Fast-Generic-Face-Detector-1MB |
| Image Classification | SqueezeNet v1.1 | https://github.com/forresti/SqueezeNet |
| Object Detection | YOLOv5s, MobileNetV2-SSD | Various sources |
| Reading Comprehension | BERT Squad | BERT model fine-tuned on SQuAD dataset |
| Pose Detection | Skeleton, BlazePose | Tencent's skeleton model and Google's BlazePose |

Sources: [doc/en/user/demo_en.md:90-207]()

## Common Issues and Solutions

### iOS Issues
- **Command CodeSign failed**: Check your Apple developer certificate and provisioning profile
- **Unable to install...**: Delete the existing app on the device before reinstalling

### Android Issues
- **Permission Denied errors**: Run Clean Project and retry
- **NPU support issues**: Ensure your Huawei phone has ROM version >= 100.320.xxx.xxxx
- **OpenCV errors**: Check that TNN_OPENCV_ENABLE is properly set and OpenCV path is correct

### Desktop Issues
- **Open file failed**: Check input image path is correct
- **Open label file failed**: Check the path to synset.txt is correct
- **CUDA/TensorRT errors**: Verify environment variables CUDNN_ROOT_DIR and TENSORRT_ROOT_DIR are set correctly

Sources: [doc/en/user/demo_en.md:542-555]()

## Getting Started with Your Own Demo

To create your own demo based on TNN examples:

1. Choose the most relevant existing demo as a starting point
2. Understand the demo architecture and code pattern
3. Prepare your model in TNN format (using tools described in [Model Conversion](#4))
4. Modify the demo code to handle your model's specific inputs and outputs
5. Compile and test your custom demo

Note that the demos are designed to work with specific model structures, so you may need to adapt the pre-processing and post-processing code for your own models.

Sources: [doc/en/user/demo_en.md:212-214]()