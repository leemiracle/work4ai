<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Model Scripts · fetched 2026-11-16 -->

# Model Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)
- [tests/samples/waran.mds](tests/samples/waran.mds)

</details>



Model Scripts define animation control and behavioral events for 3D models in Gothic. They specify which skeleton and meshes a model uses, define available animations with their properties, control animation transitions and blending, and declare events that trigger during animations such as sound effects, particle effects, and item interactions.

For information about 3D model formats (`.MDL`, `.MDH`, `.MDM`) and animation data (`.MAN`), see [Models and Animations](#3.3.2). Model Scripts control *how* animations play and *when* events occur, while animation files contain the actual keyframe data.

## File Formats

Model Scripts exist in two formats:
- **Source format** (`.MDS`) - Human-readable DSL text files
- **Binary format** (`.MSB`) - Compiled binary chunks

The `ModelScript` class automatically detects the format by examining the first two bytes. Values `>= 0xF000` or `== 0xD000` indicate binary format; otherwise, source format is assumed.

```mermaid
flowchart TB
    MSFile["Model Script File<br/>(.MDS or .MSB)"]
    Load["ModelScript::load()"]
    Detect["Read first ushort<br/>Check value"]
    Binary["load_binary()<br/>Chunk-based parsing"]
    Source["load_source()<br/>DSL parsing"]
    Script["ModelScript data structure"]
    
    MSFile --> Load
    Load --> Detect
    Detect -->|">= 0xF000 or<br/>== 0xD000"| Binary
    Detect -->|"Otherwise"| Source
    Binary --> Script
    Source --> Script
```

**Sources:** [src/ModelScript.cc:436-455]()

## Model Script Structure

A `ModelScript` contains the following top-level components:

| Component | Type | Description |
|-----------|------|-------------|
| `skeleton` | `MdsSkeleton` | Primary skeleton mesh reference with optional disable flag |
| `meshes` | `vector<string>` | Additional registered mesh files |
| `animations` | `vector<MdsAnimation>` | Animation definitions with frames and events |
| `blends` | `vector<MdsAnimationBlend>` | Transition animations between states |
| `aliases` | `vector<MdsAnimationAlias>` | Animation aliases that reference other animations |
| `combinations` | `vector<MdsAnimationCombine>` | Combination animations for layering |
| `disabled_animations` | `vector<string>` | Names of animations to disable |
| `model_tags` | `vector<MdsModelTag>` | Bone tags for hit detection |

```mermaid
graph TB
    MS["ModelScript"]
    
    MS --> Skeleton["skeleton: MdsSkeleton<br/>name + disable_mesh flag"]
    MS --> Meshes["meshes: vector&lt;string&gt;<br/>Additional mesh files"]
    MS --> Animations["animations: vector&lt;MdsAnimation&gt;<br/>Full animation definitions"]
    MS --> Blends["blends: vector&lt;MdsAnimationBlend&gt;<br/>Transition blends"]
    MS --> Aliases["aliases: vector&lt;MdsAnimationAlias&gt;<br/>Animation references"]
    MS --> Combinations["combinations: vector&lt;MdsAnimationCombine&gt;<br/>Layered animations"]
    MS --> Disabled["disabled_animations: vector&lt;string&gt;<br/>Excluded animations"]
    MS --> Tags["model_tags: vector&lt;MdsModelTag&gt;<br/>Hit limb definitions"]
    
    Animations --> Events["Animation Events:<br/>- events (tags)<br/>- sfx<br/>- sfx_ground<br/>- pfx<br/>- pfx_stop<br/>- morph<br/>- tremors"]
```

**Sources:** [include/zenkit/ModelScript.hh](), [src/ModelScript.cc:313-339]()

## Animation Definitions

The `MdsAnimation` structure represents a complete animation with timing, blending, and event data:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Animation identifier |
| `layer` | `uint32_t` | Animation layer for blending |
| `next` | `string` | Next animation to play |
| `blend_in` | `float` | Blend-in time in seconds |
| `blend_out` | `float` | Blend-out time in seconds |
| `flags` | `AnimationFlags` | Movement and behavior flags (MOVE, ROTATE, IDLE, etc.) |
| `model` | `string` | Animation file reference |
| `direction` | `AnimationDirection` | FORWARD or BACKWARD playback |
| `first_frame` | `int32_t` | Starting frame number |
| `last_frame` | `int32_t` | Ending frame number |
| `fps` | `float` | Frames per second (default: 25.0) |
| `speed` | `float` | Playback speed multiplier |
| `collision_volume_scale` | `float` | Collision scaling during animation |

### Animation Flags

Animation flags control movement and behavioral properties:

```mermaid
graph LR
    Flags["AnimationFlags<br/>(bitfield)"]
    
    Flags --> M["MOVE (M)<br/>Character moves"]
    Flags --> R["ROTATE (R)<br/>Character rotates"]
    Flags --> E["QUEUE (E)<br/>Queue next animation"]
    Flags --> F["FLY (F)<br/>Flying animation"]
    Flags --> I["IDLE (I)<br/>Idle/looping state"]
    Flags --> P["INPLACE (P)<br/>Play in place"]
```

Flags are parsed from string representations where each character enables a flag (e.g., `"MI"` = MOVE + IDLE).

**Sources:** [src/ModelScript.cc:150-179](), [src/ModelScriptDsl.cc:486-514]()

## Animation Events

Animations can trigger events at specific frames. Events are organized into seven categories:

### Event Types

```mermaid
graph TB
    subgraph "Event Categories"
        Events["MdsAnimation Events"]
        
        Events --> Tag["events: vector&lt;MdsEventTag&gt;<br/>Gameplay tags"]
        Events --> SFX["sfx: vector&lt;MdsSoundEffect&gt;<br/>Sound effects"]
        Events --> SFXGround["sfx_ground: vector&lt;MdsSoundEffectGround&gt;<br/>Footstep sounds"]
        Events --> PFX["pfx: vector&lt;MdsParticleEffect&gt;<br/>Particle effects"]
        Events --> PFXStop["pfx_stop: vector&lt;MdsParticleEffectStop&gt;<br/>Stop particles"]
        Events --> Morph["morph: vector&lt;MdsMorphAnimation&gt;<br/>Facial animations"]
        Events --> Tremor["tremors: vector&lt;MdsCameraTremor&gt;<br/>Camera shake"]
    end
    
    Tag --> TagTypes["Event Types:<br/>ITEM_CREATE, ITEM_INSERT<br/>SET_FIGHT_MODE, TORCH_DROP<br/>HIT_LIMB, DAMAGE_MULTIPLIER<br/>COMBO_WINDOW, etc."]
```

### MdsEventTag Types

The `MdsEventType` enum defines 20+ event types for gameplay interactions:

| Event Type | Usage | Data Fields |
|------------|-------|-------------|
| `ITEM_CREATE` | Create item in slot | `slot`, `item` |
| `ITEM_INSERT` | Insert item | `slot` |
| `ITEM_REMOVE` | Remove item | `slot` |
| `SET_FIGHT_MODE` | Change combat mode | `fight_mode` (FIST, 1H, 2H, BOW, CBOW, MAG) |
| `TORCH_DROP` | Drop torch | `attached` flag |
| `HIT_LIMB` | Hit detection zone | `slot` (bone name) |
| `COMBO_WINDOW` | Attack combo timing | `frames` (list of frame numbers) |
| `DAMAGE_MULTIPLIER` | Damage scaling | `frames` |
| `PARRY_FRAME` | Parry timing window | `frames` |
| `OPTIMAL_FRAME` | Optimal hit timing | `frames` |

**Sources:** [src/ModelScript.cc:49-74](), [src/ModelScript.cc:76-148](), [src/ModelScriptDsl.cc:416-423]()

## DSL Syntax and Parsing

### Tokenizer

The `MdsTokenizer` class performs lexical analysis on source `.MDS` files:

```mermaid
graph LR
    Input["Source Text"]
    Tokenizer["MdsTokenizer"]
    Tokens["Token Stream"]
    
    Input --> Tokenizer
    Tokenizer --> KEYWORD["KEYWORD<br/>(identifiers, flags)"]
    Tokenizer --> INTEGER["INTEGER<br/>(frame numbers, layers)"]
    Tokenizer --> FLOAT["FLOAT<br/>(blend times, fps)"]
    Tokenizer --> STRING["STRING<br/>(file names, values)"]
    Tokenizer --> LBRACE["LBRACE '{'"]
    Tokenizer --> RBRACE["RBRACE '}'"]
    Tokenizer --> COLON["COLON ':'"]
    
    KEYWORD --> Tokens
    INTEGER --> Tokens
    FLOAT --> Tokens
    STRING --> Tokens
    LBRACE --> Tokens
    RBRACE --> Tokens
    COLON --> Tokens
```

The tokenizer handles:
- Comments (`//` to end of line)
- Quoted strings (with mod-specific quirks for missing closing quotes)
- Numbers (integers and floating-point)
- Keywords (alphanumeric, `*`, `_`, `.`)
- Parentheses are ignored (not syntactically significant)
- Semicolons are ignored

**Sources:** [src/ModelScriptDsl.cc:29-173](), [src/ModelScriptDsl.hh:24-45]()

### Parser Structure

The `MdsParser` class implements a recursive descent parser:

```mermaid
graph TB
    Parser["MdsParser::parse_script()"]
    
    Parser --> Root["Expect 'Model' keyword<br/>Read model name<br/>Open brace"]
    Root --> Blocks["Parse top-level blocks"]
    
    Blocks --> MeshTree["meshAndTree()<br/>→ MdsSkeleton"]
    Blocks --> RegMesh["registerMesh()<br/>→ mesh filename"]
    Blocks --> AniEnum["aniEnum()<br/>→ Parse animation enum block"]
    
    AniEnum --> AniTypes["Parse animation types:"]
    AniTypes --> Ani["ani()<br/>→ MdsAnimation"]
    AniTypes --> AniBlend["aniBlend()<br/>→ MdsAnimationBlend"]
    AniTypes --> AniAlias["aniAlias()<br/>→ MdsAnimationAlias"]
    AniTypes --> AniComb["aniComb()<br/>→ MdsAnimationCombine"]
    AniTypes --> AniDisable["aniDisable()<br/>→ disabled name"]
    AniTypes --> ModelTag["modelTag()<br/>→ MdsModelTag"]
    
    Ani --> Events["Optional events block:<br/>parse_events()"]
    Events --> EventTypes["*eventTag<br/>*eventSFX<br/>*eventSFXGrnd<br/>*eventPFX<br/>*eventPFXStop<br/>*eventMMStartAni<br/>*eventCamTremor"]
```

**Sources:** [src/ModelScriptDsl.cc:313-339](), [src/ModelScriptDsl.cc:353-379]()

### Parsing Methods

The parser provides helper methods for token consumption:

| Method | Purpose |
|--------|---------|
| `expect<Token>()` | Consume token or throw error |
| `maybe<Token>()` | Conditionally consume token |
| `expect_string()` | Require STRING token |
| `expect_keyword()` | Require KEYWORD token |
| `expect_int()` | Require INTEGER token |
| `expect_number()` | Require INTEGER or FLOAT |
| `expect_flags()` | Parse animation flags |
| `maybe_keyword(value)` | Check for specific keyword |
| `maybe_named(name)` | Parse named value like `FPS:25` |

**Sources:** [src/ModelScriptDsl.cc:176-310](), [src/ModelScriptDsl.hh:71-96]()

## Binary Format Parsing

Binary `.MSB` files use a chunk-based structure with specific chunk types:

```mermaid
graph TB
    BinaryFile[".MSB File"]
    ChunkReader["proto::read_chunked()"]
    
    ChunkReader --> ROOT["ROOT (0xF000)<br/>bool + path"]
    ChunkReader --> SOURCE["SOURCE (0xF100)<br/>Date + path"]
    ChunkReader --> MeshTree["MESH_AND_TREE (0xF300)<br/>disable_mesh + name"]
    ChunkReader --> RegMesh["REGISTER_MESH (0xF400)<br/>mesh filename"]
    ChunkReader --> Anim["ANIMATION (0xF520)<br/>Full animation data"]
    ChunkReader --> AnimAlias["ANIMATION_ALIAS (0xF530)"]
    ChunkReader --> AnimBlend["ANIMATION_BLEND (0xF540)"]
    ChunkReader --> AnimComb["ANIMATION_COMBINE (0xF570)"]
    ChunkReader --> AnimDisable["ANIMATION_DISABLE (0xF580)"]
    ChunkReader --> ModelTag["MODEL_TAG (0xF590)"]
    ChunkReader --> AnimEvents["ANIMATION_EVENTS (0xF5A0)"]
    
    AnimEvents --> EventSFX["EVENT_SFX (0xF5A1)"]
    AnimEvents --> EventSFXGround["EVENT_SFX_GROUND (0xF5A2)"]
    AnimEvents --> EventTag["EVENT_TAG (0xF5A3)"]
    AnimEvents --> EventPFX["EVENT_PFX (0xF5A4)"]
    AnimEvents --> EventPFXStop["EVENT_PFX_STOP (0xF5A5)"]
    AnimEvents --> EventMMStart["EVENT_MM_ANI (0xF5A9)"]
    AnimEvents --> EventTremor["EVENT_CAMERA_TREMOR (0xF5AA)"]
    
    ChunkReader --> END["END (0xFFFF)"]
```

Binary parsing maintains an `ani_index` to associate events with their parent animation as chunks are read sequentially.

**Sources:** [src/ModelScript.cc:14-47](), [src/ModelScript.cc:182-434]()

## Usage Example

Loading a model script:

```cpp
// Load from file (auto-detects format)
auto reader = zenkit::Read::from("./models/waran.mds");
zenkit::ModelScript script;
script.load(reader.get());

// Access skeleton
std::cout << "Skeleton: " << script.skeleton.name << "\n";
std::cout << "Disable mesh: " << script.skeleton.disable_mesh << "\n";

// Iterate registered meshes
for (const auto& mesh : script.meshes) {
    std::cout << "Mesh: " << mesh << "\n";
}

// Access animations
for (const auto& anim : script.animations) {
    std::cout << "Animation: " << anim.name 
              << " [" << anim.first_frame << "-" << anim.last_frame << "]"
              << " @ " << anim.fps << " fps\n";
    
    // Check animation flags
    if (anim.flags & zenkit::AnimationFlags::MOVE) {
        std::cout << "  - Moves character\n";
    }
    
    // Process events
    for (const auto& event : anim.events) {
        std::cout << "  Event at frame " << event.frame 
                  << ": type=" << static_cast<int>(event.type) << "\n";
    }
}
```

**Sources:** [tests/TestModelScript.cc:9-204]()

## DSL Syntax Example

Source format structure from the test sample:

```
Model("TestModel") {
    meshAndTree("TestModelMesh.asc" DONT_USE_MESH)
    registerMesh("AnotherTestModelMesh1.asc")
    
    aniEnum {
        ani("aniName" 111 "aniNext" 4.2 0.5 MI "aniModel" F 221 331 FPS:25 CVS:0.2) {
            *eventTag(0 "DEF_DROP_TORCH" ATTACH)
            *eventSFX(3 "sfxName" EMPTY_SLOT)
            *eventPFX(6 "pfxName" "pfxPosition" ATTACH)
        }
        
        aniBlend("blendName" "blendNext")
        aniAlias("aliasName" 114 "aliasNext" 100.1 200.2 RE "aliasAlias")
        aniComb("combName" 116 "combNext" 102.1 202.2 M "combModel" 226)
        aniDisable("disable1")
        
        modelTag("DEF_HIT_LIMB" "BIP01 HEAD")
    }
}
```

**Format breakdown:**
- `Model(name)` - Root declaration with model name
- `meshAndTree(file [DONT_USE_MESH])` - Primary skeleton reference
- `registerMesh(file)` - Additional meshes
- `aniEnum { ... }` - Animation enumeration block
- `ani(name layer next blend_in blend_out flags model dir first last [FPS:value] [CVS:value])` - Animation definition
  - `flags`: String with characters M, R, E, F, I, P for different flags
  - `dir`: F (forward) or R (backward)
  - Optional named parameters: FPS (frames per second), CVS (collision volume scale)

**Sources:** [tests/samples/waran.mds:1-65]()

## Error Handling and Quirks

The parser includes workarounds for mod-specific issues and original implementation quirks:

- **Unclosed strings**: Parser attempts to close strings at newline boundaries
- **Missing parentheses**: Parentheses in strings are handled specially (e.g., `"file(6).asc"`)
- **Typos**: `EMTPY_SLOT` accepted as synonym for `EMPTY_SLOT`
- **Flexible flags**: Colon (`:`) allowed as alternative to period (`.`) in flag specifications
- **Optional braces**: Event blocks can omit curly braces in some cases
- **Comment syntax**: Warns if single `/` is used instead of `//`

**Sources:** [src/ModelScriptDsl.cc:10](), [src/ModelScriptDsl.cc:86-106](), [src/ModelScriptDsl.cc:224-246](), [src/ModelScriptDsl.cc:404-408](), [src/ModelScriptDsl.cc:510-512]()

---

