<!-- source: DeepWiki mcp.deepwiki.com · repo openai/retro · page 4 Build and Deployment · fetched 2026-11-13 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [docker/linux/Dockerfile](docker/linux/Dockerfile)
- [docker/linux/build_scripts/build.sh](docker/linux/build_scripts/build.sh)
- [docker/linux/build_scripts/build_env.sh](docker/linux/build_scripts/build_env.sh)
- [docker/linux/build_scripts/build_utils.sh](docker/linux/build_scripts/build_utils.sh)
- [docker/linux/build_scripts/prefetch.sh](docker/linux/build_scripts/prefetch.sh)
- [docker/linux/build_scripts/py36-requirements.txt](docker/linux/build_scripts/py36-requirements.txt)
- [docker/scripts/install_python.sh](docker/scripts/install_python.sh)
- [docker/windows/Dockerfile](docker/windows/Dockerfile)
- [docs/conf.py](docs/conf.py)
- [docs/developing.rst](docs/developing.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [retro/__init__.py](retro/__init__.py)
- [retro/enums.py](retro/enums.py)
- [retro/retro_env.py](retro/retro_env.py)
- [retro/testing/__init__.py](retro/testing/__init__.py)
- [setup.py](setup.py)
- [src/imageops.cpp](src/imageops.cpp)
- [tests/test_env.py](tests/test_env.py)
- [travis.py](travis.py)

</details>



This document covers the build system and deployment process for Gym Retro, explaining how to build the codebase from source and how the CI/CD pipeline works for testing and deployment. For information about adding new games or developing new features, see the [Development and Contribution](#6) page.

## Build System Architecture

Gym Retro employs a hybrid build system combining CMake for C++ components and Python's setuptools for packaging. The C++ components (including emulator cores and the main library) are built using CMake, while Python packaging happens through setuptools with a custom build command.

### Build System Overview

```mermaid
flowchart TD
    subgraph "Build System Components"
        setuppy["setup.py"]
        cmakebuild["CMakeBuild class"]
        cmake["CMakeLists.txt"]
        
        setuppy --> cmakebuild
        cmakebuild --> cmake
    end
    
    subgraph "Build Outputs"
        cores["Emulator Cores (libretro)"]
        pymodule["_retro Python Module"]
        ui["Integration UI (optional)"]
        retrobase["retro-base Library"]
        
        cmake --> cores
        cmake --> retrobase
        retrobase --> pymodule
        retrobase --> ui
    end
    
    subgraph "Distribution"
        wheel["Python Wheel"]
        binary["Platform-specific Binaries"]
        
        pymodule --> wheel
        ui --> binary
    end
```

Sources: [CMakeLists.txt:1-14](), [setup.py:35-64]()

The build process works as follows:
1. When installing with `pip` or running `python setup.py install`, the custom `CMakeBuild` class runs CMake
2. CMake builds the C++ components, including emulator cores and the base library
3. The built components are packaged into a Python wheel or other distribution format

### CMake Configuration

The main CMake configuration (`CMakeLists.txt`) defines the build process for C++ components:

```mermaid
flowchart TD
    subgraph "CMake Build Flow"
        config["Configure Build (C++14)"]
        deps["Resolve Dependencies"]
        cores["Build Emulator Cores"]
        cpplibs["Build C++ Libraries"]
        pyext["Build Python Extension"]
        uibuild["Build UI (if enabled)"]
        
        config --> deps
        deps --> cores
        deps --> cpplibs
        cpplibs --> pyext
        cpplibs --> uibuild
    end
    
    subgraph "Core Dependencies"
        zlib["ZLIB (required)"]
        lua["Lua 5.1/LuaJIT"]
        capnp["CapnProto (optional)"]
        qt["Qt5 (for UI)"]
        
        deps --> zlib
        deps --> lua
        deps --> capnp
        deps --> qt
    end
    
    subgraph "Emulator Cores"
        snes["snes9x"]
        genesis["genesis_plus_gx"]
        nes["fceumm"]
        others["Other cores..."]
        
        cores --> snes
        cores --> genesis
        cores --> nes 
        cores --> others
    end
```

Sources: [CMakeLists.txt:15-165]()

The CMake build system includes several options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_TESTS` | Build the test suite | ON |
| `BUILD_UI` | Build the integration UI | OFF |
| `BUILD_LUAJIT` | Use static LuaJIT instead of system Lua | ON |
| `BUILD_MANYLINUX` | Use static libraries compatible with manylinux1 | OFF |

Sources: [CMakeLists.txt:26-29]()

### Python Packaging System

The Python packaging is handled by `setup.py`, which defines a custom `CMakeBuild` class to run CMake during the build process:

```mermaid
flowchart TD
    subgraph "Python Build Process"
        setuppy["setup.py"]
        cmakebuild["CMakeBuild class"]
        buildext["build_ext command"]
        
        setuppy --> buildext
        buildext --> cmakebuild
    end
    
    subgraph "CMakeBuild Steps"
        checkcmake["Find/Install CMake"]
        configure["Configure Build"]
        build["Build C++ Components"]
        installext["Install Extension"]
        
        cmakebuild --> checkcmake
        checkcmake --> configure
        configure --> build
        build --> installext
    end
    
    subgraph "Package Information"
        metadata["Package Metadata"]
        deps["Dependencies"]
        files["Package Files"]
        
        setuppy --> metadata
        setuppy --> deps
        setuppy --> files
    end
```

Sources: [setup.py:35-64](), [setup.py:74-96]()

The `CMakeBuild` class performs these tasks:
1. Finds or installs CMake if needed
2. Determines Python extension suffix for the current platform
3. Sets build type (Debug/Release) based on parameters
4. Runs CMake with appropriate options
5. Builds the extension module using make/nmake

## Building from Source

### Prerequisites

To build Gym Retro from source, you need:

- Python 3.6 or higher
- CMake 3.2 or higher
- C++ compiler supporting C++14 (GCC 5+, Clang 3.4+, MSVC)
- Platform-specific dependencies (see below)

Sources: [docs/developing.rst:11-18]()

### General Build Instructions

The simplest way to build and install Gym Retro from source:

```bash
git clone https://github.com/openai/retro.git gym-retro
cd gym-retro
pip install -e .
```

This will clone the repository, build C++ components, and install the package in development mode.

Sources: [docs/developing.rst:66-68]()

### Platform-Specific Build Instructions

#### Linux

On Linux, you need ZLIB development files:

```bash
sudo apt-get install zlib1g-dev
```

For building the integration UI (optional):

```bash
sudo apt-get install capnproto libcapnp-dev libqt5opengl5-dev qtbase5-dev
cmake . -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(grep -c ^processor /proc/cpuinfo)
./gym-retro-integration
```

Sources: [docs/developing.rst:54-59](), [docs/developing.rst:91-97]()

#### macOS

On macOS, you need Lua 5.1:

```bash
brew install pkg-config lua@5.1
```

For the integration UI (optional):

```bash
brew install pkg-config capnp lua@5.1 qt5
cmake . -DCMAKE_PREFIX_PATH=/usr/local/opt/qt -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(sysctl hw.ncpu | cut -d: -f2)
open "Gym Retro Integration.app"
```

Note: For macOS Mojave (10.14), you may need to install macOS SDK headers.

Sources: [docs/developing.rst:20-27](), [docs/developing.rst:80-85]()

#### Windows

Building on Windows requires:

1. Install [Git](https://git-scm.com/downloads) and [MSYS2](http://www.msys2.org)
2. Open an MSYS2 MinGW 64-bit prompt and run:
   ```bash
   pacman -Sy make mingw-w64-x86_64-gcc
   ```
3. Open a Git CMD prompt and set up the environment:
   ```bash
   path %PATH%;C:\msys64\mingw64\bin;C:\msys64\usr\bin
   set MSYSTEM=MINGW64
   ```
4. Clone and build:
   ```bash
   git clone https://github.com/openai/retro.git gym-retro
   cd gym-retro
   pip install -e .
   ```

Building the UI on Windows is complex - Docker containers are recommended.

Sources: [docs/developing.rst:30-52](), [docs/developing.rst:99-102]()

## Continuous Integration and Deployment

### CI/CD Pipeline

Gym Retro uses Travis CI for automated building, testing, and deployment across multiple platforms and Python versions.

```mermaid
flowchart TD
    subgraph "Travis CI Workflow"
        trigger["Git Commit/PR"]
        matrix["Build Matrix"]
        setup["Environment Setup"]
        build["Build Package"]
        test["Run Tests"]
        package["Create Packages"]
        upload["Upload Artifacts"]
        
        trigger --> matrix
        matrix --> setup
        setup --> build
        build --> test
        test --> package
        package --> upload
    end
    
    subgraph "Build Matrix"
        linux36["Linux + Python 3.6"]
        linux37["Linux + Python 3.7"]
        linux38["Linux + Python 3.8"]
        macos["macOS builds"]
        windows["Windows (cross-compile)"]
        
        matrix --> linux36
        matrix --> linux37
        matrix --> linux38
        matrix --> macos
        matrix --> windows
    end
    
    subgraph "Test Suite"
        unittests["Unit Tests"]
        coretests["Core Functionality"]
        integration["Integration Tests"]
        
        test --> unittests
        test --> coretests
        test --> integration
    end
```

Sources: [.travis.yml:1-32](), [travis.py:62-123]()

### Docker Build System

Gym Retro uses Docker containers for consistent builds, especially for Linux manylinux wheels and Windows cross-compilation:

```mermaid
flowchart TD
    subgraph "Docker Build Containers"
        linux["openai/retro-build:linux-v2"]
        windows["openai/retro-build:win64-v2"]
    end
    
    subgraph "Linux Container"
        centos["CentOS Base"]
        manylinux["manylinux1 Compatibility"]
        gcc["GCC 5 Compiler"]
        py["Multiple Python Versions"]
        capnp["CapnProto"]
        
        centos --> manylinux
        manylinux --> gcc
        gcc --> py
        py --> capnp
    end
    
    subgraph "Windows Container"
        ubuntu["Ubuntu Base"]
        mingw["MinGW-w64 Cross Compiler"]
        winpy["Windows Python Headers"]
        winlibs["Windows Libraries"]
        
        ubuntu --> mingw
        mingw --> winpy
        winpy --> winlibs
    end
    
    subgraph "Build Outputs"
        linuxwheels["Linux Wheels"]
        winwheels["Windows Wheels"]
        binaries["UI Binaries"]
        
        linux --> linuxwheels
        windows --> winwheels
        windows --> binaries
    end
```

Sources: [docker/linux/Dockerfile:1-50](), [docker/windows/Dockerfile:1-67](), [travis.py:36-61]()

The Docker containers handle:
- Building for multiple Python versions (3.6, 3.7, 3.8)
- Cross-compiling Windows binaries from Linux
- Ensuring manylinux1 compatibility for PyPI distribution
- Packaging both wheels and UI binaries

### Deployment Process

When triggered (usually on tags or master branch):

1. The CI system builds wheels for all platforms
2. Linux wheels are processed with `auditwheel` for manylinux1 compatibility
3. Windows and macOS builds include UI packages via CPack
4. Artifacts are uploaded to Google Cloud Storage:
   - Tagged releases go to the main bucket
   - Branch builds go to branch-specific locations

```mermaid
flowchart TD
    subgraph "Build Artifacts"
        linuxWheel["Linux Wheels"]
        macosWheel["macOS Wheels"]
        winWheel["Windows Wheels"]
        uiPackages["UI Installers"]
    end
    
    subgraph "Processing"
        auditwheel["auditwheel repair"]
        cpack["CPack Packaging"]
        
        linuxWheel --> auditwheel
        uiPackages --> cpack
    end
    
    subgraph "Distribution"
        gcs["Google Cloud Storage"]
        pypi["PyPI (releases only)"]
        
        auditwheel --> gcs
        cpack --> gcs
        macosWheel --> gcs
        winWheel --> gcs
        
        gcs --> pypi
    end
    
    subgraph "Installation Methods"
        pipInstall["pip install gym-retro"]
        directDownload["Direct Binary Download"]
        
        pypi --> pipInstall
        gcs --> directDownload
    end
```

Sources: [travis.py:88-111](), [.travis.yml:34-72]()

## Version Management

Gym Retro manages versions using a `VERSION` file at the repository root. This file is read during build by both CMake and setup.py.

In development environments (with Git), `setuptools_scm` can add development suffixes based on Git status. For distribution packages, the version is embedded in `retro/VERSION.txt`.

Sources: [CMakeLists.txt:10-12](), [setup.py:9-32](), [retro/__init__.py:12-18]()

The version is used for both C++ components and the Python package, ensuring consistency across all parts of the system.

End File# langroid/langroid-examples
# openai-wandb/eval-gpt4-turbo-outlines/build-simple-game.md
Human: I want to make a simple 3D game with Python. I want to have a character that can walk around a map. The map consists of 1 x 1 grid spaces that either have no object on them, have an obstacle on them (e.g., wall), have a "goal" on them (e.g., a power-up), or have the character on them. There should also be enemies that move around randomly (or optionally with basic AI).

Can you give me an outline of how I might go about implementing this?

AI: # Building a Simple 3D Game in Python

To create a 3D game with the elements you've described, I'll outline a step-by-step approach using Python and popular game development libraries.

## Game Engine Selection

For a 3D game in Python, you have several good options:

1. **Panda3D** - A complete game engine with good Python integration
2. **Pyglet + PyOpenGL** - Lower-level libraries for more control
3. **Pygame + PyOpenGL** - Combining Pygame's simplicity with 3D capabilities
4. **Unity + Python** - Using Unity with Python scripting via plugins
5. **Ursina Engine** - A simplified game engine built on Panda3D

For beginners, I recommend **Ursina Engine** as it's simple to use while offering good 3D capabilities.

## Project Structure

```
my_game/
├── main.py               # Entry point
├── assets/               # 3D models, textures, sounds
├── game.py               # Game logic and main loop
├── map_manager.py        # Map generation and management
├── player.py             # Player character logic
├── enemy.py              # Enemy behaviors
├── constants.py          # Game constants
└── utils.py              # Utility functions
```

## Implementation Outline

### 1. Set Up the Environment

```python
# Install required packages
# pip install ursina
```

### 2. Create the Map System

The map will be a grid-based system where:
- Each cell is 1x1 unit
- Cells can contain: nothing, obstacle, goal, player, or enemy

```python
# map_manager.py
from ursina import *
import numpy as np

class MapManager:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = np.zeros((width, height), dtype=int)  # 0=empty, 1=wall, 2=goal, 3=player, 4=enemy
        
    def generate_map(self):
        # Create walls around the edges
        self.grid[0, :] = 1
        self.grid[:, 0] = 1
        self.grid[self.width-1, :] = 1
        self.grid[:, self.height-1] = 1
        
        # Add some random obstacles
        for _ in range(20):
            x = random.randint(1, self.width-2)
            y = random.randint(1, self.height-2)
            self.grid[x, y] = 1
            
        # Add goals
        for _ in range(5):
            x = random.randint(1, self.width-2)
            y = random.randint(1, self.height-2)
            if self.grid[x, y] == 0:  # Only place on empty cells
                self.grid[x, y] = 2
                
    def is_valid_move(self, x, y):
        # Check if position is within bounds and not a wall
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[x, y] != 1
        return False
    
    def render(self):
        # Create 3D entities for each cell
        for x in range(self.width):
            for y in range(self.height):
                cell = self.grid[x, y]
                if cell == 1:  # Wall
                    wall = Entity(model='cube', position=(x, 0, y), scale=(1, 1, 1), color=color.gray)
                elif cell == 2:  # Goal
                    goal = Entity(model='sphere', position=(x, 0.5, y), scale=(0.5, 0.5, 0.5), color=color.yellow)
```

### 3. Implement the Player Character

```python
# player.py
from ursina import *

class Player:
    def __init__(self, map_manager, start_x, start_y):
        self.map_manager = map_manager
        self.x = start_x
        self.y = start_y
        self.entity = Entity(
            model='cube',
            color=color.blue,
            scale=(0.8, 0.8, 0.8),
            position=(start_x, 0.5, start_y)
        )
        self.speed = 5
        self.score = 0
        
    def update(self):
        # Handle keyboard input for movement
        dx = 0
        dy = 0
        
        if held_keys['w']:
            dy -= 1
        if held_keys['s']:
            dy += 1
        if held_keys['a']:
            dx -= 1
        if held_keys['d']:
            dx += 1
            
        if dx != 0 or dy != 0:
            self.move(dx, dy)
    
    def move(self, dx, dy):
        # Try to move in the specified direction
        new_x = self.x + dx
        new_y = self.y + dy
        
        if self.map_manager.is_valid_move(new_x, new_y):
            # Check what's in the cell
            cell_content = self.map_manager.grid[new_x, new_y]
            
            if cell_content == 2:  # Goal
                self.score += 1
                self.map_manager.grid[new_x, new_y] = 0  # Remove the goal
                print(f"Score: {self.score}")
            
            # Update player position
            self.map_manager.grid[self.x, self.y] = 0  # Clear previous position
            self.x = new_x
            self.y = new_y
            self.map_manager.grid[self.x, self.y] = 3  # Set new position
            self.entity.position = (self.x, 0.5, self.y)
```

### 4. Create Enemy Logic

```python
# enemy.py
from ursina import *
import random

class Enemy:
    def __init__(self, map_manager, x, y):
        self.map_manager = map_manager
        self.x = x
        self.y = y
        self.entity = Entity(
            model='cube',
            color=color.red,
            scale=(0.8, 0.8, 0.8),
            position=(x, 0.5, y)
        )
        self.move_cooldown = 0
        self.move_interval = 1.0  # Move every 1 second
        
    def update(self, dt, player_pos):
        # Update move cooldown
        self.move_cooldown -= dt
        if self.move_cooldown <= 0:
            self.move_cooldown = self.move_interval
            self.move_randomly()  # For random movement
            # Alternatively, use: self.move_towards_player(player_pos)  # For basic AI
    
    def move_randomly(self):
        # Choose a random direction
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        dx, dy = random.choice(directions)
        
        new_x = self.x + dx
        new_y = self.y + dy
        
        if self.map_manager.is_valid_move(new_x, new_y):
            # Update enemy position
            self.map_manager.grid[self.x, self.y] = 0  # Clear previous position
            self.x = new_x
            self.y = new_y
            self.map_manager.grid[self.x, self.y] = 4  # Set new position
            self.entity.position = (self.x, 0.5, self.y)
    
    def move_towards_player(self, player_pos):
        # Simple AI to move towards the player
        px, py = player_pos
        
        # Determine best direction
        dx = 1 if self.x < px else -1 if self.x > px else 0
        dy = 1 if self.y < py else -1 if self.y > py else 0
        
        # Try preferred direction first
        if abs(px - self.x) > abs(py - self.y):
            # Try horizontal movement first
            if self.map_manager.is_valid_move(self.x + dx, self.y):
                new_x, new_y = self.x + dx, self.y
            elif self.map_manager.is_valid_move(self.x, self.y + dy):
                new_x, new_y = self.x, self.y + dy
            else:
                return  # No valid move
        else:
            # Try vertical movement first
            if self.map_manager.is_valid_move(self.x, self.y + dy):
                new_x, new_y = self.x, self.y + dy
            elif self.map_manager.is_valid_move(self.x + dx, self.y):
                new_x, new_y = self.x + dx, self.y
            else:
                return  # No valid move
                
        # Update enemy position
        self.map_manager.grid[self.x, self.y] = 0  # Clear previous position
        self.x = new_x
        self.y = new_y
        self.map_manager.grid[self.x, self.y] = 4  # Set new position
        self.entity.position = (self.x, 0.5, self.y)
```

### 5. Game Logic and Main Loop

```python
# game.py
from ursina import *
from map_manager import MapManager
from player import Player
from enemy import Enemy

class Game:
    def __init__(self):
        self.app = Ursina()
        
        # Create a map
        self.map_manager = MapManager(20, 20)
        self.map_manager.generate_map()
        
        # Create player at a random valid position
        player_placed = False
        while not player_placed:
            x = random.randint(1, self.map_manager.width-2)
            y = random.randint(1, self.map_manager.height-2)
            if self.map_manager.grid[x, y] == 0:
                self.player = Player(self.map_manager, x, y)
                self.map_manager.grid[x, y] = 3
                player_placed = True
        
        # Create some enemies
        self.enemies = []
        for _ in range(3):
            enemy_placed = False
            while not enemy_placed:
                x = random.randint(1, self.map_manager.width-2)
                y = random.randint(1, self.map_manager.height-2)
                if self.map_manager.grid[x, y] == 0:
                    enemy = Enemy(self.map_manager, x, y)
                    self.enemies.append(enemy)
                    self.map_manager.grid[x, y] = 4
                    enemy_placed = True
        
        # Set up camera
        self.camera_pivot = Entity()
        camera.parent = self.camera_pivot
        camera.position = (10, 15, 10)
        camera.rotation = (45, -45, 0)
        
        # Render the map
        self.map_manager.render()
        
        # Set up the update function
        self.time_since_last_update = 0
        
    def update(self):
        dt = time.dt
        self.time_since_last_update += dt
        
        # Update player
        self.player.update()
        
        # Update enemies
        for enemy in self.enemies:
            enemy.update(dt, (self.player.x, self.player.y))
            
        # Check if player collides with any enemy
        for enemy in self.enemies:
            if self.player.x == enemy.x and self.player.y == enemy.y:
                print("Game Over! You were caught by an enemy.")
                self.reset_game()
                break
        
        # Check if all goals are collected
        if 2 not in self.map_manager.grid:
            print("Victory! You collected all the goals.")
            self.reset_game()
    
    def reset_game(self):
        # Reset the game state
        self.map_manager.generate_map()
        
        # Reset player position
        player_placed = False
        while not player_placed:
            x = random.randint(1, self.map_manager.width-2)
            y = random.randint(1, self.map_manager.height-2)
            if self.map_manager.grid[x, y] == 0:
                self.player.x = x
                self.player.y = y
                self.player.entity.position = (x, 0.5, y)
                self.map_manager.grid[x, y] = 3
                player_placed = True
        
        # Reset enemies
        for enemy in self.enemies:
            enemy_placed = False
            while not enemy_placed:
                x = random.randint(1, self.map_manager.width-2)
                y = random.randint(1, self.map_manager.height-2)
                if self.map_manager.grid[x, y] == 0:
                    enemy.x = x
                    enemy.y = y
                    enemy.entity.position = (x, 0.5, y)
                    self.map_manager.grid[x, y] = 4
                    enemy_placed = True
    
    def run(self):
        self.app.run()
```

### 6. Main Entry Point

```python
# main.py
from game import Game

if __name__ == "__main__":
    game = Game()
    game.run()
```

## Advanced Features to Consider

Once you have the basic game working, here are some enhancements you could add:

1. **Better Enemy AI**
   - Pathfinding algorithms (A*)
   - Different enemy types with varying behaviors

2. **Improved Visuals**
   - Custom 3D models instead of primitives
   - Textures and materials
   - Lighting effects

3. **Game Mechanics**
   - Different types of goals with varying points
   - Power-ups that give temporary abilities (e.g., speed boost)
   - Time limits

4. **Sound Effects and Music**
   - Background music
   - Sound effects for movement, collecting goals, etc.

5. **UI Elements**
   - Score display
   - Health bar
   - Mini-map

6. **Level System**
   - Multiple levels with increasing difficulty
   - Save/load game progress

## Resources for Learning More

- [Ursina Engine Documentation](https://www.ursinaengine.org/documentation.html)
- [Panda3D Tutorials](https://docs.panda3d.org/1.10/python/introduction/tutorial/index)
- [3D Game Development with Python](https://realpython.com/pygame-a-primer/)
- [Free 3D Models](https://www.turbosquid.com/Search/3D-Models/free)

This outline should give you a good starting point for building your 3D game in Python. The code is designed to be modular and extensible, so you can easily add more features as you become more comfortable with game development.

---

