<!-- source: DeepWiki mcp.deepwiki.com · repo libgdx/libgdx · page 7 Developer Tools and Extensions · fetched 2026-11-12 -->

# Developer Tools and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- THIRDPARTY
- backends/build.gradle
- backends/gdx-backend-headless/build.gradle
- backends/gdx-backend-lwjgl/build.gradle
- backends/gdx-backend-lwjgl3/build.gradle
- backends/gdx-backend-robovm-metalangle/build.gradle
- backends/gdx-backend-robovm-metalangle/gradle.properties
- backends/gdx-backend-robovm-metalangle/res/META-INF/robovm/ios/robovm.xml
- backends/gdx-backend-robovm/build.gradle
- extensions/build.gradle
- extensions/gdx-box2d/build.gradle
- extensions/gdx-tools/build.gradle
- tests/build.gradle
- tests/gdx-tests-android/obb.gradle
- tests/gdx-tests-iosrobovm/build.gradle
- tests/gdx-tests-lwjgl/build.gradle
- tests/gdx-tests-lwjgl3/build.gradle

</details>



The `gdx-tools` extension provides a suite of desktop-based utilities designed to streamline the game development workflow. These tools handle asset processing tasks such as packing textures into efficient atlases, generating bitmap fonts from system or TrueType fonts, and managing 3D model assets and particle effects.

### Toolset Architecture

The tools are primarily housed within the `extensions/gdx-tools` module and leverage the `gdx-backend-lwjgl` and `gdx-freetype` extensions for desktop execution and font processing [extensions/gdx-tools/build.gradle:18-19](). Many of these tools are designed to be run as standalone applications or integrated into build pipelines.

The following diagram illustrates the relationship between the primary tool entities and the LibGDX core classes they produce or manipulate:

**Tool to Core Entity Mapping**
```mermaid
graph TD
    subgraph "gdx-tools (Development Space)"
        TP["TexturePacker"]
        Hiero["Hiero (Bitmap Font Tool)"]
        Flame["Flame (3D Particle Editor)"]
        TMP["TiledMapPacker"]
    end

    subgraph "gdx-core (Runtime Space)"
        TA["TextureAtlas"]
        BF["BitmapFont"]
        P3D["ParticleEffect (3D)"]
        TM["TiledMap"]
    end

    TP -->|"generates .atlas"| TA
    Hiero -->|"generates .fnt"| BF
    Flame -->|"exports .p3d"| P3D
    TMP -->|"packs"| TM
```
Sources: [extensions/gdx-tools/build.gradle:27-30](), [extensions/gdx-tools/build.gradle:71-87]()

---

### Texture Packer

The `TexturePacker` is a utility that packs many smaller images into a few larger images (atlases) to reduce texture binds and improve rendering performance. It is exposed as a main class for command-line or programmatic usage [extensions/gdx-tools/build.gradle:29]().

Key features include:
*   **MaxRects Packing**: Utilizes efficient algorithms to minimize texture waste.
*   **Nine-Patch Support**: Automatically detects and processes `.9.png` files for scalable UI elements.
*   **Runnable Distribution**: The project includes a specific task `distTexturePacker` to create a standalone runnable JAR [extensions/gdx-tools/build.gradle:71-87]().

For detailed information on packing algorithms, settings, and the unpacker, see [Texture Packer](#7.1).

Sources: [extensions/gdx-tools/build.gradle:29](), [extensions/gdx-tools/build.gradle:71-87]()

---

### Font and 3D Tools

LibGDX provides specialized tools for handling complex assets like internationalized text and 3D particle systems.

#### Hiero and Bitmap Font Utilities
`Hiero` is a graphical tool used to generate `BitmapFont` files from TrueType fonts. It is configured as a primary entry point in the tools module [extensions/gdx-tools/build.gradle:28]() and can be built into a standalone tool via the `distHiero` task [extensions/gdx-tools/build.gradle:53-69](). It leverages `gdx-freetype` for high-quality font rasterization [extensions/gdx-tools/build.gradle:19]().

#### 3D Animation and Particle Tools
For 3D development, the `Flame` editor (referred to as `particles3DMainClass`) allows developers to create and preview 3D particle effects [extensions/gdx-tools/build.gradle:27](). These effects are then loaded at runtime using the 3D particle system.

For details on font generation and 3D asset pipelines, see [3D Animation and Model Tools](#7.2).

**Asset Processing Pipeline**
```mermaid
graph LR
    Input["Input Files (.png, .ttf, .tmx)"] --> Processor{"gdx-tools"}
    
    subgraph "Processing Logic"
        Processor --> TP["TexturePacker"]
        Processor --> H["Hiero"]
        Processor --> TMP["TiledMapPacker"]
    end
    
    TP -->|"Output"| Output1[".atlas / .png"]
    H -->|"Output"| Output2[".fnt / .png"]
    TMP -->|"Output"| Output3["Packed TiledMap"]
    
    style Input stroke-dasharray: 5 5
```
Sources: [extensions/gdx-tools/build.gradle:27-30](), [extensions/gdx-tools/build.gradle:107-113]()

---

### Build and Distribution Utilities

The `gdx-tools` project includes Gradle tasks to bundle these utilities into runnable JAR files for easier distribution to artists and designers.

| Task Name | Main Class | Output File |
| :--- | :--- | :--- |
| `distTexturePacker` | `com.badlogic.gdx.tools.texturepacker.TexturePacker` | `runnable-texturepacker.jar` |
| `distHiero` | `com.badlogic.gdx.tools.hiero.Hiero` | `runnable-hiero.jar` |
| `dist3DParticles` | `com.badlogic.gdx.tools.flame.FlameMain` | `runnable-3D-particles.jar` |
| `distTiledMapPacker` | `com.badlogic.gdx.tiledmappacker.TiledMapPacker` | `runnable-tiledmappacker.jar` |

The `buildRunnables` task can be used to generate all developer tools in one command [extensions/gdx-tools/build.gradle:107-113]().

Sources: [extensions/gdx-tools/build.gradle:35-105]()

---

