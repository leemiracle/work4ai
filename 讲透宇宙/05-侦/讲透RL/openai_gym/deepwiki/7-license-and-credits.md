<!-- source: DeepWiki mcp.deepwiki.com · repo openai/gym · page 7 License and Credits · fetched 2026-11-13 -->

# License and Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [gym/version.py](gym/version.py)
- [py.Dockerfile](py.Dockerfile)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test_requirements.txt](test_requirements.txt)

</details>



This document provides comprehensive information about the licensing, attributions, and credits for the OpenAI Gym library. For information about creating custom environments or contributing to the project, see [Development Guide](#5).

## License Information

OpenAI Gym is released under the MIT License, which provides users with significant freedom to use, modify, and distribute the software. Below are the key details of the license and special considerations for specific components.

### MIT License

The core OpenAI Gym library is licensed under the MIT License, which grants permission to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software, provided that the original copyright notice and permission notice are included in all copies.

The MIT License is a permissive license that places minimal restrictions on reuse, making it ideal for both academic and commercial purposes.

```
The MIT License

Copyright (c) 2016 OpenAI (https://openai.com)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

Sources: [LICENSE.md:1-21]()

### MuJoCo Models License

The MuJoCo models included in the Gym library are derived from MuJoCo models developed by Roboti LLC and are subject to a separate license:

```
This file is part of MuJoCo.     
Copyright 2009-2015 Roboti LLC.	
Mujoco		:: Advanced physics simulation engine
Source		: www.roboti.us
Version		: 1.31
Released 	: 23Apr16
Author		:: Vikash Kumar
Contacts 	: kumar@roboti.us
```

Users should be aware that while the Gym code is MIT licensed, the MuJoCo models have their own licensing terms that may impose additional restrictions.

Sources: [LICENSE.md:23-34]()

## Project Ownership and Maintenance

```mermaid
flowchart LR
    subgraph "Timeline"
        direction LR
        OpenAI["OpenAI\n(Original Creator)"] --> Community["Gym Community\n(Current Maintainer)"]
    end

    subgraph "Maintainers"
        direction TB
        Primary["Primary Contact:\njkterry@umd.edu"] 
        Contributors["Community\nContributors"]
    end

    Community --> Primary
    Community --> Contributors
```

OpenAI Gym was originally created by OpenAI in 2016. Over time, the library has transitioned to being maintained by the broader "Gym Community" rather than solely by OpenAI. The current primary contact for the project is listed as "jkterry@umd.edu" in the setup configuration.

Sources: [setup.py:51-52](), [LICENSE.md:3]()

## Version Information

The current version of OpenAI Gym at the time of this documentation is **0.26.2**. Version information is stored in the `gym/version.py` file and is used during the setup process.

To check the version of your installed Gym package, you can use:

```python
import gym
print(gym.__version__)
```

Sources: [gym/version.py:1](), [setup.py:7-12]()

## Dependencies and Requirements

OpenAI Gym has both core dependencies required for basic functionality and optional dependencies for specific environment types. Below is a detailed breakdown of these dependencies.

### Core Dependencies

These packages are required for all Gym installations:

| Dependency | Required Version | Purpose |
|------------|------------------|---------|
| numpy | >= 1.18.0 | Numerical computations |
| cloudpickle | >= 1.2.0 | Serialization |
| importlib_metadata | >= 4.8.0 (Python < 3.10) | Metadata handling |
| gym_notices | >= 0.0.4 | Notices and warnings |
| dataclasses | == 0.8 (Python 3.6 only) | Data class functionality |

Sources: [setup.py:64-69](), [requirements.txt:1-5]()

### Environment-Specific Dependencies

The following dependencies are required only for specific environment types:

```mermaid
graph TD
    Gym["OpenAI Gym\nCore Package"]
    
    subgraph "Environment Types"
        Atari["Atari\nEnvironments"]
        Box2D["Box2D\nEnvironments"]
        ClassicControl["Classic Control\nEnvironments"]
        MuJoCo["MuJoCo\nEnvironments"]
        ToyText["Toy Text\nEnvironments"]
        Other["Other\nUtilities"]
    end
    
    Gym --> Atari
    Gym --> Box2D
    Gym --> ClassicControl
    Gym --> MuJoCo
    Gym --> ToyText
    Gym --> Other
    
    Atari -->|"requires"| ALEPy["ale-py~=0.8.0"]
    Atari -->|"optional"| AutoROM["autorom[accept-rom-license]~=0.4.2"]
    
    Box2D -->|"requires"| Box2DPy["box2d-py==2.3.5"]
    Box2D -->|"requires"| PyGame1["pygame==2.1.0"]
    Box2D -->|"requires"| Swig["swig==4.*"]
    
    ClassicControl -->|"requires"| PyGame2["pygame==2.1.0"]
    
    MuJoCo -->|"option 1"| MuJoCoPy["mujoco_py<2.2,>=2.1"]
    MuJoCo -->|"option 2"| MuJoCoLib["mujoco==2.2"]
    MuJoCo -->|"requires"| Imageio["imageio>=2.14.1"]
    
    ToyText -->|"requires"| PyGame3["pygame==2.1.0"]
    
    Other -->|"requires"| LZ4["lz4>=3.1.0"]
    Other -->|"requires"| OpenCV["opencv-python>=3.0"]
    Other -->|"requires"| Matplotlib["matplotlib>=3.0"]
    Other -->|"requires"| MoviePy["moviepy>=1.0.0"]
```

Table of optional dependencies by environment type:

| Environment Type | Dependencies |
|------------------|-------------|
| Atari | ale-py ~= 0.8.0 |
| Atari (ROM license) | autorom[accept-rom-license] ~= 0.4.2 |
| Box2D | box2d-py == 2.3.5, pygame == 2.1.0, swig == 4.* |
| Classic Control | pygame == 2.1.0 |
| MuJoCo (option 1) | mujoco_py < 2.2, >= 2.1 |
| MuJoCo (option 2) | mujoco == 2.2, imageio >= 2.14.1 |
| Toy Text | pygame == 2.1.0 |
| Other Utilities | lz4 >= 3.1.0, opencv-python >= 3.0, matplotlib >= 3.0, moviepy >= 1.0.0 |

Sources: [setup.py:14-23](), [requirements.txt:7-15](), [test_requirements.txt:1-8]()

### Installation Options

Gym's setup allows for installing specific dependency groups using pip extras. For example:
- Basic installation: `pip install gym`
- With Atari support: `pip install gym[atari]`
- With all environments: `pip install gym[all]`
- For testing: `pip install gym[testing]`

Sources: [setup.py:15-36]()

## Python Compatibility

OpenAI Gym is compatible with Python 3.6 and later versions. The setup classifiers indicate support for:
- Python 3.6
- Python 3.7
- Python 3.8
- Python 3.9
- Python 3.10

Sources: [setup.py:53-61](), [setup.py:85]()

## How to Cite

While not explicitly mentioned in the provided files, academic work that uses OpenAI Gym should typically cite the original paper:

```
Brockman, G., Cheung, V., Pettersson, L., Schneider, J., Schulman, J., Tang, J., & Zaremba, W. (2016). 
OpenAI Gym. arXiv preprint arXiv:1606.01540.
```

## Project Resources

- Official website: https://www.gymlibrary.dev/
- GitHub repository: https://github.com/openai/gym

Sources: [setup.py:87]()