<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 9 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/allocator/main.go
- cmd/allocator/main_test.go
- cmd/allocator/metrics.go
- pkg/apis/allocation/v1/gameserverallocation.go
- pkg/apis/allocation/v1/gameserverallocation_test.go
- pkg/apis/allocation/v1/zz_generated.deepcopy.go
- pkg/apis/autoscaling/v1/fleetautoscaler.go
- pkg/apis/autoscaling/v1/fleetautoscaler_test.go
- pkg/fleetautoscalers/controller.go
- pkg/fleetautoscalers/controller_test.go
- pkg/fleetautoscalers/fleetautoscalers.go
- pkg/fleetautoscalers/fleetautoscalers_test.go
- pkg/gameserverallocations/allocation_cache_test.go
- pkg/gameserverallocations/allocator.go
- pkg/gameserverallocations/allocator_test.go
- pkg/gameserverallocations/controller.go
- pkg/gameserverallocations/controller_test.go
- pkg/gameserverallocations/find_test.go
- test/e2e/allocator_test.go
- test/e2e/fleetautoscaler_test.go
- test/e2e/gameserverallocation_test.go

</details>



This page covers advanced Agones features that extend the basic Fleet and GameServer management capabilities. These features enable sophisticated allocation strategies, custom autoscaling policies, and fine-grained resource tracking. For basic Fleet management, see [Fleet Management](#6.2). For fundamental autoscaling concepts, see [Fleet Autoscaling](#6.4).

The advanced topics covered here include:

- **Counters and Lists**: Track custom integer counters and string lists on GameServers for allocation filtering and capacity-based autoscaling
- **Player Tracking**: Manage player capacity and allocate GameServers based on available player slots
- **WebAssembly Autoscaling**: Implement custom autoscaling logic using Wasm modules loaded at runtime
- **Scheduled Autoscaling**: Scale Fleets based on time schedules and chain multiple autoscaling policies together

---

## Counters and Lists

The Counters and Lists feature (controlled by the `FeatureCountsAndLists` feature gate) allows GameServers to track custom metrics that can be used for both allocation and autoscaling decisions. Counters are integer values with capacity limits, while Lists are sets of string values with maximum lengths.

### Counter and List Data Model

```mermaid
graph TB
    subgraph "GameServer Status"
        Counters["Counters<br/>map[string]CounterStatus"]
        Lists["Lists<br/>map[string]ListStatus"]
    end
    
    subgraph "CounterStatus"
        CounterCount["Count: int64<br/>(current value)"]
        CounterCapacity["Capacity: int64<br/>(max value)"]
    end
    
    subgraph "ListStatus"
        ListValues["Values: []string<br/>(current items)"]
        ListCapacity["Capacity: int64<br/>(max items)"]
    end
    
    Counters --> CounterCount
    Counters --> CounterCapacity
    Lists --> ListValues
    Lists --> ListCapacity
    
    subgraph "Example: GameServer Template"
        ExampleCounters["counters:<br/>  players:<br/>    count: 7<br/>    capacity: 10<br/>  sessions:<br/>    count: 0<br/>    capacity: 5"]
        ExampleLists["lists:<br/>  rooms:<br/>    values: ['lobby', 'arena']<br/>    capacity: 10"]
    end
```

**Sources**: [pkg/apis/agones/v1/gameserver.go](), [test/e2e/fleetautoscaler_test.go:904-914]()

### Allocation with Counters and Lists

GameServerAllocations can select GameServers based on Counter and List values and perform actions to modify them during allocation.

**Allocation Flow with Counter Actions**:

```mermaid
sequenceDiagram
    participant Client as Allocation Client
    participant Allocator as gameserverallocations.Allocator
    participant Finder as findGameServerForAllocation
    participant GS as GameServer
    
    Client->>Allocator: GameServerAllocation<br/>Counters: {players: {action: Increment, amount: 2}}
    Allocator->>Finder: Find matching GameServer<br/>with Counter selectors
    
    Note over Finder: Filter by CounterSelector:<br/>- players.minCount<br/>- players.maxCount<br/>- players.minAvailable<br/>- players.maxAvailable
    
    Finder->>GS: Get GameServer with<br/>counters.players: {count: 7, capacity: 10}
    Finder-->>Allocator: Selected GameServer
    
    Allocator->>Allocator: applyAllocationToGameServer<br/>CounterActions.Increment(2)
    
    Note over Allocator: Validate:<br/>count + amount <= capacity<br/>7 + 2 <= 10 ✓
    
    Allocator->>GS: Update GameServer<br/>counters.players.count = 9<br/>state = Allocated
    
    Allocator-->>Client: AllocationResponse<br/>Counters: {players: {count: 9}}
```

**Sources**: [pkg/gameserverallocations/allocator.go:652-683](), [pkg/apis/allocation/v1/gameserverallocation.go:258-317](), [test/e2e/gameserverallocation_test.go:549-635]()

**Counter Selector Configuration**:

| Field | Type | Description |
|-------|------|-------------|
| `key` | string | Counter name (e.g., "players", "sessions") |
| `minCount` | int64 | Minimum current count |
| `maxCount` | int64 | Maximum current count |
| `minAvailable` | int64 | Minimum available capacity (capacity - count) |
| `maxAvailable` | int64 | Maximum available capacity (capacity - count) |

**Counter Actions**:

| Action | Description | Validation |
|--------|-------------|------------|
| `Increment` | Increase count by amount | `count + amount <= capacity` |
| `Decrement` | Decrease count by amount | `count - amount >= 0` |
| `SetToAmount` | Set count to specific value | `amount <= capacity && amount >= 0` |

**Sources**: [pkg/apis/allocation/v1/gameserverallocation.go:258-317]()

### Fleet Autoscaling with Counters and Lists

FleetAutoscalers can scale based on aggregate Counter and List values across all GameServers in a Fleet.

**Counter-based Autoscaling Policy Flow**:

```mermaid
graph TB
    subgraph "FleetAutoscaler Spec"
        Policy["Policy.Type = Counter"]
        CounterPolicy["CounterPolicy"]
        Key["Key: 'players'"]
        BufferSize["BufferSize: 10 or '10%'"]
        MinCapacity["MinCapacity: 5"]
        MaxCapacity["MaxCapacity: 100"]
    end
    
    Policy --> CounterPolicy
    CounterPolicy --> Key
    CounterPolicy --> BufferSize
    CounterPolicy --> MinCapacity
    CounterPolicy --> MaxCapacity
    
    subgraph "Fleet Status"
        GSList["GameServer 1: count=7, capacity=10<br/>GameServer 2: count=5, capacity=10<br/>GameServer 3: count=8, capacity=10"]
    end
    
    subgraph "Computation in applyCounterPolicy"
        AggCount["AggregateCount = 20<br/>(7 + 5 + 8)"]
        AggCapacity["AggregateCapacity = 30<br/>(10 + 10 + 10)"]
        AggAvailable["AggregateAvailable = 10<br/>(30 - 20)"]
        Compare["BufferSize: 10<br/>Available: 10<br/>Match → No Scale"]
    end
    
    GSList --> AggCount
    GSList --> AggCapacity
    AggCount --> AggAvailable
    AggCapacity --> AggAvailable
    AggAvailable --> Compare
    
    CounterPolicy --> AggCount
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:654-745](), [test/e2e/fleetautoscaler_test.go:894-1162]()

**Counter Policy Calculation**:

The controller aggregates Counter values across all GameServers in the Fleet, then applies the buffer policy:

1. **Aggregate Counters**: Sum `count` and `capacity` for the specified counter key across all GameServers
2. **Calculate Available**: `AggregateAvailable = AggregateCapacity - AggregateCount`
3. **Determine Buffer**: Parse `BufferSize` as integer or percentage of `AggregateCount`
4. **Compute Desired Replicas**: Scale to maintain buffer between available and allocated

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:654-745]()

**List Policy** works similarly but counts the number of values in Lists instead:

```mermaid
graph LR
    GS1["GS1: rooms=['lobby','arena']<br/>Count=2, Capacity=10"]
    GS2["GS2: rooms=['deathmatch']<br/>Count=1, Capacity=10"]
    GS3["GS3: rooms=[]<br/>Count=0, Capacity=10"]
    
    Aggregate["AggregateCount = 3<br/>AggregateCapacity = 30<br/>AggregateAvailable = 27"]
    
    GS1 --> Aggregate
    GS2 --> Aggregate
    GS3 --> Aggregate
    
    Policy["ListPolicy:<br/>Key: 'rooms'<br/>BufferSize: 5"]
    
    Policy --> Aggregate
    
    Result["Available: 27<br/>BufferSize: 5<br/>No scaling needed"]
    
    Aggregate --> Result
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:747-833](), [test/e2e/fleetautoscaler_test.go:1164-1326]()

---

## Player Tracking

The Player Tracking feature (controlled by the `FeaturePlayerAllocationFilter` feature gate) provides built-in player capacity management. This is a specialized version of the Counters feature focused specifically on tracking connected players.

### Player Capacity Model

```mermaid
graph TB
    subgraph "GameServer.Spec"
        PlayerSpec["Players:<br/>  InitialCapacity: int64"]
    end
    
    subgraph "GameServer.Status"
        PlayerStatus["Players:<br/>  Count: int64<br/>  Capacity: int64<br/>  IDs: []string"]
    end
    
    subgraph "SDK Methods"
        Alpha["SDK.Alpha()"]
        PlayerConnect["PlayerConnect(playerID)"]
        PlayerDisconnect["PlayerDisconnect(playerID)"]
        SetCapacity["SetPlayerCapacity(count)"]
        GetCapacity["GetPlayerCapacity()"]
        GetCount["GetPlayerCount()"]
        IsConnected["IsPlayerConnected(playerID)"]
        GetPlayers["GetConnectedPlayers()"]
    end
    
    PlayerSpec --> PlayerStatus
    
    Alpha --> PlayerConnect
    Alpha --> PlayerDisconnect
    Alpha --> SetCapacity
    Alpha --> GetCapacity
    Alpha --> GetCount
    Alpha --> IsConnected
    Alpha --> GetPlayers
    
    PlayerConnect -->|Updates| PlayerStatus
    PlayerDisconnect -->|Updates| PlayerStatus
    SetCapacity -->|Updates| PlayerStatus
```

**Sources**: [pkg/apis/agones/v1/gameserver.go](), [test/e2e/allocator_test.go:66-77]()

### Player-based Allocation

Allocations can filter GameServers based on player capacity:

```mermaid
sequenceDiagram
    participant Client as Allocation Client
    participant Allocator as Allocator
    participant GS1 as GameServer 1<br/>(Capacity: 10, Count: 2)
    participant GS2 as GameServer 2<br/>(Capacity: 10, Count: 9)
    
    Client->>Allocator: GameServerAllocation<br/>Selectors[0].Players:<br/>  MinAvailable: 5<br/>  MaxAvailable: 10
    
    Note over Allocator: Filter GameServers by<br/>Available = Capacity - Count
    
    Allocator->>GS1: Check: Available = 10 - 2 = 8<br/>8 >= 5 && 8 <= 10 ✓
    Allocator->>GS2: Check: Available = 10 - 9 = 1<br/>1 >= 5 ✗
    
    Allocator->>GS1: Allocate GameServer 1
    Allocator-->>Client: AllocationResponse<br/>GameServerName: gs1<br/>Players: {count: 2, capacity: 10}
```

**Sources**: [test/e2e/allocator_test.go:111-145](), [pkg/gameserverallocations/find.go:93-134]()

**PlayerSelector Configuration**:

| Field | Type | Description |
|-------|------|-------------|
| `minAvailable` | int64 | Minimum available player slots (capacity - count) |
| `maxAvailable` | int64 | Maximum available player slots (capacity - count) |

**Re-allocation of Allocated GameServers**:

Player tracking enables re-allocating already-allocated GameServers based on available capacity:

```mermaid
graph TB
    AllocateReady["1. Initial Allocation:<br/>State = Ready → Allocated<br/>Players: {count: 0, capacity: 10}"]
    
    PlayersJoin["2. Players Connect via SDK:<br/>PlayerConnect('player1')<br/>PlayerConnect('player2')<br/>Players: {count: 2, capacity: 10}"]
    
    ReAllocate["3. Re-allocation Request:<br/>GameServerState = Allocated<br/>Players.MinAvailable = 5<br/>Players.MaxAvailable = 10"]
    
    Match["4. Match Found:<br/>Available = 10 - 2 = 8<br/>8 >= 5 && 8 <= 10 ✓<br/>Allocate same GameServer"]
    
    AllocateReady --> PlayersJoin
    PlayersJoin --> ReAllocate
    ReAllocate --> Match
```

**Sources**: [test/e2e/allocator_test.go:111-145](), [test/e2e/gameserverallocation_test.go:115-133]()

---

## WebAssembly Autoscaling

The Wasm Autoscaling feature (controlled by the `FeatureWasmAutoscaler` feature gate) allows custom autoscaling logic to be implemented in WebAssembly modules that are loaded and executed at runtime by the FleetAutoscaler controller.

### Wasm Autoscaling Architecture

```mermaid
graph TB
    subgraph "FleetAutoscaler Resource"
        WasmPolicy["Policy:<br/>  Type: Wasm<br/>  Wasm:<br/>    From.URL.URL: 'http://...module.wasm'<br/>    Function: 'autoscale'<br/>    Hash: 'sha256:...'<br/>    Config: {key: value}"]
    end
    
    subgraph "FleetAutoscaler Controller"
        SyncThread["syncFleetAutoscaler"]
        FasState["fasState.wasmPlugin<br/>(cached per FleetAutoscaler)"]
    end
    
    subgraph "Wasm Module Lifecycle"
        Download["1. HTTP GET module<br/>from URL.URL<br/>(first sync only)"]
        Validate["2. Validate Hash<br/>(if provided)"]
        Load["3. extism.NewPlugin<br/>(manifest with config)"]
        Cache["4. Store in fasState"]
    end
    
    subgraph "Autoscaling Execution"
        BuildRequest["5. Build FleetAutoscaleReview:<br/>  Request.Name = fleet.Name<br/>  Request.Status = fleet.Status<br/>  Request.Annotations = fleet.Annotations"]
        Marshal["6. json.Marshal(review)"]
        CallWasm["7. plugin.CallWithContext<br/>(ctx, function, jsonBytes)"]
        Unmarshal["8. json.Unmarshal response"]
        ScaleDecision["9. If Response.Scale:<br/>  return Response.Replicas"]
    end
    
    WasmPolicy --> SyncThread
    SyncThread --> FasState
    
    FasState -->|if nil| Download
    Download --> Validate
    Validate --> Load
    Load --> Cache
    Cache --> FasState
    
    FasState -->|exists| BuildRequest
    BuildRequest --> Marshal
    Marshal --> CallWasm
    CallWasm --> Unmarshal
    Unmarshal --> ScaleDecision
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:97-195](), [pkg/fleetautoscalers/controller.go:64-88]()

### Wasm Module Interface

The Wasm module must export a function that accepts a `FleetAutoscaleReview` JSON request and returns a modified `FleetAutoscaleReview` JSON response.

**Request Structure** (sent to Wasm function):

```json
{
  "request": {
    "uid": "unique-id",
    "name": "fleet-name",
    "namespace": "default",
    "status": {
      "replicas": 10,
      "readyReplicas": 8,
      "allocatedReplicas": 5,
      "reservedReplicas": 0
    },
    "annotations": {
      "custom-key": "custom-value"
    },
    "labels": {
      "fleet-label": "value"
    }
  },
  "response": null
}
```

**Response Structure** (returned by Wasm function):

```json
{
  "request": { ... },
  "response": {
    "uid": "unique-id",
    "scale": true,
    "replicas": 15
  }
}
```

**Sources**: [pkg/apis/autoscaling/v1/fleetautoscaler.go:433-468](), [pkg/fleetautoscalers/fleetautoscalers.go:157-194]()

### Wasm Policy Configuration

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `from.url.url` | string | Yes | HTTP/HTTPS URL to download the Wasm module |
| `function` | string | Yes | Name of the exported Wasm function to call |
| `hash` | string | No | SHA-256 hash of the module for integrity validation |
| `config` | map[string]string | No | Configuration key-value pairs passed to the Wasm module |

**URL Configuration** also supports service references (similar to webhook policy) and CA bundle for HTTPS:

- `from.url.service`: Service reference for in-cluster Wasm module hosting
- `from.url.caBundle`: PEM-encoded CA certificate for HTTPS validation

**Sources**: [pkg/apis/autoscaling/v1/fleetautoscaler.go:235-246](), [pkg/fleetautoscalers/fleetautoscalers.go:112-155]()

### Plugin Lifecycle and Caching

The Wasm plugin is loaded once per FleetAutoscaler and cached in the `fasState` structure:

```mermaid
graph TB
    FasCreated["FleetAutoscaler Created<br/>addFasThread()"]
    
    NewThread["fasThread created:<br/>- context with cancel<br/>- fasState empty<br/>- generation tracked"]
    
    FirstSync["First syncFleetAutoscaler"]
    
    PluginNil{"fasState.wasmPlugin<br/>== nil?"}
    
    LoadPlugin["applyWasmPolicy:<br/>1. GET URL<br/>2. Validate hash<br/>3. extism.NewPlugin<br/>4. Store in fasState"]
    
    UsePlugin["Use cached plugin:<br/>plugin.CallWithContext"]
    
    FasUpdated["FleetAutoscaler Updated<br/>updateFasThread()"]
    
    GenChanged{"Generation<br/>changed?"}
    
    CloseOld["Close old plugin:<br/>plugin.Close(ctx)"]
    
    FasDeleted["FleetAutoscaler Deleted<br/>deleteFasThread()"]
    
    Cleanup["Cancel context<br/>Close plugin<br/>Close http client"]
    
    FasCreated --> NewThread
    NewThread --> FirstSync
    FirstSync --> PluginNil
    
    PluginNil -->|Yes| LoadPlugin
    PluginNil -->|No| UsePlugin
    LoadPlugin --> UsePlugin
    
    UsePlugin --> FasUpdated
    FasUpdated --> GenChanged
    
    GenChanged -->|Yes| CloseOld
    GenChanged -->|No| UsePlugin
    CloseOld --> LoadPlugin
    
    FasUpdated --> FasDeleted
    FasDeleted --> Cleanup
```

**Sources**: [pkg/fleetautoscalers/controller.go:64-88](), [pkg/fleetautoscalers/controller.go:160-176]()

---

## Scheduled Autoscaling

Scheduled autoscaling enables time-based scaling decisions using cron expressions and policy chains. This allows Fleets to scale predictively based on known traffic patterns.

### Schedule Policy

The Schedule policy uses cron expressions to activate different autoscaling policies at specific times:

```mermaid
graph TB
    subgraph "Schedule Policy Configuration"
        SchedulePolicy["Policy:<br/>  Type: Schedule<br/>  Schedule:<br/>    Between: {...}<br/>    ActivePeriod: {...}"]
        
        Between["Between:<br/>  - Start: '0 9 * * 1-5'<br/>    End: '0 17 * * 1-5'<br/>    Policy: {Buffer: ...}"]
        
        ActivePeriod["ActivePeriod:<br/>  - Schedule: '0 */2 * * *'<br/>    Duration: 1h<br/>    Policy: {Buffer: ...}"]
    end
    
    SchedulePolicy --> Between
    SchedulePolicy --> ActivePeriod
    
    subgraph "Evaluation in applySchedulePolicy"
        ParseCron["1. Parse cron expressions<br/>cron.ParseStandard()"]
        
        CheckBetween["2. Check Between entries:<br/>  - Parse start cron<br/>  - Find last start time<br/>  - Parse end cron<br/>  - Find last end time<br/>  - If start > end: ACTIVE"]
        
        CheckActive["3. Check ActivePeriod entries:<br/>  - Parse schedule cron<br/>  - Find last activation<br/>  - Calculate end = last + duration<br/>  - If now <= end: ACTIVE"]
        
        ApplyFirst["4. Apply first active policy<br/>(Buffer/Counter/List/etc)"]
    end
    
    Between --> ParseCron
    ActivePeriod --> ParseCron
    ParseCron --> CheckBetween
    CheckBetween --> CheckActive
    CheckActive --> ApplyFirst
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:835-960](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:163-180]()

### Schedule Policy Types

**Between Schedule**:

Defines a policy that is active when the current time is between the most recent occurrences of two cron expressions:

| Field | Type | Description |
|-------|------|-------------|
| `start` | string | Cron expression for period start (e.g., "0 9 * * 1-5" = weekdays at 9 AM) |
| `end` | string | Cron expression for period end (e.g., "0 17 * * 1-5" = weekdays at 5 PM) |
| `policy` | FleetAutoscalerPolicy | Policy to apply during this period (Buffer, Counter, List, etc.) |

**Active Period Schedule**:

Defines a policy that is active for a fixed duration after each occurrence of a cron schedule:

| Field | Type | Description |
|-------|------|-------------|
| `schedule` | string | Cron expression for activation times (e.g., "0 */2 * * *" = every 2 hours) |
| `duration` | Duration | How long the policy remains active after each activation (e.g., "1h") |
| `policy` | FleetAutoscalerPolicy | Policy to apply during active periods |

**Sources**: [pkg/apis/autoscaling/v1/fleetautoscaler.go:163-180]()

### Schedule Evaluation Logic

```mermaid
sequenceDiagram
    participant FAS as FleetAutoscaler Sync
    participant Eval as applySchedulePolicy
    participant Cron as cron.Parser
    participant Clock as time.Now()
    
    FAS->>Eval: schedulePolicy, currentTime
    
    Note over Eval: Process Between schedules
    
    loop For each Between entry
        Eval->>Cron: Parse start cron
        Cron-->>Eval: startSchedule
        Eval->>Eval: Find last occurrence before now
        
        Eval->>Cron: Parse end cron
        Cron-->>Eval: endSchedule
        Eval->>Eval: Find last occurrence before now
        
        alt lastStart > lastEnd
            Note over Eval: Currently in active period
            Eval->>Eval: Apply entry.Policy
            Eval-->>FAS: Return replicas, limited, nil
        end
    end
    
    Note over Eval: Process ActivePeriod schedules
    
    loop For each ActivePeriod entry
        Eval->>Cron: Parse schedule cron
        Cron-->>Eval: activationSchedule
        Eval->>Eval: Find last occurrence before now
        
        Eval->>Eval: Calculate end = last + duration
        
        alt now <= end
            Note over Eval: Still within active period
            Eval->>Eval: Apply entry.Policy
            Eval-->>FAS: Return replicas, limited, nil
        end
    end
    
    Note over Eval: No active schedule found
    Eval-->>FAS: Return 0, false, InactiveScheduleError
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:835-960]()

### Chain Policy

The Chain policy allows multiple policies to be evaluated in sequence with different priorities. The first active policy (that doesn't error) is used:

```mermaid
graph TB
    subgraph "Chain Policy Configuration"
        ChainPolicy["Policy:<br/>  Type: Chain<br/>  Chain:<br/>    Entries: [...]"]
        
        Entry1["[0] Priority: 1<br/>  Type: Schedule<br/>  Schedule: {...}"]
        
        Entry2["[1] Priority: 2<br/>  Type: Counter<br/>  Counter: {...}"]
        
        Entry3["[2] Priority: 3<br/>  Type: Buffer<br/>  Buffer: {...}"]
    end
    
    ChainPolicy --> Entry1
    ChainPolicy --> Entry2
    ChainPolicy --> Entry3
    
    subgraph "Evaluation in applyChainPolicy"
        Sort["1. Sort entries by priority<br/>(ascending)"]
        
        Iterate["2. For each entry:"]
        
        Compute["3. computeDesiredFleetSize<br/>(entry.Type, entry.Policy)"]
        
        CheckError{"4. Error?"}
        
        InactiveErr{"5. InactiveScheduleError?"}
        
        UseEntry["6. Use this entry's result<br/>Update Status.LastAppliedPolicy"]
        
        NextEntry["7. Try next entry"]
        
        AllInactive["8. All entries inactive<br/>Return InactiveScheduleError"]
    end
    
    Entry1 --> Sort
    Entry2 --> Sort
    Entry3 --> Sort
    
    Sort --> Iterate
    Iterate --> Compute
    Compute --> CheckError
    
    CheckError -->|No| UseEntry
    CheckError -->|Yes| InactiveErr
    
    InactiveErr -->|Yes| NextEntry
    InactiveErr -->|No| UseEntry
    
    NextEntry --> Iterate
    NextEntry --> AllInactive
```

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:962-1025](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:182-197]()

**Chain Entry Configuration**:

| Field | Type | Description |
|-------|------|-------------|
| `priority` | int32 | Evaluation order (lower = higher priority, evaluated first) |
| `type` | FleetAutoscalerPolicyType | Policy type (Buffer, Counter, List, Schedule, Webhook, Wasm) |
| `buffer` / `counter` / ... | *Policy | The policy configuration for this entry |

**Chain Evaluation Strategy**:

1. **Sort by Priority**: Entries are sorted by ascending priority value
2. **Sequential Evaluation**: Policies are evaluated in priority order
3. **First Success Wins**: The first policy that doesn't return an error is used
4. **Skip Inactive Schedules**: `InactiveScheduleError` from Schedule policies is ignored, allowing fallback to next entry
5. **Track Applied Policy**: `Status.LastAppliedPolicy` records which chain entry was actually used

**Sources**: [pkg/fleetautoscalers/fleetautoscalers.go:962-1025]()

### Practical Use Cases

**Time-of-Day Scaling**:

```yaml
policy:
  type: Schedule
  schedule:
    between:
      - start: "0 9 * * 1-5"    # Weekdays 9 AM
        end: "0 17 * * 1-5"     # Weekdays 5 PM
        policy:
          type: Buffer
          buffer:
            bufferSize: 20      # High capacity during business hours
            maxReplicas: 100
      - start: "0 17 * * 1-5"   # Weekdays 5 PM
        end: "0 9 * * 1-5"      # Weekdays 9 AM
        policy:
          type: Buffer
          buffer:
            bufferSize: 5       # Low capacity overnight
            maxReplicas: 20
```

**Event-Based Scaling with Fallback**:

```yaml
policy:
  type: Chain
  chain:
    entries:
      - priority: 1
        type: Schedule
        schedule:
          activePeriod:
            - schedule: "0 20 * * 6"  # Saturdays at 8 PM
              duration: 4h            # For 4 hours
              policy:
                type: Buffer
                buffer:
                  bufferSize: 50      # High capacity for events
                  maxReplicas: 200
      - priority: 2
        type: Counter               # Default to player-based scaling
        counter:
          key: "players"
          bufferSize: 10
          maxReplicas: 100
```

**Sources**: [test/e2e/fleetautoscaler_test.go:1328-1666](), [pkg/apis/autoscaling/v1/fleetautoscaler.go:182-197]()

---

## Summary

The advanced features covered in this page enable sophisticated game server management:

- **Counters and Lists**: Track custom metrics on GameServers for fine-grained allocation and capacity-based autoscaling
- **Player Tracking**: Built-in player capacity management with allocation filtering and SDK integration
- **WebAssembly Autoscaling**: Custom autoscaling logic in Wasm modules, loaded dynamically without controller restarts
- **Scheduled Autoscaling**: Time-based scaling with cron expressions and policy chaining for predictable traffic patterns

These features are gated by feature flags and can be enabled independently:
- `CountsAndLists`: Enables Counters and Lists
- `PlayerAllocationFilter`: Enables Player Tracking
- `WasmAutoscaler`: Enables WebAssembly autoscaling policies
- `FleetAutoscaleRequestMetaData`: Includes Fleet annotations/labels in webhook and Wasm requests

For configuration examples and validation rules, see [FleetAutoscaler Reference](#10.2) and [GameServerAllocation Reference](#10.1).

**Sources**: [pkg/util/runtime/features.go](), [pkg/apis/autoscaling/v1/fleetautoscaler.go](), [pkg/apis/allocation/v1/gameserverallocation.go]()

---

