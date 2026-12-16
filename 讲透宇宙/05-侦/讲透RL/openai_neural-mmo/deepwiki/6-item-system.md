<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 6 Item System · fetched 2026-11-13 -->

# Item System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/item/__init__.py](forge/blade/item/__init__.py)
- [forge/blade/item/armor.py](forge/blade/item/armor.py)
- [forge/blade/item/food.py](forge/blade/item/food.py)

</details>



The Item System provides the equipment and consumable mechanics for Neural MMO, enabling entities to craft, equip, and use various items to enhance their capabilities. This system manages item creation, skill requirements, level gating, and the effects items provide to entities.

For information about specific item categories and their properties, see [Item Types and Properties](#6.1). For details on how items are dynamically loaded and integrated with the skill system, see [Item Management and Hooks](#6.2).

## Overview

The item system is built around a hierarchical class structure where all items inherit from a base `Item` class and are categorized into functional types like armor and food. Each item type provides specific benefits to entities and integrates with the skill system for creation and usage requirements.

## Item System Architecture

```mermaid
graph TD
    Item["Item (Base Class)"]
    
    subgraph "Item Categories"
        Armor["Armor"]
        Food["Food"]
    end
    
    subgraph "Armor Types"
        Base["Base"]
        Copper["Copper"]
        Tin["Tin"]
        Iron["Iron"]
    end
    
    subgraph "Food Types"
        Ration["Ration"]
        Shrimp["Shrimp"]
        Sardine["Sardine"]
        Herring["Herring"]
        Chicken["Chicken"]
        Goblin["Goblin"]
    end
    
    subgraph "Skill Integration"
        Smithing["skill.Smithing"]
        Defense["skill.Defense"]
        Cooking["skill.Cooking"]
        Constitution["skill.Constitution"]
    end
    
    subgraph "Recipe System"
        Recipe["systems.Recipe"]
        OreCopper["ore.Copper"]
        OreTin["ore.Tin"]
        OreIron["ore.Iron"]
    end
    
    Item --> Armor
    Item --> Food
    
    Armor --> Base
    Armor --> Copper
    Armor --> Tin
    Armor --> Iron
    
    Food --> Ration
    Food --> Shrimp
    Food --> Sardine
    Food --> Herring
    Food --> Chicken
    Food --> Goblin
    
    Armor --> Smithing
    Armor --> Defense
    Food --> Cooking
    Food --> Constitution
    
    Copper --> Recipe
    Tin --> Recipe
    Iron --> Recipe
    
    Recipe --> OreCopper
    Recipe --> OreTin
    Recipe --> OreIron
```

Sources: [forge/blade/item/armor.py:1-38](), [forge/blade/item/food.py:1-43]()

## Item Properties and Attributes

Items in Neural MMO are defined by several key properties that determine their behavior and requirements:

| Property | Purpose | Example |
|----------|---------|---------|
| `createSkill` | Skill required to craft the item | `skill.Smithing` for armor |
| `useSkill` | Skill associated with item usage | `skill.Defense` for armor |
| `createLevel` | Minimum level required to craft | `10` for Iron armor |
| `useLevel` | Minimum level required to use | `10` for Iron armor |
| `exp` | Experience gained when crafting | `120` for Iron armor |
| `alwaysSucceeds` | Whether crafting always succeeds | `True` for armor |
| `oreReq` | Amount of ore required for crafting | `4` for all armor |
| `defense` | Defense value provided by armor | `105` for Iron armor |
| `heal` | Health restoration provided by food | `5` for Herring |
| `recipe` | Recipe specification for crafting | `Recipe(ore.Iron, 4)` |

Sources: [forge/blade/item/armor.py:6-38](), [forge/blade/item/food.py:4-43]()

## Skill System Integration

```mermaid
graph LR
    subgraph "Creation Skills"
        Smithing["skill.Smithing"]
        Cooking["skill.Cooking"]
    end
    
    subgraph "Usage Skills"
        Defense["skill.Defense"]
        Constitution["skill.Constitution"]
    end
    
    subgraph "Item Categories"
        ArmorItems["Armor Items"]
        FoodItems["Food Items"]
    end
    
    Smithing --> ArmorItems
    Cooking --> FoodItems
    ArmorItems --> Defense
    FoodItems --> Constitution
    
    ArmorItems -.-> "defense bonus"
    FoodItems -.-> "health restoration"
```

Sources: [forge/blade/item/armor.py:7-8](), [forge/blade/item/food.py:5-6]()

The item system integrates with Neural MMO's skill system through two key relationships:

- **Creation Skills**: Determine which skill is required and gains experience when crafting an item
- **Usage Skills**: Determine which skill governs the effectiveness of using an item

## Item Progression and Tiers

Items follow a tiered progression system based on level requirements and material quality:

### Armor Progression

| Tier | Material | Create Level | Use Level | Defense | Experience |
|------|----------|--------------|-----------|---------|------------|
| Base | None | N/A | 1 | 0 | N/A |
| Tier 1 | Copper | 1 | 1 | 55 | 40 |
| Tier 2 | Tin | 5 | 5 | 90 | 80 |
| Tier 3 | Iron | 10 | 10 | 105 | 120 |

### Food Progression

| Type | Create Level | Use Level | Heal Value | Experience |
|------|--------------|-----------|------------|------------|
| Ration | N/A | 1 | 1 | 0 |
| Shrimp | 1 | 1 | 2 | 10 |
| Chicken | 1 | 1 | 3 | 10 |
| Sardine | 5 | 5 | 3 | 20 |
| Goblin | 1 | 5 | 5 | 10 |
| Herring | 10 | 10 | 5 | 30 |

Sources: [forge/blade/item/armor.py:13-38](), [forge/blade/item/food.py:9-43]()

## Recipe and Crafting System

The crafting system uses a recipe-based approach for creating items, particularly armor:

```mermaid
graph TD
    subgraph "Ore Resources"
        OreCopper["ore.Copper"]
        OreTin["ore.Tin"]
        OreIron["ore.Iron"]
    end
    
    subgraph "Recipe System"
        Recipe["systems.Recipe"]
        OreReq["oreReq = 4"]
    end
    
    subgraph "Crafted Armor"
        CopperArmor["Copper Armor"]
        TinArmor["Tin Armor"]
        IronArmor["Iron Armor"]
    end
    
    OreCopper --> Recipe
    OreTin --> Recipe
    OreIron --> Recipe
    
    Recipe --> OreReq
    OreReq --> CopperArmor
    OreReq --> TinArmor
    OreReq --> IronArmor
```

Sources: [forge/blade/item/armor.py:10-36]()

Each armor type requires a specific ore and a fixed amount (4 units) as defined by the `oreReq` property. The `systems.Recipe` class manages the relationship between required materials and the crafted output.

---

