<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 8 FSM System · fetched 2026-11-16 -->

# FSM System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.FSM/Components/Actions/Battle/ShotAttackAction.cs](GBFRDataTools.FSM/Components/Actions/Battle/ShotAttackAction.cs)
- [GBFRDataTools.FSM/Components/Actions/Quest/BeginSection.cs](GBFRDataTools.FSM/Components/Actions/Quest/BeginSection.cs)
- [GBFRDataTools.FSM/Components/Conditions/AI/Enemy/EmLinkTimeCondition.cs](GBFRDataTools.FSM/Components/Conditions/AI/Enemy/EmLinkTimeCondition.cs)
- [GBFRDataTools.FSM/Components/Conditions/Enums.cs](GBFRDataTools.FSM/Components/Conditions/Enums.cs)
- [GBFRDataTools.FSM/Entities/FSMNode.cs](GBFRDataTools.FSM/Entities/FSMNode.cs)
- [GBFRDataTools.FSM/Entities/Transition.cs](GBFRDataTools.FSM/Entities/Transition.cs)
- [GBFRDataTools.FSM/FSMBuilder.cs](GBFRDataTools.FSM/FSMBuilder.cs)
- [GBFRDataTools.FSM/FSMParser.cs](GBFRDataTools.FSM/FSMParser.cs)
- [GBFRDataTools.FSM/GBFRDataTools.FSM.csproj](GBFRDataTools.FSM/GBFRDataTools.FSM.csproj)

</details>



The FSM (Finite State Machine) System in GBFRDataTools handles the parsing, manipulation, and serialization of behavior trees used for AI logic, quest progression, and game events in Granblue Fantasy: Relink. FSMs define how enemies behave in combat, how quests progress through phases, and how various game systems react to player actions.

This page provides an overview of the FSM system architecture and file format. For detailed information about specific aspects:
- For FSM node structures, transitions, and layers, see [FSM Structure](#8.1)
- For documentation of condition and action components, see [FSM Components](#8.2)  
- For parsing and serialization details, see [FSM Parsing and Serialization](#8.3)
- For blackboard key usage and dynamic data, see [Blackboard System](#8.4)

## Purpose and File Format

FSMs in GBFR are stored as `.msg` files within the game archives. These files can be serialized in two formats:
- **JSON format**: Human-readable text representation
- **MessagePack format**: Compact binary representation

The `FSMParser` class [GBFRDataTools.FSM/FSMParser.cs:28-418]() handles parsing both formats, converting them into an in-memory tree structure that mirrors the game's runtime representation.

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:77-86]()

## FSM Architecture Overview

An FSM in GBFR consists of four primary elements organized in a hierarchical tree structure:

```mermaid
graph TD
    FSM["FSM File (.msg)"]
    Layers["Layers (Groups)"]
    Nodes["FSM Nodes"]
    Transitions["Transitions"]
    Components["Behavior Components"]
    
    FSM --> Layers
    Layers --> Nodes
    Nodes --> Transitions
    Nodes --> Components
    Transitions --> Conditions["Condition Components"]
    
    Nodes --> Children["Child Nodes"]
    Nodes --> ChildLayer["Child Layer Reference"]
    
    Components --> Actions["Action Components"]
    Components --> Conditions
```

**Diagram: FSM Hierarchical Structure**

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:30-50](), [GBFRDataTools.FSM/Entities/FSMNode.cs:15-118]()

### Layers and Node Organization

FSMs organize nodes into **layers** (also called "groups" in the code). Layers provide a way to structure complex behavior trees hierarchically:

- **Layer 0** typically contains the root node and main control flow
- **Child layers** are referenced by nodes via `ChildLayerId` [GBFRDataTools.FSM/Entities/FSMNode.cs:29-30]()
- Many layers are empty and excluded from the file (non-empty layers are tracked separately) [GBFRDataTools.FSM/FSMParser.cs:39-44]()

| Property | Description |
|----------|-------------|
| `LayerToNonEmptyLayerIndices` | Maps layer IDs to indices of non-empty layers [GBFRDataTools.FSM/FSMParser.cs:39]() |
| `NonEmptyLayersToNodes` | List of node lists for each non-empty layer [GBFRDataTools.FSM/FSMParser.cs:44]() |
| `AllNodes` | Flat list of all nodes across all layers [GBFRDataTools.FSM/FSMParser.cs:53]() |

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:30-53](), [GBFRDataTools.FSM/FSMParser.cs:386-417]()

## Core Code Entities

```mermaid
graph TB
    subgraph "GBFRDataTools.FSM Project"
        Parser["FSMParser<br/>Parses .msg to tree"]
        Serializer["FSMSerializer<br/>Writes tree to JSON"]
        Node["FSMNode<br/>State machine node"]
        Trans["Transition<br/>Node connections"]
        Component["BehaviorTreeComponent<br/>Base class"]
        Condition["ConditionComponent<br/>Transition conditions"]
        Action["ActionComponent<br/>Node execution logic"]
    end
    
    Parser --> Node
    Parser --> Trans
    Parser --> Component
    
    Serializer --> Node
    
    Node --> Trans
    Node --> Component
    
    Trans --> Condition
    Component --> Condition
    Component --> Action
    
    Node --> ChildNodes["Children: List<FSMNode>"]
    Node --> ExecComps["ExecutionComponents:<br/>List<BehaviorTreeComponent>"]
    Node --> RegularTrans["RegularTransitions:<br/>List<Transition>"]
    Node --> OverrideTrans["OverrideTransitions:<br/>List<Transition>"]
```

**Diagram: FSM System Class Relationships**

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:28](), [GBFRDataTools.FSM/FSMBuilder.cs:18](), [GBFRDataTools.FSM/Entities/FSMNode.cs:15](), [GBFRDataTools.FSM/Entities/Transition.cs:15]()

### FSMParser

The `FSMParser` class [GBFRDataTools.FSM/FSMParser.cs:28-418]() is the primary entry point for loading FSM data:

```
Key Methods:
- Parse(byte[] data, bool asMessagePack): Deserializes FSM from JSON or MessagePack
- BuildTree(...): Constructs hierarchical node tree from flat layer lists
```

The parser maintains a dictionary of all component types for dynamic instantiation:
- `ComponentNameToType`: Maps component class names to their `Type` objects [GBFRDataTools.FSM/FSMParser.cs:60-68]()

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:28-418]()

### FSMNode

The `FSMNode` class [GBFRDataTools.FSM/Entities/FSMNode.cs:15-244]() represents a single state in the behavior tree:

| Property | Type | Description |
|----------|------|-------------|
| `Guid` | `uint` | Unique identifier for the node [GBFRDataTools.FSM/Entities/FSMNode.cs:18]() |
| `NameHash` | `uint` | CRC32 hash of the node's name (lowercase) [GBFRDataTools.FSM/Entities/FSMNode.cs:36]() |
| `ChildLayerId` | `int` | Reference to child layer, or -1 if none [GBFRDataTools.FSM/Entities/FSMNode.cs:30]() |
| `IsBranch` | `bool` | Indicates if this is a branching node [GBFRDataTools.FSM/Entities/FSMNode.cs:39]() |
| `Children` | `List<FSMNode>` | Child nodes in the tree [GBFRDataTools.FSM/Entities/FSMNode.cs:54]() |
| `ExecutionComponents` | `List<BehaviorTreeComponent>` | Components executed when this node is active [GBFRDataTools.FSM/Entities/FSMNode.cs:57]() |
| `RegularTransitions` | `List<Transition>` | Transitions evaluated once and cached [GBFRDataTools.FSM/Entities/FSMNode.cs:67]() |
| `OverrideTransitions` | `List<Transition>` | Transitions always re-evaluated (for interrupts) [GBFRDataTools.FSM/Entities/FSMNode.cs:74]() |

**Editor-only properties** (not used by game):
- `Name`, `ChildLayerName`: Human-readable labels [GBFRDataTools.FSM/Entities/FSMNode.cs:91-98]()
- `BoundaryBox`, `ChildLayerBoundaryBox`: Visual editor metadata [GBFRDataTools.FSM/Entities/FSMNode.cs:105-112]()

**Sources:** [GBFRDataTools.FSM/Entities/FSMNode.cs:15-118]()

### Transition

The `Transition` class [GBFRDataTools.FSM/Entities/Transition.cs:15-91]() connects nodes and defines when state changes occur:

| Property | Type | Description |
|----------|------|-------------|
| `ToNodeGuid` | `uint` | Source node GUID (confusingly named - reversed) [GBFRDataTools.FSM/Entities/Transition.cs:29]() |
| `FromNodeGuid` | `uint` | Target node GUID (confusingly named - reversed) [GBFRDataTools.FSM/Entities/Transition.cs:35]() |
| `ConditionGuids` | `BindingList<uint>` | GUIDs of condition components to evaluate [GBFRDataTools.FSM/Entities/Transition.cs:21]() |
| `ConditionComponents` | `List<ConditionComponent>` | Resolved condition component references [GBFRDataTools.FSM/Entities/Transition.cs:55]() |
| `IsEndTransition` | `bool` | Marks transition to implicit end node [GBFRDataTools.FSM/Entities/Transition.cs:42]() |
| `IsFailedTransition` | `bool` | Marks transition to implicit failure node [GBFRDataTools.FSM/Entities/Transition.cs:49]() |
| `TransitionParams` | `BindingList<TransitionParam>` | Contains priority and AND/OR logic [GBFRDataTools.FSM/Entities/Transition.cs:52]() |

**Note:** The naming of `ToNodeGuid` and `FromNodeGuid` is reversed from their actual meaning in the game's code. `ToNodeGuid` is the source, and `FromNodeGuid` is the target.

**Sources:** [GBFRDataTools.FSM/Entities/Transition.cs:15-91]()

### BehaviorTreeComponent

The `BehaviorTreeComponent` base class represents executable logic attached to nodes or transitions. All specific component types inherit from this class:

```mermaid
graph TB
    Base["BehaviorTreeComponent<br/>(abstract base)"]
    
    Condition["ConditionComponent<br/>(transition conditions)"]
    Action["ActionComponent<br/>(node execution)"]
    
    Base --> Condition
    Base --> Action
    
    Condition --> PlayerCond["Player Conditions<br/>(input, state)"]
    Condition --> EnemyCond["Enemy Conditions<br/>(HP, distance, AI)"]
    Condition --> QuestCond["Quest Conditions<br/>(phase, objectives)"]
    
    Action --> BattleAct["Battle Actions<br/>(attacks, movement)"]
    Action --> UIAct["UI Actions<br/>(dialogs, messages)"]
    Action --> QuestAct["Quest Actions<br/>(spawning, events)"]
```

**Diagram: Component Type Hierarchy**

The parser dynamically discovers all component types at startup using reflection [GBFRDataTools.FSM/FSMParser.cs:61-68]():

```
ComponentNameToType dictionary populated with:
- All classes inheriting from BehaviorTreeComponent
- Used for JSON deserialization based on property name
```

**Example component types:**
- `EmLinkTimeCondition`: Checks if enemy link time is active [GBFRDataTools.FSM/Components/Conditions/AI/Enemy/EmLinkTimeCondition.cs:14-18]()
- `ShotAttackAction`: Creates hitbox for projectile attacks [GBFRDataTools.FSM/Components/Actions/Battle/ShotAttackAction.cs:18-193]()
- `BeginSection`: Starts a new quest phase section [GBFRDataTools.FSM/Components/Actions/Quest/BeginSection.cs:15-95]()

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:60-68](), [GBFRDataTools.FSM/Components/Conditions/AI/Enemy/EmLinkTimeCondition.cs:14-18](), [GBFRDataTools.FSM/Components/Actions/Battle/ShotAttackAction.cs:18-193]()

## Parsing Pipeline

```mermaid
graph LR
    MSG[".msg file<br/>(JSON/MessagePack)"]
    Parser["FSMParser.Parse()"]
    Layers["Parse layers<br/>(layerNo)"]
    Nodes["Parse nodes<br/>(FSMNode)"]
    Trans["Parse transitions<br/>(Transition)"]
    Comps["Parse components<br/>(dynamic type lookup)"]
    Link["Link components<br/>to nodes/transitions"]
    Tree["Build hierarchical tree<br/>(BuildTree)"]
    Memory["In-memory FSM structure"]
    
    MSG --> Parser
    Parser --> Layers
    Parser --> Nodes
    Parser --> Trans
    Parser --> Comps
    Parser --> Link
    Parser --> Tree
    Tree --> Memory
```

**Diagram: FSM Parsing Process Flow**

The parsing process follows these steps:

1. **Format Detection**: Determine if input is MessagePack or JSON [GBFRDataTools.FSM/FSMParser.cs:77-86]()
2. **Layer Parsing**: Read `layerNo` elements to establish layer structure [GBFRDataTools.FSM/FSMParser.cs:101-122]()
3. **Node Parsing**: Deserialize `FSMNode` objects into layer lists [GBFRDataTools.FSM/FSMParser.cs:123-142]()
4. **Transition Parsing**: Deserialize `Transition` objects and attach to nodes [GBFRDataTools.FSM/FSMParser.cs:144-158]()
5. **Component Parsing**: Dynamically deserialize components by name [GBFRDataTools.FSM/FSMParser.cs:280-330]()
6. **Component Linking**: Resolve GUID references between transitions and conditions [GBFRDataTools.FSM/FSMParser.cs:336-370]()
7. **Tree Building**: Construct hierarchical node tree [GBFRDataTools.FSM/FSMParser.cs:373-380](), [GBFRDataTools.FSM/FSMParser.cs:386-417]()

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:77-417]()

## Serialization

The `FSMSerializer` class [GBFRDataTools.FSM/FSMBuilder.cs:18-95]() handles writing FSM structures back to JSON format:

```
WriteJson(Stream stream):
1. Write EditorSettings
2. Iterate through layers and write nodes
3. Write transitions for each node
4. Collect and write all components
```

The serialization order is critical to maintain compatibility with the game's parser:
- `layerNo` precedes all nodes in that layer
- `FSMNode` precedes its transitions
- `Transition` entries separate regular and override transitions
- Components are written after all nodes and transitions

**Sources:** [GBFRDataTools.FSM/FSMBuilder.cs:18-95]()

## FSM Execution Model

The game navigates FSM trees using a caching mechanism implemented in `FSMNode.ExecuteNode()` [GBFRDataTools.FSM/Entities/FSMNode.cs:127-212]():

**Regular Transitions:**
- Evaluated once when first encountered
- Result cached in `SelectedNode` [GBFRDataTools.FSM/Entities/FSMNode.cs:78]()
- Game reuses cached selection on subsequent frames

**Override Transitions:**
- Always re-evaluated every frame
- Used to interrupt current execution flow
- Checked before continuing to cached node [GBFRDataTools.FSM/Entities/FSMNode.cs:138-147]()

This two-tier system allows efficient navigation of large behavior trees while still supporting interrupt-based gameplay mechanics.

**Sources:** [GBFRDataTools.FSM/Entities/FSMNode.cs:127-212](), [GBFRDataTools.FSM/Entities/FSMNode.cs:64-74]()

## Editor Support

The FSM system includes optional metadata for third-party visual editors:

| Property | Location | Purpose |
|----------|----------|---------|
| `EditorSettings` | `FSMParser` / `FSMState` | Global editor configuration [GBFRDataTools.FSM/FSMParser.cs:58]() |
| `Name` | `FSMNode` | Human-readable node labels [GBFRDataTools.FSM/Entities/FSMNode.cs:91]() |
| `BoundaryBox` | `FSMNode` | Visual positioning in editor [GBFRDataTools.FSM/Entities/FSMNode.cs:105]() |
| `EndNodeName` | `Transition` | Label for implicit end states [GBFRDataTools.FSM/Entities/Transition.cs:62]() |

These properties are ignored by the game but preserved during round-trip conversion, enabling external tools to maintain visual layouts.

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:58](), [GBFRDataTools.FSM/Entities/FSMNode.cs:87-112](), [GBFRDataTools.FSM/Entities/Transition.cs:58-69]()

## Dependencies and Integration

The FSM project depends on:

| Dependency | Purpose |
|------------|---------|
| `GBFRDataTools.Entities` | Game entity enumerations and data models [GBFRDataTools.FSM/GBFRDataTools.FSM.csproj:17]() |
| `MessagePack` | Binary serialization format support [GBFRDataTools.FSM/GBFRDataTools.FSM.csproj:11]() |
| `bodong.PropertyModels` | Property binding support [GBFRDataTools.FSM/GBFRDataTools.FSM.csproj:10]() |
| `System.IO.Hashing` | XXHash for name/node hashing [GBFRDataTools.FSM/GBFRDataTools.FSM.csproj:13]() |

The system also includes data files for name resolution:
- `generic_node_names.txt`: Common node name patterns [GBFRDataTools.FSM/GBFRDataTools.FSM.csproj:21-23]()
- `node_names.txt`: Specific node name mappings [GBFRDataTools.FSM/GBFRDataTools.FSM.csproj:24-26]()

**Sources:** [GBFRDataTools.FSM/GBFRDataTools.FSM.csproj:1-33]()

## Advanced Features

### Base FSM Inheritance

The parser includes partial support for FSM inheritance (not fully implemented):
- `className`: Specifies base FSM class [GBFRDataTools.FSM/FSMParser.cs:162-169]()
- `fsmName`: Loads base FSM definition [GBFRDataTools.FSM/FSMParser.cs:172-179]()
- `EnableBaseTransition`: Imports transitions from base [GBFRDataTools.FSM/FSMParser.cs:224-261]()
- `EnableBaseAllTransition`: Imports all transitions for a node [GBFRDataTools.FSM/FSMParser.cs:206-222]()
- `EnableFalseComponent`: Imports components by GUID [GBFRDataTools.FSM/FSMParser.cs:263-277]()

These features log warnings when encountered, as full inheritance support is not yet implemented.

**Sources:** [GBFRDataTools.FSM/FSMParser.cs:161-277]()

### Operator Enumerations

The system defines multiple operator types for condition comparisons [GBFRDataTools.FSM/Components/Conditions/Enums.cs:11-134]():

- `BlackBoardFloatOperatorType`: `<`, `<=`, `==`, `>`, `>=`
- `BlackBoardIntOperatorType`: `==`, `<`, `<=`, `>`, `>=`
- `EmAILevelConditionOperatorType`: Similar comparison operators
- Various other domain-specific comparison types

These enable flexible condition evaluation in transitions.

**Sources:** [GBFRDataTools.FSM/Components/Conditions/Enums.cs:11-134]()

---

