<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 5 Action System · fetched 2026-11-13 -->

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/action/action.py](forge/blade/action/action.py)
- [forge/blade/action/tree.py](forge/blade/action/tree.py)

</details>



The Action System defines how entities perform actions within the Neural MMO simulation world. This system provides a hierarchical framework for organizing all possible entity behaviors, from basic movement and combat to complex economic interactions and skill-based activities. 

For detailed information about the action hierarchy and argument handling, see [Action Framework](#5.1). For specific action implementations and their mechanics, see [Action Implementation](#5.2).

## System Architecture

The Action System is built around two core components: action class definitions that specify available behaviors, and an action tree structure that organizes these actions hierarchically with parameterized arguments.

### Action System Structure

```mermaid
graph TB
    subgraph "Action Definitions"
        ActionPy["action.py<br/>Action Classes"]
        Pass["Pass"]
        Move["Move"] 
        Attack["Attack"]
        Melee["Melee"]
        Range["Range"]
        Mage["Mage"]
        Exchange["Exchange"]
        Buy["Buy"]
        Sell["Sell"]
    end
    
    subgraph "Action Tree Framework"
        TreePy["tree.py<br/>Action Tree System"]
        ActionTree["ActionTree"]
        ActionNode["ActionNode"]
        ActionLeaf["ActionLeaf"]
    end
    
    subgraph "Argument System"
        Args["Args"]
        SetArgs["SetArgs"]
        DiscreteArgs["DiscreteArgs"]
        EmptyArgs["EmptyArgs"]
    end
    
    ActionPy --> Pass
    ActionPy --> Move
    ActionPy --> Attack
    Attack --> Melee
    Attack --> Range
    Attack --> Mage
    ActionPy --> Exchange
    Exchange --> Buy
    Exchange --> Sell
    
    TreePy --> ActionTree
    TreePy --> ActionNode
    TreePy --> ActionLeaf
    TreePy --> Args
    Args --> SetArgs
    Args --> DiscreteArgs
    Args --> EmptyArgs
    
    ActionTree --> ActionNode
    ActionNode --> ActionLeaf
    ActionLeaf --> Args
```

Sources: [forge/blade/action/action.py:1-57](), [forge/blade/action/tree.py:1-71]()

## Action Categories

The action system organizes entity behaviors into several distinct categories, each serving different aspects of gameplay and simulation.

| Category | Actions | Purpose |
|----------|---------|---------|
| Basic | `Pass`, `Move` | Fundamental entity behaviors |
| Combat | `Attack`, `Melee`, `Range`, `Mage` | Player vs player and PvE combat |
| Skills | `Skill`, `Harvest`, `Fish`, `Mine` | Resource gathering and skill progression |
| Crafting | `Process`, `Cook`, `Smith` | Item creation and enhancement |
| Economy | `Exchange`, `Buy`, `Sell`, `CancelOffer` | Market interactions |
| Social | `Message`, `Reproduce` | Communication and population dynamics |

Sources: [forge/blade/action/action.py:1-57]()

### Action Hierarchy

The action classes follow an inheritance structure where specialized actions extend base action types:

```mermaid
graph TD
    Attack["Attack<br/>Base Combat Action"]
    Melee["Melee<br/>Close Combat"]
    Range["Range<br/>Ranged Combat"] 
    Mage["Mage<br/>Magic Combat"]
    
    Exchange["Exchange<br/>Base Market Action"]
    Buy["Buy<br/>Purchase Items"]
    Sell["Sell<br/>List Items"]
    CancelOffer["CancelOffer<br/>Remove Listings"]
    
    Attack --> Melee
    Attack --> Range
    Attack --> Mage
    
    Exchange --> Buy
    Exchange --> Sell
    Exchange --> CancelOffer
```

Sources: [forge/blade/action/action.py:10-20](), [forge/blade/action/action.py:43-53]()

## Action Tree Framework

The `ActionTree` class provides the runtime structure for organizing and selecting actions for entities. It manages the hierarchical relationships between actions and their required arguments.

### ActionTree Components

```mermaid
graph LR
    subgraph "Tree Structure"
        ActionTree["ActionTree<br/>Main Controller"]
        ActionNode["ActionNode<br/>Branch Nodes"]
        ActionLeaf["ActionLeaf<br/>Executable Actions"]
    end
    
    subgraph "Tree Methods"
        Edges["edges()<br/>Get Available Actions"]
        Flat["flat()<br/>Flatten to Action-Arg Pairs"]
        Rand["rand()<br/>Random Action Selection"]
    end
    
    subgraph "Entity Integration"
        World["world<br/>Game State"]
        Entity["entity<br/>Acting Entity"]
        Root["root<br/>Action Root Node"]
    end
    
    ActionTree --> ActionNode
    ActionNode --> ActionLeaf
    ActionTree --> Edges
    ActionTree --> Flat
    ActionTree --> Rand
    ActionTree --> World
    ActionTree --> Entity
    ActionTree --> Root
```

Sources: [forge/blade/action/tree.py:41-71]()

## Argument System

Actions in Neural MMO are parameterized through a flexible argument system that supports different types of action parameters.

### Argument Types

| Argument Type | Properties | Use Case |
|---------------|------------|----------|
| `Args` | Base argument class | Simple parameter passing |
| `SetArgs` | Collection of values | Multiple target selection |
| `DiscreteArgs` | Discrete choice set | Categorical selections |
| `EmptyArgs` | No parameters | Actions requiring no input |

The argument system provides type checking and validation through boolean flags:

```mermaid
graph TD
    Args["Args<br/>Base Class"]
    Properties["isEmpty: False<br/>isSet: False<br/>isDiscrete: False"]
    
    SetArgs["SetArgs<br/>Collection Type"]
    SetProperties["isSet: True<br/>setValue: set()<br/>add(), toList(), empty"]
    
    DiscreteArgs["DiscreteArgs<br/>Choice Type"] 
    DiscreteProperties["isDiscrete: True<br/>Inherits from SetArgs"]
    
    EmptyArgs["EmptyArgs<br/>No Parameters"]
    EmptyProperties["isEmpty: True<br/>Used for parameterless actions"]
    
    Args --> Properties
    SetArgs --> SetProperties
    DiscreteArgs --> DiscreteProperties
    EmptyArgs --> EmptyProperties
```

Sources: [forge/blade/action/tree.py:10-40]()

## Action Execution Flow

Entities interact with the action system through the `ActionTree` which provides available actions based on current world state and entity capabilities.

### Action Selection Process

```mermaid
sequenceDiagram
    participant Entity
    participant ActionTree
    participant ActionNode
    participant ActionLeaf
    participant World
    
    Entity->>ActionTree: Request available actions
    ActionTree->>ActionNode: edges(world, entity)
    ActionNode->>World: Check action availability
    ActionNode->>ActionTree: Return valid actions
    ActionTree->>ActionLeaf: Get action arguments
    ActionLeaf->>Entity: Return action-argument pairs
    Entity->>ActionLeaf: Execute selected action
    ActionLeaf->>World: Apply action effects
```

The `ActionTree` class provides several methods for action selection:
- `flat()`: Returns all valid action-argument combinations as a flattened list
- `rand()`: Selects a random valid action-argument pair
- `actionArgPair()`: Validates and formats the selected action and arguments

Sources: [forge/blade/action/tree.py:50-70]()

## Integration with Game Systems

The Action System serves as the interface between entity decision-making and world state changes. Actions are executed through the `ActionLeaf.__call__()` method which receives world state, the acting entity, and any required arguments.

This system integrates with:
- **Entity System**: Entities use `ActionTree` to determine available actions
- **World Representation**: Actions modify tile-based world state  
- **Item System**: Actions like `Buy`, `Sell`, and crafting actions interact with items
- **Combat System**: `Attack` subclasses implement different combat mechanics

Sources: [forge/blade/action/tree.py:5-9](), [forge/blade/action/tree.py:41-44]()

---

