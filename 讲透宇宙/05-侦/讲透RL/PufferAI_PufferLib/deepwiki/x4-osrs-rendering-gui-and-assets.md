<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · extra page OSRS Rendering, GUI and Assets · fetched 2026-11-13 -->

# OSRS Rendering, GUI and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/asset_manifest.json](ocean/osrs/asset_manifest.json)
- [ocean/osrs/encounters/inferno/encounter_inferno_helpers.inc](ocean/osrs/encounters/inferno/encounter_inferno_helpers.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc](ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc](ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc)
- [ocean/osrs/osrs_asset_raylib.h](ocean/osrs/osrs_asset_raylib.h)
- [ocean/osrs/osrs_assets.h](ocean/osrs/osrs_assets.h)
- [ocean/osrs/osrs_assets_generated.h](ocean/osrs/osrs_assets_generated.h)
- [ocean/osrs/osrs_combat_visuals_generated.h](ocean/osrs/osrs_combat_visuals_generated.h)
- [ocean/osrs/osrs_encounter_visual_events.h](ocean/osrs/osrs_encounter_visual_events.h)
- [ocean/osrs/osrs_env_profile.h](ocean/osrs/osrs_env_profile.h)
- [ocean/osrs/osrs_gui.h](ocean/osrs/osrs_gui.h)
- [ocean/osrs/osrs_human_input.h](ocean/osrs/osrs_human_input.h)
- [ocean/osrs/osrs_inventory_clicks.h](ocean/osrs/osrs_inventory_clicks.h)
- [ocean/osrs/osrs_inventory_drag.h](ocean/osrs/osrs_inventory_drag.h)
- [ocean/osrs/osrs_models.h](ocean/osrs/osrs_models.h)
- [ocean/osrs/osrs_objects.h](ocean/osrs/osrs_objects.h)
- [ocean/osrs/osrs_puffer_render.c](ocean/osrs/osrs_puffer_render.c)
- [ocean/osrs/osrs_render.h](ocean/osrs/osrs_render.h)
- [ocean/osrs/osrs_visual.c](ocean/osrs/osrs_visual.c)
- [ocean/osrs/scripts/osrs_asset_manifest.py](ocean/osrs/scripts/osrs_asset_manifest.py)
- [ocean/osrs/scripts/setup-data.sh](ocean/osrs/scripts/setup-data.sh)
- [ocean/osrs/tests/test_inferno_attack_styles.c](ocean/osrs/tests/test_inferno_attack_styles.c)
- [ocean/osrs/tests/test_osrs_inventory_clicks.c](ocean/osrs/tests/test_osrs_inventory_clicks.c)
- [tests/test_osrs_asset_manifest_preload.py](tests/test_osrs_asset_manifest_preload.py)

</details>



This page details the rendering, graphical user interface (GUI), and asset management systems within the Old School RuneScape (OSRS) environment suite in PufferLib. It covers the `RenderClient` in `osrs_render.h`, the rendering of the game scene including models, terrain, and projectiles, the GUI for inventory interactions, human input processing, and the asset manifest pipeline used for managing game resources.

## RenderClient and Scene Rendering

The `RenderClient` struct, defined in [ocean/osrs/osrs_render.h](), is the central component for managing the visual state of the OSRS environment. It orchestrates the rendering of the 3D scene, including terrain, objects, NPCs, and player models. The rendering is built upon the Raylib library.

The `osrs_puffer_render_create` function [ocean/osrs/osrs_puffer_render.c:18-34]() initializes the renderer, loading collision maps and setting up the initial render scene. The `osrs_puffer_render_draw` function [ocean/osrs/osrs_puffer_render.c:37-72]() is called each frame to update and draw the scene. It handles tick-based updates, resetting visual state on episode restarts, and advancing the visual state based on game ticks.

### Scene Components

The OSRS rendering system visualizes several key components:

*   **Terrain**: The environment's ground and elevation are rendered using terrain data. This is managed by `osrs_terrain.h` and loaded during initialization.
*   **Models**: Player and NPC models are composite structures (`PlayerComposite` [ocean/osrs/osrs_render.h:148-168]()) that combine base vertices, vertex skins, and face indices. These models can be animated using `AnimModelState` [ocean/osrs/osrs_render.h:163]().
*   **Objects**: Static and interactive objects in the environment are rendered.
*   **Projectiles**: Spells and ranged attacks are visualized as `FlightProjectile` objects [ocean/osrs/osrs_render.h:105-142](). These projectiles have properties like source/destination coordinates, speed, height, curve, and associated models or graphical effects. The `osrs_emit_projectile_with_spec` function [ocean/osrs/osrs_encounter_visual_events.h:221-233]() is used to create and launch these visual projectiles.

### Rendering Pipeline

The rendering process involves:
1.  **Initialization**: `visual_init_render_scene` [ocean/osrs/osrs_puffer_render.c:33]() sets up the Raylib window, camera, and loads initial assets.
2.  **State Update**: On each game tick, `render_post_tick` [ocean/osrs/osrs_puffer_render.c:49]() updates the visual state of entities, including their positions, animations, and any new visual events like projectiles or damage splats.
3.  **Drawing**: The `pvp_render` function [ocean/osrs/osrs_puffer_render.c:52,65]() (and similar functions for other encounters) draws all elements to the screen using Raylib primitives and loaded models/textures.

### Entity Representation for Rendering

Entities (players and NPCs) are represented by `RenderEntity` structures. These structures contain information necessary for rendering, such as:
*   `entity_type`: Whether it's a player or NPC.
*   `npc_def_id`, `npc_slot`, `npc_instance_id`: Identifiers for NPCs.
*   `x`, `y`, `dest_x`, `dest_y`: Current and destination coordinates for movement.
*   `render_movement_kind`: Type of movement for animation.
*   `current_hitpoints`, `base_hitpoints`: Health information for health bars.
*   `npc_anim_id`: Current animation ID.
*   `equipped`: Array of equipped item IDs for player models.

The `osrs_render_entity_from_npc_spec` [ocean/osrs/osrs_encounter_visual_events.h:98-140]() and `osrs_render_entity_from_player_entity` [ocean/osrs/osrs_encounter_visual_events.h:191-204]() functions convert encounter-specific entity data into the generic `RenderEntity` format for rendering.

```mermaid
graph TD
    A[Encounter State] --> B{osrs_puffer_render_draw()};
    B --> C{render_post_tick()};
    C --> D[Update RenderEntity states];
    C --> E[Emit FlightProjectile events];
    D --> F[Render Terrain];
    D --> G[Render Objects];
    D --> H[Render Player Models];
    D --> I[Render NPC Models];
    E --> J[Render Projectiles];
    F & G & H & I & J --> K[Render GUI];
    K --> L[Display Frame (Raylib)];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#f9f,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: OSRS Rendering Data Flow**
Sources: [ocean/osrs/osrs_render.h](), [ocean/osrs/osrs_puffer_render.c:18-72](), [ocean/osrs/osrs_encounter_visual_events.h:98-140]()

## GUI and Human Input

The OSRS environment includes a detailed GUI that mimics the in-game interface, allowing for human interaction and visual debugging. The GUI elements are defined in `osrs_gui.h`.

### GUI Structure

The GUI is composed of several panels and interactive elements:
*   **Minimap**: Displays a top-down view of the environment [ocean/osrs/osrs_gui.h:41-45]().
*   **Orbs**: Health, prayer, and run energy orbs [ocean/osrs/osrs_gui.h:57-67]().
*   **Side Menu**: Contains various tabs for combat, stats, inventory, equipment, prayer, and spellbook [ocean/osrs/osrs_gui.h:81-90]().
*   **Inventory Grid**: Displays items in the player's inventory [ocean/osrs/osrs_gui.h:207]().

### Inventory Clicks and Drag

The GUI supports interactive inventory management:
*   **Clicks**: Players can click on inventory slots to perform actions like equipping items, eating food, or drinking potions. The `osrs_item_click_action` function [ocean/osrs/tests/test_osrs_inventory_clicks.c:21]() determines the action associated with an item. `osrs_inventory_cell_click_interpret` [ocean/osrs/tests/test_osrs_inventory_clicks.c:155]() interprets clicks on inventory cells.
*   **Drag and Drop**: The system also supports dragging items between inventory slots or onto equipped slots. This functionality is managed by `osrs_inventory_drag.h`.

### Human Input

Human input is captured and translated into game actions. The `HumanInput` struct [ocean/osrs/tests/test_inferno_attack_styles.c:118-126]() stores pending actions such as movement, prayer activation, and targeting. This input is then processed by the environment to update the game state.

```mermaid
graph TD
    A[Human Input (Mouse/Keyboard)] --> B{osrs_human_input.h};
    B --> C[Process Clicks/Drags];
    C --> D{osrs_inventory_clicks.h};
    C --> E{osrs_inventory_drag.h};
    D --> F[Determine Item Action (Equip, Eat, Drink)];
    E --> G[Update Inventory/Equipment State];
    F & G --> H[Generate Game Actions];
    H --> I[Encounter State Update];
    I --> J[Render GUI (osrs_gui.h)];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#f9f,stroke:#333,stroke-width:2px;
    style D fill:#f9f,stroke:#333,stroke-width:2px;
    style E fill:#f9f,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: GUI and Human Input Flow**
Sources: [ocean/osrs/osrs_gui.h](), [ocean/osrs/osrs_human_input.h](), [ocean/osrs/osrs_inventory_clicks.h](), [ocean/osrs/osrs_inventory_drag.h](), [ocean/osrs/tests/test_osrs_inventory_clicks.c:21,155](), [ocean/osrs/tests/test_inferno_attack_styles.c:118-126]()

## Asset Manifest Pipeline and `setup-data.sh`

The OSRS environment relies on a comprehensive asset management system to load various game resources like models, animations, textures, and UI sprites. This system is defined by `asset_manifest.json` [ocean/osrs/asset_manifest.json]() and orchestrated by the `setup-data.sh` script.

### Asset Manifest

The `asset_manifest.json` file [ocean/osrs/asset_manifest.json]() describes all required assets for the OSRS environments. It specifies:
*   `format` and `asset_version`: Metadata about the manifest.
*   `archive`: Details about the compressed archive containing the assets, including its name, URL, SHA256 hash for integrity verification, and `strip_components` for extraction.
*   `required_groups`: A list of asset groups, each with a `name` (e.g., "core", "inferno", "gui", "items") and a list of `files` belonging to that group. This allows for selective loading of assets based on the specific encounter or features required.

For example, the "gui" group lists numerous PNG files for GUI sprites [ocean/osrs/asset_manifest.json:101-205](), and the "items" group includes item sprites and `item_stack_variants.tsv`.

### `setup-data.sh`

The `setup-data.sh` script is responsible for downloading and preparing the assets. It reads the `asset_manifest.json` to:
1.  Download the specified asset archive (e.g., `osrs-assets-v22.tar.gz`).
2.  Verify the integrity of the downloaded archive using its SHA256 hash.
3.  Extract the contents of the archive to the appropriate `ocean/osrs/data` directory, respecting the `strip_components` directive.

This ensures that all necessary game resources are available in the correct locations before the environment is run. For web builds, the `osrs_asset_manifest.py` script generates `--preload-file` arguments for Emscripten, ensuring that only the necessary assets for the selected groups are included in the web assembly bundle. This is tested by `test_osrs_asset_manifest_preload.py` [tests/test_osrs_asset_manifest_preload.py:23-80]().

```mermaid
graph TD
    A[asset_manifest.json] --> B{setup-data.sh};
    B --> C[Download Asset Archive (URL, SHA256)];
    C --> D[Verify SHA256 Hash];
    D --> E[Extract Archive to ocean/osrs/data];
    E --> F[OSRS Environment (Runtime)];
    A --> G{osrs_asset_manifest.py (for Web Builds)};
    G --> H[Generate Emscripten --preload-file args];
    H --> I[Web Assembly Build];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Asset Manifest Pipeline**
Sources: [ocean/osrs/asset_manifest.json](), [ocean/osrs/scripts/setup-data.sh](), [ocean/osrs/scripts/osrs_asset_manifest.py](), [tests/test_osrs_asset_manifest_preload.py:23-80]()

---

