<!-- source: DeepWiki mcp.deepwiki.com · repo ZhiqingXiao/rl-book · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [en2024/README.md](en2024/README.md)
- [en2024/algo.md](en2024/algo.md)
- [en2024/cover.jpg](en2024/cover.jpg)
- [en2024/figure.md](en2024/figure.md)
- [en2024/iref.md](en2024/iref.md)
- [en2024/setup/setupmac.md](en2024/setup/setupmac.md)
- [en2024/setup/setupwin.md](en2024/setup/setupwin.md)
- [en2024/table.md](en2024/table.md)
- [zh2023/README.md](zh2023/README.md)
- [zh2023/setup/setupmac.md](zh2023/setup/setupmac.md)
- [zh2023/setup/setupwin.md](zh2023/setup/setupwin.md)

</details>



This page covers the software prerequisites for running the code examples in the `rl-book` repository and explains how to install them. It is scoped to the general setup process applicable to all modern editions (en2022, en2023, zh2023, en2024). For Windows-specific step-by-step instructions, see [Windows Setup](#2.1). For macOS, see [macOS Setup](#2.2). For an overview of what editions and folders exist in the repository, see [Repository Structure](#1.2).

---

## Prerequisites Summary

| Requirement | Version / Notes |
|---|---|
| Python | 3.10 (recommended; see note below) |
| Anaconda | Latest (Anaconda 3) |
| Jupyter Notebook | Required runtime — code **must** run in Jupyter Notebook |
| Gym | `gym[classic_control,toy_text,atari]` and extras |
| TensorFlow | 2.x (CPU version sufficient) |
| PyTorch | 1.x or 2.x (CPU version sufficient) |
| GPU | **Not required** — all examples run on a standard CPU-only PC |
| Disk space | ~13 GB for all components (excluding Visual Studio on Windows) |

> **Python version note:** Python 3.10 is recommended, not 3.11/3.12/3.13. The `gym[box2d]` extra depends on `pygame==2.1`, which does not support Python 3.12. Using 3.10 avoids compatibility issues.

Sources: [en2024/setup/setupwin.md:24-28](), [en2024/setup/setupmac.md:24-28](), [en2024/README.md:22-23]()

---

## Jupyter Notebook Is Required

All notebooks use the `display()` function from the Jupyter runtime. Running `.ipynb` files from VS Code, PyCharm, or plain `python` will fail. The only supported execution environment is Jupyter Notebook, launched from within the correct Anaconda conda environment.

Sources: [zh2023/README.md:91-91](), [en2024/README.md:161-161]()

---

## Installation Tiers

Installation is organized into parts. Each completed part unlocks additional chapters.

**Installation tier diagram (en2024 chapter numbering):**

```mermaid
graph TD
    P1["Part 1: Minimum\nconda env py310 + jupyter\nnumpy pandas scipy sympy matplotlib\ngym[classic_control,toy_text,atari]"]
    P2["Part 2: Deep RL Frameworks\ntensorflow + tensorflow_probability\npytorch\n(+ Visual Studio on Windows / Xcode on macOS)"]
    P31["Part 3.1: Box2D Environments\ngym[box2d]\n(requires SWIG)"]
    P32["Part 3.2: Board Games\nboardgame2"]
    P33["Part 3.3: Imitation Learning\npybullet\n(separate conda env required)"]

    P1 --> P2
    P2 --> P31
    P2 --> P32
    P2 --> P33

    P1 -->|"Chapters 1-5, 13, 15"| C1["Tabular RL\n(CliffWalking, FrozenLake,\nBlackjack, Taxi, Tiger)"]
    P2 -->|"+ Chapters 6-10, 12, 14, 16"| C2["Deep RL\n(MountainCar DQN, CartPole VPG,\nAcrobot AC, Pendulum DDPG,\nLunarLander SAC, PongNoFrameskip)"]
    P31 -->|"+ Chapters 10-11"| C3["Box2D\n(LunarLander, BipedalWalker)"]
    P32 -->|"+ Chapter 14"| C4["Tree Search\n(TicTacToe AlphaZero)"]
    P33 -->|"+ Chapter 16"| C5["Imitation Learning\n(HumanoidBulletEnv GAIL)"]
```

Sources: [en2024/setup/setupwin.md:8-11](), [en2024/setup/setupwin.md:73-73](), [en2024/setup/setupwin.md:112-114](), [en2024/setup/setupwin.md:146-147](), [en2024/setup/setupwin.md:148-150]()

---

## Package and Environment Structure

The following diagram maps the setup steps to specific pip/conda commands as they appear in the setup files.

**Conda environment and package mapping:**

```mermaid
graph LR
    subgraph "conda env: py310"
        JUP["jupyter\n(conda install jupyter)"]
        CORE["numpy pandas scipy sympy matplotlib\n(conda install ...)"]
        GYM["gym extras\n(pip install gym[classic_control,\ntoy_text,atari,\naccept-rom-license,other])"]
        TF["tensorflow + tensorflow_probability\n(pip install tensorflow tensorflow_probability)\n[macOS: tensorflow-macos]"]
        TORCH["pytorch\n(pip install pytorch)"]
        BOX2D["gym[box2d]\n(pip install gym[box2d])\nrequires: swig (system-level)"]
        BG2["boardgame2\n(pip install boardgame2)"]
    end

    subgraph "conda env: separate (pybullet)"
        PB["pybullet\n(pip install pybullet)\nrequires old Gym -- isolated env"]
    end

    JUP --> CORE --> GYM --> TF
    GYM --> TORCH
    TF --> BOX2D
    BOX2D --> BG2
```

Sources: [en2024/setup/setupwin.md:29-50](), [en2024/setup/setupwin.md:96-106](), [en2024/setup/setupwin.md:126-133](), [en2024/setup/setupwin.md:140-144](), [en2024/setup/setupwin.md:152-161](), [en2024/setup/setupmac.md:84-96]()

---

## Platform-Specific Notes

| Platform | Extra Dependency | Notes |
|---|---|---|
| Windows 10/11 | Visual Studio Community 2022 | Required before installing TensorFlow or PyTorch. Must include Windows 10 SDK or Windows 11 SDK. Old VS versions should be removed first. |
| Windows (GPU) | CUDA + cuDNN | TensorFlow GPU max supported version on Windows is 2.10. PyTorch GPU installs CUDA automatically. |
| macOS (all chips) | Xcode (from App Store) | Required before Part 2. M-chip Macs use `tensorflow-macos` instead of `tensorflow`. |
| macOS (`gym[box2d]`) | Homebrew + SWIG | Install Homebrew, then `brew install swig`, before `pip install gym[box2d]`. |
| Windows (`gym[box2d]`) | SWIG binary | Download from `swig.org`, unzip to a permanent path, add to system `PATH`, then restart. |

Sources: [en2024/setup/setupwin.md:75-87](), [en2024/setup/setupwin.md:107-108](), [en2024/setup/setupmac.md:74-78](), [en2024/setup/setupmac.md:106-123](), [en2024/setup/setupwin.md:117-124]()

---

## PyBullet Isolation

PyBullet (used for `HumanoidBulletEnv-v0` in Chapter 16 of en2024) depends on an old version of Gym that is incompatible with the primary environment. It must be installed in a **separate conda environment**. The reason is that Gym 0.25 changed `metadata["render.modes"]` to `metadata["render_modes"]`, but PyBullet releases have not been updated accordingly.

Sources: [en2024/setup/setupwin.md:148-161](), [en2024/README.md:83-84]()

---

## Launching Jupyter Notebook

After creating and activating a conda environment (e.g., `py310`), Jupyter must be launched in a way that uses that environment's kernel.

**On macOS:**

```
/opt/anaconda3/envs/py310/bin/jupyter-notebook
```

**On Windows** (from Command Prompt, not Anaconda Prompt):

```
C:%HOMEPATH%\anaconda3\python.exe C:%HOMEPATH%\anaconda3\cwp.py C:%HOMEPATH%\anaconda3\envs\py310 C:%HOMEPATH%\anaconda3\envs\py310\python.exe C:%HOMEPATH%\anaconda3\Scripts\jupyter-notebook-script.py C:%HOMEPATH%\Documents\Anaconda
```

The current working directory at launch time becomes the root directory for notebook file browsing. Chrome is recommended as the browser.

Sources: [en2024/setup/setupmac.md:57-68](), [en2024/setup/setupwin.md:57-69]()

---

## Chapter-to-Package Requirements

| Chapter Range | Environment | Deep Framework |
|---|---|---|
| Ch 1–5, 13, 15 | `gym[classic_control,toy_text,atari]` | Not required |
| Ch 6–10, 12, 14 | Same as above | TensorFlow 2 and/or PyTorch 1/2 |
| Ch 10–11 | + `gym[box2d]` | Required |
| Ch 14 | + `boardgame2` | Required |
| Ch 16 (en2024) | + `pybullet` (separate env) | Required |

For detailed step-by-step commands on your platform, see [Windows Setup](#2.1) or [macOS Setup](#2.2).

Sources: [en2024/setup/setupwin.md:8-11](), [en2024/setup/setupwin.md:71-73](), [en2024/setup/setupwin.md:110-114](), [en2024/setup/setupwin.md:135-137](), [en2024/setup/setupwin.md:146-150]()

---

