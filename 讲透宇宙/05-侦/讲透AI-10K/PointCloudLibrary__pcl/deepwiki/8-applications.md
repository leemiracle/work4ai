<!-- source: DeepWiki mcp.deepwiki.com · repo PointCloudLibrary/pcl · page 8 Applications · fetched 2026-11-19 -->

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/3d_rec_framework/CMakeLists.txt](apps/3d_rec_framework/CMakeLists.txt)
- [apps/CMakeLists.txt](apps/CMakeLists.txt)
- [apps/cloud_composer/CMakeLists.txt](apps/cloud_composer/CMakeLists.txt)
- [apps/cloud_composer/ComposerTool.cmake](apps/cloud_composer/ComposerTool.cmake)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/cloud_composer.h](apps/cloud_composer/include/pcl/apps/cloud_composer/cloud_composer.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/cloud_view.h](apps/cloud_composer/include/pcl/apps/cloud_composer/cloud_view.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/cloud_viewer.h](apps/cloud_composer/include/pcl/apps/cloud_composer/cloud_viewer.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/commands.h](apps/cloud_composer/include/pcl/apps/cloud_composer/commands.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/item_inspector.h](apps/cloud_composer/include/pcl/apps/cloud_composer/item_inspector.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/project_model.h](apps/cloud_composer/include/pcl/apps/cloud_composer/project_model.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/tool_interface/abstract_tool.h](apps/cloud_composer/include/pcl/apps/cloud_composer/tool_interface/abstract_tool.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/tool_interface/tool_factory.h](apps/cloud_composer/include/pcl/apps/cloud_composer/tool_interface/tool_factory.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/toolbox_model.h](apps/cloud_composer/include/pcl/apps/cloud_composer/toolbox_model.h)
- [apps/cloud_composer/include/pcl/apps/cloud_composer/tools/normal_estimation.h](apps/cloud_composer/include/pcl/apps/cloud_composer/tools/normal_estimation.h)
- [apps/cloud_composer/resources/resources.qrc](apps/cloud_composer/resources/resources.qrc)
- [apps/cloud_composer/src/cloud_composer.cpp](apps/cloud_composer/src/cloud_composer.cpp)
- [apps/cloud_composer/src/cloud_composer_main_window.ui](apps/cloud_composer/src/cloud_composer_main_window.ui)
- [apps/cloud_composer/src/cloud_view.cpp](apps/cloud_composer/src/cloud_view.cpp)
- [apps/cloud_composer/src/cloud_viewer.cpp](apps/cloud_composer/src/cloud_viewer.cpp)
- [apps/cloud_composer/src/commands.cpp](apps/cloud_composer/src/commands.cpp)
- [apps/cloud_composer/src/item_inspector.cpp](apps/cloud_composer/src/item_inspector.cpp)
- [apps/cloud_composer/src/project_model.cpp](apps/cloud_composer/src/project_model.cpp)
- [apps/cloud_composer/src/toolbox_model.cpp](apps/cloud_composer/src/toolbox_model.cpp)
- [apps/cloud_composer/tools/normal_estimation.cpp](apps/cloud_composer/tools/normal_estimation.cpp)
- [apps/in_hand_scanner/CMakeLists.txt](apps/in_hand_scanner/CMakeLists.txt)
- [apps/modeler/CMakeLists.txt](apps/modeler/CMakeLists.txt)
- [apps/point_cloud_editor/CMakeLists.txt](apps/point_cloud_editor/CMakeLists.txt)
- [features/CMakeLists.txt](features/CMakeLists.txt)
- [filters/CMakeLists.txt](filters/CMakeLists.txt)
- [io/CMakeLists.txt](io/CMakeLists.txt)
- [kdtree/CMakeLists.txt](kdtree/CMakeLists.txt)
- [keypoints/CMakeLists.txt](keypoints/CMakeLists.txt)
- [octree/CMakeLists.txt](octree/CMakeLists.txt)
- [people/CMakeLists.txt](people/CMakeLists.txt)
- [registration/CMakeLists.txt](registration/CMakeLists.txt)
- [sample_consensus/CMakeLists.txt](sample_consensus/CMakeLists.txt)
- [segmentation/CMakeLists.txt](segmentation/CMakeLists.txt)
- [surface/CMakeLists.txt](surface/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/convert_pcd_ascii_binary.cpp](tools/convert_pcd_ascii_binary.cpp)
- [tools/converter.cpp](tools/converter.cpp)
- [tools/hdl_grabber_example.cpp](tools/hdl_grabber_example.cpp)
- [tools/openni_grabber_depth_example.cpp](tools/openni_grabber_depth_example.cpp)
- [tools/openni_grabber_example.cpp](tools/openni_grabber_example.cpp)
- [tools/openni_pcd_recorder.cpp](tools/openni_pcd_recorder.cpp)
- [visualization/CMakeLists.txt](visualization/CMakeLists.txt)

</details>



The PCL Applications module contains a collection of executable programs that demonstrate practical usage of PCL's capabilities on real-world tasks. These applications showcase how the core PCL libraries can be combined to build complete point cloud processing pipelines, from data acquisition through processing to visualization. They serve as both useful tools for end-users and instructive examples for developers creating their own PCL-based applications.

## Overview of PCL Applications

PCL provides several major applications and numerous smaller executable tools, each focusing on different aspects of point cloud processing. The applications are organized in the `apps/` directory of the PCL source tree, with each major application in its own subdirectory.

```mermaid
flowchart TD
    subgraph "PCL Applications"
        ih["In-Hand Scanner"] ---|"3D scanning of small objects"| gl
        cc["Cloud Composer"] ---|"GUI for point cloud manipulation"| gl
        pe["Point Cloud Editor"] ---|"Simple point cloud editing"| gl
        mod["PCL Modeler"] ---|"Reconstruction platform"| gl
        rec["3D Rec Framework"] ---|"3D object recognition"| gl
        gl["OpenGL Viewer<br>and Visualization"]
        cmd["Command-line Tools"]
    end
    
    subgraph "PCL Core Libraries"
        common["pcl_common"]
        io["pcl_io"]
        filters["pcl_filters"]
        features["pcl_features"]
        registration["pcl_registration"]
        segmentation["pcl_segmentation"]
        surface["pcl_surface"]
        viz["pcl_visualization"]
    end
    
    common --> ih
    io --> ih
    features --> ih
    
    common --> cc
    io --> cc
    filters --> cc
    viz --> cc
    
    common --> pe
    io --> pe
    filters --> pe
    
    common --> mod
    io --> mod
    filters --> mod
    surface --> mod
    
    common --> rec
    io --> rec
    features --> rec
    registration --> rec
    
    common --> cmd
    io --> cmd
    filters --> cmd
    segmentation --> cmd
    registration --> cmd
    
    Users["Users & Developers"] --> "PCL Applications"
```

Sources: [apps/CMakeLists.txt:1-277](apps/CMakeLists.txt:1-277), [apps/in_hand_scanner/CMakeLists.txt:1-120](apps/in_hand_scanner/CMakeLists.txt:1-120), [apps/cloud_composer/CMakeLists.txt:1-192](apps/cloud_composer/CMakeLists.txt:1-192)

## Major Applications

### In-Hand Scanner

The In-Hand Scanner is an interactive application designed for real-time 3D scanning of small objects. It uses depth sensors (such as those compatible with OpenNI) to acquire point cloud data, which is then processed, registered, and integrated into a consistent 3D model.

```mermaid
flowchart LR
    subgraph "In-Hand Scanner Pipeline"
        direction LR
        acq["Data Acquisition<br>OpenNIGrabber"] --> proc["Input Processing<br>InputDataProcessing"]
        proc --> reg["Registration<br>ICP"]
        reg --> integ["Integration<br>Integration"]
        integ --> vis["Visualization<br>OpenGLViewer"]
        
        feedback["User Feedback Loop"]
        
        vis --> feedback
        feedback --> acq
    end
```

Key components of the In-Hand Scanner include:

- **Data Acquisition**: Captures point cloud data using an OpenNI-compatible depth sensor
- **Input Processing**: Filters and preprocesses the raw point cloud data
- **Registration**: Aligns new data with the existing model using Iterative Closest Point (ICP)
- **Integration**: Merges registered data into the evolving 3D model
- **Visualization**: Renders the model and scan data in real-time using OpenGL

The application provides several operation modes, including raw data viewing, data processing, continuous registration, and model display, all accessible through a Qt-based user interface.

Sources: [apps/in_hand_scanner/src/in_hand_scanner.cpp:41-528](apps/in_hand_scanner/src/in_hand_scanner.cpp:41-528), [apps/in_hand_scanner/include/pcl/apps/in_hand_scanner/in_hand_scanner.h:41-318](apps/in_hand_scanner/include/pcl/apps/in_hand_scanner/in_hand_scanner.h:41-318), [apps/in_hand_scanner/src/integration.cpp:41-618](apps/in_hand_scanner/src/integration.cpp:41-618)

### Cloud Composer

Cloud Composer is a Qt-based application for manipulating and processing point clouds through a plugin architecture. It provides a graphical interface for applying various PCL algorithms to point clouds.

```mermaid
flowchart TD
    subgraph "Cloud Composer Architecture"
        ui["Main Window<br>cloud_composer.cpp"]
        project["Project Model<br>project_model.cpp"]
        tools["Tool Interface<br>abstract_tool.cpp"]
        plugin["Plugin System<br>tool_factory.h"]
        
        ui --> project
        ui --> tools
        tools --> plugin
        
        subgraph "Tool Plugins"
            fpfh["FPFH Estimation"]
            normal["Normal Estimation"]
            seg["Euclidean Clustering"]
            sor["Statistical Outlier Removal"]
            voxel["Voxel Grid Downsample"]
            san["Sanitize Cloud"]
            super["Supervoxels"]
        end
        
        plugin --> fpfh
        plugin --> normal
        plugin --> seg
        plugin --> sor
        plugin --> voxel
        plugin --> san
        plugin --> super
    end
```

Key features of Cloud Composer:

- **Cloud Manipulation**: Tools for modifying, filtering, and analyzing point clouds
- **Plugin Architecture**: Extensible framework allowing new algorithms to be added as plugins
- **Visualization**: Integrated visualization of point clouds and processing results
- **Project Management**: Save, load, and organize point cloud processing workflows

The application includes plugins for common PCL algorithms such as FPFH estimation, normal estimation, Euclidean clustering, statistical outlier removal, voxel grid downsampling, and supervoxels.

Sources: [apps/cloud_composer/CMakeLists.txt:1-192](apps/cloud_composer/CMakeLists.txt:1-192), [apps/cloud_composer/ComposerTool.cmake:1-27](apps/cloud_composer/ComposerTool.cmake:1-27)

### 3D Recognition Framework

The 3D Recognition Framework (`pcl_3d_rec_framework`) is a comprehensive library and set of tools for object recognition in 3D point clouds. It provides pipelines for both global and local recognition approaches.

```mermaid
flowchart TD
    subgraph "3D Recognition Framework Components"
        fw["Feature Wrappers"]
        src["Point Cloud Sources"]
        pipe["Recognition Pipelines"]
        util["Utilities"]
        
        fw --> |"provides features to"| pipe
        src --> |"provides data to"| pipe
        util --> |"supports"| pipe
        
        subgraph "Feature Wrappers"
            normal["Normal Estimator"]
            global["Global Features<br>(VFH, CVFH, ESF)"]
            local["Local Features<br>(FPFH, SHOT)"]
        end
        
        subgraph "Point Cloud Sources"
            mesh["Mesh Source"]
            views["Registered Views"]
        end
        
        subgraph "Recognition Pipelines"
            nn["Global NN Classifier"]
            crh["Global NN + CRH"]
            cvfh["Global NN + CVFH"]
            loc["Local Recognition"]
        end
    end
```

The framework includes:

- **Feature Wrappers**: Common interface for different feature extraction methods
- **Point Cloud Sources**: Interfaces for acquiring model and scene data
- **Recognition Pipelines**: Implementation of complete recognition workflows
- **Utilities**: Supporting tools for persistence, metrics, and visualization

Both global feature-based approaches (using descriptors like VFH, CVFH, ESF) and local feature-based approaches (using FPFH, SHOT) are supported, with appropriate pipelines for each.

Sources: [apps/3d_rec_framework/CMakeLists.txt:1-112](apps/3d_rec_framework/CMakeLists.txt:1-112)

### Point Cloud Editor

The Point Cloud Editor is a simple yet powerful application for interactively editing 3D point clouds. It provides basic operations like selection, deletion, transformation, and statistical analysis.

```mermaid
flowchart TD
    subgraph "Point Cloud Editor Components"
        main["Main Window<br>mainWindow.cpp"]
        widget["Cloud Editor Widget<br>cloudEditorWidget.cpp"]
        command["Command Queue<br>commandQueue.cpp"]
        tools["Editing Tools"]
        cloud["Point Cloud<br>cloud.cpp"]
        
        main --> widget
        widget --> command
        widget --> tools
        tools --> cloud
        command --> cloud
        
        subgraph "Tools"
            select1d["1D Selection<br>select1DTool.cpp"]
            select2d["2D Selection<br>select2DTool.cpp"]
            transform["Transformation<br>cloudTransformTool.cpp"]
            seltrans["Selection Transform<br>selectionTransformTool.cpp"]
        end
        
        subgraph "Commands"
            del["Delete<br>deleteCommand.cpp"]
            copy["Copy<br>copyCommand.cpp"]
            cut["Cut<br>cutCommand.cpp"]
            paste["Paste<br>pasteCommand.cpp"]
            trans["Transform<br>transformCommand.cpp"]
            denoise["Denoise<br>denoiseCommand.cpp"]
        end
        
        tools --> select1d
        tools --> select2d
        tools --> transform
        tools --> seltrans
        
        command --> del
        command --> copy
        command --> cut
        command --> paste
        command --> trans
        command --> denoise
    end
```

Key features of the Point Cloud Editor:

- **Selection Tools**: Methods for selecting points in 1D and 2D
- **Editing Operations**: Copy, cut, paste, delete, and transform selected points
- **Denoising**: Remove noise from point clouds
- **Statistics**: Calculate and display statistical information about point clouds
- **Undo/Redo**: Command pattern implementation for reversible operations

The application uses OpenGL for visualization and Qt for the user interface.

Sources: [apps/point_cloud_editor/CMakeLists.txt:1-93](apps/point_cloud_editor/CMakeLists.txt:1-93)

### PCL Modeler

PCL Modeler is a reconstruction platform that combines various PCL algorithms into a complete pipeline for creating 3D models from point cloud data.

```mermaid
flowchart TD
    subgraph "PCL Modeler Components"
        main["Main Window<br>main_window.cpp"]
        scene["Scene Tree<br>scene_tree.cpp"]
        render["Render Window<br>render_window.cpp"]
        thread["Thread Controller<br>thread_controller.cpp"]
        worker["Worker Classes"]
        
        main --> scene
        main --> render
        main --> thread
        thread --> worker
        
        subgraph "Workers"
            icp["ICP Registration<br>icp_registration_worker.cpp"]
            voxel["Voxel Grid Downsample<br>voxel_grid_downsample_worker.cpp"]
            sor["Statistical Outlier Removal<br>statistical_outlier_removal_worker.cpp"]
            normal["Normal Estimation<br>normal_estimation_worker.cpp"]
            poisson["Poisson Surface Reconstruction<br>poisson_worker.cpp"]
        end
        
        worker --> icp
        worker --> voxel
        worker --> sor
        worker --> normal
        worker --> poisson
    end
```

Key features of PCL Modeler:

- **Scene Management**: Organization and visualization of point clouds and meshes
- **Registration**: Align multiple point clouds using ICP
- **Filtering**: Downsample point clouds and remove outliers
- **Normal Estimation**: Calculate surface normals
- **Surface Reconstruction**: Create mesh surfaces from point clouds using Poisson reconstruction
- **Multi-threaded Processing**: Background processing of computationally intensive operations

The application provides a complete pipeline from raw point cloud data to finished 3D models.

Sources: [apps/modeler/CMakeLists.txt:1-127](apps/modeler/CMakeLists.txt:1-127)

## Command-Line Tools

In addition to the major GUI applications, PCL provides numerous command-line tools for specific point cloud processing tasks. These tools follow a consistent naming pattern of `pcl_<tool_name>` and can be divided into several categories:

### Data Processing Tools

| Tool | Description | Source File |
|------|-------------|-------------|
| `pcl_test_search_speed` | Benchmark various spatial search methods | `src/test_search.cpp` |
| `pcl_pyramid_surface_matching` | Match surfaces using a pyramid approach | `src/pyramid_surface_matching.cpp` |
| `pcl_statistical_multiscale_interest_region_extraction_example` | Extract regions of interest | `src/statistical_multiscale_interest_region_extraction_example.cpp` |
| `pcl_feature_matching` | Match features between point clouds | `src/feature_matching.cpp` |
| `pcl_nn_classification_example` | Simple nearest neighbor classification | `src/nn_classification_example.cpp` |

### OpenNI-Based Tools

These tools work with OpenNI-compatible depth sensors:

| Tool | Description | Source File |
|------|-------------|-------------|
| `pcl_openni_fast_mesh` | Real-time mesh creation from sensor data | `src/openni_fast_mesh.cpp` |
| `pcl_openni_voxel_grid` | Apply voxel grid filtering to sensor data | `src/openni_voxel_grid.cpp` |
| `pcl_openni_octree_compression` | Compress point cloud data using octree | `src/openni_octree_compression.cpp` |
| `pcl_openni_organized_compression` | Compress organized point clouds | `src/openni_organized_compression.cpp` |
| `pcl_openni_tracking` | Track objects in point cloud streams | `src/openni_tracking.cpp` |
| `pcl_openni_mobile_server` | Server for mobile applications | `src/openni_mobile_server.cpp` |

### Surface Reconstruction Tools

| Tool | Description | Source File |
|------|-------------|-------------|
| `pcl_openni_3d_convex_hull` | Create convex hulls from sensor data | `src/openni_3d_convex_hull.cpp` |
| `pcl_openni_3d_concave_hull` | Create concave hulls from sensor data | `src/openni_3d_concave_hull.cpp` |
| `pcl_openni_planar_convex_hull` | Create planar convex hulls | `src/openni_planar_convex_hull.cpp` |
| `pcl_surfel_smoothing_test` | Smooth surfels (surface elements) | `src/surfel_smoothing_test.cpp` |
| `pcl_openni_mls_smoothing` | Moving Least Squares smoothing | `src/openni_mls_smoothing.cpp` |

### Segmentation Tools

| Tool | Description | Source File |
|------|-------------|-------------|
| `pcl_openni_planar_segmentation` | Segment planar surfaces | `src/openni_planar_segmentation.cpp` |
| `pcl_openni_organized_multi_plane_segmentation` | Segment multiple planes | `src/openni_organized_multi_plane_segmentation.cpp` |
| `pcl_pcd_organized_multi_plane_segmentation` | Work with organized point clouds from files | `src/pcd_organized_multi_plane_segmentation.cpp` |
| `pcl_organized_segmentation_demo` | Interactive segmentation demo | `src/organized_segmentation_demo.cpp` |

Sources: [apps/CMakeLists.txt:45-248](apps/CMakeLists.txt:45-248)

## Application Architecture and Common Patterns

PCL applications typically follow similar architectural patterns, regardless of their specific functionality. Understanding these patterns can help when using or extending the applications.

### Common Components

```mermaid
flowchart TD
    subgraph "Common PCL Application Architecture"
        data["Data Acquisition<br>(File/Sensor)"] --> proc["Data Pre-Processing<br>(Filtering, Segmentation)"]
        proc --> algo["Core Algorithm<br>(Registration, Surface Reconstruction, etc.)"]
        algo --> vis["Visualization<br>(OpenGL, VTK)"]
        
        ui["User Interface<br>(Qt)"] --> data
        ui --> proc
        ui --> algo
        ui --> vis
        
        conf["Configuration<br>(Parameters)"] --> proc
        conf --> algo
        
        io["I/O<br>(Save/Load Data)"] --> data
        vis --> io
    end
```

Key architectural components found in most PCL applications:

1. **Data Acquisition**: Reading from files (PCD, PLY) or capturing from sensors (OpenNI)
2. **Data Pre-Processing**: Filtering, segmentation, downsampling
3. **Core Algorithm Application**: The main processing step (registration, reconstruction, etc.)
4. **Visualization**: Rendering the results using OpenGL or VTK
5. **User Interface**: Controls and feedback, typically Qt-based
6. **Threading Model**: Background processing for computationally intensive operations

### Processing Pipeline Pattern

Most PCL applications implement a processing pipeline with the following stages:

1. **Input Stage**: Acquiring data from files or sensors
2. **Filtering Stage**: Removing outliers, downsampling, smoothing
3. **Feature Extraction**: Computing normals, descriptors, or other features
4. **Core Processing**: The main algorithm (registration, segmentation, recognition)
5. **Output Stage**: Visualization, saving results, or further processing

This pipeline pattern is exemplified in the In-Hand Scanner, which processes depth sensor data through filtering, registration, and integration to create a 3D model.

Sources: [apps/in_hand_scanner/src/in_hand_scanner.cpp:107-432](apps/in_hand_scanner/src/in_hand_scanner.cpp:107-432)

### Plugin Architecture Pattern

Some applications, particularly Cloud Composer, use a plugin architecture to provide extensibility:

```mermaid
flowchart LR
    subgraph "Plugin Architecture Pattern"
        app["Application Core"]
        interface["Plugin Interface<br>abstract_tool.h"]
        factory["Plugin Factory<br>tool_factory.h"]
        loader["Plugin Loader"]
        
        app --> interface
        app --> factory
        app --> loader
        
        subgraph "Plugins"
            p1["Plugin 1"]
            p2["Plugin 2"]
            p3["Plugin 3"]
        end
        
        interface --> p1
        interface --> p2
        interface --> p3
        
        loader --> p1
        loader --> p2
        loader --> p3
    end
```

This pattern involves:

1. **Core Application**: The main application framework
2. **Plugin Interface**: Abstract base classes defining how plugins interact with the core
3. **Plugin Factory**: Mechanism for creating plugin instances
4. **Plugins**: Individual implementations of specific functionality

Cloud Composer uses this pattern to allow different point cloud processing algorithms to be integrated as plugins.

Sources: [apps/cloud_composer/ComposerTool.cmake:1-27](apps/cloud_composer/ComposerTool.cmake:1-27), [apps/cloud_composer/CMakeLists.txt:140-187](apps/cloud_composer/CMakeLists.txt:140-187)

## Building and Using PCL Applications

The PCL Applications module is disabled by default in the build configuration. To build the applications:

1. Set the CMake option `BUILD_apps` to `ON`
2. Ensure you have the required dependencies (Qt, VTK, OpenNI if needed)
3. Build PCL as usual

Each application may have additional dependencies that need to be satisfied, as described in their respective CMake files.

Example CMake command to build with applications:

```
cmake -DBUILD_apps=ON ..
```

After building, the applications will be available in the `bin` directory with names prefixed by `pcl_` (e.g., `pcl_in_hand_scanner`, `pcl_cloud_composer`).

Sources: [apps/CMakeLists.txt:6-11](apps/CMakeLists.txt:6-11)

## Creating New PCL Applications

When creating a new PCL application, you can follow the patterns established in the existing applications. Here are the general steps:

1. Create a directory in `apps/` for your application
2. Create a `CMakeLists.txt` file defining your application and its dependencies
3. Implement the main application logic, following the common architectural patterns
4. Register your application with the main `apps/CMakeLists.txt` file

The PCL applications provide excellent examples of how to structure real-world point cloud processing pipelines, from simple command-line tools to complex GUI applications.

Sources: [apps/CMakeLists.txt:262-268](apps/CMakeLists.txt:262-268)

## Conclusion

The PCL Applications module demonstrates how PCL's libraries can be combined to create complete point cloud processing solutions. These applications serve both as useful tools for end-users and as learning resources for developers. By studying the architecture and implementation of these applications, developers can gain insights into best practices for creating their own PCL-based applications.

---

