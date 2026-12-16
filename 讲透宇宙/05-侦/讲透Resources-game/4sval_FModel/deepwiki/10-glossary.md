<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseCommunity.cs](FModel/Creator/Bases/FN/BaseCommunity.cs)
- [FModel/Creator/Bases/FN/BaseIcon.cs](FModel/Creator/Bases/FN/BaseIcon.cs)
- [FModel/Creator/Bases/FN/BaseIconStats.cs](FModel/Creator/Bases/FN/BaseIconStats.cs)
- [FModel/Creator/Bases/UCreator.cs](FModel/Creator/Bases/UCreator.cs)
- [FModel/Creator/Utils.cs](FModel/Creator/Utils.cs)
- [FModel/Enums.cs](FModel/Enums.cs)
- [FModel/FModel.csproj](FModel/FModel.csproj)
- [FModel/Properties/Resources.Designer.cs](FModel/Properties/Resources.Designer.cs)
- [FModel/Properties/Resources.resx](FModel/Properties/Resources.resx)
- [FModel/Resources/Lua.xshd](FModel/Resources/Lua.xshd)
- [FModel/Settings/UserSettings.cs](FModel/Settings/UserSettings.cs)
- [FModel/ViewModels/CUE4ParseViewModel.cs](FModel/ViewModels/CUE4ParseViewModel.cs)
- [FModel/ViewModels/GameFileViewModel.cs](FModel/ViewModels/GameFileViewModel.cs)
- [FModel/Views/Resources/Colors.xaml](FModel/Views/Resources/Colors.xaml)
- [FModel/Views/Resources/Converters/FileToGeometryConverter.cs](FModel/Views/Resources/Converters/FileToGeometryConverter.cs)
- [FModel/Views/Resources/Converters/FolderToGeometryConverter.cs](FModel/Views/Resources/Converters/FolderToGeometryConverter.cs)
- [FModel/Views/Resources/Icons.xaml](FModel/Views/Resources/Icons.xaml)
- [FModel/Views/Snooper/Camera.cs](FModel/Views/Snooper/Camera.cs)
- [FModel/Views/Snooper/Renderer.cs](FModel/Views/Snooper/Renderer.cs)
- [FModel/Views/Snooper/SnimGui.cs](FModel/Views/Snooper/SnimGui.cs)
- [FModel/Views/Snooper/Snooper.cs](FModel/Views/Snooper/Snooper.cs)
- [README.md](README.md)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the FModel codebase.

## Core Concepts & Terms

### AES (Advanced Encryption Standard)
Unreal Engine often encrypts `.pak` and `.utoc` files using AES-256. FModel manages these keys through the `Aes` endpoint system to decrypt game data on the fly.
*   **Implementation:** AES keys are handled via `CUE4Parse.Encryption.Aes` and managed in the UI through `ApiEndpointViewModel`.
*   **Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:16-19](), [FModel/Enums.cs:96-98]()

### Asset Category
A classification system used to group Unreal assets (e.g., Meshes, Textures, Blueprints) for filtering in the Asset Explorer.
*   **Implementation:** Defined in the `EAssetCategory` enum.
*   **Sources:** [FModel/Enums.cs:114-167](), [FModel/ViewModels/GameFileViewModel.cs:91-100]()

### CUE4Parse
The primary library used by FModel for parsing Unreal Engine file formats (PAK, IO Store, UASSET, UMAP).
*   **Implementation:** Integrated via `CUE4ParseViewModel`, which initializes the `AbstractVfsFileProvider`.
*   **Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:14-19](), [FModel/ViewModels/CUE4ParseViewModel.cs:150-151]()

### Creator
A system for generating 2D icons or promotional-style images for game items using SkiaSharp. It parses game data and draws it onto a canvas.
*   **Implementation:** Base class `UCreator` provides the foundation, with specialized classes like `BaseIcon` for Fortnite.
*   **Sources:** [FModel/Creator/Bases/UCreator.cs:1-10](), [FModel/Creator/Bases/FN/BaseIcon.cs:21-28]()

### Snooper
The internal name for the 3D visualization window in FModel. It uses OpenTK (OpenGL) to render meshes, materials, and animations.
*   **Implementation:** Managed by the `Snooper` class which hosts a `Renderer` and `SnimGui`.
*   **Sources:** [FModel/Views/Snooper/Snooper.cs:19-35](), [FModel/ViewModels/CUE4ParseViewModel.cs:117-148]()

---

## Domain Entity Mapping

The following diagram bridges the gap between natural language concepts and the specific classes that implement them in the codebase.

### System Mapping: Data Loading to Rendering
This diagram shows how a user's request to view an asset flows from the File Provider through to the 3D Renderer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Files"]
        B["Asset Explorer"]
        C["3D Viewer"]
    end

    subgraph "Code Entity Space"
        A1["AbstractVfsFileProvider"]
        A2["GameFile"]
        B1["GameFileViewModel"]
        C1["Snooper"]
        C2["Renderer"]
        C3["UModel"]
    end

    A -- "Provides" --> A1
    A1 -- "Contains" --> A2
    A2 -- "Wrapped by" --> B1
    B1 -- "Triggers Load" --> C1
    C1 -- "Delegates to" --> C2
    C2 -- "Populates" --> C3
```
**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:150-155](), [FModel/ViewModels/GameFileViewModel.cs:67-75](), [FModel/Views/Snooper/Snooper.cs:30-33](), [FModel/Views/Snooper/Renderer.cs:45-65]()

---

## Technical Abbreviations

| Abbreviation | Meaning | Code Pointer |
| :--- | :--- | :--- |
| **VFS** | Virtual File System | [FModel/ViewModels/CUE4ParseViewModel.cs:19-19]() |
| **PBR** | Physically Based Rendering | [FModel/Views/Snooper/Shading/Shader.cs:1-10]() |
| **MSAA** | Multi-Sample Anti-Aliasing | [FModel/Views/Snooper/Snooper.cs:131-131]() |
| **RPC** | Rich Presence (Discord) | [FModel/Enums.cs:48-54]() |
| **GUID** | Globally Unique Identifier | [FModel/ViewModels/CUE4ParseViewModel.cs:90-90]() |

---

## UI and Rendering Interaction

The UI in the 3D Viewer is handled by `SnimGui`, which wraps `ImGui.NET`. It interacts directly with the `Renderer` and `Options` state.

### Snooper UI Data Flow
This diagram illustrates how the `SnimGui` interface interacts with the underlying rendering state.

```mermaid
graph LR
    subgraph "UI Layer (SnimGui.cs)"
        SUI["SnimGui.Render()"]
        OUT["DrawOutliner()"]
        DET["DrawDetails()"]
    end

    subgraph "State Layer (Options.cs)"
        OPT["Options"]
        MODS["Models Dictionary"]
        SEL["SelectedModel"]
    end

    subgraph "Render Layer (Renderer.cs)"
        REND["Renderer.Render()"]
    end

    SUI --> OUT
    SUI --> DET
    OUT -- "Updates" --> SEL
    DET -- "Modifies" --> MODS
    MODS -- "Read by" --> REND
    SEL -- "Highlights in" --> REND
```
**Sources:** [FModel/Views/Snooper/SnimGui.cs:93-115](), [FModel/Views/Snooper/Renderer.cs:63-65](), [FModel/Views/Snooper/Models/UModel.cs:1-20]()

---

## Common Code Symbols

### `GameFile`
A reference to a file within the game archives. It is the raw data object provided by `CUE4Parse`.
*   **Sources:** [FModel/ViewModels/GameFileViewModel.cs:75-75]()

### `EResolveCompute`
An enumeration used to track the progress of resolving asset metadata (like categories, preview images, or action types) in a background thread.
*   **Sources:** [FModel/ViewModels/GameFileViewModel.cs:74-74](), [FModel/ViewModels/GameFileViewModel.cs:136-149]()

### `UModel`
The base class for all 3D objects in the Snooper viewer. Subclasses include `StaticModel` and `SkeletalModel`.
*   **Sources:** [FModel/Views/Snooper/Renderer.cs:32-32](), [FModel/Views/Snooper/Models/UModel.cs:1-10]()

### `UserSettings`
A singleton class that manages application persistence, including game directories, export formats, and UI preferences.
*   **Sources:** [FModel/Settings/UserSettings.cs:24-36]()