<!-- source: DeepWiki mcp.deepwiki.com · repo e2b-dev/open-computer-use · page 3 Streaming and Display · fetched 2026-11-13 -->

# Streaming and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/browser.py](os_computer_use/browser.py)
- [os_computer_use/streaming.py](os_computer_use/streaming.py)

</details>



## Purpose and Scope

This document describes the streaming and display components of the open-computer-use system. These components are responsible for capturing the visual output from the sandbox environment and displaying it to the user in real-time. This page focuses specifically on how the system streams the graphical interface of the Linux environment and renders it in a browser window. For information about agent interactions with the displayed content, see [Sandbox Agent](#2).

## System Overview

The streaming and display system consists of two main components:

1. **Streaming Service**: Captures the sandbox display and streams it using ffmpeg
2. **Browser Interface**: Renders the streamed content in a window

These components work together to provide a real-time view of the sandbox environment, enabling users to observe and monitor the agent's interactions with the system.

```mermaid
flowchart TB
    subgraph "Streaming Components"
        Sandbox["Sandbox
        (streaming.py)"]
        DisplayClient["DisplayClient
        (streaming.py)"]
    end
    
    subgraph "Display Components"
        Browser["Browser
        (browser.py)"]
    end
    
    subgraph "External Dependencies"
        FFMPEG["ffmpeg"]
        Webview["pywebview"]
    end
    
    Sandbox -->|"starts X11 stream"| FFMPEG
    FFMPEG -->|"HTTP stream URL"| Browser
    DisplayClient -->|"view/save stream"| FFMPEG
    Browser -->|"renders UI"| Webview
```

Sources: [os_computer_use/streaming.py:8-25](), [os_computer_use/streaming.py:29-65](), [os_computer_use/browser.py:7-77]()

## Streaming Implementation

The system extends the base E2B Sandbox to add streaming capabilities. The streaming functionality is implemented in the `Sandbox` class, which inherits from `SandboxBase`.

### Sandbox Streaming

The `Sandbox` class captures the X11 display and streams it using ffmpeg. The stream is published over HTTP and can be accessed by browsers and other clients.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Sandbox as "Sandbox"
    participant FFmpeg as "ffmpeg process"
    participant Browser as "Browser"
    
    Main->>Sandbox: initialize()
    Main->>Sandbox: start_stream()
    Sandbox->>FFmpeg: run ffmpeg command
    FFmpeg-->>Sandbox: return background process
    Sandbox-->>Main: return stream URL
    Main->>Browser: open(url)
    Browser->>FFmpeg: connect to stream
    FFmpeg-->>Browser: stream video data
    
    Note over FFmpeg,Browser: Continuous streaming
    
    Main->>Sandbox: kill()
    Sandbox->>FFmpeg: kill process
    Sandbox->>Sandbox: kill sandbox
```

Sources: [os_computer_use/streaming.py:8-25]()

### Key Methods

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `start_stream()` | Initiates the streaming process | Uses ffmpeg to capture X11 display and creates an HTTP stream |
| `kill()` | Terminates the streaming process | Kills the ffmpeg process and the underlying sandbox |

The streaming configuration uses:
- X11 capture at 1024x768 resolution
- 30 FPS framerate
- H.264 video encoding (libx264)
- Ultrafast preset for low latency
- HTTP stream on port 8080

Sources: [os_computer_use/streaming.py:10-19](), [os_computer_use/streaming.py:21-25]()

## Display Client

The `DisplayClient` class provides functionality to both view and save the stream. This component is particularly useful for:
- Displaying the stream in a window
- Recording sessions for later analysis
- Creating demonstrations or documentation

### Display Client Architecture

```mermaid
classDiagram
    class DisplayClient {
        +output_stream: string
        +output_file: string
        +process: subprocess
        +__init__(output_dir)
        +start(stream_url, title, delay)
        +stop()
        +save_stream()
    }
    
    DisplayClient --> "ffmpeg/ffplay": uses
```

Sources: [os_computer_use/streaming.py:29-65]()

### Key Methods

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `start()` | Starts viewing and saving the stream | Uses ffmpeg to process the stream and ffplay to display it |
| `stop()` | Stops the streaming process | Terminates the ffmpeg/ffplay processes |
| `save_stream()` | Converts and saves the stream to an MP4 file | Processes the recorded stream using ffmpeg |

The client uses a pipeline approach:
1. Receives the HTTP stream from the sandbox
2. Saves the stream as a transport stream (.ts) file
3. Simultaneously displays the stream in an ffplay window
4. Can convert the .ts file to MP4 format after recording

Sources: [os_computer_use/streaming.py:36-65]()

## Browser Interface

The `Browser` class provides a window-based interface for viewing the streamed content. It uses the pywebview library to create a browser window that displays web content.

### Browser Architecture

```mermaid
classDiagram
    class Browser {
        +width: int
        +height: int
        +window_frame_height: int
        +command_queue: Queue
        +webview_process: Process
        +is_running: boolean
        +__init__()
        +open(url, width, height)
        +close()
        +_create_window(url, width, height, command_queue)
    }
    
    Browser --> "webview": uses
    Browser --> "Process": manages
    Browser --> "Queue": communicates through
```

Sources: [os_computer_use/browser.py:7-77]()

### Browser Implementation Details

The browser component uses a multiprocessing approach to create and manage the display window:

1. The main process instantiates a `Browser` object
2. When `open()` is called, it creates a new process to run the webview
3. Communication between processes is handled through a queue
4. The webview process periodically checks the queue for commands
5. A "close" command triggers window destruction

```mermaid
flowchart LR
    subgraph "Main Process"
        BrowserInstance["Browser instance"]
        CommandQueue["Command Queue"]
    end
    
    subgraph "Webview Process"
        WebviewWindow["Webview Window"]
        QueueChecker["Queue Checker Thread"]
    end
    
    BrowserInstance -->|"creates"| WebviewWindow
    BrowserInstance -->|"sends commands to"| CommandQueue
    QueueChecker -->|"monitors"| CommandQueue
    QueueChecker -->|"controls"| WebviewWindow
```

Sources: [os_computer_use/browser.py:15-77]()

### Key Methods

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `open(url, width, height)` | Opens a browser window with the specified URL | Creates a new process running webview |
| `close()` | Closes the browser window | Sends a "close" command to the webview process |
| `_create_window()` | Static method that creates the actual webview window | Runs in a separate process |

The browser's default configuration uses a 1024x768 window size with additional height (29px) to account for the window frame.

Sources: [os_computer_use/browser.py:16-52](), [os_computer_use/browser.py:55-77]()

## Integration with Overall System

Within the larger system architecture, the streaming and display components serve as the visual interface between the user and the sandbox environment. They work in conjunction with the Sandbox Agent to provide a complete solution for interacting with and observing the Linux environment.

```mermaid
flowchart TD
    User([User]) -->|"views"| Browser["Browser
    (browser.py)"]
    
    SandboxAgent["SandboxAgent"] -->|"controls"| Sandbox["Sandbox
    (streaming.py)"]
    
    Sandbox -->|"streams display"| HTTPStream["HTTP Stream
    (port 8080)"]
    
    HTTPStream -->|"renders in"| Browser
    
    SandboxAgent -->|"takes screenshots"| Sandbox
    SandboxAgent -->|"executes commands"| Sandbox
```

Sources: [os_computer_use/streaming.py:8-25](), [os_computer_use/browser.py:7-77]()

## Implementation Considerations

### Performance

The streaming system prioritizes low latency to provide responsive visual feedback:
- Uses the "ultrafast" preset for H.264 encoding
- Optimized for "zerolatency" to minimize buffering
- Maintains a standard 30 FPS framerate

### Resource Usage

Streaming video can be resource-intensive, so the implementation makes several optimizations:
- Uses HTTP streaming instead of more complex protocols
- Leverages hardware acceleration when available through ffmpeg
- Keeps resolution fixed at 1024x768 to balance quality and performance

### Cleanup and Resource Management

Both components implement proper cleanup procedures:
- The `Sandbox.kill()` method ensures the streaming process is terminated
- The `DisplayClient.stop()` method properly kills process groups
- The `Browser.close()` method ensures the webview process is terminated

Sources: [os_computer_use/streaming.py:21-25](), [os_computer_use/streaming.py:47-53](), [os_computer_use/browser.py:42-52]()

## Summary

The streaming and display system provides a crucial visual interface to the sandbox environment. Through the combination of the extended `Sandbox` class, `DisplayClient`, and `Browser` components, users can observe the agent's interactions with the system in real-time. The implementation leverages ffmpeg for efficient video streaming and pywebview for display, creating a seamless visual experience.

---

