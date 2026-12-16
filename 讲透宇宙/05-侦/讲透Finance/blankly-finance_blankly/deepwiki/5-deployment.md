<!-- source: DeepWiki mcp.deepwiki.com · repo blankly-finance/blankly · page 5 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/deployment/api.py](blankly/deployment/api.py)
- [blankly/deployment/cli.py](blankly/deployment/cli.py)
- [blankly/deployment/exchange_data.py](blankly/deployment/exchange_data.py)
- [blankly/deployment/keys.py](blankly/deployment/keys.py)
- [blankly/deployment/login.py](blankly/deployment/login.py)
- [blankly/deployment/new_cli.py](blankly/deployment/new_cli.py)
- [blankly/deployment/ui.py](blankly/deployment/ui.py)
- [blankly/frameworks/model/model.py](blankly/frameworks/model/model.py)
- [blankly/frameworks/strategy/strategy.py](blankly/frameworks/strategy/strategy.py)
- [blankly/frameworks/strategy/strategy_base.py](blankly/frameworks/strategy/strategy_base.py)

</details>



This page documents the deployment system in Blankly Finance, which enables users to package, upload, and run their trading strategies on the Blankly platform. For information about strategy development, see [Strategy Development](#3) and for backtesting locally, see [Backtesting System](#4).

## Overview of the Deployment System

The Blankly deployment system provides a command-line interface (CLI) for packaging trading strategies and deploying them to the Blankly platform. This enables users to run their strategies on dedicated infrastructure with monitoring, logging, and management capabilities.

### Deployment Workflow

```mermaid
graph TD
    A["Local Development"] --> B["Initialize Project"]
    B --> C["Configure API Keys"]
    C --> D["Develop Strategy"]
    D --> E["Local Testing/Backtesting"]
    E --> F["Platform Authentication"]
    F --> G["Package Model"]
    G --> H["Deploy to Blankly Platform"]
    H --> I["Monitor Performance"]
```

Sources: [blankly/deployment/cli.py:603-644](), [blankly/deployment/cli.py:284-298]()

## CLI Commands

The Blankly CLI provides commands for initializing projects, authenticating with the platform, and deploying models. The primary commands include:

| Command | Description |
|---------|-------------|
| `blankly init` | Initialize a new Blankly project with template files |
| `blankly login` | Authenticate with the Blankly platform |
| `blankly logout` | Log out of the Blankly platform |
| `blankly deploy` | Package and deploy a model to the platform |
| `blankly backtest` | Upload a model for backtesting on the platform |
| `blankly run` | Run a model locally for testing |
| `blankly key` | Manage exchange API keys |

Sources: [blankly/deployment/cli.py:339-384](), [blankly/deployment/new_cli.py:493-522]()

### CLI Architecture

```mermaid
graph TD
    A["blankly CLI"] --> B["blankly init"]
    A --> C["blankly login"]
    A --> D["blankly logout"]
    A --> E["blankly deploy"]
    A --> F["blankly backtest"]
    A --> G["blankly run"]
    A --> H["blankly key"]
    
    B --> B1["Generate project template"]
    B1 --> B2["Create configuration files"]
    
    E --> E1["Package model"]
    E1 --> E2["Select plan"]
    E2 --> E3["Upload to platform"]
    
    F --> F1["Package model"]
    F1 --> F2["Select backtest plan"]
    F2 --> F3["Upload for backtesting"]
    
    G --> G1["Run model locally"]
    
    H --> H1["Add key"]
    H --> H2["List keys"]
    H --> H3["Remove key"]
```

Sources: [blankly/deployment/cli.py:597-871](), [blankly/deployment/new_cli.py:483-532]()

## Deployment Process

The deployment process involves packaging the model, authenticating with the platform, selecting a deployment plan, and uploading the model. The following sequence diagram illustrates this process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Blankly CLI"
    participant API as "Blankly API"
    participant Platform as "Blankly Platform"
    
    User->>CLI: blankly deploy
    CLI->>User: Prompt for model information
    User->>CLI: Provide description
    CLI->>CLI: Zip project files
    
    CLI->>User: Select deployment plan
    User->>CLI: Choose plan
    
    CLI->>API: Upload package
    API->>Platform: Deploy model
    Platform-->>API: Deployment status
    API-->>CLI: Status response
    CLI-->>User: Deployment result
    CLI->>User: Open browser to model dashboard
```

Sources: [blankly/deployment/cli.py:603-644](), [blankly/deployment/api.py:127-138]()

## Configuration Files

Blankly uses several configuration files for deployment:

### blankly.json

The main deployment configuration file that specifies model information, Python version, and deployment settings.

```
{
  "model_id": "unique-model-identifier",
  "project_id": "project-identifier",
  "type": "strategy",
  "python_version": "3.9",
  "main_script": "bot.py",
  "working_directory": ".",
  "ignore_files": [".git/", "venv/", "__pycache__/", "price_caches/"],
  "api_key": "platform-api-key",
  "api_pass": "platform-api-pass",
  "backtest_args": {}
}
```

Sources: [blankly/deployment/cli.py:45](), [blankly/deployment/cli.py:191-273](), [blankly/deployment/new_cli.py:309-324]()

### keys.json

Contains API keys for connecting to exchanges.

```
{
  "coinbase_pro": {
    "portfolio-name": {
      "API_KEY": "your-api-key",
      "API_SECRET": "your-api-secret",
      "API_PASS": "your-api-passphrase",
      "sandbox": false
    }
  }
}
```

Sources: [blankly/deployment/keys.py:33-43](), [blankly/deployment/new_cli.py:292-306]()

### settings.json

Contains exchange-specific settings and configuration.

```
{
  "settings": {
    "binance": {
      "binance_tld": "com"
    },
    "alpaca": {},
    "coinbase_pro": {},
    "ftx": {
      "ftx_tld": "com"
    }
  }
}
```

Sources: [blankly/deployment/new_cli.py:284-290]()

### backtest.json

Specifies backtest configuration settings.

```
{
  "settings": {
    "use_price": "close",
    "smooth_prices": false,
    "GUI_output": true,
    "show_tickers_with_zero_delta": false,
    "save_initial_account_value": true,
    "show_progress_during_backtest": true,
    "quote_account_value_in": "USD"
  }
}
```

Sources: [blankly/deployment/new_cli.py:327-332]()

## Deployment System Components

The deployment system comprises several interrelated components:

```mermaid
classDiagram
    class CLI {
        +main()
        +login()
        +deploy()
        +backtest()
        +run()
    }
    
    class API {
        +exchange_token()
        +deploy()
        +backtest()
        +create_model()
        +list_models()
        +get_plans()
    }
    
    class AuthManager {
        +login()
        +logout()
        +is_logged_in()
        +get_token()
    }
    
    class PackageManager {
        +zip_dir()
        +zipdir()
    }
    
    class Model {
        +backtest()
        +run()
        +main()
        +teardown()
    }
    
    class Strategy {
        +start()
        +backtest()
        +add_price_event()
        +add_bar_event()
    }
    
    CLI --> API: "uses"
    CLI --> AuthManager: "uses"
    CLI --> PackageManager: "uses"
    API --> Model: "deploys"
    Model <|-- Strategy: "extends"
```

Sources: [blankly/deployment/cli.py:597-871](), [blankly/deployment/api.py:30-202](), [blankly/frameworks/model/model.py:34-113](), [blankly/frameworks/strategy/strategy.py:36-380]()

### CLI Component

The CLI component provides the user interface for interacting with the deployment system. It handles command parsing, user input, and interacting with other components.

Sources: [blankly/deployment/cli.py:339-384](), [blankly/deployment/cli.py:597-871]()

### API Component

The API component interfaces with the Blankly platform, handling authentication, model creation, and deployment.

```mermaid
graph TD
    A["API Class"] --> B["Authentication"]
    A --> C["Model Management"]
    A --> D["Deployment"]
    A --> E["Backtesting"]
    
    B --> B1["exchange_token()"]
    
    C --> C1["create_model()"]
    C --> C2["list_models()"]
    C --> C3["get_plans()"]
    
    D --> D1["deploy()"]
    
    E --> E1["backtest()"]
    E --> E2["backtest_deployed()"]
```

Sources: [blankly/deployment/api.py:30-202]()

### Authentication System

The authentication system manages user credentials and authentication with the Blankly platform.

```mermaid
graph TD
    A["Authentication"] --> B["login()"]
    A --> C["logout()"]
    A --> D["is_logged_in()"]
    
    B --> B1["Launch browser"]
    B1 --> B2["Wait for callback"]
    B2 --> B3["Store token"]
    
    C --> C1["Remove token"]
    
    D --> D1["Check token exists"]
    D1 --> D2["Verify token valid"]
```

Sources: [blankly/deployment/cli.py:390-561](), [blankly/deployment/login.py:32-109]()

### Packaging System

The packaging system prepares the model for deployment by creating a zip archive of the necessary files.

```mermaid
graph TD
    A["Packaging System"] --> B["zip_dir()"]
    B --> C["zipdir()"]
    
    C --> D["Create Temp Directory"]
    D --> E["Create Zip File"]
    E --> F["Add Project Files"]
    F --> G["Filter Ignored Files"]
    G --> H["Return Zip Path"]
```

Sources: [blankly/deployment/cli.py:284-298](), [blankly/deployment/cli.py:564-592]()

## Exchange Integration

The deployment system includes tools for managing exchange API keys and configurations:

```mermaid
graph TD
    A["Exchange Management"] --> B["Exchange Class"]
    A --> C["Key Management"]
    
    B --> B1["Exchange Metadata"]
    B --> B2["Test Functions"]
    
    C --> C1["load_keys()"]
    C --> C2["write_keys()"]
    C --> C3["add_key()"]
    C --> C4["check_key()"]
```

Sources: [blankly/deployment/exchange_data.py:31-103](), [blankly/deployment/keys.py:46-78]()

## Platform Integration

When a model is deployed to the Blankly platform, it benefits from several platform features:

1. **Hosting**: Models run on dedicated infrastructure with configurable resources
2. **Monitoring**: Real-time performance monitoring and alerting
3. **Backtesting**: Cloud-based backtesting with historical data
4. **Reporting**: Performance analytics and visualization
5. **Management**: Start, stop, and update deployed models

## Deployment Plans

The platform offers different deployment plans with varying resources:

```mermaid
graph TD
    A["Deployment Plans"] --> B["Live Trading Plans"]
    A --> C["Backtesting Plans"]
    
    B --> B1["Micro: Low CPU/RAM"]
    B --> B2["Small: Medium CPU/RAM"]
    B --> B3["Medium: High CPU/RAM"]
    
    C --> C1["Standard: Balanced resources"]
    C --> C2["Performance: High resources"]
```

Sources: [blankly/deployment/cli.py:301-315]()

## Examples

### Deploying a Strategy

To deploy a strategy to the Blankly platform:

1. Initialize the project:
   ```bash
   blankly init
   ```

2. Develop your strategy in `bot.py` (see [Strategy Development](#3))

3. Log in to the Blankly platform:
   ```bash
   blankly login
   ```

4. Deploy the strategy:
   ```bash
   blankly deploy
   ```

5. Follow the prompts to select a plan and provide version information

Sources: [blankly/deployment/cli.py:603-644]()

### Running a Backtest on the Platform

To run a backtest on the platform:

1. Configure your backtest parameters in `backtest.json`

2. Run the backtest command:
   ```bash
   blankly backtest
   ```

3. Select a backtest plan and provide a description

Sources: [blankly/deployment/cli.py:763-798]()

## Troubleshooting

Common deployment issues and solutions:

| Issue | Solution |
|-------|----------|
| Authentication failure | Run `blankly login` to re-authenticate |
| Missing configuration files | Run `blankly init` to regenerate files |
| Invalid API keys | Use `blankly key add` to update exchange API keys |
| Deployment failure | Check error messages and ensure all required files are present |
| Resource constraints | Select a higher-tier deployment plan |

Sources: [blankly/deployment/cli.py:603-644](), [blankly/deployment/new_cli.py:483-532]()

---

