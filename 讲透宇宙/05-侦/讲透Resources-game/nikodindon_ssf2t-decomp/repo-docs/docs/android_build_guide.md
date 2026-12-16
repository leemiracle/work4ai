# Android Build Guide

## Prerequisites

- **WSL2** (Windows Subsystem for Linux) or native Linux
- **Python 3.10+**
- **Java JDK 17**

## Build Steps (on WSL/Linux)

```bash
# Install dependencies
sudo apt update && sudo apt install -y python3 python3-pip openjdk-17-jdk build-essential
pip3 install buildozer cython kivy

# Clone and build
git clone https://github.com/nikodindon/ssf2t-decomp.git
cd ssf2t-decomp
buildozer android debug
```

## APK Location

`bin/ssf2tdecomp-0.1.0-arm64-v8a-debug.apk`

## Install on Device

```bash
adb install bin/ssf2tdecomp-0.1.0-arm64-v8a-debug.apk
```

## Controls (Mobile)

- **D-pad** (left): Movement
- **Punch/Kick/Jump** (right): Actions
