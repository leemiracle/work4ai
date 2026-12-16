<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 6 Reward and Data System · fetched 2026-12-07 -->

# Reward and Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bsk_rl/data/base.py](src/bsk_rl/data/base.py)
- [src/bsk_rl/data/unique_image_data.py](src/bsk_rl/data/unique_image_data.py)
- [src/bsk_rl/scene/targets.py](src/bsk_rl/scene/targets.py)
- [tests/unittest/data/test_data.py](tests/unittest/data/test_data.py)
- [tests/unittest/scene/test_scenario.py](tests/unittest/scene/test_scenario.py)

</details>



## Purpose and Scope

The Reward and Data System tracks simulation metrics and calculates rewards for reinforcement learning agents. It implements a three-tier architecture consisting of `Data` units, `DataStore` instances, and a `GlobalReward` orchestrator that manages data collection across all satellites and computes per-satellite rewards.

This page provides an overview of the system architecture and data flow patterns. For implementation details on specific components, see:
- [Data and DataStore base classes](#6.1)
- [GlobalReward orchestration](#6.2)
- [UniqueImageReward concrete example](#6.3)
- [Multi-objective reward composition](#6.4)
- [Custom reward implementation guide](#6.5)

For action and observation systems, see [Action System](#5) and [Observation System](#4).

**Sources:** [src/bsk_rl/data/base.py:1-229]()

---

## Three-Tier Architecture

The reward and data system separates concerns into three distinct components that work together to track simulation state and compute rewards.

```mermaid
graph TB
    subgraph "Data Tier"
        DATA["Data<br/>(Abstract Base Class)"]
        DATA_IMPL["Concrete Data Types"]
        
        UID["UniqueImageData<br/>imaged: list[Target]<br/>duplicates: int"]
        RES["ResourceData<br/>resource_accumulated: float"]
        SCAN["ScanningTime<br/>scanning_time: float"]
        
        DATA --> DATA_IMPL
        DATA_IMPL --> UID
        DATA_IMPL --> RES
        DATA_IMPL --> SCAN
    end
    
    subgraph "DataStore Tier"
        DS["DataStore<br/>(Abstract Base Class)"]
        DS_IMPL["Concrete DataStore Types"]
        
        UIS["UniqueImageStore"]
        RESS["ResourceDataStore"]
        SCANS["ScanningTimeStore"]
        
        DS --> DS_IMPL
        DS_IMPL --> UIS
        DS_IMPL --> RES
        DS_IMPL --> SCANS
        
        UIS -.data_type.-> UID
        RESS -.data_type.-> RES
        SCANS -.data_type.-> SCAN
    end
    
    subgraph "GlobalReward Tier"
        GR["GlobalReward<br/>(Abstract Base Class)"]
        GR_IMPL["Concrete GlobalReward Types"]
        
        UIR["UniqueImageReward"]
        RESR["ResourceReward"]
        SCANR["ScanningTimeReward"]
        
        GR --> GR_IMPL
        GR_IMPL --> UIR
        GR_IMPL --> RESR
        GR_IMPL --> SCANR
        
        UIR -.data_store_type.-> UIS
        RESR -.data_store_type.-> RESS
        SCANR -.data_store_type.-> SCANS
    end
    
    subgraph "Satellite Level"
        SAT1["Satellite 1"]
        SAT2["Satellite 2"]
        
        DS1["DataStore Instance 1"]
        DS2["DataStore Instance 2"]
        
        SAT1 --> DS1
        SAT2 --> DS2
    end
    
    GR -.creates.-> DS1
    GR -.creates.-> DS2
```

**Architecture Components:**

| Tier | Class | Responsibility | Key Methods |
|------|-------|----------------|-------------|
| **Data** | `Data` | Immutable unit of information | `__add__(other)` for combining data |
| **DataStore** | `DataStore` | Per-satellite data accumulation | `get_log_state()`, `compare_log_states()`, `update_from_logs()` |
| **GlobalReward** | `GlobalReward` | Scenario-wide reward calculation | `create_data_store(satellite)`, `calculate_reward(new_data_dict)` |

Each tier has a corresponding type relationship:
- `GlobalReward` specifies its `data_store_type` class attribute
- `DataStore` specifies its `data_type` class attribute
- These relationships ensure type consistency across the system

**Sources:** [src/bsk_rl/data/base.py:21-229](), [src/bsk_rl/data/unique_image_data.py:18-199]()

---

## Data Flow During Simulation Steps

The following diagram shows how data flows through the system during each environment step, from simulation state changes to reward calculation.

```mermaid
sequenceDiagram
    participant Env as "GeneralSatelliteTasking<br/>Environment"
    participant Sat as "Satellite"
    participant DS as "DataStore<br/>(per satellite)"
    participant GR as "GlobalReward"
    participant Sim as "Simulator<br/>(Basilisk)"
    
    Note over Env,Sim: Step Execution Phase
    Env->>Sat: "set_action(action)"
    Env->>Sim: "run()"
    Sim->>Sim: "Propagate physics"
    Sim-->>Sat: "Updated state"
    
    Note over Env,Sim: Data Collection Phase
    loop For each satellite
        Env->>DS: "update_from_logs()"
        DS->>DS: "old_state = self.log_state"
        DS->>DS: "new_state = get_log_state()"
        DS->>DS: "new_data = compare_log_states(old_state, new_state)"
        DS->>DS: "self.data += new_data"
        DS-->>Env: "new_data"
    end
    
    Note over Env,Sim: Communication Phase
    loop For each satellite
        Env->>DS: "update_with_communicated_data()"
        DS->>DS: "self.data += staged_data"
    end
    
    Note over Env,Sim: Reward Calculation Phase
    Env->>GR: "reward(new_data_dict)"
    GR->>GR: "rewards = calculate_reward(new_data_dict)"
    GR->>GR: "self.data += sum(new_data_dict.values())"
    GR->>GR: "self.cum_reward[sat_id] += reward[sat_id]"
    GR-->>Env: "rewards dict"
    
    Env-->>Env: "Return obs, reward, done, info"
```

**Data Flow Stages:**

1. **Step Execution**: Actions are applied and the simulator propagates physics forward
2. **Data Collection**: Each `DataStore` compares previous and current state to generate `new_data`
3. **Communication**: Staged data from other satellites is integrated (see communication staging below)
4. **Reward Calculation**: `GlobalReward` aggregates all `new_data` and computes per-satellite rewards

**Sources:** [src/bsk_rl/data/base.py:89-121](), [src/bsk_rl/data/base.py:206-217]()

---

## State Comparison Mechanism

The core data generation mechanism uses state comparison: `DataStore` objects capture simulation state at each step and compare consecutive states to identify changes that constitute new data.

### DataStore State Tracking

```mermaid
graph LR
    subgraph "Step N"
        STATE_N["log_state_N<br/>(stored)"]
    end
    
    subgraph "Step N+1"
        GET["get_log_state()"]
        STATE_N1["log_state_N+1<br/>(new)"]
        
        GET --> STATE_N1
    end
    
    subgraph "Comparison"
        COMPARE["compare_log_states<br/>(old_state, new_state)"]
        NEW_DATA["new_data: Data"]
        
        STATE_N --> COMPARE
        STATE_N1 --> COMPARE
        COMPARE --> NEW_DATA
    end
    
    subgraph "Accumulation"
        DATA["self.data: Data"]
        ADD["self.data += new_data"]
        
        NEW_DATA --> ADD
        ADD --> DATA
    end
```

### Implementation Pattern

The `DataStore` subclass implements two methods:

1. **`get_log_state()`** - Extract relevant state from the satellite at the current moment
2. **`compare_log_states(old_state, new_state)`** - Generate a `Data` unit representing the change

**Example from UniqueImageStore:**

```python
# From src/bsk_rl/data/unique_image_data.py:80-111

def get_log_state(self) -> np.ndarray:
    """Log the instantaneous storage unit state at the end of each step."""
    return np.array(
        self.satellite.dynamics.storageUnit.storageUnitDataOutMsg.read().storedData
    )

def compare_log_states(
    self, old_state: np.ndarray, new_state: np.ndarray
) -> UniqueImageData:
    """Check for an increase in logged data to identify new images."""
    update_idx = np.where(new_state - old_state > 0)[0]
    imaged = []
    for idx in update_idx:
        message = self.satellite.dynamics.storageUnit.storageUnitDataOutMsg
        target_id = message.read().storedDataName[int(idx)]
        imaged.append(
            [target for target in self.data.known if target.id == target_id][0]
        )
    return UniqueImageData(imaged=imaged)
```

The state comparison mechanism enables efficient delta tracking: only changes are recorded, avoiding redundant data processing.

**Sources:** [src/bsk_rl/data/base.py:70-103](), [src/bsk_rl/data/unique_image_data.py:80-111]()

---

## Communication Staging

Multi-agent scenarios require sharing data between satellites without creating race conditions. The staging mechanism ensures data is shared consistently.

### Two-Phase Data Update

```mermaid
graph TB
    subgraph "Phase 1: Data Generation and Staging"
        DS1["DataStore 1"]
        DS2["DataStore 2"]
        DS3["DataStore 3"]
        
        NEW1["new_data_1"]
        NEW2["new_data_2"]
        NEW3["new_data_3"]
        
        DS1 --> NEW1
        DS2 --> NEW2
        DS3 --> NEW3
        
        COMM["CommunicationMethod<br/>shares data"]
        
        NEW1 --> COMM
        NEW2 --> COMM
        NEW3 --> COMM
    end
    
    subgraph "Phase 1b: Staging External Data"
        STAGE1["DS1.staged_data = [...]"]
        STAGE2["DS2.staged_data = [...]"]
        STAGE3["DS3.staged_data = [...]"]
        
        COMM --> STAGE1
        COMM --> STAGE2
        COMM --> STAGE3
    end
    
    subgraph "Phase 2: Integration"
        UPDATE["update_with_communicated_data()"]
        
        INT1["DS1.data += staged_data"]
        INT2["DS2.data += staged_data"]
        INT3["DS3.data += staged_data"]
        
        STAGE1 --> UPDATE
        STAGE2 --> UPDATE
        STAGE3 --> UPDATE
        
        UPDATE --> INT1
        UPDATE --> INT2
        UPDATE --> INT3
    end
```

### Staging API

The `DataStore` class provides two methods for external data sharing:

| Method | Purpose | Called By |
|--------|---------|-----------|
| `stage_communicated_data(external_data)` | Buffer data from another satellite without integrating it | `CommunicationMethod` during `step()` |
| `update_with_communicated_data()` | Integrate all staged data into `self.data` | `Environment` after all satellites have generated new data |

**Implementation:**

```python
# From src/bsk_rl/data/base.py:105-121

def stage_communicated_data(self, external_data: "Data") -> None:
    """Prepare data to be added from another source, but don't add it yet.
    
    Works with update_with_communicated_data to add data from
    other satellites without erroneously propagating it through other satellites.
    """
    self.staged_data.append(external_data)

def update_with_communicated_data(self) -> None:
    """Update the data store from staged data."""
    for staged in self.staged_data:
        self.data += staged
    self.staged_data = []
```

This two-phase approach prevents a satellite from sharing data that it just received from another satellite in the same step, which would cause information to propagate faster than physically possible.

**Sources:** [src/bsk_rl/data/base.py:105-121](), [src/bsk_rl/comm/communication.py]()

---

## Data Combination with `__add__`

The `Data` class defines data combination through the `__add__` method, which specifies how two units of data merge. This enables both local accumulation (`self.data += new_data`) and distributed aggregation (`global_data += sum(new_data_dict.values())`).

### UniqueImageData Example

```mermaid
graph LR
    subgraph "Data Unit 1"
        D1["UniqueImageData<br/>imaged=[T1, T2]<br/>duplicates=0"]
    end
    
    subgraph "Data Unit 2"
        D2["UniqueImageData<br/>imaged=[T2, T3]<br/>duplicates=0"]
    end
    
    subgraph "Addition Operation"
        ADD["__add__"]
        LOGIC["imaged = set(D1.imaged + D2.imaged)<br/>duplicates = count_duplicates<br/>known = set(D1.known + D2.known)"]
        
        D1 --> ADD
        D2 --> ADD
        ADD --> LOGIC
    end
    
    subgraph "Result"
        D3["UniqueImageData<br/>imaged=[T1, T2, T3]<br/>duplicates=1<br/>(T2 was duplicate)"]
        
        LOGIC --> D3
    end
```

### Implementation Pattern

Each `Data` subclass implements `__add__` to define domain-specific merging logic:

**UniqueImageData** - Deduplicates targets and counts duplicates:
```python
# From src/bsk_rl/data/unique_image_data.py:46-64

def __add__(self, other: "UniqueImageData") -> "UniqueImageData":
    imaged = list(set(self.imaged + other.imaged))
    duplicates = (
        self.duplicates
        + other.duplicates
        + len(self.imaged)
        + len(other.imaged)
        - len(imaged)
    )
    known = list(set(self.known + other.known))
    return self.__class__(imaged=imaged, duplicates=duplicates, known=known)
```

**ResourceData** - Sums accumulated resources:
```python
# From tests showing ResourceData pattern

def __add__(self, other: "ResourceData") -> "ResourceData":
    return ResourceData(
        resource_accumulated=self.resource_accumulated + other.resource_accumulated
    )
```

The `__add__` method must be associative and commutative for correct behavior in multi-agent scenarios where data from multiple satellites is combined in arbitrary order.

**Sources:** [src/bsk_rl/data/base.py:29-36](), [src/bsk_rl/data/unique_image_data.py:46-64](), [tests/unittest/data/test_data.py:97-136]()

---

## GlobalReward Orchestration

The `GlobalReward` class manages the entire reward system at the scenario level. It creates `DataStore` instances for satellites, aggregates their data, and computes per-satellite rewards.

### GlobalReward Lifecycle and Responsibilities

```mermaid
graph TB
    subgraph "Initialization"
        INIT["GlobalReward.__init__()"]
        LINK["link_scenario(scenario)"]
        
        INIT --> LINK
    end
    
    subgraph "Reset Phase"
        RESET["reset_overwrite_previous()"]
        CREATE_DS["create_data_store(satellite)"]
        INITIAL["initial_data(satellite)"]
        
        RESET --> CREATE_DS
        CREATE_DS --> INITIAL
    end
    
    subgraph "Per-Satellite DataStore Creation"
        DS_INIT["DataStore.__init__<br/>(satellite, initial_data)"]
        
        CREATE_DS --> DS_INIT
        INITIAL --> DS_INIT
    end
    
    subgraph "Step Phase"
        REWARD_CALL["reward(new_data_dict)"]
        CALC["calculate_reward(new_data_dict)"]
        AGGREGATE["self.data += sum(new_data)"]
        CUM["self.cum_reward[sat_id] += reward"]
        
        REWARD_CALL --> CALC
        CALC --> AGGREGATE
        AGGREGATE --> CUM
    end
    
    subgraph "Termination Checks"
        TERM["is_terminated(satellite)"]
        TRUNC["is_truncated(satellite)"]
    end
```

### Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `create_data_store(satellite)` | Instantiate a `DataStore` for each satellite on reset | None (attaches to `satellite.data_store`) |
| `initial_data(satellite)` | Provide starting data for a satellite's `DataStore` | `Data` instance |
| `calculate_reward(new_data_dict)` | Compute per-satellite rewards from new data | `dict[str, float]` |
| `reward(new_data_dict)` | Wrapper that calls `calculate_reward`, aggregates data, and tracks cumulative rewards | `dict[str, float]` |
| `is_terminated(satellite)` | Check if episode should end for a satellite | `bool` |
| `is_truncated(satellite)` | Check if episode should be truncated for a satellite | `bool` |

### Type Relationships

```python
# From src/bsk_rl/data/base.py:126-152

class GlobalReward(ABC):
    data_store_type: type[DataStore]  # Specifies which DataStore to use
    
    def __init__(self):
        try:
            self.data_type = self.data_store_type.data_type
        except AttributeError:
            # Fallback for deprecated datastore_type
            pass
```

The `GlobalReward` class uses the `data_store_type` class attribute to determine which `DataStore` class to instantiate, which in turn determines the `data_type` through the `DataStore.data_type` attribute. This ensures type consistency across the three-tier system.

**Sources:** [src/bsk_rl/data/base.py:123-226]()

---

## Concrete Implementation Example: UniqueImageReward

The `UniqueImageReward` system demonstrates how the three-tier architecture works in practice for a common satellite tasking scenario: rewarding unique target imaging while preventing duplicates.

### Component Relationships

```mermaid
graph TB
    subgraph "UniqueImageData"
        UID_FIELDS["imaged: list[Target]<br/>duplicates: int<br/>known: list[Target]"]
        UID_ADD["__add__(other)<br/>Deduplicates targets"]
    end
    
    subgraph "UniqueImageStore"
        UIS_SAT["satellite: ImagingSatellite"]
        UIS_GET["get_log_state()<br/>→ storageUnit.storedData"]
        UIS_CMP["compare_log_states()<br/>→ UniqueImageData(imaged)"]
        UIS_DATA["self.data: UniqueImageData<br/>self.new_data: UniqueImageData"]
    end
    
    subgraph "UniqueImageReward"
        UIR_FN["reward_fn: Callable<br/>= lambda p: p"]
        UIR_INIT["initial_data(satellite)<br/>→ UniqueImageData(known=targets)"]
        UIR_CALC["calculate_reward(new_data_dict)<br/>→ dict[str, float]"]
        UIR_FILTER["unique_target_filter<br/>Filters imaged targets"]
    end
    
    subgraph "Scenario Integration"
        TARGETS["UniformTargets / CityTargets<br/>scenario.targets"]
        SAT["ImagingSatellite<br/>add_location_for_access_checking"]
    end
    
    UIR_INIT --> UID_FIELDS
    UIS_GET --> UIS_CMP
    UIS_CMP --> UID_FIELDS
    UIR_CALC --> UID_ADD
    
    TARGETS --> UIR_INIT
    UIR_INIT --> UIS_SAT
    UIR_FILTER --> UIS_DATA
    UIR_FILTER --> SAT
```

### Data Flow Example

Consider a scenario with three targets (T1, T2, T3) and two satellites (S1, S2):

1. **Initialization:** `UniqueImageReward.initial_data()` provides all known targets to each satellite's `DataStore`
2. **Step 1:** S1 images T1, S2 images T2
   - S1's `DataStore.compare_log_states()` generates `UniqueImageData(imaged=[T1])`
   - S2's `DataStore.compare_log_states()` generates `UniqueImageData(imaged=[T2])`
   - `GlobalReward.calculate_reward()` returns `{"S1": T1.priority, "S2": T2.priority}`
3. **Step 2:** S1 images T2 (duplicate), S2 images T3
   - S1 generates `UniqueImageData(imaged=[T2])`
   - S2 generates `UniqueImageData(imaged=[T3])`
   - Global data already contains T2, so S1 receives 0 reward
   - `GlobalReward.calculate_reward()` returns `{"S1": 0.0, "S2": T3.priority}`

### Duplicate Detection

```python
# From src/bsk_rl/data/unique_image_data.py:170-195

def calculate_reward(
    self, new_data_dict: dict[str, UniqueImageData]
) -> dict[str, float]:
    """Reward each new unique image once.
    
    Reward is evaluated based on self.reward_fn(target.priority).
    """
    reward = {}
    imaged_targets = sum(
        [new_data.imaged for new_data in new_data_dict.values()], []
    )
    for sat_id, new_data in new_data_dict.items():
        reward[sat_id] = 0.0
        for target in new_data.imaged:
            if target not in self.data.imaged:
                reward[sat_id] += self.reward_fn(
                    target.priority
                ) / imaged_targets.count(target)
    
    return reward
```

Key features:
- **Global deduplication:** `if target not in self.data.imaged` checks against all previously imaged targets
- **Same-step splitting:** If multiple satellites image the same target in the same step, reward is split equally using `imaged_targets.count(target)`
- **Access filtering:** `unique_target_filter` prevents satellites from attempting to image already-imaged targets

**Sources:** [src/bsk_rl/data/unique_image_data.py:18-199](), [tests/unittest/data/test_data.py:97-205]()

---

## Integration with Environment

The environment coordinates data collection and reward calculation during each step through a well-defined sequence.

### Environment-Reward Integration Points

```mermaid
sequenceDiagram
    participant Env as "GeneralSatelliteTasking"
    participant GR as "GlobalReward"
    participant DS as "DataStore"
    participant Sat as "Satellite"
    
    Note over Env,Sat: Episode Reset
    Env->>GR: "link_scenario(self.scenario)"
    Env->>GR: "reset_overwrite_previous()"
    loop For each satellite
        Env->>GR: "create_data_store(satellite)"
        GR->>DS: "DataStore(satellite, initial_data)"
        DS-->>Sat: "satellite.data_store = DS"
    end
    
    Note over Env,Sat: Step Execution
    Env->>Env: "Apply actions and run simulation"
    
    Note over Env,Sat: Data Collection
    Env->>Env: "new_data_dict = {}"
    loop For each satellite
        Env->>DS: "new_data = update_from_logs()"
        DS-->>Env: "new_data"
        Env->>Env: "new_data_dict[sat.name] = new_data"
    end
    
    Note over Env,Sat: Communication
    loop For each satellite
        Env->>DS: "update_with_communicated_data()"
    end
    
    Note over Env,Sat: Reward Calculation
    Env->>GR: "reward_dict = reward(new_data_dict)"
    GR->>GR: "calculate_reward(new_data_dict)"
    GR-->>Env: "reward_dict"
    
    Note over Env,Sat: Termination Checks
    loop For each satellite
        Env->>GR: "terminated = is_terminated(sat)"
        Env->>GR: "truncated = is_truncated(sat)"
    end
```

### Key Environment Methods

The environment interacts with the reward system through several key methods:

**During Reset:**
```python
# From environment reset sequence
self.rewarder.link_scenario(self.scenario)
self.rewarder.reset_overwrite_previous()
for satellite in self.satellites:
    self.rewarder.create_data_store(satellite)
```

**During Step:**
```python
# From environment step sequence
new_data_dict = {}
for satellite in self.satellites:
    new_data = satellite.data_store.update_from_logs()
    new_data_dict[satellite.name] = new_data

# Handle communication
for satellite in self.satellites:
    satellite.data_store.update_with_communicated_data()

# Calculate rewards
reward_dict = self.rewarder.reward(new_data_dict)

# Check termination
for satellite in self.satellites:
    terminated = self.rewarder.is_terminated(satellite)
    truncated = self.rewarder.is_truncated(satellite)
```

**Sources:** [src/bsk_rl/data/base.py:123-226](), environment step implementation

---

## Summary

The Reward and Data System implements a modular, three-tier architecture for tracking simulation metrics and computing rewards:

1. **Data Tier** - Immutable units with `__add__` for combination
2. **DataStore Tier** - Per-satellite state tracking via `get_log_state()` and `compare_log_states()`
3. **GlobalReward Tier** - Scenario-wide orchestration and reward calculation

Key design features:
- **State comparison** enables efficient delta tracking without storing full histories
- **Communication staging** prevents race conditions in multi-agent scenarios
- **Type relationships** (`GlobalReward.data_store_type → DataStore.data_type → Data`) ensure consistency
- **Modular design** allows custom reward functions by subclassing the three base classes

For implementation details and examples, see the child pages: [Data and DataStore](#6.1), [GlobalReward](#6.2), [UniqueImageReward](#6.3), [ComposedReward](#6.4), and [Creating Custom Rewards](#6.5).

**Sources:** [src/bsk_rl/data/base.py:1-229](), [src/bsk_rl/data/unique_image_data.py:1-199]()

---

