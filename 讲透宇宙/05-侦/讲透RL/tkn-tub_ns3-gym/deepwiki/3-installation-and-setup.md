<!-- source: DeepWiki mcp.deepwiki.com · repo tkn-tub/ns3-gym · page 3 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [NS3-VERSION](NS3-VERSION)
- [README.md](README.md)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)
- [model/ns3gym/requirements.txt](model/ns3gym/requirements.txt)
- [model/ns3gym/setup.py](model/ns3gym/setup.py)
- [protobuf-generate.cmake](protobuf-generate.cmake)

</details>



This page provides step-by-step instructions for installing and configuring the ns3-gym framework on your system. ns3-gym integrates OpenAI Gym with the ns-3 network simulator to enable reinforcement learning research in networking. For information about the overall architecture of ns3-gym, see [System Architecture](#2).

## Prerequisites and System Requirements

ns3-gym is designed to run on Linux systems with specific dependencies. While it may work on other platforms, the following setup has been thoroughly tested.

### System Recommendations

- **Operating System**: Ubuntu 22.04 or higher (recommended)
- **Python**: Python 3.6 or newer
- **Build Tools**: CMake, gcc, g++
- **Network Connectivity**: Required for downloading packages

The installation instructions assume you have administrative privileges or can use `sudo` on your system.

## Installation Process Overview

The installation process involves several key steps: setting up dependencies, installing ns-3, integrating ns3-gym, building the system, and installing the Python interface.

**Diagram: ns3-gym Installation Workflow**

```mermaid
flowchart TD
    A["Install Dependencies"] --> B["Download ns-3"]
    B --> C["Clone ns3-gym into contrib/opengym"]
    C --> D["Configure and Build ns-3"]
    D --> E["Install ns3gym Python Package"]
    E --> F["Run Example to Verify Installation"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:6-84]()

## Detailed Installation Steps

### 1. Install ns-3 Dependencies

First, install the basic requirements for C++ development:

```bash
sudo apt-get update
sudo apt-get install gcc g++ python3 python3-pip cmake
```

For more detailed ns-3 prerequisites, refer to the [ns-3 documentation](https://www.nsnam.org/docs/tutorial/html/getting-started.html#prerequisites/).

Sources: [README.md:11-16]()

### 2. Install ZMQ and Protocol Buffers

ZeroMQ (ZMQ) is used for communication between ns-3 and Python processes, while Protocol Buffers handle message serialization:

```bash
sudo apt-get update
sudo apt-get install libzmq5 libzmq3-dev
sudo apt-get install libprotobuf-dev
sudo apt-get install protobuf-compiler
sudo apt-get install pkg-config
```

Sources: [README.md:18-25](), [CMakeLists.txt:1-17]()

### 3. Download and Install ns-3

Download and extract the ns-3 package:

```bash
wget https://www.nsnam.org/releases/ns-allinone-3.40.tar.bz2
tar xf ns-allinone-3.40.tar.bz2
cd ns-allinone-3.40
```

Sources: [README.md:27-33]()

**Diagram: ns-3 and ns3-gym Integration**

```mermaid
flowchart TD
    subgraph "ns-3 Framework"
        ns3Core["ns-3 Core"]
        ns3Modules["Other ns-3 Modules"]
        contrib["contrib/ Directory"]
    end
    
    subgraph "ns3-gym Components"
        OpenGymDir["opengym/ Directory"]
        OpenGymInterface["OpenGym Interface"]
        OpenGymModels["Model Files"]
        OpenGymExamples["Example Programs"]
    end
    
    contrib --> OpenGymDir
    OpenGymDir --> OpenGymInterface
    OpenGymDir --> OpenGymModels
    OpenGymDir --> OpenGymExamples
    ns3Core <--> OpenGymInterface
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:34-41]()

### 4. Clone ns3-gym Repository

Clone the ns3-gym repository into the `contrib` directory as `opengym`:

```bash
cd ./ns-3.40/contrib
git clone https://github.com/tkn-tub/ns3-gym.git ./opengym
cd opengym/
git checkout app-ns-3.36+
```

> **Important**: The directory must be named `opengym` for the installation to work correctly.

Sources: [README.md:34-41]()

### 5. Configure and Build ns-3

Navigate back to the ns-3 directory and configure the build with examples enabled:

```bash
cd ../../
./ns3 configure --enable-examples
./ns3 build
```

During the configuration process, OpenGym Protocol Buffer messages are automatically generated for both C++ and Python.

Sources: [README.md:46-52](), [CMakeLists.txt:52-74]()

### 6. Install ns3gym Python Package

You have two options for installing the Python package:

#### Option 1: Install directly

```bash
cd ./contrib/opengym/
pip3 install --user ./model/ns3gym
```

#### Option 2: Install in a virtual environment (recommended)

```bash
cd ./contrib/opengym/
python3 -m venv ns3gym-venv
source ./ns3gym-venv/bin/activate
pip3 install ./model/ns3gym
```

The Python package requires several dependencies that will be automatically installed:
- pyzmq
- numpy
- protobuf==3.20.3
- gym

Sources: [README.md:54-66](), [model/ns3gym/setup.py:18-32](), [model/ns3gym/requirements.txt:1-4]()

## Verifying the Installation

### 1. Run a Basic Example

To verify that everything is working correctly, run the simple test example:

```bash
cd ./contrib/opengym/examples/opengym/ 
./simple_test.py
```

Sources: [README.md:70-74]()

### 2. Advanced Testing (Optional)

You can also start the ns-3 simulation script and Gym agent separately for debugging purposes:

```bash
# Terminal 1
./ns3 run "opengym"

# Terminal 2
cd ./contrib/opengym/examples/opengym/ 
./test.py --start=0
```

Sources: [README.md:76-84]()

## Potential Installation Issues

### Protocol Buffer Generation

If you encounter issues with Protocol Buffer generation, check if the message files have been properly generated:

- C++ files should be in `model/messages.pb.cc` and `model/messages.pb.h`
- Python files should be in `model/ns3gym/ns3gym/messages_pb2.py`

If these files are missing, you may need to run the configuration step again or check for errors during the build process.

Sources: [CMakeLists.txt:52-74](), [.gitignore:37-40]()

### ZMQ or Protobuf Not Found

If CMake reports that ZMQ or Protobuf is not found, ensure that:
1. You've installed all required packages
2. Your package manager has up-to-date package information
3. pkg-config is correctly installed

Sources: [CMakeLists.txt:1-17]()

## System Structure After Installation

Once installed, the system structure will look like this:

```mermaid
graph TD
    subgraph "ns-3.40/"
        ns3Core["ns-3 Core Files"]
        subgraph "contrib/opengym/"
            models["model/ - Core C++ files"]
            helper["helper/ - Helper classes"]
            examples["examples/ - Example scenarios"]
            subgraph "model/ns3gym/"
                pythonPkg["Python package files"]
                protoMsg["messages_pb2.py - Protocol messages"]
            end
        end
    end
    
    ns3Core --- models
    models --- helper
    models --- pythonPkg
    models --- protoMsg
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:34-66](), [CMakeLists.txt:19-49]()

## Next Steps

After successfully installing ns3-gym, you might want to:

1. Explore the provided examples to understand how the framework works
2. Learn how to create your own RL environments with ns3-gym
3. Understand the TCP RL environment, which is a primary example in ns3-gym

For more information about the examples included with ns3-gym, see [Additional Examples](#5). To learn about creating custom environments, see [Creating Custom Environments](#6.2).

Sources: [README.md:87-182]()

---

