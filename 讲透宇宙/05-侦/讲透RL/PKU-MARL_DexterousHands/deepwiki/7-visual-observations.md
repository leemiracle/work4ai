<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-MARL/DexterousHands · page 7 Visual Observations · fetched 2026-12-07 -->

# Visual Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/image_folder/point_cloud/point_cloud.png](assets/image_folder/point_cloud/point_cloud.png)
- [assets/image_folder/point_cloud/point_cloud_image.png](assets/image_folder/point_cloud/point_cloud_image.png)
- [assets/image_folder/point_cloud/point_cloud_open3d.png](assets/image_folder/point_cloud/point_cloud_open3d.png)
- [docs/point-cloud.md](docs/point-cloud.md)

</details>



This page documents the visual observation system in the DexterousHands framework, which enables the use of point cloud data and RGB/RGBD images as input for reinforcement learning with dexterous manipulation tasks. While the default configuration uses state-based observations for performance reasons, this system provides an alternative approach for perception-based control.

For information about the standard state-based observation system, see the Task Environments page [4](#4).

## Overview

The DexterousHands framework supports visual observations through a camera system that can capture depth images and convert them to point clouds. This capability allows for more realistic perception-based control scenarios, though at a significant performance cost compared to state-based observations.

```mermaid
flowchart TD
    subgraph "Visual Observation Pipeline"
        Camera["Camera Sensor"]
        DepthImg["Depth Image"]
        PointCloud["Point Cloud"]
        Downsampling["Point Cloud Downsampling"]
        FeatureExtraction["Feature Extraction (PointNet)"]
        ObsBuffer["Observation Buffer"]
        
        Camera --> DepthImg
        DepthImg --> PointCloud
        PointCloud --> Downsampling
        Downsampling --> FeatureExtraction
        FeatureExtraction --> ObsBuffer
    end
    
    subgraph "Training Loop"
        ObsBuffer --> PolicyNetwork["Policy Network"]
        PolicyNetwork --> Actions["Action Selection"]
        Actions --> Environment["Environment Step"]
        Environment --> ObsBuffer
    end
```

Sources: [docs/point-cloud.md:7-11](). [docs/point-cloud.md:54-59]().

## Camera System

The camera system is built on top of Isaac Gym's camera capabilities. Each environment can have one or more cameras attached to it, which can capture RGB and depth images.

### Camera Configuration

The camera properties are configured at initialization time, including resolution, position, and orientation.

```python
self.camera_props = gymapi.CameraProperties()
self.camera_props.width = 256
self.camera_props.height = 256
self.camera_props.enable_tensors = True
```

Sources: [docs/point-cloud.md:12-16]().

### Camera Creation and Placement

Cameras are created for each environment and positioned to capture the relevant scene:

```python
camera_handle = self.gym.create_camera_sensor(env_ptr, self.camera_props)
self.gym.set_camera_location(camera_handle, env_ptr, 
                            gymapi.Vec3(0.25, -0.5, 0.75), 
                            gymapi.Vec3(-0.24, -0.5, 0))
```

Sources: [docs/point-cloud.md:34-36]().

### Camera Matrices

To convert depth images to 3D point clouds, the system needs access to the camera's view and projection matrices:

```python
cam_vinv = torch.inverse((torch.tensor(
    self.gym.get_camera_view_matrix(self.sim, env_ptr, camera_handle)))).to(self.device)
cam_proj = torch.tensor(
    self.gym.get_camera_proj_matrix(self.sim, env_ptr, camera_handle), 
    device=self.device)
```

Sources: [docs/point-cloud.md:47-52]().

## Point Cloud Generation

The system converts depth images to point clouds using GPU-accelerated operations for efficiency.

```mermaid
flowchart LR
    subgraph "Depth to Point Cloud Conversion"
        DepthBuffer["Depth Buffer"]
        Intrinsics["Camera Intrinsics"]
        Extrinsics["Camera Extrinsics"]
        PixelCoords["Pixel Coordinates"]
        
        DepthBuffer --> Unprojection["Unprojection"]
        Intrinsics --> Unprojection
        PixelCoords --> Unprojection
        
        Unprojection --> CameraSpace["Camera Space Points"]
        CameraSpace --> Transform["Transform"]
        Extrinsics --> Transform
        
        Transform --> WorldSpace["World Space Points"]
        WorldSpace --> Filtering["Depth Filtering"]
        
        Filtering --> FinalPoints["Final Point Cloud"]
    end
```

Sources: [docs/point-cloud.md:54-87]().

### Depth Image to Point Cloud Conversion

The conversion from depth images to point clouds is performed using a JIT-compiled function for efficiency:

```python
@torch.jit.script
def depth_image_to_point_cloud_GPU(camera_tensor, camera_view_matrix_inv, 
                                  camera_proj_matrix, u, v, width:float, 
                                  height:float, depth_bar:float, device:torch.device):
    depth_buffer = camera_tensor.to(device)
    vinv = camera_view_matrix_inv
    proj = camera_proj_matrix
    fu = 2/proj[0, 0]
    fv = 2/proj[1, 1]

    centerU = width/2
    centerV = height/2

    Z = depth_buffer
    X = -(u-centerU)/width * Z * fu
    Y = (v-centerV)/height * Z * fv

    Z = Z.view(-1)
    valid = Z > -depth_bar
    X = X.view(-1)
    Y = Y.view(-1)

    position = torch.vstack((X, Y, Z, torch.ones(len(X), device=device)))[:, valid]
    position = position.permute(1, 0)
    position = position@vinv

    points = position[:, 0:3]

    return points
```

This function:
1. Takes the depth buffer and camera matrices as input
2. Computes the 3D position of each pixel using the camera's intrinsic parameters
3. Transforms the points from camera space to world space
4. Filters out invalid points (e.g., those with negative depth values)

Sources: [docs/point-cloud.md:60-86]().

### Point Cloud Downsampling

To reduce computational complexity, the point cloud is downsampled to a fixed number of points:

```python
selected_points = self.sample_points(points, 
                                    sample_num=self.pointCloudDownsampleNum, 
                                    sample_mathed='random')
```

Sources: [docs/point-cloud.md:58-59]().

## Integration with Observation Space

The downsampled point cloud is integrated into the observation space of the environment, allowing policies to make decisions based on visual information.

```mermaid
flowchart TD
    subgraph "Observation Space"
        PointCloudObs["Point Cloud Observation"]
        StateObs["State Observation (Optional)"]
        
        PointCloudObs --> CombinedObs["Combined Observation"]
        StateObs --> CombinedObs
    end
    
    subgraph "Policy Network"
        CombinedObs --> PointNetEncoder["PointNet Encoder"]
        PointNetEncoder --> FeatureVector["Feature Vector"]
        StateObs --> StateEncoder["State Encoder (Optional)"]
        StateEncoder --> StateFeatures["State Features (Optional)"]
        
        FeatureVector --> MergedFeatures["Merged Features"]
        StateFeatures --> MergedFeatures
        
        MergedFeatures --> PolicyLayers["Policy Layers"]
        PolicyLayers --> ActionDistribution["Action Distribution"]
    end
```

Sources: [docs/point-cloud.md:54-59](). [docs/point-cloud.md:97-103]().

## Performance Considerations

Using visual observations comes with significant performance trade-offs compared to state-based observations.

### Performance Comparison

| Observation Type | FPS (RTX 3090) | Max Environments |
|------------------|----------------|------------------|
| Point Cloud      | ~200           | 256              |
| Full State       | 30,000+        | 16,000+          |

The dramatic difference in performance is primarily due to Isaac Gym's limited parallelism for camera operations, which must process environments serially rather than in parallel.

Sources: [docs/point-cloud.md:97-103]().

### Visualization Tools

The framework includes tools for visualizing both the raw camera images and the processed point clouds:

```python
self.camera_rgba_debug_fig = plt.figure("CAMERA_RGBD_DEBUG")
camera_rgba_image = self.camera_visulization(is_depth_image=False)
plt.imshow(camera_rgba_image)
plt.pause(1e-9)
```

This allows for debugging and verification of the visual observation pipeline.

Sources: [docs/point-cloud.md:26-31]().

## Example Implementation

A complete example of using point cloud observations is provided in the `shadow_hand_point_cloud.py` task file. This implementation demonstrates:

1. Setting up cameras for each environment
2. Capturing depth images
3. Converting depth images to point clouds
4. Downsampling point clouds
5. Using point clouds as input to a policy network

Sources: [docs/point-cloud.md:7-11]().

## Conclusion

While the DexterousHands framework primarily uses state-based observations for performance reasons, the visual observation system provides an important alternative for perception-based control. This system enables research into more realistic scenarios where full state information may not be available, at the cost of reduced training throughput.

The performance limitations are primarily due to Isaac Gym's camera implementation rather than the point cloud processing itself, which is optimized using GPU acceleration and JIT compilation.

Sources: [docs/point-cloud.md:97-103]().

---

