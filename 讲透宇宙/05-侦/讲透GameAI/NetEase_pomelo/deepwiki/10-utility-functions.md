<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 10 Utility Functions · fetched 2026-11-12 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/util/appUtil.js
- lib/util/utils.js

</details>



## Overview

This document details the utility functions provided by Pomelo that support application configuration, component management, string manipulation, network operations, and other common tasks. These utilities serve as the foundational building blocks that enable Pomelo's modular architecture to function efficiently.

Pomelo provides two main utility modules:
- `appUtil.js`: Functions focused on application configuration and component lifecycle management
- `utils.js`: General-purpose utilities for common operations

Sources: [lib/util/appUtil.js:1-263](), [lib/util/utils.js:1-352]()

## Utility Functions Architecture

The utility functions in Pomelo are organized into distinct categories that support different aspects of the framework's functionality.

```mermaid
graph TD
    subgraph "Pomelo Utility Functions"
        AppUtils["Application Utilities<br>(appUtil.js)"]
        GenUtils["General Utilities<br>(utils.js)"]
    end
    
    subgraph "Application Utilities"
        AppUtils --> Config["Configuration Functions"]
        AppUtils --> CompMgmt["Component Management"]
        AppUtils --> Lifecycle["Lifecycle Functions"]
    end
    
    subgraph "General Utilities"
        GenUtils --> StringUtil["String Utilities"]
        GenUtils --> NetworkUtil["Network Utilities"]
        GenUtils --> ObjectUtil["Object Utilities"]
        GenUtils --> CallbackUtil["Callback Handling"]
    end
    
    Config --> defaultConfig["defaultConfiguration()"]
    Config --> parseArgs["parseArgs()"]
    Config --> setupEnv["setupEnv()"]
    Config --> loadServers["loadServers()"]
    Config --> loadMaster["loadMaster()"]
    
    CompMgmt --> loadDefaultComp["loadDefaultComponents()"]
    CompMgmt --> stopComps["stopComps()"]
    CompMgmt --> optComponents["optComponents()"]
    
    Lifecycle --> loadLifecycle["loadLifecycle()"]
    
    StringUtil --> endsWith["endsWith()"]
    StringUtil --> startsWith["startsWith()"] 
    StringUtil --> hasChineseChar["hasChineseChar()"]
    StringUtil --> unicodeToUtf8["unicodeToUtf8()"]
    StringUtil --> format["format()"]
    
    NetworkUtil --> ping["ping()"]
    NetworkUtil --> checkPort["checkPort()"]
    NetworkUtil --> isLocal["isLocal()"]
    
    ObjectUtil --> size["size()"]
    ObjectUtil --> extends["extends()"]
    ObjectUtil --> arrayDiff["arrayDiff()"]
    ObjectUtil --> isObject["isObject()"]
    ObjectUtil --> loadCluster["loadCluster()"]
    
    CallbackUtil --> invokeCallback["invokeCallback()"]
```

Sources: [lib/util/appUtil.js:10-262](), [lib/util/utils.js:8-351]()

## Application Utilities (appUtil.js)

The application utilities in `appUtil.js` focus on configuring and managing the Pomelo application lifecycle. These utilities handle server configuration, component loading and management, and application initialization.

### Configuration Functions

#### defaultConfiguration

The `defaultConfiguration` function initializes the application configuration by parsing command line arguments, setting up the environment, loading master and server configurations, and configuring the logger.

```javascript
module.exports.defaultConfiguration = function(app) {
  var args = parseArgs(process.argv);
  setupEnv(app, args);
  loadMaster(app);
  loadServers(app);
  processArgs(app, args);
  configLogger(app);
  loadLifecycle(app);
};
```

Sources: [lib/util/appUtil.js:13-21]()

#### parseArgs

Parses command line arguments into a structured object for application configuration.

Sources: [lib/util/appUtil.js:222-243]()

#### setupEnv

Sets up the application environment (development, production, etc.).

Sources: [lib/util/appUtil.js:193-195]()

#### loadServers

Loads server configurations from the `config/servers.json` file.

Sources: [lib/util/appUtil.js:130-150]()

#### loadMaster

Loads master server configuration from the `config/master.json` file.

Sources: [lib/util/appUtil.js:155-158]()

### Component Management Functions

#### loadDefaultComponents

Loads the default components for a Pomelo application based on its server type (master, frontend, or backend).

```javascript
module.exports.loadDefaultComponents = function(app) {
  // Different components are loaded based on server type
  if (app.serverType === Constants.RESERVED.MASTER) {
    app.load(pomelo.master, app.get('masterConfig'));
  } else {
    // Load common components
    app.load(pomelo.proxy, app.get('proxyConfig'));
    // Load frontend-specific components if needed
    if (app.isFrontend()) {
      app.load(pomelo.connection, app.get('connectionConfig'));
      app.load(pomelo.connector, app.get('connectorConfig'));
      app.load(pomelo.session, app.get('sessionConfig'));
      app.load(pomelo.pushScheduler, app.get('pushSchedulerConfig'));
    }
    // Load backend components
    app.load(pomelo.backendSession, app.get('backendSessionConfig'));
    app.load(pomelo.channel, app.get('channelConfig'));
    app.load(pomelo.server, app.get('serverConfig'));
  }
  // Common component for all server types
  app.load(pomelo.monitor, app.get('monitorConfig'));
};
```

Sources: [lib/util/appUtil.js:45-71]()

#### stopComps

Stops components recursively, calling each component's `stop` method if it exists.

Sources: [lib/util/appUtil.js:81-95]()

#### optComponents

Applies a method (like start, stop) to a list of components sequentially.

```javascript
module.exports.optComponents = function(comps, method, cb) {
  async.forEachSeries(comps, function(comp, done) {
    if (typeof comp[method] === 'function') {
      compmethod;
    } else {
      done();
    }
  }, function(err) {
    utils.invokeCallback(cb, err);
  });
};
```

Sources: [lib/util/appUtil.js:106-125]()

## General Utilities (utils.js)

The general utilities in `utils.js` provide common functionality used throughout the Pomelo framework.

### Callback Handling

#### invokeCallback

Safely invokes a callback function if it exists, with variable number of arguments.

```javascript
utils.invokeCallback = function(cb) {
  if (typeof cb === 'function') {
    var len = arguments.length;
    // Optimized for common cases (1-4 arguments)
    if(len == 1) {
      return cb();
    }
    if(len == 2) {
      return cb(arguments[1]);
    }
    // For more arguments, create an array and apply
    var args = Array(len - 1);
    for (i = 1; i < len; i++)
      args[i - 1] = arguments[i];
    cb.apply(null, args);
  }
};
```

Sources: [lib/util/utils.js:13-38]()

### String Utilities

```mermaid
flowchart LR
    Input["Input String"] --> StringOps["String Operations"]
    
    subgraph "StringOps"
        startsWith["startsWith()"]
        endsWith["endsWith()"]
        hasChineseChar["hasChineseChar()"]
        unicodeToUtf8["unicodeToUtf8()"]
    end
    
    StringOps --> Result["Processed Result"]
```

Sources: [lib/util/utils.js:56-180]()

#### startsWith / endsWith

Check if a string starts or ends with a given prefix or suffix.

Sources: [lib/util/utils.js:56-74]()

#### hasChineseChar

Checks if a string contains Chinese characters using a regular expression.

Sources: [lib/util/utils.js:125-131]()

#### unicodeToUtf8

Transforms unicode characters to UTF-8 encoding, handling various Unicode ranges.

Sources: [lib/util/utils.js:136-180]()

#### format

Formats a date into a string with custom patterns.

Sources: [lib/util/utils.js:97-120]()

### Object Utilities

#### size

Counts the non-function properties in an object.

```javascript
utils.size = function(obj) {
  var count = 0;
  for (var i in obj) {
    if (obj.hasOwnProperty(i) && typeof obj[i] !== 'function') {
      count++;
    }
  }
  return count;
};
```

Sources: [lib/util/utils.js:43-51]()

#### extends

Extends an object with properties from another object.

Sources: [lib/util/utils.js:304-313]()

#### arrayDiff

Compares two arrays and returns elements from the first array that aren't in the second.

Sources: [lib/util/utils.js:79-92]()

#### isObject

Checks if a value is an object (and not null).

Sources: [lib/util/utils.js:349-351]()

### Network Utilities

```mermaid
sequenceDiagram
    participant App as "Pomelo Application"
    participant Utils as "Network Utils"
    participant Exec as "Child Process Exec"
    participant Host as "Remote Host"
    
    App->>Utils: ping(host, callback)
    
    alt Host is local
        Utils->>App: callback(true)
    else Host is remote
        Utils->>Exec: exec("ping -w 15 " + host)
        Exec->>Host: Ping Request
        Host->>Exec: Ping Response
        Exec->>Utils: Result
        
        alt Ping successful
            Utils->>App: callback(true)
        else Ping failed
            Utils->>App: callback(false)
        end
    end
    
    App->>Utils: checkPort(server, callback)
    Utils->>Exec: Generate and execute command
    Exec->>Host: Check if port is in use
    Host->>Exec: Port status
    Exec->>Utils: Result
    
    alt Port in use
        Utils->>App: callback("busy")
    else Port free
        Utils->>App: callback("leisure")
    else Error occurred
        Utils->>App: callback("error")
    end
```

Sources: [lib/util/utils.js:186-251]()

#### ping

Pings a server to check if the network is available.

Sources: [lib/util/utils.js:186-199]()

#### checkPort

Checks if a server port is available (not in use).

Sources: [lib/util/utils.js:205-251]()

#### isLocal

Determines if a host is local based on IP address.

Sources: [lib/util/utils.js:253-260]()

### Server Utilities

#### loadCluster

Loads a cluster of servers by creating multiple server instances based on a template configuration.

Sources: [lib/util/utils.js:266-302]()

#### headHandler

Parses a network packet header to extract the payload length.

Sources: [lib/util/utils.js:315-324]()

## Application Lifecycle Utility Flow

The following diagram illustrates how utility functions participate in the Pomelo application lifecycle:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant AppUtil as "appUtil.js"
    participant Utils as "utils.js"
    participant Components as "Components"
    
    App->>AppUtil: defaultConfiguration(app)
    AppUtil->>AppUtil: parseArgs(process.argv)
    AppUtil->>AppUtil: setupEnv(app, args)
    AppUtil->>AppUtil: loadMaster(app)
    AppUtil->>AppUtil: loadServers(app)
    AppUtil->>AppUtil: processArgs(app, args)
    AppUtil->>AppUtil: configLogger(app)
    AppUtil->>AppUtil: loadLifecycle(app)
    
    App->>AppUtil: loadDefaultComponents(app)
    AppUtil->>App: app.load(components)
    
    App->>AppUtil: startByType(app)
    
    App->>AppUtil: optComponents(comps, "start")
    AppUtil->>Components: comp.start()
    AppUtil->>Utils: invokeCallback(cb)
    
    App->>AppUtil: optComponents(comps, "afterStart")
    AppUtil->>Components: comp.afterStart()
    AppUtil->>Utils: invokeCallback(cb)
    
    App->>AppUtil: stopComps(comps)
    AppUtil->>Components: comp.stop()
    AppUtil->>AppUtil: stopComps() (recursively)
    AppUtil->>Utils: invokeCallback(cb)
```

Sources: [lib/util/appUtil.js:13-125](), [lib/util/utils.js:13-38]()

## Usage Examples

### Application Configuration

```javascript
// In app.js
var pomelo = require('pomelo');
var app = pomelo.createApp();

// The appUtil.defaultConfiguration is called internally
app.configure('production', 'master', function() {
  // Master server configuration
});

app.configure('production', 'connector', function() {
  // Connector server configuration
});

app.start();
```

### Component Lifecycle Management

```javascript
// Custom component with lifecycle methods
var component = {
  start: function(cb) {
    // Initialize the component
    cb();
  },
  afterStart: function(cb) {
    // Do something after all components have started
    cb();
  },
  stop: function(force, cb) {
    // Clean up resources
    cb();
  }
};

// The following would be called internally by Pomelo
appUtil.optComponents([component], 'start', function(err) {
  if (err) {
    console.error('Failed to start component:', err);
  }
});

// When shutting down
appUtil.stopComps([component], 0, false, function() {
  console.log('Component stopped');
});
```

### Using Network Utilities

```javascript
var utils = require('./lib/util/utils');

// Check if a server is reachable
utils.ping('game-server.example.com', function(reachable) {
  if (reachable) {
    console.log('Server is reachable');
  } else {
    console.log('Server is not reachable');
  }
});

// Check if a port is available
var server = {host: 'localhost', port: 3010};
utils.checkPort(server, function(status) {
  if (status === 'leisure') {
    console.log('Port is available');
  } else if (status === 'busy') {
    console.log('Port is in use');
  } else {
    console.log('Error checking port');
  }
});
```

## Related Documentation

For information about the application component system that utilizes these utilities, see [Component System](#2.2).

For details on the server architecture that these utilities support, see [Server Management](#3).

For information about session and channel management that rely on these utilities, see [Session Management](#5) and [Messaging and Channels](#6).