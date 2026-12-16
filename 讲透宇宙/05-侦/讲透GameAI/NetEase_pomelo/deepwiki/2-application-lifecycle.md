<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 2 Application Lifecycle · fetched 2026-11-12 -->

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- History.md
- lib/application.js
- lib/pomelo.js
- lib/util/appUtil.js
- lib/util/constants.js
- package.json

</details>



This page documents the lifecycle of a Pomelo application, focusing on how an application is created, initialized, configured, started, and stopped. It explains the various states an application goes through and the operations that occur at each stage.

For information about configuration specifics, see [Configuration](#2.1). For details about the component system, see [Component System](#2.2).

## Overview

The Pomelo application lifecycle defines the sequence of states and operations that occur during an application's existence. Understanding this lifecycle is essential for proper application initialization, configuration, and graceful shutdown.

```mermaid
stateDiagram-v2
    [*] --> "Created": "new Application()"
    "Created" --> "Initialized": "init(opts)"
    "Initialized" --> "Starting": "start()"
    "Starting" --> "Started": "afterStart()"
    "Started" --> "Running"
    
    "Running" --> "Stopping": "stop()"
    "Stopping" --> "Stopped": "Components stopped"
    "Stopped" --> [*]
    
    note right of "Initialized"
        - Load configurations
        - Set up environment
    end note
    
    note right of "Starting"
        - Load components
        - Start components
    end note
    
    note right of "Started"
        - Execute afterStart callbacks
        - Emit start events
    end note
```

Sources: [lib/application.js:29-33](), [lib/application.js:361-389](), [lib/application.js:397-422](), [lib/application.js:429-463]()

## Application Creation

Creating a Pomelo application is the first step in the lifecycle. This is done using the `createApp()` method.

```javascript
const pomelo = require('pomelo');
const app = pomelo.createApp();
```

Internally, the `createApp()` method initializes the application by calling the `init()` method on the application object.

Sources: [lib/pomelo.js:74-79]()

## Application Initialization

When an application is initialized, the following operations occur:

1. Initialize data structures for components and settings
2. Set up the event emitter for application events
3. Initialize server information
4. Apply default configuration

After initialization, the application enters the `STATE_INITED` state.

```mermaid
graph TD
    A["createApp(opts)"] --> B["app.init(opts)"]
    B --> C["Initialize data structures"]
    C --> D["Set up event emitter"]
    D --> E["Initialize server info"]
    E --> F["appUtil.defaultConfiguration()"]
    F --> G["app.state = STATE_INITED"]
    
    subgraph "defaultConfiguration"
        F1["Parse command line args"] --> F2["Setup environment"]
        F2 --> F3["Load master config"]
        F3 --> F4["Load servers config"]
        F4 --> F5["Process command args"]
        F5 --> F6["Configure logger"]
        F6 --> F7["Load lifecycle callbacks"]
    end
    
    F --> F1
```

Sources: [lib/application.js:40-67](), [lib/util/appUtil.js:13-21]()

## Application Configuration

After initialization, the application can be configured using various methods:

- `app.set(key, value)` - Set a configuration value
- `app.get(key)` - Get a configuration value
- `app.configure(env, type, callback)` - Configure for specific environments and server types
- `app.loadConfig(key, path)` - Load configuration from a file
- `app.loadConfigBaseApp(key, path, reload)` - Load configuration with environment support

The `configure()` method is particularly useful for setting up environment-specific configuration:

```javascript
app.configure('development', function() {
  // Configuration for development environment
});

app.configure('production', 'connector', function() {
  // Configuration for connector servers in production
});
```

Sources: [lib/application.js:484-493](), [lib/application.js:502-504](), [lib/application.js:576-594](), [lib/application.js:304-311](), [lib/application.js:265-294]()

## Starting the Application

Starting a Pomelo application is done by calling the `start()` method, which triggers a series of operations:

1. Record the start time
2. Start servers by type (if needed)
3. Load default components
4. Execute the `beforeStartup` lifecycle callback (if defined)
5. Start all loaded components
6. Change state to `STATE_START`
7. Call `afterStart()` method

```mermaid
sequenceDiagram
    participant App as "Application"
    participant AppUtil as "appUtil"
    participant Components as "Components"
    participant Lifecycle as "Lifecycle Callbacks"
    
    App->>App: "start(cb)"
    App->>App: "this.startTime = Date.now()"
    App->>AppUtil: "startByType(app, function)"
    AppUtil-->>App: "Servers started if needed"
    App->>AppUtil: "loadDefaultComponents(app)"
    AppUtil-->>App: "Default components loaded"
    
    opt beforeStartup callback exists
        App->>Lifecycle: "beforeStartup(app, startUp)"
        Lifecycle-->>App: "Execute callback"
    end
    
    App->>AppUtil: "optComponents(loaded, 'start', function)"
    AppUtil->>Components: "Execute start() on each component"
    Components-->>AppUtil: "Components started"
    AppUtil-->>App: "All components started"
    
    App->>App: "state = STATE_START"
    App->>App: "afterStart(cb)"
```

Sources: [lib/application.js:361-389](), [lib/util/appUtil.js:26-40](), [lib/util/appUtil.js:45-71]()

## After Start

The `afterStart()` method completes the startup process:

1. Execute `afterStart()` on all loaded components
2. Change state to `STATE_STARTED`
3. Execute the `afterStartup` lifecycle callback (if defined)
4. Calculate and log the startup time
5. Emit the `START_SERVER` event

Sources: [lib/application.js:397-422]()

## Component Loading

Components are loaded using the `app.load()` method. Pomelo automatically loads default components based on the server type:

- Master server: `master` component
- All other servers: `proxy`, `remote` (if port exists), `backendSession`, `channel`, `server`, `monitor`
- Frontend servers additionally: `connection`, `connector`, `session`, `pushScheduler`

```mermaid
graph TD
    subgraph "Application"
        App["app.load(component, opts)"] --> Loaded["this.loaded.push(component)"]
        App --> Named["this.components[name] = component"]
    end
    
    subgraph "Component Types"
        Master["Master Component"] 
        Proxy["Proxy Component"]
        Remote["Remote Component"]
        Connection["Connection Component"]
        Connector["Connector Component"]
        Session["Session Component"]
        PushScheduler["Push Scheduler Component"]
        BackendSession["Backend Session Component"]
        Channel["Channel Component"]
        Server["Server Component"]
        Monitor["Monitor Component"]
    end
    
    subgraph "Component Loading Logic"
        LoadDefault["appUtil.loadDefaultComponents()"]
        IsMaster{"if serverType === 'master'"}
        HasPort{"if server has port"}
        IsFrontend{"if app.isFrontend()"}
        
        LoadDefault --> IsMaster
        IsMaster -- "Yes" --> Master
        IsMaster -- "No" --> Proxy
        IsMaster -- "No" --> HasPort
        HasPort -- "Yes" --> Remote
        IsMaster -- "No" --> IsFrontend
        IsFrontend -- "Yes" --> Connection
        IsFrontend -- "Yes" --> Connector
        IsFrontend -- "Yes" --> Session
        IsFrontend -- "Yes" --> PushScheduler
        IsMaster -- "No" --> BackendSession
        IsMaster -- "No" --> Channel
        IsMaster -- "No" --> Server
        LoadDefault --> Monitor
    end
```

Sources: [lib/application.js:223-254](), [lib/util/appUtil.js:45-71]()

## Stopping the Application

Stopping a Pomelo application is done by calling the `stop()` method, which:

1. Changes state to `STATE_STOPED`
2. Sets a timer to force exit if graceful shutdown takes too long
3. Executes the `beforeShutdown` lifecycle callback (if defined)
4. Stops all loaded components in reverse order
5. Clears the shutdown timer
6. Forces exit if required

```mermaid
sequenceDiagram
    participant App as "Application"
    participant AppUtil as "appUtil"
    participant Components as "Components"
    participant Lifecycle as "Lifecycle Callbacks"
    
    App->>App: "stop(force)"
    App->>App: "state = STATE_STOPED"
    App->>App: "Set stopTimer (3 seconds)"
    
    opt beforeShutdown callback exists
        App->>Lifecycle: "beforeShutdown(app, shutDown, cancelTimer)"
        Lifecycle-->>App: "Execute callback"
    else if beforeStopHook exists
        App->>App: "Execute beforeStopHook"
    else 
        App->>App: "Execute shutDown()"
    end
    
    App->>AppUtil: "stopComps(loaded, 0, force, function)"
    AppUtil->>Components: "Execute stop() on each component"
    Components-->>AppUtil: "Components stopped"
    AppUtil-->>App: "All components stopped"
    
    App->>App: "cancelShutDownTimer()"
    
    opt force is true
        App->>App: "process.exit(0)"
    end
```

Sources: [lib/application.js:429-463](), [lib/util/appUtil.js:81-95]()

## Lifecycle Callbacks

Pomelo provides a mechanism for executing custom code at specific points in the application lifecycle. These callbacks are defined in a `lifecycle.js` file in the server directory.

```javascript
// app/servers/[serverType]/lifecycle.js
module.exports = {
  beforeStartup: function(app, cb) {
    // Called before components are started
    // Do initialization work here
    cb();
  },
  afterStartup: function(app, cb) {
    // Called after components are started
    // Setup is complete, app is ready to serve
    cb();
  },
  beforeShutdown: function(app, shutDown, cancelShutDownTimer) {
    // Called before components are stopped
    // Do cleanup work here
    shutDown();
  }
};
```

These callbacks are loaded during application initialization and stored in the `lifecycleCbs` object of the application.

Sources: [lib/util/constants.js:87-92](), [lib/util/appUtil.js:249-262](), [lib/application.js:382-387](), [lib/application.js:403-417](), [lib/application.js:455-457]()

## Component Lifecycle Methods

Components in Pomelo have their own lifecycle methods that are called during the application lifecycle:

- `start(cb)` - Called when the application starts
- `afterStart(cb)` - Called after all components have started
- `stop(force, cb)` - Called when the application stops

When implementing a custom component, you should provide these methods to ensure proper initialization and cleanup:

```javascript
module.exports = function(app, opts) {
  return new MyComponent(app, opts);
};

var MyComponent = function(app, opts) {
  this.app = app;
  this.opts = opts;
};

MyComponent.prototype.start = function(cb) {
  // Initialize component
  cb();
};

MyComponent.prototype.afterStart = function(cb) {
  // Do post-initialization work
  cb();
};

MyComponent.prototype.stop = function(force, cb) {
  // Clean up resources
  cb();
};
```

Sources: [lib/util/appUtil.js:106-125](), [lib/util/appUtil.js:81-95]()

## Application Lifecycle State Transitions

The application state transitions through clearly defined states:

| State | Value | Description |
|-------|-------|-------------|
| `STATE_INITED` | 1 | Application has been initialized |
| `STATE_START` | 2 | Application has started components |
| `STATE_STARTED` | 3 | Application has completed afterStart |
| `STATE_STOPED` | 4 | Application has been stopped |

These states help ensure that operations occur in the correct sequence and prevent operations from being performed when the application is in an inappropriate state.

Sources: [lib/application.js:29-33]()

## Error Handling During Lifecycle

Errors during the lifecycle are properly propagated to callbacks:

- Errors during `start()` prevent calling `afterStart()`
- Errors during component operations are logged and passed to callbacks
- During shutdown, errors from components are ignored to ensure all components are stopped

Sources: [lib/application.js:372-378](), [lib/util/appUtil.js:115-122](), [lib/util/appUtil.js:90]()

## Example: Complete Application Lifecycle

Below is an example illustrating a complete Pomelo application lifecycle:

```javascript
// Create and configure application
const pomelo = require('pomelo');
const app = pomelo.createApp();

app.configure('development', function() {
  // Configuration for development
});

// Start the application
app.start(function(err) {
  if (err) {
    console.error('Failed to start application:', err);
    return;
  }
  console.log('Application started successfully');
  
  // Application is now running...
  
  // Later, gracefully stop the application
  process.on('SIGINT', function() {
    app.stop();
  });
});
```

## Conclusion

The Pomelo application lifecycle provides a structured approach to application initialization, configuration, startup, and shutdown. By understanding this lifecycle, developers can properly set up their applications, handle resources correctly, and ensure graceful shutdown when needed.

---

