<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 7 Error Handling and Logging · fetched 2026-11-12 -->

# Error Handling and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/phpstan.neon](.ci/phpstan.neon)
- [.ci/phpstan.sh](.ci/phpstan.sh)
- [app/Exceptions/GracefulNotFoundHandler.php](app/Exceptions/GracefulNotFoundHandler.php)
- [app/Exceptions/Handler.php](app/Exceptions/Handler.php)
- [app/Jobs/MailError.php](app/Jobs/MailError.php)
- [app/Repositories/Journal/JournalAPIRepository.php](app/Repositories/Journal/JournalAPIRepository.php)

</details>



This document explains how error handling, graceful 404 handling, error notifications, and logging are implemented in Firefly III. The page covers the central exception handler, graceful recovery for missing entities, background error emails, and logging/audit configurations.

## Overview

Firefly III implements a robust error handling and logging system built on Laravel's foundation. The system manages application errors via `FireflyIII\Exceptions\Handler`, handles missing resources gracefully through `FireflyIII\Exceptions\GracefulNotFoundHandler`, dispatches asynchronous email notifications using `FireflyIII\Jobs\MailError`, and writes structured logs and audit trails.

```mermaid
flowchart TD
    subgraph "Error Handling Flow"
        [HTTP_Request_or_API] --> |"Throws Exception"| Handler["FireflyIII\Exceptions\Handler"]
        Handler --> |"JSON Expected"| JsonResp["JsonResponse"]
        Handler --> |"Web 404 Exception"| Graceful["FireflyIII\Exceptions\GracefulNotFoundHandler"]
        Handler --> |"Critical Error"| MailErrorJob["FireflyIII\Jobs\MailError"]
    end

    subgraph "Logging System"
        LogFacade["Log Facade"] --> StdChannel["Daily / Stdout Channels"]
        LogFacade --> AuditChannel["Audit Logging Channel"]
    end
```

Sources: [app/Exceptions/Handler.php:64-65](), [app/Exceptions/GracefulNotFoundHandler.php:44-45](), [app/Jobs/MailError.php:46-47]()

## Exception Handler Process

Firefly III's error handling is centralized in the `FireflyIII\Exceptions\Handler` class, which extends Laravel's `ExceptionHandler` [app/Exceptions/Handler.php:64](). The `render()` method inspects incoming requests and determines whether to output JSON responses or render fallback views.

```mermaid
sequenceDiagram
    participant Client as "HTTP Client / Browser"
    participant Router as "Laravel Router"
    participant Handler as "FireflyIII\Exceptions\Handler"
    participant Graceful as "FireflyIII\Exceptions\GracefulNotFoundHandler"
    participant Log as "Log Facade"

    Client->>Router: "Send Request"
    Router->>Handler: "Exception Thrown"
    Handler->>Log: "Log::debug('Now in Handler::render()')"
    
    alt "$request->expectsJson()"
        Handler->>Client: "Return JSON (e.g., 400, 401, 404, 422, 500)"
    else "Web Request"
        alt "NotFoundHttpException / ModelNotFoundException"
            Handler->>Graceful: "Delegate or Redirect Gracefully"
            Graceful->>Client: "Redirect with Flash Message"
        else "Standard Exception"
            Handler->>Client: "Render Error View / Response"
        end
    end
```

Sources: [app/Exceptions/Handler.php:103-181](), [app/Exceptions/GracefulNotFoundHandler.php:56-65]()

### Exception Types and Reporting

The handler maintains a `$dontReport` property containing exception types that should not trigger error reporting channels (such as logging or mailing for common user-facing errors) [app/Exceptions/Handler.php:71-83]():

- `AuthenticationException` [app/Exceptions/Handler.php:72]()
- `LaravelValidationException` [app/Exceptions/Handler.php:73]()
- `NotFoundHttpException` [app/Exceptions/Handler.php:74]()
- `ModelNotFoundException` [app/Exceptions/Handler.php:75]()
- `GoneHttpException` [app/Exceptions/Handler.php:76]()
- `OAuthServerException` and `LaravelOAuthException` [app/Exceptions/Handler.php:77-78]()
- `TokenMismatchException` [app/Exceptions/Handler.php:79]()
- `HttpException` [app/Exceptions/Handler.php:80]()
- `SuspiciousOperationException` [app/Exceptions/Handler.php:81]()
- `BadHttpHeaderException` [app/Exceptions/Handler.php:82]()

Sources: [app/Exceptions/Handler.php:71-83]()

## Graceful 404 Handling

When a user requests a resource that no longer exists (such as a deleted account, transaction group, or attachment), standard Laravel applications throw a `NotFoundHttpException` resulting in a raw 404 page. Firefly III intercepts specific route names using `FireflyIII\Exceptions\GracefulNotFoundHandler` to redirect the user back to the appropriate index view with an informative session flash message [app/Exceptions/GracefulNotFoundHandler.php:44-149]().

```mermaid
flowchart TD
    NotFound["NotFoundHttpException"] --> GracefulHandler["FireflyIII\Exceptions\GracefulNotFoundHandler::render"]
    GracefulHandler --> CheckRoute{"Route Name Check"}
    
    CheckRoute --> |"accounts.show / edit"| HandleAccount["GracefulNotFoundHandler::handleAccount"]
    CheckRoute --> |"transactions.show / edit"| HandleGroup["GracefulNotFoundHandler::handleGroup"]
    CheckRoute --> |"attachments.*"| HandleAttach["GracefulNotFoundHandler::handleAttachment"]
    CheckRoute --> |"bills / budgets / tags"| RedirectIndex["Reflash Session & Redirect to Index"]
    CheckRoute --> |"Unknown Route"| ParentRender["parent::render($request, $e)"]

    HandleAccount --> |"Account Found (WithTrashed)"| FlashAndRedirect["Flash Info & Redirect to accounts.index"]
    HandleAccount --> |"Not Found"| ParentRender
```

Sources: [app/Exceptions/GracefulNotFoundHandler.php:56-149](), [app/Exceptions/GracefulNotFoundHandler.php:154-183]()

## Error Email Notifications

Critical application exceptions can trigger an automated email to the site owner via the `FireflyIII\Jobs\MailError` background job [app/Jobs/MailError.php:46-107](). 

### Rate Limiting and Delivery Flow

To prevent email flooding when an unhandled exception repeats continuously, `MailError` implements a rate-limiting mechanism in `reachedLimit()` that tracks error counts across `5m`, `1h`, and `24h` intervals using a JSON storage file (`storage/framework/cache/error-count.json`) [app/Jobs/MailError.php:109-178]().

```mermaid
sequenceDiagram
    participant Handler as "Exception Handler"
    participant Job as "FireflyIII\Jobs\MailError"
    participant Cache as "storage/framework/cache/error-count.json"
    participant Mailer as "Laravel Mail Facade"

    Handler->>Job: "Dispatch MailError Job"
    Job->>Cache: "Read & Update Error Count Limits"
    
    alt "reachedLimit() == true"
        Job->>Job: "Log info: limit reached, skip email"
    else "Limit Not Reached"
        Job->>Mailer: "Mail::send(['emails.error.error-html', ...])"
        Mailer->>Mailer: "Send to site_owner config"
    end
```

Sources: [app/Jobs/MailError.php:69-107](), [app/Jobs/MailError.php:109-178]()

## Logging System and Audit Logging

Firefly III leverages Laravel's configurable logging architecture (`config/logging.php`) to handle standard application logs, debugging output, and audit trails.

- **Standard Logging**: Channels such as `daily` write rotating log files into `storage/logs/`.
- **Audit Logging**: Sensitive financial actions and security events utilize dedicated channels (e.g., `audit_daily`) configured via `AUDIT_LOG_CHANNEL` and `AUDIT_LOG_LEVEL` environment variables.

Sources: [app/Exceptions/Handler.php:107](), [app/Exceptions/Handler.php:143]()

## Debug Mode and Error Masking

Application behavior during errors depends on `APP_DEBUG`:

- **Debug Enabled (`true`)**: JSON responses include full exception details (`message`, `exception`, `line`, `file`, and `trace`) [app/Exceptions/Handler.php:168-178]().
- **Debug Disabled (`false`)**: Detailed stack traces and file paths are stripped from production API and web responses to prevent information disclosure.

Sources: [app/Exceptions/Handler.php:168-181]()

---

