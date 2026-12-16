<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 7 AI System · fetched 2026-11-12 -->

# AI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/mods/public/simulation/ai/common-api/entity.js
- binaries/data/mods/public/simulation/ai/common-api/entitycollection.js
- binaries/data/mods/public/simulation/ai/common-api/filters.js
- binaries/data/mods/public/simulation/ai/common-api/gamestate.js
- binaries/data/mods/public/simulation/ai/common-api/map-module.js
- binaries/data/mods/public/simulation/ai/common-api/shared.js
- binaries/data/mods/public/simulation/ai/common-api/terrain-analysis.js
- binaries/data/mods/public/simulation/ai/petra/_petrabot.js
- binaries/data/mods/public/simulation/ai/petra/attackManager.js
- binaries/data/mods/public/simulation/ai/petra/attackPlan.js
- binaries/data/mods/public/simulation/ai/petra/baseManager.js
- binaries/data/mods/public/simulation/ai/petra/chatHelper.js
- binaries/data/mods/public/simulation/ai/petra/config.js
- binaries/data/mods/public/simulation/ai/petra/defenseArmy.js
- binaries/data/mods/public/simulation/ai/petra/defenseManager.js
- binaries/data/mods/public/simulation/ai/petra/diplomacyManager.js
- binaries/data/mods/public/simulation/ai/petra/entityExtend.js
- binaries/data/mods/public/simulation/ai/petra/garrisonManager.js
- binaries/data/mods/public/simulation/ai/petra/headquarters.js
- binaries/data/mods/public/simulation/ai/petra/mapModule.js
- binaries/data/mods/public/simulation/ai/petra/navalManager.js
- binaries/data/mods/public/simulation/ai/petra/queueManager.js
- binaries/data/mods/public/simulation/ai/petra/queueplanBuilding.js
- binaries/data/mods/public/simulation/ai/petra/startingStrategy.js
- binaries/data/mods/public/simulation/ai/petra/tradeManager.js
- binaries/data/mods/public/simulation/ai/petra/transportPlan.js
- binaries/data/mods/public/simulation/ai/petra/worker.js
- binaries/data/mods/public/simulation/components/AIInterface.js
- binaries/data/mods/public/simulation/components/AIProxy.js

</details>



The AI System in 0 A.D. is built around the PETRA (Practical Evolutionary Tactical Real-time Agent) architecture. This system controls computer players, making decisions about resource gathering, base building, military management, diplomacy, and other aspects of gameplay. This document explains the architecture and key components of the PETRA AI system.

For documentation on adding or modifying AI behavior, see [Configuration and Scripting](#8).

## System Overview

The PETRA AI is a modular system composed of specialized managers coordinated by a central Headquarters (HQ). Each manager is responsible for a specific aspect of gameplay, such as resource gathering, military operations, or diplomatic relations. The AI uses an event-based architecture to respond to changes in the game state and makes decisions based on the current situation and its configured personality traits.

```mermaid
graph TD
    subgraph "PETRA System Architecture"
        PetraBot["PETRA Bot"] --> HQ["Headquarters (HQ)"]
        
        HQ --> BasesManager["Bases Manager"]
        HQ --> AttackManager["Attack Manager"]
        HQ --> DefenseManager["Defense Manager"]
        HQ --> NavalManager["Naval Manager"]
        HQ --> TradeManager["Trade Manager"]
        HQ --> BuildManager["Build Manager"]
        HQ --> GarrisonManager["Garrison Manager"]
        HQ --> DiplomacyManager["Diplomacy Manager"]
        HQ --> ResearchManager["Research Manager"]
        HQ --> VictoryManager["Victory Manager"]
        HQ --> QueueManager["Queue Manager"]
        
        BasesManager --> BaseManager1["Base Manager 1"]
        BasesManager --> BaseManager2["Base Manager 2"]
        BasesManager --- BaseManagerN["Base Manager n"]
        
        AttackManager --> AttackPlan1["Attack Plan 1"]
        AttackManager --> AttackPlan2["Attack Plan 2"]
        AttackManager --- AttackPlanN["Attack Plan n"]
        
        DefenseManager --> DefenseArmy1["Defense Army 1"]
        DefenseManager --> DefenseArmy2["Defense Army 2"]
        DefenseManager --- DefenseArmyN["Defense Army n"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/petra/_petrabot.js]()
- [binaries/data/mods/public/simulation/ai/petra/headquarters.js:1-52]()
- [binaries/data/mods/public/simulation/ai/petra/config.js:1-20]()

## Key Components

### Headquarters (HQ)

The Headquarters serves as the central coordinator for the entire AI system. It initializes and manages all the specialized managers, analyzes the game state, and makes high-level strategic decisions. HQ maintains a global view of the game and coordinates actions between different managers.

Key responsibilities:
- Initializing and updating all managers
- Analyzing the game state and terrain
- Making strategic decisions about expansion, attacks, and resource allocation
- Coordinating between different managers

```mermaid
graph TD
    subgraph "HQ Initialization"
        Init["HQ.init()"] --> Territory["Analyze Territory"]
        Init --> RegionAnalysis["Region Analysis"]
        Init --> InitManagers["Initialize Managers"]
        
        InitManagers --> InitAttackManager["Initialize Attack Manager"]
        InitManagers --> InitBaseManager["Initialize Bases Manager"]
        InitManagers --> InitNavalManager["Initialize Naval Manager"]
        InitManagers --> InitTradeManager["Initialize Trade Manager"]
        InitManagers --> InitDiplomacyManager["Initialize Diplomacy Manager"]
        
        Territory --> UpdateTerritories["Update Territories"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/petra/headquarters.js:37-71]()
- [binaries/data/mods/public/simulation/ai/petra/startingStrategy.js:6-45]()

### Attack Manager

The Attack Manager plans and executes offensive military operations. It maintains different types of attack plans (rush, raid, default, huge attack) and decides when to launch attacks based on available resources, military strength, and strategic considerations.

Key features:
- Maintains different types of attack plans
- Decides which enemies to target
- Assigns units to attacks
- Executes and updates attack plans
- Responds to ally attack requests

```mermaid
graph TD
    subgraph "Attack Manager System"
        AttackManager["Attack Manager"] --> AttackPlans["Attack Plans"]
        AttackPlans --> RushAttacks["Rush Attacks"]
        AttackPlans --> RaidAttacks["Raid Attacks"] 
        AttackPlans --> DefaultAttacks["Default Attacks"]
        AttackPlans --> HugeAttacks["Huge Attacks"]
        
        AttackManager --> BombingAttacks["Bombing Attacks"]
        AttackManager --> UpdateAttacks["Update Attacks"]
        
        UpdateAttacks --> UpdatePreparation["Update Preparation"]
        UpdateAttacks --> UpdateExecution["Update Execution"]
        
        AttackPlan["Attack Plan"] --> State["State (unexecuted/completing/arrived)"]
        AttackPlan --> UnitCollection["Unit Collection"]
        AttackPlan --> TargetSelection["Target Selection"]
        AttackPlan --> BuildOrders["Build Orders"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/petra/attackManager.js:1-30]()
- [binaries/data/mods/public/simulation/ai/petra/attackPlan.js:1-70]()
- [binaries/data/mods/public/simulation/ai/petra/attackPlan.js:229-248]()

### Defense Manager

The Defense Manager protects the AI's territory and responds to enemy incursions. It creates defensive armies, assigns defenders based on threat level, and coordinates with the Attack Manager for counterattacks.

Key features:
- Tracks enemy units and armies in AI territory
- Creates defensive armies to counter threats
- Assigns defenders based on importance of what's being defended
- Protects strategic resources and structures
- Coordinates with the Attack Manager for possible counterattacks

Sources:
- [binaries/data/mods/public/simulation/ai/petra/defenseManager.js:1-66]()
- [binaries/data/mods/public/simulation/ai/petra/defenseArmy.js]()

### Bases Manager & Base Manager

The Bases Manager manages multiple bases across the map, while each Base Manager manages a single base, handling resource gathering, worker assignment, and building construction within that base.

Key features:
- Resource gathering and management
- Worker assignment and task prioritization
- Building placement and construction
- Dropsite placement optimization
- Territory control and expansion

```mermaid
graph TD
    subgraph "Base Management System"
        BasesManager["Bases Manager"] --> BaseManager1["Base Manager 1"]
        BasesManager --> BaseManager2["Base Manager 2"]
        BasesManager --> BaseManagerN["Base Manager n"]
        
        BaseManager["Base Manager"] --> Workers["Workers Collection"]
        BaseManager --> Buildings["Buildings Collection"]
        BaseManager --> Dropsites["Dropsite Supplies"]
        
        Workers --> WorkersByRole["Workers by Role"]
        Workers --> WorkersBySubrole["Workers by Subrole"]
        
        WorkersByRole --> RoleWorker["Worker Role"]
        WorkersByRole --> RoleAttack["Attack Role"]
        WorkersByRole --> RoleTrader["Trader Role"]
        
        WorkersBySubrole --> SubroleGatherer["Gatherer Subrole"]
        WorkersBySubrole --> SubroleBuilder["Builder Subrole"]
        WorkersBySubrole --> SubroleHunter["Hunter Subrole"]
        WorkersBySubrole --> SubroleFisher["Fisher Subrole"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/petra/baseManager.js:1-35]()
- [binaries/data/mods/public/simulation/ai/petra/worker.js:1-28]()

### Naval Manager

The Naval Manager handles all naval operations, including ship building, naval combat, and transportation over water. It keeps track of sea regions, maintains different types of ships, and coordinates with other managers for amphibious operations.

Key features:
- Manages different types of ships (war ships, transport ships, fishing ships)
- Handles transportation of units over water
- Maintains information about sea regions and landing zones
- Coordinates with Attack Manager for naval attacks
- Manages fishing operations

```mermaid
graph TD
    subgraph "Naval Management System"
        NavalManager["Naval Manager"] --> Ships["Ships Collection"]
        Ships --> TransportShips["Transport Ships"]
        Ships --> WarShips["War Ships"]
        Ships --> FishShips["Fishing Ships"]
        
        NavalManager --> TransportPlans["Transport Plans"]
        NavalManager --> SeaRegions["Sea Regions"]
        NavalManager --> LandingZones["Landing Zones"]
        
        TransportPlan["Transport Plan"] --> Units["Units to Transport"]
        TransportPlan --> StartIndex["Start Index"]
        TransportPlan --> EndIndex["End Index"]
        TransportPlan --> State["State (boarding/sailing/landing)"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/petra/navalManager.js:1-34]()
- [binaries/data/mods/public/simulation/ai/petra/transportPlan.js:1-22]()

### Trade Manager

The Trade Manager handles all trade-related activities, including establishing and maintaining trade routes, assigning traders, and evaluating the profitability of different routes.

Key features:
- Evaluates potential trade routes
- Assigns traders to optimal routes
- Monitors trade profitability
- Constructs markets at strategic locations
- Coordinates with Naval Manager for overseas trade

Sources:
- [binaries/data/mods/public/simulation/ai/petra/tradeManager.js:1-33]()

### Garrison Manager

The Garrison Manager handles units garrisoned in buildings for various purposes, such as protection, healing, transport, or to prevent decay of captured structures.

Key features:
- Tracks garrison holders and garrisoned units
- Manages different types of garrisoning (protection, transport, decay prevention)
- Coordinates with Defense Manager for unit protection
- Handles emergency garrisoning during attacks

Sources:
- [binaries/data/mods/public/simulation/ai/petra/garrisonManager.js:1-21]()

### Diplomacy Manager

The Diplomacy Manager handles all diplomatic relationships with other players, including alliances, tributes, and diplomacy requests.

Key features:
- Evaluates and responds to diplomacy requests
- Manages tribute exchanges
- Updates cooperative traits based on ally behavior
- Sends diplomacy requests to other players
- Handles "Last Man Standing" diplomacy strategy

Sources:
- [binaries/data/mods/public/simulation/ai/petra/diplomacyManager.js]()

### Queue Manager

The Queue Manager distributes resources between different construction and training queues based on priority and need. It ensures that resources are allocated efficiently to support the AI's strategy.

Key features:
- Manages resource allocation between different queues
- Prioritizes critical needs during resource shortages
- Balances economic, military, and technological development
- Adjusts priorities based on game phase and strategy

Sources:
- [binaries/data/mods/public/simulation/ai/petra/queueManager.js]()

## Worker System

Workers are the backbone of the AI's economy. The Worker system manages the assignment of tasks to worker units, tracking their roles, subroles, and current activities.

```mermaid
graph TD
    subgraph "Worker Role System"
        Worker["Worker Class"] --> Roles["Roles"]
        Worker --> Subroles["Subroles"]
        Worker --> Tasks["Task Methods"]
        
        Roles --> RoleWorker["ROLE_WORKER"]
        Roles --> RoleAttack["ROLE_ATTACK"] 
        Roles --> RoleTrader["ROLE_TRADER"]
        Roles --> RoleCriticalGuard["ROLE_CRITICAL_ENT_GUARD"]
        Roles --> RoleCriticalHealer["ROLE_CRITICAL_ENT_HEALER"]
        
        Subroles --> SubroleIdle["SUBROLE_IDLE"]
        Subroles --> SubroleGatherer["SUBROLE_GATHERER"]
        Subroles --> SubroleBuilder["SUBROLE_BUILDER"]
        Subroles --> SubroleHunter["SUBROLE_HUNTER"]
        Subroles --> SubroleFisher["SUBROLE_FISHER"]
        Subroles --> SubroleDefender["SUBROLE_DEFENDER"]
        
        Tasks --> StartGathering["startGathering()"]
        Tasks --> StartBuilding["startBuilding()"]
        Tasks --> StartHunting["startHunting()"]
        Tasks --> StartFishing["startFishing()"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/petra/worker.js:1-28]()
- [binaries/data/mods/public/simulation/ai/petra/baseManager.js:539-607]()

## Attack Planning System

Attack plans are central to the AI's military strategy. The Attack Plan system manages the preparation, execution, and updating of different types of attacks.

```mermaid
graph TD
    subgraph "Attack Planning System"
        AttackPlan["Attack Plan"] --> Types["Attack Types"]
        AttackPlan --> States["Attack States"]
        AttackPlan --> Preparation["Preparation"]
        AttackPlan --> Execution["Execution"]
        
        Types --> TypeRush["TYPE_RUSH"]
        Types --> TypeRaid["TYPE_RAID"]
        Types --> TypeDefault["TYPE_DEFAULT"]
        Types --> TypeHuge["TYPE_HUGE_ATTACK"]
        
        States --> StateUnexecuted["STATE_UNEXECUTED"]
        States --> StateCompleting["STATE_COMPLETING"]
        States --> StateArrived["STATE_ARRIVED"]
        
        Preparation --> TrainUnits["Train Units"]
        Preparation --> AssignUnits["Assign Units"]
        Preparation --> ChooseTarget["Choose Target"]
        
        Execution --> TransportUnits["Transport Units"]
        Execution --> AssembleArmy["Assemble Army"]
        Execution --> MoveToTarget["Move To Target"]
        Execution --> AttackTarget["Attack Target"]
    end
```

Key aspects of the Attack Planning system:
- Different attack types with varying unit compositions and strategies
- State-based progression from preparation to execution
- Target selection based on strategic importance
- Unit training and assignment specifically for attacks
- Integration with Naval Manager for amphibious operations

Sources:
- [binaries/data/mods/public/simulation/ai/petra/attackPlan.js:1-70]()
- [binaries/data/mods/public/simulation/ai/petra/attackPlan.js:229-248]()
- [binaries/data/mods/public/simulation/ai/petra/attackManager.js:132-184]()

## Transport System

The Transport system enables the AI to move units across water, managed by the Naval Manager through Transport Plans.

```mermaid
graph TD
    subgraph "Transport System"
        NavalManager["Naval Manager"] --> TransportPlans["Transport Plans"]
        
        TransportPlan["Transport Plan"] --> States["States"]
        TransportPlan --> Methods["Methods"]
        
        States --> StateBoarding["BOARDING"]
        States --> StateSailing["SAILING"]
        States --> StateLanding["LANDING"]
        
        Methods --> Update["update()"]
        Methods --> GetProgress["getProgress()"]
        Methods --> AddUnit["addUnit()"]
        Methods --> RemoveUnit["removeUnit()"]
        
        Update --> UpdateBoarding["Update Boarding"]
        Update --> UpdateSailing["Update Sailing"]
        Update --> UpdateLanding["Update Landing"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/petra/transportPlan.js:1-75]()
- [binaries/data/mods/public/simulation/ai/petra/navalManager.js:237-253]()

## Defense System

The Defense system protects the AI's territory from enemy incursions through Defense Armies managed by the Defense Manager.

```mermaid
graph TD
    subgraph "Defense System"
        DefenseManager["Defense Manager"] --> DefenseArmies["Defense Armies"]
        DefenseManager --> TargetList["Target List"]
        DefenseManager --> AttackingArmies["Attacking Armies"]
        
        DefenseArmy["Defense Army"] --> ArmyTypes["Army Types"]
        DefenseArmy --> ArmyMethods["Methods"]
        
        ArmyTypes --> TypeDefault["default"]
        ArmyTypes --> TypeCapturing["capturing"]
        
        ArmyMethods --> Update["update()"]
        ArmyMethods --> NeedsDefenders["needsDefenders()"]
        ArmyMethods --> Merge["merge()"]
        ArmyMethods --> Recalculate["recalculatePosition()"]
        
        DefenseManager --> CheckEnemyUnits["checkEnemyUnits()"]
        DefenseManager --> CheckEnemyArmies["checkEnemyArmies()"]
        DefenseManager --> AssignDefenders["assignDefenders()"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/petra/defenseManager.js:1-66]()
- [binaries/data/mods/public/simulation/ai/petra/defenseArmy.js]()

## Configuration System

The Configuration system allows customization of the AI's behavior through various parameters and personality traits.

```mermaid
graph TD
    subgraph "Configuration System"
        Config["Config Class"] --> Difficulty["Difficulty Levels"]
        Config --> Personality["Personality Traits"]
        Config --> Settings["Settings Categories"]
        
        Difficulty --> Sandbox["DIFFICULTY_SANDBOX"]
        Difficulty --> VeryEasy["DIFFICULTY_VERY_EASY"]
        Difficulty --> Easy["DIFFICULTY_EASY"]
        Difficulty --> Medium["DIFFICULTY_MEDIUM"]
        Difficulty --> Hard["DIFFICULTY_HARD"]
        Difficulty --> VeryHard["DIFFICULTY_VERY_HARD"]
        
        Personality --> Aggressive["aggressive"]
        Personality --> Cooperative["cooperative"]
        Personality --> Defensive["defensive"]
        
        Settings --> Military["Military Settings"]
        Settings --> Economy["Economy Settings"]
        Settings --> Defense["Defense Settings"]
        Settings --> Priorities["Priorities"]
    end
```

The difficulty level and personality traits significantly influence the AI's behavior:
- Difficulty affects resource bonuses, strategic decision-making, and aggressiveness
- Personality traits shape how the AI prioritizes different aspects of gameplay
- Economy settings control worker allocation, age advancement timing, and resource management
- Military settings determine army composition, attack timing, and defensive structures

Sources:
- [binaries/data/mods/public/simulation/ai/petra/config.js:1-20]()
- [binaries/data/mods/public/simulation/ai/petra/config.js:23-49]()
- [binaries/data/mods/public/simulation/ai/petra/config.js:120-140]()

## Game Engine Integration

The AI system interacts with the game engine through events and commands, allowing it to monitor the game state and control units.

```mermaid
graph TD
    subgraph "Game Engine Integration"
        AIInterface["AIInterface"] --> Events["Events"]
        AIInterface --> GameState["GameState"]
        
        Events --> CreateEvent["Create"]
        Events --> DestroyEvent["Destroy"]
        Events --> AttackedEvent["Attacked"]
        Events --> ConstructionFinishedEvent["ConstructionFinished"]
        Events --> DiplomacyChangedEvent["DiplomacyChanged"]
        Events --> TrainingFinishedEvent["TrainingFinished"]
        
        GameState --> QueryMethods["Query Methods"]
        GameState --> EntityCollections["Entity Collections"]
        
        QueryMethods --> GetEntities["getEntities()"]
        QueryMethods --> GetTemplate["getTemplate()"]
        QueryMethods --> IsResearched["isResearched()"]
        
        EntityCommands["Entity Commands"] --> Walk["walk()"]
        EntityCommands --> Attack["attack()"]
        EntityCommands --> Gather["gather()"]
        EntityCommands --> Build["construct()"]
        EntityCommands --> Train["train()"]
        EntityCommands --> Research["research()"]
    end
```

Sources:
- [binaries/data/mods/public/simulation/ai/common-api/gamestate.js:1-32]()
- [binaries/data/mods/public/simulation/components/AIInterface.js:1-22]()
- [binaries/data/mods/public/simulation/ai/common-api/entity.js:559-601]()

## Conclusion

The PETRA AI system in 0 A.D. is a sophisticated modular architecture that manages all aspects of gameplay through specialized managers coordinated by a central Headquarters. Its component-based design allows for flexibility and extensibility, while its configuration system enables customization of AI behavior. The system's event-driven architecture allows it to respond dynamically to changes in the game state, making decisions based on the current situation and its configured personality traits.

Sources:
- [binaries/data/mods/public/simulation/ai/petra/_petrabot.js]()
- [binaries/data/mods/public/simulation/ai/petra/headquarters.js:1-52]()
- [binaries/data/mods/public/simulation/ai/petra/config.js:1-20]()

---

