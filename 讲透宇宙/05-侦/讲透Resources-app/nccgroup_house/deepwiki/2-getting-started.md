<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/house · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipfile](Pipfile)
- [README.md](README.md)
- [app.py](app.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation, setup, and initial usage of House. It provides step-by-step instructions to get House running and connected to an Android device for dynamic analysis.

For detailed information about House's capabilities and features, see [Overview](#1). For advanced configuration options, see [Configuration and Device Management](#7).

## Prerequisites

Before installing House, ensure you have the following:

1. **Python Environment**: Python 3.x with pip3 installed
2. **Android Device**: A rooted Android device with USB debugging enabled  
3. **Frida Server**: Frida server running on the target Android device
4. **USB Connection**: The Android device connected via USB to your computer

The most critical requirement is having frida-server running on your rooted Android device, as this is how House communicates with and instruments target applications.

Sources: [README.md:144-147]()

## Installation Methods

House supports multiple installation approaches depending on your preferred Python environment management.

### Method 1: Using Pipenv (Recommended)

```bash
git clone https://github.com/nccgroup/house
cd house
pip3 install -r requirements.txt
pip3 install pipenv
pipenv --python=/usr/bin/python3 install
pipenv --python=/usr/bin/python3 shell
python3 app.py <PORT>
```

### Method 2: Using virtualenv

```bash
mkvirtualenv --python=/usr/local/bin/python3 house
workon house
pip install -r requirements.txt
python app.py <PORT>
```

### Method 3: macOS Specific

```bash
git clone https://github.com/nccgroup/house
cd house
pip3 install -r requirements.txt
pip3 install pipenv
pipenv --python=/usr/local/bin/python3 install
pipenv --python=/usr/local/bin/python3 shell
python3 app.py <PORT>
```

Sources: [README.md:20-43](), [requirements.txt:1-8](), [Pipfile:8-16]()

## Core Dependencies

House requires several key Python packages for operation:

| Package | Purpose |
|---------|---------|
| `flask` | Web application framework and HTTP server |
| `flask-socketio` | Real-time WebSocket communication |
| `frida` | Dynamic instrumentation toolkit |
| `jinja2` | Template engine for script generation |
| `colored` | Terminal output formatting |
| `flask-login` | User session management |
| `ipython` | Interactive Python shell features |

Sources: [requirements.txt:1-8](), [Pipfile:8-16]()

## Starting House

### Application Startup Flow

```mermaid
graph TD
    A["python3 app.py PORT"] --> B["app.py main()"]
    B --> C["init_conf()"]
    B --> D["init_cache()"]
    B --> E["init_settings()"]
    E --> F["socketio.run()"]
    F --> G["Flask + SocketIO Server"]
    G --> H["http://127.0.0.1:PORT"]
    
    C --> I["Load ./config/hook_conf.json"]
    C --> J["Load ./config/enum_conf.json"]  
    C --> K["Load ./config/intercept_conf.json"]
    C --> L["Load ./config/monitor_conf.json"]
```

**House Application Startup Process**

The main entry point for House is the `app.py` file. When started, it performs several initialization steps:

1. **Configuration Initialization**: Loads settings from `./config/` directory JSON files
2. **Cache Setup**: Prepares the `./cache/` directory for generated Frida scripts
3. **Device Detection**: Attempts to connect to USB-connected Android device via `frida.get_usb_device()`
4. **Web Server Launch**: Starts Flask application with SocketIO support on specified port

Sources: [app.py:142-198](), [app.py:156-186]()

### Command Line Usage

```bash
python3 app.py [PORT]
```

- If no port is specified, House defaults to port 8000
- The application binds only to localhost (127.0.0.1) for security  
- Access the web interface at `http://127.0.0.1:PORT`
- DNS rebinding protection restricts access to localhost only

Sources: [app.py:189-194](), [app.py:36-42]()

## Device Connection Flow

```mermaid
sequenceDiagram
    participant User
    participant app_py["app.py"]
    participant frida_python["frida-python"]
    participant AndroidDevice["Android Device"]
    participant frida_server["frida-server"]
    
    User->>app_py: "python3 app.py PORT"
    app_py->>frida_python: "frida.get_usb_device()"
    frida_python->>AndroidDevice: "USB Device Enumeration"
    AndroidDevice->>frida_server: "Check Server Status"
    frida_server-->>AndroidDevice: "Server Running"
    AndroidDevice-->>frida_python: "Device Available"
    frida_python-->>app_py: "Device Object"
    app_py-->>User: "Device Info in Web Interface"
    
    Note over User,frida_server: "Verify with: frida-ps -U"
```

**Device Connection and Verification Process**

Sources: [app.py:123](), [README.md:67-68]()

## Web Interface Access and Routes

House exposes several HTTP routes for different functionalities:

```mermaid
graph LR
    A["Browser Request"] --> B["app.py Flask Routes"]
    
    B --> C["/"]
    B --> D["/messages"]
    B --> E["/monitor"]
    B --> F["/enum_messages"]
    B --> G["/hook_conf"]
    B --> H["/monitor_conf"]
    
    C --> I["Main Interface"]
    D --> J["Hook Messages JSON"]
    E --> K["Monitor Messages JSON"]
    F --> L["Enumeration Output"]
    G --> M["Hook Configuration"]
    H --> N["Monitor Configuration"]
```

**House HTTP Route Structure**

Key routes include:
- `/`: Main web interface with DNS rebinding protection
- `/messages`: Returns `house_global.messages` as JSON
- `/hook_conf`: Returns current hook configuration  
- `/enum_messages`: Returns enumeration results
- `/script`: Debug route for viewing generated scripts

Sources: [app.py:36-76]()

## First-Time Setup Verification

After starting House, verify the setup by checking:

1. **Web Interface Access**: Navigate to `http://127.0.0.1:PORT` in your browser
2. **Device Recognition**: Confirm that device information appears on the main page
3. **Frida Connection**: Verify that `frida-ps -U` shows processes on your device
4. **Application Detection**: Check that target applications are visible for analysis

If device information doesn't appear, try clicking the "Refresh" button or restart both House and frida-server on the device.

Sources: [README.md:72-76]()

## Configuration File Structure

House uses a structured configuration system in the `./config/` directory:

```mermaid
graph TD
    A["House Startup"] --> B["Configuration Loading"]
    
    B --> C["./config/hook_conf.json"]
    B --> D["./config/enum_conf.json"] 
    B --> E["./config/intercept_conf.json"]
    B --> F["./config/monitor_conf.json"]
    
    C --> G["house_global.hook_conf"]
    D --> H["house_global.enum_conf"]
    E --> I["house_global.inspect_conf"]
    F --> J["house_global.monitor_conf"]
    
    G --> K["Hook Settings Storage"]
    H --> L["Enumeration Preferences"]
    I --> M["Interception Rules"]
    J --> N["Monitoring Parameters"]
```

**Configuration Loading and Global State Management**

These JSON configuration files are automatically loaded during startup and stored in the `house_global` object for runtime access throughout the application.

Sources: [app.py:158-186]()

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Cannot get device | frida-server not running or USB issues | Restart frida-server and House |
| Timeout errors | Multiple USB devices connected | Use single device, restart target app |
| Frida version mismatch | Client/server version differences | Update to matching versions (≥12.8.3) |
| Connection refused | Port conflicts or firewall | Try different port, check localhost access |
| Script loading errors | Invalid configuration files | Check JSON syntax in ./config/ files |

The application includes error handling for configuration loading, displaying error messages when JSON files are malformed.

Sources: [README.md:150-157](), [app.py:164-179]()

## Next Steps

Once House is successfully running and connected to your device:

1. **Explore the Interface**: Familiarize yourself with the web GUI components
2. **Try Enumeration**: Start with class and method enumeration features  
3. **Set Up Hooks**: Practice setting up basic function hooks
4. **Review Monitoring**: Enable monitoring for common operations

For detailed usage instructions, see [Basic Usage](#2.2). For comprehensive feature documentation, see [User Interface Guide](#6).

Sources: [README.md:59-139]()

---

