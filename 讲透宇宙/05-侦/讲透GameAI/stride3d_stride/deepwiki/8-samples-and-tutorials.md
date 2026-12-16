<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · page 8 Samples and Tutorials · fetched 2026-11-12 -->

# Samples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj
- samples/Games/SpaceEscape/SpaceEscape.Game/SpaceEscape.Game.csproj
- samples/Graphics/AnimatedModel/AnimatedModel.Game/AnimatedModel.Game.csproj
- samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj
- samples/Graphics/MaterialShader/MaterialShader.Game/MaterialShader.Game.csproj
- samples/Graphics/SpriteFonts/SpriteFonts.Game/SpriteFonts.Game.csproj
- samples/Input/TouchInputs/TouchInputs.Game/TouchInputs.Game.csproj
- samples/Particles/ParticlesSample/ParticlesSample.Game/ParticlesSample.Game.csproj
- samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj
- samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj
- samples/Templates/ThirdPersonPlatformer/ThirdPersonPlatformer/ThirdPersonPlatformer.Game/ThirdPersonPlatformer.Game.csproj
- samples/Templates/TopDownRPG/TopDownRPG/TopDownRPG.Game/TopDownRPG.Game.csproj
- samples/Templates/VRSandbox/VRSandbox/VRSandbox.Game/VRSandbox.Game.csproj
- samples/UI/GameMenu/GameMenu.Game/GameMenu.Game.csproj
- samples/UI/UIElementLink/UIElementLink.Game/UIElementLink.Game.csproj
- samples/UI/UIParticles/UIParticles.Game/UIParticles.Game.csproj

</details>



Stride provides a comprehensive suite of sample projects and tutorial series designed to bridge the gap between engine architecture and practical game development. These resources are organized into structured learning paths for C# scripting and production-ready game templates.

## Tutorial Series

The tutorial series are designed to teach the Stride API incrementally. They are split into two main packages: Beginner and Intermediate.

### C# Beginner Tutorials
The Beginner series focuses on the fundamental interaction between C# code and the Stride GameStudio editor. It covers essential topics such as:
*   **Editor Properties**: Using `[DataMember]` and `[DataMemberIgnore]` to control how variables appear in the GameStudio property grid [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-57]().
*   **Entity Manipulation**: Methods for cloning entities via `Entity.Clone()` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs:26-32](), managing hierarchies with `AddChild` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/RemoveEntitiesDemo.cs:38-38](), and instantiating `Prefab` assets [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/InstantiatingPrefabsDemo.cs:18-21]().
*   **Input Handling**: Processing `Input.IsMouseButtonDown` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/MouseInputDemo.cs:31-31]() and configuring `VirtualButtonConfigSet` for hardware-agnostic input [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/VirtualButtonsDemo.cs:20-38]().

For details, see [C# Beginner and Intermediate Tutorials](#8.1).

Sources: [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-57](), [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs:26-32]()

### C# Intermediate Tutorials
The Intermediate series moves into complex systems required for gameplay mechanics:
*   **Camera Systems**: Implementation of `FirstPersonCamera` [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/09_FirstPersonCamera/FirstPersonCamera.cs:10-10]() and `ThirdPersonCamera` using raycasting for collision avoidance [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:75-88]().
*   **Physics Integration**: Utilizing `Simulation.Raycast` [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:79-79]() and `CharacterComponent` for movement [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:40-40]().

For details, see [C# Beginner and Intermediate Tutorials](#8.1).

Sources: [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:40-88]()

## Game Templates and Sample Projects

Stride includes several full-game templates and specialized feature samples to demonstrate production-level project structure.

### Project Templates
These templates provide a starting point for specific genres, including pre-configured physics, UI, and rendering settings:
*   **First Person Shooter**: Demonstrates weapon systems, crosshairs, and environment interaction [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:1-18]().
*   **Top Down RPG**: Showcases pathfinding and click-to-move mechanics [samples/Templates/TopDownRPG/TopDownRPG/TopDownRPG.Game/TopDownRPG.Game.csproj:1-19]().
*   **VR Sandbox**: A template for virtual reality development using Stride's VR input abstractions [samples/Templates/VRSandbox/VRSandbox/VRSandbox.Game/VRSandbox.Game.csproj:1-16]().
*   **Third Person Platformer**: Platformer mechanics leveraging prototyping blocks and character animation [samples/Templates/ThirdPersonPlatformer/ThirdPersonPlatformer/ThirdPersonPlatformer.Game/ThirdPersonPlatformer.Game.csproj:1-16]().

Sources: [samples/Templates/FirstPersonShooter/FirstPersonShooter/FirstPersonShooter.Game/FirstPersonShooter.Game.csproj:1-18](), [samples/Templates/TopDownRPG/TopDownRPG/TopDownRPG.Game/TopDownRPG.Game.csproj:1-19](), [samples/Templates/VRSandbox/VRSandbox/VRSandbox.Game/VRSandbox.Game.csproj:1-16]()

### Feature Samples
Smaller, focused projects demonstrate specific engine subsystems:
*   **Graphics**: Custom effects, material shaders, and animated models [samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj:1-13](), [samples/Graphics/MaterialShader/MaterialShader.Game/MaterialShader.Game.csproj:1-13](), [samples/Graphics/AnimatedModel/AnimatedModel.Game/AnimatedModel.Game.csproj:1-13]().
*   **Physics**: Collision triggers, constraints, and physics integration [samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj:1-14]().
*   **Particles**: Complex GPU and CPU particle systems [samples/Particles/ParticlesSample/ParticlesSample.Game/ParticlesSample.Game.csproj:1-14]().
*   **Audio**: Simple audio playback and sound effect triggers [samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj:1-13]().

For details, see [Game Templates and Sample Projects](#8.2).

Sources: [samples/Graphics/CustomEffect/CustomEffect.Game/CustomEffect.Game.csproj:1-13](), [samples/Physics/PhysicsSample/PhysicsSample.Game/PhysicsSample.Game.csproj:1-14](), [samples/Audio/SimpleAudio/SimpleAudio.Game/SimpleAudio.Game.csproj:1-13]()

## Scripting Integration Overview

The following diagram illustrates how sample scripts interact with the core engine components frequently used across all tutorials.

### Script-to-Engine Mapping
| Script Entity | Engine System / Component | Usage Example |
| :--- | :--- | :--- |
| `SyncScript` | `Stride.Engine` | Base class for logic updated every frame [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-16]() |
| `Input` | `Stride.Input` | Querying `MouseDelta` or `VirtualButtons` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/VirtualButtonsDemo.cs:47-47]() |
| `Entity` | `Stride.Engine` | Accessing `Transform` or `Scene` [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs:33-33]() |
| `Simulation` | `Stride.Physics` | Performing `Raycast` operations [samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/ThirdPersonCamera.cs:79-79]() |

### Code-to-System Relationship
This diagram shows how tutorial code (`CSharpBeginner` / `CSharpIntermediate`) interfaces with the `Stride.Engine` and `Stride.Input` namespaces.

Title: "CodeToSystemRelationship"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UserScript"]
        B["EditorProperty"]
        C["InputEvent"]
    end

    subgraph "Code Entity Space"
        A --> D["Stride.Engine.SyncScript"]
        D --> E["Update()"]
        
        B --> F["Stride.Core.DataMemberAttribute"]
        F --> G["GameStudio PropertyGrid"]
        
        C --> H["Stride.Input.InputManager"]
        H --> I["GetVirtualButton()"]
    end
    
    E -- "Uses" --> H
```
Sources: [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/PropertiesDemo.cs:16-23](), [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/VirtualButtonsDemo.cs:13-47]()

### Entity Lifecycle in Samples
The following diagram maps the common operations found in `CloneEntityDemo` and `RemoveEntitiesDemo` to the underlying `Entity` and `Scene` management.

Title: "EntityLifecycleInSamples"
```mermaid
graph LR
    subgraph "Entity Management"
        Start["Start()"] --> Clone["Entity.Clone()"]
        Clone --> AddToScene["Scene.Entities.Add()"]
        Clone --> AddToChild["Entity.AddChild()"]
    end

    subgraph "Lifecycle"
        Update["Update()"] --> Remove["Scene.Entities.Remove()"]
        Update --> Nullify["Entity = null"]
    end

    AddToScene -.-> Update
    AddToChild -.-> Update
```
Sources: [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/CloneEntityDemo.cs:21-55](), [samples/Tutorials/CSharpBeginner/CSharpBeginner/CSharpBeginner.Game/Code/RemoveEntitiesDemo.cs:26-68]()

---

