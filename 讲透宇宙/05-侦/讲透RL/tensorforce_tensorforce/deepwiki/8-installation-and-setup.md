<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 8 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements-all.txt](requirements-all.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tensorforce/__init__.py](tensorforce/__init__.py)
- [test/test_environments.py](test/test_environments.py)

</details>



This page provides detailed instructions for installing Tensorforce and setting up your environment to begin working with the framework. For information on how to use Tensorforce after installation, see [Getting Started](#9).

## System Requirements

Before installing Tensorforce, ensure your system meets the following requirements:

```mermaid
graph TD
    subgraph "System Requirements"
        Python["Python 3.7+"]
        TF["TensorFlow 2.12.1"]
        OS["Operating System<br>(Linux, macOS, Windows)"]
    end
    
    subgraph "Optional Components"
        GYM["OpenAI Gym"]
        ALE["Arcade Learning Environment"]
        Retro["OpenAI Retro"]
        VizDoom["ViZDoom"]
        Tune["HPBandSter (for hyperparameter tuning)"]
        TFA["TensorFlow Addons"]
    end
    
    Python --> TF
    Python --> Installation["Tensorforce Installation"]
    OS --> Installation
    
    Installation --> GYM
    Installation --> ALE
    Installation --> Retro
    Installation --> VizDoom
    Installation --> Tune
    Installation --> TFA
```

- **Python**: Version 3.7 or higher is required
- **Operating Systems**: Compatible with Linux, macOS, and Windows
- **Hardware**: No specific hardware requirements, though a GPU is recommended for training larger models

Sources: [setup.py:144-151](), [requirements.txt:1-10]()

## Basic Installation

Tensorforce can be installed using pip or directly from the source code.

### Installing with pip

The simplest way to install Tensorforce is via pip:

```bash
pip install tensorforce
```

This installs the basic Tensorforce package with core dependencies.

### Installing from source

For the latest version or development purposes, you can install from the GitHub repository:

```bash
git clone https://github.com/tensorforce/tensorforce.git
cd tensorforce
pip install .
```

Sources: [setup.py:1-171]()

## Dependencies

### Core Dependencies

Tensorforce relies on the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| TensorFlow | 2.12.1 | Core ML framework |
| NumPy | ~1.21.5 | Numerical operations |
| gym | >=0.21.0, <0.23 | Reinforcement learning environments |
| h5py | >=3.6.0 | HDF5 file format support |
| matplotlib | >=3.5.1 | Visualization |
| msgpack & msgpack-numpy | >=1.0.3 & >=0.4.7.1 | Serialization |
| Pillow | >=9.0.0 | Image processing |
| tqdm | >=4.62.3 | Progress bars |

Sources: [requirements.txt:1-10]()

### Optional Dependencies and Feature Sets

Tensorforce organizes optional dependencies into feature sets that can be installed as needed:

```mermaid
graph TD
    subgraph "Tensorforce Core"
        Base["Base Installation"]
    end
    
    subgraph "Feature Sets"
        TFA["tfa<br>(TensorFlow Addons)"]
        Tune["tune<br>(Hyperparameter Tuning)"]
        Envs["envs<br>(All Environments)"]
        
        subgraph "Environment-Specific"
            ALE["ale<br>(Arcade Learning Environment)"]
            Gym["gym<br>(OpenAI Gym)"]
            Retro["retro<br>(OpenAI Retro)"]
            VizDoom["vizdoom<br>(ViZDoom)"]
            Carla["carla<br>(CARLA Simulator)"]
        end
        
        Docs["docs<br>(Documentation)"]
        Tests["tests<br>(Testing)"]
    end
    
    Base --> TFA
    Base --> Tune
    Base --> Envs
    Base --> ALE
    Base --> Gym
    Base --> Retro
    Base --> VizDoom
    Base --> Carla
    Base --> Docs
    Base --> Tests
    
    Envs --> ALE
    Envs --> Gym
    Envs --> Retro
    Envs --> VizDoom
```

To install with specific feature sets, use:

```bash
# For TensorFlow Addons
pip install tensorforce[tfa]

# For hyperparameter tuning
pip install tensorforce[tune]

# For all supported environments
pip install tensorforce[envs]

# For specific environments
pip install tensorforce[ale,gym,retro,vizdoom]

# For multiple feature sets
pip install tensorforce[tfa,tune,ale,gym]
```

Sources: [setup.py:153-168](), [requirements-all.txt:1-22]()

## Environment-Specific Setup

### OpenAI Gym

Gym provides a variety of environments for reinforcement learning:

```bash
pip install tensorforce[gym]
```

This installs Gym with Box2D and classic control environments. Tensorforce supports a wide range of Gym environments as shown in the test files.

Sources: [setup.py:161](), [test/test_environments.py:41-93]()

### Arcade Learning Environment (ALE)

ALE allows you to use Atari games as environments:

```bash
pip install tensorforce[ale]
```

Sources: [setup.py:160](), [test/test_environments.py:27-31]()

### OpenAI Retro

For classic video game environments:

```bash
pip install tensorforce[retro]
```

Sources: [setup.py:162](), [test/test_environments.py:95-99]()

### ViZDoom

For 3D first-person environments based on Doom:

```bash
pip install tensorforce[vizdoom]
```

Note: ViZDoom may require additional system dependencies based on your platform.

Sources: [setup.py:163](), [test/test_environments.py:116-121]()

### CARLA Simulator

For autonomous driving simulation:

```bash
pip install tensorforce[carla]
```

This installs PyGame and OpenCV which are needed for CARLA integration.

Sources: [setup.py:164]()

## Advanced Installation Options

### Installing All Features

To install Tensorforce with all optional features:

```bash
pip install -r requirements-all.txt
```

Or:

```bash
pip install tensorforce[tfa,tune,envs,docs,tests]
```

Sources: [requirements-all.txt:1-22]()

### Development Installation

For development purposes, install additional dependencies:

```bash
# For running tests
pip install tensorforce[tests]

# For building documentation
pip install tensorforce[docs]
```

Sources: [setup.py:165-168](), [docs/requirements.txt:1-9]()

## System Environment Variables

Tensorforce uses the following environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| TF_CPP_MIN_LOG_LEVEL | Controls TensorFlow logging verbosity (3=FATAL only) | 3 |

Sources: [tensorforce/__init__.py:19-20]()

## Verification

After installation, you can verify that Tensorforce is correctly installed:

```python
import tensorforce
print(tensorforce.__version__)
```

This should display the installed version number (e.g., 0.6.5).

You can also run a simple example to verify the full installation:

```bash
python -c "import tensorforce; from tensorforce import Agent, Environment; agent = Agent.create(agent='random', environment=dict(environment='gym', level='CartPole-v1')); environment = Environment.create(environment='gym', level='CartPole-v1'); states = environment.reset(); terminal = False; while not terminal: actions = agent.act(states=states); states, terminal, reward = environment.execute(actions=actions); agent.observe(terminal=terminal, reward=reward)"
```

This creates a random agent for the CartPole environment, runs one episode, and verifies that the core functionality works.

Sources: [tensorforce/__init__.py:22-26](), [setup.py:45-50]()

## Troubleshooting

### Common Issues

1. **TensorFlow version conflicts**: Ensure you're using TensorFlow 2.12.1 as specified in the requirements
2. **Missing system dependencies**: Some environments (like ViZDoom) may require additional system packages
3. **Import errors**: Verify that all dependencies are correctly installed

### Platform-Specific Notes

On Linux, you may need to install additional system packages for certain environments:

```bash
# For ViZDoom
sudo apt-get install build-essential zlib1g-dev libsdl2-dev libjpeg-dev \
nasm tar libbz2-dev libgtk2.0-dev cmake git libfluidsynth-dev libgme-dev \
libopenal-dev timidity libwildmidi-dev unzip

# For ALE
sudo apt-get install swig
```

Sources: [.travis.yml:10]()

---

