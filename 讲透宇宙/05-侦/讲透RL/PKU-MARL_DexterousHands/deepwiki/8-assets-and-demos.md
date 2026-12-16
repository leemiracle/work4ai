<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-MARL/DexterousHands · page 8 Assets and Demos · fetched 2026-12-07 -->

# Assets and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/image_folder/0v2.gif](assets/image_folder/0v2.gif)
- [assets/image_folder/1v2.gif](assets/image_folder/1v2.gif)
- [assets/image_folder/2v2.gif](assets/image_folder/2v2.gif)
- [assets/image_folder/3v2.gif](assets/image_folder/3v2.gif)
- [assets/image_folder/door_open_inwardv2.gif](assets/image_folder/door_open_inwardv2.gif)
- [assets/image_folder/g&p.gif](assets/image_folder/g&p.gif)
- [assets/image_folder/hand_catch_underarmv2.gif](assets/image_folder/hand_catch_underarmv2.gif)
- [assets/image_folder/open_outwardv2.gif](assets/image_folder/open_outwardv2.gif)
- [assets/image_folder/pen.gif](assets/image_folder/pen.gif)
- [assets/image_folder/push_block.gif](assets/image_folder/push_block.gif)
- [assets/image_folder/quick_demo2.gif](assets/image_folder/quick_demo2.gif)
- [assets/image_folder/scissors.gif](assets/image_folder/scissors.gif)
- [assets/image_folder/swing_cup.gif](assets/image_folder/swing_cup.gif)
- [assets/image_folder/switch.gif](assets/image_folder/switch.gif)
- [assets/image_folder/two_catchv2.gif](assets/image_folder/two_catchv2.gif)

</details>



This page documents the visual demonstration materials and assets included with the Bi-DexHands framework. These assets serve to showcase the capabilities of various manipulation tasks and provide visual references for the implemented environments.

For information about the task environments themselves, see [Task Environments](#4). For training configuration and usage, see [Training System](#3).

## Asset Structure

The framework includes a collection of demonstration videos stored as GIF files in the `assets/image_folder/` directory. These visual assets correspond to the various manipulation tasks implemented in the framework and serve as reference materials for understanding task objectives and expected behaviors.

```mermaid
graph TB
    subgraph "Asset Organization"
        AssetDir["assets/image_folder/"]
        
        subgraph "Task Demonstrations"
            CatchDemos["Catching Tasks<br/>hand_catch_underarmv2.gif<br/>two_catchv2.gif"]
            DoorDemos["Door Manipulation<br/>door_open_inwardv2.gif<br/>open_outwardv2.gif"]
            ObjectDemos["Object Manipulation<br/>scissors.gif<br/>switch.gif<br/>push_block.gif<br/>g&p.gif"]
            NumberedDemos["Numbered Sequences<br/>0v2.gif, 1v2.gif<br/>2v2.gif, 3v2.gif"]
        end
        
        subgraph "Task Environments"
            ShadowHandCatch["ShadowHandCatchUnderarm<br/>ShadowHandTwoCatchUnderarm"]
            ShadowHandDoor["ShadowHandDoorOpenInward<br/>ShadowHandDoorOpenOutward"]
            ShadowHandObject["ShadowHandOpenScissors<br/>ShadowHandPushBlock<br/>ShadowHandGraspAndPlace"]
        end
    end
    
    AssetDir --> CatchDemos
    AssetDir --> DoorDemos
    AssetDir --> ObjectDemos
    AssetDir --> NumberedDemos
    
    CatchDemos -.-> ShadowHandCatch
    DoorDemos -.-> ShadowHandDoor
    ObjectDemos -.-> ShadowHandObject
    
    style AssetDir fill:#e1f5fe
    style CatchDemos fill:#e8f5e8
    style DoorDemos fill:#fff3e0
    style ObjectDemos fill:#f3e5f5
```

Sources: [assets/image_folder/hand_catch_underarmv2.gif:1-1](), [assets/image_folder/two_catchv2.gif:1-1](), [assets/image_folder/door_open_inwardv2.gif:1-1](), [assets/image_folder/open_outwardv2.gif:1-1]()

## Task Demonstration Catalog

The demonstration assets are organized by task category and show successful execution of various manipulation behaviors:

### Spatial Coordination Tasks

| Asset File | Task Environment | Description |
|------------|------------------|-------------|
| `hand_catch_underarmv2.gif` | `ShadowHandCatchUnderarm` | Single-hand catching with underarm configuration |
| `two_catchv2.gif` | `ShadowHandTwoCatchUnderarm` | Dual-hand coordination for catching objects |

### Environmental Interaction Tasks

| Asset File | Task Environment | Description |
|------------|------------------|-------------|
| `door_open_inwardv2.gif` | `ShadowHandDoorOpenInward` | Door opening with inward swing motion |
| `open_outwardv2.gif` | `ShadowHandDoorOpenOutward` | Door opening with outward swing motion |

### Object Manipulation Tasks

| Asset File | Task Environment | Description |
|------------|------------------|-------------|
| `scissors.gif` | `ShadowHandOpenScissors` | Cooperative scissors opening task |
| `switch.gif` | Switch manipulation | Toggle/switch operation task |
| `push_block.gif` | `ShadowHandPushBlock` | Block pushing manipulation |
| `g&p.gif` | `ShadowHandGraspAndPlace` | Grasp and place operations |

### Sequential Demonstrations

The numbered sequence files (`0v2.gif`, `1v2.gif`, `2v2.gif`, `3v2.gif`) appear to represent progressive demonstrations or different variants of manipulation tasks.

Sources: [assets/image_folder/scissors.gif:1-1](), [assets/image_folder/switch.gif:1-1](), [assets/image_folder/push_block.gif:1-1](), [assets/image_folder/g&p.gif:1-1]()

## Asset-Environment Mapping

The demonstration assets directly correspond to implemented task environments in the framework:

```mermaid
graph LR
    subgraph "Visual Assets"
        HandCatchGif["hand_catch_underarmv2.gif"]
        TwoCatchGif["two_catchv2.gif"]
        DoorInwardGif["door_open_inwardv2.gif"]
        DoorOutwardGif["open_outwardv2.gif"]
        ScissorsGif["scissors.gif"]
        PushBlockGif["push_block.gif"]
        GraspPlaceGif["g&p.gif"]
    end
    
    subgraph "Task Environment Classes"
        CatchUnderarm["ShadowHandCatchUnderarm"]
        TwoCatchUnderarm["ShadowHandTwoCatchUnderarm"]
        DoorOpenInward["ShadowHandDoorOpenInward"]
        DoorOpenOutward["ShadowHandDoorOpenOutward"]
        OpenScissors["ShadowHandOpenScissors"]
        PushBlock["ShadowHandPushBlock"]
        GraspAndPlace["ShadowHandGraspAndPlace"]
    end
    
    HandCatchGif --> CatchUnderarm
    TwoCatchGif --> TwoCatchUnderarm
    DoorInwardGif --> DoorOpenInward
    DoorOutwardGif --> DoorOpenOutward
    ScissorsGif --> OpenScissors
    PushBlockGif --> PushBlock
    GraspPlaceGif --> GraspAndPlace
```

Sources: [assets/image_folder/hand_catch_underarmv2.gif:1-1](), [assets/image_folder/two_catchv2.gif:1-1](), [assets/image_folder/door_open_inwardv2.gif:1-1](), [assets/image_folder/open_outwardv2.gif:1-1]()

## Usage and Integration

These demonstration assets serve multiple purposes within the framework:

1. **Reference Materials**: Visual examples of successful task execution for researchers and developers
2. **Benchmarking**: Expected behavior patterns for comparing trained policy performance
3. **Documentation**: Illustrative content for papers, presentations, and tutorials
4. **Debugging**: Reference points for identifying policy failures or unexpected behaviors

The assets are stored in standard GIF format for broad compatibility and can be integrated into documentation, web interfaces, or analysis tools. Each asset filename follows a consistent naming convention that relates to the corresponding task environment class names.

Sources: [assets/image_folder/hand_catch_underarmv2.gif:1-1](), [assets/image_folder/two_catchv2.gif:1-1](), [assets/image_folder/door_open_inwardv2.gif:1-1](), [assets/image_folder/open_outwardv2.gif:1-1](), [assets/image_folder/scissors.gif:1-1](), [assets/image_folder/switch.gif:1-1](), [assets/image_folder/push_block.gif:1-1](), [assets/image_folder/g&p.gif:1-1]()