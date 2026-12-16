<!-- source: DeepWiki mcp.deepwiki.com · repo myhhub/stock · page 6 Deployment and Operations · fetched 2026-11-12 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [instock/bin/run_job.bat](instock/bin/run_job.bat)
- [instock/bin/run_job.sh](instock/bin/run_job.sh)
- [instock/bin/run_web.bat](instock/bin/run_web.bat)
- [instock/bin/run_web.sh](instock/bin/run_web.sh)

</details>



This document provides comprehensive technical instructions for deploying and operating the InStock quantitative investment system in production environments. It covers Docker containerization, job execution and scheduling, database management, and operational procedures. For information about the system's web interface, see [Web Interface and Visualization](#5).

## System Deployment Architecture

The InStock system is designed for containerized deployment using Docker with multi-service architecture. The deployment consists of application containers, database services, and automated job scheduling integrated with Chinese stock market operating hours.

### Production Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Environment"
        subgraph "InStock Container"
            supervisord["supervisord<br>/data/InStock/supervisor/supervisord.conf"]
            web_service["web_service.py<br>Port 9988"]
            cron_daemon["cron daemon"]
            
            supervisord --> web_service
            supervisord --> cron_daemon
        end
        
        subgraph "Database Container"
            mariadb["MariaDB/MySQL<br>instockdb"]
        end
        
        subgraph "Job Execution System"
            run_job_sh["/data/InStock/instock/bin/run_job.sh"]
            execute_daily_job["execute_daily_job.py"]
            batch_jobs["Daily Job Scripts<br>*_daily_job.py"]
            
            cron_daemon --> run_job_sh
            run_job_sh --> execute_daily_job
            execute_daily_job --> batch_jobs
        end
        
        subgraph "Volume Mounts"
            config_vol["/data/InStock/instock/config"]
            log_vol["/data/InStock/instock/log"]
            cache_vol["/data/InStock/instock/cache"]
        end
    end
    
    subgraph "External Systems"
        eastmoney_api["Eastmoney APIs"]
        sina_api["Sina Finance APIs"]
        users["Web Users<br>Port 9988"]
    end
    
    web_service --> mariadb
    batch_jobs --> mariadb
    batch_jobs --> eastmoney_api
    batch_jobs --> sina_api
    users --> web_service
```

Sources: [docker/Dockerfile](), [instock/bin/run_web.sh](), [instock/bin/run_job.sh]()

## Core Operational Components

The system consists of three main operational layers:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Process Manager** | `supervisord` | Manages web service and cron daemon lifecycle |
| **Web Interface** | `web_service.py` on port 9988 | Provides user interface and data visualization |
| **Job Scheduler** | `cron` + shell scripts | Executes data processing jobs aligned with market hours |
| **Data Processing** | `execute_daily_job.py` | Orchestrates daily data collection and analysis |
| **Database Layer** | MariaDB/MySQL | Persistent storage for all financial data |

Sources: [docker/Dockerfile:76](), [instock/bin/run_web.sh:3](), [instock/bin/run_job.sh:6]()

## Docker Containerization

Docker provides the primary deployment mechanism for InStock, encapsulating all dependencies and runtime requirements in a consistent container environment optimized for financial data processing.

### Container Image Architecture

The InStock Docker image (`mayanghua/instock`) is built from Python 3.11-slim-bullseye with comprehensive financial computing capabilities:

```mermaid
flowchart TD
    subgraph "Docker Image Layers"
        base_image["python:3.11-slim-bullseye"]
        system_deps["System Dependencies<br>gcc, make, libmysqlclient-dev<br>cron, curl, build-essential"]
        python_deps["Python Dependencies<br>pandas, numpy, TA-Lib<br>tornado, bokeh, SQLAlchemy<br>PyMySQL, easytrader"]
        app_layer["InStock Application<br>/data/InStock/*"]
        config_layer["Process Configuration<br>supervisord.conf<br>crontab settings"]
        
        base_image --> system_deps
        system_deps --> python_deps
        python_deps --> app_layer
        app_layer --> config_layer
    end
```

Sources: [docker/Dockerfile:3-55]()

### Pre-built Image Deployment

Deploy using the official Docker Hub image:

```bash
# Pull latest stable version
docker pull mayanghua/instock:latest

# Production deployment with persistent volumes
docker run -d --name instock-prod \
  -p 9988:9988 \
  -v /opt/instock/config:/data/InStock/instock/config \
  -v /opt/instock/logs:/data/InStock/instock/log \
  -v /opt/instock/cache:/data/InStock/instock/cache \
  --restart unless-stopped \
  mayanghua/instock:latest
```

### Custom Image Building

Build customized images using the provided build system:

```mermaid
flowchart LR
    source_prep["Source Preparation<br>rsync stock/ files<br>exclude .git, __pycache__"]
    cron_setup["Cron Configuration<br>copy cron/ scripts"]
    docker_build["Docker Build<br>Dockerfile processing"]
    image_tag["Image Tagging<br>YYYYMM + latest"]
    registry_push["Registry Push<br>mayanghua/instock"]
    
    source_prep --> cron_setup
    cron_setup --> docker_build
    docker_build --> image_tag
    image_tag --> registry_push
```

```bash
# Execute build pipeline
cd stock/docker
./build.sh
```

The build script creates images tagged with both monthly timestamps and `latest`.

Sources: [docker/build.sh:3-18](), [docker/Dockerfile]()

### Container Runtime Environment

The container environment is configured with:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Working Directory** | `/data` | Application root |
| **Python Path** | `/data/InStock` | Module resolution |
| **Exposed Port** | `9988` | Web service access |
| **Timezone** | `Asia/Shanghai` | Chinese market alignment |
| **Locale** | `zh_CN.UTF-8` | Chinese language support |
| **Entrypoint** | `supervisord -n -c /data/InStock/supervisor/supervisord.conf` | Process management |

Sources: [docker/Dockerfile:7-76]()

### Volume Mount Strategy

Configure persistent storage for operational data:

| Mount Point | Host Path | Purpose |
|-------------|-----------|---------|
| `/data/InStock/instock/config` | `/opt/instock/config` | Configuration files, proxy settings |
| `/data/InStock/instock/log` | `/opt/instock/logs` | Application and job execution logs |
| `/data/InStock/instock/cache` | `/opt/instock/cache` | Database cache and temporary files |

Sources: [docker/Dockerfile:57-59]()

## Job Execution and Scheduling

InStock implements a comprehensive job scheduling system using cron and shell scripts, designed specifically for Chinese stock market operating hours and data processing workflows.

### Market-Aligned Cron Schedule

The cron configuration is optimized for Shanghai Stock Exchange trading patterns:

```mermaid
gantt
    title "InStock Job Execution Schedule"
    dateFormat  HH:mm
    axisFormat  %H:%M
    
    section Trading Hours (Mon-Fri)
    Morning Session    :active, ms, 09:30, 11:30
    Lunch Break        :lb, 11:30, 13:00  
    Afternoon Session  :active, as, 13:00, 15:00
    After Hours        :ah, 15:00, 17:30
    Evening Processing :active, ep, 17:30, 18:00
    
    section Job Execution
    Hourly Jobs        :crit, hj1, 09:30, 30m
    Hourly Jobs        :crit, hj2, 10:00, 30m
    Hourly Jobs        :crit, hj3, 10:30, 30m
    Hourly Jobs        :crit, hj4, 11:00, 30m
    Hourly Jobs        :crit, hj5, 13:00, 30m
    Hourly Jobs        :crit, hj6, 13:30, 30m
    Hourly Jobs        :crit, hj7, 14:00, 30m
    Hourly Jobs        :crit, hj8, 14:30, 30m
    Hourly Jobs        :crit, hj9, 15:00, 30m
    Daily Jobs         :milestone, dj, 17:30, 0m
    
    section Weekly Jobs
    Monthly Processing :mp, 10:30, 30m
```

The cron configuration in `/var/spool/cron/crontabs/root`:

```
*/30 9,10,11,13,14,15 * * 1-5 /bin/run-parts /etc/cron.hourly
30 17 * * 1-5 /bin/run-parts /etc/cron.workdayly  
30 10 * * 3,6 /bin/run-parts /etc/cron.monthly
```

Sources: [docker/Dockerfile:68-73]()

### Job Execution Architecture

```mermaid
flowchart TD
    subgraph "Job Execution Flow"
        cron["cron daemon"]
        run_parts["/bin/run-parts"]
        
        subgraph "Job Directories"
            cron_hourly["/etc/cron.hourly"]
            cron_workdayly["/etc/cron.workdayly"] 
            cron_monthly["/etc/cron.monthly"]
        end
        
        subgraph "Shell Scripts"
            run_job_sh["/data/InStock/instock/bin/run_job.sh"]
            run_job_bat["/data/InStock/instock/bin/run_job.bat"]
        end
        
        subgraph "Python Orchestration"
            execute_daily_job["execute_daily_job.py"]
        end
        
        subgraph "Individual Job Scripts"
            init_job["init_job.py"]
            basic_data_daily["basic_data_daily_job.py"]
            selection_data["selection_data_daily_job.py"]
            indicators_data["indicators_data_daily_job.py"]
            strategy_data["strategy_data_daily_job.py"]
            backtest_data["backtest_data_daily_job.py"]
        end
        
        cron --> run_parts
        run_parts --> cron_hourly
        run_parts --> cron_workdayly
        run_parts --> cron_monthly
        
        cron_hourly --> run_job_sh
        cron_workdayly --> run_job_sh
        cron_monthly --> run_job_sh
        
        run_job_sh --> execute_daily_job
        execute_daily_job --> init_job
        execute_daily_job --> basic_data_daily
        execute_daily_job --> selection_data
        execute_daily_job --> indicators_data
        execute_daily_job --> strategy_data
        execute_daily_job --> backtest_data
    end
```

Sources: [instock/bin/run_job.sh:6](), [docker/Dockerfile:60-67]()

### Cross-Platform Job Scripts

The system provides both Linux and Windows job execution scripts:

| Platform | Script | Execution Command |
|----------|---------|-------------------|
| **Linux/Docker** | `run_job.sh` | `/usr/local/bin/python3 /data/InStock/instock/job/execute_daily_job.py` |
| **Windows** | `run_job.bat` | `python execute_daily_job.py` (with working directory change) |

Both scripts support identical execution modes and parameter formats.

Sources: [instock/bin/run_job.sh:6](), [instock/bin/run_job.bat:25]()

### Job Execution Modes

The `execute_daily_job.py` orchestrator supports flexible execution patterns:

| Mode | Command Example | Purpose |
|------|-----------------|---------|
| **Current Date** | `python execute_daily_job.py` | Process today's market data |
| **Specific Date** | `python execute_daily_job.py 2023-03-01` | Process historical date |
| **Multiple Dates** | `python execute_daily_job.py 2023-03-01,2023-03-02` | Batch process discrete dates |
| **Date Range** | `python execute_daily_job.py 2023-03-01 2023-03-21` | Process continuous date range |

### Individual Job Components

| Job Script | Function | Execution Context |
|------------|----------|-------------------|
| `init_job.py` | Database schema creation and initialization | Manual/one-time setup |
| `basic_data_daily_job.py` | Real-time stock data collection | During trading hours |
| `basic_data_other_daily_job.py` | Non-real-time supplementary data | Post-market processing |
| `selection_data_daily_job.py` | Comprehensive stock screening and selection | Daily after close |
| `indicators_data_daily_job.py` | Technical indicator calculation | Daily post-processing |
| `klinepattern_data_daily_job.py` | Candlestick pattern recognition | Daily analysis |
| `strategy_data_daily_job.py` | Trading strategy application | Daily strategy execution |
| `backtest_data_daily_job.py` | Strategy performance backtesting | 2 hours after market close |
| `basic_data_after_close_daily_job.py` | Final end-of-day data processing | Evening completion |

Sources: [instock/bin/run_job.sh:14-22](), [instock/bin/run_job.bat:12-20]()

## Database Management and Configuration

InStock requires MySQL/MariaDB for persistent data storage, with specific database initialization and connection management procedures.

### Database Architecture

```mermaid
flowchart TD
    subgraph "Database Infrastructure"
        subgraph "Connection Management"
            database_py["database.py<br>Database Operations"]
            tablestructure_py["tablestructure.py<br>Schema Definitions"]
            torndb["TornDB<br>Connection Pool"]
            pymysql["PyMySQL<br>Driver"]
        end
        
        subgraph "Database Instance"
            instockdb["MySQL Database<br>instockdb"]
            
            subgraph "Core Tables"
                cn_stock_spot["CN_STOCK_SPOT"]
                cn_stock_indicators["CN_STOCK_INDICATORS"] 
                cn_stock_strategies["CN_STOCK_STRATEGIES"]
                cn_stock_kline_pattern["CN_STOCK_KLINE_PATTERN"]
                cn_stock_backtest["CN_STOCK_BACKTEST_DATA"]
            end
        end
        
        subgraph "Initialization"
            init_job_py["init_job.py<br>Schema Creation"]
        end
        
        database_py --> torndb
        torndb --> pymysql
        pymysql --> instockdb
        
        tablestructure_py --> init_job_py
        init_job_py --> instockdb
        
        instockdb --> cn_stock_spot
        instockdb --> cn_stock_indicators
        instockdb --> cn_stock_strategies
        instockdb --> cn_stock_kline_pattern
        instockdb --> cn_stock_backtest
    end
```

### Database Initialization Process

Database setup requires executing the initialization job:

```bash
# Manual database initialization
docker exec -it instock-prod /usr/local/bin/python3 \
    /data/InStock/instock/job/init_job.py
```

This creates all required table structures as defined in `tablestructure.py`.

### Configuration Management

The system requires configuration files for database connectivity and external API access:

| Configuration File | Purpose | Location |
|-------------------|---------|----------|
| Database connection | MySQL/MariaDB connection parameters | `/data/InStock/instock/config/` |
| Proxy settings | External API proxy configuration | `/data/InStock/proxy.txt` |
| Trading client | Automated trading broker settings | `/data/InStock/trade_client.json` |

Sources: Referenced from high-level system diagrams

## Process Management with Supervisord

Supervisord orchestrates all long-running processes within the Docker container, providing automatic restart capabilities and unified process control.

### Supervisord Process Architecture

```mermaid
flowchart TD
    subgraph "Container Process Management"
        docker_entrypoint["Docker ENTRYPOINT"]
        supervisord_conf["supervisord.conf<br>/data/InStock/supervisor/"]
        supervisord_daemon["supervisord -n -c"]
        
        subgraph "Managed Processes"
            web_service_py["web_service.py<br>Port 9988<br>Tornado Server"]
            cron_service["cron service<br>Job Scheduling"]
        end
        
        subgraph "Process Monitoring"
            auto_restart["Automatic Restart"]
            log_management["Log Management"]
            health_check["Health Monitoring"]
        end
        
        docker_entrypoint --> supervisord_conf
        supervisord_conf --> supervisord_daemon
        supervisord_daemon --> web_service_py
        supervisord_daemon --> cron_service
        
        supervisord_daemon --> auto_restart
        supervisord_daemon --> log_management
        supervisord_daemon --> health_check
    end
```

### Web Service Management

The Tornado-based web service is launched through both direct execution and supervisord management:

```bash
# Direct web service execution (development)
/usr/local/bin/python3 /data/InStock/instock/web/web_service.py

# Production access
http://localhost:9988/
```

The web service provides the primary user interface for system interaction and data visualization.

Sources: [docker/Dockerfile:76](), [instock/bin/run_web.sh:3-6]()

## Data Volume Configuration

For persistent data storage and customization, it's recommended to mount the following volumes when running the Docker container:

1. Configuration directory: `/data/InStock/instock/config`
2. Log directory: `/data/InStock/instock/log`
3. Database data (if using internal database): `/data/InStock/instock/cache`

```bash
docker run -d --name instock \
  -p 9988:9988 \
  -v /path/to/config:/data/InStock/instock/config \
  -v /path/to/logs:/data/InStock/instock/log \
  -v /path/to/data:/data/InStock/instock/cache \
  mayanghua/instock:latest
```

## Deployment Workflow

The complete deployment workflow involves the following steps:

```mermaid
flowchart TD
    subgraph "InStock Deployment Workflow"
        A["Pull Docker Image<br>mayanghua/instock:latest"]
        B["Run Container with<br>Appropriate Volumes"]
        C["Access Web UI<br>http://localhost:9988"]
        D["Configure Database<br>Connection"]
        E["Initialize Database<br>Using init_job.py"]
        F["Wait for Scheduled Jobs<br>to Populate Data"]
        G["System Ready for Use"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

Sources: [docker/Dockerfile](), [instock/bin/run_job.sh](), [instock/bin/run_web.sh]()

## Troubleshooting

### Common Issues

1. **Container fails to start**
   - Check if the required ports are available
   - Verify volume mount permissions
   - Review container logs: `docker logs instock`

2. **Jobs not running**
   - Check if cron service is running within container
   - Verify system time and timezone settings
   - Check job logs in `/data/InStock/instock/log`

3. **Web interface not accessible**
   - Verify the container is running
   - Check if port 9988 is exposed and mapped correctly
   - Review web service logs in `/data/InStock/instock/log`

For more details about the web interface and user interactions, see [Web Interface](#5).

---

