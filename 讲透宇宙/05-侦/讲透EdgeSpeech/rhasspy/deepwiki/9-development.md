<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 9 Development · fetched 2026-11-25 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.debian](Dockerfile.debian)
- [Dockerfile.nobuildx](Dockerfile.nobuildx)
- [Makefile.in](Makefile.in)
- [VERSION](VERSION)
- [configure](configure)
- [configure.ac](configure.ac)
- [debian/control.in](debian/control.in)
- [docs/command-listener.md](docs/command-listener.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/master-plan.md](docs/master-plan.md)
- [docs/profiles.md](docs/profiles.md)
- [mkdocs.yml](mkdocs.yml)
- [scripts/build-debian.sh](scripts/build-debian.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)
- [setup.py.in](setup.py.in)

</details>



This page provides information for developers who want to contribute to or extend Rhasspy. It covers the overall development environment, build system, code organization, and packaging process. For more specific information, see the following related pages:

- [Building from Source](#9.1) - Detailed instructions for building Rhasspy from source code
- [Build System](#9.2) - In-depth documentation of the build system architecture and dependencies
- [Creating Packages](#9.3) - Comprehensive guide to creating Docker images, Debian packages, and other distributions
- [Contributing](#9.4) - Guidelines and best practices for contributing to Rhasspy

## Development Environment Setup

To set up a development environment for Rhasspy, you'll need the following prerequisites:

- Python 3.7 or later
- GNU Make
- Autoconf
- C/C++ compiler (for certain dependencies)
- SWIG (for certain components like Pocketsphinx)
- Various system libraries (libatlas, portaudio, etc.)

The basic setup process is:

```bash
# Clone the repository
git clone https://github.com/rhasspy/rhasspy.git
cd rhasspy

# Configure the build
./configure

# Build Rhasspy and its dependencies
make

# Install in a virtual environment
make install

# Activate the virtual environment
source .venv/bin/activate
```

Sources: [configure:1-682](), [docs/contributing.md:28-39]()

## Rhasspy Code Organization

Rhasspy follows a modular architecture where each component is implemented as a separate Python module. These modules communicate via the Hermes protocol over MQTT.

Rhasspy Module Organization

```mermaid
graph TD
    RhasspyVoltron["bin/rhasspy-voltron"] --> RhasspyServerHermes["rhasspy-server-hermes"]
    RhasspyVoltron --> RhasspyProfile["rhasspy-profile"]
    RhasspyVoltron --> RhasspySupervisor["rhasspy-supervisor"]
    
    RhasspyServerHermes --> RhasspyHermes["rhasspy-hermes"]
    
    subgraph "Core Pipeline"
    AudioInput["Audio Input"] --> WakeWord["Wake Word Detection"]
    WakeWord --> SpeechToText["Speech to Text"]
    SpeechToText --> IntentRecognition["Intent Recognition"]
    IntentRecognition --> DialogueManagement["Dialogue Management"]
    DialogueManagement --> TextToSpeech["Text to Speech"]
    TextToSpeech --> AudioOutput["Audio Output"]
    end
    
    AudioInput --> RhasspyMicrophoneCli["rhasspy-microphone-cli-hermes"]
    AudioInput --> RhasspyMicrophonePyaudio["rhasspy-microphone-pyaudio-hermes"]
    
    AudioOutput --> RhasspySpeakersCli["rhasspy-speakers-cli-hermes"]
    
    WakeWord --> RhasspyWakeSnowboy["rhasspy-wake-snowboy-hermes"]
    WakeWord --> RhasspyWakePorcupine["rhasspy-wake-porcupine-hermes"]
    WakeWord --> RhasspyWakePrecise["rhasspy-wake-precise-hermes"]
    WakeWord --> RhasspyWakePocketsphinx["rhasspy-wake-pocketsphinx-hermes"]
    WakeWord --> RhasspyWakeRaven["rhasspy-wake-raven-hermes"]
    
    SpeechToText --> RhasspyAsrPocketsphinx["rhasspy-asr-pocketsphinx-hermes"]
    SpeechToText --> RhasspyAsrKaldi["rhasspy-asr-kaldi-hermes"]
    SpeechToText --> RhasspyAsrDeepspeech["rhasspy-asr-deepspeech-hermes"]
    SpeechToText --> RhasspyAsrVosk["rhasspy-asr-vosk-hermes"]
    
    IntentRecognition --> RhasspyNlu["rhasspy-nlu-hermes"]
    IntentRecognition --> RhasspyFuzzywuzzy["rhasspy-fuzzywuzzy-hermes"]
    IntentRecognition --> RhasspySnipsNlu["rhasspy-snips-nlu-hermes"]
    IntentRecognition --> RhasspyRasaNlu["rhasspy-rasa-nlu-hermes"]
    IntentRecognition --> RhasspyRemoteHttp["rhasspy-remote-http-hermes"]
    
    DialogueManagement --> RhasspyDialogue["rhasspy-dialogue-hermes"]
    DialogueManagement --> RhasspyHomeassistant["rhasspy-homeassistant-hermes"]
    
    TextToSpeech --> RhasspyTtsCli["rhasspy-tts-cli-hermes"]
    TextToSpeech --> RhasspyTtsWavenet["rhasspy-tts-wavenet-hermes"]
    TextToSpeech --> RhasspyTtsLarynx["rhasspy-tts-larynx-hermes"]
```

Sources: [.dockerignore:1-317](), [Dockerfile:254-289](), [Makefile.in:109-133]()

The main components of Rhasspy are:

- **rhasspy-voltron**: Main entry point that coordinates all components
- **rhasspy-server-hermes**: Web server and API
- **rhasspy-profile**: Handles profile settings and configuration
- **rhasspy-supervisor**: Manages Rhasspy services
- **rhasspy-hermes**: Implements the Hermes MQTT protocol

Each functional category (wake word detection, speech-to-text, etc.) has multiple implementation options, each in its own module. For example, wake word detection can be provided by Snowboy, Porcupine, Precise, Pocketsphinx, or Raven.

## Build System Architecture

Rhasspy uses a combination of Autoconf and Make for its build system. The build system handles downloading and building various dependencies as well as installing the Rhasspy modules.

Build System Architecture

```mermaid
graph TD
    ConfigureAC["configure.ac"] --> AutoConf["autoconf"]
    MacroDir["m4/"] --> AutoConf
    AutoConf --> ConfigureScript["configure script"]
    
    ConfigureScript -- "generates" --> Makefile["Makefile"]
    MakefileIn["Makefile.in"] -- "template for" --> Makefile
    
    Makefile -- "make all" --> Dependencies["External Dependencies"]
    Dependencies --> OpenGRM["opengrm"]
    Dependencies --> Phonetisaurus["phonetisaurus"]
    Dependencies --> Precise["precise"]
    Dependencies --> Pocketsphinx["pocketsphinx"]
    Dependencies --> Kaldi["kaldi"]
    Dependencies --> Julius["julius"]
    Dependencies --> Snowboy["snowboy"]
    Dependencies --> DeepSpeech["deepspeech"]
    Dependencies --> KenLM["kenlm"]
    Dependencies --> NanoTTS["nanotts"]
    
    Makefile -- "make install" --> InstallInit["install-init"]
    Makefile -- "make install" --> InstallDeps["install-dependencies"]
    Makefile -- "make install" --> InstallRhasspy["install-rhasspy"]
    
    InstallInit --> VirtualEnv["Python virtual environment"]
    InstallDeps --> DependencyInstalls["Install all dependencies"]
    InstallRhasspy --> SetupPyInstall["pip install ."]
```

Sources: [configure.ac:1-681](), [Makefile.in:42-190](), [setup.py.in:1-181]()

The build process follows these steps:

1. **Configure**: The `configure` script is generated from `configure.ac` using Autoconf. When run, it creates `Makefile` from `Makefile.in` and other files from their templates. It automatically detects the system architecture and sets appropriate options.

2. **Make**: Running `make` downloads and builds external dependencies based on configuration options. The dependency handling is defined in `Makefile.in`.

3. **Install**: Running `make install` sets up a virtual environment (if enabled), installs all dependencies, and installs the Rhasspy Python modules.

### Configuration Options

The `configure` script supports many options to customize the build:

| Option | Purpose |
|--------|---------|
| `--enable-in-place` | Use Python modules directly from source |
| `--disable-virtualenv` | Don't create a Python virtual environment |
| `--disable-wake` | Disable all wake word systems |
| `--disable-speech-to-text` | Disable all speech-to-text systems |
| `--disable-training` | Disable training tools |
| `--disable-precise` | Don't install Mycroft Precise wake word system |
| `--disable-kaldi` | Don't install Kaldi speech-to-text system |
| `--disable-snowboy` | Don't install Snowboy wake word system |

Additional environment variables:

- `RHASSPY_LANGUAGE`: Recommend settings for a specific language 
- `RHASSPY_WAKE_SYSTEM`: Only enable a specific wake word system
- `RHASSPY_SPEECH_SYSTEM`: Only enable a specific speech-to-text system

Sources: [configure.ac:250-618]()

## Packaging

Rhasspy can be packaged in several formats for distribution. The main packaging methods are Docker images and Debian packages.

Package Creation Workflow

```mermaid
graph TD
    SourceCode["Rhasspy Source Code"] --> DockerPackage["Docker Image"]
    SourceCode --> DebianPackage["Debian Package"]
    SourceCode --> VenvInstall["Virtual Env Install"]
    
    DockerPackage --> BuildDockerScript["scripts/build-docker.sh"]
    DebianPackage --> BuildDebianScript["scripts/build-debian.sh"]
    VenvInstall --> ConfigureMakeInstall["./configure && make && make install"]
    
    BuildDockerScript --> DockerfileMain["Dockerfile"]
    BuildDebianScript --> DockerfileDebian["Dockerfile.debian"]
    
    DockerfileMain --> DockerHub["Docker Hub: rhasspy/rhasspy"]
    DockerfileDebian --> DebOutput["dist/rhasspy_*.deb"]
```

Sources: [scripts/build-docker.sh:1-87](), [scripts/build-debian.sh:1-156](), [Dockerfile:1-294](), [Dockerfile.debian:1-204]()

### Docker Images

Docker images are built using the `scripts/build-docker.sh` script, which uses the main `Dockerfile` in the repository. The build process has two main stages:

1. **Build Stage**: Compiles all necessary dependencies and Python modules
2. **Run Stage**: Contains only what's needed to run Rhasspy

The Docker build supports multiple architectures:

| Architecture | Target Platform |
|--------------|-----------------|
| amd64        | x86_64 PCs/servers |
| armv7        | Raspberry Pi 2/3/4 (32-bit) |
| arm64        | Raspberry Pi 3/4 (64-bit) |
| armv6        | Raspberry Pi 0/1 |

By default, the build script uses Docker BuildX to create multi-architecture images. You can build for a single architecture by setting the `NOBUILDX` environment variable:

```bash
NOBUILDX=1 TARGETARCH=amd64 scripts/build-docker.sh
```

Sources: [Dockerfile:18-42](), [scripts/build-docker.sh:15-87]()

### Debian Packages

Debian packages are built using the `scripts/build-debian.sh` script, which uses `Dockerfile.debian`. This creates `.deb` packages for multiple architectures in the specified output directory.

```bash
scripts/build-debian.sh dist/
```

After building, the packages will be available in the `dist/` directory with names like `rhasspy_<version>_<arch>.deb`.

Sources: [scripts/build-debian.sh:9-156](), [debian/control.in:1-10]()

## Cross-Platform Development

Rhasspy supports multiple hardware platforms, and the build system automatically adapts to different target architectures. The `configure.ac` file contains architecture-specific configuration that enables or disables components based on the target platform.

For example, on a Raspberry Pi Zero (armv6), Precise is disabled by default, while Porcupine and Snowboy are enabled.

```
architecture: armv6
wake:
  mycroft precise: no
  porcupine: yes
  snowboy: yes
  raven: yes
  pocketsphinx: yes (source)
```

Sources: [configure.ac:110-246]()

## Development Workflow

A typical development workflow for contributing to Rhasspy:

1. **Fork and clone** the repository
2. **Set up** the development environment with `./configure --enable-in-place`
3. **Build** with `make`
4. **Install** with `make install`
5. **Activate** the virtual environment: `source .venv/bin/activate`
6. **Make changes** to the code
7. **Test changes**: Run checks and tests
8. **Create a pull request** from your fork

Key development practices:

- Discuss significant work in the issue tracker before starting
- Work on one conceptual piece at a time in separate branches
- Keep each commit focused on solving one problem
- Run checks and tests before committing changes
- Treat code, tests, and documentation as one unit

Sources: [docs/contributing.md:63-89]()

## Versioning and Release Process

Rhasspy uses semantic versioning. The current version is stored in the `VERSION` file at the root of the repository. This version is used when building Docker images and Debian packages.

Sources: [VERSION:1-2](), [scripts/build-debian.sh:17-19](), [scripts/build-docker.sh:34-36]()

## Getting Help

If you encounter issues or have questions while developing for Rhasspy:

- Check existing [issues on GitHub](https://github.com/rhasspy/rhasspy/issues)
- Join the [Rhasspy community](https://community.rhasspy.org)
- Look for issues labeled "help wanted" or "good first issue" if you're new to the project

Sources: [docs/contributing.md:91-97]()

---

