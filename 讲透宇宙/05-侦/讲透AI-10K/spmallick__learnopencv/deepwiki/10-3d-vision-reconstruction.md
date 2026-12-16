<!-- source: DeepWiki mcp.deepwiki.com · repo spmallick/learnopencv · page 10 3D Vision & Reconstruction · fetched 2026-11-19 -->

# 3D Vision & Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Depth-Perception-Using-Stereo-Camera/README.md](Depth-Perception-Using-Stereo-Camera/README.md)
- [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt](Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt)
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp](Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp)
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp](Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp)
- [Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp](Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp)
- [Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py](Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py)
- [Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py](Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py)
- [Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py](Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py)
- [Depth-Perception-Using-Stereo-Camera/python/requirements.txt](Depth-Perception-Using-Stereo-Camera/python/requirements.txt)
- [Monocular SLAM for Robotics implementation in python/.gitignore](Monocular SLAM for Robotics implementation in python/.gitignore)
- [Monocular SLAM for Robotics implementation in python/README.md](Monocular SLAM for Robotics implementation in python/README.md)
- [Monocular SLAM for Robotics implementation in python/display.py](Monocular SLAM for Robotics implementation in python/display.py)
- [Monocular SLAM for Robotics implementation in python/extractor.py](Monocular SLAM for Robotics implementation in python/extractor.py)
- [Monocular SLAM for Robotics implementation in python/main.py](Monocular SLAM for Robotics implementation in python/main.py)
- [Monocular SLAM for Robotics implementation in python/pointmap.py](Monocular SLAM for Robotics implementation in python/pointmap.py)
- [Monocular SLAM for Robotics implementation in python/readme-images/monocular-slam-opencv-featured-2026.jpg](Monocular SLAM for Robotics implementation in python/readme-images/monocular-slam-opencv-featured-2026.jpg)
- [Monocular SLAM for Robotics implementation in python/utils.py](Monocular SLAM for Robotics implementation in python/utils.py)
- [UnderstandingLensDistortion/CMakeLists.txt](UnderstandingLensDistortion/CMakeLists.txt)
- [UnderstandingLensDistortion/README.md](UnderstandingLensDistortion/README.md)
- [UnderstandingLensDistortion/Undistort.cpp](UnderstandingLensDistortion/Undistort.cpp)
- [UnderstandingLensDistortion/Undistort.py](UnderstandingLensDistortion/Undistort.py)

</details>



This section provides a high-level overview of 3D computer vision and reconstruction techniques implemented within the LearnOpenCV repository. It covers methods for perceiving depth, building 3D maps, and rendering realistic 3D scenes. Each sub-topic is introduced briefly, with links to dedicated child pages for in-depth technical details and code examples.

## 3D Gaussian Splatting

3D Gaussian Splatting is a novel technique for real-time radiance field rendering, offering high-quality 3D scene representation and fast rendering speeds. This approach utilizes 3D Gaussians as primitives to model scenes, which can then be efficiently rasterized. The repository explores CUDA-accelerated implementations, including the `gsplat` library, and extends the concept to 2D Gaussian Splatting and object insertion.

For details, see [3D Gaussian Splatting](#10.1).

## Stereo Vision & Depth Estimation

Stereo vision is a fundamental technique for inferring depth information from multiple camera views, typically a stereo pair. This section covers the process of rectifying stereo images, estimating disparity maps, and converting disparity into real-world depth measurements. Implementations include traditional methods like OpenCV's `StereoBM` [Depth-Perception-Using-Stereo-Camera/README.md:7-8]() and deep learning approaches such as PSMNet and STTR. The repository also demonstrates applications in Advanced Driver-Assistance Systems (ADAS) and techniques for correcting lens distortion, which is crucial for accurate stereo measurements.

The C++ implementation for stereo depth estimation uses `CMakeLists.txt` to define executables like `disparity_params_gui`, `disparity2depth_calib`, `obstacle_avoidance`, and `stereo_depth_cli` [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:36-40](). These tools facilitate parameter tuning, depth model calibration, and obstacle detection.

### Stereo Depth Estimation Workflow
```mermaid
graph TD
    A["Input: Left & Right Camera Feeds"] --> B("Rectify Stereo Pair (cv::remap)")
    B --> C("Compute Disparity Map (cv::StereoBM)")
    C --> D("Calibrate Disparity-to-Depth Model")
    D --> E("Estimate Depth & Visualize Obstacles")
    E --> F["Output: Depth Map, Obstacle Visualization"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [Depth-Perception-Using-Stereo-Camera/README.md:7-8]()
- [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:36-40]()

### C++ Stereo Depth Components
```mermaid
graph TD
    subgraph "C++ Stereo Depth Module"
        stereo_depth_lib["stereo_depth.cpp (Library)"]
        disparity_params_gui_exe["disparity_params_gui.cpp (Executable)"]
        disparity2depth_calib_exe["disparity2depth_calib.cpp (Executable)"]
        obstacle_avoidance_exe["obstacle_avoidance.cpp (Executable)"]
        stereo_depth_cli_exe["stereo_depth_cli.cpp (Executable)"]
    end

    stereo_depth_lib -- "Links to" --> disparity_params_gui_exe
    stereo_depth_lib -- "Links to" --> disparity2depth_calib_exe
    stereo_depth_lib -- "Links to" --> obstacle_avoidance_exe
    stereo_depth_lib -- "Links to" --> stereo_depth_cli_exe

    disparity2depth_calib_exe -- "Uses" --> loadConfig("learnopencv::stereo::loadConfig")
    disparity2depth_calib_exe -- "Uses" --> loadRectificationMaps("learnopencv::stereo::loadRectificationMaps")
    disparity2depth_calib_exe -- "Uses" --> createMatcher("learnopencv::stereo::createMatcher")
    disparity2depth_calib_exe -- "Uses" --> rectifyPair("learnopencv::stereo::rectifyPair")
    disparity2depth_calib_exe -- "Uses" --> computeDisparity("learnopencv::stereo::computeDisparity")
    disparity2depth_calib_exe -- "Uses" --> disparityVisualization("learnopencv::stereo::disparityVisualization")
    disparity2depth_calib_exe -- "Uses" --> fitDepthModel("learnopencv::stereo::fitDepthModel")

    disparity2depth_calib_exe -- "Interacts with" --> OpenCV_VideoCapture["cv::VideoCapture"]
    disparity2depth_calib_exe -- "Interacts with" --> OpenCV_GUI["cv::namedWindow, cv::setMouseCallback, cv::imshow, cv::waitKey"]

    classDef exeStyle fill:#f9f,stroke:#333,stroke-width:2px;
    class disparity_params_gui_exe,disparity2depth_calib_exe,obstacle_avoidance_exe,stereo_depth_cli_exe exeStyle
    classDef libStyle fill:#ace,stroke:#333,stroke-width:2px;
    class stereo_depth_lib libStyle
```
The `disparity2depth_calib.cpp` executable [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:120]() demonstrates the calibration process. It uses `learnopencv::stereo::loadConfig` to load stereo parameters, `learnopencv::stereo::loadRectificationMaps` for rectification maps, and `learnopencv::stereo::createMatcher` to set up the disparity computation [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:123-127](). The `onMouse` callback function [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:94-116]() allows users to interactively sample disparity values for depth calibration.

For details, see [Stereo Vision & Depth Estimation](#10.2).

Sources:
- [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:36-40]()
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:94-116]()
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:120]()
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:123-127]()

## Monocular SLAM & Robotics

Simultaneous Localization and Mapping (SLAM) is a crucial capability for autonomous systems, allowing them to build a map of an unknown environment while simultaneously tracking their own location within it. This section focuses on monocular SLAM, which uses a single camera as its primary sensor. The implementation leverages feature extraction (e.g., ORB descriptors), two-view pose recovery, and sparse triangulation to construct a 3D point cloud map and estimate camera trajectory. The `pointmap.py` module [Monocular SLAM for Robotics implementation in python/pointmap.py:1-2]() handles map storage and visualization, including rendering top-down trajectories and saving PLY point clouds [Monocular SLAM for Robotics implementation in python/pointmap.py:43-121](). The `main.py` script orchestrates the SLAM pipeline, processing video frames, extracting features using `extractor.py` [Monocular SLAM for Robotics implementation in python/extractor.py:1-2](), and updating the map and camera pose [Monocular SLAM for Robotics implementation in python/main.py:161-185]().

The repository also includes examples of autonomous vehicle path following using PID control and integration with ROS2, demonstrating practical applications of SLAM in robotics.

### Monocular SLAM Pipeline
```mermaid
graph TD
    A["Video Input (main.py)"] --> B{Frame Processing Loop}
    B --> C["Extract Features (extractor.py)"]
    C --> D{Match Features Between Frames}
    D --> E["Estimate Relative Pose (extractor.py)"]
    E --> F["Update Global Pose (main.py)"]
    F --> G["Triangulate 3D Points (main.py)"]
    G --> H["Add Points to Map (pointmap.py)"]
    H --> I["Render Trajectory & Point Cloud (pointmap.py)"]
    I --> J["Output: Trajectory Image, Feature Tracks Image, PLY Point Cloud"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [Monocular SLAM for Robotics implementation in python/main.py:161-185]()
- [Monocular SLAM for Robotics implementation in python/pointmap.py:1-2]()
- [Monocular SLAM for Robotics implementation in python/pointmap.py:43-121]()
- [Monocular SLAM for Robotics implementation in python/extractor.py:1-2]()

For details, see [Monocular SLAM & Robotics](#10.3).

---

