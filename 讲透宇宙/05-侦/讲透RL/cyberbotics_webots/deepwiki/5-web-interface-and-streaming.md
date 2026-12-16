<!-- source: DeepWiki mcp.deepwiki.com · repo cyberbotics/webots · page 5 Web Interface and Streaming · fetched 2026-11-13 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/web/wwi/.gitignore](resources/web/wwi/.gitignore)
- [resources/web/wwi/webots.js](resources/web/wwi/webots.js)
- [src/webots/core/WbHttpReply.cpp](src/webots/core/WbHttpReply.cpp)
- [src/webots/core/WbHttpReply.hpp](src/webots/core/WbHttpReply.hpp)
- [src/webots/engine/WbAnimationRecorder.cpp](src/webots/engine/WbAnimationRecorder.cpp)
- [src/webots/engine/WbAnimationRecorder.hpp](src/webots/engine/WbAnimationRecorder.hpp)
- [src/webots/gui/WbMultimediaStreamingLimiter.cpp](src/webots/gui/WbMultimediaStreamingLimiter.cpp)
- [src/webots/gui/WbMultimediaStreamingLimiter.hpp](src/webots/gui/WbMultimediaStreamingLimiter.hpp)
- [src/webots/gui/WbMultimediaStreamingServer.cpp](src/webots/gui/WbMultimediaStreamingServer.cpp)
- [src/webots/gui/WbMultimediaStreamingServer.hpp](src/webots/gui/WbMultimediaStreamingServer.hpp)

</details>



The Web Interface system in Webots provides capabilities for accessing and interacting with Webots simulations through a web browser. This enables remote simulation access without installing the desktop application, allows sharing simulations with others, and facilitates the creation of custom web-based user interfaces for robots.

For information about the desktop application interface, see [Graphical User Interface](#4), and for details about robot-specific windows, see [Robot Windows](#4.2).

## Architecture Overview

The Web Interface is structured as a client-server system with components running in the user's browser and on the server-side where Webots instances are executed.

### Web Interface Architecture

```mermaid
graph TD
    subgraph "ClientSide"
        WebView["webots.View"] --> W3dScene["W3dScene"]
        WebView --> ServerJS["Server.js"]
        WebView --> StreamJS["Stream.js"]
        WebView --> MouseEventsJS["MouseEvents.js"]
        WebView --> AnimationJS["Animation.js"]
        
        W3dScene --> ImageLoaderJS["ImageLoader.js"]
        W3dScene --> MeshLoaderJS["MeshLoader.js"]
        W3dScene --> WbCadShape["WbCadShape.js"]
    end
    
    subgraph "ServerSide"
        SimServer["Simulation Server"]
        SessionServer["Session Server"]
        WebotsInstance["Webots Instance"]
        ProjectFiles["Project Files"]
    end
    
    ServerJS --> SessionServer
    StreamJS --> SimServer
    SimServer --> WebotsInstance
    SessionServer --> ProjectFiles
    WebotsInstance --> ProjectFiles
    
    ImageLoaderJS --> SimServer
    MeshLoaderJS --> SimServer
```

Sources: [resources/web/wwi/webots.js:1-12](), [resources/web/wwi/Server.js:1-5]()

### Communication Flow

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant View as "webots.View"
    participant Server as "Server.js"
    participant Session as "Session Server"
    participant Stream as "Stream.js"
    participant Webots as "Webots Instance"
    
    Browser->>View: create View(element)
    Browser->>View: open(url)
    View->>Server: connect()
    Server->>Session: fetch(url)
    Session-->>Server: WebSocket URL
    Server->>Session: socket.open()
    Session-->>Server: "webots:ws://..." message
    Server->>Stream: create Stream(url)
    Stream->>Webots: connect()
    
    loop Simulation Loop
        Webots-->>Stream: Scene updates
        Stream-->>View: Update 3D scene
        Browser->>View: User interaction
        View->>Stream: Send commands
        Stream->>Webots: Execute commands
    end
    
    Browser->>View: close()
    View->>Server: socket.close()
    View->>Stream: close()
```

Sources: [resources/web/wwi/webots.js:130-232](), [resources/web/wwi/Server.js:31-65]()

## Key Components

### webots.View Class

The `webots.View` class serves as the main entry point for creating a 3D view of a Webots simulation on a web page. It handles initialization, WebSocket connections, 3D rendering, and user interactions.

```mermaid
classDiagram
    class WebView {
        -isWebSocketProtocol
        -server
        -w3dDiv
        +constructor(view3D, mobile)
        +setTimeout(timeout)
        +setAnimation(animation, gui, loop, raw)
        +open(url, mode, thumbnail, raw)
        +close()
        -updateWorldList(currentWorld, worlds)
        -setLabel(properties)
        -removeLabels()
        -resetSimulation()
        -quitSimulation()
        -destroyWorld()
    }
    
    class Server {
        -httpServerUrl
        -project
        -onready
        -repository
        -url
        -view
        -worldFile
        +constructor(url, view, onready)
        +connect()
        -onError()
        -onOpen(event)
        -onMessage(event)
    }
    
    class Stream {
        +connect()
        +close()
    }
    
    class W3dScene {
        +init(texturePathPrefix)
        +loadWorldFile(url, callback, progress)
        +loadRawWorldFile(url, callback, progress)
        +resize()
        +destroyWorld()
    }
    
    WebView --> Server : creates
    WebView --> Stream : creates
    WebView --> W3dScene : creates
    WebView --> MouseEvents : uses
```

Sources: [resources/web/wwi/webots.js:38-350]()

The `webots.View` class is instantiated with an HTML element that will contain the 3D view and supports multiple operational modes:

```javascript
// Example: Initialize from a Webots streaming server
const view = new webots.View(document.getElementById('myDiv'));
view.open('ws://localhost:80/simple/worlds/simple.wbt');
// or view.open('ws://localhost:80');
// or view.open('file.w3d');
```

Sources: [resources/web/wwi/webots.js:15-34]()

### Server Communication

The `Server.js` module manages communication with the session server, which handles user sessions and launches Webots instances. The server connection process works as follows:

1. Client connects to the session server URL
2. Session server returns a WebSocket URL
3. Client establishes a WebSocket connection to that URL
4. Messages are exchanged to control the simulation and receive updates

The server supports different URL formats:
- `wss://domain/project/worlds/world.wbt` - Direct connection to a world file
- `https://domain/session?url=github-link-to-world` - GitHub-hosted world files

Sources: [resources/web/wwi/Server.js:6-127]()

### Stream Handling

The Stream component manages real-time data streaming between the Webots instance and the web client. This includes:

- 3D scene geometry and textures
- Simulation state updates
- Sensor data from robots
- Custom messages from robot controllers

Robot controllers can send data to the web interface using the `robot.wwiSendText()` method:

```python
# Example: Sending an image from a robot controller to the web interface
def sendDeviceImage(robot, device):
    # Save device image to a file
    # ...
    # Convert to base64 and send to web interface
    robot.wwiSendText("image[" + deviceName + "]:data:image/jpeg;base64," + fileString64)
```

Sources: [projects/samples/robotbenchmark/visual_tracking/controllers/visual_tracking/visual_tracking.py:34-49]()

## Initialization and Connection Process

When a user accesses a Webots simulation through the web interface, the following sequence occurs:

1. The `webots.View` object is created with a target HTML element
2. The `open()` method is called with a URL to a simulation
3. If the URL uses a WebSocket protocol (`ws://` or `wss://`):
   - A connection to the session server is established
   - The session server starts a Webots instance
   - A WebSocket connection is created for streaming data
4. If the URL points to a `.w3d` file:
   - The file is loaded directly into the browser
   - No server connection is required
5. The 3D scene is initialized and rendered
6. User interaction becomes available

The connection process handles different URL formats and authentication methods:

```javascript
open(url, mode, thumbnail, raw) {
  this.url = url;
  // Default to w3d mode if not specified
  if (typeof mode === 'undefined')
    mode = 'w3d';
  this.mode = mode;
  // ...
  this.#isWebSocketProtocol = this.url.startsWith('ws://') || this.url.startsWith('wss://') || this.url.endsWith('.wbt');
  // ...
  if (this.#isWebSocketProtocol) {
    if (this.url.endsWith('.wbt')) {
      this.#server = new Server(this.url, this, finalizeWorld);
      this.#server.connect();
    } else {
      // ...streaming setup...
    }
  } else {
    // Load a .w3d file
    // ...
  }
}
```

Sources: [resources/web/wwi/webots.js:130-232]()

## User Interaction

The Web Interface provides several mechanisms for user interaction:

### Mouse and Touch Controls

The `MouseEvents.js` module handles user input for camera control and object selection:

- Pan, rotate, and zoom the camera view
- Select objects in the scene
- Interact with custom UI elements

### Labels and Annotations

The interface supports adding text labels and visual indicators to the 3D view:

```javascript
// Setting a text label in the 3D view
setLabel(properties) {
  let labelElement = document.getElementById('label' + properties.id);
  if (labelElement == null) {
    labelElement = document.createElement('div');
    labelElement.id = 'label' + properties.id;
    labelElement.className = 'webots-label';
    this.#w3dDiv.appendChild(labelElement);
  }
  // Set font, color, size and position
  // ...
  labelElement.innerHTML = properties.text;
}
```

Sources: [resources/web/wwi/webots.js:269-300]()

### Animation System

The Web Interface includes an animation system for playback of pre-recorded simulation sequences:

```javascript
// Loading and playing an animation
setAnimation(animation, gui, loop, raw) {
  if (typeof gui === 'undefined')
    gui = 'play';
  if (typeof loop === 'undefined')
    loop = true;
  // Load animation data
  // ...
  this.animation = new Animation(jsonPromise, this.w3dScene, this, gui, loop);
}
```

Sources: [resources/web/wwi/webots.js:110-127]()

## Server-Side Components

### Session Server

The Session Server manages user sessions and launches Webots instances. It handles:

- Authentication and authorization
- Project file management
- Webots instance lifecycle
- Connection routing

### Simulation Server

The Simulation Server runs Webots instances and streams data to clients. Key capabilities include:

- Running multiple Webots instances simultaneously
- Streaming 3D scene data
- Processing client commands
- Managing simulation state

### Project File Management

Server-side scripts manage project files and user data:

- `download-project.php`: Creates ZIP archives of project files for download
- `upload-file.php`: Handles file uploads from the web editor

These scripts enforce user authentication and quota limits:

```php
// Check user quota before saving files
$size += folder_size("user/$id/projects");
$size /= 1024 * 1024; // expressed in MB
$size = round($size, 1);
$quota = 10; // expressed in MB
if ($size > $quota)
  die("Error: Disk quota exceeded:<br>$size MB > $quota MB.<br><br>File $filename was not saved on server.");
```

Sources: [resources/web/templates/upload-file.php:47-52]()

## Integration with Web Applications

The Web Interface can be embedded in custom web applications using the provided JavaScript API:

```html
<!DOCTYPE html>
<html>
<head>
  <title>Webots Simulation</title>
  <script src="https://cyberbotics.com/wwi/R2023a/webots.min.js"></script>
</head>
<body>
  <div id="webots-view" style="width: 800px; height: 600px;"></div>
  <script>
    window.onload = function() {
      const view = new webots.View(document.getElementById('webots-view'));
      view.open('https://webots.cloud/run?url=https://github.com/cyberbotics/webots/blob/master/projects/samples/devices/worlds/camera.wbt');
      
      view.onready = function() {
        // Simulation is ready, setup UI or additional functionality
        console.log('Simulation loaded and ready');
      };
      
      view.onclose = function() {
        // Simulation has been closed
        console.log('Simulation closed');
      };
    };
  </script>
</body>
</html>
```

## Common Use Cases

### Remote Simulation Access

The Web Interface allows running Webots simulations remotely without installing the desktop application, useful for:

- Educational platforms and MOOCs
- Robotics competitions and benchmarks
- Demonstrations and presentations
- Cross-platform compatibility

### Robot Benchmarking

The Web Interface is particularly useful for standardized robot benchmarking:

- Consistent simulation environment
- Accessible from any device with a browser
- Real-time visualization of robot performance
- Automated scoring and comparison

### Cloud-Based Simulation

Webots can be deployed in cloud environments and accessed through the Web Interface:

- Scalable simulation infrastructure
- On-demand resource allocation
- Centralized model and world management
- Collaborative development

## Conclusion

The Webots Web Interface provides a powerful system for accessing, controlling, and visualizing Webots simulations through a web browser. It extends the capabilities of Webots beyond the desktop application and enables new use cases like remote simulation, cloud-based robotics, and web-integrated robot interfaces.

For more detailed information about specific components, see [Web Viewer](#5.1) and [Simulation Server](#5.2).

---

