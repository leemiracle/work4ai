<!-- source: DeepWiki mcp.deepwiki.com · repo UFund-Me/Qbot · page 2 Installation & Setup · fetched 2026-11-12 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [COMMUNITY.md](COMMUNITY.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/FQA.md](docs/FQA.md)
- [docs/Install_guide.md](docs/Install_guide.md)
- [docs/README.md](docs/README.md)
- [docs/statics/imgs/config_setting.jpg](docs/statics/imgs/config_setting.jpg)
- [docs/statics/imgs/email_config.jpg](docs/statics/imgs/email_config.jpg)
- [docs/statics/imgs/win_powershell.png](docs/statics/imgs/win_powershell.png)
- [env_setup.sh](env_setup.sh)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [requirements.txt](requirements.txt)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



This guide provides detailed instructions for installing and running the Qbot AI quantitative trading platform on different operating systems. Qbot currently supports Python 3.8 and 3.9 environments. Installation uses either Anaconda (recommended) or Docker.

For information about system architecture and key components, see page 1.1 and page 1.2. For post-install configuration (API keys, account JSON files, tokens), see page 2.1.

## System Requirements

Before installing Qbot, ensure your system meets the following requirements:

- **Operating System**: Windows, MacOS, or Linux (Ubuntu recommended)
- **Python**: Version 3.8 or 3.9 (other versions not officially tested)
- **Storage**: At least 5GB of free disk space
- **Memory**: Minimum 8GB RAM recommended

## Installation Methods

There are two primary methods to install Qbot. An automated shell script (`env_setup.sh`) is also available for Linux.

**Installation flow:**

```mermaid
flowchart TD
    A["Choose Installation Method"]
    A --> B["Anaconda (Recommended)"]
    A --> C["Docker (In Development)"]
    A --> D["env_setup.sh (Linux Automated)"]

    B --> E["conda create -n Qbot python=3.8"]
    E --> F["pip install -r dev/requirements.txt"]
    F --> G["Install wxPython + Ta-Lib (manual)"]
    G --> H["export PYTHONPATH"]
    H --> I["python main.py"]

    C --> J["docker build -t ufund-me:qbot-1.0.0 ."]
    J --> K["docker exec -it container bash"]

    D --> L["bash env_setup.sh"]
    L --> I
```

Sources: [docs/Install_guide.md:37-117](), [env_setup.sh:1-84](), [README.md:90-100]()

### Anaconda Installation (Recommended)

Anaconda provides the most stable and well-tested installation path for Qbot.

#### 1. Download and Install Anaconda

For **Linux**:
```bash
wget https://repo.continuum.io/archive/Anaconda3-5.3.1-Linux-x86_64.sh
bash Anaconda3-5.3.1-Linux-x86_64.sh
```

For **Windows** and **MacOS**, download the installer from the [Anaconda website](https://www.anaconda.com/products/individual) and follow the installation wizard.

After installation, add Anaconda to your PATH:
- **Linux/MacOS**: Add `export PATH=$HOME/anaconda3/bin:$PATH` to your `~/.bashrc` or `~/.zshrc` file
- **Windows**: This should be done automatically during installation

Verify installation by running:
```bash
conda list
```

#### 2. Create a Conda Environment

Create a dedicated environment for Qbot:

```bash
conda create -n Qbot python=3.8
conda activate Qbot
```

#### 3. Clone the Qbot Repository

```bash
cd ~/
git clone https://github.com/UFund-Me/Qbot
```

#### 4. Install Dependencies

Navigate to the Qbot directory and install required packages. The `dev/` directory contains pre-built wheels for packages that require manual installation (wxPython, Ta-Lib):

```bash
cd Qbot
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
pip install --no-index --find-links=$(pwd)/dev -r requirements.txt
```

Alternatively, install directly from PyPI (requires internet access):

```bash
pip install -r dev/requirements.txt
```

#### 5. Set PYTHONPATH

Before running, set the Python path to include the project root and the multi-factor model learner:

```bash
export PYTHONPATH=${PYTHONPATH}:$(pwd):$(pwd)/backend/multi-fact/mfm_learner
```

On Windows, use `set` instead of `export`.

Sources: [docs/Install_guide.md:64-69](), [env_setup.sh:10-22](), [README.md:98-99]()

### Special Library Installation

Two libraries require special attention during installation:

#### wxPython Installation

**Linux (Ubuntu 20.04)**:
```bash
pip install -U \
  -f https://extras.wxpython.org/wxPython4/extras/linux/gtk3/ubuntu-20.04/ \
  wxPython
```

**Windows**:
```bash
python -m pip install dev/wxPython-4.2.1-cp38-cp38-win_amd64.whl
```

**MacOS**:
```bash
brew install wxpython
```

#### Ta-Lib Installation

**Linux**:
```bash
python -m pip install dev/TA_Lib-0.4.28-cp38-cp38-linux_x86_64.whl
```

**Windows**:
```bash
python -m pip install dev/TA_Lib-0.4.21-cp38-cp38-win_amd64.whl
```

**MacOS**:
```bash
which brew || /usr/bin/ruby -e "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/master/install)"
brew install ta-lib
pip install ta-lib
```

The following table summarizes platform-specific wheel files included in `dev/`:

| Library | Linux | Windows | MacOS |
|---|---|---|---|
| wxPython | `dev/wxPython-4.2.0-cp38-cp38-linux_x86_64.whl` | `dev/wxPython-4.2.1-cp38-cp38-win_amd64.whl` | `brew install wxpython` |
| Ta-Lib | `dev/TA_Lib-0.4.28-cp38-cp38-linux_x86_64.whl` | `dev/TA_Lib-0.4.21-cp38-cp38-win_amd64.whl` | `brew install ta-lib && pip install ta-lib` |

Sources: [docs/Install_guide.md:76-93](), [requirements.txt:1-13]()

### MacOS Additional Requirements

MacOS users need to install additional dependencies before proceeding:

```bash
brew install hdf5
brew install c-blosc
export HDF5_DIR=/opt/homebrew/opt/hdf5 
export BLOSC_DIR=/opt/homebrew/opt/c-blosc
```

Sources: [docs/Install_guide.md:94-102]()

### Docker Installation (Alternative)

Docker support is currently under development. The Dockerfile is located in the `dev/` directory:

```bash
cd ~/Qbot/dev
docker build -t ufund-me:qbot-1.0.0 .
docker images
docker start <image-id>
docker exec -it <container-id> bash
```

Sources: [docs/Install_guide.md:110-120]()

### Automated Setup Script (Linux)

`env_setup.sh` automates the full Anaconda + dependency install process on Linux:

```bash
bash env_setup.sh
```

The script installs Anaconda, creates a `qbot` conda environment (Python 3.9), installs `requirements.txt`, and launches `main.py`. It also sets placeholder environment variables for email notification credentials (`USER_ID`, `PASSWORD`, `MAIL_LICENSE`) that you should replace with your own values.

Sources: [env_setup.sh:1-84]()

## Configuration

Detailed configuration is covered in page 2.1. As a summary, configuration involves:

- **API keys / tokens**: Set in the Settings → Parameter Configuration dialog (`ParamsConfigDialog`) within the GUI.
- **Account credentials**: JSON config files for each asset class (stocks, futures, options, crypto, funds).
- **Notification settings**: Email SMTP or WeChat credentials (also in the Settings dialog).

The configuration UI is launched from `main.py` → `MainFrame` (menu bar → Settings).

**Configuration entry points:**

```mermaid
flowchart LR
    mainpy["main.py"]
    mainpy --> MainFrame["MainFrame\nqbot/gui/mainframe.py"]
    MainFrame --> MenuBar["Menu Bar\n(Settings)"]
    MenuBar --> ParamsConfigDialog["ParamsConfigDialog\n(API keys, account config)"]
    MainFrame --> TradePanel["TradePanel\n(account credentials)"]
    ParamsConfigDialog --> tokens["tokens.json\n(API keys)"]
    ParamsConfigDialog --> accountjson["Account JSON files\n(stocks/futures/crypto/funds)"]
```

Sources: [docs/Install_guide.md:122-141](), [env_setup.sh:25-34]()

## Running Qbot

After installation and configuration, launch Qbot via `main.py`. The entry point initializes the `wx.App` and `MainFrame`.

```bash
# Linux / Windows
python main.py

# MacOS — must use pythonw, not python
pythonw main.py
```

The full recommended launch sequence:

```bash
cd ~/Qbot
export PYTHONPATH=${PYTHONPATH}:$(pwd):$(pwd)/backend/multi-fact/mfm_learner
python main.py       # or pythonw on Mac
```

Sources: [docs/Install_guide.md:142-147](), [env_setup.sh:71-78](), [README.md:98-100]()

## Verification

After installation, verify that Qbot is working correctly by checking the following:

1. The main interface loads without errors
2. You can access the backtesting panel
3. Data sources can be queried successfully
4. Trading platform connections are established

## Troubleshooting Common Issues

### No module named 'Crypto'

```
pip uninstall crypto
pip uninstall pycryptodome
pip install pycryptodome
```

### Font issues with matplotlib

If you encounter font warnings like: "matplotlib.font_manager - WARNING - findfont: Generic family 'sans-serif' not found because none of the following families were found: SimHei"

Follow the solutions in these resources:
- https://blog.csdn.net/weixin_47723732/article/details/134662968
- https://blog.csdn.net/weixin_54780036/article/details/138709739

### Bokeh version compatibility issue

If you see: "AttributeError: unexpected attribute 'plot_width' to figure, similar attributes are outer_width, width or min_width"

```
pip install bokeh==2.3.3
```

### Pandas indexing warning

If you encounter: "Multi-dimensional indexing (e.g. `obj[:, None]`) is no longer supported. Convert to a numpy array before indexing instead."

```
pip install --upgrade pandas
```

Sources: [docs/FQA.md:42-67]()

## Component Map After Installation

After a successful install, the following code entities are activated when `main.py` runs:

**Runtime component map (main.py entry point):**

```mermaid
graph TD
    mainpy["main.py"]

    mainpy --> wxApp["wx.App"]
    wxApp --> MainFrame["MainFrame\nqbot/gui/mainframe.py"]

    MainFrame --> ZhikuPanel["ZhikuPanel\n(投研智库)"]
    MainFrame --> WebPanel_cgpt["WebPanel\n(ChatGPT)"]
    MainFrame --> WebPanel_ai["WebPanel\n(AI选股)"]
    MainFrame --> WebPanel_fund["WebPanel\n(基金策略)"]
    MainFrame --> PanelBacktest["PanelBacktest\n(回测)"]
    MainFrame --> TradePanel["TradePanel\n(在线交易)"]

    PanelBacktest --> strategies["qbot/strategies/\n(backtrader strategies)"]
    PanelBacktest --> DataLayer["Data APIs\n(tushare, yfinance, akshare)"]

    TradePanel --> MainEngine["easyquant.MainEngine\npytrader/easyquant/main_engine.py"]
    MainEngine --> EventEngine["EventEngine"]
    MainEngine --> ClockEngine["ClockEngine"]
    MainEngine --> QuotationEngine["QuotationEngine"]
```

Sources: [docs/Install_guide.md:150-165](), [README.md:59-66]()

## Fund Strategies Module Installation

Qbot includes a fund strategies analysis module that can be set up separately:

```bash
cd ~/Qbot/pyfunds/fund-strategies
npm install
npm start
```

Alternatively, you can use Docker:

```bash
cd ~/Qbot/pyfunds/fund-strategies
docker build -t fund_strategy .
docker run -dp 8000:8000 fund_strategy --name="fund_strategy_instance"
```

Once started, you can access the fund strategies module at `http://localhost:8000`.

Sources: [pyfunds/fund-strategies/README.md:36-69]()

## Next Steps

After completing the installation and basic setup:

1. Explore the [User Interface](#3) to become familiar with Qbot's features
2. Learn about [Trading Strategies](#4) available in Qbot
3. Try [Backtesting Interface](#3.1) to test strategies with historical data
4. Set up [Automated Trading](#5) if desired

---

