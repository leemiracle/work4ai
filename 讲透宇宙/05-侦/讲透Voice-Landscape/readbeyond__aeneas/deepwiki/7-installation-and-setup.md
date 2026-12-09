<!-- source: DeepWiki mcp.deepwiki.com · repo readbeyond/aeneas · page 7 Installation and Setup · fetched 2026-12-09 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [aeneas/__init__.py](aeneas/__init__.py)
- [aeneas_check_setup.py](aeneas_check_setup.py)
- [check_dependencies.py](check_dependencies.py)
- [docs/source/conf.py](docs/source/conf.py)
- [install_dependencies.sh](install_dependencies.sh)
- [run_all_unit_tests.py](run_all_unit_tests.py)
- [wiki/HOWITWORKS.md](wiki/HOWITWORKS.md)
- [wiki/INSTALL.md](wiki/INSTALL.md)
- [wiki/PLATFORMS.md](wiki/PLATFORMS.md)
- [wiki/PYINSTALLER.md](wiki/PYINSTALLER.md)
- [wiki/TESTING.md](wiki/TESTING.md)

</details>



This page provides comprehensive instructions for installing and configuring aeneas on various operating systems. aeneas is a Python/C library and set of tools for automatic audio-text synchronization (forced alignment). For information about using aeneas after installation, please refer to the [Command Line Interface](#6) page.

## 1. Installation Overview

aeneas can be installed on Linux, Mac OS X, and Windows using different methods depending on your requirements and environment. This document covers all supported installation methods, required dependencies, and setup verification steps.

### 1.1 Supported Platforms

The table below lists the platforms where aeneas has been confirmed to work:

| OS                | 32/64 bit | Python 2.7 | Python 3.5+ | PyPy 5.x |
|-------------------|-----------|------------|-------------|----------|
| Linux (Debian/Ubuntu) | 32/64 | Yes | Yes | Yes |
| Mac OS X 10.9-10.12   | 64    | Yes | Yes | Yes |
| Windows 7/8.1/10      | 32/64 | Yes | Yes | Unknown |

Sources: [wiki/PLATFORMS.md:6-24]()

### 1.2 Installation Methods

The recommended installation methods for each platform are:

| Operating System | Recommended Installation Method |
|------------------|--------------------------------|
| Linux            | via `pip` |
| Mac OS X         | All-in-one installer or via `brew` |
| Windows          | All-in-one installer |

## 2. Dependencies

### 2.1 Required Dependencies

The following diagram shows the relationship between aeneas and its required dependencies:

```mermaid
graph TD
    aeneas["aeneas Library"]
    
    pylib["Python Dependencies"]
    bs4["BeautifulSoup4"]
    lxml["lxml"]
    numpy["numpy"]
    
    exttools["External Tools"]
    ffmpeg["FFmpeg"]
    ffprobe["FFprobe"]
    espeak["eSpeak"]
    
    cext["C Extensions"]
    cdtw["cdtw"]
    cmfcc["cmfcc"]
    cew["cew"]
    
    aeneas --> pylib
    pylib --> bs4
    pylib --> lxml
    pylib --> numpy
    
    aeneas --> exttools
    exttools --> ffmpeg
    exttools --> ffprobe
    exttools --> espeak
    
    aeneas --> cext
    cext --> cdtw
    cext --> cmfcc
    cext --> cew
```

Sources: [wiki/INSTALL.md:40-46](), [check_dependencies.py:89-102]()

#### Python Packages
- `BeautifulSoup4`: For text file parsing
- `lxml`: XML processing library
- `numpy`: Numerical operations (must be installed before aeneas)

#### External Tools
- `ffmpeg` and `ffprobe`: Audio file processing
- `espeak`: Text-to-speech synthesis

### 2.2 Optional Dependencies

- **Festival**: Alternative TTS engine (Linux, Mac)
- **eSpeak-ng**: Enhanced version of eSpeak
- **Cloud TTS Services**: AWS Polly, Nuance TTS
- **Platform-specific TTS**: MacOS TTS

### 2.3 C Extensions

aeneas includes C extensions that significantly improve performance:

```mermaid
graph TD
    pyImpl["Python Implementation"]
    pyDTW["DTW Algorithm"]
    pyMFCC["MFCC Extraction"]
    pyTTS["TTS Interface"]
    
    cExt["C/C++ Extensions"]
    cdtw["cdtw Extension"]
    cmfcc["cmfcc Extension"]
    cew["cew Extension (eSpeak)"]
    cfw["cfw Extension (Festival)"]
    
    envVars["Environment Variables"]
    withCDTW["AENEAS_WITH_CDTW"]
    withCEW["AENEAS_WITH_CEW"]
    withCMFCC["AENEAS_WITH_CMFCC"]
    forceCEW["AENEAS_FORCE_CEW"]
    forceCFW["AENEAS_FORCE_CFW"]
    
    pyDTW -->|"Falls back to"| cdtw
    pyMFCC -->|"Falls back to"| cmfcc
    pyTTS -->|"Falls back to"| cew
    pyTTS -->|"Falls back to"| cfw
    
    withCDTW -->|"Controls"| cdtw
    withCEW -->|"Controls"| cew
    withCMFCC -->|"Controls"| cmfcc
    forceCEW -->|"Forces"| cew
    forceCFW -->|"Forces"| cfw
```

Sources: [wiki/INSTALL.md:26-34]()

You can control C extension compilation with environment variables:

| Environment Variable | Purpose |
|---------------------|---------|
| `AENEAS_WITH_CDTW=False` | Disable cdtw compilation |
| `AENEAS_WITH_CEW=False` | Disable cew compilation |
| `AENEAS_WITH_CMFCC=False` | Disable cmfcc compilation |
| `AENEAS_FORCE_CEW=True` | Force cew compilation |
| `AENEAS_FORCE_CFW=True` | Force cfw compilation |

## 3. Installation Methods

### 3.1 OS-Independent Installation via `pip`

This method works on all supported platforms:

```mermaid
graph TD
    start["Start pip Installation"]
    instDeps["Install Dependencies:
    - ffmpeg/ffprobe
    - espeak
    - python-dev"]
    instNumpy["pip install numpy"]
    instAeneas["pip install aeneas"]
    verify["python aeneas_check_setup.py"]
    
    start --> instDeps
    instDeps --> instNumpy
    instNumpy --> instAeneas
    instAeneas --> verify
```

Steps:
1. Install dependencies:
   - `ffmpeg` and `ffprobe`
   - `espeak`
   - Python development package (`python-dev` or similar)

2. Install `aeneas`:
   ```bash
   pip install numpy
   pip install aeneas
   ```

**Note**: Install `numpy` before `aeneas`, otherwise the setup process will fail.

Sources: [wiki/INSTALL.md:39-56]()

### 3.2 Linux Installation

#### Via dependencies script and source
For Debian/Ubuntu-based distributions:

1. Use the dependencies installation script:
   ```bash
   wget https://raw.githubusercontent.com/readbeyond/aeneas/master/install_dependencies.sh
   bash install_dependencies.sh
   ```

2. Clone and set up aeneas:
   ```bash
   git clone https://github.com/ReadBeyond/aeneas.git
   cd aeneas
   pip install -r requirements.txt
   python setup.py build_ext --inplace
   python aeneas_check_setup.py
   ```

Sources: [wiki/INSTALL.md:58-103](), [install_dependencies.sh:32-67]()

### 3.3 Mac OS X Installation

Mac users have several options:

1. **All-in-one Installer** (recommended): Provides aeneas and all required dependencies in a single installer package. Download from the [SIL International releases page](https://github.com/sillsdev/aeneas-installer/releases).

2. **Via `brew`**:
   ```bash
   xcode-select --install
   brew update
   brew install danielbair/tap/aeneas
   ```

3. **Manual installation**:
   ```bash
   brew install espeak
   brew install ffmpeg
   brew install python
   # Add Python to path
   export PATH=/usr/local/bin:/usr/local/sbin:~/bin:$PATH
   # Install aeneas
   pip install numpy
   pip install aeneas
   ```

Sources: [wiki/INSTALL.md:106-271]()

### 3.4 Windows Installation

Windows users should use:

1. **All-in-one Installer** (strongly recommended): Provides aeneas and all required dependencies in a single installer package. Download from the [SIL International releases page](https://github.com/sillsdev/aeneas-installer/releases).

2. **Manual procedure**: Involves multiple steps including:
   - Creating a parent installation folder (e.g., `C:\sync`)
   - Installing eSpeak to `C:\sync\eSpeak`
   - Installing FFmpeg to `C:\sync\ffmpeg`
   - Installing Miniconda (Python 2.7.x)
   - Installing Python packages
   - Installing aeneas
   - Compiling C extensions

Sources: [wiki/INSTALL.md:274-489]()

## 4. Verifying Installation

After installation, verify that aeneas is correctly set up by running:

```bash
python aeneas_check_setup.py
```

A successful installation will show:

```
[INFO] aeneas         OK
[INFO] ffprobe        OK
[INFO] ffmpeg         OK
[INFO] espeak         OK
[INFO] aeneas.tools   OK
[INFO] aeneas.cdtw    COMPILED
[INFO] aeneas.cmfcc   COMPILED
[INFO] aeneas.cew     COMPILED
[INFO] All required dependencies are met and all available Python C extensions are compiled
[INFO] Enjoy running aeneas!
```

Sources: [aeneas_check_setup.py:89-127](), [check_dependencies.py:85-127]()

## 5. Troubleshooting

### 5.1 Common Issues

| Issue | Solution |
|-------|----------|
| Import errors for aeneas | Ensure aeneas and its dependencies are properly installed |
| Missing numpy | Install numpy before aeneas: `pip install numpy` |
| C extension compilation failures | Install development tools (`build-essential` on Linux) |
| FFmpeg/eSpeak not found | Ensure they're installed and in your PATH |

### 5.2 Platform-Specific Issues

#### Mac OS X Issues

- **C extension compilation failures**: Use `AENEAS_WITH_CEW=False` to disable problematic extensions:
  ```bash
  AENEAS_WITH_CEW=False python setup.py build_ext --inplace
  # or
  AENEAS_WITH_CEW=False pip install aeneas
  ```

- **eSpeak version issues**: Update brew and upgrade eSpeak:
  ```bash
  brew update && brew upgrade --cleanup espeak
  ```

#### Windows Issues

- **cew compilation issues**: The `cew` extension currently works only on 32-bit Windows machines
- **Unicode issues**: Set `PYTHONIOENCODING=UTF-8` in your environment
- **Path issues**: Ensure eSpeak and FFmpeg are properly added to the system PATH variable

Sources: [wiki/INSTALL.md:248-271](), [wiki/INSTALL.md:491-530]()

## 6. Installation for Developers

If you're developing with aeneas or want to run the test suite:

1. Clone the repository:
   ```bash
   git clone https://github.com/ReadBeyond/aeneas.git
   cd aeneas
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Compile C extensions:
   ```bash
   python setup.py build_ext --inplace
   ```

4. Run the verification script:
   ```bash
   python aeneas_check_setup.py
   ```

5. Run tests (optional):
   ```bash
   python run_all_unit_tests.py
   ```

Sources: [wiki/TESTING.md:1-116](), [run_all_unit_tests.py:72-152]()

## 7. Portable Distribution with PyInstaller

aeneas can be compiled into a standalone executable using PyInstaller:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller==3.1.1
   ```

2. Compile aeneas:
   ```bash
   # For a single file
   pyinstaller pyinstaller-onefile.spec
   # OR for a directory
   pyinstaller pyinstaller-onedir.spec
   ```

3. Distribute the file(s) created in the `dist/` directory

**Note**: Users will still need to install eSpeak and FFmpeg separately.

Sources: [wiki/PYINSTALLER.md:1-93]()

---

