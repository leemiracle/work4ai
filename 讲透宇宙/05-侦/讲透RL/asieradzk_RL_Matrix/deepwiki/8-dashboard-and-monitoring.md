<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 8 Dashboard and Monitoring · fetched 2026-12-07 -->

# Dashboard and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor](src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor)
- [src/RLMatrix.Dashboard/Files/ExportService.cs](src/RLMatrix.Dashboard/Files/ExportService.cs)
- [src/RLMatrix.Dashboard/Pages/Index.razor](src/RLMatrix.Dashboard/Pages/Index.razor)
- [src/RLMatrix.Dashboard/Pages/_Host.cshtml](src/RLMatrix.Dashboard/Pages/_Host.cshtml)
- [src/RLMatrix.Dashboard/Program.cs](src/RLMatrix.Dashboard/Program.cs)
- [src/RLMatrix/DashboardClient/ExperimentData.cs](src/RLMatrix/DashboardClient/ExperimentData.cs)
- [src/RLMatrix/DashboardClient/IDashboardClient.cs](src/RLMatrix/DashboardClient/IDashboardClient.cs)
- [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs](src/RLMatrix/DashboardClient/SignalRDashboardClient.cs)

</details>



This document describes the real-time monitoring and visualization system in RLMatrix. The dashboard provides web-based visualization of training metrics, experiment management, data export capabilities, and remote control of training processes. For information about the training algorithms themselves, see [PPO (Proximal Policy Optimization)](#5) and [DQN (Deep Q-Network)](#6). For details on setting up and using the dashboard, see [Setting Up the Dashboard](#8.1) and [Dashboard Features](#8.2).

## System Overview

The RLMatrix dashboard consists of a client-server architecture using SignalR for real-time bidirectional communication. Training processes instantiate `SignalRDashboardClient` to stream metrics to a Blazor Server application that renders interactive charts using Plotly.js. The system supports multiple concurrent experiments, data batching, automatic reconnection, and CSV export.

```mermaid
graph TB
    subgraph Training["Training Process"]
        Agent["RL Agent<br/>(PPO/DQN)"]
        DashClient["SignalRDashboardClient"]
        RxSubjects["BehaviorSubject&lt;T&gt;<br/>Per-metric streams"]
        Queue["ConcurrentQueue<br/>ExperimentData"]
        Timer["Timer<br/>1 second interval"]
    end
    
    subgraph Network["Network Layer"]
        HubConn["HubConnection<br/>SignalR Client"]
        Hub["ExperimentDataHub<br/>/experimentdatahub"]
    end
    
    subgraph Server["Dashboard Server"]
        Program["Program.cs<br/>ASP.NET Core"]
        Subject["Subject&lt;ExperimentData&gt;<br/>Data distribution"]
        DashService["IDashboardService<br/>Experiment management"]
        IndexRazor["Index.razor<br/>Experiment selector"]
        SingleExp["SingleExperimentComponent<br/>Chart rendering"]
        ExportSvc["IExportService<br/>CSV generation"]
    end
    
    subgraph Browser["Browser"]
        Plotly["Plotly.js<br/>Chart library"]
        JSInterop["JavaScript Interop<br/>initChart, updateChart"]
    end
    
    Agent -->|"UpdateEpisodeData()<br/>UpdateActorLoss()<br/>etc."| DashClient
    DashClient --> RxSubjects
    RxSubjects -->|"CombineLatest"| Queue
    Queue --> Timer
    Timer -->|"SendQueuedData()"| HubConn
    HubConn -->|"AddDataBatch()"| Hub
    
    Hub --> Subject
    Subject --> DashService
    DashService --> IndexRazor
    IndexRazor --> SingleExp
    SingleExp --> JSInterop
    JSInterop --> Plotly
    
    DashService --> ExportSvc
    
    Hub -.->|"SaveModel()<br/>LoadModel()<br/>SaveBuffer()"| DashClient
    
    style DashClient fill:#f9f9f9
    style Hub fill:#f9f9f9
    style SingleExp fill:#f9f9f9
    style Plotly fill:#f9f9f9
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:1-268](), [src/RLMatrix.Dashboard/Program.cs:1-89](), [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:1-310]()

## Client-Side Architecture

### SignalRDashboardClient Implementation

The `SignalRDashboardClient` class implements `IDashboardClient` and manages metric collection, data aggregation, and transmission to the dashboard server. It is instantiated in training code with a hub URL parameter.

```mermaid
graph TB
    subgraph Initialization["Client Initialization"]
        Constructor["SignalRDashboardClient()<br/>hubUrl parameter"]
        HubBuilder["HubConnectionBuilder<br/>WithUrl, WithAutomaticReconnect"]
        ExpId["_experimentId<br/>Guid.NewGuid()"]
        Callbacks["SetupCallbacks()<br/>SaveModel, LoadModel, SaveBuffer"]
    end
    
    subgraph Observables["Rx.NET Subjects"]
        EpisodeSubj["_episodeDataSubject<br/>BehaviorSubject"]
        ActorLossSubj["_actorLossSubject<br/>BehaviorSubject"]
        ActorLRSubj["_actorLearningRateSubject<br/>BehaviorSubject"]
        CriticLossSubj["_criticLossSubject<br/>BehaviorSubject"]
        CriticLRSubj["_criticLearningRateSubject<br/>BehaviorSubject"]
        KLSubj["_klDivergenceSubject<br/>BehaviorSubject"]
        EntropySubj["_entropySubject<br/>BehaviorSubject"]
        EpsilonSubj["_epsilonSubject<br/>BehaviorSubject"]
        LossSubj["_lossSubject<br/>BehaviorSubject"]
        LRSubj["_learningRateSubject<br/>BehaviorSubject"]
    end
    
    subgraph Aggregation["Data Aggregation"]
        CombineLatest["Observable.CombineLatest<br/>All optimization metrics"]
        WithLatestFrom["WithLatestFrom<br/>Episode + Optimization"]
        DataQueue["_dataQueue<br/>ConcurrentQueue&lt;ExperimentData&gt;"]
    end
    
    subgraph Transmission["Data Transmission"]
        SendTimer["_sendTimer<br/>1 second interval"]
        SendQueued["SendQueuedData()<br/>Batch up to 100 items"]
        HubSend["_hubConnection.SendAsync<br/>'AddDataBatch'"]
    end
    
    Constructor --> HubBuilder
    Constructor --> ExpId
    Constructor --> Callbacks
    Constructor --> EpisodeSubj
    Constructor --> ActorLossSubj
    Constructor --> ActorLRSubj
    Constructor --> CriticLossSubj
    Constructor --> CriticLRSubj
    Constructor --> KLSubj
    Constructor --> EntropySubj
    Constructor --> EpsilonSubj
    Constructor --> LossSubj
    Constructor --> LRSubj
    
    EpisodeSubj --> WithLatestFrom
    ActorLossSubj --> CombineLatest
    ActorLRSubj --> CombineLatest
    CriticLossSubj --> CombineLatest
    CriticLRSubj --> CombineLatest
    KLSubj --> CombineLatest
    EntropySubj --> CombineLatest
    EpsilonSubj --> CombineLatest
    LossSubj --> CombineLatest
    LRSubj --> CombineLatest
    
    CombineLatest --> WithLatestFrom
    WithLatestFrom --> DataQueue
    DataQueue --> SendTimer
    SendTimer --> SendQueued
    SendQueued --> HubSend
    
    style Constructor fill:#f9f9f9
    style CombineLatest fill:#f9f9f9
    style SendQueued fill:#f9f9f9
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:17-121]()

### Metric Update Methods

The client provides update methods that training agents call to publish metrics. These methods push values into `BehaviorSubject<T>` instances:

| Method | Parameter Type | Metric Description |
|--------|----------------|-------------------|
| `UpdateEpisodeData()` | `(double?, double?, int?)` | Reward, cumulative reward, episode length |
| `UpdateActorLoss()` | `double?` | Actor network loss (PPO) |
| `UpdateActorLearningRate()` | `double?` | Actor optimizer learning rate |
| `UpdateCriticLoss()` | `double?` | Critic network loss (PPO) |
| `UpdateCriticLearningRate()` | `double?` | Critic optimizer learning rate |
| `UpdateKLDivergence()` | `double?` | KL divergence between old/new policies |
| `UpdateEntropy()` | `double?` | Policy entropy (exploration measure) |
| `UpdateEpsilon()` | `double?` | Exploration epsilon (DQN) |
| `UpdateLoss()` | `double?` | General loss (DQN) |
| `UpdateLearningRate()` | `double?` | General learning rate (DQN) |

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:223-234](), [src/RLMatrix/DashboardClient/IDashboardClient.cs:40-49]()

### Data Aggregation with Rx.NET

The client uses Rx.NET reactive operators to combine metrics from multiple streams. The `Observable.CombineLatest()` operator aggregates optimization metrics, and `WithLatestFrom()` combines them with episode data. Each episode data update triggers the creation of an `ExperimentData` record containing all current metric values.

```mermaid
sequenceDiagram
    participant Agent as "PPO/DQN Agent"
    participant Client as "SignalRDashboardClient"
    participant EpSubj as "_episodeDataSubject"
    participant OptSubjs as "Optimization Subjects<br/>(Actor/Critic/etc.)"
    participant Combine as "CombineLatest"
    participant WithLatest as "WithLatestFrom"
    participant Queue as "_dataQueue"
    
    Agent->>Client: UpdateActorLoss(0.05)
    Client->>OptSubjs: OnNext(0.05)
    Note over OptSubjs,Combine: Latest values cached
    
    Agent->>Client: UpdateCriticLoss(0.12)
    Client->>OptSubjs: OnNext(0.12)
    
    Agent->>Client: UpdateEntropy(1.5)
    Client->>OptSubjs: OnNext(1.5)
    
    Agent->>Client: UpdateEpisodeData(150.0, 1500.0, 200)
    Client->>EpSubj: OnNext((150.0, 1500.0, 200))
    EpSubj->>WithLatest: Trigger
    WithLatest->>Combine: Get latest optimization values
    Combine-->>WithLatest: {ActorLoss: 0.05, CriticLoss: 0.12, ...}
    WithLatest->>Queue: Enqueue(ExperimentData)
    Note over Queue: {ExperimentId, Timestamp,<br/>Reward: 150.0, ActorLoss: 0.05,<br/>CriticLoss: 0.12, Entropy: 1.5, ...}
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:73-110]()

### Batching and Transmission

The `SendQueuedData()` method runs on a timer every second. It dequeues up to 100 `ExperimentData` items from `_dataQueue` and sends them as a batch via `_hubConnection.SendAsync("AddDataBatch", batch)`. This batching reduces network overhead while maintaining near-real-time updates.

The client implements automatic reconnection using `WithAutomaticReconnect()` with exponential backoff intervals (0ms, 5ms, 10ms, 30ms). On connection failure during send, data is re-enqueued and `AttemptReconnect()` retries up to 10 times.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:152-215]()

## Server-Side Components

### Dashboard Server Configuration

The dashboard server is an ASP.NET Core Blazor Server application configured in `Program.cs`. Key configuration includes:

| Configuration | Setting | Purpose |
|--------------|---------|---------|
| URLs | `https://localhost:7126`, `http://localhost:5069` | HTTPS and HTTP endpoints |
| SignalR Timeout | `ClientTimeoutInterval: 5 minutes` | Client inactivity timeout |
| Keep-Alive | `KeepAliveInterval: 3.5 minutes` | Ping frequency |
| Message Size | `MaximumReceiveMessageSize: 1 GB` | Large batch support |
| JSON Handling | `AllowNamedFloatingPointLiterals` | Handle NaN/Infinity in metrics |

The server registers:
- `IDashboardService` (singleton): Manages experiments and data streams
- `IExportService` (scoped): Generates CSV exports
- `Subject<ExperimentData>` (singleton): Data distribution hub

**Sources:** [src/RLMatrix.Dashboard/Program.cs:14-48]()

### SignalR Hub Endpoint

The `ExperimentDataHub` is mapped at `/experimentdatahub`. The hub receives batches from clients via the `AddDataBatch()` method and distributes them through the injected `Subject<ExperimentData>`.

**Sources:** [src/RLMatrix.Dashboard/Program.cs:64]()

### Dashboard Service

The `IDashboardService` interface manages experiment lifecycle and data retrieval:

```mermaid
graph LR
    subgraph Service["IDashboardService"]
        GetAll["GetAllExperiments()<br/>List&lt;(Guid, DateTime)&gt;"]
        GetStart["GetExperimentStartTime(Guid)<br/>DateTime"]
        GetData["GetExperimentDataAsync(Guid)<br/>Task&lt;List&lt;ExperimentData&gt;&gt;"]
        GetStream["GetExperimentDataStream(Guid)<br/>IObservable&lt;IList&lt;ExperimentData&gt;&gt;"]
    end
    
    subgraph Storage["Data Storage"]
        ExperimentDict["Dictionary&lt;Guid, List&lt;ExperimentData&gt;&gt;"]
        StartTimes["Dictionary&lt;Guid, DateTime&gt;"]
    end
    
    subgraph Distribution["Rx.NET Distribution"]
        MainSubj["Subject&lt;ExperimentData&gt;<br/>Injected from DI"]
        Filtered["Where(d => d.ExperimentId == id)"]
        Buffered["Buffer(TimeSpan.FromMilliseconds(100))"]
    end
    
    MainSubj --> Filtered
    Filtered --> Buffered
    Buffered --> GetStream
    
    GetAll --> ExperimentDict
    GetStart --> StartTimes
    GetData --> ExperimentDict
    
    MainSubj -.->|"Also persists"| ExperimentDict
    
    style GetStream fill:#f9f9f9
    style MainSubj fill:#f9f9f9
```

The service uses Rx.NET to filter and buffer data by experiment ID. The `GetExperimentDataStream()` method returns an `IObservable<IList<ExperimentData>>` that emits 100ms batches of new data for a specific experiment.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:1-310]()

## User Interface

### Experiment Selection

The `Index.razor` page displays a dropdown populated with all experiments via `DashboardService.GetAllExperiments()`. Experiments are labeled with their start time. Selecting an experiment instantiates a `SingleExperimentComponent` with the experiment's GUID.

```mermaid
graph TB
    IndexPage["Index.razor<br/>Main dashboard page"]
    DropDown["&lt;select&gt; element<br/>OnExperimentSelected()"]
    ExpList["_experiments<br/>List&lt;(Guid, DateTime)&gt;"]
    SingleComp["SingleExperimentComponent<br/>@ref='_currentExperimentComponent'"]
    Subscribe["SubscribeToExperiment()<br/>GetExperimentDataStream()"]
    RxSubscription["IDisposable subscription<br/>_subscriptions[experimentId]"]
    UpdateCharts["UpdateCharts(batch)<br/>Invoked on data"]
    
    IndexPage --> DropDown
    IndexPage --> ExpList
    IndexPage --> SingleComp
    DropDown -->|"Guid parsed"| Subscribe
    Subscribe --> RxSubscription
    RxSubscription -->|"batch emitted"| UpdateCharts
    UpdateCharts --> SingleComp
    
    style IndexPage fill:#f9f9f9
    style SingleComp fill:#f9f9f9
```

When an experiment is selected, `Index.razor` subscribes to the experiment's data stream via `DashboardService.GetExperimentDataStream()`. The subscription observes on the UI synchronization context and invokes `_currentExperimentComponent.UpdateCharts(batch)` for each batch.

**Sources:** [src/RLMatrix.Dashboard/Pages/Index.razor:117-189]()

### Chart Rendering with SingleExperimentComponent

The `SingleExperimentComponent` manages chart initialization and updates for a single experiment. It renders 12 potential charts in a 3-column grid:

**Chart Types:**
- `Reward`, `CumulativeReward`, `EpisodeLength`
- `KLDivergence`, `Entropy`
- `Epsilon`, `Loss`, `LearningRate`
- `ActorLoss`, `CriticLoss`, `ActorLearningRate`, `CriticLearningRate`

Charts are conditionally rendered based on whether data contains non-null values for each metric. The component maintains `_activeCharts` (a `HashSet<string>`) to track which charts have data.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:99-114]()

### Plotly.js Integration

The component uses JavaScript interop to invoke Plotly.js functions defined in `_Host.cshtml`:

| JavaScript Function | Purpose | Parameters |
|---------------------|---------|------------|
| `initChart()` | Initialize new chart | `elementId`, `title`, `xAxisTitle`, `yAxisTitle`, `initialData`, `layout` |
| `updateChart()` | Append new data points | `elementId`, `newData: {x: [], y: []}` |
| `disposeChart()` | Clean up chart | `elementId` |
| `resizeAll()` | Resize all charts | None |

Charts are created with `Plotly.newPlot()` and updated with `Plotly.react()`. The JavaScript maintains `window.chartData[elementId]` and `window.chartLayouts[elementId]` for state management. When data exceeds 1000 points, automatic thinning reduces the array by skipping points to maintain performance.

**Sources:** [src/RLMatrix.Dashboard/Pages/_Host.cshtml:7-74]()

### Real-time Chart Update Flow

```mermaid
sequenceDiagram
    participant Hub as "ExperimentDataHub"
    participant Subject as "Subject&lt;ExperimentData&gt;"
    participant Service as "IDashboardService"
    participant Index as "Index.razor"
    participant Single as "SingleExperimentComponent"
    participant JS as "JavaScript Interop"
    participant Plotly as "Plotly.js"
    
    Hub->>Subject: OnNext(dataPoint)
    Subject->>Service: Filtered & buffered
    Service->>Index: Observable emits batch
    Index->>Single: UpdateCharts(batch)
    
    loop For each data point in batch
        Single->>Single: Increment _currentEpisode
        Single->>Single: GetValueForChart(data, chartKey)
        Single->>Single: Add to batchedData[chartId]
    end
    
    loop For each chart with new data
        Single->>JS: InvokeVoidAsync("updateChart", chartId, newData)
        JS->>Plotly: Plotly.react(elementId, trace, layout)
        Plotly-->>JS: Chart updated
    end
```

The `UpdateCharts()` method processes batches efficiently by accumulating updates per chart before calling JavaScript. It batches JavaScript interop calls and uses `Task.WhenAll()` to update all charts concurrently.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:193-243]()

## Supported Metrics

### ExperimentData Record

The `ExperimentData` record defines all trackable metrics:

```mermaid
classDiagram
    class ExperimentData {
        +Guid ExperimentId
        +DateTime Timestamp
        +double? Reward
        +double? CumulativeReward
        +int? EpisodeLength
        +double? ActorLoss
        +double? ActorLearningRate
        +double? CriticLoss
        +double? CriticLearningRate
        +double? KLDivergence
        +double? Entropy
        +double? Epsilon
        +double? Loss
        +double? LearningRate
        +ToString() string
    }
```

All metrics are nullable to accommodate different algorithm types. PPO agents populate actor/critic fields, while DQN agents populate epsilon/loss/learningRate fields. The `ToString()` method provides console-friendly output with configurable static fields like `PrintReward`, `PrintEntropy`, etc.

**Sources:** [src/RLMatrix/DashboardClient/ExperimentData.cs:6-55]()

### Metric Categories

| Category | Metrics | Algorithm |
|----------|---------|-----------|
| Episode | `Reward`, `CumulativeReward`, `EpisodeLength` | All |
| Actor-Critic | `ActorLoss`, `ActorLearningRate`, `CriticLoss`, `CriticLearningRate` | PPO |
| Policy | `KLDivergence`, `Entropy` | PPO |
| Q-Learning | `Epsilon`, `Loss`, `LearningRate` | DQN |

## Data Export

### CSV Export Service

The `IExportService` interface provides `ExportExperimentDataAsCsv()` which generates CSV files from experiment data. The service:

1. Sorts data by timestamp
2. Creates CSV header with all metric columns
3. Enumerates data with episode numbers
4. Returns UTF-8 encoded byte array

CSV format includes columns: `Timestamp`, `Episode`, `Reward`, `CumulativeReward`, `EpisodeLength`, `ActorLoss`, `ActorLearningRate`, `CriticLoss`, `CriticLearningRate`, `KLDivergence`, `Entropy`, `Epsilon`, `Loss`, `LearningRate`.

**Sources:** [src/RLMatrix.Dashboard/Files/ExportService.cs:10-29]()

### Export UI Integration

The `SingleExperimentComponent` includes an "Export as CSV" button that:
1. Calls `ExportService.ExportExperimentDataAsCsv(_experimentData)`
2. Generates filename: `experiment_{ExperimentId}_{timestamp}.csv`
3. Invokes JavaScript: `saveAsFile(fileName, "text/csv", base64Content)`
4. JavaScript creates a blob and triggers browser download

The button disables during export to prevent duplicate requests, showing "Exporting..." text.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:265-294](), [src/RLMatrix.Dashboard/Pages/_Host.cshtml:76-84]()

## Remote Control Commands

### Callback Mechanism

The dashboard supports bidirectional communication through callback delegates registered in `SignalRDashboardClient`:

| Callback Property | Signature | Purpose |
|-------------------|-----------|---------|
| `SaveModel` | `Func<string, Task>` | Serialize model to specified path |
| `LoadModel` | `Func<string, Task>` | Deserialize model from path |
| `SaveBuffer` | `Func<string, Task>` | Serialize replay buffer to path |

Training code assigns these callbacks:
```csharp
dashboardClient.SaveModel = async (path) => await agent.SaveModel(path);
dashboardClient.LoadModel = async (path) => await agent.LoadModel(path);
dashboardClient.SaveBuffer = async (path) => await agent.SaveMemory(path);
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:236-244](), [src/RLMatrix/DashboardClient/IDashboardClient.cs:23-39]()

### SignalR Invocation

The hub connection registers handlers using `_hubConnection.On<string>()`:
- `On("SaveModel", path => _ = SaveModel?.Invoke(path))`
- `On("LoadModel", path => _ = LoadModel?.Invoke(path))`
- `On("SaveBuffer", path => _ = SaveBuffer?.Invoke(path))`

The dashboard UI can invoke these by calling hub methods that broadcast to specific clients, enabling remote experiment control during training.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:240-244]()

## Connection Management

### Automatic Reconnection

The `HubConnectionBuilder` configures automatic reconnection with custom retry intervals: 0s, 5ms, 10ms, 30ms. The client tracks connection state with `_isConnected` and `_hasEverConnected` flags.

On connection close, the `Closed` event handler triggers `AttemptReconnect()`, which retries up to 10 times with 1ms delays between attempts. Failed sends during disconnection re-enqueue data to prevent loss.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:55-68](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:112-215]()

### Certificate Validation

For development, the client bypasses SSL certificate validation:
```csharp
options.HttpMessageHandlerFactory = (message) =>
{
    if (message is HttpClientHandler clientHandler)
    {
        clientHandler.ServerCertificateCustomValidationCallback = 
            (sender, certificate, chain, sslPolicyErrors) => true;
    }
    return message;
};
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:58-65](), [src/RLMatrix.Dashboard/Program.cs:20-26]()

### Browser Auto-Launch

The server automatically opens the dashboard in the default browser on startup using platform-specific commands (`Process.Start()` on Windows, `xdg-open` on Linux).

**Sources:** [src/RLMatrix.Dashboard/Program.cs:67-88]()

---

