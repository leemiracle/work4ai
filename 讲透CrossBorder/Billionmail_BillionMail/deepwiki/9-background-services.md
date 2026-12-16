<!-- source: DeepWiki mcp.deepwiki.com · repo Billionmail/BillionMail · page 9 Background Services · fetched 2026-11-17 -->

# Background Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/controller/batch_mail/batch_mail_v1_send_test_email.go](core/internal/controller/batch_mail/batch_mail_v1_send_test_email.go)
- [core/internal/service/batch_mail/api_mail_send.go](core/internal/service/batch_mail/api_mail_send.go)
- [core/internal/service/batch_mail/spintax.go](core/internal/service/batch_mail/spintax.go)
- [core/internal/service/batch_mail/task_executor.go](core/internal/service/batch_mail/task_executor.go)
- [core/internal/service/batch_mail/template_render.go](core/internal/service/batch_mail/template_render.go)
- [core/internal/service/database_initialization/database_initialization.go](core/internal/service/database_initialization/database_initialization.go)
- [core/internal/service/database_initialization/maillog_stat.go](core/internal/service/database_initialization/maillog_stat.go)
- [core/internal/service/database_initialization/options.go](core/internal/service/database_initialization/options.go)
- [core/internal/service/mail_service/bcc.go](core/internal/service/mail_service/bcc.go)
- [core/internal/service/mail_service/fix.go](core/internal/service/mail_service/fix.go)
- [core/internal/service/mail_service/sending.go](core/internal/service/mail_service/sending.go)
- [core/internal/service/maillog_stat/aggregate.go](core/internal/service/maillog_stat/aggregate.go)
- [core/internal/service/maillog_stat/maillog_stat.go](core/internal/service/maillog_stat/maillog_stat.go)
- [core/internal/service/public/options_mgr.go](core/internal/service/public/options_mgr.go)
- [core/internal/service/redis_initialization/redis_initialization.go](core/internal/service/redis_initialization/redis_initialization.go)
- [core/internal/service/rspamd/worker_controller.go](core/internal/service/rspamd/worker_controller.go)
- [core/internal/service/settings/billionmail_hostname.go](core/internal/service/settings/billionmail_hostname.go)
- [core/internal/service/timers/timers.go](core/internal/service/timers/timers.go)

</details>



Background services are automated tasks that run continuously or on scheduled intervals to maintain system health, process email campaigns, analyze mail server logs, and perform maintenance operations. These services are initialized at application startup and operate independently of user requests.

For information about the email campaign sending pipeline, see [Email Sending Pipeline](#4.5). For details on DNS and SSL certificate management, see [SSL/TLS Certificates](#5.3).

## Timer Orchestration System

The background service system is centralized in the `timers` package, which coordinates all scheduled tasks using GoFrame's `gtimer` component. The orchestrator starts all background services during application initialization.

```mermaid
graph TB
    Main["cmd.Main()"]
    Start["timers.Start()"]
    
    subgraph "One-Time Startup Tasks"
        NormMailbox["mail_boxes.NormalizeMailboxes()"]
        RepairDKIM["domains.RepairDKIMSigningConfig()"]
        FreshRecords["domains.FreshRecords()"]
        FixPostfix["mail_service.FixPostfixMainConfig()"]
        FixRspamd["mail_service.FixRspamdDKIMSigningConfig()"]
        FixDovecot["mail_service.FixDovecotSSLConfig()"]
        InitQuota["mail_boxes.InitQuotaPluginAndUpdateUsedSpace()"]
        EnsurePostfixConf["relay.EnsurePostfixConfExists()"]
        ReapplyIptables["multi_ip_domain.ReapplyAllIptablesRules()"]
        CheckRelaySync["relay.CheckRelayFirstSync()"]
    end
    
    subgraph "Periodic Tasks"
        DNSCheck["domains.FreshRecords()<br/>Every 5 min"]
        MaillogAnalysis["maillog_stat.NewMallogEventHandler()<br/>Real-time"]
        MaillogAgg["maillog_stat.AggregateMaillogsTask()<br/>Every 1 min"]
        UpdateBaseURL["domains.UpdateBaseURL()<br/>Every 5 min"]
        Collect["collect.Collect()<br/>Every 2 hours"]
        EmailTasks["batch_mail.ProcessEmailTasks()<br/>Every 5 sec"]
        CleanupExec["batch_mail.CleanupIdleExecutors()<br/>Every 10 min"]
        RelayStatus["relay.UpdateRelayStatus()<br/>Every 5 min"]
        SSLRenewal["domains.AutoRenewSSL()<br/>Every 24 hours"]
        APIMailQueue["batch_mail.ProcessApiMailQueueWithLock()<br/>Every 1 min"]
        Warmup["warmup.SenderIpWarmup()<br/>Every hour"]
        QuotaCheck["mail_boxes.CheckMailboxesQuotaAlerts()<br/>Every 60 min"]
        DomainBlacklist["domains.CheckDomainsBlacklist()<br/>Every 24 hours"]
        LogCleanup["log_maintenance.CompressAndCleanupLogs()<br/>Every 24 hours"]
    end
    
    Main --> Start
    Start --> NormMailbox
    Start --> RepairDKIM
    Start --> FreshRecords
    Start --> FixPostfix
    Start --> FixRspamd
    Start --> FixDovecot
    Start --> InitQuota
    Start --> EnsurePostfixConf
    Start --> ReapplyIptables
    Start --> CheckRelaySync
    
    Start --> DNSCheck
    Start --> MaillogAnalysis
    Start --> MaillogAgg
    Start --> UpdateBaseURL
    Start --> Collect
    Start --> EmailTasks
    Start --> CleanupExec
    Start --> RelayStatus
    Start --> SSLRenewal
    Start --> APIMailQueue
    Start --> Warmup
    Start --> QuotaCheck
    Start --> DomainBlacklist
    Start --> LogCleanup
```

**Sources:** [core/internal/service/timers/timers.go:24-198]()

### Timer Registration

The system uses two types of timers from GoFrame's `gtimer` package:

| Timer Type | Function | Purpose |
|------------|----------|---------|
| `gtimer.AddOnce()` | Execute once after delay | One-time initialization tasks |
| `gtimer.Add()` | Execute repeatedly | Periodic maintenance and monitoring |

The `timers.Start()` function registers all background services with specific intervals. Each service is wrapped in a goroutine to prevent blocking.

**Sources:** [core/internal/service/timers/timers.go:24-198]()

## Email Campaign Processing

The email task processing system runs every 5 seconds to check for pending campaigns and execute them through dedicated task executors.

### Task Processing Flow

```mermaid
sequenceDiagram
    participant Timer as "gtimer<br/>(Every 5s)"
    participant Process as "ProcessEmailTasks()"
    participant DB as "PostgreSQL<br/>email_tasks"
    participant Executor as "TaskExecutor"
    participant Pool as "ants.Pool<br/>(Worker Pool)"
    participant Sender as "mail_service.EmailSender"
    
    Timer->>Process: Trigger
    Process->>DB: "SELECT * FROM email_tasks<br/>WHERE task_process IN (0,1)<br/>AND pause = 0<br/>AND start_time <= NOW()"
    DB-->>Process: Pending tasks
    
    loop For each task
        Process->>Process: GetOrCreateTaskExecutor(taskId)
        Process->>Executor: Start goroutine
        
        Executor->>DB: Load task configuration
        Executor->>DB: Load template
        Executor->>Executor: Create worker pool (size=threads)
        
        loop Batch processing (50 recipients)
            Executor->>DB: "SELECT * FROM recipient_info<br/>WHERE task_id = ? AND is_sent = 0<br/>LIMIT 50"
            DB-->>Executor: Recipients batch
            
            Executor->>DB: "UPDATE recipient_info<br/>SET is_sent = 2<br/>(mark as fetched)"
            
            loop For each recipient
                Executor->>Pool: Submit send job
                Pool->>Sender: Send email
                Sender-->>Pool: Result
                Pool-->>Executor: Update status
            end
            
            Executor->>DB: "UPDATE recipient_info<br/>SET is_sent = 1, sent_time = NOW()<br/>(mark as sent)"
        end
    end
```

**Sources:** [core/internal/service/timers/timers.go:96-105](), [core/internal/service/batch_mail/task_executor.go:93-135](), [core/internal/service/batch_mail/task_executor.go:211-376]()

### Task Executor Architecture

Each email task gets a dedicated `TaskExecutor` instance that manages:

- **Worker Pool**: Uses `ants.Pool` for concurrent email sending with configurable thread count
- **Rate Control**: `SimpleRateController` limits send rate based on task configuration
- **Batch Processing**: Processes recipients in batches of 50 to optimize database queries
- **Status Tracking**: Atomic counters for sent/failed counts
- **Pause/Resume**: Channel-based control for pausing and resuming campaigns

```mermaid
graph TB
    subgraph "TaskExecutor Components"
        TE["TaskExecutor"]
        Config["taskConfig<br/>(cached)"]
        RateCtrl["rateController<br/>(SimpleRateController)"]
        Pool["pool<br/>(ants.Pool)"]
        WG["wg<br/>(sync.WaitGroup)"]
        Metrics["sentCount, failedCount<br/>(atomic.Int64)"]
        PauseCtrl["pauseChan, resumeChan"]
    end
    
    subgraph "Batch Processing"
        GetBatch["getNextRecipientBatch()<br/>Batch size: 50"]
        ProcessBatch["processRecipientBatch()"]
        SendEmail["sendEmail()"]
        ProcessResults["processSendResults()"]
    end
    
    subgraph "Email Personalization"
        Template["Template Engine"]
        Spintax["Spintax Parser"]
        ContactData["Contact Data"]
        Tracking["Mail Tracker<br/>(opens, clicks)"]
    end
    
    TE --> Config
    TE --> RateCtrl
    TE --> Pool
    TE --> WG
    TE --> Metrics
    TE --> PauseCtrl
    
    TE --> GetBatch
    GetBatch --> ProcessBatch
    ProcessBatch --> Pool
    Pool --> SendEmail
    SendEmail --> Template
    SendEmail --> Spintax
    SendEmail --> ContactData
    SendEmail --> Tracking
    ProcessBatch --> ProcessResults
```

**Sources:** [core/internal/service/batch_mail/task_executor.go:137-169](), [core/internal/service/batch_mail/task_executor.go:551-666](), [core/internal/service/batch_mail/task_executor.go:702-892]()

### Idle Executor Cleanup

To prevent memory leaks, idle executors that have been inactive for more than 30 minutes are cleaned up every 10 minutes:

```go
gtimer.Add(10*time.Minute, func() {
    batch_mail.CleanupIdleExecutors()
})
```

The cleanup process iterates through all registered executors, checks their last activity time, and removes those that are no longer running and have exceeded the idle threshold.

**Sources:** [core/internal/service/timers/timers.go:101-105](), [core/internal/service/batch_mail/task_executor.go:79-91]()

## Mail Log Analysis System

The mail log analysis system monitors Postfix's `mail.log` file in real-time and persists structured data to PostgreSQL for analytics and tracking.

### Real-Time Log Monitoring

```mermaid
graph TB
    LogFile["/logs/mail.log"]
    Watcher["gfsnotify.Add()<br/>File Watcher"]
    Handler["MallogEventHandler"]
    Parser["MaillogStat"]
    
    subgraph "Database Tables"
        SendMails["mailstat_send_mails<br/>(status, recipient, provider)"]
        ReceiveMails["mailstat_receive_mails<br/>(status, recipient)"]
        MessageIDs["mailstat_message_ids<br/>(postfix_message_id → message_id)"]
        Senders["mailstat_senders<br/>(sender, size)"]
        Removed["mailstat_removed<br/>(postfix_message_id)"]
        Deferred["mailstat_deferred_mails<br/>(delay, dsn, description)"]
    end
    
    LogFile -->|File change| Watcher
    Watcher --> Handler
    Handler --> Parser
    
    Parser -->|"status=sent/bounced/deferred"| SendMails
    Parser -->|"postfix/lmtp"| ReceiveMails
    Parser -->|"message-id=<...>"| MessageIDs
    Parser -->|"from=<...>, size="| Senders
    Parser -->|"removed"| Removed
    Parser -->|"status=deferred"| Deferred
```

**Sources:** [core/internal/service/timers/timers.go:60-64](), [core/internal/service/maillog_stat/maillog_stat.go:20-640]()

### Log Analysis Implementation

The `MaillogStat` analyzer uses regular expressions to parse different types of Postfix log entries:

| Log Type | Pattern | Extracted Data |
|----------|---------|----------------|
| Send Mail | `to=<...> status=... dsn=...` | recipient, status, delay, dsn, relay, description |
| Receive Mail | `postfix/lmtp[...] to=<...>` | recipient, status, relay |
| Message ID | `message-id=<...>` | postfix_message_id → message_id mapping |
| Sender | `from=<...>, size=...` | sender, email size |
| Removed | `postfix/qmgr[...]: removed` | postfix_message_id |

The analyzer reads the log file in reverse order (newest entries first) to process recent events efficiently. It tracks timestamps using `last_maillog_time_millis` in the `bm_options` table to avoid reprocessing the same entries.

**Sources:** [core/internal/service/maillog_stat/maillog_stat.go:336-452](), [core/internal/service/maillog_stat/maillog_stat.go:507-640]()

### Log Aggregation

Every minute, the aggregation task joins `mailstat_senders` and `mailstat_receive_mails` tables to identify local mail delivery (mail sent from one domain on the server to another domain on the server):

```mermaid
sequenceDiagram
    participant Timer as "gtimer<br/>(Every 1 min)"
    participant Agg as "AggregateMaillogsTask()"
    participant Senders as "mailstat_senders"
    participant Receives as "mailstat_receive_mails"
    participant SendMails as "mailstat_send_mails"
    participant Options as "bm_options<br/>(last_aggregate_time)"
    
    Timer->>Agg: Trigger
    Agg->>Options: GetLastAggregateTimeMillis()
    Options-->>Agg: startTimeMillis
    
    Agg->>Senders: "SELECT * FROM mailstat_senders s<br/>INNER JOIN mailstat_receive_mails rm<br/>ON s.postfix_message_id = rm.postfix_message_id<br/>WHERE s.sender LIKE '%@domain'<br/>AND rm.recipient LIKE '%@domain'"
    Senders-->>Agg: Local delivery records
    
    Agg->>SendMails: "INSERT IGNORE INTO mailstat_send_mails<br/>(...local delivery records)<br/>SET mail_provider = 'local'"
    
    Agg->>Options: SetLastAggregateTimeMillis(latestTimeMillis)
```

This aggregation ensures that internal mail delivery statistics are properly tracked alongside external deliveries.

**Sources:** [core/internal/service/timers/timers.go:66-69](), [core/internal/service/maillog_stat/aggregate.go:44-142]()

## Maintenance Tasks

Background maintenance tasks ensure system configuration integrity and perform housekeeping operations.

### Configuration Repair Tasks

Three configuration repair tasks run on startup to fix common configuration issues:

#### Postfix Main Configuration Fix

The `FixPostfixMainConfig()` task ensures:

1. **Header Checks**: Creates `/etc/postfix/conf/header_checks` to remove sensitive headers
2. **Compatibility Level**: Sets `compatibility_level = 3.7`
3. **Mail Name**: Sets `mail_name = PostBillionMail`
4. **Hostname**: Adds `myhostname` if missing, using the first domain or "localhost"

```mermaid
graph LR
    Fix["FixPostfixMainConfig()"]
    HeaderCheck["/etc/postfix/conf/header_checks"]
    MainCf["/etc/postfix/main.cf"]
    Postfix["Postfix Container"]
    
    Fix -->|"Create if missing"| HeaderCheck
    Fix -->|"Update configuration"| MainCf
    Fix -->|"postfix reload"| Postfix
    
    HeaderCheck -->|"REPLACE Received: header<br/>IGNORE X-Enigmail, X-Originating-IP"| MainCf
```

**Sources:** [core/internal/service/timers/timers.go:89-94](), [core/internal/service/mail_service/fix.go:14-166]()

#### Rspamd DKIM Signing Configuration Fix

The `FixRspamdDKIMSigningConfig()` task updates the DKIM signing configuration to include all necessary headers and disables ESLD (eSLD) mode:

```
sign_headers = "from:sender:reply-to:subject:date:message-id:to:cc:mime-version:content-type:content-transfer-encoding:content-language:resent-to:resent-cc:resent-from:resent-sender:resent-message-id:in-reply-to:references:list-id:list-help:list-owner:list-unsubscribe:list-subscribe:list-post:list-unsubscribe-post:disposition-notification-to:disposition-notification-options:original-recipient:openpgp:autocrypt";
use_esld = false;
```

**Sources:** [core/internal/service/timers/timers.go:89-94](), [core/internal/service/mail_service/fix.go:168-238]()

#### Dovecot SSL Configuration Fix

The `FixDovecotSSLConfig()` task reorganizes the Dovecot SSL configuration file by moving domain-specific SSL configurations to the end of the file, maintaining them between `#DOMAIN_SSL_BEGIN_` and `#DOMAIN_SSL_END_` markers.

**Sources:** [core/internal/service/timers/timers.go:89-94](), [core/internal/service/mail_service/fix.go:240-315]()

### Quota Management

Two quota-related tasks manage mailbox storage:

#### Mailbox Used Space Update

Runs every 60 minutes to recalculate and update the `used_space` column in the `mailbox` table by scanning the `/vmail-data` directory:

```
gtimer.Add(60*time.Minute, func() {
    mail_boxes.UpdateMailboxesUsedSpace()
})
```

**Sources:** [core/internal/service/timers/timers.go:156-163]()

#### Quota Alert Check

Runs every 60 minutes to check if any mailboxes have exceeded their quota and triggers alerts:

```
gtimer.Add(60*time.Minute, func() {
    mail_boxes.CheckMailboxesQuotaAlerts(ctx)
})
```

**Sources:** [core/internal/service/timers/timers.go:165-172]()

### Log Maintenance

The log compression and cleanup task runs every 24 hours to:

1. Compress old log files using gzip
2. Remove compressed logs older than the retention period
3. Free up disk space

```
gtimer.Add(24*time.Hour, func() {
    log_maintenance.CompressAndCleanupLogs(ctx)
})
```

**Sources:** [core/internal/service/timers/timers.go:192-194]()

### Domain Blacklist Checking

Runs every 24 hours to check if any configured domains appear on email blacklists:

```
gtimer.Add(24*time.Hour, func() {
    domains.CheckDomainsBlacklist(ctx)
})
```

**Sources:** [core/internal/service/timers/timers.go:187-190]()

## SSL Auto-Renewal

The SSL auto-renewal service runs every 24 hours to automatically renew Let's Encrypt certificates before they expire.

```mermaid
sequenceDiagram
    participant Timer as "gtimer<br/>(Every 24h)"
    participant AutoRenew as "domains.AutoRenewSSL()"
    participant DB as "PostgreSQL<br/>letsencrypts"
    participant ACME as "ACME Client"
    participant LE as "Let's Encrypt"
    participant Postfix as "Postfix Container"
    participant Dovecot as "Dovecot Container"
    
    Timer->>AutoRenew: Trigger
    AutoRenew->>DB: "SELECT * FROM letsencrypts<br/>WHERE expiry_date < NOW() + 30 days"
    DB-->>AutoRenew: Certificates expiring soon
    
    loop For each certificate
        AutoRenew->>ACME: Request renewal (HTTP-01 challenge)
        ACME->>LE: Validate domain
        LE-->>ACME: Issue new certificate
        ACME-->>AutoRenew: Certificate + Private Key
        
        AutoRenew->>DB: "UPDATE letsencrypts<br/>SET cert_content = ?, expiry_date = ?"
        
        AutoRenew->>Postfix: Update SNI configuration
        AutoRenew->>Postfix: "postfix reload"
        
        AutoRenew->>Dovecot: Update SSL configuration
        AutoRenew->>Dovecot: "doveadm reload"
    end
```

The renewal process:

1. Queries certificates expiring within 30 days
2. Uses HTTP-01 challenge for domain validation
3. Updates certificate in database and filesystem
4. Updates Postfix and Dovecot SNI configurations
5. Reloads mail server services

**Sources:** [core/internal/service/timers/timers.go:116-118]()

## API Mail Queue Processing

The API mail queue processor runs every minute to send emails submitted through the API endpoint. It uses a distributed lock to prevent multiple instances from processing the same queue.

### Queue Processing with Distributed Lock

```mermaid
graph TB
    Timer["gtimer<br/>(Every 1 min)"]
    Lock["g.Redis().SetEX()<br/>LockKey: 'api_mail_queue_lock'<br/>TTL: 120s"]
    Renew["Lease Renewal Goroutine<br/>(Every 60s)"]
    Process["ProcessApiMailQueue()"]
    
    subgraph "Batch Processing"
        Query["SELECT * FROM api_mail_logs<br/>WHERE status = 0<br/>LIMIT 1000"]
        GroupBySender["Group by addresser"]
        ParallelSend["Parallel sending<br/>(5 senders per addresser)"]
    end
    
    Timer --> Lock
    Lock -->|Success| Renew
    Lock -->|Success| Process
    Renew -.->|Extend lock| Lock
    Process --> Query
    Query --> GroupBySender
    GroupBySender --> ParallelSend
```

The distributed lock prevents race conditions when multiple BillionMail instances are running (e.g., in a clustered environment). The lock has a 120-second timeout and is automatically renewed every 60 seconds while processing is active.

**Sources:** [core/internal/service/timers/timers.go:120-123](), [core/internal/service/batch_mail/api_mail_send.go:152-194]()

### Parallel Processing Strategy

For optimal throughput, the queue processor groups emails by sender (addresser) and creates 5 parallel EmailSender instances per addresser:

```mermaid
graph LR
    Queue["api_mail_logs<br/>(status = 0)"]
    
    subgraph "Addresser 1"
        S1_1["EmailSender 1"]
        S1_2["EmailSender 2"]
        S1_3["EmailSender 3"]
        S1_4["EmailSender 4"]
        S1_5["EmailSender 5"]
    end
    
    subgraph "Addresser 2"
        S2_1["EmailSender 1"]
        S2_2["EmailSender 2"]
        S2_3["EmailSender 3"]
        S2_4["EmailSender 4"]
        S2_5["EmailSender 5"]
    end
    
    Queue -->|"Batch 1<br/>(1/5 of logs)"| S1_1
    Queue -->|"Batch 2<br/>(2/5 of logs)"| S1_2
    Queue -->|"Batch 3<br/>(3/5 of logs)"| S1_3
    Queue -->|"Batch 4<br/>(4/5 of logs)"| S1_4
    Queue -->|"Batch 5<br/>(5/5 of logs)"| S1_5
    
    Queue -->|"Batch 1"| S2_1
    Queue -->|"Batch 2"| S2_2
    Queue -->|"Batch 3"| S2_3
    Queue -->|"Batch 4"| S2_4
    Queue -->|"Batch 5"| S2_5
```

Each EmailSender maintains a persistent SMTP connection, reducing overhead. The system processes batches of 1000 emails per iteration.

**Sources:** [core/internal/service/batch_mail/api_mail_send.go:196-328](), [core/internal/service/batch_mail/api_mail_send.go:331-356]()

## DNS and Network Services

### DNS Records Refresh

Runs every 5 minutes to check and validate DNS records for all active domains:

```
gtimer.Add(5*time.Minute, func() {
    domains.FreshRecords(ctx)
})
```

The service validates A/AAAA, MX, SPF, DKIM, and DMARC records against expected values.

**Sources:** [core/internal/service/timers/timers.go:43-58]()

### Base URL Update

Updates the console panel base URL every 5 minutes:

```
gtimer.Add(5*time.Minute, func() {
    domains.UpdateBaseURL(ctx)
})
```

This ensures tracking URLs and unsubscribe links use the correct domain.

**Sources:** [core/internal/service/timers/timers.go:71-77]()

### SMTP Relay Status Check

Tests SMTP relay connection status every 5 minutes:

```
gtimer.Add(5*time.Minute, func() {
    relay.UpdateRelayStatus(ctx)
})
```

This maintains connection status indicators in the admin interface.

**Sources:** [core/internal/service/timers/timers.go:107-114]()

### Multi-IP Network Management

On startup, reapplies all iptables SNAT rules for multi-IP domain configurations:

```
gtimer.AddOnce(3*time.Second, func() {
    multi_ip_domain.ReapplyAllIptablesRules(ctx)
})
```

This ensures dedicated outbound IPs are correctly routed after system restart.

**Sources:** [core/internal/service/timers/timers.go:151-154]()

## Warmup and Rate Limiting

### Sender IP Warmup

Runs every hour to implement gradual IP warming:

```
gtimer.Add(time.Hour, func() {
    warmup.SenderIpWarmup().PeriodicTask(ctx)
    warmup.SenderIpMailProvider().PeriodicTaskForProviders(ctx)
})
```

The warmup system gradually increases sending volume from new IPs to build sender reputation with ISPs.

**Sources:** [core/internal/service/timers/timers.go:125-129]()

## Statistics Collection

### Mail Statistics Collection

Collects aggregated mail sent and relay statistics every 2 hours:

```
gtimer.Add(2*time.Hour, func() {
    collect.Collect(ctx)
})
```

**Sources:** [core/internal/service/timers/timers.go:81-87]()

### Task Mailstat Join Update

Updates marketing task statistics by joining with mail log data every minute:

```
gtimer.Add(1*time.Minute, func() {
    batch_mail.UpdateTaskJoinMailstat(ctx)
})
```

This synchronizes campaign statistics with actual delivery events from Postfix logs.

**Sources:** [core/internal/service/timers/timers.go:141-144]()

## Startup Initialization Tasks

Several one-time initialization tasks run during system startup:

| Task | Timing | Purpose |
|------|--------|---------|
| `NormalizeMailboxes()` | 500ms after startup | Converts all mailbox usernames to lowercase |
| `RepairDKIMSigningConfig()` | 500ms after startup | Fixes DKIM signing configuration |
| `FreshRecords()` | 500ms after startup | Initial DNS records validation |
| `FixPostfixMainConfig()` | 5s after startup | Repairs Postfix configuration |
| `FixRspamdDKIMSigningConfig()` | 5s after startup | Repairs Rspamd DKIM config |
| `FixDovecotSSLConfig()` | 5s after startup | Repairs Dovecot SSL config |
| `InitQuotaPluginAndUpdateUsedSpace()` | 1s after startup | Initializes Dovecot quota plugin |
| `EnsurePostfixConfExists()` | 1min after startup | Creates required Postfix configuration files |
| `CheckRelayFirstSync()` | 3s after startup | Synchronizes SMTP relay configurations |
| `ReapplyAllIptablesRules()` | 3s after startup | Restores iptables SNAT rules |
| `UpdateMailboxesUsedSpace()` | 20s after startup | Initial mailbox space calculation |
| `CheckMailboxesQuotaAlerts()` | 1min after startup | Initial quota alert check |

**Sources:** [core/internal/service/timers/timers.go:28-186]()

## Error Handling and Resilience

Background services implement several resilience patterns:

1. **Error Logging**: All errors are logged but don't crash the service
2. **Context Cancellation**: Services respect context cancellation for graceful shutdown
3. **Automatic Retry**: Timer-based services automatically retry on next iteration
4. **Resource Cleanup**: All services properly close database connections and file handles
5. **Idle Cleanup**: Unused executors are automatically removed to prevent resource leaks

Each timer function wraps errors to prevent one failing service from affecting others:

```go
err = mail_boxes.NormalizeMailboxes()
if err != nil {
    g.Log().Warning(ctx, "NormalizeMailboxes failed: ", err)
    err = nil // Ignore the error to allow the service to continue
}
```

**Sources:** [core/internal/service/timers/timers.go:33-39]()

---

