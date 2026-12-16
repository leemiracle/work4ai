<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 3 Installation · fetched 2026-11-25 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.debian](Dockerfile.debian)
- [Dockerfile.nobuildx](Dockerfile.nobuildx)
- [Makefile.in](Makefile.in)
- [README.md](README.md)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [requirements.txt](requirements.txt)
- [scripts/build-debian.sh](scripts/build-debian.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)

</details>



This page provides comprehensive documentation on installing Rhasspy, an offline voice assistant system designed to run on a variety of hardware platforms. If you're looking for configuration details after installation, see [Configuration and Profiles](#5).

## Installation Methods Overview

Rhasspy can be installed through several methods, each suitable for different use cases:

```mermaid
flowchart TD
    A["Choose Installation Method"]
    A --> B["Docker"]
    A --> C["Debian Package"]
    A --> D["Virtual Environment"]
    A --> E["Home Assistant Add-on"]
    
    B --> B1["Simplest method,<br>requires Docker"]
    C --> C1["Native installation<br>on Debian-based systems"]
    D --> D1["Direct source installation,<br>most customizable"]
    E --> E1["Integration with<br>Home Assistant"]
    
    subgraph "Architecture Support"
        F["amd64 (x86_64)"]
        G["armv7 (Raspberry Pi 2/3)"]
        H["arm64 (Raspberry Pi 3+/4)"]
        I["armv6 (Raspberry Pi Zero)"]
    end
    
    B -.-> F & G & H & I
    C -.-> F & G & H & I
    D -.-> F & G & H
    E -.-> F & G & H
```

Sources: [docs/installation.md:1-252](). [Dockerfile:1-16]().

## Docker Installation

Docker is the easiest way to install and run Rhasspy, providing a consistent environment across different platforms.

### Prerequisites

- Docker installed (run `curl -sSL https://get.docker.com | sh`)
- User added to the `docker` group (`sudo usermod -a -G docker $USER`)
- System reboot after adding user to the docker group

### Running with Docker

Run Rhasspy with the following command:

```bash
docker run -d -p 12101:12101 \
      --name rhasspy \
      --restart unless-stopped \
      -v "$HOME/.config/rhasspy/profiles:/profiles" \
      -v "/etc/localtime:/etc/localtime:ro" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
```

This command:
- Starts Rhasspy in the background (`-d`)
- Exposes the web interface on port 12101 (`-p 12101:12101`)
- Names the container "rhasspy" (`--name rhasspy`)
- Automatically restarts the container unless manually stopped (`--restart unless-stopped`)
- Stores profile data in `$HOME/.config/rhasspy/profiles` (`-v "$HOME/.config/rhasspy/profiles:/profiles"`)
- Uses the host's timezone (`-v "/etc/localtime:/etc/localtime:ro"`)
- Gives Rhasspy access to the sound devices (`--device /dev/snd:/dev/snd`)
- Specifies the English profile (`--profile en`)

After starting, access the web interface at [http://localhost:12101](http://localhost:12101).

### Docker Compose Example

If using Docker Compose, add the following to your `docker-compose.yml` file:

```yaml
rhasspy:
    image: "rhasspy/rhasspy"
    container_name: rhasspy
    restart: unless-stopped
    volumes:
        - "$HOME/.config/rhasspy/profiles:/profiles"
        - "/etc/localtime:/etc/localtime:ro"
    ports:
        - "12101:12101"
    devices:
        - "/dev/snd:/dev/snd"
    command: --user-profiles /profiles --profile en
```

### Raspberry Pi Zero Installation

Docker on Raspberry Pi Zero requires special handling:

1. Enable experimental features in Docker daemon:
   ```json
   {
     "experimental": true
   }
   ```
   (Add to `/etc/docker/daemon.json` using sudo)

2. Restart Docker: `sudo systemctl restart docker`

3. Pull the correct image:
   ```bash
   docker pull --platform linux/arm/v6 rhasspy/rhasspy
   ```

### Updating Docker Installation

To update your Rhasspy Docker installation:

1. Pull the latest image:
   ```bash
   docker pull rhasspy/rhasspy
   ```
   (For Raspberry Pi Zero: `docker pull --platform linux/arm/v6 rhasspy/rhasspy`)

2. Stop and remove the existing container:
   ```bash
   docker stop rhasspy
   docker rm rhasspy
   ```

3. Run the container again with your original `docker run` command.

With Docker Compose, simply run:
```bash
docker-compose pull
docker-compose up -d
```

```mermaid
flowchart TD
    A["Docker Installation Process"]
    A --> B["Install Docker"]
    B --> C["Pull Rhasspy Image"]
    C --> D["Run Container"]
    D --> E["Access Web UI<br>http://localhost:12101"]
    
    B1["Platform Detection"]
    B1 --> C1["amd64/x86_64"]
    B1 --> C2["armv7<br>Raspberry Pi 2/3"]
    B1 --> C3["arm64/aarch64<br>Raspberry Pi 3+/4"]
    B1 --> C4["armv6<br>Raspberry Pi Zero"]
    
    C -.-> B1
    
    subgraph "Docker Container Components"
        F["rhasspy-voltron<br>(entrypoint)"]
        G["MQTT Broker<br>(port 12183)"]
        H["Web Server<br>(port 12101)"]
        I["Audio<br>Devices"]
        J["Profile<br>Storage"]
    end
    
    D -.-> F
    F --> G & H & I & J
```

Sources: [docs/installation.md:5-113](). [Dockerfile:1-293](). [scripts/build-docker.sh:1-87]().

## Debian Package Installation

For Debian-based systems (Ubuntu, Raspberry Pi OS), you can install Rhasspy using `.deb` packages.

### Downloading the Package

Choose the appropriate package for your architecture:

| Architecture | Device Type | Download Link |
|--------------|-------------|--------------|
| amd64 | Desktops, laptops, servers | `rhasspy_<version>_amd64.deb` |
| armhf | Raspberry Pi 2/3/3+ (armv7) | `rhasspy_<version>_armhf.deb` |
| arm64 | Raspberry Pi 3+/4 | `rhasspy_<version>_arm64.deb` |
| armel | Raspberry Pi 0/1 | `rhasspy_<version>_armel.deb` |

To determine your architecture:
```bash
dpkg-architecture | grep DEB_BUILD_ARCH=
```

### Installing the Package

Install the package with:
```bash
sudo apt install /path/to/rhasspy_<version>_<arch>.deb
```

### Running Rhasspy

After installation, start Rhasspy with:
```bash
rhasspy --profile en
```

And access the web interface at [http://localhost:12101](http://localhost:12101).

### Troubleshooting

If you encounter a "can't find command 'mosquitto'" error:

1. Install mosquitto: `sudo apt install mosquitto`
2. If mosquitto is already installed but not in your PATH, run:
   ```bash
   PATH="$PATH:/usr/sbin" rhasspy --profile en
   ```

```mermaid
flowchart TD
    A["Debian Package Installation"]
    A --> B["Download .deb Package<br>for Your Architecture"]
    B --> C["Install Package<br>with apt"]
    C --> D["Run 'rhasspy' Command"]
    D --> E["Access Web UI<br>http://localhost:12101"]
    
    subgraph "Build Process"
        F["Dockerfile.debian"]
        F --> G["Build Stage"]
        G --> H["Python/Dependencies<br>Installation"]
        H --> I["Rhasspy Component<br>Installation"]
        I --> J["Create .deb Package"]
    end
    
    subgraph "Package Contents"
        K["Binary: /usr/bin/rhasspy"]
        L["Library: /usr/lib/rhasspy"]
        M["Components:<br>- Speech Recognition<br>- Intent Recognition<br>- Text to Speech<br>- Wake Word Detection"]
    end
```

Sources: [docs/installation.md:115-172](). [Dockerfile.debian:1-204](). [scripts/build-debian.sh:1-156]().

## Virtual Environment Installation

Installing Rhasspy in a Python virtual environment provides the most flexibility and customization options.

### Prerequisites

Install the required dependencies:

```bash
sudo apt-get update
sudo apt-get install \
       python3 python3-dev python3-setuptools python3-pip python3-venv \
       git build-essential libatlas-base-dev swig portaudio19-dev \
       supervisor mosquitto sox alsa-utils libgfortran4 libopenblas-dev \
       espeak flite \
       perl curl patchelf ca-certificates
```

### Building from Source

Clone the repository and build:

```bash
git clone --recursive https://github.com/rhasspy/rhasspy
cd rhasspy/
./configure --enable-in-place
make
make install
```

This installs Rhasspy in a virtual environment at `$PWD/.venv`. After installation, copy or link `rhasspy.sh` to your `PATH` as `rhasspy`.

### Customizing Installation

Customize your installation with `configure` options:

1. Language-specific installation:
   ```bash
   ./configure RHASSPY_LANGUAGE=fr --enable-in-place
   ```

2. Specific speech recognition system:
   ```bash
   ./configure RHASSPY_SPEECH_SYSTEM=deepspeech --enable-in-place
   ```

3. Specific wake word system:
   ```bash
   ./configure RHASSPY_WAKE_SYSTEM=precise --enable-in-place
   ```

4. Build from source (instead of downloading binaries):
   ```bash
   ./configure --disable-precompiled-binaries
   ```

Run `./configure --help` for more options.

### Updating

To update your Rhasspy virtual environment:

```bash
git submodule foreach git pull origin master
git pull origin master
./configure --enable-in-place
make
make install
```

```mermaid
flowchart TD
    A["Virtual Environment Installation"]
    A --> B["Install Dependencies"]
    B --> C["Clone Repository"]
    C --> D["Configure Build"]
    D --> E["Make and Install"]
    E --> F["Run Rhasspy"]
    
    subgraph "Build Configuration Options"
        G["--enable-in-place<br>Use source files directly"]
        H["RHASSPY_LANGUAGE=<lang><br>Specific language support"]
        I["RHASSPY_SPEECH_SYSTEM=<system><br>Specific speech-to-text"]
        J["RHASSPY_WAKE_SYSTEM=<system><br>Specific wake word system"]
        K["--disable-precompiled-binaries<br>Build all from source"]
    end
    
    D -.-> G & H & I & J & K
    
    subgraph "Installation Components"
        L["Virtual Environment"]
        M["Python Dependencies"]
        N["Speech Systems"]
        O["Wake Word Systems"]
        P["Text-to-Speech"]
        Q["Intent Recognition"]
    end
    
    E -.-> L --> M & N & O & P & Q
```

Sources: [docs/installation.md:176-235](). [Makefile.in:1-542]().

## Home Assistant Installation

Rhasspy can be installed as a Home Assistant add-on, providing seamless integration with your smart home setup.

### Installation Steps

1. Install the add-on using the "Add Repository" button in Home Assistant's Supervisor Add-on Store:
   [Home Assistant Add-on](https://my.home-assistant.io/redirect/supervisor_addon/?repository_url=https%3A%2F%2Fgithub.com%2Frhasspy%2Fhassio-addons&addon=47701997_rhasspy)

2. Before starting, configure audio access in the add-on settings:
   - Enable the "Audio" toggle switch
   - Select your input (microphone) and output (speaker) devices

3. Start the add-on and access Rhasspy through the Home Assistant interface.

```mermaid
flowchart TD
    A["Home Assistant Installation"]
    A --> B["Add Rhasspy Repository<br>to Home Assistant"]
    B --> C["Install Rhasspy Add-on"]
    C --> D["Configure Audio Access"]
    D --> E["Start Add-on"]
    E --> F["Access Rhasspy<br>through Home Assistant"]
    
    subgraph "Integration Points"
        G["Home Assistant<br>Event System"]
        H["Home Assistant<br>Entities"]
        I["Home Assistant<br>Services"]
        J["Home Assistant<br>Automations"]
    end
    
    F -.-> G & H & I & J
```

Sources: [docs/installation.md:238-248]().

## Windows Subsystem for Linux (WSL) Installation

While not officially supported as an end-user platform, you can run Rhasspy in WSL for development purposes.

### Installation Steps

1. Set up a WSL environment (preferably Debian or Ubuntu).
2. Follow the virtual environment installation steps described above.
3. Enable audio by installing a PulseAudio server on Windows and configuring WSL to use it.

Full details for audio setup can be found in the official documentation.

Sources: [docs/installation.md:252-358]().

## Hardware Compatibility

Rhasspy supports various hardware platforms, with some components having specific compatibility requirements:

| Architecture | Description | Compatibility Notes |
|--------------|-------------|---------------------|
| amd64 (x86_64) | Desktop/laptop/server | Full support for all components |
| armhf (armv7) | Raspberry Pi 2/3/3+ | Full support except for a few components |
| arm64 (aarch64) | Raspberry Pi 3+/4 | Limited support for some components (see below) |
| armv6 | Raspberry Pi Zero/1 | Limited support for resource-intensive components |

### Component Compatibility Matrix

This table summarizes which components work on different architectures:

| Component Group | amd64 | armhf | arm64 | armv6 |
|-----------------|-------|-------|-------|-------|
| Wake Word Detection | All systems | All systems | Limited | Basic systems |
| Speech-to-Text | All systems | All systems | Limited | Basic systems |
| Intent Recognition | All systems | All systems | All systems | All systems |
| Text-to-Speech | All systems | All systems | Limited | Basic systems |

For detailed compatibility information, see [Hardware Compatibility](#3.4).

### Recommended Hardware

For Raspberry Pi installations, you'll need:
- At least a 4GB SD card
- A good power supply (2.5A+ recommended)
- For Pi 3/4, a heatsink is recommended for sustained operation

For microphones, the following have been tested extensively:
- PlayStation Eye camera
- ReSpeaker 4 Mic Array
- ReSpeaker 2 Mics pHAT
- MATRIX Voice

```mermaid
flowchart LR
    A["Hardware Requirements"]
    A --> B["CPU Architecture"]
    A --> C["RAM"]
    A --> D["Storage"]
    A --> E["Audio Devices"]
    
    B --> B1["amd64<br>(Desktop/Server)"]
    B --> B2["armhf<br>(Raspberry Pi 2/3)"]
    B --> B3["arm64<br>(Raspberry Pi 3+/4)"]
    B --> B4["armv6<br>(Raspberry Pi Zero)"]
    
    C --> C1["1GB+ for armv6"]
    C --> C2["2GB+ for other platforms"]
    
    D --> D1["4GB+ SD card<br>for Raspberry Pi"]
    D --> D2["1GB+ free space<br>for installation"]
    
    E --> E1["Microphone<br>(Input)"]
    E --> E2["Speakers<br>(Output)"]
    
    E1 --> E11["USB Microphone"]
    E1 --> E12["ReSpeaker Arrays"]
    E1 --> E13["PlayStation Eye"]
    E1 --> E14["MATRIX Voice"]
```

Sources: [docs/hardware.md:1-56](). [docs/installation.md:1-358]().

## System Architecture

To understand how the installation fits into the larger Rhasspy ecosystem, here's an overview of the core components:

```mermaid
graph TD
    subgraph "Installation Methods"
        Docker["Docker Container"]
        Debian["Debian Package"]
        VirtualEnv["Virtual Environment"]
        HomeAssistant["Home Assistant Add-on"]
    end
    
    subgraph "Core Components"
        Server["rhasspy-server-hermes<br>Web & API Service"]
        ProfileMgr["rhasspy-profile<br>Configuration Management"]
        Supervisor["rhasspy-supervisor<br>Service Management"]
        MQTT["MQTT Broker<br>(mosquitto)"]
    end
    
    subgraph "Voice Processing Pipeline"
        WakeWord["Wake Word Detection"]
        STT["Speech-to-Text"]
        NLU["Intent Recognition"]
        TTS["Text-to-Speech"]
        Audio["Audio Input/Output"]
    end
    
    Docker --> Core
    Debian --> Core
    VirtualEnv --> Core
    HomeAssistant --> Core
    
    Core --> Server
    Core --> ProfileMgr
    Core --> Supervisor
    Core --> MQTT
    
    Server --> WakeWord
    Server --> STT
    Server --> NLU
    Server --> TTS
    Server --> Audio
    
    MQTT --- WakeWord
    MQTT --- STT
    MQTT --- NLU
    MQTT --- TTS
    MQTT --- Audio
```

Sources: [README.md:127-137](). [docs/installation.md:1-358]().

## Post-Installation Steps

After installing Rhasspy, follow these steps to get started:

1. Access the web interface at http://localhost:12101
2. Download a profile for your language from the dropdown menu
3. Configure your microphone and speakers in the Settings page
4. Train Rhasspy with your custom voice commands
5. Test the voice command recognition using the web interface
6. Connect Rhasspy to your home automation system (Home Assistant, Node-RED, etc.)

For more information on configuration and usage, see [Configuration and Profiles](#5) and [Core Components](#4).

Sources: [README.md:61-72](). [docs/index.md:64-75]().

---

