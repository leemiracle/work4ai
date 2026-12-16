<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 10 Troubleshooting and Support · fetched 2026-11-13 -->

# Troubleshooting and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/02-feature-request.yml](.github/ISSUE_TEMPLATE/02-feature-request.yml)
- [.github/ISSUE_TEMPLATE/03-ai-and-config.yml](.github/ISSUE_TEMPLATE/03-ai-and-config.yml)
- [_image/feishu.png](_image/feishu.png)
- [trendradar/commands/doctor.py](trendradar/commands/doctor.py)

</details>



This page provides a systematic approach to diagnosing and resolving issues in TrendRadar. It covers general troubleshooting strategies, common error patterns, diagnostic tools, and where to find help.

As a parent page, this section introduces high-level diagnostic workflows and tools. For specific configuration problems, see [Common Configuration Issues](#10.1). For deployment environment-specific issues (GitHub Actions, Docker, Local), see [Deployment-Specific Debugging](#10.2). For details on verification tests, see [Test Suite and Quality Checks](#10.3).

---

## Diagnostic Tools and Commands

TrendRadar includes built-in diagnostic tools to verify environment health and scheduling status.

### Environment Health Check (`doctor`)
The `run_doctor` function in `trendradar/commands/doctor.py` performs a comprehensive system check. It validates Python version, file existence, configuration loading, AI connectivity, storage permissions, and notification channels [trendradar/commands/doctor.py:59-125]().

**Key checks performed:**
*   **Python Version:** Ensures `>= 3.10` [trendradar/commands/doctor.py:69-74]().
*   **File Integrity:** Checks for `config.yaml` and `frequency_words.txt` [trendradar/commands/doctor.py:80-92]().
*   **Storage:** Verifies if the `output/` directory is writable [trendradar/commands/doctor.py:190-198]().
*   **AI Validation:** Uses `AIClient.validate_config()` to check API keys and models [trendradar/commands/doctor.py:145-157]().

Sources: [trendradar/commands/doctor.py:59-201]()

### Scheduling Status (`status`)
The status handler provides a real-time view of the scheduler's state, including the current period, active behavior flags (`collect`/`analyze`/`push`), and "once-per-day" execution tracking.

---

## Quick Diagnostic Workflow

Use this decision tree to identify which troubleshooting area to investigate first:

```mermaid
graph TD
    Start["TrendRadar Issue"]
    
    Start --> CheckRun{Does application<br/>start successfully?}
    
    CheckRun -->|No| CheckConfig["Check Configuration<br/>Loading Errors"]
    CheckRun -->|Yes| CheckData{Is data being<br/>collected?}
    
    CheckConfig --> ConfigError["See section 10.1:<br/>Configuration Issues"]
    
    CheckData -->|No| CheckFetch["Check Crawler/RSS<br/>Fetch Errors"]
    CheckData -->|Yes| CheckProcess{Are reports<br/>generated?}
    
    CheckFetch --> FetchError["Check:<br/>- Network connectivity<br/>- Proxy settings<br/>- API rate limits"]
    
    CheckProcess -->|No| CheckStorage["Check Storage<br/>Backend Errors"]
    CheckProcess -->|Yes| CheckNotif{Are notifications<br/>sent?}
    
    CheckStorage --> StorageError["See section 10.2:<br/>Storage Issues"]
    
    CheckNotif -->|No| CheckWebhook["Check Webhook<br/>Configuration"]
    CheckNotif -->|Yes| CheckAI{Is AI analysis<br/>working?}
    
    CheckWebhook --> WebhookError["See section 10.1:<br/>Notification Config"]
    
    CheckAI -->|No| CheckAIConfig["Check AI API<br/>Configuration"]
    CheckAI -->|Yes| CheckSchedule{Is scheduling<br/>working as expected?}
    
    CheckAIConfig --> AIError["See section 10.1:<br/>AI Configuration"]
    
    CheckSchedule -->|No| ScheduleError["See section 10.1:<br/>Schedule Configuration"]
    CheckSchedule -->|Yes| Success["System Healthy"]
```

Sources: [.github/ISSUE_TEMPLATE/01-bug-report.yml:46-57]()

---

## System Failure Points Map

This diagram associates code entities with common failure points across the system.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigYAML["config.yaml"]
        FreqWords["frequency_words.txt"]
        
        ConfigYAML -.Error.-> LoadError["load_config() fails"]
        FreqWords -.Error.-> ParseError["Keyword regex error"]
    end
    
    subgraph "Core Logic"
        AppContext["AppContext"]
        Doctor["run_doctor()"]
        
        AppContext -.Error.-> InitError["Service init failure"]
        Doctor -.Diagnostics.-> Report["doctor_report.json"]
    end
    
    subgraph "AI Subsystem"
        AIClient["AIClient"]
        LiteLLM["LiteLLM Call"]
        
        AIClient -.Error.-> APIError["validate_config() fails"]
        LiteLLM -.Error.-> ModelError["Rate limit / Timeout"]
    end
    
    subgraph "Notification"
        Dispatcher["NotificationDispatcher"]
    end

    ConfigYAML --> AppContext
    FreqWords --> AppContext
    AppContext --> AIClient
    AppContext --> Dispatcher
    AppContext --> Doctor
```

Sources: [trendradar/commands/doctor.py:101-105]()

---

## Configuration Loading and Precedence

### Environment Variable Precedence
Environment variables frequently override values defined in `config.yaml`. This can cause confusion if values mismatch between files and runtime env vars.

| **Config Area** | **Environment Variable** | **Config Path** |
|-----------------|--------------------------|-----------------|
| AI API Key | `AI_API_KEY` | `ai.api_key` |
| AI Model | `AI_MODEL` | `ai.model` |
| S3 Endpoint | `S3_ENDPOINT_URL` | `storage.remote.endpoint_url` |
| Feishu Webhook | `FEISHU_WEBHOOK_URL` | `notification.channels.feishu.webhook_url` |

Sources: [trendradar/commands/doctor.py:78-83](), [trendradar/commands/doctor.py:165-174]()

### Multi-Account Validation
TrendRadar validates that paired notification configurations (like Telegram tokens and chat IDs) have matching counts using `validate_paired_configs` [trendradar/commands/doctor.py:13-14](). If mismatched, the system will log a validation warning or failure.

---

## Support Resources and Issue Reporting

### Before You Report
1.  **Check Version:** Verify your version via the `version` file or Docker logs [.github/ISSUE_TEMPLATE/01-bug-report.yml:18-25]().
2.  **Run Doctor:** Execute `trendradar doctor` and check `output/meta/doctor_report.json` [trendradar/commands/doctor.py:47-54]().
3.  **Check Logs:** Use `docker logs trendradar` for containerized deployments [.github/ISSUE_TEMPLATE/01-bug-report.yml:88]().

### Issue Templates
The project provides structured templates for different types of requests:
*   **Bug Report:** For errors, platform failures, or AI issues [.github/ISSUE_TEMPLATE/01-bug-report.yml:3-7]().
*   **AI/Config Help:** For sharing prompts or seeking setup assistance [.github/ISSUE_TEMPLATE/03-ai-and-config.yml:3-7]().
*   **Feature Request:** For new ideas or UX improvements [.github/ISSUE_TEMPLATE/02-feature-request.yml:3-6]().

Sources: [.github/ISSUE_TEMPLATE/01-bug-report.yml:1-122](), [.github/ISSUE_TEMPLATE/03-ai-and-config.yml:1-83](), [.github/ISSUE_TEMPLATE/02-feature-request.yml:1-39]()

---

## Next Steps
*   For configuration-specific issues, see [Common Configuration Issues](#10.1)
*   For deployment environment problems, see [Deployment-Specific Debugging](#10.2)
*   For test suites and validations, see [Test Suite and Quality Checks](#10.3)

---

