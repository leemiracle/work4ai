<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 5 3D Sensing & Sensor Fusion · fetched 2026-11-22 -->

# 3D Sensing & Sensor Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepstream_dockers/README.md](deepstream_dockers/README.md)
- [docs/text/DS_3D_MultiModal_Lidar_Camera_BEVFusion.mdx](docs/text/DS_3D_MultiModal_Lidar_Camera_BEVFusion.mdx)
- [docs/text/DS_3D_MultiModal_Lidar_Sensor_Fusion.mdx](docs/text/DS_3D_MultiModal_Lidar_Sensor_Fusion.mdx)
- [docs/text/DS_Accuracy.mdx](docs/text/DS_Accuracy.mdx)
- [docs/text/DS_FAQ.mdx](docs/text/DS_FAQ.mdx)
- [docs/text/DS_Installation.mdx](docs/text/DS_Installation.mdx)
- [docs/text/DS_MV3DT.mdx](docs/text/DS_MV3DT.mdx)
- [docs/text/DS_Monorepo_FAQ.mdx](docs/text/DS_Monorepo_FAQ.mdx)
- [docs/text/DS_Overview.mdx](docs/text/DS_Overview.mdx)
- [docs/text/DS_docker_containers.mdx](docs/text/DS_docker_containers.mdx)
- [docs/text/DS_service_maker_cpp.mdx](docs/text/DS_service_maker_cpp.mdx)
- [src/apps/reference_apps/deepstream-masktracker/README.md](src/apps/reference_apps/deepstream-masktracker/README.md)
- [src/apps/reference_apps/deepstream-tracker-3d/README.md](src/apps/reference_apps/deepstream-tracker-3d/README.md)
- [src/apps/sample_apps/TritonBackendEnsemble/README](src/apps/sample_apps/TritonBackendEnsemble/README)
- [src/apps/sample_apps/TritonOnnxYolo/README](src/apps/sample_apps/TritonOnnxYolo/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion)
- [src/apps/sample_apps/deepstream-lidar-inference-app/README](src/apps/sample_apps/deepstream-lidar-inference-app/README)

</details>



The 3D Sensing & Sensor Fusion subsystem in NVIDIA DeepStream provides advanced capabilities for processing non-video sensor data—such as LiDAR point clouds and depth cameras—and fusing them with multi-camera video streams [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30](). Built on top of the **DS3D framework**, DeepStream enables high-performance 3D spatial perception use cases including Bird's Eye View fusion (BEVFusion), Vehicle-to-Everything (V2X) fusion, single-view 3D tracking, and multi-view 3D tracking [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:32-52]().

As a parent page, this section summarizes the architectural components and links to detailed child pages for implementation specifics.

---

## DS3D Framework Architecture

The DS3D framework offers a flexible, framework-agnostic pipeline architecture designed to handle non-video datatypes alongside standard GStreamer video pipelines [src/utils/ds3d/common/README:16-20](). Data is abstracted using the `ds3d::datamap` structure, allowing distinct sensor streams (such as 2D camera frames and 3D LiDAR points) to be ingested, synchronized, filtered, and rendered [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30]().

**DS3D Logic to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LiDAR Point Cloud Source"]
        B["Camera Video Buffer"]
        C["Sensor Alignment & Calibration"]
    end

    subgraph "Code Entity Space"
        A --> E["ds3d::dataloader"]
        B --> F["ds3d::databridge"]
        E & F --> G["ds3d::datamixer"]
        G --> H["ds3d::datafilter"]
        H --> I["libnvds_3d_alignment_datafilter.so"]
    end
```
Sources: [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30](), [docs/text/DS_Monorepo_FAQ.mdx:70-80]()

For complete reference on individual dataloaders, databridges, filters, mixers, and renderers, see **[DS3D Component Library](#5.3)**.

---

## LiDAR Sensor Fusion (BEVFusion & V2XFusion)

DeepStream provides reference applications demonstrating end-to-end multi-modal sensor fusion pipelines that combine 3D LiDAR point clouds with 2D camera imagery to generate accurate 3D bounding boxes [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30](). 

* **CUDA-BEVFusion**: Fuses data from six cameras and one LiDAR using a chunked TensorRT-optimized model architecture and a Python-based Triton multi-modal inference module (`triton-lmm`) [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:34-40]().
* **V2XFusion**: Implements Vehicle-to-Everything perception pipelines integrating camera and LiDAR data streams with support for batched inference up to batch size 4 [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:48-49]().

**Sensor Fusion Pipeline Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        CAM["Multi-Camera Stream"]
        LIDAR["LiDAR Point Cloud"]
        INFER["Triton Inference"]
        RENDER["GLES Ensemble Render"]
    end

    subgraph "Code Entity Space"
        CAM --> BRIDGE["ds3d::databridge"]
        LIDAR --> LOADER["ds3d::dataloader"]
        BRIDGE & LOADER --> MIXER["ds3d::datamixer"]
        MIXER --> FILTER["libnvds_tritoninferfilter.so"]
        FILTER --> RENDER_SINK["libnvds_3d_gles_ensemble_render.so"]
    end
```
Sources: [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:34-40](), [docs/text/DS_Monorepo_FAQ.mdx:75-90]()

For details on model preparation scripts, calibration, datamap architecture, and execution instructions, see **[LiDAR Sensor Fusion (BEVFusion & V2XFusion)](#5.1)**.

---

## Multi-View 3D Tracking (MV3DT)

The Multi-View 3D Tracking (`deepstream-tracker-3d-multi-view`) system coordinates tracking across multiple overlapping and non-overlapping camera feeds. By projecting 2D camera detections into a unified 3D physical world coordinate space using camera projection matrices, the system maintains consistent target identities and outputs spatial intelligence data via Kafka [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:32-52]().

For details on inter-camera communication via MQTT, Bird's Eye View (BEV) visualization, and the auto-configurator tool, see **[Multi-View 3D Tracking (MV3DT)](#5.2)**.

Sources: [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:32-52]()

---

