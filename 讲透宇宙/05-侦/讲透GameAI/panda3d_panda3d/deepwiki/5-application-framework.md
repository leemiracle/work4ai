<!-- source: DeepWiki mcp.deepwiki.com · repo panda3d/panda3d · page 5 Application Framework · fetched 2026-11-12 -->

# Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/actor/Actor.py
- direct/src/directdevices/DirectRadamec.py
- direct/src/directtools/DirectUtil.py
- direct/src/fsm/State.py
- direct/src/gui/DirectGuiBase.py
- direct/src/gui/OnscreenGeom.py
- direct/src/gui/OnscreenImage.py
- direct/src/gui/OnscreenText.py
- direct/src/interval/FunctionInterval.py
- direct/src/showbase/Audio3DManager.py
- direct/src/showbase/BufferViewer.py
- direct/src/showbase/DirectObject.py
- direct/src/showbase/ExceptionVarDump.py
- direct/src/showbase/GarbageReport.py
- direct/src/showbase/Loader.py
- direct/src/showbase/Messenger.py
- direct/src/showbase/OnScreenDebug.py
- direct/src/showbase/ProfileSession.py
- direct/src/showbase/PythonUtil.py
- direct/src/showbase/ShowBase.py
- direct/src/showbase/ShowBaseGlobal.py
- direct/src/showbase/Transitions.py
- direct/src/task/FrameProfiler.py
- direct/src/task/Task.py
- direct/src/task/TaskProfiler.py
- tests/gui/test_DirectButton.py
- tests/gui/test_DirectEntry.py
- tests/showbase/test_PythonUtil.py

</details>



The Application Framework in Panda3D provides the foundation for building interactive 3D applications and games. It consists of a set of interconnected systems that handle window management, scene graph creation, input handling, task scheduling, event messaging, resource loading, and more. The framework abstracts many lower-level operations, allowing developers to focus on application-specific logic rather than the intricacies of 3D rendering.

For information about the build system, see [Build System](#2). For information about the graphics system, see [Graphics System](#3).

## Overview of the Application Framework

The core of the Application Framework is the `ShowBase` class, which serves as the main entry point for Panda3D applications. When instantiated, it sets up the necessary infrastructure for running an interactive 3D application, including:

```mermaid
graph TD
    SB["ShowBase"] --> TM["TaskManager"]
    SB --> MSG["Messenger"]
    SB --> LDR["Loader"]
    SB --> SGR["Scene Graph"]
    SB --> WIN["Window Management"]
    SB --> CLK["Clock"]
    SB --> CFG["Configuration"]
    SB --> TRS["Transitions"]
    
    TM --> TSK["Tasks"]
    MSG --> EVT["Event System"]
    LDR --> RES["Resource Loading"]
    SGR --> CAM["Camera System"]
    WIN --> INP["Input Handling"]
    
    INP --> MSG
    
    class SB,TM,MSG,LDR,SGR,WIN,CLK,CFG,TRS,TSK,EVT,RES,CAM,INP nodes
```

The diagram above shows the main components of the Application Framework and their relationships. Each component provides specific functionality that contributes to the overall framework.

Sources: [direct/src/showbase/ShowBase.py:1-33](). [direct/src/showbase/ShowBase.py:165-197]().

## ShowBase Class

`ShowBase` is the core class of the Application Framework, responsible for initializing and managing the major components of a Panda3D application. It creates a window, sets up the scene graph, initializes input handling, and manages the task, event, and resource systems.

A typical Panda3D application begins by creating a `ShowBase` instance:

```python
from direct.showbase.ShowBase import ShowBase

base = ShowBase()
# Add your application logic here
base.run()
```

When initialized, `ShowBase` performs these key functions:

1. Creates a window for rendering (unless configured otherwise)
2. Sets up the 3D and 2D scene graphs
3. Creates and configures the camera
4. Initializes the task manager, messenger, and loader
5. Sets up input devices and event handling
6. Makes global references available through the `builtins` module

The instance of `ShowBase` is normally accessible through the global variable `base`, which is added to the built-in Python namespace. This makes it accessible from anywhere in your application.

Sources: [direct/src/showbase/ShowBase.py:168-197](). [direct/src/showbase/ShowBase.py:524-551]().

### Scene Graph Setup

`ShowBase` initializes several key scene graph nodes:

- `render`: The root of the 3D scene graph
- `render2d`: The root of the 2D scene graph
- `aspect2d`: A 2D scene graph that maintains aspect ratio
- `pixel2d`: A 2D scene graph with pixel coordinates
- `camera`: The NodePath to the camera for manipulating the viewpoint
- `cam`: The actual Camera node

These nodes provide the structure for organizing 3D and 2D content in your application.

Sources: [direct/src/showbase/ShowBase.py:371-376](). [direct/src/showbase/ShowBase.py:525-556]().

## Task System

The Task System is a critical component that allows scheduling functions to be called regularly or after a delay. It's managed by the `TaskManager` class, which is accessible via `base.taskMgr` or the global `taskMgr`.

```mermaid
graph TD
    TM["TaskManager"] --> TC["Task Chains"]
    TM --> TS["Task Scheduling"]
    
    TC --> MC["Main Chain"]
    TC --> CC["Custom Chains"]
    
    TS --> AD["add()"]
    TS --> DML["doMethodLater()"]
    TS --> RM["remove()"]
    
    AD --> TQ["Task Queue"]
    DML --> TQ
    RM --> TQ
    
    TQ --> P1["High Priority Tasks"]
    TQ --> P2["Normal Priority Tasks"]
    TQ --> P3["Low Priority Tasks"]
    
    TQ --> EXE["Task Execution"]
    
    EXE --> ST["Status: task.cont<br/>task.done<br/>task.again"]
    
    class TM,TC,TS,MC,CC,AD,DML,RM,TQ,P1,P2,P3,EXE,ST nodes
```

The task system provides these core functions:

1. **Regular task execution**: Tasks that run every frame
2. **Delayed execution**: Tasks that run after a specified delay
3. **Task prioritization**: Tasks can have priorities that affect execution order
4. **Task chains**: Groups of tasks that can be executed in parallel

Common task operations:

```python
# Add a task to run every frame
taskMgr.add(myFunction, 'taskName')

# Add a task to run after a delay
taskMgr.doMethodLater(2.0, myFunction, 'delayedTask')

# Remove a task
taskMgr.remove('taskName')

# Task function with continuation
def myFunction(task):
    # Do something
    return task.cont  # Continue running next frame
```

Tasks return status codes to indicate whether they should continue running:
- `task.cont`: Continue running the task
- `task.done`: Remove the task
- `task.again`: Restart the task from the beginning

You can also use coroutines as tasks, which provide a more linear programming model:

```python
async def myCoroutineTask():
    # Do initial work
    yield None  # Allow other tasks to run
    # Do more work
    yield task.done
```

Sources: [direct/src/task/Task.py:1-57](). [direct/src/task/Task.py:146-196](). [direct/src/task/Task.py:348-394]().

## Event System

The Event System enables communication between different parts of an application through events. It's implemented by the `Messenger` class, accessible via `base.messenger` or the global `messenger`.

```mermaid
graph TD
    MSG["Messenger"] --> PUB["Publishing<br/>(Sending Events)"]
    MSG --> SUB["Subscribing<br/>(Receiving Events)"]
    
    PUB --> SE["send()"]
    SE --> EVT["Event Queue"]
    
    SUB --> AC["accept()"]
    SUB --> AO["acceptOnce()"]
    SUB --> IG["ignore()"]
    SUB --> IA["ignoreAll()"]
    
    EVT --> DISP["Event Dispatch"]
    DISP --> HND["Event Handlers"]
    
    DO["DirectObject"] --> AC
    DO --> AO
    DO --> IG
    DO --> IA
    
    class MSG,PUB,SUB,SE,EVT,AC,AO,IG,IA,DISP,HND,DO nodes
```

The Event System allows:

1. **Event sending**: Trigger events with optional parameters
2. **Event handling**: Register handlers to respond to events
3. **One-time events**: Register handlers that are called only once
4. **Event parameters**: Pass data with events

Key operations:

```python
# Send an event
messenger.send('eventName')

# Send an event with parameters
messenger.send('eventName', [param1, param2])

# Register an event handler
messenger.accept('eventName', handlerFunction)

# Register a one-time event handler
messenger.acceptOnce('eventName', handlerFunction)

# Remove an event handler
messenger.ignore('eventName')

# Remove all event handlers
messenger.ignoreAll()
```

Most Panda3D classes that need to respond to events inherit from `DirectObject`, which provides convenience methods for event handling:

```python
from direct.showbase.DirectObject import DirectObject

class MyClass(DirectObject):
    def __init__(self):
        self.accept('eventName', self.handleEvent)
    
    def handleEvent(self):
        # Handle the event
        pass
        
    def cleanup(self):
        self.ignoreAll()  # Clean up event handlers
```

Sources: [direct/src/showbase/Messenger.py:1-42](). [direct/src/showbase/DirectObject.py:1-16](). [direct/src/showbase/DirectObject.py:31-52]().

## Resource Loading

The Resource Loading system provides a unified interface for loading various types of assets, such as models, textures, sounds, and fonts. It's implemented by the `Loader` class, accessible via `base.loader` or the global `loader`.

```mermaid
graph TD
    LDR["Loader"] --> MDL["Models"]
    LDR --> TEX["Textures"]
    LDR --> SFX["Sounds"]
    LDR --> FNT["Fonts"]
    LDR --> SHD["Shaders"]
    
    MDL --> SYNC["Synchronous Loading"]
    MDL --> ASYNC["Asynchronous Loading"]
    
    SYNC --> CACHE["Resource Cache"]
    ASYNC --> CACHE
    
    CACHE --> POOL["ModelPool<br/>TexturePool<br/>SoundPool<br/>etc."]
    
    class LDR,MDL,TEX,SFX,FNT,SHD,SYNC,ASYNC,CACHE,POOL nodes
```

The Loader system offers:

1. **Unified loading interface**: Common interface for all resource types
2. **Synchronous and asynchronous loading**: Load resources immediately or in the background
3. **Resource caching**: Avoid loading the same resource multiple times
4. **Error handling**: Options for handling missing or invalid resources

Key operations:

```python
# Load a model
model = loader.loadModel('models/myModel.egg')

# Load a texture
texture = loader.loadTexture('textures/myTexture.png')

# Load a sound
sound = loader.loadSfx('sounds/mySound.wav')

# Load a font
font = loader.loadFont('fonts/myFont.ttf')

# Load a model asynchronously
def modelLoaded(model):
    # Do something with the loaded model
    model.reparentTo(render)

loader.loadModel('models/myModel.egg', callback=modelLoaded)

# Load a model asynchronously with await
async def loadMyModel():
    model = await loader.loadModel('models/myModel.egg')
    return model
```

Sources: [direct/src/showbase/Loader.py:1-37](). [direct/src/showbase/Loader.py:142-335](). [direct/src/showbase/Loader.py:184-335]().

## Transitions

The Transitions system provides visual effects for transitioning between scenes, such as fades, iris effects, and letterbox effects. It's implemented by the `Transitions` class.

```python
# Create a Transitions instance
from direct.showbase.Transitions import Transitions
transitions = Transitions(loader)

# Fade to black
transitions.fadeOut(0.5)  # 0.5 seconds

# Fade from black
transitions.fadeIn(0.5)

# Iris out
transitions.irisOut(0.5)

# Iris in
transitions.irisIn(0.5)
```

Sources: [direct/src/showbase/Transitions.py:1-37](). [direct/src/showbase/Transitions.py:139-204]().

## Job Manager

The Job Manager handles CPU-intensive tasks that are not time-critical. It ensures that these tasks don't interfere with the main rendering loop by running them in a controlled manner with a fixed time slice per frame.

```python
from direct.showbase.Job import Job
from direct.showbase.JobManagerGlobal import jobMgr

class MyJob(Job):
    def __init__(self):
        Job.__init__(self, 'myJob')
    
    def run(self):
        # Perform CPU-intensive work
        for i in range(1000):
            # Do something
            if i % 10 == 0:
                yield None  # Allow other jobs to run
        
        yield Job.Done

# Add the job to the job manager
job = MyJob()
jobMgr.add(job)
```

Sources: [direct/src/showbase/JobManager.py:1-22](). [direct/src/showbase/Job.py:1-13]().

## Built-in Python Integration

The Application Framework integrates deeply with Python, making many of its components available through built-in variables. This makes it easy to access these components from anywhere in your code.

```mermaid
graph TD
    SB["ShowBase instantiation"] --> BU["Python builtins"]
    
    BU --> B["base<br/>(ShowBase instance)"]
    BU --> R["render<br/>(3D scene root)"]
    BU --> R2["render2d<br/>(2D scene root)"]
    BU --> A2["aspect2d<br/>(aspect-corrected 2D)"]
    BU --> C["camera<br/>(main camera)"]
    BU --> TM["taskMgr<br/>(TaskManager)"]
    BU --> M["messenger<br/>(Messenger)"]
    BU --> L["loader<br/>(Loader)"]
    BU --> GC["globalClock<br/>(ClockObject)"]
    
    class SB,BU,B,R,R2,A2,C,TM,M,L,GC nodes
```

When a `ShowBase` instance is created, it adds many of its components to the built-in Python scope, making them accessible from any module without explicit imports:

```python
# These are available in any module after ShowBase is initialized
base.run()  # ShowBase instance
render.ls()  # 3D scene root
taskMgr.add(myTask, 'myTask')  # Task manager
messenger.send('myEvent')  # Messenger
model = loader.loadModel('myModel')  # Loader
```

These built-in variables are actually added to the Python `builtins` module, which is automatically included in every module's global namespace.

Sources: [direct/src/showbase/ShowBase.py:524-551](). [direct/src/showbase/ShowBaseGlobal.py:15-51]().

## Debugging and Memory Management

The Application Framework includes utilities for debugging and memory management, such as garbage collection monitoring and leak detection.

```python
# Create a garbage report
from direct.showbase.GarbageReport import GarbageReport
report = GarbageReport('myReport')

# Check for container leaks
from direct.showbase.ContainerLeakDetector import ContainerLeakDetector
detector = ContainerLeakDetector('myDetector')
```

Sources: [direct/src/showbase/GarbageReport.py:1-43](). [direct/src/showbase/ContainerLeakDetector.py:1-16]().

## Configuration System

The Application Framework integrates with Panda3D's configuration system, which allows you to configure various aspects of the engine through configuration variables. These can be set in Config.prc files or programmatically.

```python
from panda3d.core import ConfigVariableBool, ConfigVariableString

# Check a configuration variable
fullscreen = ConfigVariableBool('fullscreen', False).getValue()

# Set a configuration variable
ConfigVariableString('window-title', 'My Panda3D Application')
```

The configuration system is centralized through the ConfigPageManager and ConfigVariableManager, which are accessible through the global `cpMgr` and `cvMgr` variables.

Sources: [dtool/src/prc/configPageManager.cxx:1-14](). [direct/src/showbase/ShowBaseGlobal.py:42-46]().

## Application Framework Integration

The components of the Application Framework are designed to work together seamlessly. Here's a typical flow in a Panda3D application:

1. **Initialization**: `ShowBase` initializes the framework components
2. **Main Loop**: The task manager runs tasks in a continuous loop
3. **Event Handling**: The messenger dispatches events to registered handlers
4. **Resource Loading**: The loader loads models, textures, and other resources
5. **Rendering**: The scene graph is traversed and rendered each frame

This integration allows developers to focus on application-specific logic rather than the mechanics of 3D rendering and application management.

Sources: [direct/src/showbase/ShowBase.py:625-626]().

---

