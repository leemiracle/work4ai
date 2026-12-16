<!-- source: DeepWiki mcp.deepwiki.com · repo lgsvl/simulator · page 4 Sensor System · fetched 2026-11-19 -->

# Sensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Api/Commands/GetAPIVersion.cs](Assets/Scripts/Api/Commands/GetAPIVersion.cs)
- [Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta](Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta)
- [Assets/Scripts/Controllers/SensorsController.cs](Assets/Scripts/Controllers/SensorsController.cs)
- [Assets/Scripts/Editor/Build.cs](Assets/Scripts/Editor/Build.cs)
- [Assets/Scripts/Sensors/CameraSensorBase.cs](Assets/Scripts/Sensors/CameraSensorBase.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta)
- [Assets/Scripts/Sensors/SensorBase.cs](Assets/Scripts/Sensors/SensorBase.cs)
- [Assets/Scripts/Sensors/SensorRenderTarget.cs](Assets/Scripts/Sensors/SensorRenderTarget.cs)
- [Assets/Scripts/Utilities/BundleConfig.cs](Assets/Scripts/Utilities/BundleConfig.cs)
- [Assets/Scripts/Utilities/CustomAttributes.cs](Assets/Scripts/Utilities/CustomAttributes.cs)
- [Assets/Scripts/Utilities/LensDistortion.cs](Assets/Scripts/Utilities/LensDistortion.cs)
- [Assets/Scripts/Utilities/LensDistortion.cs.meta](Assets/Scripts/Utilities/LensDistortion.cs.meta)
- [Assets/Scripts/Utilities/Manifest.cs](Assets/Scripts/Utilities/Manifest.cs)
- [Assets/Scripts/Utilities/SensorTypes.cs](Assets/Scripts/Utilities/SensorTypes.cs)
- [Assets/Shaders/LensDistortion.compute](Assets/Shaders/LensDistortion.compute)
- [Assets/Shaders/LensDistortion.compute.meta](Assets/Shaders/LensDistortion.compute.meta)

</details>



The Sensor System is a core component of the SVL Simulator responsible for creating, configuring, and managing virtual sensors attached to simulated agents. It provides a framework to simulate various sensor types including cameras, LiDAR, GPS, IMU, and more, along with mechanisms to distribute sensor processing across networked instances and communicate sensor data to external systems via bridges. For information about specific sensor implementations, see [Camera Sensors](#4.1), [Point Cloud System](#4.2), and [Ground Truth Sensors](#4.3).

## System Architecture

The Sensor System follows a modular, hierarchical design that allows for flexible extension and configuration.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Sensor Management"
        SController["SensorsController"]
        SBase["SensorBase (Abstract)"]
        SManager["SimulatorManager.Sensors"]
    end
    
    subgraph "Sensor Types"
        CameraBase["CameraSensorBase"]
        Lidar["LidarSensor"]
        GPS["GPSSensor"]
        IMU["ImuSensor"]
        GroundTruth["GroundTruth Sensors"]
        Other["Other Sensors"]
    end
    
    subgraph "Configuration"
        SensorData["SensorData Configuration"]
        SensorParams["SensorParameter System"]
        SensorTypes["SensorType Attributes"]
    end
    
    subgraph "Integration Points"
        Bridge["Bridge System"]
        LoadBalancer["Load Balancer"]
        Visualizer["Sensor Visualizer"]
    end
    
    SController --> SBase
    SBase --> CameraBase
    SBase --> Lidar
    SBase --> GPS
    SBase --> IMU
    SBase --> GroundTruth
    SBase --> Other
    
    SController --> SensorData
    SensorData --> SensorParams
    SBase --> SensorTypes
    
    SController --> Bridge
    SController --> LoadBalancer
    SBase --> Visualizer
    SController --> SManager
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:32-609](Assets/Scripts/Controllers/SensorsController.cs:32-609), [Assets/Scripts/Sensors/SensorBase.cs:18-77](Assets/Scripts/Sensors/SensorBase.cs:18-77)

### Sensor Class Hierarchy

```mermaid
graph TD
    SensorBase["SensorBase (Abstract)"] --> CameraSensorBase
    CameraSensorBase --> ColorCamera["ColorCameraSensor"]
    CameraSensorBase --> DepthCamera["DepthCameraSensor"]
    CameraSensorBase --> SemanticCamera["SemanticCameraSensor"]
    CameraSensorBase --> SegmentCamera["SegmentationCameraSensor"]
    
    SensorBase --> LidarSensor
    SensorBase --> GroundTruth2D["GroundTruth2DSensor"]
    SensorBase --> GroundTruth3D["GroundTruth3DSensor"]
    SensorBase --> GPSSensor
    SensorBase --> IMUSensor
    SensorBase --> RadarSensor
```

Sources: [Assets/Scripts/Sensors/SensorBase.cs:18-77](Assets/Scripts/Sensors/SensorBase.cs:18-77), [Assets/Scripts/Sensors/CameraSensorBase.cs:29-566](Assets/Scripts/Sensors/CameraSensorBase.cs:29-566)

## Sensor Configuration System

The Sensor System provides a flexible configuration mechanism through a combination of sensor parameters, attributes, and runtime instantiation.

### Sensor Parameters

Sensors expose configurable parameters using the `SensorParameter` attribute, which enables automatic handling of parameters from JSON configuration:

```mermaid
graph TD
    JSON["JSON Sensor Configuration"] --> SController["SensorsController"]
    SController --> ParamParsing["Parameter Parsing"]
    SController --> Instantiation["Sensor Instantiation"]
    ParamParsing --> SetFields["Set Sensor Fields"]
    SetFields --> ProcessEnum["Process Enum Parameters"]
    SetFields --> ProcessColor["Process Color Parameters"]
    SetFields --> ProcessList["Process List Parameters"]
    SetFields --> ProcessCustom["Process Custom Type Parameters"]
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:270-468](Assets/Scripts/Controllers/SensorsController.cs:270-468), [Assets/Scripts/Utilities/CustomAttributes.cs:28-127](Assets/Scripts/Utilities/CustomAttributes.cs:28-127)

### Sensor Type System

Each sensor is identified by a `SensorType` attribute that specifies its name and required bridge types:

```mermaid
graph TD
    SensorType["SensorType Attribute"] --> SensorName["Sensor Name"]
    SensorType --> RequiredTypes["Required Bridge Types"]
    
    SensorUtils["SensorTypes Utility"] --> GetConfig["GetConfig()"]
    GetConfig --> ListParameters["List Parameters"]
    GetConfig --> ExtractTypes["Extract Types"]
    GetConfig --> BuildConfig["Build SensorConfig"]
```

Sources: [Assets/Scripts/Utilities/CustomAttributes.cs:16-26](Assets/Scripts/Utilities/CustomAttributes.cs:16-26), [Assets/Scripts/Utilities/SensorTypes.cs:38-187](Assets/Scripts/Utilities/SensorTypes.cs:38-187)

The sensor type system serves multiple purposes:
- Identifies sensor type for configuration UI
- Determines bridge data type compatibility
- Specifies sensor parameter metadata

The SensorConfig structure contains:

| Field | Purpose |
|-------|---------|
| Name | Friendly name of the sensor |
| AssetGuid | Unique identifier for the sensor asset |
| Types | Required bridge data types |
| Parameters | List of configurable parameters |

## Sensor Lifecycle Management

The SensorsController manages the complete lifecycle of sensors attached to an agent.

### Sensor Instantiation Process

```mermaid
sequenceDiagram
    participant Agent as "Agent/Vehicle"
    participant SController as "SensorsController"
    participant SensorPrefab as "Sensor Prefab"
    participant Bridge as "Bridge"
    
    Agent->>SController: SetupSensors(sensorConfigs)
    SController->>SController: InstantiateSensors()
    
    loop For each sensor
        SController->>SensorPrefab: Instantiate()
        SController->>SensorPrefab: ApplyParameters()
        SController->>SensorPrefab: OnBridgeSetup()
        SensorPrefab->>Bridge: RegisterPublishers()
        SController->>SController: sensorsInstances.Add()
    end
    
    SController->>SController: SensorsChanged.Invoke()
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:166-268](Assets/Scripts/Controllers/SensorsController.cs:166-268)

### Sensor Distribution

For performance optimization, the system can distribute sensor processing across networked instances:

```mermaid
graph TD
    SController["SensorsController"] --> DistributeSensors["DistributeSensors()"]
    DistributeSensors --> LoadBalancer["Load Balancer"]
    
    subgraph "Distribution Types"
        MainOnly["SensorDistributionType.MainOnly"]
        MainOrClient["SensorDistributionType.MainOrClient"]
        ClientOnly["SensorDistributionType.ClientOnly"]
    end
    
    MainOnly --> Master["Master Node"]
    MainOrClient --> DynamicAssign["Dynamic Assignment"]
    DynamicAssign --> Master
    DynamicAssign --> Clients["Client Nodes"]
    ClientOnly --> Clients
    
    LoadBalancer --> SendSensorData["Send Sensor Data to Clients"]
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:484-563](Assets/Scripts/Controllers/SensorsController.cs:484-563), [Assets/Scripts/Sensors/SensorBase.cs:20-25](Assets/Scripts/Sensors/SensorBase.cs:20-25)

## Camera Sensor Rendering Pipeline

Camera sensors have a sophisticated rendering pipeline to generate realistic camera effects including lens distortion.

### Camera Rendering Process

```mermaid
graph TD
    CameraBase["CameraSensorBase"] --> CheckCapture["Check Capture Time"]
    CheckCapture --> RenderCamera["RenderCamera()"]
    RenderCamera --> CheckTexture["Check Texture Resources"]
    CheckTexture --> RenderToTarget["Render to Target"]
    RenderToTarget --> ApplyDistortion["Apply Lens Distortion (if enabled)"]
    RenderToTarget --> FinalRenderTarget["Final Render Target"]
    FinalRenderTarget --> ReadbackGPU["GPU Readback"]
    ReadbackGPU --> EncodeJPEG["Encode to JPEG"]
    EncodeJPEG --> PublishData["Publish to Bridge"]
```

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:163-424](Assets/Scripts/Sensors/CameraSensorBase.cs:163-424)

### Lens Distortion Processing

The system supports camera lens distortion effects, which are essential for realistic camera simulation:

```mermaid
graph TD
    CameraBase["CameraSensorBase"] --> CheckDistortion["Check Distortion Parameters"]
    CheckDistortion --> InitDistortion["Initialize Distortion"]
    InitDistortion --> DistortionModel["Distortion Models"]
    
    DistortionModel --> PlumbBob["Plumb Bob Model"]
    DistortionModel --> Fisheye["Fisheye (Unified Projection)"]
    
    PlumbBob --> ComputeShader["LensDistortion.compute"]
    Fisheye --> ComputeShader
    ComputeShader --> DistortedTexture["Distorted Texture"]
```

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:218-244](Assets/Scripts/Sensors/CameraSensorBase.cs:218-244), [Assets/Scripts/Utilities/LensDistortion.cs:16-120](Assets/Scripts/Utilities/LensDistortion.cs:16-120), [Assets/Shaders/LensDistortion.compute:1-91](Assets/Shaders/LensDistortion.compute:1-91)

## Render Target System

The system uses a custom `SensorRenderTarget` class to manage render textures for camera-based sensors.

```mermaid
graph TD
    SensorRenderTarget["SensorRenderTarget"] --> Create2D["Create2D()"]
    SensorRenderTarget --> CreateCube["CreateCube()"]
    
    Create2D --> Texture2D["2D Render Texture"]
    CreateCube --> TextureCube["Cubemap Render Texture"]
    
    SensorRenderTarget --> ColorTexture["Color Texture"]
    SensorRenderTarget --> DepthTexture["Depth Texture"]
    SensorRenderTarget --> UiTexture["UI Texture"]
    
    SensorRenderTarget --> BlitTo2D["BlitTo2D()"]
    BlitTo2D --> DisplayUI["Visualization UI"]
    BlitTo2D --> GPUReadback["GPU Readback"]
```

Sources: [Assets/Scripts/Sensors/SensorRenderTarget.cs:20-309](Assets/Scripts/Sensors/SensorRenderTarget.cs:20-309)

## Bridge Integration

Sensors publish data to external autonomous driving stacks through a bridge system, which handles data format conversion and communication protocols.

```mermaid
sequenceDiagram
    participant Sensor as "SensorBase"
    participant Bridge as "BridgeInstance"
    participant Publisher as "Data Publisher"
    participant External as "External System"
    
    Sensor->>Bridge: OnBridgeSetup(bridge)
    Bridge->>Publisher: AddPublisher<T>(topic)
    Publisher-->>Sensor: Publisher<T> instance
    
    loop During Simulation
        Sensor->>Sensor: Capture Data
        Sensor->>Sensor: Process Data
        Sensor->>Publisher: Publish(data)
        Publisher->>External: Send via Protocol (ROS, etc.)
    end
```

Sources: [Assets/Scripts/Sensors/SensorBase.cs:71](Assets/Scripts/Sensors/SensorBase.cs:71), [Assets/Scripts/Sensors/CameraSensorBase.cs:181-189](Assets/Scripts/Sensors/CameraSensorBase.cs:181-189)

## Asset Bundle System Integration

The Sensor System integrates with the asset bundle system, allowing sensors to be loaded as plugins.

```mermaid
graph TD
    BundleConfig["BundleConfig"] --> BundleTypes["BundleTypes.Sensor"]
    BundleTypes --> BundleVersion["com.svlsimulator.6"]
    
    SController["SensorsController"] --> LoadSensor["Load Sensor Plugin"]
    LoadSensor --> CheckAssetGuid["Check Asset GUID"]
    CheckAssetGuid --> LoadFromVFS["Load from VFS"]
    LoadFromVFS --> InstantiateSensor["Instantiate Sensor"]
```

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:16-38](Assets/Scripts/Utilities/BundleConfig.cs:16-38), [Assets/Scripts/Controllers/SensorsController.cs:208-229](Assets/Scripts/Controllers/SensorsController.cs:208-229)

## Manifest Generation

When building sensor bundles, the system generates a manifest containing sensor configuration information:

```mermaid
graph TD
    BuildProcess["Build Process"] --> PreparePrefab["Prepare Prefab Manifest"]
    PreparePrefab --> ExtractSensorParams["Extract Sensor Parameters"]
    ExtractSensorParams --> GetSensorParams["SensorTypes.GetConfig()"]
    GetSensorParams --> BuildManifest["Build Manifest"]
    BuildManifest --> AssetBundle["Create Asset Bundle"]
```

Sources: [Assets/Scripts/Editor/Build.cs:699-723](Assets/Scripts/Editor/Build.cs:699-723), [Assets/Scripts/Utilities/Manifest.cs:11-37](Assets/Scripts/Utilities/Manifest.cs:11-37)

## API Version Management

The Sensor System maintains versioning information to ensure compatibility:

```mermaid
graph TD
    BundleConfig["BundleConfig"] --> Versions["Versions Dictionary"]
    Versions --> SensorVersion["Sensor: com.svlsimulator.6"]
    ApiCommand["GetAPIVersion Command"] --> ReturnVersion["Return API Version"]
```

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:28-38](Assets/Scripts/Utilities/BundleConfig.cs:28-38), [Assets/Scripts/Api/Commands/GetAPIVersion.cs:14-23](Assets/Scripts/Api/Commands/GetAPIVersion.cs:14-23)

## Performance Considerations

The Sensor System includes several features to optimize performance:

1. **Sensor Distribution** - Distributes sensor processing across networked instances
2. **Performance Load Tracking** - Each sensor defines its performance impact
3. **Load Balancing** - Assigns sensors to nodes based on capacity
4. **GPU Readback Pool** - Efficient handling of GPU-to-CPU data transfers
5. **FPS Monitoring** - Tracks sensor frame rates and detects performance issues

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:144-159](Assets/Scripts/Sensors/CameraSensorBase.cs:144-159), [Assets/Scripts/Sensors/SensorBase.cs:39](Assets/Scripts/Sensors/SensorBase.cs:39)

## Summary

The Sensor System provides a comprehensive framework for simulating various sensor types in the SVL Simulator. Its modular architecture, configuration flexibility, and performance optimization features make it suitable for simulating complex sensor arrays for autonomous vehicle testing and development.

---

