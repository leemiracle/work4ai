# Page: Introduction to Firefly III

# Introduction to Firefly III

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.testing](.env.testing)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/fr.yml](.github/ISSUE_TEMPLATE/fr.yml)
- [.github/contributing.md](.github/contributing.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/security.md](.github/security.md)
- [.github/support.md](.github/support.md)
- [.gitignore](.gitignore)
- [agents.md](agents.md)
- [app/Http/Controllers/Auth/TwoFactorController.php](app/Http/Controllers/Auth/TwoFactorController.php)
- [app/Http/Controllers/Json/IntroController.php](app/Http/Controllers/Json/IntroController.php)
- [app/Http/Controllers/Profile/MfaController.php](app/Http/Controllers/Profile/MfaController.php)
- [app/Http/Controllers/System/InstallController.php](app/Http/Controllers/System/InstallController.php)
- [app/Http/Middleware/Installer.php](app/Http/Middleware/Installer.php)
- [app/Providers/FireflyServiceProvider.php](app/Providers/FireflyServiceProvider.php)
- [app/Support/System/IsOldVersion.php](app/Support/System/IsOldVersion.php)
- [bootstrap/app.php](bootstrap/app.php)
- [composer.json](composer.json)
- [config/app.php](config/app.php)
- [config/auth.php](config/auth.php)
- [config/breadcrumbs.php](config/breadcrumbs.php)
- [config/broadcasting.php](config/broadcasting.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/google2fa.php](config/google2fa.php)
- [config/intro.php](config/intro.php)
- [config/logging.php](config/logging.php)
- [config/mail.php](config/mail.php)
- [config/queue.php](config/queue.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/view.php](config/view.php)
- [phpunit.xml](phpunit.xml)
- [readme.md](readme.md)

</details>



Firefly III is an open-source, self-hosted personal finance manager designed to help users track their finances, create budgets, and gain insights into their spending habits [readme.md:8](). This document provides a technical overview of Firefly III's architecture, core features, and fundamental concepts.

---

## 1.1 Application Bootstrap and Service Providers

For details on bootstrap configuration, middleware groups, and service bindings, see [Application Bootstrap and Service Providers](#1.1).

---

## 1.2 Routing and Localization

For details on routing tiers, route model binding, and localization configurations, see [Routing and Localization](#1.2).

---

## What is Firefly III?

Firefly III implements a double-entry bookkeeping system to track financial transactions accurately across multiple account types [readme.md:27](). It gives users **insight** into and **control** over their financial records without requiring cloud uploads or third-party aggregators [readme.md:29]().

```mermaid
graph TD
    subgraph "Presentation Layer"
        Web["Web Controller (FireflyIII\Http\Controllers)"]
        API["API Controller (FireflyIII\Api\V1\Controllers)"]
    end
    
    subgraph "Service & Domain Layer"
        ServiceProvider["FireflyServiceProvider"]
        Repositories["Repository Layer (FireflyIII\Repositories)"]
    end
    
    subgraph "Persistence Layer"
        Models["Eloquent Models (FireflyIII\Models)"]
        DB[("Database Connection (config/database.php)")]
    end
    
    Web --> Repositories
    API --> Repositories
    ServiceProvider --> Repositories
    Repositories --> Models
    Models --> DB
```
Sources: [app/Providers/FireflyServiceProvider.php:89-160](), [config/database.php:75-124]()

---

## Core Technical Features

- **Double-Entry Bookkeeping**: Every transaction ties together a source and destination account.
- **REST JSON API**: Comprehensive v1 API backed by Laravel Passport [composer.json:91]().
- **Rule Engine**: Automated transaction filtering and modification using `SearchRuleEngine` [app/Providers/FireflyServiceProvider.php:73-76]().
- **Multi-Currency Support**: Primary currency conversions and exchange rate synchronization [app/Providers/FireflyServiceProvider.php:111]().
- **Security & Multi-Factor Authentication**: Integrated Google2FA (`jc5/google2fa-laravel`) and session encryption [composer.json:87](), [bootstrap/app.php:97]().

Sources: [composer.json:67-111](), [app/Providers/FireflyServiceProvider.php:26-83]()

---

## Architecture and Tech Stack

Firefly III is built on Laravel 13, leveraging modern PHP features, arbitrary-precision math via `bcmath`, and a hybrid frontend stack [composer.json:67-90]().

| Component | Technology / Package | Code Reference |
| :--- | :--- | :--- |
| **Framework** | Laravel 13 | [composer.json:90]() |
| **Math Engine** | `bcmath` (default scale: 12) | [composer.json:69](), [bootstrap/app.php:65]() |
| **Authentication** | Laravel Passport / Session | [composer.json:91](), [config/auth.php:63-77]() |
| **Asset Pipeline** | Vite / Blade Layouts / Vue / Alpine | [.gitignore:14-36]() |
| **Search Parser** | `gdbots/query-parser` | [composer.json:85]() |

Sources: [composer.json:67-110](), [bootstrap/app.php:65-68](), [config/auth.php:63-77]()

---

## Child Sections Overview

- **[Application Bootstrap and Service Providers](#1.1)**: Covers `bootstrap/app.php`, middleware registration, `FireflyServiceProvider`, and repository interface bindings.
- **[Routing and Localization](#1.2)**: Covers `routes/web.php`, `routes/api.php`, authentication tiers, and translation files.

Sources: [bootstrap/app.php:68-141](), [app/Providers/FireflyServiceProvider.php:89-160]()

---

# Page: Application Bootstrap and Service Providers

# Application Bootstrap and Service Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.testing](.env.testing)
- [app/Http/Middleware/Range.php](app/Http/Middleware/Range.php)
- [app/Providers/AccountServiceProvider.php](app/Providers/AccountServiceProvider.php)
- [app/Providers/AdminServiceProvider.php](app/Providers/AdminServiceProvider.php)
- [app/Providers/AttachmentServiceProvider.php](app/Providers/AttachmentServiceProvider.php)
- [app/Providers/BillServiceProvider.php](app/Providers/BillServiceProvider.php)
- [app/Providers/BroadcastServiceProvider.php](app/Providers/BroadcastServiceProvider.php)
- [app/Providers/BudgetServiceProvider.php](app/Providers/BudgetServiceProvider.php)
- [app/Providers/CategoryServiceProvider.php](app/Providers/CategoryServiceProvider.php)
- [app/Providers/CurrencyServiceProvider.php](app/Providers/CurrencyServiceProvider.php)
- [app/Providers/FireflyServiceProvider.php](app/Providers/FireflyServiceProvider.php)
- [app/Providers/JournalServiceProvider.php](app/Providers/JournalServiceProvider.php)
- [app/Providers/PiggyBankServiceProvider.php](app/Providers/PiggyBankServiceProvider.php)
- [app/Providers/RecurringServiceProvider.php](app/Providers/RecurringServiceProvider.php)
- [app/Providers/RuleGroupServiceProvider.php](app/Providers/RuleGroupServiceProvider.php)
- [app/Providers/RuleServiceProvider.php](app/Providers/RuleServiceProvider.php)
- [app/Providers/SearchServiceProvider.php](app/Providers/SearchServiceProvider.php)
- [app/Providers/TagServiceProvider.php](app/Providers/TagServiceProvider.php)
- [app/Support/Binder/AccountList.php](app/Support/Binder/AccountList.php)
- [app/Support/Binder/BinderInterface.php](app/Support/Binder/BinderInterface.php)
- [app/Support/Binder/BudgetList.php](app/Support/Binder/BudgetList.php)
- [app/Support/Binder/CategoryList.php](app/Support/Binder/CategoryList.php)
- [app/Support/Binder/CurrencyCode.php](app/Support/Binder/CurrencyCode.php)
- [app/Support/Binder/Date.php](app/Support/Binder/Date.php)
- [app/Support/Binder/JournalList.php](app/Support/Binder/JournalList.php)
- [app/Support/Binder/TagList.php](app/Support/Binder/TagList.php)
- [bootstrap/app.php](bootstrap/app.php)
- [config/app.php](config/app.php)
- [config/auth.php](config/auth.php)
- [config/broadcasting.php](config/broadcasting.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/logging.php](config/logging.php)
- [config/mail.php](config/mail.php)
- [config/queue.php](config/queue.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/view.php](config/view.php)

</details>



## Purpose and Scope
This document covers the technical architecture of Firefly III's application bootstrap sequence, middleware pipeline configuration, global service container bindings via `FireflyServiceProvider`, per-domain repository service providers, and custom route model binders. It details how requests are initialized, how math precision is set up, how domain boundaries are enforced through dependency injection, and how user context is automatically injected into repositories.

---

## 1. Application Bootstrap (`bootstrap/app.php`)

Firefly III uses Laravel's modern application configuration structure defined in `bootstrap/app.php`. Upon application startup, global math precision is enforced using arbitrary precision arithmetic, routes are mapped, and custom middleware groups are registered.

### Implementation Details
* **Arbitrary Precision:** Financial calculations rely heavily on `bcmath`. The bootstrap script sets global scale to 12 decimal places [bootstrap/app.php:65]():
  ```php
  bcscale(12);
  ```
* **Routing Integration:** Routes are explicitly loaded for web, console commands, and API endpoints [bootstrap/app.php:69-74]():
  ```php
  $app = Application::configure(basePath: dirname(__DIR__))
                    ->withRouting(
                        web     : __DIR__ . '/../routes/web.php',
                        api     : __DIR__ . '/../routes/api.php',
                        commands: __DIR__ . '/../routes/console.php',
                        health  : '/up',
                    )
  ```
* **Global Middleware Overrides:** Standard Laravel HTTP middleware are configured or replaced [bootstrap/app.php:78-89](), notably injecting `SecureHeaders::class` for HTTP security header hardening.
* **Custom Middleware Groups:** Firefly III defines custom middleware groups to handle authentication tiers, session management, and request transformation [bootstrap/app.php:95-140]():
  * `web`: Encrypts cookies, manages queued cookies, initializes `StartFireflyIIISession::class` (a specialized session handler offering enhanced previous URL tracking), runs CSRF verification, runs `Binder::class` for route model binding, and generates fresh API tokens (`CreateFreshApiToken::class`) [bootstrap/app.php:95-105]().
  * `api`: Enforces `AcceptHeaders::class`, `auth:api` (Passport guard), `Binder::class`, and `CatchBlockedUsers::class` [bootstrap/app.php:109-117]().
  * `user-simple-auth`: Ensures the user is authenticated via `Authenticate::class` without forcing 2FA checks [bootstrap/app.php:124-126]().
  * `user-full-auth`: Enforces full authentication including multi-factor authentication (`MFAMiddleware::class`), date range context setup (`Range::class`), and system notices (`InterestingMessage::class`) [bootstrap/app.php:131-136]().

```mermaid
graph TD
    subcode["Code Space: Request Lifecycle & Bootstrap"]
    Req[Incoming HTTP Request] --> AppConfig["bootstrap/app.php"]
    AppConfig --> BC["bcscale(12)"]
    BC --> MWGroup{Middleware Pipeline}
    
    MWGroup -->|Web Group| WebStack["EncryptCookies -> StartFireflyIIISession -> VerifyCsrfToken -> Binder"]
    MWGroup -->|API Group| ApiStack["AcceptHeaders -> auth:api -> Binder -> CatchBlockedUsers"]
    
    WebStack --> FullAuth["user-full-auth Group"]
    FullAuth --> RangeMW["FireflyIII\\Http\\Middleware\\Range::class"]
    RangeMW --> Controller[Controllers & Domain Repositories]

    style AppConfig fill:#f9f,stroke:#333,stroke-width:2px
    style RangeMW fill:#f9f,stroke:#333,stroke-width:2px
```

*Sources: [bootstrap/app.php:1-141](), [app/Http/Middleware/Range.php:42-152]()*

---

## 2. Global Services (`FireflyServiceProvider`)

The central service provider `FireflyServiceProvider` bootstraps core application singletons, custom validators, form helper classes, and non-domain specific helper interfaces [app/Providers/FireflyServiceProvider.php:89-209]().

### Custom Validator Resolution
In its `boot()` method, `FireflyServiceProvider` registers a custom validation resolver that replaces Laravel's default validator with `FireflyValidator`, enabling specialized financial and operational validation rules [app/Providers/FireflyServiceProvider.php:94-97]():
```php
public function boot(): void
{
    Validator::resolver(static fn ($translator, $data, $rules, $messages): FireflyValidator => new FireflyValidator($translator, $data, $rules, $messages));
}
```

### Container Bindings
Within the `register()` method, container singletons and factory bindings are established for support objects, form support facades, chart generators, and system-wide repositories [app/Providers/FireflyServiceProvider.php:104-209]():
* **Support Classes:** Binds `'preferences'`, `'appconfiguration'`, `'navigation'`, `'amount'`, `'steam'`, `'balance'`, and `'expandedform'` [app/Providers/FireflyServiceProvider.php:107-115]().
* **Form Helpers:** Binds form support builders such as `'accountform'`, `'currencyform'`, `'piggybankform'`, and `'ruleform'` [app/Providers/FireflyServiceProvider.php:117-122]().
* **Generators & Repositories:** Binds `GeneratorInterface` to `ChartJsGenerator`, `UserRepositoryInterface` to `UserRepository`, `ALERepositoryInterface` to `ALERepository`, and user-aware repositories with closure factories [app/Providers/FireflyServiceProvider.php:125-156]().

```mermaid
graph TD
    subcode["Code Space: FireflyServiceProvider Container Registrations"]
    Container["Illuminate\\Foundation\\Application Container"] -->|binds| Prefs["Preferences ('preferences')"]
    Container -->|binds| AmountSvc["Amount ('amount')"]
    Container -->|binds| SteamSvc["Steam ('steam')"]
    Container -->|binds| ChartGen["GeneratorInterface -> ChartJsGenerator"]
    Container -->|binds| UserRepo["UserRepositoryInterface -> UserRepository"]
    Container -->|binds| ALE["ALERepositoryInterface -> ALERepository"]
    Container -->|resolves| Validator["Validator::resolver -> FireflyValidator"]

    style Container fill:#f9f,stroke:#333,stroke-width:2px
    style Validator fill:#f9f,stroke:#333,stroke-width:2px
```

*Sources: [app/Providers/FireflyServiceProvider.php:1-209]()*

---

## 3. Per-Domain Service Providers and Repositories

Firefly III decouples domain logic by organizing services into domain-specific service providers (e.g., `JournalServiceProvider`, `AccountServiceProvider`, `BudgetServiceProvider`, etc.). These providers register repository interfaces against concrete implementations and dynamically scope data retrieval to the currently authenticated user.

### User-Context Injection Pattern
Domain service providers use container closure callbacks to inspect the authentication state. If a user is authenticated (`$app->auth->check()`), the repository instance receives the user context before being injected into controllers [app/Providers/JournalServiceProvider.php:63-125]()]:

```php
$this->app->bind(static function (Application $app): JournalRepositoryInterface {
    /** @var JournalRepositoryInterface $repository */
    $repository = app(JournalRepository::class);
    if ($app->auth->check()) {
        $repository->setUser(auth()->user());
    }

    return $repository;
});
```

### Domain Provider Inventory
The application boots several domain providers to partition business logic:
* `JournalServiceProvider`: Registers `JournalRepositoryInterface`, `JournalAPIRepositoryInterface`, `JournalCLIRepositoryInterface`, `TransactionGroupRepositoryInterface`, and `GroupCollectorInterface` [app/Providers/JournalServiceProvider.php:54-59]().
* Other domain providers (e.g., `AccountServiceProvider`, `BudgetServiceProvider`, `BillServiceProvider`, `TagServiceProvider`, `CategoryServiceProvider`) similarly bind their respective repository interfaces with user scoping.

```mermaid
graph TD
    subcode["Code Space: Domain Service Resolution & User Scoping"]
    ClientRequest[HTTP Request / Controller] --> ContainerResolve["app(JournalRepositoryInterface::class)"]
    ContainerResolve --> ProviderClosure["JournalServiceProvider Register Closure"]
    ProviderClosure --> CheckAuth{"$app->auth->check()?"}
    CheckAuth -->|Yes| SetUser["$repository->setUser(auth()->user())"]
    CheckAuth -->|No| ReturnRepo["Return Unscoped Repository"]
    SetUser --> ReturnRepo
    ReturnRepo --> ControllerAction[Controller Execution]

    style ContainerResolve fill:#f9f,stroke:#333,stroke-width:2px
    style ProviderClosure fill:#f9f,stroke:#333,stroke-width:2px
    style SetUser fill:#f9f,stroke:#333,stroke-width:2px
```

*Sources: [app/Providers/JournalServiceProvider.php:1-127]()*

---

## 4. Route Model Binders and Middleware Pipeline

Firefly III implements custom route model binding through `Binder::class` middleware and binder classes located in `app/Support/Binder/`. Rather than relying solely on Laravel's default route implicit binding, Firefly III resolves complex parameters such as account lists, date ranges, and entity identifiers.

### Binder Middleware Execution
The `Binder` middleware intercepts incoming requests to parse route parameters and transform them into domain objects or validated lists before controllers execute.

* **Key Binder Classes:**
  * `AccountList.php`: Resolves comma-separated or array-based account identifiers into validated account models.
  * `Date.php`: Parses and validates date strings against user preferences and application timezones.
  * `JournalList.php`: Resolves transaction journal batches.
  * `TagList.php`, `BudgetList.php`, `CategoryList.php`, `CurrencyCode.php`: Handle domain-specific parameter hydration.
  * `BinderInterface.php`: Defines the contract implemented by all route binder support classes.

```mermaid
graph TD
    subcode["Code Space: Route Model Binder Pipeline"]
    IncomingRoute[Incoming Route Request] --> BinderMiddleware["FireflyIII\\Http\\Middleware\\Binder::class"]
    BinderMiddleware --> ResolveParams{Inspect Route Parameters}
    
    ResolveParams -->|Accounts| AccountBinder["FireflyIII\\Support\\Binder\\AccountList"]
    ResolveParams -->|Dates| DateBinder["FireflyIII\\Support\\Binder\\Date"]
    ResolveParams -->|Journals| JournalBinder["FireflyIII\\Support\\Binder\\JournalList"]
    ResolveParams -->|Tags/Budgets| OtherBinders["TagList / BudgetList / CategoryList"]

    AccountBinder --> InjectParams[Inject Hydrated Objects into Route Request]
    DateBinder --> InjectParams
    JournalBinder --> InjectParams
    OtherBinders --> InjectParams
    
    InjectParams --> TargetController[Target Controller Method]

    style BinderMiddleware fill:#f9f,stroke:#333,stroke-width:2px
    style AccountBinder fill:#f9f,stroke:#333,stroke-width:2px
    style DateBinder fill:#f9f,stroke:#333,stroke-width:2px
```

*Sources: [bootstrap/app.php:102](), [app/Support/Binder/BinderInterface.php:1-30]()*

---

# Page: Routing and Localization

# Routing and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Json/AutoCompleteController.php](app/Http/Controllers/Json/AutoCompleteController.php)
- [app/Notifications/Admin/UnknownUserLoginAttempt.php](app/Notifications/Admin/UnknownUserLoginAttempt.php)
- [app/Notifications/Admin/UserInvitation.php](app/Notifications/Admin/UserInvitation.php)
- [app/Notifications/Admin/UserRegistration.php](app/Notifications/Admin/UserRegistration.php)
- [app/Notifications/Admin/VersionCheckResult.php](app/Notifications/Admin/VersionCheckResult.php)
- [app/Notifications/Security/UserFailedLoginAttempt.php](app/Notifications/Security/UserFailedLoginAttempt.php)
- [app/Notifications/Test/OwnerTestNotificationEmail.php](app/Notifications/Test/OwnerTestNotificationEmail.php)
- [app/Notifications/Test/UserTestNotificationEmail.php](app/Notifications/Test/UserTestNotificationEmail.php)
- [app/Notifications/User/BillReminder.php](app/Notifications/User/BillReminder.php)
- [app/Notifications/User/NewAccessToken.php](app/Notifications/User/NewAccessToken.php)
- [app/Notifications/User/RuleActionFailed.php](app/Notifications/User/RuleActionFailed.php)
- [app/Notifications/User/TransactionCreation.php](app/Notifications/User/TransactionCreation.php)
- [app/Notifications/User/UserLogin.php](app/Notifications/User/UserLogin.php)
- [app/Notifications/User/UserNewPassword.php](app/Notifications/User/UserNewPassword.php)
- [app/Notifications/User/UserRegistration.php](app/Notifications/User/UserRegistration.php)
- [resources/lang/en_US/api.php](resources/lang/en_US/api.php)
- [resources/lang/en_US/auth.php](resources/lang/en_US/auth.php)
- [resources/lang/en_US/breadcrumbs.php](resources/lang/en_US/breadcrumbs.php)
- [resources/lang/en_US/components.php](resources/lang/en_US/components.php)
- [resources/lang/en_US/config.php](resources/lang/en_US/config.php)
- [resources/lang/en_US/demo.php](resources/lang/en_US/demo.php)
- [resources/lang/en_US/email.php](resources/lang/en_US/email.php)
- [resources/lang/en_US/errors.php](resources/lang/en_US/errors.php)
- [resources/lang/en_US/firefly.php](resources/lang/en_US/firefly.php)
- [resources/lang/en_US/form.php](resources/lang/en_US/form.php)
- [resources/lang/en_US/intro.php](resources/lang/en_US/intro.php)
- [resources/lang/en_US/list.php](resources/lang/en_US/list.php)
- [resources/lang/en_US/pagination.php](resources/lang/en_US/pagination.php)
- [resources/lang/en_US/passwords.php](resources/lang/en_US/passwords.php)
- [resources/lang/en_US/validation.php](resources/lang/en_US/validation.php)
- [routes/api.php](routes/api.php)
- [routes/breadcrumbs.php](routes/breadcrumbs.php)
- [routes/web.php](routes/web.php)

</details>



This document covers the routing architecture (`routes/web.php` and `routes/api.php`), middleware authentication tiers, breadcrumb generation (`routes/breadcrumbs.php`), and the localization/translation framework (`resources/lang` and `resources/lang/en_US/config.php`).

---

## 1. Web and API Routing

Firefly III separates its routing logic into web interface routes and REST API v1 endpoints. Both routing files define URL patterns, route names, controller actions, and group-level middleware constraints.

### Web Routing (`routes/web.php`)
The web routes file manages application views, authentication flows (login, registration, password reset), profile management, OAuth client registrations, the system installer, and health checks. 
* OAuth authorization and personal access token management are nested under `/oauth` with specific authorization middleware [routes/web.php:33-69]().
* Installer routes are grouped under `/install` pointing to `InstallController` [routes/web.php:90-100]().
* Health check endpoints bypass standard web middleware [routes/web.php:109-114]().
* Guest authentication routes (login, register, password reset, email change confirmation) are protected by the `user-not-logged-in` middleware group [routes/web.php:117-139]().

### API Routing (`routes/api.php`)
The API routes file configures version 1 endpoints under the `/v1` prefix. These include automated cron runners, autocomplete providers for form fields, exchange rate management, release notes, chart data generators, and resource CRUD controllers.
* Cron triggers use a token-based path parameter without standard API middleware constraints [routes/api.php:45-54]().
* Autocomplete endpoints serve JSON collections for accounts, budgets, categories, currencies, and transactions [routes/api.php:57-81]().
* Exchange rate operations handle multi-currency conversions and historical lookups [routes/api.php:84-113]().

### Diagram: Routing Architecture (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    BrowserNav["Browser Web Request /login"] --> WebRoutes["routes/web.php"]
    WebRoutes -->|Route name login| LoginCtrl["FireflyIII\\Http\\Controllers\\Auth\\LoginController@showLoginForm"]

    ApiClientReq["API HTTP Request /api/v1/autocomplete/accounts"] --> ApiRoutes["routes/api.php"]
    ApiRoutes -->|Route api.v1.autocomplete.accounts| AccAutoCtrl["FireflyIII\\Api\\V1\\Controllers\\Autocomplete\\AccountController@accounts"]

    CronReq["Cron Trigger /v1/cron/{cliToken}"] --> ApiCronRoutes["routes/api.php"]
    ApiCronRoutes -->|Route api.v1.cron.index| CronCtrl["FireflyIII\\Api\\V1\\Controllers\\System\\CronController@cron"]
```

Sources: [routes/web.php:33-139](), [routes/api.php:45-81]()

---

## 2. Middleware Authentication Tiers

Firefly III enforces access control across routes using specialized middleware groups and individual middleware identifiers defined in the Laravel kernel and route groups:

* `user-not-logged-in`: Ensures that users accessing guest routes (such as `/login` or `/register`) are unauthenticated; authenticated users are redirected away [routes/web.php:117-139]().
* `user-full-auth`: Enforces complete user authentication for sensitive account and profile actions, such as managing personal access tokens and OAuth clients [routes/web.php:46-52]().
* `2fa-check`: Intercepts requests (such as OAuth authorization endpoints) to verify that multi-factor authentication requirements are satisfied [routes/web.php:33-43]().
* `web` / `api`: Standard Laravel stateful session and stateless token middleware pipelines respectively.

Sources: [routes/web.php:33-52](), [routes/web.php:117-139]()

---

## 3. Breadcrumbs Architecture (`routes/breadcrumbs.php`)

Navigation breadcrumbs are managed using the `diglactic/laravel-breadcrumbs` package. The `routes/breadcrumbs.php` file defines hierarchical paths for views, administration panels, settings, and resource management pages.

* **Helper Functions**: Includes `limitStringLength()` to truncate excessively long descriptions or account names in breadcrumb trails [routes/breadcrumbs.php:49-62]().
* **Root Nodes**: Defines standard `home` and `index` base nodes using translation keys [routes/breadcrumbs.php:65-78]().
* **Nested Entities**: Dynamically builds breadcrumbs for accounts, transactions, rules, and settings by resolving parent nodes and appending model-specific names (e.g., `accounts.index`, `accounts.show`, `accounts.edit`) [routes/breadcrumbs.php:81-170]().

Sources: [routes/breadcrumbs.php:1-170]()

---

## 4. Localization and Translation System

The translation framework relies on language files stored in `resources/lang/en_US/` (and other supported locale directories). These files return associative arrays categorizing strings for UI elements, validation messages, form labels, list headers, email notifications, and date formatting configurations.

### Key Translation Files
* `resources/lang/en_US/firefly.php`: General interface strings, button labels, dashboard terms, and flash message templates [resources/lang/en_US/firefly.php:25-102]().
* `resources/lang/en_US/validation.php`: Form and API validation failure messages [resources/lang/en_US/validation.php:25-92]().
* `resources/lang/en_US/form.php`: Form field labels and descriptions [resources/lang/en_US/form.php:25-119]().
* `resources/lang/en_US/list.php`: Table header titles and list-specific metadata labels [resources/lang/en_US/list.php:25-74]().
* `resources/lang/en_US/email.php`: Subject lines and body templates for system email notifications [resources/lang/en_US/email.php:25-46]().
* `resources/lang/en_US/config.php`: Locale settings, HTML language tags, and date/time formatting strings for Moment.js, Date-fns, and PHP formatting routines [resources/lang/en_US/config.php:25-69]().

### Diagram: Localization Resolution and Configuration (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    BladeCall["Blade View trans('firefly.new_withdrawal')"] --> LangFacade["Illuminate\\Support\\Facades\\Lang"]
    LangFacade --> FireflyLangFile["resources/lang/en_US/firefly.php"]
    FireflyLangFile -->|Returns String New withdrawal| RenderedUI["Localized User Interface"]

    ConfigCall["Config Call trans('config.month_and_day_js')"] --> ConfigLangFile["resources/lang/en_US/config.php"]
    ConfigLangFile -->|Returns Format MMMM Do, YYYY| DateFormatter["Carbon / JavaScript Date Renderer"]
```

Sources: [resources/lang/en_US/firefly.php:25-102](), [resources/lang/en_US/config.php:25-69]()

---

# Page: Core Financial System

# Core Financial System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Chart/CategoryController.php](app/Http/Controllers/Chart/CategoryController.php)
- [app/Http/Controllers/TagController.php](app/Http/Controllers/TagController.php)
- [app/Models/Account.php](app/Models/Account.php)
- [app/Models/Attachment.php](app/Models/Attachment.php)
- [app/Models/Bill.php](app/Models/Bill.php)
- [app/Models/Budget.php](app/Models/Budget.php)
- [app/Models/BudgetLimit.php](app/Models/BudgetLimit.php)
- [app/Models/Category.php](app/Models/Category.php)
- [app/Models/PiggyBank.php](app/Models/PiggyBank.php)
- [app/Models/PiggyBankEvent.php](app/Models/PiggyBankEvent.php)
- [app/Models/PiggyBankRepetition.php](app/Models/PiggyBankRepetition.php)
- [app/Models/Preference.php](app/Models/Preference.php)
- [app/Models/Rule.php](app/Models/Rule.php)
- [app/Models/RuleGroup.php](app/Models/RuleGroup.php)
- [app/Models/Tag.php](app/Models/Tag.php)
- [app/Models/Transaction.php](app/Models/Transaction.php)
- [app/Models/TransactionCurrency.php](app/Models/TransactionCurrency.php)
- [app/Models/TransactionGroup.php](app/Models/TransactionGroup.php)
- [app/Models/TransactionJournal.php](app/Models/TransactionJournal.php)
- [app/Repositories/Account/AccountRepository.php](app/Repositories/Account/AccountRepository.php)
- [app/Repositories/Account/AccountRepositoryInterface.php](app/Repositories/Account/AccountRepositoryInterface.php)
- [app/Repositories/Bill/BillRepository.php](app/Repositories/Bill/BillRepository.php)
- [app/Repositories/Bill/BillRepositoryInterface.php](app/Repositories/Bill/BillRepositoryInterface.php)
- [app/Repositories/Budget/BudgetRepository.php](app/Repositories/Budget/BudgetRepository.php)
- [app/Repositories/Budget/BudgetRepositoryInterface.php](app/Repositories/Budget/BudgetRepositoryInterface.php)
- [app/Repositories/Category/CategoryRepository.php](app/Repositories/Category/CategoryRepository.php)
- [app/Repositories/Category/CategoryRepositoryInterface.php](app/Repositories/Category/CategoryRepositoryInterface.php)
- [app/Repositories/Journal/JournalRepository.php](app/Repositories/Journal/JournalRepository.php)
- [app/Repositories/Journal/JournalRepositoryInterface.php](app/Repositories/Journal/JournalRepositoryInterface.php)
- [app/Repositories/PiggyBank/PiggyBankRepository.php](app/Repositories/PiggyBank/PiggyBankRepository.php)
- [app/Repositories/PiggyBank/PiggyBankRepositoryInterface.php](app/Repositories/PiggyBank/PiggyBankRepositoryInterface.php)
- [app/Repositories/Tag/TagRepository.php](app/Repositories/Tag/TagRepository.php)
- [app/Repositories/Tag/TagRepositoryInterface.php](app/Repositories/Tag/TagRepositoryInterface.php)
- [app/User.php](app/User.php)

</details>



This page provides an overview of the core financial data model and double-entry bookkeeping implementation in Firefly III. It introduces key financial entities, data flow, and links to the detailed child pages.

For specific details on account types, balance calculations, and services, see [Accounts and Their Types](#2.1). For transaction journal structures, groups, and validation, see [Transactions and Journals](#2.2). For budgets, categories, tags, and spending calculations, see [Budgets, Categories, and Tags](#2.3). For multi-currency support, exchange rates, and amount formatting, see [Currencies, Exchange Rates and Amount Handling](#2.4).

## Double-Entry Bookkeeping Implementation

Firefly III implements a double-entry bookkeeping system where each financial transaction is recorded across at least two transactions to ensure accountability and balance. 

### Bridge: Natural Language to Code Entity Space (Transactions)

The following diagram maps high-level financial concepts to the concrete Eloquent models used in the codebase.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        TG["TransactionGroup"] -- "groups" --> TJ["TransactionJournal"]
        TJ -- "has many" --> T["Transaction"]
        T -- "belongs to" --> A["Account"]
        TJ -- "defines" --> TT["TransactionType"]
    end
    
    subgraph "Natural Language Space"
        Concept1[""A single transfer""] --- TG
        Concept2[""The record of the event""] --- TJ
        Concept3[""The money movement""] --- T
        Concept4[""Where money sits""] --- A
    end
```

Sources:
- [app/Models/TransactionJournal.php:197-220]()
- [app/Models/Transaction.php:1-40]()
- [app/Models/TransactionGroup.php:1-30]()

### Key Financial Entities

The core financial data model revolves around these primary database models:

| Entity | Purpose | Primary Relationships |
|--------|---------|----------------------|
| `TransactionGroup` | Container for related transaction journals (e.g., split transactions) | Has many `TransactionJournal` [app/Models/TransactionGroup.php:1-30]() |
| `TransactionJournal` | Records metadata of a single financial event (description, date, type) | Belongs to `TransactionGroup`, has many `Transaction` [app/Models/TransactionJournal.php:202-215]() |
| `Transaction` | Records specific movement of money (debit/credit) for an account | Belongs to `TransactionJournal` and `Account` [app/Models/Transaction.php:1-40]() |
| `Account` | Represents a financial source or destination (Asset, Expense, Revenue, Liability) | Has many `Transaction` [app/Models/Account.php:147-150]() |
| `TransactionType` | Defines the nature of the journal (Withdrawal, Deposit, Transfer) | Linked via `transaction_type_id` [app/Models/TransactionJournal.php:217-220]() |

Sources:
- [app/Models/Account.php:42-150]()
- [app/Models/TransactionJournal.php:61-220]()

## Core Data Model Architecture

The data model diagram below illustrates how core entities relate to each other, with `TransactionJournal` acting as the central hub linking metadata such as categories, budgets, and tags.

```mermaid
classDiagram
    User "1" -- "*" Account
    User "1" -- "*" TransactionJournal
    User "1" -- "*" TransactionGroup
    TransactionGroup "1" -- "*" TransactionJournal
    TransactionJournal "1" -- "2..*" Transaction
    Account "1" -- "*" Transaction
    TransactionJournal -- "1" TransactionType
    Transaction -- "1" TransactionCurrency
    
    TransactionJournal "*" -- "*" Budget
    TransactionJournal "*" -- "*" Category
    TransactionJournal "*" -- "*" Tag
    TransactionJournal "*" -- "0..1" Bill
    
    class Account {
        +string name
        +int account_type_id
        +bool active
        +string virtual_balance
        +string iban
    }
    
    class Transaction {
        +string amount
        +int account_id
        +int transaction_journal_id
    }
    
    class TransactionJournal {
        +string description
        +Carbon date
        +int transaction_type_id
        +bool completed
    }
```

Sources:
- [app/Models/TransactionJournal.php:61-220]()
- [app/Models/Account.php:52-150]()
- [app/Models/Transaction.php:1-40]()

## Currency Handling

Firefly III supports multi-currency bookkeeping. Every `Transaction` is linked to a `TransactionCurrency` model. 

- **Primary Currency**: Defined globally per user/system preference.
- **Account Currency**: Asset and liability accounts can be restricted to specific currencies [app/Repositories/Account/AccountRepository.php:185-192]().
- **Exchange Rates**: The `ExchangeRateConverter` service handles currency conversion for reporting and budget calculations [app/Repositories/Budget/BudgetRepository.php:76-88]().

For details, see [Currencies, Exchange Rates and Amount Handling](#2.4).

Sources:
- [app/Repositories/Account/AccountRepository.php:185-192]()
- [app/Repositories/Budget/BudgetRepository.php:75-88]()

## Budgeting, Categories, and Tags

Budgets, categories, and tags provide dimensional organization for transaction journals.

### Bridge: Natural Language to Code Entity Space (Categorization)

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        B["Budget"] -- "has" --> BL["BudgetLimit"]
        C["Category"]
        T["Tag"]
    end
    
    subgraph "Natural Language Space"
        L1[""I want to spend $500 on Food""] --- B
        L2[""Specific limit for June""] --- BL
        L3[""Grouped as Groceries""] --- C
        L4[""Marked as #vacation""] --- T
    end
```

- **Budgets & BudgetLimits**: Track spending limits over time [app/Repositories/Budget/BudgetRepository.php:66-136]()
- **Categories**: Classify transaction journals hierarchically or flatly [app/Repositories/Category/CategoryRepository.php:189-193]()
- **Tags**: Apply flexible, many-to-many labels to journals [app/Repositories/Tag/TagRepository.php:111-114]()

For details, see [Budgets, Categories, and Tags](#2.3).

Sources:
- [app/Repositories/Budget/BudgetRepository.php:66-136]()
- [app/Repositories/Category/CategoryRepository.php:189-193]()
- [app/Repositories/Tag/TagRepository.php:111-114]()

## File Attachments and Notes

The system uses Laravel's polymorphic relations (`MorphMany`) to attach notes and file attachments across core financial entities.

- **Attachments**: Managed via the `Attachment` model linked polymorphically to accounts, journals, budgets, bills, categories, and tags [app/Models/TransactionJournal.php:120-123]().
- **Notes**: Managed via the `Note` model, providing long-form text annotations [app/Models/TransactionJournal.php:167-170]().

Sources:
- [app/Models/TransactionJournal.php:120-170]()
- [app/Repositories/Category/CategoryRepository.php:163-176]()
- [app/Repositories/Tag/TagRepository.php:116-128]()

---

# Page: Accounts and Their Types

# Accounts and Their Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/Correction/CorrectsAmounts.php](app/Console/Commands/Correction/CorrectsAmounts.php)
- [app/Factory/AccountFactory.php](app/Factory/AccountFactory.php)
- [app/Handlers/Observer/AutoBudgetObserver.php](app/Handlers/Observer/AutoBudgetObserver.php)
- [app/Handlers/Observer/AvailableBudgetObserver.php](app/Handlers/Observer/AvailableBudgetObserver.php)
- [app/Handlers/Observer/BillObserver.php](app/Handlers/Observer/BillObserver.php)
- [app/Handlers/Observer/BudgetLimitObserver.php](app/Handlers/Observer/BudgetLimitObserver.php)
- [app/Handlers/Observer/PiggyBankEventObserver.php](app/Handlers/Observer/PiggyBankEventObserver.php)
- [app/Handlers/Observer/PiggyBankObserver.php](app/Handlers/Observer/PiggyBankObserver.php)
- [app/Handlers/Observer/TransactionObserver.php](app/Handlers/Observer/TransactionObserver.php)
- [app/Http/Controllers/Chart/CategoryController.php](app/Http/Controllers/Chart/CategoryController.php)
- [app/Http/Controllers/Json/RecurrenceController.php](app/Http/Controllers/Json/RecurrenceController.php)
- [app/Http/Controllers/TagController.php](app/Http/Controllers/TagController.php)
- [app/Http/Requests/AccountFormRequest.php](app/Http/Requests/AccountFormRequest.php)
- [app/Http/Requests/AttachmentFormRequest.php](app/Http/Requests/AttachmentFormRequest.php)
- [app/Http/Requests/CategoryFormRequest.php](app/Http/Requests/CategoryFormRequest.php)
- [app/Http/Requests/CurrencyFormRequest.php](app/Http/Requests/CurrencyFormRequest.php)
- [app/Http/Requests/RuleFormRequest.php](app/Http/Requests/RuleFormRequest.php)
- [app/Http/Requests/RuleGroupFormRequest.php](app/Http/Requests/RuleGroupFormRequest.php)
- [app/Http/Requests/TagFormRequest.php](app/Http/Requests/TagFormRequest.php)
- [app/Http/Requests/UserFormRequest.php](app/Http/Requests/UserFormRequest.php)
- [app/Models/AccountMeta.php](app/Models/AccountMeta.php)
- [app/Models/AccountType.php](app/Models/AccountType.php)
- [app/Models/TransactionType.php](app/Models/TransactionType.php)
- [app/Repositories/Account/AccountRepository.php](app/Repositories/Account/AccountRepository.php)
- [app/Repositories/Account/AccountRepositoryInterface.php](app/Repositories/Account/AccountRepositoryInterface.php)
- [app/Repositories/Bill/BillRepository.php](app/Repositories/Bill/BillRepository.php)
- [app/Repositories/Bill/BillRepositoryInterface.php](app/Repositories/Bill/BillRepositoryInterface.php)
- [app/Repositories/Budget/BudgetRepository.php](app/Repositories/Budget/BudgetRepository.php)
- [app/Repositories/Budget/BudgetRepositoryInterface.php](app/Repositories/Budget/BudgetRepositoryInterface.php)
- [app/Repositories/Category/CategoryRepository.php](app/Repositories/Category/CategoryRepository.php)
- [app/Repositories/Category/CategoryRepositoryInterface.php](app/Repositories/Category/CategoryRepositoryInterface.php)
- [app/Repositories/Journal/JournalRepository.php](app/Repositories/Journal/JournalRepository.php)
- [app/Repositories/Journal/JournalRepositoryInterface.php](app/Repositories/Journal/JournalRepositoryInterface.php)
- [app/Repositories/PiggyBank/PiggyBankRepository.php](app/Repositories/PiggyBank/PiggyBankRepository.php)
- [app/Repositories/PiggyBank/PiggyBankRepositoryInterface.php](app/Repositories/PiggyBank/PiggyBankRepositoryInterface.php)
- [app/Repositories/Tag/TagRepository.php](app/Repositories/Tag/TagRepository.php)
- [app/Repositories/Tag/TagRepositoryInterface.php](app/Repositories/Tag/TagRepositoryInterface.php)
- [app/Services/Internal/Support/AccountServiceTrait.php](app/Services/Internal/Support/AccountServiceTrait.php)
- [app/Services/Internal/Update/AccountUpdateService.php](app/Services/Internal/Update/AccountUpdateService.php)
- [app/Support/Models/AccountBalanceCalculator.php](app/Support/Models/AccountBalanceCalculator.php)
- [app/Support/Search/AccountSearch.php](app/Support/Search/AccountSearch.php)
- [database/migrations/2024_05_12_060551_create_account_balance_table.php](database/migrations/2024_05_12_060551_create_account_balance_table.php)

</details>



This page explains the core account system in Firefly III, detailing the different account types, their technical implementation via Eloquent models, metadata handling, account services, and the logic behind balance calculations via `Steam` and `AccountBalanceCalculator`.

## Account System Overview

Firefly III implements a double-entry bookkeeping system where financial transactions always involve at least two accounts. The system tracks assets, liabilities, expenses, and income through specialized account types.

### Code Entity Mapping: Account Model

The primary entity is the `Account` model located in `app/Models/Account.php`, which relates to an `AccountType` and utilizes `AccountMeta` for metadata extension.

```mermaid
classDiagram
    class Account {
        +int id
        +string name
        +int account_type_id
        +string iban
        +bool active
        +string virtual_balance
        +int user_id
        +accountId() Attribute
        +accountNumber() Attribute
        +accountType() BelongsTo
        +transactions() HasMany
    }
    class AccountType {
        +int id
        +string type
        +AccountTypeEnum type_enum
    }
    class AccountMeta {
        +int id
        +int account_id
        +string name
        +string data
    }
    Account "1" *-- "many" AccountMeta : "metadata"
    Account "many" --> "1" AccountType : "defines behavior"
```

Sources: [app/Models/Account.php:50-60](), [app/Models/Account.php:88-96](), [app/Models/Account.php:158-175]()

## Account Types

Firefly III categorizes accounts into several types, defined in `AccountTypeEnum`. These types dictate how the `AccountRepository` and `AccountBalanceCalculator` treat the funds within them.

| Type Category | Enum Values | Description |
| :--- | :--- | :--- |
| **Asset** | `Default`, `Asset` | Standard bank accounts, savings, and investments. |
| **Expense** | `Expense`, `Beneficiary` | Destination for spending (stores, utilities). |
| **Revenue** | `Revenue` | Sources of income (employers, gifts). |
| **Liability** | `Loan`, `Debt`, `Credit Card`, `Mortgage` | Money owed to others; supports interest tracking. |
| **Special** | `Cash`, `Initial Balance`, `Reconciliation` | Physical cash or system-internal balancing accounts. |

Sources: [app/Enums/AccountTypeEnum.php:1-30](), [app/Repositories/Account/AccountRepository.php:27-33]()

### Logic and Constraints
- **Asset/Liability Accounts**: These maintain a running balance.
- **Expense/Revenue Accounts**: These act as "sinks" or "sources." While they store transaction history, their "balance" is typically viewed as a sum over a period rather than a perpetual state.
- **Cash Accounts**: A specialized asset account. In the UI, the name is often suppressed or handled differently [app/Models/Account.php:211-218]().

Sources: [app/Models/Account.php:211-218]()

## Account Properties and Metadata System

The system uses a flexible metadata approach via the `AccountMeta` model (`app/Models/AccountMeta.php`) to store attributes that don't require dedicated columns in the `accounts` table.

### Key Metadata Fields
- **account_number**: Stored in `account_meta`. The `Account` model provides a virtual attribute to retrieve this [app/Models/Account.php:166-174]().
- **currency_id**: Determines the default currency for the account. The repository uses `getMetaValue` to fetch this [app/Repositories/Account/AccountRepository.php:119-122]().
- **interest_rate**: Used primarily for liability accounts.

Sources: [app/Models/Account.php:88-91](), [app/Repositories/Account/AccountRepository.php:115-126]()

## Balance Calculation Logic and Steam Integration

Account balances are calculated dynamically or retrieved from a cached balance table via `AccountBalanceCalculator` (`app/Support/Models/AccountBalanceCalculator.php`).

### Balance Calculation Flow

```mermaid
sequenceDiagram
    participant AccountRepository as "FireflyIII\Repositories\Account\AccountRepository"
    participant AccountBalanceCalculator as "FireflyIII\Support\Models\AccountBalanceCalculator"
    participant Steam as "FireflyIII\Support\Facades\Steam"
    participant Database as "Illuminate\Database\Query\Builder"
    
    AccountRepository->>AccountBalanceCalculator: getBalance(Account, Date)
    AccountBalanceCalculator->>Steam: filterSpaces(iban)
    AccountBalanceCalculator->>Database: sum(amount) WHERE account_id = X AND date <= Y
    Database-->>AccountBalanceCalculator: raw_sum
    AccountBalanceCalculator->>AccountBalanceCalculator: add virtual_balance
    AccountBalanceCalculator-->>AccountRepository: final_balance
```

Sources: [app/Support/Models/AccountBalanceCalculator.php:1-50](), [app/Repositories/Account/AccountRepository.php:41-42](), [app/Models/Account.php:134-141]()

### Virtual Balances
Users can set a `virtual_balance` [app/Models/Account.php:57](). This value is added to the actual sum of transactions to show a "modified" balance in the UI, often used for accounts where the full history isn't imported.

Sources: [app/Models/Account.php:57]()

## Repository Layer and Services

The `AccountRepository` (`app/Repositories/Account/AccountRepository.php`) serves as the abstraction layer for all account queries, implementing `AccountRepositoryInterface` (`app/Repositories/Account/AccountRepositoryInterface.php`).

### Finding Accounts and Metadata Operations
The repository provides specialized lookup methods:
- `findByAccountNumber(string $number, array $types)`: Joins `account_meta` to find accounts by their stored number [app/Repositories/Account/AccountRepository.php:120-139]().
- `findByIbanNull(string $iban, array $types)`: Filters and cleans IBAN inputs using `Steam::filterSpaces()` [app/Repositories/Account/AccountRepository.php:141-153]().
- `findByName(string $name, array $types)`: Filters by name and specific `AccountType` [app/Repositories/Account/AccountRepository.php:155-177]().
- `expandWithDoubles(Collection $accounts)`: Identifies accounts with duplicate names or IBANs [app/Repositories/Account/AccountRepository.php:83-109]().

### Lifecycle Management
Account deletion is delegated to `AccountDestroyService`, which can optionally move transactions to another account before purging [app/Repositories/Account/AccountRepository.php:71-78](). Updates are processed via `AccountUpdateService` (`app/Services/Internal/Update/AccountUpdateService.php`).

Sources: [app/Repositories/Account/AccountRepository.php:59-78](), [app/Repositories/Account/AccountRepository.php:120-177]()

## Relationships and Integration

Accounts are the foundation for almost every other module in Firefly III:

- **Piggy Banks**: Linked via a many-to-many relationship (`account_piggy_bank` table). A piggy bank belongs to one or more asset accounts [app/Repositories/PiggyBank/PiggyBankRepository.php:62-66]().
- **Transactions**: Every `Transaction` belongs to exactly one `Account` and one `TransactionJournal` [app/Repositories/Journal/JournalRepository.php:146-160]().
- **Bills**: Bills associate with accounts to track expected vs. actual payments [app/Repositories/Bill/BillRepository.php:207-222]().

Sources: [app/Repositories/PiggyBank/PiggyBankRepository.php:62-66](), [app/Repositories/Journal/JournalRepository.php:146-160](), [app/Repositories/Bill/BillRepository.php:207-222]()

---

# Page: Transactions and Journals

# Transactions and Journals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Models/Category/StoreController.php](app/Api/V1/Controllers/Models/Category/StoreController.php)
- [app/Api/V1/Controllers/Models/Category/UpdateController.php](app/Api/V1/Controllers/Models/Category/UpdateController.php)
- [app/Api/V1/Requests/Models/Category/StoreRequest.php](app/Api/V1/Requests/Models/Category/StoreRequest.php)
- [app/Api/V1/Requests/Models/Category/UpdateRequest.php](app/Api/V1/Requests/Models/Category/UpdateRequest.php)
- [app/Factory/BillFactory.php](app/Factory/BillFactory.php)
- [app/Factory/BudgetFactory.php](app/Factory/BudgetFactory.php)
- [app/Factory/CategoryFactory.php](app/Factory/CategoryFactory.php)
- [app/Factory/PiggyBankEventFactory.php](app/Factory/PiggyBankEventFactory.php)
- [app/Factory/PiggyBankFactory.php](app/Factory/PiggyBankFactory.php)
- [app/Factory/TagFactory.php](app/Factory/TagFactory.php)
- [app/Factory/TransactionCurrencyFactory.php](app/Factory/TransactionCurrencyFactory.php)
- [app/Factory/TransactionFactory.php](app/Factory/TransactionFactory.php)
- [app/Factory/TransactionGroupFactory.php](app/Factory/TransactionGroupFactory.php)
- [app/Factory/TransactionJournalFactory.php](app/Factory/TransactionJournalFactory.php)
- [app/Factory/TransactionJournalMetaFactory.php](app/Factory/TransactionJournalMetaFactory.php)
- [app/Factory/TransactionTypeFactory.php](app/Factory/TransactionTypeFactory.php)
- [app/Http/Controllers/Transaction/ShowController.php](app/Http/Controllers/Transaction/ShowController.php)
- [app/Repositories/TransactionGroup/TransactionGroupRepository.php](app/Repositories/TransactionGroup/TransactionGroupRepository.php)
- [app/Repositories/TransactionGroup/TransactionGroupRepositoryInterface.php](app/Repositories/TransactionGroup/TransactionGroupRepositoryInterface.php)
- [app/Services/Internal/Destroy/AccountDestroyService.php](app/Services/Internal/Destroy/AccountDestroyService.php)
- [app/Services/Internal/Destroy/BillDestroyService.php](app/Services/Internal/Destroy/BillDestroyService.php)
- [app/Services/Internal/Destroy/BudgetDestroyService.php](app/Services/Internal/Destroy/BudgetDestroyService.php)
- [app/Services/Internal/Destroy/CategoryDestroyService.php](app/Services/Internal/Destroy/CategoryDestroyService.php)
- [app/Services/Internal/Destroy/CurrencyDestroyService.php](app/Services/Internal/Destroy/CurrencyDestroyService.php)
- [app/Services/Internal/Destroy/JournalDestroyService.php](app/Services/Internal/Destroy/JournalDestroyService.php)
- [app/Services/Internal/Destroy/RecurrenceDestroyService.php](app/Services/Internal/Destroy/RecurrenceDestroyService.php)
- [app/Services/Internal/Support/BillServiceTrait.php](app/Services/Internal/Support/BillServiceTrait.php)
- [app/Services/Internal/Support/JournalServiceTrait.php](app/Services/Internal/Support/JournalServiceTrait.php)
- [app/Services/Internal/Update/BillUpdateService.php](app/Services/Internal/Update/BillUpdateService.php)
- [app/Services/Internal/Update/CategoryUpdateService.php](app/Services/Internal/Update/CategoryUpdateService.php)
- [app/Services/Internal/Update/CurrencyUpdateService.php](app/Services/Internal/Update/CurrencyUpdateService.php)
- [app/Services/Internal/Update/JournalUpdateService.php](app/Services/Internal/Update/JournalUpdateService.php)
- [app/Transformers/TransactionGroupTransformer.php](app/Transformers/TransactionGroupTransformer.php)
- [app/Validation/Account/DepositValidation.php](app/Validation/Account/DepositValidation.php)
- [app/Validation/Account/LiabilityValidation.php](app/Validation/Account/LiabilityValidation.php)
- [app/Validation/Account/OBValidation.php](app/Validation/Account/OBValidation.php)
- [app/Validation/Account/ReconciliationValidation.php](app/Validation/Account/ReconciliationValidation.php)
- [app/Validation/Account/TransferValidation.php](app/Validation/Account/TransferValidation.php)
- [app/Validation/Account/WithdrawalValidation.php](app/Validation/Account/WithdrawalValidation.php)
- [app/Validation/AccountValidator.php](app/Validation/AccountValidator.php)
- [app/Validation/TransactionValidation.php](app/Validation/TransactionValidation.php)

</details>



This page documents the core financial data structure of Firefly III. It explains how transactions and journals are organized, their relationships, and how they implement double-entry bookkeeping principles.

## Double-Entry Bookkeeping Implementation

Firefly III implements double-entry bookkeeping through a multi-level structure:

1.  **TransactionGroup**: A container for one or more journals, often used for "split" transactions where one event affects multiple categories or accounts [app/Models/TransactionGroup.php:28-58]().
2.  **TransactionJournal**: Represents the financial event metadata (e.g., description, date, type) [app/Models/TransactionJournal.php:54-72]().
3.  **Transactions**: The actual ledger entries. Each journal contains at least two transaction records (a debit and a credit) to balance the books [app/Models/Transaction.php:46-63]().

### Code Entity Relationship Diagram

This diagram maps the natural language concepts of "Splits" and "Ledger Entries" to the specific Eloquent models used in the codebase.

```mermaid
classDiagram
    class TransactionGroup {
        +int id
        +string title
        +user() BelongsTo
        +transactionJournals() HasMany
    }
    
    class TransactionJournal {
        +int id
        +string description
        +Carbon date
        +transactionGroup() BelongsTo
        +transactions() HasMany
        +transactionType() BelongsTo
    }
    
    class Transaction {
        +int id
        +string amount
        +bool reconciled
        +account() BelongsTo
        +transactionJournal() BelongsTo
    }
    
    class Account {
        +int id
        +string name
        +accountType() BelongsTo
    }

    TransactionGroup "1" -- "*" TransactionJournal : groups
    TransactionJournal "1" -- "2..*" Transaction : ledger entries
    Transaction "*" -- "1" Account : affects
```
Sources: [app/Models/TransactionGroup.php:28-58](), [app/Models/TransactionJournal.php:199-217](), [app/Models/Transaction.php:86-131](), [app/Models/Account.php:50-157]()

---

## Transaction Lifecycle and Factories

Creating transactions in Firefly III is handled by specialized factories rather than direct model instantiation to ensure the double-entry integrity is maintained.

### Creation Data Flow

The `TransactionJournalFactory` is the primary entry point [app/Factory/TransactionJournalFactory.php:67-151](). It orchestrates the creation of the journal and the associated debit/credit transactions via `TransactionFactory` [app/Factory/TransactionFactory.php:42-172]().

```mermaid
sequenceDiagram
    participant App as Controller/API
    participant TJF as TransactionJournalFactory
    participant TF as TransactionFactory
    participant DB as Database

    App->>TJF: create(array $data)
    TJF->>TJF: createJournal(NullArrayObject $row)
    TJF->>DB: Insert TransactionJournal
    
    Note over TJF, TF: Create Source (Debit)
    TJF->>TF: setAmount(-amount)
    TJF->>TF: create()
    TF->>DB: Insert Transaction (negative)
    
    Note over TJF, TF: Create Destination (Credit)
    TJF->>TF: setAmount(+amount)
    TJF->>TF: create()
    TF->>DB: Insert Transaction (positive)
    
    TJF->>App: Collection of TransactionJournals
```
Sources: [app/Factory/TransactionJournalFactory.php:109-151](), [app/Factory/TransactionJournalFactory.php:194-309](), [app/Factory/TransactionFactory.php:62-100]()

### Key Factory Methods

*   `TransactionJournalFactory::create()`: Handles batch submissions and loops through transaction rows [app/Factory/TransactionJournalFactory.php:109-133]().
*   `TransactionJournalFactory::createJournal()`: Validates accounts, determines transaction types (Withdrawal, Deposit, Transfer), and persists the `TransactionJournal` [app/Factory/TransactionJournalFactory.php:194-309]().
*   `TransactionFactory::create()`: Persists the individual ledger entry and triggers model saving and account updates [app/Factory/TransactionFactory.php:121-172]().

---

## Transaction Types and Account Flow

The flow of money is determined by the transaction type definitions, validated via `AccountValidator` [app/Validation/AccountValidator.php:44-165]() and `JournalServiceTrait` [app/Services/Internal/Support/JournalServiceTrait.php:49-114]().

| Type | Source Account Type | Destination Account Type | Logic Reference |
| :--- | :--- | :--- | :--- |
| **Withdrawal** | Asset Account | Expense Account | [app/Validation/Account/WithdrawalValidation.php:1-50]() |
| **Deposit** | Revenue Account | Asset Account | [app/Validation/Account/DepositValidation.php:1-50]() |
| **Transfer** | Asset Account | Asset Account | [app/Validation/Account/TransferValidation.php:1-50]() |

Sources: [app/Validation/AccountValidator.php:44-165](), [app/Services/Internal/Support/JournalServiceTrait.php:49-114]()

---

## Update and Destroy Lifecycle

Updates and deletions are managed by internal services to handle side effects like updating account balances, links, and associated metadata.

### Update Service (`JournalUpdateService`)
When a transaction is modified (e.g., changing the amount or account), the `JournalUpdateService` performs the following steps:
1.  **Validation**: Checks if accounts are valid for the given transaction type and updates them [app/Services/Internal/Update/JournalUpdateService.php:169-170]().
2.  **Account Update**: Swaps or updates the `account_id` and amounts on the underlying `Transaction` records [app/Services/Internal/Update/JournalUpdateService.php:172-177]().
3.  **Metadata**: Updates associated dates (interest, book, process) and custom fields stored in `TransactionJournalMeta` [app/Services/Internal/Update/JournalUpdateService.php:70-94]().

### Deletion (`JournalDestroyService`)
Deletions are processed via destruction services such as `JournalDestroyService` and `TransactionGroupDestroyService` [app/Repositories/TransactionGroup/TransactionGroupRepository.php:77-82]() which cleanly purge related database relations, audit log entries, and journal links.

Sources: [app/Services/Internal/Update/JournalUpdateService.php:61-177](), [app/Repositories/TransactionGroup/TransactionGroupRepository.php:77-82]()

---

## Transaction Metadata and UI

The UI groups transactions by their `TransactionGroup` to show splits and audit information [app/Http/Controllers/Transaction/ShowController.php:88-165]().

### Metadata Fields
Additional attributes are stored as meta-fields to avoid bloating the main tables:
*   **SEPA Data**: `sepa_cc`, `sepa_ct_id`, `sepa_db` [app/Transformers/TransactionGroupTransformer.php:59-67]().
*   **External Refs**: `external_id`, `bunq_payment_id`, `import_hash_v2` [app/Transformers/TransactionGroupTransformer.php:69-72]().
*   **Dates**: Custom dates like `due_date` or `invoice_date` [app/Transformers/TransactionGroupTransformer.php:78]().

Sources: [app/Transformers/TransactionGroupTransformer.php:46-80](), [app/Http/Controllers/Transaction/ShowController.php:88-165]()

---

# Page: Budgets, Categories, and Tags

# Budgets, Categories, and Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/php-cs-fixer/.php-cs-fixer.php](.ci/php-cs-fixer/.php-cs-fixer.php)
- [.ci/phpcs.sh](.ci/phpcs.sh)
- [app/Api/V1/Controllers/Insight/Income/TagController.php](app/Api/V1/Controllers/Insight/Income/TagController.php)
- [app/Api/V1/Controllers/Insight/Transfer/TagController.php](app/Api/V1/Controllers/Insight/Transfer/TagController.php)
- [app/Api/V1/Controllers/Summary/BasicController.php](app/Api/V1/Controllers/Summary/BasicController.php)
- [app/Helpers/Report/NetWorth.php](app/Helpers/Report/NetWorth.php)
- [app/Helpers/Report/NetWorthInterface.php](app/Helpers/Report/NetWorthInterface.php)
- [app/Http/Controllers/Budget/BudgetLimitController.php](app/Http/Controllers/Budget/BudgetLimitController.php)
- [app/Http/Controllers/Budget/IndexController.php](app/Http/Controllers/Budget/IndexController.php)
- [app/Http/Controllers/Budget/ShowController.php](app/Http/Controllers/Budget/ShowController.php)
- [app/Http/Controllers/Category/IndexController.php](app/Http/Controllers/Category/IndexController.php)
- [app/Http/Controllers/Category/NoCategoryController.php](app/Http/Controllers/Category/NoCategoryController.php)
- [app/Http/Controllers/Category/ShowController.php](app/Http/Controllers/Category/ShowController.php)
- [app/Http/Controllers/Chart/BudgetController.php](app/Http/Controllers/Chart/BudgetController.php)
- [app/Http/Controllers/Json/BoxController.php](app/Http/Controllers/Json/BoxController.php)
- [app/Http/Controllers/Transaction/IndexController.php](app/Http/Controllers/Transaction/IndexController.php)
- [app/Jobs/CreateAutoBudgetLimits.php](app/Jobs/CreateAutoBudgetLimits.php)
- [app/Models/AutoBudget.php](app/Models/AutoBudget.php)
- [app/Models/Configuration.php](app/Models/Configuration.php)
- [app/Models/RecurrenceMeta.php](app/Models/RecurrenceMeta.php)
- [app/Models/RecurrenceRepetition.php](app/Models/RecurrenceRepetition.php)
- [app/Models/RecurrenceTransaction.php](app/Models/RecurrenceTransaction.php)
- [app/Models/RecurrenceTransactionMeta.php](app/Models/RecurrenceTransactionMeta.php)
- [app/Models/TransactionJournalMeta.php](app/Models/TransactionJournalMeta.php)
- [app/Models/Webhook.php](app/Models/Webhook.php)
- [app/Repositories/Budget/AvailableBudgetRepository.php](app/Repositories/Budget/AvailableBudgetRepository.php)
- [app/Repositories/Budget/AvailableBudgetRepositoryInterface.php](app/Repositories/Budget/AvailableBudgetRepositoryInterface.php)
- [app/Repositories/Budget/BudgetLimitRepository.php](app/Repositories/Budget/BudgetLimitRepository.php)
- [app/Repositories/Budget/BudgetLimitRepositoryInterface.php](app/Repositories/Budget/BudgetLimitRepositoryInterface.php)
- [app/Repositories/Budget/NoBudgetRepository.php](app/Repositories/Budget/NoBudgetRepository.php)
- [app/Repositories/Budget/NoBudgetRepositoryInterface.php](app/Repositories/Budget/NoBudgetRepositoryInterface.php)
- [app/Repositories/Budget/OperationsRepository.php](app/Repositories/Budget/OperationsRepository.php)
- [app/Repositories/Budget/OperationsRepositoryInterface.php](app/Repositories/Budget/OperationsRepositoryInterface.php)
- [app/Support/Http/Controllers/AugumentData.php](app/Support/Http/Controllers/AugumentData.php)
- [app/Support/JsonApi/Enrichments/RecurringEnrichment.php](app/Support/JsonApi/Enrichments/RecurringEnrichment.php)
- [app/Support/Report/Summarizer/TransactionSummarizer.php](app/Support/Report/Summarizer/TransactionSummarizer.php)
- [changelog.md](changelog.md)
- [composer.lock](composer.lock)
- [config/firefly.php](config/firefly.php)
- [package-lock.json](package-lock.json)

</details>



This document details the architecture and implementation of the three primary classification and planning systems in Firefly III: Budgets, Categories, and Tags. These systems allow users to organize, allocate, and analyze financial transactions through distinct data models, repositories, and calculation operations.

Sources: [app/Models/TransactionJournal.php:137-145](), [app/Models/Budget.php](), [app/Models/Category.php](), [app/Models/Tag.php]().

## Overview Comparison

The following table summarizes the structural and operational differences between the three entity types:

| Feature | Primary Purpose | Time Relation | Exclusivity | Associated Operations Repository |
|---------|----------------|---------------|-------------|----------------------------------|
| **Budgets** | Planning future spending | Period-based (`BudgetLimit`) | Single budget per transaction (optional) | `OperationsRepositoryInterface` (`[app/Http/Controllers/Chart/BudgetController.php:35-38](), [app/Repositories/Budget/OperationsRepository.php]()`) |
| **Categories** | Classifying purpose / nature | Timeless | Single category per transaction (optional) | Category Operations Repositories |
| **Tags** | Flexible filtering & grouping | Timeless | Multiple tags per transaction (optional) | `TagRepositoryInterface` (`[app/Api/V1/Controllers/Insight/Income/TagController.php:41-52]()`) |

Sources: [app/Models/TransactionJournal.php:137-145](), [app/Http/Controllers/Chart/BudgetController.php:35-38](), [app/Api/V1/Controllers/Insight/Income/TagController.php:41-52]().

## Budgets, BudgetLimits, and AutoBudgets

Budgets help users plan and control expenses across specific time frames. They consist of core `Budget` definitions, timed `BudgetLimit` allocations, and `AutoBudget` automation rules.

### Budget Architecture Diagram

```mermaid
classDiagram
    direction TB
    class "Budget" as BudgetModel {
        +int id
        +string name
        +bool active
        +int order
    }
    
    class "BudgetLimit" as BudgetLimitModel {
        +int id
        +Carbon start_date
        +Carbon end_date
        +string amount
        +int transaction_currency_id
    }
    
    class "AutoBudget" as AutoBudgetModel {
        +int id
        +int auto_budget_type
        +string amount
        +string period
    }

    class "AvailableBudget" as AvailableBudgetModel {
        +int id
        +string amount
        +Carbon start_date
        +Carbon end_date
    }
    
    BudgetModel "1" -- "*" BudgetLimitModel : has
    BudgetModel "1" -- "0..1" AutoBudgetModel : may have
    BudgetModel "1" -- "*" AvailableBudgetModel : allocates
```
Sources: [app/Models/Budget.php](), [app/Models/BudgetLimit.php](), [app/Models/AutoBudget.php](), [app/Models/AvailableBudget.php]().

### Budget Limits and Spending Calculations

Budget limits (`BudgetLimit`) assign monetary caps to a `Budget` for a defined duration. The `BudgetLimitController` and `IndexController` utilize `BudgetLimitRepositoryInterface` and `OperationsRepositoryInterface` to compute totals and store currency-aware allocations (`[app/Http/Controllers/Budget/IndexController.php:119-128]()`, `[app/Http/Controllers/Budget/BudgetLimitController.php:140-182]()`).

- **Currency Handling**: Spending calculations aggregate expenses per currency and convert amounts into primary currency equivalents where requested (`[app/Http/Controllers/Chart/BudgetController.php:108-137]()`).
- **Sanity Checks & Storage**: When storing limits via `BudgetLimitController::store`, negative numbers are inverted, integers are capped against `2_147_483_647`, and zero amounts trigger limit destruction (`[app/Http/Controllers/Budget/BudgetLimitController.php:167-180]()`).

Sources: [app/Http/Controllers/Budget/IndexController.php:119-128](), [app/Http/Controllers/Budget/BudgetLimitController.php:140-182](), [app/Http/Controllers/Chart/BudgetController.php:108-137]().

### Auto-Budget Types

Automatic budget limits are generated via the `CreateAutoBudgetLimits` job (`[app/Jobs/CreateAutoBudgetLimits.php:48-173]()`). Firefly III evaluates `AutoBudget` records against `AutoBudgetType` definitions:
1. **Reset**: Re-applies a fixed base amount for each new period.
2. **Rollover**: Adds leftover unspent funds from the prior period into the new limit (`[app/Jobs/CreateAutoBudgetLimits.php:150-158]()`).
3. **Adjusted**: Recalculates limits factoring in previous overspending or underspending (`[app/Jobs/CreateAutoBudgetLimits.php:159-168]()`).

Sources: [app/Jobs/CreateAutoBudgetLimits.php:48-173](), [app/Enums/AutoBudgetType.php]().

Sources for Budgets section: [app/Models/Budget.php](), [app/Http/Controllers/Budget/IndexController.php:119-128](), [app/Http/Controllers/Budget/BudgetLimitController.php:140-182](), [app/Http/Controllers/Chart/BudgetController.php:108-137](), [app/Jobs/CreateAutoBudgetLimits.php:48-173]().

## Categories and Operations Repositories

Categories classify transactions by purpose or nature across all transaction types. 

- **Controllers & Repositories**: The category subsystem interacts through `CategoryRepositoryInterface`, `NoCategoryController`, and insights controllers (`[app/Api/V1/Controllers/Insight/Income/TagController.php:71-75]()`).
- **Spending Aggregation**: `OperationsRepositoryInterface` provides methods (`sumExpenses`, `sumIncome`) to aggregate journal sets by category and currency (`[app/Support/Http/Controllers/AugumentData.php:153-172]()`).

```mermaid
sequenceDiagram
    participant C as CategoryController
    participant R as CategoryRepositoryInterface
    participant O as OperationsRepositoryInterface
    
    C->>R: getCategories()
    R-->>C: Collection of Category models
    C->>O: sumExpenses(start, end, null, collection)
    O-->>C: Array of currency sums
    C-->>C: Build chart payload
```
Sources: [app/Support/Http/Controllers/AugumentData.php:153-172](), [app/Api/V1/Controllers/Insight/Income/TagController.php:71-75]().

Sources for Categories section: [app/Models/Category.php](), [app/Support/Http/Controllers/AugumentData.php:153-172](), [app/Api/V1/Controllers/Insight/Income/TagController.php:71-75]().

## Tags and Tag Operations

Tags offer flexible multi-labeling for transaction journals, supporting supplementary metadata such as geographical locations, specific dates, and file attachments.

- **Tag Repositories & Insights**: `TagRepositoryInterface` handles autocomplete (`tagStartsWith`), associations, and journal retrieval (`[app/Api/V1/Controllers/Insight/Income/TagController.php:41-55]()`, `[app/Api/V1/Controllers/Insight/Transfer/TagController.php:41-56]()`).
- **Group Collectors**: Insight endpoints utilize `GroupCollectorInterface` to filter transaction collections by tag sets and compute differences via `bcadd` and `Steam::positive()` (`[app/Api/V1/Controllers/Insight/Income/TagController.php:123-149]()`).

Sources: [app/Models/Tag.php](), [app/Api/V1/Controllers/Insight/Income/TagController.php:41-149](), [app/Api/V1/Controllers/Insight/Transfer/TagController.php:41-124]().

## Integration and Data Flow

The following diagram bridges natural language financial concepts to their concrete code entities (`TransactionJournal`, repository interfaces, and collectors) during filtering and metric calculations.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        B["BudgetPlan"]
        C["ExpenseCategory"]
        T["CustomTag"]
    end

    subgraph "CodeEntitySpace"
        TJ["TransactionJournal"]
        BR["BudgetRepositoryInterface"]
        CR["CategoryRepositoryInterface"]
        TR["TagRepositoryInterface"]
        GC["GroupCollectorInterface"]
    end

    B -->|Associated via limit| BR
    C -->|Linked via FK| CR
    T -->|Linked via pivot| TR

    BR --> GC
    CR --> GC
    TR --> GC
    GC --> TJ
```
Sources: [app/Models/TransactionJournal.php:137-145](), [app/Api/V1/Controllers/Insight/Income/TagController.php:71-75](), [app/Http/Controllers/Chart/BudgetController.php:35-38]().

---

# Page: Currencies, Exchange Rates and Amount Handling

# Currencies, Exchange Rates and Amount Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Chart/AccountController.php](app/Http/Controllers/Chart/AccountController.php)
- [app/Http/Controllers/Chart/BillController.php](app/Http/Controllers/Chart/BillController.php)
- [app/Http/Controllers/Chart/PiggyBankController.php](app/Http/Controllers/Chart/PiggyBankController.php)
- [app/Http/Controllers/Chart/ReportController.php](app/Http/Controllers/Chart/ReportController.php)
- [app/Http/Controllers/JavascriptController.php](app/Http/Controllers/JavascriptController.php)
- [app/Jobs/DownloadExchangeRates.php](app/Jobs/DownloadExchangeRates.php)
- [app/Models/AvailableBudget.php](app/Models/AvailableBudget.php)
- [app/Models/CurrencyExchangeRate.php](app/Models/CurrencyExchangeRate.php)
- [app/Models/InvitedUser.php](app/Models/InvitedUser.php)
- [app/Models/Recurrence.php](app/Models/Recurrence.php)
- [app/Repositories/Account/AccountTasker.php](app/Repositories/Account/AccountTasker.php)
- [app/Repositories/Account/AccountTaskerInterface.php](app/Repositories/Account/AccountTaskerInterface.php)
- [app/Repositories/Currency/CurrencyRepository.php](app/Repositories/Currency/CurrencyRepository.php)
- [app/Repositories/Currency/CurrencyRepositoryInterface.php](app/Repositories/Currency/CurrencyRepositoryInterface.php)
- [app/Support/Amount.php](app/Support/Amount.php)
- [app/Support/Http/Api/ExchangeRateConverter.php](app/Support/Http/Api/ExchangeRateConverter.php)
- [app/Support/Http/Controllers/ChartGeneration.php](app/Support/Http/Controllers/ChartGeneration.php)
- [app/Support/Steam.php](app/Support/Steam.php)

</details>



## Purpose and Scope
This section covers Firefly III's multi-currency subsystem, precise financial calculation engine, exchange rate conversion architecture, and localized currency formatting. Firefly III natively supports tracking transactions in arbitrary foreign currencies while maintaining user-level reports in a chosen primary currency. Arbitrary-precision arithmetic via `bcmath` is used across all calculation layers to prevent floating-point rounding errors.

---

## 1. Multi-Currency Data Model and Repositories

Firefly III models currencies through the `TransactionCurrency` model and tracks historical daily rates using the `CurrencyExchangeRate` model. Currencies are managed via the `CurrencyRepository` class, which implements `CurrencyRepositoryInterface`.

Each user group maintains its own set of active currencies and a designated default/primary currency. The repository checks whether a currency is in active use across transaction journals, account metadata, bills, recurring transactions, budget limits, and available budgets before allowing deletion or disabling [app/Repositories/Currency/CurrencyRepository.php:63-180]().

```mermaid
graph TD
    subgraph "Model Layer"
        TC[TransactionCurrency]
        CER[CurrencyExchangeRate]
    end

    subgraph "Repository Layer"
        CRI[CurrencyRepositoryInterface]
        CR[CurrencyRepository]
    end

    CR -. implements .- CRI
    TC -->|hasMany| CER
    CR -->|queries| TC
    CR -->|manages| CER

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Currency data model and repository binding.*

**Sources:**
- `app/Repositories/Currency/CurrencyRepository.php`
- `app/Repositories/Currency/CurrencyRepositoryInterface.php`

---

## 2. Primary Currency Conversion (`pc_` Fields)

When users enable primary currency conversion (`convert_to_primary`), analytical features and charts compute values relative to the user's primary currency. The `Amount` helper class evaluates the user's preference through `Amount::convertToPrimary()` [app/Support/Amount.php:115-143]().

Balance aggregation logic in `Steam::accountsBalancesOptimized()` handles dual-currency computations [app/Support/Steam.php:72-153](). For each account, the system aggregates transaction amounts grouped by currency code and computes both native balances (`balance`) and converted primary currency balances (`pc_balance`) using `ExchangeRateConverter`:

```mermaid
graph TD
    subgraph "Call Site"
        AC[AccountController::expenseAccounts]
    end

    subgraph "Support / Aggregation"
        S[Steam::accountsBalancesOptimized]
        ERC[ExchangeRateConverter::convert]
    end

    subgraph "Storage"
        DB[(MySQL Database)]
    end

    AC -->|invokes| S
    S -->|queries sums| DB
    S -->|converts via| ERC
    ERC -->|fetches rate| DB

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Primary currency conversion data flow during balance aggregation.*

**Sources:**
- `app/Support/Steam.php`
- `app/Support/Amount.php`
- `app/Http/Controllers/Chart/AccountController.php`

---

## 3. ExchangeRateConverter and Fallback Logic

The `ExchangeRateConverter` class handles currency conversion across arbitrary date points and currency pairs [app/Support/Http/Api/ExchangeRateConverter.php:42-114](). 

### Conversion Workflow
1. **Disabled Check:** If exchange rates are disabled globally or locally (`ExchangeRateConverter::enabled()`), the converter returns the input amount unchanged [app/Support/Http/Api/ExchangeRateConverter.php:63-67]().
2. **Identity Check:** If the source currency ID equals the target currency ID, a multiplier of `1` is returned [app/Support/Http/Api/ExchangeRateConverter.php:88-92]().
3. **Triangulation via EUR Pivot:** If direct rates between source and target are missing, `ExchangeRateConverter` calculates rates through the EUR pivot currency using `ExchangeRateConverter::getEuroRate()` [app/Support/Http/Api/ExchangeRateConverter.php:142-172]().
4. **Configuration Backup:** If no database rate exists, the system checks backup rates defined in configuration files (`cer.rates.<CODE>`) [app/Support/Http/Api/ExchangeRateConverter.php:161-168]().

**Sources:**
- `app/Support/Http/Api/ExchangeRateConverter.php`

---

## 4. Exchange-Rate Download Job

The `DownloadExchangeRates` job fetches weekly exchange rates from a remote endpoint using Guzzle HTTP [app/Jobs/DownloadExchangeRates.php:50-144]().

- **Queue Execution:** Implements Laravel's `ShouldQueue` contract, allowing background scheduling [app/Jobs/DownloadExchangeRates.php:50-55]().
- **Data Ingestion:** Iterates through all system currencies (`CurrencyRepositoryInterface::get()`), sending HTTP requests for the given year and ISO week [app/Jobs/DownloadExchangeRates.php:84-118]().
- **Persistence:** Decodes incoming JSON payloads and stores valid rates via `CurrencyRepositoryInterface::setExchangeRate()` [app/Jobs/DownloadExchangeRates.php:132-184]().

**Sources:**
- `app/Jobs/DownloadExchangeRates.php`

---

## 5. `bcmath` Precision and Amount Formatting

Because standard floating-point arithmetic introduces rounding discrepancies in financial systems, Firefly III executes all mathematical operations (`bcmul`, `bcadd`, `bcsub`, `bcdiv`, `bcround`) using PHP's `bcmath` extension.

### Amount Formatting
The `Amount` support class controls flat-rate string formatting and HTML colorization (`formatFlat`, `formatAnything`) [app/Support/Amount.php:151-189](). 

- **Decimal Place Control:** Uses the target currency's configured `decimal_places` attribute [app/Support/Amount.php:153]().
- **NumberFormatter Integration:** Combines `NumberFormatter::CURRENCY` with localized settings to output properly formatted currency strings [app/Support/Amount.php:176-180]().
- **CSS Class Injection:** Automatically injects `.text-success` / `.money-positive` or `.text-danger` / `.money-negative` classes based on positive or negative bccomp evaluations [app/Support/Amount.php:182-189]().

**Sources:**
- `app/Support/Amount.php`
- `app/Http/Controllers/JavascriptController.php`

---

# Page: User Interface and Navigation

# User Interface and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Listeners/Model/TransactionGroup/StoresAuditLogEntry.php](app/Listeners/Model/TransactionGroup/StoresAuditLogEntry.php)
- [app/View/Components/Lists/Accounts.php](app/View/Components/Lists/Accounts.php)
- [app/View/Components/Lists/Subscriptions.php](app/View/Components/Lists/Subscriptions.php)
- [package.json](package.json)
- [public/v1/js/ff/accounts/reconcile.js](public/v1/js/ff/accounts/reconcile.js)
- [public/v1/js/ff/index.js](public/v1/js/ff/index.js)
- [public/v1/js/ff/piggy-banks/index.js](public/v1/js/ff/piggy-banks/index.js)
- [public/v1/js/ff/rules/index.js](public/v1/js/ff/rules/index.js)
- [resources/assets/v3/js/api/model/account/put.js](resources/assets/v3/js/api/model/account/put.js)
- [resources/assets/v3/js/boot/bootstrap.js](resources/assets/v3/js/boot/bootstrap.js)
- [resources/assets/v3/js/pages/dashboard/boxes.js](resources/assets/v3/js/pages/dashboard/boxes.js)
- [resources/assets/v3/js/pages/dashboard/dashboard.js](resources/assets/v3/js/pages/dashboard/dashboard.js)
- [resources/assets/v3/js/pages/shared/dates.js](resources/assets/v3/js/pages/shared/dates.js)
- [resources/assets/v3/js/pages/webhooks/edit.js](resources/assets/v3/js/pages/webhooks/edit.js)
- [resources/assets/v3/js/pages/webhooks/index.js](resources/assets/v3/js/pages/webhooks/index.js)
- [resources/assets/v3/js/shared/draw-chart.js](resources/assets/v3/js/shared/draw-chart.js)
- [resources/assets/v3/js/support/get-viewrange.js](resources/assets/v3/js/support/get-viewrange.js)
- [resources/assets/v3/sass/app.scss](resources/assets/v3/sass/app.scss)
- [resources/views/bills/index.blade.php](resources/views/bills/index.blade.php)
- [resources/views/budgets/index.blade.php](resources/views/budgets/index.blade.php)
- [resources/views/components/dashboard/boxes.blade.php](resources/views/components/dashboard/boxes.blade.php)
- [resources/views/components/lists/accounts.blade.php](resources/views/components/lists/accounts.blade.php)
- [resources/views/components/lists/categories.blade.php](resources/views/components/lists/categories.blade.php)
- [resources/views/components/lists/periods.blade.php](resources/views/components/lists/periods.blade.php)
- [resources/views/components/lists/piggy-banks.blade.php](resources/views/components/lists/piggy-banks.blade.php)
- [resources/views/components/lists/subscriptions.blade.php](resources/views/components/lists/subscriptions.blade.php)
- [resources/views/currencies/index.blade.php](resources/views/currencies/index.blade.php)
- [resources/views/index.blade.php](resources/views/index.blade.php)
- [resources/views/layout/v3/session.blade.php](resources/views/layout/v3/session.blade.php)
- [resources/views/piggy-banks/index.blade.php](resources/views/piggy-banks/index.blade.php)
- [resources/views/recurring/index.blade.php](resources/views/recurring/index.blade.php)
- [resources/views/rules/index.blade.php](resources/views/rules/index.blade.php)
- [resources/views/webhooks/index.blade.php](resources/views/webhooks/index.blade.php)

</details>



This document provides a high-level overview of Firefly III's user interface architecture, layout structure, navigation system, view components, and front-end asset pipeline. Firefly III leverages modern Laravel Blade templates combined with AdminLTE 4, Bootstrap 5, Alpine.js, and a Vite-managed asset pipeline.

For deep technical details on specific UI areas, consult the following child pages:
- [Dashboard and Reports](#3.1) — Covers dashboard summary boxes, chart generation via Chart.js, report controllers, and report generators (standard, budget, category, tag, audit).
- [Account Management](#3.2) — Covers account index/show/create/edit views and controllers, reconciliation flows, and period overviews.
- [Transaction Management](#3.3) — Covers transaction creation, editing, splitting, bulk editing, conversion, and linking, including JavaScript form logic for split transactions.
- [Forms, View Components and Front-end Assets](#3.4) — Covers form helpers (`ExpandedForm`, `FormSupport`), Blade view components, the v3 Vite asset pipeline, and legacy public/v1 JavaScript.

---

## 1. Interface Architecture and Blade Layouts

Firefly III uses Laravel Blade templates to render server-driven HTML layouts integrated with client-side interactivity via Alpine.js. The primary authenticated session layout is `resources/views/layout/v3/session.blade.php`, which sets up the HTML skeleton, color scheme initialization, accessibility meta tags, and Vite asset loading [resources/views/layout/v3/session.blade.php:1-73]().

```mermaid
graph TD
    subgraph "View Layer [Blade & Alpine.js]"
        Browser["Web Browser"]
        SessionLayout["layout/v3/session.blade.php"]
        IndexView["index.blade.php"]
    end
    
    subgraph "Asset Pipeline [Vite]"
        SassApp["sass/app.scss"]
        BootstrapJS["bootstrap.js"]
    end
    
    subgraph "Components"
        Boxes["x-dashboard.boxes"]
        GroupsTiny["x-lists.groups-tiny"]
    end
    
    Browser --> SessionLayout
    SessionLayout --> IndexView
    SessionLayout --> SassApp
    IndexView --> Boxes
    IndexView --> GroupsTiny
```

Sources:
- [resources/views/layout/v3/session.blade.php:1-81]()
- [resources/views/index.blade.php:1-10]()

---

## 2. Front-End Asset Pipeline and Build

The front-end build system is structured around Vite with a workspace located under `resources/assets/v3` [package.json:5-7](). Styling is handled via Sass (`resources/assets/v3/sass/app.scss`), integrating Bootstrap 5 and AdminLTE styling rules alongside custom dark/light mode rules [resources/assets/v3/sass/app.scss:21-51]().

JavaScript execution is bootstrapped through `resources/assets/v3/js/boot/bootstrap.js`, which registers Alpine.js (CSP variant), Axios, and i18next translations, and initializes Shepherd.js tours [resources/assets/v3/js/boot/bootstrap.js:21-96](). Charts are dynamically rendered using Chart.js with annotation plugins via `resources/assets/v3/js/shared/draw-chart.js` [resources/assets/v3/js/shared/draw-chart.js:21-27]().

```mermaid
graph TB
    subgraph "Asset Pipeline"
        ViteConfig["Vite Workspace resources/assets/v3"]
        Sass["sass/app.scss"]
        BootstrapJS["boot/bootstrap.js"]
    end
    
    subgraph "Libraries & Frameworks"
        Alpine["@alpinejs/csp"]
        ChartJS["Chart.js / draw-chart.js"]
        AdminLTE["AdminLTE 4 / Bootstrap 5"]
    end
    
    ViteConfig --> Sass
    ViteConfig --> BootstrapJS
    BootstrapJS --> Alpine
    BootstrapJS --> ChartJS
    Sass --> AdminLTE
```

Sources:
- [package.json:5-7]()
- [resources/assets/v3/sass/app.scss:21-51]()
- [resources/assets/v3/js/boot/bootstrap.js:21-36]()
- [resources/assets/v3/js/shared/draw-chart.js:21-27]()

---

## 3. Navigation and Date Range System

Navigation state and global date filters are managed via Alpine.js components (such as `dates.js`) combined with a reactive client-side store (`store.js`) and server-side session persistence. The date range picker component allows users to switch between predefined ranges (e.g., last 7 days, month-to-date, year-to-date) or custom ranges.

```mermaid
sequenceDiagram
    participant User
    participant AlpineDates as dates.js
    participant Store as window.store
    participant API as Backend Summary API
    
    User->>AlpineDates: Selects Date Range / Period
    AlpineDates->>Store: set("start", newStart), set("end", newEnd)
    Store->>AlpineDates: Trigger observe("start") / observe("end")
    AlpineDates->>API: Fetch updated summary / box data
    API-->>AlpineDates: Return JSON metrics
    AlpineDates->>User: Re-render UI components & charts
```

Sources:
- [resources/assets/v3/js/boot/bootstrap.js:37-68]()
- [resources/assets/v3/js/pages/shared/dates.js:26-100]()
- [resources/assets/v3/js/pages/dashboard/boxes.js:40-84]()

---

## 4. View Components and Localization

Firefly III implements a rich library of Blade view components (e.g., `<x-dashboard.boxes>`, `<x-lists.groups-tiny>`, `<x-layout.range>`) that encapsulate repeated UI structures. Localization strings are loaded asynchronously or via i18next on the client side, pulling translations from resource catalogs to support multi-language interfaces.

For details on component implementation and helper classes, see [Forms, View Components and Front-end Assets](#3.4).

Sources:
- [resources/views/layout/v3/session.blade.php:121-124]()
- [resources/views/index.blade.php:5-10]()
- [resources/assets/v3/js/boot/bootstrap.js:34-88]()

---

## 5. Child Pages Reference

- [Dashboard and Reports](#3.1)
- [Account Management](#3.2)
- [Transaction Management](#3.3)
- [Forms, View Components and Front-end Assets](#3.4)

---

# Page: Dashboard and Reports

# Dashboard and Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Generator/Chart/Basic/ChartJsGenerator.php](app/Generator/Chart/Basic/ChartJsGenerator.php)
- [app/Generator/Chart/Basic/GeneratorInterface.php](app/Generator/Chart/Basic/GeneratorInterface.php)
- [app/Generator/Report/Account/MonthReportGenerator.php](app/Generator/Report/Account/MonthReportGenerator.php)
- [app/Generator/Report/Audit/MonthReportGenerator.php](app/Generator/Report/Audit/MonthReportGenerator.php)
- [app/Generator/Report/Budget/MonthReportGenerator.php](app/Generator/Report/Budget/MonthReportGenerator.php)
- [app/Generator/Report/Category/MonthReportGenerator.php](app/Generator/Report/Category/MonthReportGenerator.php)
- [app/Generator/Report/ReportGeneratorInterface.php](app/Generator/Report/ReportGeneratorInterface.php)
- [app/Generator/Report/Standard/MonthReportGenerator.php](app/Generator/Report/Standard/MonthReportGenerator.php)
- [app/Generator/Report/Standard/MultiYearReportGenerator.php](app/Generator/Report/Standard/MultiYearReportGenerator.php)
- [app/Generator/Report/Standard/YearReportGenerator.php](app/Generator/Report/Standard/YearReportGenerator.php)
- [app/Generator/Report/Tag/MonthReportGenerator.php](app/Generator/Report/Tag/MonthReportGenerator.php)
- [app/Helpers/Report/PopupReport.php](app/Helpers/Report/PopupReport.php)
- [app/Helpers/Report/PopupReportInterface.php](app/Helpers/Report/PopupReportInterface.php)
- [app/Helpers/Report/ReportHelper.php](app/Helpers/Report/ReportHelper.php)
- [app/Helpers/Report/ReportHelperInterface.php](app/Helpers/Report/ReportHelperInterface.php)
- [app/Http/Controllers/Chart/BudgetReportController.php](app/Http/Controllers/Chart/BudgetReportController.php)
- [app/Http/Controllers/Chart/CategoryReportController.php](app/Http/Controllers/Chart/CategoryReportController.php)
- [app/Http/Controllers/Chart/ExpenseReportController.php](app/Http/Controllers/Chart/ExpenseReportController.php)
- [app/Http/Controllers/Chart/TagReportController.php](app/Http/Controllers/Chart/TagReportController.php)
- [app/Http/Controllers/Chart/TransactionController.php](app/Http/Controllers/Chart/TransactionController.php)
- [app/Http/Controllers/Popup/ReportController.php](app/Http/Controllers/Popup/ReportController.php)
- [app/Http/Controllers/Report/AccountController.php](app/Http/Controllers/Report/AccountController.php)
- [app/Http/Controllers/Report/BalanceController.php](app/Http/Controllers/Report/BalanceController.php)
- [app/Http/Controllers/Report/BillController.php](app/Http/Controllers/Report/BillController.php)
- [app/Http/Controllers/Report/BudgetController.php](app/Http/Controllers/Report/BudgetController.php)
- [app/Http/Controllers/Report/CategoryController.php](app/Http/Controllers/Report/CategoryController.php)
- [app/Http/Controllers/Report/DoubleController.php](app/Http/Controllers/Report/DoubleController.php)
- [app/Http/Controllers/Report/OperationsController.php](app/Http/Controllers/Report/OperationsController.php)
- [app/Http/Controllers/Report/TagController.php](app/Http/Controllers/Report/TagController.php)
- [app/Http/Controllers/ReportController.php](app/Http/Controllers/ReportController.php)
- [app/Http/Controllers/Rule/CreateController.php](app/Http/Controllers/Rule/CreateController.php)
- [app/Http/Controllers/Rule/EditController.php](app/Http/Controllers/Rule/EditController.php)
- [app/Http/Controllers/Rule/IndexController.php](app/Http/Controllers/Rule/IndexController.php)
- [app/Http/Requests/ReportFormRequest.php](app/Http/Requests/ReportFormRequest.php)
- [app/Repositories/Tag/OperationsRepository.php](app/Repositories/Tag/OperationsRepository.php)
- [app/Support/Http/Controllers/CreateStuff.php](app/Support/Http/Controllers/CreateStuff.php)
- [app/Support/Http/Controllers/DateCalculation.php](app/Support/Http/Controllers/DateCalculation.php)
- [app/Support/Http/Controllers/GetConfigurationData.php](app/Support/Http/Controllers/GetConfigurationData.php)
- [app/Support/Http/Controllers/ModelInformation.php](app/Support/Http/Controllers/ModelInformation.php)
- [app/Support/Http/Controllers/RenderPartialViews.php](app/Support/Http/Controllers/RenderPartialViews.php)
- [app/Support/Http/Controllers/RequestInformation.php](app/Support/Http/Controllers/RequestInformation.php)
- [app/Support/Http/Controllers/ResolvesJournalAmountAndCurrency.php](app/Support/Http/Controllers/ResolvesJournalAmountAndCurrency.php)
- [app/Support/Http/Controllers/RuleManagement.php](app/Support/Http/Controllers/RuleManagement.php)
- [app/Support/Http/Controllers/TransactionCalculation.php](app/Support/Http/Controllers/TransactionCalculation.php)
- [app/Support/Http/Controllers/UserNavigation.php](app/Support/Http/Controllers/UserNavigation.php)
- [app/Support/Report/Budget/BudgetReportGenerator.php](app/Support/Report/Budget/BudgetReportGenerator.php)
- [public/v1/js/ff/transactions/index.js](public/v1/js/ff/transactions/index.js)

</details>



This page covers the dashboard and reporting architecture in Firefly III, detailing how financial data is visualized, how charts are generated via `ChartJsGenerator` and `Steam`, how report controllers orchestrate views, and how the report generator architecture (`Standard`, `Budget`, `Category`, `Tag`, `Audit`) produces detailed breakdowns.

---

## Overview of Dashboard and Reports System

Firefly III separates high-level dashboard summaries from deeply analytical reports. The dashboard provides asynchronous widgets driven by chart controllers, while the reporting module uses a factory pattern to instantiate specific report generators (`ReportGeneratorFactory`) called by `ReportController`.

```mermaid
flowchart TD
    User["User"]
    ReportCtrl["FireflyIII\Http\Controllers\ReportController"]
    PopupCtrl["FireflyIII\Http\Controllers\Popup\ReportController"]
    ChartCtrl["FireflyIII\Http\Controllers\Chart\CategoryReportController"]
    
    Factory["FireflyIII\Generator\Report\ReportGeneratorFactory"]
    CatGen["FireflyIII\Generator\Report\Category\MonthReportGenerator"]
    AuditGen["FireflyIII\Generator\Report\Audit\MonthReportGenerator"]
    ChartGen["FireflyIII\Generator\Chart\Basic\ChartJsGenerator"]
    
    User -->|Views / Reports| ReportCtrl
    User -->|Popup Details| PopupCtrl
    User -->|Async Charts| ChartCtrl
    
    ReportCtrl -->|reportGenerator()| Factory
    Factory --> CatGen
    Factory --> AuditGen
    
    ChartCtrl -->|multiCurrencyPieChart()| ChartGen
    PopupCtrl -->|RenderPartialViews| PopupHelper["FireflyIII\Helpers\Report\PopupReportInterface"]
```

Sources: [app/Http/Controllers/ReportController.php:49-183](), [app/Http/Controllers/Popup/ReportController.php:35-63](), [app/Http/Controllers/Chart/CategoryReportController.php:43-65](), [app/Generator/Chart/Basic/ChartJsGenerator.php:33-184]()

---

## Dashboard Interface and Components

The dashboard serves as the landing page after authentication, displaying accounts, recent transaction groups, budget statuses, bills, and category breakdowns. Each component asynchronously loads its data through dedicated chart controllers (e.g., namespace `FireflyIII\Http\Controllers\Chart`).

Sources: [app/Http/Controllers/Chart/CategoryReportController.php:43-65]()

---

## Report Generation Architecture and Controllers

The main routing and orchestration for reports are handled by `ReportController`, which validates date boundaries and dispatches requests to report generators via `ReportGeneratorFactory`.

### Report Controller Routing

`ReportController` manages several report types, each delegating to a specific generator implementation:
* `auditReport()`: Generates an audit trail of transactions and balances per account [app/Http/Controllers/ReportController.php:81-99]().
* `budgetReport()`: Generates spending vs budget limit analyses [app/Http/Controllers/ReportController.php:108-127]().
* `categoryReport()`: Summarizes income and expenses categorized by `Category` models [app/Http/Controllers/ReportController.php:136-155]().
* `defaultReport()`: Dispatches the `Standard` report generator [app/Http/Controllers/ReportController.php:164-183]().

```mermaid
sequenceDiagram
    participant RC as FireflyIII\Http\Controllers\ReportController
    participant RGF as FireflyIII\Generator\Report\ReportGeneratorFactory
    participant Gen as FireflyIII\Generator\Report\ReportGeneratorInterface
    
    RC->>RC: auditReport() / budgetReport() / categoryReport() / defaultReport()
    RC->>RGF: reportGenerator($type, $start, $end)
    RGF-->>Gen: Instantiate specific generator (e.g., Audit\MonthReportGenerator)
    RC->>Gen: setAccounts($accounts) / setBudgets($budgets) / setCategories($categories)
    RC->>Gen: generate()
    Gen-->>RC: HTML string view result
```

Sources: [app/Http/Controllers/ReportController.php:81-183]()

### Specialized Sub-Controllers

Domain-specific report calculations are implemented in sub-controllers such as `FireflyIII\Http\Controllers\Report\BudgetController` and `FireflyIII\Http\Controllers\Report\CategoryController`. These controllers provide calculations like `accountPerBudget()` and `accounts()` sums for partial views [app/Http/Controllers/Report/BudgetController.php:71-133](), as well as category-to-account matrices (`accountPerCategory()`) [app/Http/Controllers/Report/CategoryController.php:70-147]().

Sources: [app/Http/Controllers/Report/BudgetController.php:45-133](), [app/Http/Controllers/Report/CategoryController.php:46-147]()

---

## Chart Generation System (`ChartJsGenerator` and `Steam`)

Chart data serialization is centralized in `FireflyIII\Generator\Chart\Basic\ChartJsGenerator`, which implements `FireflyIII\Generator\Chart\Basic\GeneratorInterface`.

### Key Chart Generation Methods

| Method | Purpose | Implementation Class & Details |
| :--- | :--- | :--- |
| `multiCurrencyPieChart(array $data)` | Formats grouped multi-currency entries into a Chart.js dataset with color mapping and sorting | `ChartJsGenerator::multiCurrencyPieChart` [app/Generator/Chart/Basic/ChartJsGenerator.php:40-64]() |
| `multiSet(array $data, array $labels)` | Creates multi-dataset line/bar charts with custom axes and background colors | `ChartJsGenerator::multiSet` [app/Generator/Chart/Basic/ChartJsGenerator.php:96-137]() |
| `pieChart(array $data)` | Sorts and builds single-currency pie chart datasets using `ChartColour` | `ChartJsGenerator::pieChart` [app/Generator/Chart/Basic/ChartJsGenerator.php:144-169]() |
| `singleSet(string $setLabel, array $data)` | Wraps single data arrays into Chart.js compatible formats | `ChartJsGenerator::singleSet` [app/Generator/Chart/Basic/ChartJsGenerator.php:176-183]() |

Sources: [app/Generator/Chart/Basic/ChartJsGenerator.php:33-184]()

```mermaid
flowchart TD
    ChartCtrl["FireflyIII\Http\Controllers\Chart\CategoryReportController"]
    OpsRepo["FireflyIII\Repositories\Category\OperationsRepositoryInterface"]
    Generator["FireflyIII\Generator\Chart\Basic\ChartJsGenerator"]
    
    ChartCtrl -->|listExpenses()| OpsRepo
    OpsRepo -->|Raw Journal Data| ChartCtrl
    ChartCtrl -->|multiCurrencyPieChart($result)| Generator
    Generator -->|Chart.js JSON Array| ChartCtrl
```

Sources: [app/Http/Controllers/Chart/CategoryReportController.php:43-93](), [app/Generator/Chart/Basic/ChartJsGenerator.php:40-64]()

---

## Specialized Reports and Helpers

### Report Helper (`ReportHelper`)

The `FireflyIII\Helpers\Report\ReportHelper` class provides utilities such as `getBillReport()` (which cross-references expected bill payment dates via `BillRepositoryInterface` and `GroupCollectorInterface` spending instances) and `listOfMonths()` (which generates fiscal/calendar month breakdown ranges) [app/Helpers/Report/ReportHelper.php:38-140]().

Sources: [app/Helpers/Report/ReportHelper.php:38-140]()

### Popup Reports and Partial Views

Interactive modal views on reports and dashboards are handled by `FireflyIII\Http\Controllers\Popup\ReportController` [app/Http/Controllers/Popup/ReportController.php:35-63]() in combination with the `FireflyIII\Support\Http\Controllers\RenderPartialViews` trait. This trait resolves attributes (such as `budgetId`, `accountId`, or `categoryId`) and uses `PopupReportInterface` to fetch matching journal subsets for partial view rendering (`budgetSpentAmount`, `categoryEntry`, `budgetEntry`) [app/Support/Http/Controllers/RenderPartialViews.php:47-164]().

Sources: [app/Http/Controllers/Popup/ReportController.php:35-63](), [app/Support/Http/Controllers/RenderPartialViews.php:47-164]()

---

# Page: Account Management

# Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Models/Account/ShowController.php](app/Api/V1/Controllers/Models/Account/ShowController.php)
- [app/Http/Controllers/Account/CreateController.php](app/Http/Controllers/Account/CreateController.php)
- [app/Http/Controllers/Account/EditController.php](app/Http/Controllers/Account/EditController.php)
- [app/Http/Controllers/Account/IndexController.php](app/Http/Controllers/Account/IndexController.php)
- [app/Http/Controllers/Account/ReconcileController.php](app/Http/Controllers/Account/ReconcileController.php)
- [app/Http/Controllers/Account/ShowController.php](app/Http/Controllers/Account/ShowController.php)
- [app/Http/Controllers/Budget/CreateController.php](app/Http/Controllers/Budget/CreateController.php)
- [app/Http/Controllers/Budget/EditController.php](app/Http/Controllers/Budget/EditController.php)
- [app/Http/Controllers/Category/CreateController.php](app/Http/Controllers/Category/CreateController.php)
- [app/Http/Controllers/Category/EditController.php](app/Http/Controllers/Category/EditController.php)
- [app/Http/Controllers/Json/ReconcileController.php](app/Http/Controllers/Json/ReconcileController.php)
- [app/Http/Controllers/Transaction/BulkController.php](app/Http/Controllers/Transaction/BulkController.php)
- [app/Http/Controllers/Transaction/ConvertController.php](app/Http/Controllers/Transaction/ConvertController.php)
- [app/Http/Controllers/Transaction/MassController.php](app/Http/Controllers/Transaction/MassController.php)
- [app/View/Components/Elements/Alpine/PageNavigation.php](app/View/Components/Elements/Alpine/PageNavigation.php)
- [config/translations.php](config/translations.php)
- [resources/assets/v3/js/pages/accounts/index.js](resources/assets/v3/js/pages/accounts/index.js)
- [resources/assets/v3/js/pages/categories/index.js](resources/assets/v3/js/pages/categories/index.js)
- [resources/assets/v3/js/pages/shared/drag-and-droppable-rows.js](resources/assets/v3/js/pages/shared/drag-and-droppable-rows.js)
- [resources/assets/v3/js/pages/shared/sortable-tables.js](resources/assets/v3/js/pages/shared/sortable-tables.js)
- [resources/assets/v3/package.json](resources/assets/v3/package.json)
- [resources/assets/v3/vite.config.js](resources/assets/v3/vite.config.js)
- [resources/views/accounts/index.blade.php](resources/views/accounts/index.blade.php)
- [resources/views/accounts/show.blade.php](resources/views/accounts/show.blade.php)
- [resources/views/bills/show.blade.php](resources/views/bills/show.blade.php)
- [resources/views/budgets/budget-limits/show.blade.php](resources/views/budgets/budget-limits/show.blade.php)
- [resources/views/budgets/no-budget.blade.php](resources/views/budgets/no-budget.blade.php)
- [resources/views/budgets/show.blade.php](resources/views/budgets/show.blade.php)
- [resources/views/categories/index.blade.php](resources/views/categories/index.blade.php)
- [resources/views/categories/show.blade.php](resources/views/categories/show.blade.php)
- [resources/views/components/elements/alpine/page-navigation.blade.php](resources/views/components/elements/alpine/page-navigation.blade.php)
- [resources/views/piggy-banks/show.blade.php](resources/views/piggy-banks/show.blade.php)
- [resources/views/recurring/show.blade.php](resources/views/recurring/show.blade.php)
- [resources/views/search/search.blade.php](resources/views/search/search.blade.php)
- [resources/views/transactions/index.blade.php](resources/views/transactions/index.blade.php)

</details>



Account management is a core capability in Firefly III, enabling users to track, organize, and view their financial accounts. This page details the implementation of account indexes, views, creation/editing controllers, reconciliation flows, period overviews, account balance calculations via the `Steam` facade, and REST API controllers.

---

## Account Model and Types

Accounts represent financial entities such as bank accounts, credit cards, assets, expenses, and revenue streams. Double-entry bookkeeping relies on transactions occurring between these accounts.

```mermaid
classDiagram
    class Account {
        +int id
        +int user_id
        +int account_type_id
        +string name
        +string virtual_balance
        +string iban
        +string account_number
        +bool active
        +int order
    }
    
    class AccountType {
        +int id
        +string type
    }
    
    class AccountMeta {
        +int id
        +int account_id
        +string name
        +string data
    }
    
    Account "1" -- "1" AccountType : "has accountType"
    Account "1" -- "*" AccountMeta : "has metadata"
    
    note for Account "FireflyIII\Models\Account"
    note for AccountType "FireflyIII\Models\AccountType"
    note for AccountMeta "FireflyIII\Models\AccountMeta"
```

Firefly III defines account types through `AccountTypeEnum`, classifying accounts into assets, liabilities, expenses, and revenues.

Sources: [app/Models/Account.php:1-50]()

---

## Account Index and Management Controllers

Account listing and management are handled via web controllers in the `FireflyIII\Http\Controllers\Account` namespace, backed by modern Blade templates and Alpine.js front-end components.

### IndexController
The `IndexController` manages listing active and inactive accounts grouped by their `objectType` (e.g., `asset`, `expense`, `revenue`, `liabilities`) [app/Http/Controllers/Account/IndexController.php:59-90](). It renders the `accounts.index` view [app/Http/Controllers/Account/IndexController.php:64-68](), passing configuration variables like `subTitle` and `subTitleIcon`.

```mermaid
flowchart TD
    subgraph "Index Flow"
        Req["HTTP GET /accounts/{objectType}"] --> IndexCtrl["FireflyIII\Http\Controllers\Account\IndexController::index"]
        IndexCtrl --> BladeView["resources/views/accounts/index.blade.php"]
        BladeView --> AlpineJS["resources/assets/v3/js/pages/accounts/index.js"]
        AlpineJS --> Sortable["resources/assets/v3/js/pages/shared/sortable-tables.js"]
        AlpineJS --> PutAPI["FireflyIII API PUT (Drag & Drop Order)"]
    end
```

The front-end state is managed by `resources/assets/v3/js/pages/accounts/index.js`, which initializes table sorting (`sortableTable`), manages pagination, handles anonymous data masking (`filterAmounts`), and supports drag-and-drop row reordering that persists changes via `Put` requests [resources/assets/v3/js/pages/accounts/index.js:82-135]().

Sources: [app/Http/Controllers/Account/IndexController.php:35-90](), [resources/views/accounts/index.blade.php:1-25](), [resources/assets/v3/js/pages/accounts/index.js:43-135]()

---

## Single Account View and Period Overviews

The `ShowController` renders detailed information for a specific account, including its transaction history and period statistics [app/Http/Controllers/Account/ShowController.php:86-175]().

```mermaid
sequenceDiagram
    participant Req as "HTTP Request"
    participant ShowCtrl as "FireflyIII\Http\Controllers\Account\ShowController"
    participant Repo as "AccountRepositoryInterface"
    participant Collector as "GroupCollectorInterface"
    participant Steam as "Steam Facade"

    Req->>ShowCtrl: "show(request, account, start, end)"
    ShowCtrl->>Repo: "getLocation(account), getAttachments(account)"
    ShowCtrl->>ShowCtrl: "getAccountPeriodOverview(account, firstTransaction, end)"
    ShowCtrl->>Collector: "setAccounts([account])->getPaginatedGroups()"
    Collector-->>ShowCtrl: "Paginated Transaction Groups"
    ShowCtrl->>Steam: "accountsBalancesOptimized([account], now)"
    Steam-->>ShowCtrl: "Optimized Balances"
    ShowCtrl-->>Req: "accounts.show View"
```

Key operations performed inside `ShowController::show`:
- Validates account existence and permissions (`isEditableAccount`) [app/Http/Controllers/Account/ShowController.php:86-99]().
- Resolves the date range, bounding it to the oldest transaction or a maximum of 3 years back [app/Http/Controllers/Account/ShowController.php:101-134]().
- Uses `GroupCollectorInterface` to collect paginated transaction groups associated with the account [app/Http/Controllers/Account/ShowController.php:147-160]().
- Fetches optimized account balances via `Steam::accountsBalancesOptimized` [app/Http/Controllers/Account/ShowController.php:171]().

Sources: [app/Http/Controllers/Account/ShowController.php:51-175]()

---

## Account Creation and Editing

Account creation and modification are coordinated through `CreateController` and `EditController`.

The `EditController::edit` method prepares form metadata, including:
- Location coordinates (`latitude`, `longitude`, `zoom_level`) retrieved via `AccountRepositoryInterface::getLocation` [app/Http/Controllers/Account/EditController.php:93-96]().
- Opening balance amounts and dates [app/Http/Controllers/Account/EditController.php:122-126]().
- Currency associations and multi-currency constraints (e.g., checking if piggy banks exist before allowing currency edits) [app/Http/Controllers/Account/EditController.php:97]().
- Net-worth inclusion flags and liability/credit card specific metadata [app/Http/Controllers/Account/EditController.php:129-152]().

Sources: [app/Http/Controllers/Account/EditController.php:46-152]()

---

## Account Balances and Steam Facade

Firefly III delegates complex balance calculations to the `Steam` facade, which queries transaction journals and applies primary currency conversions.

```mermaid
graph TD
    subgraph "Steam Balance Calculation"
        AccountEntity["FireflyIII\Models\Account"] --> SteamFacade["FireflyIII\Support\Facades\Steam"]
        SteamFacade --> AccountsBalancesOptimized["accountsBalancesOptimized(accounts, date, convertToPrimary, inclusive)"]
        AccountsBalancesOptimized --> DBQuery["Database SUM(amount) query on TransactionJournals"]
        DBQuery --> BCMath["BCMath Precision Summation"]
        BCMath --> FinalBalances["Account Balance Array"]
    end
```

- `Steam::accountsBalancesOptimized`: Evaluates account balances efficiently at a given point in time for reconciliation and show views [app/Http/Controllers/Account/ReconcileController.php:130-137]().
- `Steam::bcround`: Ensures currency decimal precision using PHP's `bcmath` extension [app/Http/Controllers/Account/ReconcileController.php:130]().

Sources: [app/Http/Controllers/Account/ShowController.php:170-172](), [app/Http/Controllers/Account/ReconcileController.php:128-137]()

---

## Reconciliation Flow

Reconciliation allows users to reconcile their physical bank statements with Firefly III asset accounts via `ReconcileController` and `Json\ReconcileController`.

1. **Initialization (`ReconcileController::reconcile`)**: Verifies that the account is an asset account [app/Http/Controllers/Account/ReconcileController.php:89-93]() and computes `startBalance` and `endBalance` using `Steam::accountsBalancesOptimized` with inclusive/exclusive date boundaries [app/Http/Controllers/Account/ReconcileController.php:130-137]().
2. **AJAX Overview (`Json\ReconcileController::overview`)**: Extracts submitted and cleared transaction journals using `GroupCollectorInterface`, totals the amounts, and computes differences via precision `bcadd` and `bcsub` functions [app/Http/Controllers/Json/ReconcileController.php:102-136]().

Sources: [app/Http/Controllers/Account/ReconcileController.php:51-161](), [app/Http/Controllers/Json/ReconcileController.php:47-165]()

---

## REST API Endpoints and Enrichments

Account resources are exposed via V1 REST API controllers under `FireflyIII\Api\V1\Controllers\Models\Account`.

- **`ShowController::index` & `show`**: Handle API listing and single-resource retrieval [app/Api/V1/Controllers/Models/Account/ShowController.php:71-154]().
- **`AccountEnrichment`**: Batch-hydrates accounts with additional metadata, currency conversions, notes, and balance calculations before transforming them via `AccountTransformer` [app/Api/V1/Controllers/Models/Account/ShowController.php:100-122]().

Sources: [app/Api/V1/Controllers/Models/Account/ShowController.php:45-154]()

---

# Page: Transaction Management

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Models/Transaction/DestroyController.php](app/Api/V1/Controllers/Models/Transaction/DestroyController.php)
- [app/Api/V1/Controllers/Models/Transaction/ShowController.php](app/Api/V1/Controllers/Models/Transaction/ShowController.php)
- [app/Events/Model/TransactionGroup/DestroyedSingleTransactionGroup.php](app/Events/Model/TransactionGroup/DestroyedSingleTransactionGroup.php)
- [app/Http/Controllers/Controller.php](app/Http/Controllers/Controller.php)
- [app/Http/Controllers/DebugController.php](app/Http/Controllers/DebugController.php)
- [app/Http/Controllers/Transaction/CreateController.php](app/Http/Controllers/Transaction/CreateController.php)
- [app/Http/Controllers/Transaction/DeleteController.php](app/Http/Controllers/Transaction/DeleteController.php)
- [app/Http/Controllers/Transaction/EditController.php](app/Http/Controllers/Transaction/EditController.php)
- [app/Http/Controllers/Transaction/LinkController.php](app/Http/Controllers/Transaction/LinkController.php)
- [app/Http/Requests/BudgetIncomeRequest.php](app/Http/Requests/BudgetIncomeRequest.php)
- [app/Http/Requests/JournalLinkRequest.php](app/Http/Requests/JournalLinkRequest.php)
- [app/Http/Requests/NewUserFormRequest.php](app/Http/Requests/NewUserFormRequest.php)
- [app/Http/Requests/ReconciliationStoreRequest.php](app/Http/Requests/ReconciliationStoreRequest.php)
- [app/Listeners/Model/TransactionGroup/ProcessesDestroyedTransactionGroup.php](app/Listeners/Model/TransactionGroup/ProcessesDestroyedTransactionGroup.php)
- [app/Repositories/LinkType/LinkTypeRepository.php](app/Repositories/LinkType/LinkTypeRepository.php)
- [app/Repositories/LinkType/LinkTypeRepositoryInterface.php](app/Repositories/LinkType/LinkTypeRepositoryInterface.php)
- [app/Services/Internal/Destroy/TransactionGroupDestroyService.php](app/Services/Internal/Destroy/TransactionGroupDestroyService.php)
- [app/View/Components/Elements/TransactionAmount.php](app/View/Components/Elements/TransactionAmount.php)
- [app/View/Components/Elements/TransactionRunningBalance.php](app/View/Components/Elements/TransactionRunningBalance.php)
- [app/View/Components/Elements/TransactionTypeIcon.php](app/View/Components/Elements/TransactionTypeIcon.php)
- [public/v1/js/ff/list/groups.js](public/v1/js/ff/list/groups.js)
- [public/v1/js/ff/search/index.js](public/v1/js/ff/search/index.js)
- [resources/assets/v3/js/form/get-expected-account-types.js](resources/assets/v3/js/form/get-expected-account-types.js)
- [resources/assets/v3/js/pages/profile/oauth.js](resources/assets/v3/js/pages/profile/oauth.js)
- [resources/assets/v3/js/pages/transactions/create.js](resources/assets/v3/js/pages/transactions/create.js)
- [resources/assets/v3/js/pages/transactions/edit.js](resources/assets/v3/js/pages/transactions/edit.js)
- [resources/assets/v3/js/pages/transactions/shared/add-autocomplete.js](resources/assets/v3/js/pages/transactions/shared/add-autocomplete.js)
- [resources/assets/v3/js/pages/transactions/shared/create-empty-split.js](resources/assets/v3/js/pages/transactions/shared/create-empty-split.js)
- [resources/assets/v3/js/pages/transactions/shared/detect-transaction-type.js](resources/assets/v3/js/pages/transactions/shared/detect-transaction-type.js)
- [resources/assets/v3/js/pages/transactions/shared/keyup-from-category.js](resources/assets/v3/js/pages/transactions/shared/keyup-from-category.js)
- [resources/assets/v3/js/pages/transactions/shared/keyup-from-description.js](resources/assets/v3/js/pages/transactions/shared/keyup-from-description.js)
- [resources/assets/v3/js/pages/transactions/shared/keyup-from-destination.js](resources/assets/v3/js/pages/transactions/shared/keyup-from-destination.js)
- [resources/assets/v3/js/pages/transactions/shared/keyup-from-source.js](resources/assets/v3/js/pages/transactions/shared/keyup-from-source.js)
- [resources/assets/v3/js/pages/transactions/shared/parse-downloaded-splits.js](resources/assets/v3/js/pages/transactions/shared/parse-downloaded-splits.js)
- [resources/assets/v3/js/pages/transactions/shared/parse-from-entries.js](resources/assets/v3/js/pages/transactions/shared/parse-from-entries.js)
- [resources/assets/v3/js/pages/transactions/shared/show-message-or-redirect.js](resources/assets/v3/js/pages/transactions/shared/show-message-or-redirect.js)
- [resources/assets/v3/js/shared/focus-first-input.js](resources/assets/v3/js/shared/focus-first-input.js)
- [resources/views/components/elements/transaction-amount.blade.php](resources/views/components/elements/transaction-amount.blade.php)
- [resources/views/components/elements/transaction-running-balance.blade.php](resources/views/components/elements/transaction-running-balance.blade.php)
- [resources/views/components/elements/transaction-type-icon.blade.php](resources/views/components/elements/transaction-type-icon.blade.php)
- [resources/views/components/lists/groups-large.blade.php](resources/views/components/lists/groups-large.blade.php)
- [resources/views/components/transaction/split.blade.php](resources/views/components/transaction/split.blade.php)
- [resources/views/partials/form/transaction/description.blade.php](resources/views/partials/form/transaction/description.blade.php)
- [resources/views/partials/form/transaction/destination-account.blade.php](resources/views/partials/form/transaction/destination-account.blade.php)
- [resources/views/partials/form/transaction/source-account.blade.php](resources/views/partials/form/transaction/source-account.blade.php)
- [resources/views/profile/oauth/index.blade.php](resources/views/profile/oauth/index.blade.php)
- [resources/views/search/index.blade.php](resources/views/search/index.blade.php)
- [resources/views/transactions/show.blade.php](resources/views/transactions/show.blade.php)

</details>



## Purpose and Scope

This page covers the technical implementation of transaction management within Firefly III. It details the creation, editing, splitting, cloning, conversion, linking, and bulk/mass operations on financial transactions. It also documents the front-end JavaScript form logic used for multi-split transactions and dynamic type detection. For the underlying financial data model, see [Transactions and Journals](2.2). For account operations, see [Account Management](3.2).

Sources:
- [app/Http/Controllers/Transaction/CreateController.php:46-145]()
- [resources/assets/v3/js/pages/transactions/create.js:84-165]()

---

## Transaction Architecture & Data Hierarchy

Firefly III organizes transactions into a three-tier hierarchy: a `TransactionGroup` container holding one or more `TransactionJournal` entries, which in turn map to physical `Transaction` records (money movements across accounts).

```mermaid
classDiagram
    class TransactionGroup {
        +int id
        +string title
        +cloneGroup() [app/Services/Internal/Update/GroupCloneService.php]
    }
    class TransactionJournal {
        +int id
        +string description
        +int transaction_type_id
        +date date
    }
    class Transaction {
        +float amount
        +int account_id
        +float foreign_amount
        +bool reconciled
    }
    class CreateController {
        +create(string objectType)
        +cloneGroup(Request request)
    }
    class LinkTypeRepository {
        +getLinks(TransactionJournal journal)
        +storeLink()
    }

    TransactionGroup "1" -- "*" TransactionJournal : contains
    TransactionJournal "1" -- "2..*" Transaction : splits/legs
    CreateController ..> TransactionGroup : manages
    LinkTypeRepository ..> TransactionJournal : links
```

*Figure 1: Class and Entity relationship mapping for transaction management.*

Sources:
- [app/Http/Controllers/Transaction/CreateController.php:46-92]()
- [app/Repositories/LinkType/LinkTypeRepository.php:165-172]()

---

## Transaction Creation and Split Form Logic (Frontend Architecture)

The transaction creation (`create.blade.php`) and editing (`edit.blade.php`) views are powered by modern front-end assets utilizing Alpine.js and modular JavaScript files under `resources/assets/v3/js/pages/transactions/`. 

### Front-End State and Data Flow for Splits

When a user interacts with the transaction form, state is maintained inside the Alpine components defined in `resources/assets/v3/js/pages/transactions/create.js` and `edit.js`. The view component `resources/views/components/transaction/split.blade.php` renders individual split tabs.

```mermaid
sequenceDiagram
    participant User as User (Browser)
    participant Alpine as Alpine.js State [create.js]
    participant Detector as detectTransactionType() [detect-transaction-type.js]
    participant Parser as parseFromEntries() [parse-from-entries.js]
    participant API as Backend API [Post.js / Put.js]

    User->>Alpine: Selects Source/Destination Accounts
    Alpine->>Detector: detectTransactionType()
    Detector-->>Alpine: Updates groupProperties.transactionType
    User->>Alpine: Enters amounts, categories, tags, splits
    Alpine->>Parser: parseFromEntries(entries, originals, type)
    Parser-->>Alpine: Structured Payload
    User->>Alpine: Clicks Submit [save()]
    Alpine->>API: Post.js / Put.js (Store/Update Request)
    API-->>Alpine: Response (Success or Validation Errors)
```

*Figure 2: Data flow and event sequence during transaction creation and split processing.*

### Key JavaScript Modules and Responsibilities

- **`create.js` & `edit.js`**: Initialize the Alpine reactive data stores (`entries`, `groupProperties`, `formStates`, `formData`). Manage asynchronous data loading for budgets, piggy banks, currencies, and custom fields [resources/assets/v3/js/pages/transactions/create.js:84-163](), [resources/assets/v3/js/pages/transactions/edit.js:85-148]().
- **`detectTransactionType.js`**: Inspects account types (`Asset account`, `Expense account`, `Revenue account`, `Loan`, `Debt`, `Mortgage`) to infer whether the journal is a withdrawal, deposit, or transfer [resources/assets/v3/js/pages/transactions/shared/detect-transaction-type.js:21-114]().
- **`parseFromEntries.js`**: Transforms the internal split array into the exact payload expected by the API, handling date formatting via `formatDate`, currency conversion flags, and account IDs [resources/assets/v3/js/pages/transactions/shared/parse-from-entries.js:26-160]().
- **`parseDownloadedSplits.js`**: Hydrates split forms when loading an existing transaction group for editing by mapping downloaded JSON records back into form inputs [resources/assets/v3/js/pages/transactions/shared/parse-downloaded-splits.js:24-107]().
- **`add-autocomplete.js`**: Binds Bootstrap 5 autocomplete and tag inputs for descriptions, accounts, categories, and tags using endpoints under `/api/v1/autocomplete/` [resources/assets/v3/js/pages/transactions/shared/add-autocomplete.js:34-142]().

Sources:
- [resources/assets/v3/js/pages/transactions/create.js:1-163]()
- [resources/assets/v3/js/pages/transactions/edit.js:1-148]()
- [resources/assets/v3/js/pages/transactions/shared/detect-transaction-type.js:21-114]()
- [resources/assets/v3/js/pages/transactions/shared/parse-from-entries.js:26-160]()
- [resources/assets/v3/js/pages/transactions/shared/parse-downloaded-splits.js:24-107]()
- [resources/assets/v3/js/pages/transactions/shared/add-autocomplete.js:34-142]()
- [resources/views/components/transaction/split.blade.php:1-158]()

---

## Managing Transactions: Editing, Cloning, Converting, and Linking

### Cloning Groups
Transaction groups can be cloned via `CreateController@cloneGroup`. This action fetches the target `TransactionGroup` through `TransactionGroupRepositoryInterface` and duplicates its journals via `GroupCloneService` [app/Http/Controllers/Transaction/CreateController.php:66-92]().

### Transaction Links
The `LinkTypeRepository` manages relationship links between separate `TransactionJournal` records (e.g., matching a payment to an expense claim). Links are stored in the `journal_links` database table via `TransactionJournalLink` models.

```php
// Example: Checking for existing links between journals
$count         = TransactionJournalLink::whereDestinationId($one->id)->whereSourceId($two->id)->count();
$opposingCount = TransactionJournalLink::whereDestinationId($two->id)->whereSourceId($one->id)->count();
```

Sources:
- [app/Http/Controllers/Transaction/CreateController.php:66-92]()
- [app/Repositories/LinkType/LinkTypeRepository.php:85-92]()
- [resources/views/transactions/show.blade.php:25-62]()

---

## Bulk, Mass, and Reconciliation Operations

Firefly III provides specialized controllers for high-volume and batch operations:

| Operation Type | Controller Class | Key Methods & Responsibilities |
| :--- | :--- | :--- |
| **Mass Actions** | `FireflyIII\Http\Controllers\Transaction\MassController` | Executes batch deletions and mass updates across selected transaction IDs. |
| **Bulk Operations** | `FireflyIII\Http\Controllers\Transaction\BulkController` | Processes bulk updates for categories, budgets, and tags. |
| **Reconciliation** | `FireflyIII\Http\Controllers\Account\ReconcileController` | Matches statement ending balances against account ledgers, marking journals as cleared/reconciled or generating adjustment entries. |

Sources:
- [app/Http/Controllers/Transaction/CreateController.php:46-92]()
- [app/Repositories/LinkType/LinkTypeRepository.php:39-184]()

---

# Page: Forms, View Components and Front-end Assets

# Forms, View Components and Front-end Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Helpers/Functions/helpers.php](app/Helpers/Functions/helpers.php)
- [app/Support/Chart/Category/WholePeriodChartGenerator.php](app/Support/Chart/Category/WholePeriodChartGenerator.php)
- [app/Support/Form/AccountForm.php](app/Support/Form/AccountForm.php)
- [app/Support/Form/CurrencyForm.php](app/Support/Form/CurrencyForm.php)
- [app/Support/Form/FormSupport.php](app/Support/Form/FormSupport.php)
- [app/View/Components/Generic/Amount.php](app/View/Components/Generic/Amount.php)
- [app/View/Components/Layout/FavIcons.php](app/View/Components/Layout/FavIcons.php)
- [app/View/Components/Lists/GroupsTiny.php](app/View/Components/Lists/GroupsTiny.php)
- [public/v1/js/ff/accounts/show.js](public/v1/js/ff/accounts/show.js)
- [public/v1/js/ff/charts.js](public/v1/js/ff/charts.js)
- [public/v1/js/ff/firefly.js](public/v1/js/ff/firefly.js)
- [public/v1/js/ff/help.js](public/v1/js/ff/help.js)
- [public/v1/js/ff/object-groups/create-edit.js](public/v1/js/ff/object-groups/create-edit.js)
- [public/v1/js/ff/rules/create-edit.js](public/v1/js/ff/rules/create-edit.js)
- [public/v1/js/ff/transactions/show.js](public/v1/js/ff/transactions/show.js)
- [resources/assets/v3/js/pages/accounts/create.js](resources/assets/v3/js/pages/accounts/create.js)
- [resources/assets/v3/js/pages/accounts/edit.js](resources/assets/v3/js/pages/accounts/edit.js)
- [resources/assets/v3/js/pages/exchange-rates/rates.js](resources/assets/v3/js/pages/exchange-rates/rates.js)
- [resources/assets/v3/js/pages/transactions/shared/create-link-autocomplete.js](resources/assets/v3/js/pages/transactions/shared/create-link-autocomplete.js)
- [resources/assets/v3/js/pages/transactions/shared/parse-errors.js](resources/assets/v3/js/pages/transactions/shared/parse-errors.js)
- [resources/assets/v3/js/pages/transactions/shared/process-upload-error.js](resources/assets/v3/js/pages/transactions/shared/process-upload-error.js)
- [resources/assets/v3/js/pages/transactions/show.js](resources/assets/v3/js/pages/transactions/show.js)
- [resources/assets/v3/js/pages/webhooks/show.js](resources/assets/v3/js/pages/webhooks/show.js)
- [resources/assets/v3/js/support/load-translations.js](resources/assets/v3/js/support/load-translations.js)
- [resources/views/bills/create.blade.php](resources/views/bills/create.blade.php)
- [resources/views/bills/edit.blade.php](resources/views/bills/edit.blade.php)
- [resources/views/budgets/create.blade.php](resources/views/budgets/create.blade.php)
- [resources/views/budgets/edit.blade.php](resources/views/budgets/edit.blade.php)
- [resources/views/categories/create.blade.php](resources/views/categories/create.blade.php)
- [resources/views/categories/delete.blade.php](resources/views/categories/delete.blade.php)
- [resources/views/categories/edit.blade.php](resources/views/categories/edit.blade.php)
- [resources/views/categories/no-category.blade.php](resources/views/categories/no-category.blade.php)
- [resources/views/components/generic/amount.blade.php](resources/views/components/generic/amount.blade.php)
- [resources/views/components/layout/fav-icons.blade.php](resources/views/components/layout/fav-icons.blade.php)
- [resources/views/components/lists/groups-tiny.blade.php](resources/views/components/lists/groups-tiny.blade.php)
- [resources/views/object-groups/edit.blade.php](resources/views/object-groups/edit.blade.php)
- [resources/views/piggy-banks/create.blade.php](resources/views/piggy-banks/create.blade.php)
- [resources/views/piggy-banks/edit.blade.php](resources/views/piggy-banks/edit.blade.php)
- [resources/views/profile/delete-account.blade.php](resources/views/profile/delete-account.blade.php)
- [resources/views/rules/rule/create.blade.php](resources/views/rules/rule/create.blade.php)
- [resources/views/rules/rule/edit.blade.php](resources/views/rules/rule/edit.blade.php)

</details>



## Purpose and Scope
This page documents the user interface rendering layer, form generation architecture, Blade view components, the modern Vite/npm front-end asset pipeline, and the legacy jQuery-based JavaScript components in Firefly III.

---

## 1. Form Helpers and Support Classes (`FormSupport`, `AccountForm`, `CurrencyForm`)

Firefly III uses PHP classes in `app/Support/Form/` to generate complex HTML form elements, drop-downs, and currency inputs. The base trait `FormSupport` provides common methods for input generation, label handling, class resolution, and old-input population. Specialized form classes extend or use this trait to provide domain-specific fields.

*   `FireflyIII\Support\Form\AccountForm` manages account-related form fields such as active deposit/withdrawal destinations, asset account check-lists, and multi-account selection lists [app/Support/Form/AccountForm.php:42-189]().
*   `FireflyIII\Support\Form\CurrencyForm` handles currency selectors, amount input fields, and multi-currency balance rendering [app/Support/Form/CurrencyForm.php:41-192]().

For example, `AccountForm::assetAccountCheckList()` resolves form holder classes, extracts old input values from the session request, retrieves grouped asset accounts, and renders the `form.assetAccountCheckList` Blade view [app/Support/Form/AccountForm.php:94-131]().

```mermaid
graph TD
    Controller["Controller"] -->|Calls| AccountForm["FireflyIII\\Support\\Form\\AccountForm"]
    AccountForm -->|Uses Trait| FormSupport["FireflyIII\\Support\\Form\\FormSupport"]
    AccountForm -->|Queries Repos| AccountRepositoryInterface["FireflyIII\\Repositories\\Account\\AccountRepositoryInterface"]
    AccountForm -->|Renders View| BladeView["resources/views/form/assetAccountCheckList.blade.php"]
    BladeView -->|Returns HTML| Controller
```
*Sources: [app/Support/Form/AccountForm.php:42-189](), [app/Support/Form/CurrencyForm.php:41-192]()*

---

## 2. Blade View Components (`app/View/Components/`)

Modern Blade view components encapsulate reusable UI elements, separating data preparation from presentation. Components are defined under `app/View/Components/` with corresponding templates in `resources/views/components/`.

Key components include:
*   `FireflyIII\View\Components\Lists\GroupsTiny`: Renders compact transaction group lists.
*   `FireflyIII\View\Components\Generic\Amount`: Formats and renders currency amounts with specific styling or conditional coloring.
*   `FireflyIII\View\Components\Layout\FavIcons`: Injects application favicon meta tags.

These components are instantiated automatically by Laravel's Blade compiler when their custom tags (e.g., `<x-generic.amount />`) are invoked within views.

```mermaid
graph TD
    BladeTemplate["Blade Template <x-generic.amount />"] -->|Invokes Component| AmountComponent["FireflyIII\\View\\Components\\Generic\\Amount"]
    AmountComponent -->|Processes Amount| AmountFacade["FireflyIII\\Support\\Facades\\Amount"]
    AmountComponent -->|Renders Template| AmountBlade["resources/views/components/generic/amount.blade.php"]
    AmountBlade -->|Outputs HTML| BladeTemplate
```
*Sources: [app/View/Components/Generic/Amount.php](), [resources/views/components/generic/amount.blade.php]()*

---

## 3. The v3 Vite & NPM Asset Pipeline

Firefly III uses Vite as its modern front-end asset build tool, compiling modern JavaScript, CSS, and third-party node modules. The entry points reside in `resources/assets/v3/js/` and are built into the public distribution directories.

### Asset Initialization and Alpine.js Integration
Modern views bootstrap interactive components using Alpine.js combined with modular JavaScript files per page (e.g., transactions show view, exchange rates, and webhooks). 

*   `resources/assets/v3/js/pages/transactions/show.js` initializes Alpine.js components, sets up Leaflet map rendering for location-tagged transactions, and fetches transaction group data via the REST API client [resources/assets/v3/js/pages/transactions/show.js:21-106]().
*   `resources/assets/v3/js/pages/exchange-rates/rates.js` handles currency exchange rate management, reactive rate editing, asynchronous `Post` and `Put` API requests, and pagination [resources/assets/v3/js/pages/exchange-rates/rates.js:21-165]().
*   `resources/assets/v3/js/pages/webhooks/show.js` manages webhook configurations, secret toggling, trigger testing, and delivery attempt logging via asynchronous calls [resources/assets/v3/js/pages/webhooks/show.js:21-153]().

```mermaid
graph TD
    Browser["Web Browser"] -->|Loads Page| ViteAsset["Vite Compiled Asset (resources/assets/v3/js/pages/transactions/show.js)"]
    ViteAsset -->|Boots| AlpineJS["Alpine.js (@alpinejs/csp)"]
    AlpineJS -->|Initializes Component| ShowComponent["show() Data Object"]
    ShowComponent -->|Fetches Data| TransactionGetAPI["FireflyIII\\API\\Model\\Transaction\\Get"]
    TransactionGetAPI -->|JSON Response| ShowComponent
    ShowComponent -->|Renders Map| Leaflet["Leaflet.js Map Integration"]
```
*Sources: [resources/assets/v3/js/pages/transactions/show.js:21-106](), [resources/assets/v3/js/pages/exchange-rates/rates.js:21-165](), [resources/assets/v3/js/pages/webhooks/show.js:21-153]()*

---

## 4. Legacy public/v1 JavaScript Architecture

Older sections of the application continue to rely on jQuery-driven scripts located in `public/v1/js/ff/`.

*   `public/v1/js/ff/firefly.js` sets up global AJAX CSRF headers, handles timezone date conversions using Moment.js, manages sidebar collapse state storage, and disables form submission buttons to prevent double posts [public/v1/js/ff/firefly.js:20-124]().
*   `public/v1/js/ff/charts.js` configures global Chart.js defaults, color sets, line charts, double Y-axis bar charts, and currency formatting via the `accounting.js` library [public/v1/js/ff/charts.js:20-206]().
*   `public/v1/js/ff/rules/create-edit.js` controls dynamic rule creation forms, managing asynchronous trigger/action additions via JSON endpoints (`json/trigger`, `json/action`), row removals, and strict rule toggling [public/v1/js/ff/rules/create-edit.js:24-198]().
*   `public/v1/js/ff/transactions/show.js` handles legacy transaction cloning, link switching, and reconciliation state toggling via jQuery post requests [public/v1/js/ff/transactions/show.js:21-60]().

```mermaid
graph TD
    JQueryEvent["jQuery DOM Ready Event"] -->|Sets up| GlobalFirefly["public/v1/js/ff/firefly.js"]
    GlobalFirefly -->|Configures AJAX Headers| CSRFToken["Meta CSRF Token"]
    GlobalFirefly -->|Initializes Charts| ChartsJS["public/v1/js/ff/charts.js"]
    ChartsJS -->|Renders via Chart.js| CanvasElement["HTML Canvas Element"]
    RulesPage["Rule Create/Edit View"] -->|Loads| RulesJS["public/v1/js/ff/rules/create-edit.js"]
    RulesJS -->|Fetches JSON Triggers| JSONEndpoint["json/trigger Endpoint"]
```
*Sources: [public/v1/js/ff/firefly.js:20-124](), [public/v1/js/ff/charts.js:20-206](), [public/v1/js/ff/rules/create-edit.js:24-198](), [public/v1/js/ff/transactions/show.js:21-60]()*

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Events/Model/TransactionGroup/UserRequestedBatchProcessing.php](app/Events/Model/TransactionGroup/UserRequestedBatchProcessing.php)
- [app/Http/Controllers/Rule/SelectController.php](app/Http/Controllers/Rule/SelectController.php)
- [app/Http/Controllers/RuleGroup/ExecutionController.php](app/Http/Controllers/RuleGroup/ExecutionController.php)
- [app/Http/Controllers/SearchController.php](app/Http/Controllers/SearchController.php)
- [app/TransactionRules/Actions/ActionInterface.php](app/TransactionRules/Actions/ActionInterface.php)
- [app/TransactionRules/Actions/AppendDescriptionToNotes.php](app/TransactionRules/Actions/AppendDescriptionToNotes.php)
- [app/TransactionRules/Actions/AppendNotesToDescription.php](app/TransactionRules/Actions/AppendNotesToDescription.php)
- [app/TransactionRules/Actions/MoveDescriptionToNotes.php](app/TransactionRules/Actions/MoveDescriptionToNotes.php)
- [app/TransactionRules/Actions/MoveNotesToDescription.php](app/TransactionRules/Actions/MoveNotesToDescription.php)
- [app/TransactionRules/Engine/RuleEngineInterface.php](app/TransactionRules/Engine/RuleEngineInterface.php)
- [app/TransactionRules/Engine/SearchRuleEngine.php](app/TransactionRules/Engine/SearchRuleEngine.php)

</details>



Firefly III provides advanced automation, query parsing, recurring scheduling, piggy banks, webhooks, and attachment management to extend basic transaction tracking into a comprehensive personal finance management system. This page offers a high-level architectural overview of these capabilities.

For information about the core financial system, see [Core Financial System](#2).

## Search System

The search system translates natural language queries and operator expressions into complex database queries using a dedicated query parser and collector pipeline.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserQuery["User Search Query String"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SearchController["FireflyIII\Http\Controllers\SearchController"] --> OperatorQuerySearch["FireflyIII\Support\Search\OperatorQuerySearch"]
        OperatorQuerySearch --> QueryParser["FireflyIII\Support\Search\Parser\QueryParserInterface"]
        QueryParser --> GroupCollector["FireflyIII\Helpers\Collector\GroupCollector"]
        GroupCollector --> Database[("Eloquent Database Builder")]
    end

    UserQuery --> SearchController
```
Sources: [app/Http/Controllers/SearchController.php:60-86](), [app/Support/Search/OperatorQuerySearch.php:175-194](), [app/Helpers/Collector/GroupCollector.php:57-171]()

The search request flows through `SearchController::index()` or `SearchController::search()`, where queries are validated and passed to `OperatorQuerySearch` [app/Http/Controllers/SearchController.php:60-156](). The parser extracts operators and terms, which `GroupCollector` subsequently executes against the transaction database.

For details, see [Search System](#4.1).

## Rules and Automation

The rules engine automates transaction modifications by evaluating triggers and executing actions when transactions are created or updated.

```mermaid
classDiagram
    class Rule {
        +string title
        +bool active
        +bool strict
        +bool stop_processing
    }
    class RuleTrigger {
        +string trigger_type
        +string trigger_value
    }
    class RuleAction {
        +string action_type
        +string action_value
    }
    class SearchRuleEngine {
        +find() Collection
        +fire() void
    }
    class ActionFactory {
        +getAction() ActionInterface
    }

    Rule "1" -- "*" RuleTrigger : has
    Rule "1" -- "*" RuleAction : has
    SearchRuleEngine --> Rule : evaluates
    SearchRuleEngine --> ActionFactory : uses
```
Sources: [app/TransactionRules/Engine/SearchRuleEngine.php:49-90](), [app/TransactionRules/Factory/ActionFactory.php:30-50]()

Rules are organized into rule groups and evaluated by `SearchRuleEngine`. When triggers match a transaction journal, `ActionFactory` instantiates and executes the appropriate actions, such as `AppendNotesToDescription` or `MoveNotesToDescription` [app/TransactionRules/Actions/AppendNotesToDescription.php:40-86](), [app/TransactionRules/Actions/MoveNotesToDescription.php:42-87]().

For details, see [Rules and Automation](#4.2).

Sources: [app/TransactionRules/Engine/SearchRuleEngine.php:72-131](), [app/TransactionRules/Actions/AppendNotesToDescription.php:52-86](), [app/TransactionRules/Actions/MoveNotesToDescription.php:53-87]()

## Recurring Transactions and Bills

Recurring transactions allow users to set up templates that automatically generate future transactions on fixed schedules (e.g., monthly rent, subscriptions).

The background scheduling is handled by the `CreateRecurringTransactions` job, which queries active recurrence repetitions and interacts with transaction repositories to instantiate new journal entries without duplication.

For details, see [Recurring Transactions and Bills](#4.3).

Sources: [app/Jobs/CreateRecurringTransactions.php:45-75](), [app/Repositories/Recurring/RecurringRepository.php:62-98]()

## Piggy Banks and Savings Goals

Piggy banks enable virtual allocation of funds within asset accounts toward specific savings targets. The system tracks contributions, withdrawals, and target amounts using dedicated database models and repetition handlers.

For details, see [Piggy Banks and Savings Goals](#4.4).

## Webhooks and Notifications

Firefly III integrates with external services through an event-driven webhook architecture and a multi-channel notification system. 

Dispatched application events (such as transaction creation or updates) trigger listeners that format payloads, generate cryptographic signatures, and enqueue delivery jobs for external webhook endpoints or notification services like Slack, Pushover, and Ntfy.

For details, see [Webhooks and Notifications](#4.5).

## Attachments and File Storage

Files, receipts, and documents can be attached to financial models across Firefly III. The `AttachmentHelper` coordinates file validation, storage streaming, and linking to attachable entities (such as transaction journals or bills) across configured filesystem disks.

For details, see [Attachments and File Storage](#4.6).

---

# Page: Search System

# Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Helpers/Collector/Extensions/AccountCollection.php](app/Helpers/Collector/Extensions/AccountCollection.php)
- [app/Helpers/Collector/Extensions/AmountCollection.php](app/Helpers/Collector/Extensions/AmountCollection.php)
- [app/Helpers/Collector/Extensions/CollectorProperties.php](app/Helpers/Collector/Extensions/CollectorProperties.php)
- [app/Helpers/Collector/Extensions/MetaCollection.php](app/Helpers/Collector/Extensions/MetaCollection.php)
- [app/Helpers/Collector/Extensions/TimeCollection.php](app/Helpers/Collector/Extensions/TimeCollection.php)
- [app/Helpers/Collector/GroupCollector.php](app/Helpers/Collector/GroupCollector.php)
- [app/Helpers/Collector/GroupCollectorInterface.php](app/Helpers/Collector/GroupCollectorInterface.php)
- [app/Http/Controllers/SearchController.php](app/Http/Controllers/SearchController.php)
- [app/Support/Search/OperatorQuerySearch.php](app/Support/Search/OperatorQuerySearch.php)
- [app/Support/Search/QueryParser/FieldNode.php](app/Support/Search/QueryParser/FieldNode.php)
- [app/Support/Search/QueryParser/GdbotsQueryParser.php](app/Support/Search/QueryParser/GdbotsQueryParser.php)
- [app/Support/Search/QueryParser/Node.php](app/Support/Search/QueryParser/Node.php)
- [app/Support/Search/QueryParser/NodeGroup.php](app/Support/Search/QueryParser/NodeGroup.php)
- [app/Support/Search/QueryParser/NodeResult.php](app/Support/Search/QueryParser/NodeResult.php)
- [app/Support/Search/QueryParser/QueryParser.php](app/Support/Search/QueryParser/QueryParser.php)
- [app/Support/Search/QueryParser/QueryParserInterface.php](app/Support/Search/QueryParser/QueryParserInterface.php)
- [app/Support/Search/QueryParser/StringNode.php](app/Support/Search/QueryParser/StringNode.php)
- [config/search.php](config/search.php)

</details>



The Search System in Firefly III provides a powerful and flexible way to find transactions using a rich query language with specialized operators. This document covers the architecture and implementation of the search functionality, including the query parsing, operator handling, root operator resolution, and transaction collection mechanisms.

## Overview

The Firefly III search system enables users to locate transactions using both simple text-based searches and complex operator-based queries. The system supports filtering by accounts, descriptions, amounts, dates, tags, categories, budgets, and many other properties of transactions [app/Support/Search/OperatorQuerySearch.php:62-102]().

### Data Flow: From Query to Results

The following diagram bridges the "Natural Language Space" (the search string entered by the user) to the "Code Entity Space" (the internal classes and functions that process it).

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Input[""groceries amount_more:50""]
    end

    subgraph "CodeEntitySpace"
        SearchC[""SearchController::search()""]
        OQS[""OperatorQuerySearch::parseQuery()""]
        QP[""QueryParser::parse()""]
        NodeGroup[""NodeGroup (Collection of Nodes)""]
        GC[""GroupCollector::searchTransactions()""]
        DB[("Database (transaction_journals)")]
    end

    Input --> SearchC
    SearchC --> OQS
    OQS --> QP
    QP --> NodeGroup
    NodeGroup --> OQS
    OQS -->|configures| GC
    GC -->|SQL Query| DB
    DB -->|Data| GC
    GC -->|Paginator| SearchC
```

Sources:
- [app/Http/Controllers/SearchController.php:116-156]()
- [app/Support/Search/OperatorQuerySearch.php:175-194]()
- [app/Support/Search/QueryParser/QueryParser.php:51-68]()
- [app/Helpers/Collector/GroupCollector.php:57-161]()

---

## Core Components

### 1. Search Controller
The `SearchController` serves as the entry point for search functionality. It handles both the initial page load via `index()` and the subsequent AJAX search requests via `search()` [app/Http/Controllers/SearchController.php:60-156]().

- **`index()`**: Shares search metadata (words, operators) with the view [app/Http/Controllers/SearchController.php:60-109]().
- **`search()`**: The primary engine for results. It calls `OperatorQuerySearch::parseQuery()`, executes `searchTransactions()`, and returns rendered JSON responses [app/Http/Controllers/SearchController.php:116-156]().

Sources:
- [app/Http/Controllers/SearchController.php:43-157]()

### 2. Query Parser Architecture
The search query is processed by a single-pass parser that scans the string character by character (`O(n)`) to build structured nodes without backtracking [app/Support/Search/QueryParser/QueryParser.php:36-68]().

| Node Type | Role | Code Entity |
|:---|:---|:---|
| **StringNode** | Represents plain text words or quoted strings. | `FireflyIII\Support\Search\QueryParser\StringNode` |
| **FieldNode** | Represents `key:value` pairs (operators). | `FireflyIII\Support\Search\QueryParser\FieldNode` |
| **NodeGroup** | A collection of nodes, supporting nested subqueries. | `FireflyIII\Support\Search\QueryParser\NodeGroup` |

The `QueryParser` handles special tokens and characters:
- `:`: Delimiter for `FieldNode` creation [app/Support/Search/QueryParser/QueryParser.php:165-172]().
- `-`: Indicates a prohibited node (`$prohibited = true`) [app/Support/Search/QueryParser/QueryParser.php:106-117]().
- `"`: Wraps strings with spaces via `$inQuotes` [app/Support/Search/QueryParser/QueryParser.php:83-103]().
- `()`: Defines subquery nesting up to `MAX_DEPTH = 32` [app/Support/Search/QueryParser/QueryParser.php:43-45]().

Sources:
- [app/Support/Search/QueryParser/QueryParser.php:40-68]()
- [app/Support/Search/QueryParser/Node.php:32-92]()

### 3. OperatorQuerySearch and Root Operator Resolution
`OperatorQuerySearch` implements `SearchInterface` and maps parsed query nodes to `GroupCollector` methods [app/Support/Search/OperatorQuerySearch.php:62-102](). 

It includes a static `getRootOperator()` method that resolves operator aliases and handles negation prefixes (`-`):
```php
public static function getRootOperator(string $operator): string
```
If an operator starts with `-`, it strips the minus sign, looks up the configuration in `config/search.php`, and if marked as an alias (`'alias' => true`), returns the canonical `alias_for` value (re-applying the minus sign if present) [app/Support/Search/OperatorQuerySearch.php:107-132]().

Sources:
- [app/Support/Search/OperatorQuerySearch.php:62-152]()
- [config/search.php:25-86]()

---

## Group Collector Engine and Extensions

The `GroupCollector` class is a sophisticated query builder for transaction groups (`TransactionGroup` and `TransactionJournal`) [app/Helpers/Collector/GroupCollector.php:57-161](). It delegates filtering logic to a modular trait architecture.

### Trait Architecture

```mermaid
classDiagram
    class GroupCollectorInterface {
        <<interface>>
    }
    class GroupCollector {
        +query: HasMany
        +postFilters: array
        +sorting: array
    }
    class AccountCollection {
        +setAccounts()
        +excludeAccounts()
        +accountBalanceIs()
    }
    class AmountCollection {
        +amountIs()
        +amountMore()
        +foreignAmountIs()
    }
    class MetaCollection {
        +excludeCategories()
        +externalIdContains()
    }
    class TimeCollection {
        +dayIs()
        +excludeRange()
    }
    class CollectorProperties {
        +booleanFields: array
        +integerFields: array
    }

    GroupCollectorInterface <|.. GroupCollector
    GroupCollector <|-- AccountCollection : uses
    GroupCollector <|-- AmountCollection : uses
    GroupCollector <|-- MetaCollection : uses
    GroupCollector <|-- TimeCollection : uses
    GroupCollector <|-- CollectorProperties : uses
```

- **`AccountCollection`**: Handles account-based constraints (`setAccounts`, `excludeAccounts`, `accountBalanceIs`) [app/Helpers/Collector/Extensions/AccountCollection.php:38-126]().
- **`AmountCollection`**: Handles amount and foreign amount filters (`amountIs`, `amountMore`, `foreignAmountIs`) [app/Helpers/Collector/Extensions/AmountCollection.php:34-150]().
- **`MetaCollection`**: Manages categories, budgets, bills, and journal metadata (`excludeCategories`, `externalIdContains`) [app/Helpers/Collector/Extensions/MetaCollection.php:44-121]().
- **`TimeCollection`**: Manages date and time criteria (`dayIs`, `excludeRange`, `excludeObjectRange`) [app/Helpers/Collector/Extensions/TimeCollection.php:34-116]().
- **`CollectorProperties`**: Declares shared properties such as `$fields`, `$postFilters`, and type mapping arrays [app/Helpers/Collector/Extensions/CollectorProperties.php:34-68]().

### Post-Filtering Mechanism
Not all search criteria can be efficiently expressed in raw SQL. The `GroupCollector` maintains a `$postFilters` array of closures [app/Helpers/Collector/Extensions/CollectorProperties.php:55](). After fetching the initial database result set, these closures execute in memory against the hydrated items.

For example, `accountBalanceIs()` registers a post-filter that computes historical account balances dynamically using `Steam::accountsBalancesOptimized()` [app/Helpers/Collector/Extensions/AccountCollection.php:41-126]().

Sources:
- [app/Helpers/Collector/GroupCollector.php:57-161]()
- [app/Helpers/Collector/Extensions/AccountCollection.php:38-126]()
- [app/Helpers/Collector/Extensions/AmountCollection.php:34-150]()
- [app/Helpers/Collector/Extensions/MetaCollection.php:44-121]()
- [app/Helpers/Collector/Extensions/TimeCollection.php:34-116]()
- [app/Helpers/Collector/Extensions/CollectorProperties.php:34-68]()

---

## Supported Search Operators

Search operators and their mapping contexts are configured in `config/search.php`. Each operator entry specifies whether it is an alias and whether it requires request context [config/search.php:25-86]().

| Operator Example | Alias For | Needs Context | Description |
|:---|:---|:---|:---|
| `transaction_type` | - | `true` | Filters by transaction type ID or name. |
| `type` | `transaction_type` | `true` | Alias for `transaction_type`. |
| `tag_is` | - | `true` | Matches exact transaction tags. |
| `tag` | `tag_is` | `true` | Alias for `tag_is`. |
| `description_is` | - | `true` | Matches exact journal description. |
| `description` | `description_is` | `true` | Alias for `description_is`. |
| `source_account_is` | - | `true` | Filters by source account ID or name. |
| `from` | `source_account_contains` | `true` | Alias for source account matching. |

### Logical Modifiers and Negation
- **Prohibition (`-`)**: Prefixing any operator or term with `-` negates its condition (e.g., `-tag:work` triggers `excludeTags()`) [app/Support/Search/OperatorQuerySearch.php:112-115]().
- **Subqueries**: Grouped expressions like `(description:rent description:mortgage)` are parsed into `NodeGroup` instances and evaluated recursively.

Sources:
- [config/search.php:25-86]()
- [app/Support/Search/OperatorQuerySearch.php:107-132]()

---

# Page: Rules and Automation

# Rules and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Events/Model/TransactionGroup/UserRequestedBatchProcessing.php](app/Events/Model/TransactionGroup/UserRequestedBatchProcessing.php)
- [app/Http/Controllers/Rule/SelectController.php](app/Http/Controllers/Rule/SelectController.php)
- [app/Http/Controllers/RuleGroup/ExecutionController.php](app/Http/Controllers/RuleGroup/ExecutionController.php)
- [app/Repositories/Rule/RuleRepository.php](app/Repositories/Rule/RuleRepository.php)
- [app/Repositories/Rule/RuleRepositoryInterface.php](app/Repositories/Rule/RuleRepositoryInterface.php)
- [app/Repositories/RuleGroup/RuleGroupRepository.php](app/Repositories/RuleGroup/RuleGroupRepository.php)
- [app/Repositories/RuleGroup/RuleGroupRepositoryInterface.php](app/Repositories/RuleGroup/RuleGroupRepositoryInterface.php)
- [app/TransactionRules/Actions/ActionInterface.php](app/TransactionRules/Actions/ActionInterface.php)
- [app/TransactionRules/Actions/AddTag.php](app/TransactionRules/Actions/AddTag.php)
- [app/TransactionRules/Actions/AppendDescription.php](app/TransactionRules/Actions/AppendDescription.php)
- [app/TransactionRules/Actions/AppendDescriptionToNotes.php](app/TransactionRules/Actions/AppendDescriptionToNotes.php)
- [app/TransactionRules/Actions/AppendNotes.php](app/TransactionRules/Actions/AppendNotes.php)
- [app/TransactionRules/Actions/AppendNotesToDescription.php](app/TransactionRules/Actions/AppendNotesToDescription.php)
- [app/TransactionRules/Actions/ClearBudget.php](app/TransactionRules/Actions/ClearBudget.php)
- [app/TransactionRules/Actions/ClearCategory.php](app/TransactionRules/Actions/ClearCategory.php)
- [app/TransactionRules/Actions/ClearNotes.php](app/TransactionRules/Actions/ClearNotes.php)
- [app/TransactionRules/Actions/ConvertToDeposit.php](app/TransactionRules/Actions/ConvertToDeposit.php)
- [app/TransactionRules/Actions/ConvertToTransfer.php](app/TransactionRules/Actions/ConvertToTransfer.php)
- [app/TransactionRules/Actions/ConvertToWithdrawal.php](app/TransactionRules/Actions/ConvertToWithdrawal.php)
- [app/TransactionRules/Actions/LinkToBill.php](app/TransactionRules/Actions/LinkToBill.php)
- [app/TransactionRules/Actions/MoveDescriptionToNotes.php](app/TransactionRules/Actions/MoveDescriptionToNotes.php)
- [app/TransactionRules/Actions/MoveNotesToDescription.php](app/TransactionRules/Actions/MoveNotesToDescription.php)
- [app/TransactionRules/Actions/PrependDescription.php](app/TransactionRules/Actions/PrependDescription.php)
- [app/TransactionRules/Actions/PrependNotes.php](app/TransactionRules/Actions/PrependNotes.php)
- [app/TransactionRules/Actions/RemoveAllTags.php](app/TransactionRules/Actions/RemoveAllTags.php)
- [app/TransactionRules/Actions/RemoveTag.php](app/TransactionRules/Actions/RemoveTag.php)
- [app/TransactionRules/Actions/SetBudget.php](app/TransactionRules/Actions/SetBudget.php)
- [app/TransactionRules/Actions/SetCategory.php](app/TransactionRules/Actions/SetCategory.php)
- [app/TransactionRules/Actions/SetDescription.php](app/TransactionRules/Actions/SetDescription.php)
- [app/TransactionRules/Actions/SetDestinationAccount.php](app/TransactionRules/Actions/SetDestinationAccount.php)
- [app/TransactionRules/Actions/SetNotes.php](app/TransactionRules/Actions/SetNotes.php)
- [app/TransactionRules/Actions/SetSourceAccount.php](app/TransactionRules/Actions/SetSourceAccount.php)
- [app/TransactionRules/Engine/RuleEngineInterface.php](app/TransactionRules/Engine/RuleEngineInterface.php)
- [app/TransactionRules/Engine/SearchRuleEngine.php](app/TransactionRules/Engine/SearchRuleEngine.php)
- [app/Validation/FireflyValidator.php](app/Validation/FireflyValidator.php)

</details>



This document details Firefly III's rules and automation subsystem, which allows users to automatically apply modifications to transactions based on specified conditions. The rules engine provides a structured mechanism to categorize, tag, adjust accounts, convert transaction types, and manipulate descriptions or notes without manual intervention.

---

## 1. Rule System Architecture & Data Model

The rules subsystem relies on four core Eloquent models tied to a user: `RuleGroup`, `Rule`, `RuleTrigger`, and `RuleAction`. These models are managed via dedicated repository implementations (`RuleRepository` and `RuleGroupRepository`).

```mermaid
classDiagram
    direction TB
    class User {
        +rules() HasMany
        +ruleGroups() HasMany
    }
    class RuleGroup {
        +int id
        +string title
        +int order
        +bool active
        +rules() HasMany
    }
    class Rule {
        +int id
        +string title
        +int order
        +bool active
        +bool strict
        +bool stop_processing
        +ruleGroup() BelongsTo
        +ruleTriggers() HasMany
        +ruleActions() HasMany
    }
    class RuleTrigger {
        +int id
        +int rule_id
        +string trigger_type
        +string trigger_value
        +bool stop_processing
    }
    class RuleAction {
        +int id
        +int rule_id
        +string action_type
        +string action_value
        +int order
        +getValue(array journal)
    }
    class RuleRepository {
        +getAll() Collection
        +getStoreRules() Collection
        +getUpdateRules() Collection
        +getSearchQuery(Rule rule)
    }
    class RuleGroupRepository {
        +get() Collection
        +getActiveGroups() Collection
        +correctRuleGroupOrder()
    }

    User "1" --> "*" RuleGroup : has
    RuleGroup "1" --> "*" Rule : contains
    Rule "1" --> "*" RuleTrigger : has
    Rule "1" --> "*" RuleAction : has
    RuleRepository ..> Rule : manages
    RuleGroupRepository ..> RuleGroup : manages
```
Sources: [app/Repositories/Rule/RuleRepository.php:42-104](), [app/Repositories/RuleGroup/RuleGroupRepository.php:40-123]()

---

## 2. Rule Groups and Sequence Management

Rule groups organize related rules and establish precedence. They dictate the order in which automation rules are evaluated and executed.

### Group Properties & Repository Logic
- **`RuleGroup` Model**: Contains attributes for `title`, `order`, and `active` status. Inactive groups are ignored during rule execution [app/Repositories/RuleGroup/RuleGroupRepository.php:126-135]().
- **`RuleGroupRepository::correctRuleGroupOrder()`**: Ensures contiguous numbering of rule group orders by sorting by `order`, `active` status, and `title` [app/Repositories/RuleGroup/RuleGroupRepository.php:44-62]().
- **Active Rule Retrieval**: Methods like `getActiveStoreRules()` and `getActiveUpdateRules()` fetch rules scoped to specific transaction events (`store-journal` or `update-journal`) [app/Repositories/RuleGroup/RuleGroupRepository.php:140-163]().

Sources: [app/Repositories/RuleGroup/RuleGroupRepository.php:44-163](), [app/Repositories/RuleGroup/RuleGroupRepositoryInterface.php:43-103]()

---

## 3. Rule Triggers and Search Integration

Triggers define the criteria a transaction must meet for a rule to fire. Firefly III bridges rule triggers with its search architecture by translating triggers into operator query strings.

### Trigger Processing
- **Primary Triggers**: Special triggers such as `user_action` with values `store-journal` or `update-journal` establish *when* a rule evaluates (e.g., on creation vs update) [app/Repositories/Rule/RuleRepository.php:185-191]().
- **Search Query Translation**: `RuleRepository::getSearchQuery(Rule $rule)` iterates through a rule's non-action triggers, checks configuration flags like `search.operators.%s.needs_context`, and builds standard query strings (e.g., `description_contains:"Supermarket"`) [app/Repositories/Rule/RuleRepository.php:143-166]().

Sources: [app/Repositories/Rule/RuleRepository.php:143-193](), [app/Repositories/Rule/RuleRepositoryInterface.php:65-84]()

---

## 4. Catalogue of Rule Actions

When a rule's triggers match a transaction journal, its actions are executed. Actions implement `ActionInterface` and encapsulate discrete modification logic.

### Supported Action Classes

| Action Type / Class | Code Reference | Description |
|---------------------|----------------|-------------|
| `SetSourceAccount` | `FireflyIII\TransactionRules\Actions\SetSourceAccount` | Updates the source account of a journal, validating expected types [app/TransactionRules/Actions/SetSourceAccount.php:41-123](). |
| `SetDestinationAccount` | `FireflyIII\TransactionRules\Actions\SetDestinationAccount` | Modifies the destination account, creating expense/asset accounts if permitted [app/TransactionRules/Actions/SetDestinationAccount.php:41-132](). |
| `ConvertToDeposit` | `FireflyIII\TransactionRules\Actions\ConvertToDeposit` | Transforms a withdrawal or transfer into a deposit [app/TransactionRules/Actions/ConvertToDeposit.php:45-136](). |
| `ConvertToTransfer` | `FireflyIII\TransactionRules\Actions\ConvertToTransfer` | Converts a deposit or withdrawal into a transfer [app/TransactionRules/Actions/ConvertToTransfer.php:46-150](). |
| `SetCategory` | `FireflyIII\TransactionRules\Actions\SetCategory` | Assigns or replaces a category via `CategoryFactory` [app/TransactionRules/Actions/SetCategory.php:38-103](). |

Sources: [app/TransactionRules/Actions/SetSourceAccount.php:41-123](), [app/TransactionRules/Actions/SetDestinationAccount.php:41-132](), [app/TransactionRules/Actions/ConvertToDeposit.php:45-136](), [app/TransactionRules/Actions/ConvertToTransfer.php:46-150](), [app/TransactionRules/Actions/SetCategory.php:38-103]()

---

## 5. Execution Engine: `SearchRuleEngine`

The `SearchRuleEngine` class (`FireflyIII\TransactionRules\Engine\SearchRuleEngine`) is the primary orchestrator that executes rules and rule groups against transaction journals.

### Execution Flow & Methods
1. **`fire()`**: Evaluates assigned rules or rule groups. If individual rules are present, `fireRule($rule)` processes them sequentially [app/TransactionRules/Engine/SearchRuleEngine.php:101-119](). If rule groups are present, `fireGroup($group)` evaluates them in order [app/TransactionRules/Engine/SearchRuleEngine.php:121-130]().
2. **`find()`**: Evaluates rules in strict mode (`findStrictRule()`) where all triggers must match, or non-strict mode (`findNonStrictRule()`) where any trigger can match [app/TransactionRules/Engine/SearchRuleEngine.php:72-90]().

```mermaid
sequenceDiagram
    participant UserOrCron as ControllerOrCron
    participant SRE as SearchRuleEngine
    participant RR as RuleRepository
    participant OP as OperatorQuerySearch
    participant ACT as ActionInterface

    UserOrCron->>SRE: fire() / find()
    SRE->>RR: getStoreRules() / getSearchQuery()
    RR-->>SRE: Query string
    SRE->>OP: Execute search query against DB
    OP-->>SRE: Matching TransactionJournals Collection
    loop For each matching Journal
        SRE->>ACT: actOnArray(journal)
        ACT-->>SRE: boolean success status
    end
    SRE-->>UserOrCron: Execution result count
```
Sources: [app/TransactionRules/Engine/SearchRuleEngine.php:72-131](), [app/Repositories/Rule/RuleRepository.php:143-193]()

---

## 6. Manual Execution, Testing and CLI

Users can test rules interactively via the user interface or trigger bulk application through console commands.

### Controllers & Testing
- **`SelectController::testTriggers()`**: Accepts request parameters, constructs a transient `Rule` with `RuleTrigger` objects, and executes `SearchRuleEngine->find()` to render an HTML preview of affected transactions [app/Http/Controllers/Rule/SelectController.php:125-189]().
- **`SelectController::execute()`**: Applies a specific rule to transactions matching date and account filters specified in `SelectTransactionsRequest` [app/Http/Controllers/Rule/SelectController.php:70-101]().

Sources: [app/Http/Controllers/Rule/SelectController.php:70-189](), [app/Http/Requests/SelectTransactionsRequest.php]()

---

# Page: Recurring Transactions and Bills

# Recurring Transactions and Bills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Factory/RecurrenceFactory.php](app/Factory/RecurrenceFactory.php)
- [app/Http/Controllers/Bill/CreateController.php](app/Http/Controllers/Bill/CreateController.php)
- [app/Http/Controllers/Bill/EditController.php](app/Http/Controllers/Bill/EditController.php)
- [app/Http/Controllers/Bill/IndexController.php](app/Http/Controllers/Bill/IndexController.php)
- [app/Http/Controllers/Recurring/CreateController.php](app/Http/Controllers/Recurring/CreateController.php)
- [app/Http/Controllers/Recurring/EditController.php](app/Http/Controllers/Recurring/EditController.php)
- [app/Http/Controllers/Recurring/IndexController.php](app/Http/Controllers/Recurring/IndexController.php)
- [app/Http/Controllers/Recurring/ShowController.php](app/Http/Controllers/Recurring/ShowController.php)
- [app/Http/Requests/BillStoreRequest.php](app/Http/Requests/BillStoreRequest.php)
- [app/Http/Requests/BillUpdateRequest.php](app/Http/Requests/BillUpdateRequest.php)
- [app/Http/Requests/BudgetFormStoreRequest.php](app/Http/Requests/BudgetFormStoreRequest.php)
- [app/Http/Requests/BudgetFormUpdateRequest.php](app/Http/Requests/BudgetFormUpdateRequest.php)
- [app/Http/Requests/PiggyBankStoreRequest.php](app/Http/Requests/PiggyBankStoreRequest.php)
- [app/Http/Requests/PiggyBankUpdateRequest.php](app/Http/Requests/PiggyBankUpdateRequest.php)
- [app/Http/Requests/RecurrenceFormRequest.php](app/Http/Requests/RecurrenceFormRequest.php)
- [app/Jobs/CreateRecurringTransactions.php](app/Jobs/CreateRecurringTransactions.php)
- [app/Repositories/Recurring/RecurringRepository.php](app/Repositories/Recurring/RecurringRepository.php)
- [app/Repositories/Recurring/RecurringRepositoryInterface.php](app/Repositories/Recurring/RecurringRepositoryInterface.php)
- [app/Services/Internal/Support/RecurringTransactionTrait.php](app/Services/Internal/Support/RecurringTransactionTrait.php)
- [app/Services/Internal/Update/RecurrenceUpdateService.php](app/Services/Internal/Update/RecurrenceUpdateService.php)
- [app/Support/ExpandedForm.php](app/Support/ExpandedForm.php)
- [app/Support/JsonApi/Enrichments/AccountEnrichment.php](app/Support/JsonApi/Enrichments/AccountEnrichment.php)
- [app/Support/JsonApi/Enrichments/BudgetEnrichment.php](app/Support/JsonApi/Enrichments/BudgetEnrichment.php)
- [app/Support/Navigation.php](app/Support/Navigation.php)
- [app/Transformers/AccountTransformer.php](app/Transformers/AccountTransformer.php)
- [app/Transformers/AttachmentTransformer.php](app/Transformers/AttachmentTransformer.php)
- [app/Transformers/AvailableBudgetTransformer.php](app/Transformers/AvailableBudgetTransformer.php)
- [app/Transformers/BillTransformer.php](app/Transformers/BillTransformer.php)
- [app/Transformers/BudgetLimitTransformer.php](app/Transformers/BudgetLimitTransformer.php)
- [app/Transformers/BudgetTransformer.php](app/Transformers/BudgetTransformer.php)
- [app/Transformers/CategoryTransformer.php](app/Transformers/CategoryTransformer.php)
- [app/Transformers/PiggyBankEventTransformer.php](app/Transformers/PiggyBankEventTransformer.php)
- [app/Transformers/PiggyBankTransformer.php](app/Transformers/PiggyBankTransformer.php)
- [app/Transformers/RecurrenceTransformer.php](app/Transformers/RecurrenceTransformer.php)
- [app/Transformers/TagTransformer.php](app/Transformers/TagTransformer.php)
- [app/Transformers/UserTransformer.php](app/Transformers/UserTransformer.php)

</details>



## Purpose and Scope
This page details the implementation of automated financial management in Firefly III, focusing on recurring transaction templates, bill/subscription tracking, date periodicity calculations via `Navigation`, and cron-driven job execution.

Sources: `[app/Jobs/CreateRecurringTransactions.php:1-100]`, `[app/Support/Navigation.php:1-50]`, `[app/Http/Controllers/Bill/IndexController.php:1-70]`

---

## Recurring Transactions

Recurring transactions serve as templates for future financial activity. A `Recurrence` object stores configuration details required to automatically generate `Transaction` and `TransactionJournal` records `[app/Models/Recurrence.php:1-50]()`, managed via controllers such as `EditController` `[app/Http/Controllers/Recurring/EditController.php:1-88]()` and updated through `RecurrenceUpdateService` `[app/Services/Internal/Update/RecurrenceUpdateService.php:40-118]()`.

### Template Management and Repetitions
The user configures frequency, interval skips, and transaction lines. The `RecurringRepository` extracts and manipulates recurrence templates, handling checks like `createdPreviously()` to prevent duplicate creations `[app/Repositories/Recurring/RecurringRepository.php:62-99]()` and offering transformations via `RecurrenceTransformer` `[app/Transformers/RecurrenceTransformer.php:33-65]()`.

### Job Execution: `CreateRecurringTransactions`
The queueable job `CreateRecurringTransactions` handles the evaluation and materialization of templates `[app/Jobs/CreateRecurringTransactions.php:51-157]()`. It filters active recurrences, invokes repetition handling, creates transaction journals, and triggers reporting events `[app/Jobs/CreateRecurringTransactions.php:105-151]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Recur["Recurring Transaction Template"]
        NL_Job["Automated Job Execution"]
        NL_Jour["Materialized Journal Entry"]
    end

    subgraph "Code Entity Space"
        M_Recur["FireflyIII\Models\Recurrence"]
        R_Recur["FireflyIII\Repositories\Recurring\RecurringRepository"]
        J_Create["FireflyIII\Jobs\CreateRecurringTransactions"]
        T_Trans["FireflyIII\Transformers\RecurrenceTransformer"]
    end

    NL_Recur --> M_Recur
    NL_Recur --> R_Recur
    NL_Job --> J_Create
    NL_Jour --> T_Trans

    M_Recur -- "processed by" --> J_Create
    R_Recur -- "queries" --> M_Recur
    J_Create -- "generates" --> NL_Jour
```
*Figure 1: Recurring Transaction Template to Code Mapping*

Sources: `[app/Models/Recurrence.php:1-50]`, `[app/Jobs/CreateRecurringTransactions.php:51-157]`, `[app/Repositories/Recurring/RecurringRepository.php:62-129]`, `[app/Transformers/RecurrenceTransformer.php:33-65]`, `[app/Http/Controllers/Recurring/EditController.php:51-108]`, `[app/Services/Internal/Update/RecurrenceUpdateService.php:40-118]`

---

## Bills and Subscriptions

Bills track expected recurring expenses and subscriptions. While conceptually similar to recurrences, bills focus heavily on analytical comparison against actual `TransactionJournal` entries to report payment status.

### Bill Lifecycle and Enrichment
The `IndexController` within the Bill domain coordinates bill display, ordering, and enrichment `[app/Http/Controllers/Bill/IndexController.php:47-148]()`. The `SubscriptionEnrichment` class calculates payment states across defined date intervals, and `BillTransformer` formats bill properties for output `[app/Transformers/BillTransformer.php:34-102]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Bill["Expected Bill or Subscription"]
        NL_Status["Payment Status Evaluation"]
    end

    subgraph "Code Entity Space"
        C_BillIdx["FireflyIII\Http\Controllers\Bill\IndexController"]
        R_BillRepo["FireflyIII\Repositories\Bill\BillRepositoryInterface"]
        E_Sub["FireflyIII\Support\JsonApi\Enrichments\SubscriptionEnrichment"]
        T_BillTrans["FireflyIII\Transformers\BillTransformer"]
    end

    NL_Bill --> C_BillIdx
    NL_Bill --> R_BillRepo
    NL_Status --> E_Sub
    
    C_BillIdx -- "uses" --> R_BillRepo
    R_BillRepo -- "returns model" --> E_Sub
    E_Sub -- "enriches" --> T_BillTrans
```
*Figure 2: Bill Management and Enrichment Mapping*

Sources: `[app/Http/Controllers/Bill/IndexController.php:47-148]`, `[app/Transformers/BillTransformer.php:34-102]`, `[app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:1-100]`

---

## Navigation Period Calculations

The `Navigation` class acts as the core date and time utility across financial reporting, recurring transactions, and bill ranges `[app/Support/Navigation.php:40-178]()`. It maps human-readable periodicities (such as `1M`, `weekly`, `MTD`) to internal periodicity calculators `[app/Support/Navigation.php:49-87]()`.

### Key Functions
- `addPeriod(Carbon $theDate, string $repeatFreq, int $skip)`: Calculates the subsequent target date based on interval maps `[app/Support/Navigation.php:49-87]()`.
- `blockPeriods(Carbon $start, Carbon $end, string $range)`: Generates segmented period arrays spanning backward from an end date `[app/Support/Navigation.php:89-132]()`.
- `diffInPeriods(string $period, int $skip, Carbon $beginning, Carbon $end)`: Computes period distances between timestamps `[app/Support/Navigation.php:141-178]()`.

Sources: `[app/Support/Navigation.php:40-178]`

---

## Cron and Automated Triggers

Automation relies on scheduled cron executions to invoke background processing tasks.

### Execution Flow
1. Entry Point: The console command or API cron route triggers the execution pipeline `[app/Console/Commands/Tools/Cron.php:1-50]()`, `[app/Api/V1/Controllers/System/CronController.php:1-50]()`.
2. Runner: The `CronRunner` evaluates schedules and dispatches tasks `[app/Support/Http/Controllers/CronRunner.php:1-50]()`.
3. Task Dispatch: Specific cronjob classes (such as `RecurringCronjob`, `AutoBudgetCronjob`) enqueue jobs like `CreateRecurringTransactions` `[app/Jobs/CreateRecurringTransactions.php:51-105]()`, `[app/Support/Cronjobs/RecurringCronjob.php:1-50]()`.

```mermaid
sequenceDiagram
    participant C as System Cron / Artisan
    participant CR as CronRunner
    participant RCJ as RecurringCronjob
    participant J as CreateRecurringTransactions
    participant DB as Database

    C->>CR: run()
    CR->>RCJ: run()
    RCJ->>J: dispatch()
    activate J
    J->>DB: get() active recurrences
    J->>DB: check createdPreviously()
    J->>DB: store materialized TransactionJournal
    deactivate J
```
*Figure 3: Cron Automated Execution Sequence*

Sources: `[app/Jobs/CreateRecurringTransactions.php:51-157]`, `[app/Support/Http/Controllers/CronRunner.php:1-50]`, `[app/Support/Cronjobs/RecurringCronjob.php:1-50]`, `[app/Console/Commands/Tools/Cron.php:1-50]`, `[app/Api/V1/Controllers/System/CronController.php:1-50]`

---

# Page: Piggy Banks and Savings Goals

# Piggy Banks and Savings Goals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Requests/Models/Account/StoreRequest.php](app/Api/V1/Requests/Models/Account/StoreRequest.php)
- [app/Api/V1/Requests/Models/Account/UpdateRequest.php](app/Api/V1/Requests/Models/Account/UpdateRequest.php)
- [app/Api/V1/Requests/Models/PiggyBank/StoreRequest.php](app/Api/V1/Requests/Models/PiggyBank/StoreRequest.php)
- [app/Api/V1/Requests/Models/PiggyBank/UpdateRequest.php](app/Api/V1/Requests/Models/PiggyBank/UpdateRequest.php)
- [app/Console/Commands/Correction/RollbacksSingleMigration.php](app/Console/Commands/Correction/RollbacksSingleMigration.php)
- [app/Console/Commands/System/OutputsInstructions.php](app/Console/Commands/System/OutputsInstructions.php)
- [app/Console/Commands/System/RecalculatesRunningBalance.php](app/Console/Commands/System/RecalculatesRunningBalance.php)
- [app/Http/Controllers/PiggyBank/AmountController.php](app/Http/Controllers/PiggyBank/AmountController.php)
- [app/Http/Controllers/PiggyBank/CreateController.php](app/Http/Controllers/PiggyBank/CreateController.php)
- [app/Http/Controllers/PiggyBank/DeleteController.php](app/Http/Controllers/PiggyBank/DeleteController.php)
- [app/Http/Controllers/PiggyBank/EditController.php](app/Http/Controllers/PiggyBank/EditController.php)
- [app/Http/Controllers/PiggyBank/IndexController.php](app/Http/Controllers/PiggyBank/IndexController.php)
- [app/Http/Controllers/PiggyBank/ShowController.php](app/Http/Controllers/PiggyBank/ShowController.php)
- [app/Repositories/ObjectGroup/ObjectGroupRepository.php](app/Repositories/ObjectGroup/ObjectGroupRepository.php)
- [app/Repositories/ObjectGroup/ObjectGroupRepositoryInterface.php](app/Repositories/ObjectGroup/ObjectGroupRepositoryInterface.php)
- [app/Repositories/ObjectGroup/OrganisesObjectGroups.php](app/Repositories/ObjectGroup/OrganisesObjectGroups.php)
- [app/Repositories/PiggyBank/ModifiesPiggyBanks.php](app/Repositories/PiggyBank/ModifiesPiggyBanks.php)
- [database/migrations/2024_03_03_174645_add_indices.php](database/migrations/2024_03_03_174645_add_indices.php)
- [database/migrations/2024_11_30_075826_multi_piggy.php](database/migrations/2024_11_30_075826_multi_piggy.php)
- [database/migrations/2024_12_19_061003_add_native_amount_column.php](database/migrations/2024_12_19_061003_add_native_amount_column.php)
- [database/migrations/2026_01_28_201901_migrations_01_2026.php](database/migrations/2026_01_28_201901_migrations_01_2026.php)
- [mago.toml](mago.toml)
- [resources/views/accounts/create.blade.php](resources/views/accounts/create.blade.php)
- [resources/views/accounts/edit.blade.php](resources/views/accounts/edit.blade.php)
- [resources/views/components/layout/create-menu.blade.php](resources/views/components/layout/create-menu.blade.php)
- [resources/views/components/layout/sidebar.blade.php](resources/views/components/layout/sidebar.blade.php)
- [resources/views/form/options.blade.php](resources/views/form/options.blade.php)
- [resources/views/object-groups/index.blade.php](resources/views/object-groups/index.blade.php)
- [resources/views/profile/index.blade.php](resources/views/profile/index.blade.php)

</details>



The Piggy Bank system in Firefly III allows users to set aside money for specific savings goals without moving funds out of their actual asset accounts. It functions as a virtual sub-layer on top of existing accounts, tracking "saved" balances through events, repetitions, and object groups. With recent updates supporting multi-account and multi-currency goals, piggy banks offer robust flexibility for personal financial planning.

---

## 1. Core Data Model and Multi-Account Architecture

The piggy bank system centers around the `PiggyBank` model and supporting history/repetition models. Migration `2024_11_30_075826_multi_piggy.php` introduced support for multi-account piggy banks via an `account_piggy_bank` pivot table, allowing a single savings goal to draw from or be associated with multiple asset/liability accounts [database/migrations/2024_11_30_075826_multi_piggy.php:83-83]().

### PiggyBank Entity and Pivot Tables
* `PiggyBank`: Stores the target amount, target date, currency (`transaction_currency_id`), and optional object group associations [database/migrations/2024_11_30_075826_multi_piggy.php:112-116](). The legacy single `account_id` has been made nullable [database/migrations/2024_11_30_075826_multi_piggy.php:104-104]().
* `account_piggy_bank` Pivot Table: Manages the many-to-many relationship between `PiggyBank` and `Account`, storing `current_amount` and `native_current_amount` per account [app/Repositories/PiggyBank/ModifiesPiggyBanks.php:55-57]().
* `PiggyBankEvent`: Tracks the audit trail of balance additions or removals, linking to `TransactionJournal` entries when transactions alter the saved amount [app/Models/TransactionJournal.php:169-172]().
* `PiggyBankRepetition`: Manages recurring targets and schedules for savings replenishment [app/Models/PiggyBank.php:126-129]().

```mermaid
classDiagram
    class User {
        +hasMany(PiggyBank)
    }
    class Account {
        +belongsToMany(PiggyBank)
    }
    class PiggyBank {
        +string target_amount
        +date target_date
        +belongsTo(TransactionCurrency)
        +belongsToMany(Account)
        +hasMany(PiggyBankEvent)
        +hasMany(PiggyBankRepetition)
    }
    class AccountPiggyBankPivot {
        +string current_amount
        +string native_current_amount
    }
    class PiggyBankEvent {
        +string amount
        +belongsTo(PiggyBank)
        +belongsTo(TransactionJournal)
    }
    class PiggyBankRepetition {
        +string current_amount
        +belongsTo(PiggyBank)
    }

    User "1" --> "*" PiggyBank : owns
    PiggyBank "*" --> "*" Account : linked_via_pivot
    Account "1" --> "*" AccountPiggyBankPivot : has
    PiggyBank "1" --> "*" AccountPiggyBankPivot : has
    PiggyBank "1" --> "*" PiggyBankEvent : tracks
    PiggyBank "1" --> "*" PiggyBankRepetition : repeats
```
Sources: [database/migrations/2024_11_30_075826_multi_piggy.php:83-141](), [app/Models/PiggyBank.php:90-129]()

---

## 2. Logic, Repetitions, and Events

Piggy bank balance operations are handled through the `ModifiesPiggyBanks` trait, which encapsulates amount verification, currency conversion, and event dispatching.

### Balance Modifications and Events
* **`addAmount()`**: Updates the pivot table `current_amount` and computes `native_current_amount` via `ExchangeRateConverter` if currencies differ [app/Repositories/PiggyBank/ModifiesPiggyBanks.php:52-67](). Dispatches the `PiggyBankAmountIsChanged` event [app/Repositories/PiggyBank/ModifiesPiggyBanks.php:70-70]().
* **`canAddAmount()`**: Validates whether the requested addition exceeds funds available on the asset account or the remaining target amount [app/Repositories/PiggyBank/ModifiesPiggyBanks.php:92-116]().
* **`destroy()`**: Cleans up object group syncs, associated attachments via `AttachmentRepositoryInterface`, events, repetitions, and notes before deleting the model [app/Repositories/PiggyBank/ModifiesPiggyBanks.php:128-145]().

```mermaid
sequenceDiagram
    participant C as AmountController
    participant R as ModifiesPiggyBanks
    participant P as account_piggy_bank (Pivot)
    participant E as PiggyBankAmountIsChanged

    C->>R: addAmount(piggyBank, account, amount)
    R->>R: canAddAmount(piggyBank, account, amount)
    R->>P: Update current_amount & native_current_amount
    R->>E: event(PiggyBankAmountIsChanged)
    R-->>C: Return true (Success)
```
Sources: [app/Repositories/PiggyBank/ModifiesPiggyBanks.php:52-116]()

---

## 3. UI Controllers and Object Group Management

Piggy banks are managed through dedicated controllers handling views, ordering, and balance updates. Object groups organize piggy banks visually on the dashboard and index views.

### Controller Architecture
* **`IndexController`**: Renders the overview index (`piggy-banks.index`), coordinating object group organization (`OrganisesObjectGroups`), cleaning up empty groups, calculating sums, and enriching accounts and piggy banks (`PiggyBankEnrichment`, `AccountEnrichment`) [app/Http/Controllers/PiggyBank/IndexController.php:50-93](). It also exposes `setOrder()` for sorting via AJAX [app/Http/Controllers/PiggyBank/IndexController.php:98-111]().
* **`CreateController` & `EditController`**: Handle creation, pre-filling, validation redirection, history resets, and attachment saving [app/Http/Controllers/PiggyBank/CreateController.php:70-132](), [app/Http/Controllers/PiggyBank/EditController.php:70-153]().
* **`AmountController`**: Manages deposit/withdrawal screens (`add`, `addMobile`) and processes incoming multi-account POST requests (`postAdd`) while checking account limits [app/Http/Controllers/PiggyBank/AmountController.php:69-177]().

```mermaid
classDiagram
    class Controller {
        +__construct()
    }
    class IndexController {
        +index()
        +setOrder(Request, PiggyBank)
        -collectAccounts(Collection)
        -groupPiggyBanks(Collection)
        -makeSums(array)
    }
    class CreateController {
        +create(Request)
        +store(PiggyBankStoreRequest)
    }
    class EditController {
        +edit(PiggyBank)
        +resetHistory(PiggyBank)
        +update(PiggyBankUpdateRequest, PiggyBank)
    }
    class AmountController {
        +add(PiggyBank)
        +addMobile(PiggyBank)
        +postAdd(Request, PiggyBank)
    }

    Controller <|-- IndexController
    Controller <|-- CreateController
    Controller <|-- EditController
    Controller <|-- AmountController
```
Sources: [app/Http/Controllers/PiggyBank/IndexController.php:48-188](), [app/Http/Controllers/PiggyBank/CreateController.php:42-133](), [app/Http/Controllers/PiggyBank/EditController.php:42-154](), [app/Http/Controllers/PiggyBank/AmountController.php:43-177]()

---

## 4. API Requests and Validation Rules

API endpoints and internal form requests leverage comprehensive rules to ensure data integrity, valid account association types, and currency matching.

* **`StoreRequest`**: Validates required names, array of accounts with numeric IDs, target amounts, start/target dates, and currency IDs [app/Api/V1/Requests/Models/PiggyBank/StoreRequest.php:73-88](). In `withValidator()`, it ensures that attached accounts belong to valid piggy bank account types (asset/liability) and match currency constraints unless multi-currency is enabled [app/Api/V1/Requests/Models/PiggyBank/StoreRequest.php:93-128]().
* **`UpdateRequest`**: Validates partial updates, unique names per user, and pivot amount constraints using custom rules such as `LessThanPiggyTarget`, `IsValidPositiveAmount`, and `IsEnoughInAccounts` [app/Api/V1/Requests/Models/PiggyBank/UpdateRequest.php:73-94]().

Sources: [app/Api/V1/Requests/Models/PiggyBank/StoreRequest.php:70-132](), [app/Api/V1/Requests/Models/PiggyBank/UpdateRequest.php:39-95]()

---

# Page: Webhooks and Notifications

# Webhooks and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Webhook/AttemptController.php](app/Api/V1/Controllers/Webhook/AttemptController.php)
- [app/Api/V1/Controllers/Webhook/DestroyController.php](app/Api/V1/Controllers/Webhook/DestroyController.php)
- [app/Api/V1/Controllers/Webhook/MessageController.php](app/Api/V1/Controllers/Webhook/MessageController.php)
- [app/Api/V1/Controllers/Webhook/ShowController.php](app/Api/V1/Controllers/Webhook/ShowController.php)
- [app/Api/V1/Controllers/Webhook/StoreController.php](app/Api/V1/Controllers/Webhook/StoreController.php)
- [app/Api/V1/Controllers/Webhook/SubmitController.php](app/Api/V1/Controllers/Webhook/SubmitController.php)
- [app/Api/V1/Controllers/Webhook/UpdateController.php](app/Api/V1/Controllers/Webhook/UpdateController.php)
- [app/Api/V1/Requests/Models/Webhook/CreateRequest.php](app/Api/V1/Requests/Models/Webhook/CreateRequest.php)
- [app/Api/V1/Requests/Models/Webhook/UpdateRequest.php](app/Api/V1/Requests/Models/Webhook/UpdateRequest.php)
- [app/Enums/WebhookDelivery.php](app/Enums/WebhookDelivery.php)
- [app/Enums/WebhookResponse.php](app/Enums/WebhookResponse.php)
- [app/Enums/WebhookTrigger.php](app/Enums/WebhookTrigger.php)
- [app/Generator/Webhook/StandardMessageGenerator.php](app/Generator/Webhook/StandardMessageGenerator.php)
- [app/Helpers/Webhook/Sha3SignatureGenerator.php](app/Helpers/Webhook/Sha3SignatureGenerator.php)
- [app/Http/Controllers/Webhooks/CreateController.php](app/Http/Controllers/Webhooks/CreateController.php)
- [app/Http/Controllers/Webhooks/DeleteController.php](app/Http/Controllers/Webhooks/DeleteController.php)
- [app/Http/Controllers/Webhooks/EditController.php](app/Http/Controllers/Webhooks/EditController.php)
- [app/Http/Controllers/Webhooks/IndexController.php](app/Http/Controllers/Webhooks/IndexController.php)
- [app/Http/Controllers/Webhooks/ShowController.php](app/Http/Controllers/Webhooks/ShowController.php)
- [app/Jobs/SendWebhookMessage.php](app/Jobs/SendWebhookMessage.php)
- [app/Notifications/Admin/UnknownUserLoginAttempt.php](app/Notifications/Admin/UnknownUserLoginAttempt.php)
- [app/Notifications/Admin/UserInvitation.php](app/Notifications/Admin/UserInvitation.php)
- [app/Notifications/Admin/UserRegistration.php](app/Notifications/Admin/UserRegistration.php)
- [app/Notifications/Admin/VersionCheckResult.php](app/Notifications/Admin/VersionCheckResult.php)
- [app/Notifications/Security/UserFailedLoginAttempt.php](app/Notifications/Security/UserFailedLoginAttempt.php)
- [app/Notifications/Test/OwnerTestNotificationEmail.php](app/Notifications/Test/OwnerTestNotificationEmail.php)
- [app/Notifications/Test/UserTestNotificationEmail.php](app/Notifications/Test/UserTestNotificationEmail.php)
- [app/Notifications/User/BillReminder.php](app/Notifications/User/BillReminder.php)
- [app/Notifications/User/NewAccessToken.php](app/Notifications/User/NewAccessToken.php)
- [app/Notifications/User/RuleActionFailed.php](app/Notifications/User/RuleActionFailed.php)
- [app/Notifications/User/TransactionCreation.php](app/Notifications/User/TransactionCreation.php)
- [app/Notifications/User/UserLogin.php](app/Notifications/User/UserLogin.php)
- [app/Notifications/User/UserNewPassword.php](app/Notifications/User/UserNewPassword.php)
- [app/Notifications/User/UserRegistration.php](app/Notifications/User/UserRegistration.php)
- [app/Repositories/Webhook/WebhookRepository.php](app/Repositories/Webhook/WebhookRepository.php)
- [app/Services/Webhook/StandardWebhookSender.php](app/Services/Webhook/StandardWebhookSender.php)
- [app/Support/Request/ValidatesWebhooks.php](app/Support/Request/ValidatesWebhooks.php)
- [app/Transformers/WebhookTransformer.php](app/Transformers/WebhookTransformer.php)
- [config/webhooks.php](config/webhooks.php)
- [resources/lang/en_US/api.php](resources/lang/en_US/api.php)
- [resources/lang/en_US/email.php](resources/lang/en_US/email.php)
- [resources/lang/en_US/errors.php](resources/lang/en_US/errors.php)

</details>



This page details Firefly III's webhook system for external HTTP callbacks and its notification system, which supports email, Slack, Pushover, and Ntfy. It also covers the underlying event/listener architecture that drives these features.

## Webhooks

Webhooks in Firefly III allow users to configure external HTTP callbacks that are triggered by specific events within the application. This enables integration with other services and custom automation.

### Webhook Configuration and Management

Webhooks are managed through the API and the web interface.
The `FireflyIII\Api\V1\Controllers\Webhook\ShowController` handles listing and showing individual webhooks [app/Api/V1/Controllers/Webhook/ShowController.php:73-139]().
- `index()`: Retrieves a paginated list of all webhooks for the authenticated user [app/Api/V1/Controllers/Webhook/ShowController.php:73-107]().
- `show(Webhook $webhook)`: Displays details of a specific webhook [app/Api/V1/Controllers/Webhook/ShowController.php:115-139]().

Creation and update of webhooks are handled by repository logic [app/Repositories/Webhook/WebhookRepository.php:97-152]() and validation requests like `FireflyIII\Api\V1\Requests\Models\Webhook\UpdateRequest` [app/Api/V1/Requests/Models/Webhook/UpdateRequest.php:40-95](). These requests validate fields such as `title`, `active` status, `url`, and the associated `triggers`, `responses`, and `deliveries`.
- The `IsValidWebhookUrl` rule [app/Rules/Webhook/IsValidWebhookUrl.php:22-40]() ensures that the provided URL is valid and adheres to allowed protocols configured in `firefly.valid_url_protocols`.

Sources:
- [app/Api/V1/Controllers/Webhook/ShowController.php:73-139]()
- [app/Api/V1/Requests/Models/Webhook/UpdateRequest.php:40-95]()
- [app/Repositories/Webhook/WebhookRepository.php:97-152]()

### Webhook Triggers and Responses

Webhooks are activated by specific events, known as "triggers". When a trigger occurs, Firefly III generates a message and attempts to send it to the configured webhook URL.

The `FireflyIII\Enums\WebhookTrigger` enum defines the possible events that can trigger a webhook.
The `FireflyIII\Enums\WebhookResponse` enum defines the type of data that will be included in the webhook payload.

The `StandardMessageGenerator` class [app/Generator/Webhook/StandardMessageGenerator.php:56-110]() is responsible for generating the actual webhook messages based on the triggered event and the desired response type.
- It takes a collection of objects (`$objects`), a `WebhookTrigger` (`$trigger`), and the `User` (`$user`) as input.
- The `generateMessage()` method [app/Generator/Webhook/StandardMessageGenerator.php:130-178]() constructs the JSON payload for the webhook. The structure of the `content` field within the payload varies depending on the `WebhookResponse` type (e.g., `BUDGET`, `TRANSACTION`).

#### Webhook Message Generation Flow

```mermaid
graph TD
    A["EventOccurs"] --> B{"IsThereConfiguredWebhook"};
    B -- Yes --> C["FireflyIII\Generator\Webhook\StandardMessageGenerator"];
    C -- "setTrigger,setObjects,setWebhooks" --> D["generateMessages()"];
    D --> E{"ForEachWebhookAndObject"};
    E --> F["generateMessage(Webhook,Model)"];
    F --> G{"DetermineWebhookResponse"};
    G -- "BUDGET" --> H["TransformBudgetModel"];
    G -- "TRANSACTION" --> I["TransformTransactionGroupModel"];
    H & I --> J["ConstructBasicMessagePayload"];
    J --> K["FireflyIII\Models\WebhookMessageCreated"];
    K --> L["QueueSendWebhookMessageJob"];
```
Sources:
- [app/Generator/Webhook/StandardMessageGenerator.php:56-110]()
- [app/Generator/Webhook/StandardMessageGenerator.php:130-178]()
- [app/Enums/WebhookTrigger.php]()
- [app/Enums/WebhookResponse.php]()

### Webhook Message Sending

Once a `WebhookMessage` is generated, it is queued for sending. The `SendWebhookMessage` job [app/Jobs/SendWebhookMessage.php:30-50]() dispatches the actual sending process.
The `StandardWebhookSender` class [app/Services/Webhook/StandardWebhookSender.php:45-167]() handles the HTTP request to the external webhook URL.
- It uses GuzzleHttp client to send a POST request [app/Services/Webhook/StandardWebhookSender.php:127-131]().
- The request body contains the JSON payload generated by `StandardMessageGenerator`.
- A `Signature` header is added to the request, generated by `Sha3SignatureGenerator` [app/Helpers/Webhook/Sha3SignatureGenerator.php:30-50](), to allow the receiving end to verify the authenticity of the message.
- Webhook attempts are logged in the `webhook_attempts` table via `WebhookAttempt` model [app/Models/WebhookAttempt.php:22-30](), recording the status code and any logs [app/Services/Webhook/StandardWebhookSender.php:84-88]().

#### Webhook Sending Flow

```mermaid
graph TD
    A["WebhookMessageCreated"] --> B["QueueFireflyIII\Jobs\SendWebhookMessage"];
    B --> C["FireflyIII\Services\Webhook\StandardWebhookSender"];
    C -- "setMessage(WebhookMessage)" --> D["send()"];
    D --> E["ValidateWebhookUrl(IsValidWebhookUrl)"];
    E --> F["GenerateSignature(Sha3SignatureGenerator)"];
    F --> G["ConstructHttpRequest(GuzzleHttp\Client)"];
    G -- "POST request with JSON and Signature" --> H["ExternalWebhookUrl"];
    H -- Response --> I{"HandleResponse"};
    I -- Success --> J["MarkWebhookMessageAsSent"];
    I -- Failure --> K["LogErrorMessage"];
    K --> L["CreateWebhookAttemptRecord"];
    L --> M["MarkWebhookMessageAsErrored"];
```
Sources:
- [app/Jobs/SendWebhookMessage.php:30-50]()
- [app/Services/Webhook/StandardWebhookSender.php:45-167]()
- [app/Services/Webhook/StandardWebhookSender.php:127-131]()
- [app/Helpers/Webhook/Sha3SignatureGenerator.php:30-50]()
- [app/Models/WebhookAttempt.php:22-30]()
- [app/Services/Webhook/StandardWebhookSender.php:84-88]()
- [app/Rules/Webhook/IsValidWebhookUrl.php:22-40]()

## Notifications

Firefly III uses a flexible notification system to inform users and administrators about various events. This system leverages Laravel's notification features and supports multiple channels: email, Slack, Pushover, and Ntfy.

### Notification Channels

The `FireflyIII\Notifications\ReturnsAvailableChannels` trait [app/Notifications/ReturnsAvailableChannels.php:22-40]() determines which notification channels are available for a given notification type (user or owner). This is based on user preferences and system configuration.

Each notification class extends `Illuminate\Notifications\Notification` and implements methods like `toMail()`, `toSlack()`, `toPushover()`, and potentially `toNtfy()` to define how the notification should be formatted for each channel.

#### Email Notifications

Email notifications are generated using `Illuminate\Notifications\Messages\MailMessage`. They often use Markdown views for templating, such as `emails.token-created` for new access token notifications [app/Notifications/User/NewAccessToken.php:53-71]() or `emails.owner.unknown-user` for unknown user login attempts [app/Notifications/Admin/UnknownUserLoginAttempt.php:57-76]().
The content of these emails is typically translated using `trans()` helper, referencing keys in `resources/lang/en_US/email.php` [resources/lang/en_US/email.php:25-91]().

#### Slack Notifications

Slack notifications are sent using `Illuminate\Notifications\Messages\SlackMessage` [app/Notifications/User/NewAccessToken.php:84-87](). They typically contain a simple content string.

#### Pushover Notifications

Pushover notifications use `NotificationChannels\Pushover\PushoverMessage` [app/Notifications/User/NewAccessToken.php:76-79](). They include a title and a body.

#### Ntfy Notifications

Ntfy support is designed to use `NotificationChannels\Ntfy\Message` to send notifications to Ntfy topics [app/Notifications/User/UserLogin.php:72-83]().

Sources:
- [app/Notifications/ReturnsAvailableChannels.php:22-40]()
- [app/Notifications/User/NewAccessToken.php:53-87]()
- [app/Notifications/Admin/UnknownUserLoginAttempt.php:57-76]()
- [app/Notifications/User/UserLogin.php:72-83]()
- [resources/lang/en_US/email.php:25-91]()

### Key Notification Types

Firefly III sends notifications for a variety of events:

- **User Login from New IP**: Notifies a user when their account is accessed from an unfamiliar IP address. Handled by `FireflyIII\Notifications\User\UserLogin` [app/Notifications/User/UserLogin.php:40-116]().
- **New Access Token Created**: Alerts a user when a new API access token is generated for their account. Handled by `FireflyIII\Notifications\User\NewAccessToken` [app/Notifications/User/NewAccessToken.php:41-101]().
- **Failed Login Attempts**: Informs a user about failed login attempts on their account. Handled by `FireflyIII\Notifications\Security\UserFailedLoginAttempt` [app/Notifications/Security/UserFailedLoginAttempt.php:38-124]().
- **Unknown User Login Attempts**: Notifies the administrator about login attempts by unknown users. Handled by `FireflyIII\Notifications\Admin\UnknownUserLoginAttempt` [app/Notifications/Admin/UnknownUserLoginAttempt.php:38-129]().
- **User Registration**: Informs the administrator about new user registrations. Handled by `FireflyIII\Notifications\Admin\UserRegistration` [app/Notifications/Admin/UserRegistration.php:42-124]().

Sources:
- [app/Notifications/User/UserLogin.php:40-116]()
- [app/Notifications/User/NewAccessToken.php:41-101]()
- [app/Notifications/Security/UserFailedLoginAttempt.php:38-124]()
- [app/Notifications/Admin/UnknownUserLoginAttempt.php:38-129]()
- [app/Notifications/Admin/UserRegistration.php:42-124]()

### Event and Listener Architecture

Firefly III uses Laravel's event and listener system to trigger notifications and webhooks. When a significant event occurs, an event is dispatched, and listeners react to these events.

#### Notification System Overview

```mermaid
graph TD
    subgraph "FireflyIIIApplication"
        A["ApplicationEvent(UserLogin,NewAccessToken)"] --> B["EventDispatcher"];
        B --> C{"ListenersPipeline"};
        C --> D["FireflyIII\Listeners\Security\*"];
        C --> E["FireflyIII\Listeners\Model\*"];
    end

    subgraph "NotificationSystem"
        D --> G["FireflyIII\Notifications\User\UserLogin"];
        E --> H["FireflyIII\Notifications\User\NewAccessToken"];
        G & H --> J{"NotificationChannels"};
        J -- Email --> K["MailMessage"];
        J -- Slack --> L["SlackMessage"];
        J -- Pushover --> M["PushoverMessage"];
        J -- Ntfy --> N["NtfyMessage"];
    end
```
Sources:
- [app/Notifications/User/UserLogin.php:40-116]()
- [app/Notifications/User/NewAccessToken.php:41-101]()
- [app/Notifications/Security/UserFailedLoginAttempt.php:38-124]()

---

# Page: Attachments and File Storage

# Attachments and File Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Helpers/Attachments/AttachmentHelper.php](app/Helpers/Attachments/AttachmentHelper.php)
- [app/Helpers/Attachments/AttachmentHelperInterface.php](app/Helpers/Attachments/AttachmentHelperInterface.php)
- [app/Http/Controllers/AttachmentController.php](app/Http/Controllers/AttachmentController.php)
- [app/Repositories/Attachment/AttachmentRepository.php](app/Repositories/Attachment/AttachmentRepository.php)
- [app/Repositories/Attachment/AttachmentRepositoryInterface.php](app/Repositories/Attachment/AttachmentRepositoryInterface.php)

</details>



This page documents the technical implementation of file attachments and filesystem storage within Firefly III. It covers the `AttachmentHelper` [app/Helpers/Attachments/AttachmentHelper.php:53](), the `AttachmentRepository` [app/Repositories/Attachment/AttachmentRepository.php:45](), web and API upload/download request flows, polymorphic attachable models, and the underlying Laravel filesystem disk configuration used for secure file persistence.

Sources: 
- `app/Helpers/Attachments/AttachmentHelper.php:1-211`
- `app/Repositories/Attachment/AttachmentRepository.php:1-181`

---

## Filesystem Disks and Storage Configuration

Firefly III leverages Laravel's Flysystem abstraction layer via `Illuminate\Support\Facades\Storage` to manage files. For file attachments, the application relies primarily on the `upload` disk.

*   `AttachmentHelper` initializes the filesystem disk using `Storage::disk('upload')` [app/Helpers/Attachments/AttachmentHelper.php:73]().
*   `AttachmentRepository` interacts with the same disk for file presence checks (`exists`), content retrieval (`getContent`), and file deletion (`destroy`) [app/Repositories/Attachment/AttachmentRepository.php:52]().
*   Configuration parameters such as `firefly.maxUploadSize` and `firefly.allowedMimes` govern upload validation bounds [app/Helpers/Attachments/AttachmentHelper.php:68]().

Sources:
- `app/Helpers/Attachments/AttachmentHelper.php:61-74`
- `app/Repositories/Attachment/AttachmentRepository.php:52-101`

---

## Attachable Models and Polymorphic Architecture

Attachments in Firefly III are represented by the `Attachment` model and bound to various financial entities via a polymorphic relationship (`attachable_type` and `attachable_id`). 

The `AttachmentRepository::update()` method explicitly handles updating these polymorphic associations when re-assigning an attachment to a different model instance [app/Repositories/Attachment/AttachmentRepository.php:143]():

```php
if (array_key_exists('attachable_type', $data) && array_key_exists('attachable_id', $data)) {
    $attachment->attachable_id   = (int) $data['attachable_id'];
    $attachment->attachable_type = sprintf('FireflyIII\Models\%s', $data['attachable_type']);
}
```[app/Repositories/Attachment/AttachmentRepository.php:143-146]()

Sources:
- `app/Repositories/Attachment/AttachmentRepository.php:132-155`

---

## Key Classes and Interfaces

The subsystem architecture separates request handling, business logic persistence, and raw file manipulation across distinct classes:

| Class / Interface | Path | Role |
| :--- | :--- | :--- |
| `AttachmentController` | `app/Http/Controllers/AttachmentController.php` | Handles HTTP web routes for index, view, edit, download, and delete actions. |
| `AttachmentRepositoryInterface` | `app/Repositories/Attachment/AttachmentRepositoryInterface.php` | Contract defining database operations, note management, and data retrieval for attachments. |
| `AttachmentRepository` | `app/Repositories/Attachment/AttachmentRepository.php` | Concrete implementation of `AttachmentRepositoryInterface` using user groups and storage disks. |
| `AttachmentHelperInterface` | `app/Helpers/Attachments/AttachmentHelperInterface.php` | Contract defining helper utilities for file validation, streaming, and temporary file management. |
| `AttachmentHelper` | `app/Helpers/Attachments/AttachmentHelper.php` | Concrete implementation handling encryption/decryption (`Crypt`), MIME type verification, and size checking. |

Sources:
- `app/Http/Controllers/AttachmentController.php:40-60`
- `app/Repositories/Attachment/AttachmentRepository.php:45-50`
- `app/Repositories/Attachment/AttachmentRepositoryInterface.php:34-45`
- `app/Helpers/Attachments/AttachmentHelper.php:50-75`
- `app/Helpers/Attachments/AttachmentHelper.php:1-69`

### Component Interaction Architecture

```mermaid
graph TD
    sub5["HTTP Request Space"]
    sub6["Repository & Helper Space"]
    sub7["Storage & DB Space"]

    sub5 -->|HTTP GET/POST| AC["FireflyIII\Http\Controllers\AttachmentController"]
    AC -->|Calls Interface| ARI["FireflyIII\Repositories\Attachment\AttachmentRepositoryInterface"]
    ARI -.->|Implemented By| AR["FireflyIII\Repositories\Attachment\AttachmentRepository"]
    
    AR -->|Uses Helper| AHI["FireflyIII\Helpers\Attachments\AttachmentHelperInterface"]
    AHI -.->|Implemented By| AH["FireflyIII\Helpers\Attachments\AttachmentHelper"]
    
    AH -->|Storage Facade| SD["Storage::disk('upload')"]
    AH -->|Encryption| Crypt["Illuminate\Support\Facades\Crypt"]
    AR -->|Eloquent Model| AM["FireflyIII\Models\Attachment"]

    sub5["HTTP Request Space"]
    sub6["Repository & Helper Space"]
    sub7["Storage & DB Space"]
```
*Figure 1: Component relationship bridging web requests, repository services, helper utilities, and Laravel storage abstractions.*

Sources:
- `app/Http/Controllers/AttachmentController.php:40-60`
- `app/Repositories/Attachment/AttachmentRepository.php:45-50`
- `app/Helpers/Attachments/AttachmentHelper.php:50-75`

---

## Upload and Download Flow

The file lifecycle involves validation, encryption/decryption, and stream handling. 

### Download & View Flow
When a user requests an attachment via `AttachmentController::download()` [app/Http/Controllers/AttachmentController.php:98]() or `AttachmentController::view()` [app/Http/Controllers/AttachmentController.php:190]():
1. The repository checks file existence via `AttachmentRepository::exists()` [app/Repositories/Attachment/AttachmentRepository.php:69]().
2. Content is read from disk and decrypted using Laravel's `Crypt::decrypt()` inside `AttachmentRepository::getContent()` [app/Repositories/Attachment/AttachmentRepository.php:82]() or `AttachmentHelper::getAttachmentContent()` [app/Helpers/Attachments/AttachmentHelper.php:79](). If decryption fails (e.g., unencrypted API uploads), it falls back to raw content [app/Helpers/Attachments/AttachmentHelper.php:83]().
3. An HTTP response is compiled with appropriate headers (`Content-Type: application/octet-stream`, `Content-Disposition`) [app/Http/Controllers/AttachmentController.php:105]().

### API Upload Flow
When files are uploaded via the REST API, `AttachmentHelper::saveAttachmentFromApi()` [app/Helpers/Attachments/AttachmentHelper.php:128]() executes the following sequence:
1. Creates a temporary file resource via `tmpfile()` [app/Helpers/Attachments/AttachmentHelper.php:133]().
2. Validates the MIME type using `finfo_open()` and `finfo_file()` against allowed mimes [app/Helpers/Attachments/AttachmentHelper.php:158]().
3. Writes content to the `upload` disk [app/Helpers/Attachments/AttachmentHelper.php:178]().
4. Updates database attributes (`md5`, `mime`, `size`, `uploaded = true`) on the `Attachment` model [app/Helpers/Attachments/AttachmentHelper.php:186]().

### Attachment Lifecycle Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Client as "Browser / API Client"
    participant Ctrl as "FireflyIII\Http\Controllers\AttachmentController"
    participant Repo as "FireflyIII\Repositories\Attachment\AttachmentRepository"
    participant Helper as "FireflyIII\Helpers\Attachments\AttachmentHelper"
    participant Disk as "Storage::disk('upload')"

    Note over Client,Disk: Download / View Flow
    Client->>Ctrl: GET /attachments/download/{id}
    Ctrl->>Repo: getContent(Attachment $attachment)
    Repo->>Disk: exists(fileName())
    Disk-->>Repo: true
    Repo->>Disk: get(fileName())
    Disk-->>Repo: encryptedContent
    Repo->>Repo: Crypt::decrypt(encryptedContent)
    Repo-->>Ctrl: unencryptedContent
    Ctrl-->>Client: LaravelResponse (binary stream)

    Note over Client,Disk: API Store Flow
    Client->>Helper: saveAttachmentFromApi(Attachment $attachment, string $content)
    Helper->>Helper: tmpfile() & finfo_file() MIME check
    Helper->>Disk: put(file, content)
    Disk-->>Helper: success
    Helper->>Helper: md5_file() & model->save()
    Helper-->>Client: boolean (true/false)
```
*Figure 2: Sequence diagram illustrating interaction points across controllers, repositories, helpers, and filesystem disks during download and API upload operations.*

Sources:
- `app/Http/Controllers/AttachmentController.php:98-123`
- `app/Http/Controllers/AttachmentController.php:190-210`
- `app/Repositories/Attachment/AttachmentRepository.php:69-101`
- `app/Helpers/Attachments/AttachmentHelper.php:79-91`
- `app/Helpers/Attachments/AttachmentHelper.php:128-195`

---

# Page: API and Integration

# API and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Autocomplete/AccountController.php](app/Api/V1/Controllers/Autocomplete/AccountController.php)
- [app/Api/V1/Controllers/Autocomplete/BillController.php](app/Api/V1/Controllers/Autocomplete/BillController.php)
- [app/Api/V1/Controllers/Autocomplete/BudgetController.php](app/Api/V1/Controllers/Autocomplete/BudgetController.php)
- [app/Api/V1/Controllers/Autocomplete/CategoryController.php](app/Api/V1/Controllers/Autocomplete/CategoryController.php)
- [app/Api/V1/Controllers/Autocomplete/CurrencyController.php](app/Api/V1/Controllers/Autocomplete/CurrencyController.php)
- [app/Api/V1/Controllers/Autocomplete/ObjectGroupController.php](app/Api/V1/Controllers/Autocomplete/ObjectGroupController.php)
- [app/Api/V1/Controllers/Autocomplete/PiggyBankController.php](app/Api/V1/Controllers/Autocomplete/PiggyBankController.php)
- [app/Api/V1/Controllers/Autocomplete/RecurrenceController.php](app/Api/V1/Controllers/Autocomplete/RecurrenceController.php)
- [app/Api/V1/Controllers/Autocomplete/RuleController.php](app/Api/V1/Controllers/Autocomplete/RuleController.php)
- [app/Api/V1/Controllers/Autocomplete/RuleGroupController.php](app/Api/V1/Controllers/Autocomplete/RuleGroupController.php)
- [app/Api/V1/Controllers/Autocomplete/TagController.php](app/Api/V1/Controllers/Autocomplete/TagController.php)
- [app/Api/V1/Controllers/Autocomplete/TransactionController.php](app/Api/V1/Controllers/Autocomplete/TransactionController.php)
- [app/Api/V1/Controllers/Autocomplete/TransactionTypeController.php](app/Api/V1/Controllers/Autocomplete/TransactionTypeController.php)
- [app/Api/V1/Controllers/Controller.php](app/Api/V1/Controllers/Controller.php)
- [app/Support/ExpandedForm.php](app/Support/ExpandedForm.php)
- [app/Support/JsonApi/Enrichments/AccountEnrichment.php](app/Support/JsonApi/Enrichments/AccountEnrichment.php)
- [app/Support/JsonApi/Enrichments/BudgetEnrichment.php](app/Support/JsonApi/Enrichments/BudgetEnrichment.php)
- [app/Support/Navigation.php](app/Support/Navigation.php)
- [app/Support/Request/ConvertsDataTypes.php](app/Support/Request/ConvertsDataTypes.php)
- [app/Transformers/AccountTransformer.php](app/Transformers/AccountTransformer.php)
- [app/Transformers/AttachmentTransformer.php](app/Transformers/AttachmentTransformer.php)
- [app/Transformers/AvailableBudgetTransformer.php](app/Transformers/AvailableBudgetTransformer.php)
- [app/Transformers/BillTransformer.php](app/Transformers/BillTransformer.php)
- [app/Transformers/BudgetLimitTransformer.php](app/Transformers/BudgetLimitTransformer.php)
- [app/Transformers/BudgetTransformer.php](app/Transformers/BudgetTransformer.php)
- [app/Transformers/CategoryTransformer.php](app/Transformers/CategoryTransformer.php)
- [app/Transformers/PiggyBankEventTransformer.php](app/Transformers/PiggyBankEventTransformer.php)
- [app/Transformers/PiggyBankTransformer.php](app/Transformers/PiggyBankTransformer.php)
- [app/Transformers/RecurrenceTransformer.php](app/Transformers/RecurrenceTransformer.php)
- [app/Transformers/TagTransformer.php](app/Transformers/TagTransformer.php)
- [app/Transformers/UserTransformer.php](app/Transformers/UserTransformer.php)

</details>



This page provides an overview of Firefly III's REST API (V1) and its integration capabilities. The API enables programmatic interaction with financial data through structured controllers, request validation, Fractal-based transformers, and data enrichment pipelines.

For deep technical details, see the child pages:
- [REST API Endpoints](#5.1) (including [Transformers and Enrichments](#5.1.1))
- [API Authentication and OAuth](#5.2)
- [Data Export and Import](#5.3)

---

## API Architecture and Base Controller

The V1 REST API is built on top of Laravel and relies on a common base controller class (`FireflyIII\Api\V1\Controllers\Controller`) which extends Laravel's base controller [app/Api/V1/Controllers/Controller.php:43-59](). The base controller handles global middleware, checks incoming `Accept` headers (supporting `application/json` and `application/vnd.api+json`), manages language and locale settings, and sets up League Fractal managers configured with a `JsonApiSerializer` [app/Api/V1/Controllers/Controller.php:83-175]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Developer/Integrator"]
        Action["'Fetch Accounts API List'"]
    end

    subgraph "Code Entity Space"
        Route["routes/api.php"]
        BaseCtrl["FireflyIII\Api\V1\Controllers\Controller"]
        Manager["League\Fractal\Manager"]
        Serializer["League\Fractal\Serializer\JsonApiSerializer"]
        Transformer["FireflyIII\Transformers\AccountTransformer"]
    end

    User -- "HTTP GET /api/v1/accounts" --> Route
    Route --> BaseCtrl
    BaseCtrl -- "getManager()" --> Manager
    Manager -- "setSerializer()" --> Serializer
    BaseCtrl -- "jsonApiList()" --> Transformer
    Transformer -- "JSON API Response" --> User
```
Sources: [app/Api/V1/Controllers/Controller.php:59-175]()

---

## Request Validation and Data Conversion

API endpoints validate incoming payloads and query parameters using specialized request validation classes. These requests leverage traits such as `ConvertsDataTypes` to sanitize string inputs, strip control characters, clean IBANs, and parse sort/filter parameters [app/Support/Request/ConvertsDataTypes.php:40-44](). 

Parameters like pagination boundaries (`page`), date ranges (`start`, `end`), and filtering parameters are automatically cast and bound before reaching the underlying repository methods.

Sources: [app/Support/Request/ConvertsDataTypes.php:40-212]()

---

## Transformers and Enrichments

All API responses are formatted using Fractal-based transformers that map Eloquent models to standardized JSON API structures. 

- **AccountTransformer & AccountEnrichment:** Transforms account records, embedding balance metrics, currency configurations, and opening balances [app/Transformers/AccountTransformer.php:37-142](), while `AccountEnrichment` batch-hydrates locations, notes, and object groups [app/Support/JsonApi/Enrichments/AccountEnrichment.php:50-112]().
- **Domain Transformers:** Specialized transformers exist for other entities such as bills (`BillTransformer`), budgets (`BudgetTransformer`), categories (`CategoryTransformer`), piggy banks (`PiggyBankTransformer`), and recurring transactions (`RecurrenceTransformer`) [app/Transformers/BillTransformer.php:34-102](), [app/Transformers/BudgetTransformer.php:37-112](), [app/Transformers/CategoryTransformer.php:35-76](), [app/Transformers/PiggyBankTransformer.php:34-100](), [app/Transformers/RecurrenceTransformer.php:33-65]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["'Batch Hydrate & Transform Account'"]
    end

    subgraph "Code Entity Space"
        Enricher["FireflyIII\Support\JsonApi\Enrichments\AccountEnrichment"]
        Transformer["FireflyIII\Transformers\AccountTransformer"]
        Model["FireflyIII\Models\Account"]
    end

    Query --> Enricher
    Enricher -- "enrich()" --> Model
    Model --> Transformer
    Transformer -- "Transformed Array" --> Query
```
Sources: [app/Support/JsonApi/Enrichments/AccountEnrichment.php:50-112](), [app/Transformers/AccountTransformer.php:37-142]()

For a comprehensive list of endpoints, request validation rules, and transformer definitions, see [REST API Endpoints](#5.1).

---

## API Authentication and OAuth

Firefly III secures its API endpoints using **Laravel Passport**, supporting OAuth2 authorization code grants, personal access tokens (PATs), and CLI tokens. For detailed setup guides, token management controllers, and remote user authentication strategies, see [API Authentication and OAuth](#5.2).

Sources: [app/Api/V1/Controllers/Controller.php:83-104]()

---

## Data Export and Import

Bulk data operations, format generators (such as CSV/JSON export handlers), and data purge endpoints are managed via specialized export services. For complete details on supported formats, `ExportDataGenerator`, and batch actions, see [Data Export and Import](#5.3).

Sources: [app/Api/V1/Controllers/Controller.php:138-175]()

---

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Chart/AccountController.php](app/Api/V1/Controllers/Chart/AccountController.php)
- [app/Api/V1/Controllers/Chart/BudgetController.php](app/Api/V1/Controllers/Chart/BudgetController.php)
- [app/Api/V1/Controllers/Chart/CategoryController.php](app/Api/V1/Controllers/Chart/CategoryController.php)
- [app/Api/V1/Controllers/Data/DestroyController.php](app/Api/V1/Controllers/Data/DestroyController.php)
- [app/Api/V1/Controllers/Insight/Expense/AccountController.php](app/Api/V1/Controllers/Insight/Expense/AccountController.php)
- [app/Api/V1/Controllers/Insight/Expense/BillController.php](app/Api/V1/Controllers/Insight/Expense/BillController.php)
- [app/Api/V1/Controllers/Insight/Expense/BudgetController.php](app/Api/V1/Controllers/Insight/Expense/BudgetController.php)
- [app/Api/V1/Controllers/Insight/Expense/CategoryController.php](app/Api/V1/Controllers/Insight/Expense/CategoryController.php)
- [app/Api/V1/Controllers/Insight/Expense/PeriodController.php](app/Api/V1/Controllers/Insight/Expense/PeriodController.php)
- [app/Api/V1/Controllers/Insight/Expense/TagController.php](app/Api/V1/Controllers/Insight/Expense/TagController.php)
- [app/Api/V1/Controllers/Insight/Income/AccountController.php](app/Api/V1/Controllers/Insight/Income/AccountController.php)
- [app/Api/V1/Controllers/Insight/Income/CategoryController.php](app/Api/V1/Controllers/Insight/Income/CategoryController.php)
- [app/Api/V1/Controllers/Insight/Income/PeriodController.php](app/Api/V1/Controllers/Insight/Income/PeriodController.php)
- [app/Api/V1/Controllers/Insight/Transfer/AccountController.php](app/Api/V1/Controllers/Insight/Transfer/AccountController.php)
- [app/Api/V1/Controllers/Insight/Transfer/CategoryController.php](app/Api/V1/Controllers/Insight/Transfer/CategoryController.php)
- [app/Api/V1/Controllers/Insight/Transfer/PeriodController.php](app/Api/V1/Controllers/Insight/Transfer/PeriodController.php)
- [app/Api/V1/Controllers/Models/Account/ListController.php](app/Api/V1/Controllers/Models/Account/ListController.php)
- [app/Api/V1/Controllers/Models/Account/StoreController.php](app/Api/V1/Controllers/Models/Account/StoreController.php)
- [app/Api/V1/Controllers/Models/Account/UpdateController.php](app/Api/V1/Controllers/Models/Account/UpdateController.php)
- [app/Api/V1/Controllers/Models/Bill/ShowController.php](app/Api/V1/Controllers/Models/Bill/ShowController.php)
- [app/Api/V1/Controllers/Models/Bill/StoreController.php](app/Api/V1/Controllers/Models/Bill/StoreController.php)
- [app/Api/V1/Controllers/Models/Bill/UpdateController.php](app/Api/V1/Controllers/Models/Bill/UpdateController.php)
- [app/Api/V1/Controllers/Models/ObjectGroup/ListController.php](app/Api/V1/Controllers/Models/ObjectGroup/ListController.php)
- [app/Api/V1/Controllers/Models/PiggyBank/ListController.php](app/Api/V1/Controllers/Models/PiggyBank/ListController.php)
- [app/Api/V1/Controllers/Models/TransactionCurrency/DestroyController.php](app/Api/V1/Controllers/Models/TransactionCurrency/DestroyController.php)
- [app/Api/V1/Controllers/Models/TransactionCurrency/ListController.php](app/Api/V1/Controllers/Models/TransactionCurrency/ListController.php)
- [app/Api/V1/Controllers/Models/TransactionLinkType/DestroyController.php](app/Api/V1/Controllers/Models/TransactionLinkType/DestroyController.php)
- [app/Api/V1/Controllers/Models/TransactionLinkType/StoreController.php](app/Api/V1/Controllers/Models/TransactionLinkType/StoreController.php)
- [app/Api/V1/Controllers/Models/TransactionLinkType/UpdateController.php](app/Api/V1/Controllers/Models/TransactionLinkType/UpdateController.php)
- [app/Api/V1/Controllers/Models/UserGroup/IndexController.php](app/Api/V1/Controllers/Models/UserGroup/IndexController.php)
- [app/Api/V1/Controllers/Search/AccountController.php](app/Api/V1/Controllers/Search/AccountController.php)
- [app/Api/V1/Controllers/System/ConfigurationController.php](app/Api/V1/Controllers/System/ConfigurationController.php)
- [app/Api/V1/Requests/AggregateFormRequest.php](app/Api/V1/Requests/AggregateFormRequest.php)
- [app/Api/V1/Requests/ApiRequest.php](app/Api/V1/Requests/ApiRequest.php)
- [app/Api/V1/Requests/Data/Bulk/MoveTransactionsRequest.php](app/Api/V1/Requests/Data/Bulk/MoveTransactionsRequest.php)
- [app/Api/V1/Requests/Data/Bulk/TransactionRequest.php](app/Api/V1/Requests/Data/Bulk/TransactionRequest.php)
- [app/Api/V1/Requests/DateRangeRequest.php](app/Api/V1/Requests/DateRangeRequest.php)
- [app/Api/V1/Requests/DateRequest.php](app/Api/V1/Requests/DateRequest.php)
- [app/Api/V1/Requests/Models/Account/AccountTypeApiRequest.php](app/Api/V1/Requests/Models/Account/AccountTypeApiRequest.php)
- [app/Api/V1/Requests/Models/AvailableBudget/Request.php](app/Api/V1/Requests/Models/AvailableBudget/Request.php)
- [app/Api/V1/Requests/Models/Bill/StoreRequest.php](app/Api/V1/Requests/Models/Bill/StoreRequest.php)
- [app/Api/V1/Requests/Models/Bill/UpdateRequest.php](app/Api/V1/Requests/Models/Bill/UpdateRequest.php)
- [app/Api/V1/Requests/Models/Budget/StoreRequest.php](app/Api/V1/Requests/Models/Budget/StoreRequest.php)
- [app/Api/V1/Requests/Models/Budget/UpdateRequest.php](app/Api/V1/Requests/Models/Budget/UpdateRequest.php)
- [app/Api/V1/Requests/Models/BudgetLimit/StoreRequest.php](app/Api/V1/Requests/Models/BudgetLimit/StoreRequest.php)
- [app/Api/V1/Requests/Models/BudgetLimit/UpdateRequest.php](app/Api/V1/Requests/Models/BudgetLimit/UpdateRequest.php)
- [app/Api/V1/Requests/Models/CurrencyExchangeRate/StoreByCurrenciesRequest.php](app/Api/V1/Requests/Models/CurrencyExchangeRate/StoreByCurrenciesRequest.php)
- [app/Api/V1/Requests/Models/CurrencyExchangeRate/StoreByDateRequest.php](app/Api/V1/Requests/Models/CurrencyExchangeRate/StoreByDateRequest.php)
- [app/Api/V1/Requests/Models/Recurrence/StoreRequest.php](app/Api/V1/Requests/Models/Recurrence/StoreRequest.php)
- [app/Api/V1/Requests/Models/Recurrence/UpdateRequest.php](app/Api/V1/Requests/Models/Recurrence/UpdateRequest.php)
- [app/Api/V1/Requests/Models/Transaction/StoreRequest.php](app/Api/V1/Requests/Models/Transaction/StoreRequest.php)
- [app/Api/V1/Requests/Models/Transaction/UpdateRequest.php](app/Api/V1/Requests/Models/Transaction/UpdateRequest.php)
- [app/Api/V1/Requests/Models/TransactionCurrency/CurrencyCodeRequest.php](app/Api/V1/Requests/Models/TransactionCurrency/CurrencyCodeRequest.php)
- [app/Api/V1/Requests/PaginationRequest.php](app/Api/V1/Requests/PaginationRequest.php)
- [app/Enums/ClauseType.php](app/Enums/ClauseType.php)
- [app/Http/Controllers/Bill/ShowController.php](app/Http/Controllers/Bill/ShowController.php)
- [app/Http/Middleware/IsAdminApi.php](app/Http/Middleware/IsAdminApi.php)
- [app/Repositories/Account/OperationsRepository.php](app/Repositories/Account/OperationsRepository.php)
- [app/Repositories/Account/OperationsRepositoryInterface.php](app/Repositories/Account/OperationsRepositoryInterface.php)
- [app/Repositories/Category/NoCategoryRepository.php](app/Repositories/Category/NoCategoryRepository.php)
- [app/Repositories/Category/NoCategoryRepositoryInterface.php](app/Repositories/Category/NoCategoryRepositoryInterface.php)
- [app/Repositories/Category/OperationsRepository.php](app/Repositories/Category/OperationsRepository.php)
- [app/Repositories/Category/OperationsRepositoryInterface.php](app/Repositories/Category/OperationsRepositoryInterface.php)
- [app/Services/Internal/Update/GroupUpdateService.php](app/Services/Internal/Update/GroupUpdateService.php)
- [app/Support/Chart/Category/FrontpageChartGenerator.php](app/Support/Chart/Category/FrontpageChartGenerator.php)
- [app/Support/Request/GetRecurrenceData.php](app/Support/Request/GetRecurrenceData.php)
- [app/Validation/AutoBudget/ValidatesAutoBudgetRequest.php](app/Validation/AutoBudget/ValidatesAutoBudgetRequest.php)
- [app/Validation/CurrencyValidation.php](app/Validation/CurrencyValidation.php)
- [app/Validation/GroupValidation.php](app/Validation/GroupValidation.php)
- [app/Validation/RecurrenceValidation.php](app/Validation/RecurrenceValidation.php)
- [config/bulk.php](config/bulk.php)
- [database/factories/AccountFactory.php](database/factories/AccountFactory.php)

</details>



The V1 REST API in Firefly III provides a complete programmatic interface for managing financial entities, fetching analytics, and executing system operations. Built on top of Laravel, the API utilizes standardized RESTful patterns, `FormRequest` validation classes, repository layers, and Fractal transformers. 

For detailed information regarding Fractal transformers and the `JsonApi` enrichment pipeline (which batch-hydrates balances, notes, object groups, and currency conversions), see [Transformers and Enrichments](#5.1.1).

---

## API Architecture and Request Flow

Incoming HTTP requests are routed through the `api.v1` middleware group, passing through validation layers before reaching domain-specific controllers. Validation is managed by specialized subclasses of `FormRequest` and `AggregateFormRequest`, which enforce user ownership rules and field constraints.

Title: "API Request and Validation Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingClientRequest"] --> B["APIAuthentication"]
    end

    subgraph "CodeEntitySpace"
        B --> C["FireflyIII\Api\V1\Requests\AggregateFormRequest"]
        C --> D["FireflyIII\Api\V1\Requests\Models\Transaction\StoreRequest"]
        C --> E["FireflyIII\Api\V1\Requests\Models\Transaction\UpdateRequest"]
        D --> F["FireflyIII\Validation\GroupValidation"]
        E --> G["FireflyIII\Validation\TransactionValidation"]
        F --> H["FireflyIII\Api\V1\Controllers\Controller"]
    end
```
Sources: [app/Api/V1/Requests/AggregateFormRequest.php:32-107](), [app/Api/V1/Requests/Models/Transaction/StoreRequest.php:48-112](), [app/Api/V1/Requests/Models/Transaction/UpdateRequest.php:46-178]()

---

## Core Financial and Model CRUD Endpoints

The V1 API organizes model endpoints by financial domain. Controllers handle standard CRUD operations (`index`, `store`, `show`, `update`, `destroy`) while enforcing user group isolation. 

* **Accounts**: Managed via `FireflyIII\Api\V1\Controllers\Models\Account\ListController` and related controllers, exposing metadata, attachments, and piggy bank relations [app/Api/V1/Controllers/Models/Account/ListController.php:49-124]().
* **Transactions**: Handled via `StoreRequest` [app/Api/V1/Requests/Models/Transaction/StoreRequest.php:62-76]() and `UpdateRequest` [app/Api/V1/Requests/Models/Transaction/UpdateRequest.php:68-137](), supporting `TransactionGroup` containers and split transactions.
* **Currencies**: Handled via `FireflyIII\Api\V1\Controllers\Models\TransactionCurrency\ListController`, mapping accounts and available budgets per currency code [app/Api/V1/Controllers/Models/TransactionCurrency/ListController.php:64-153]().

Sources: [app/Api/V1/Requests/Models/Transaction/StoreRequest.php:62-137](), [app/Api/V1/Controllers/Models/Account/ListController.php:49-124](), [app/Api/V1/Controllers/Models/TransactionCurrency/ListController.php:64-153]()

---

## Chart, Insight, and Summary Endpoints

Chart and insight endpoints aggregate financial records over specific date ranges, converting multi-currency amounts into user-defined primary currencies via `ExchangeRateConverter` and `Steam` helpers.

Title: "Chart and Operations Routing"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        REQ["DateRangeQueryRequest"] --> CHART["ChartController"]
    end

    subgraph "CodeEntitySpace"
        CHART --> ACCT["FireflyIII\Api\V1\Controllers\Chart\AccountController::overview"]
        CHART --> BUDG["FireflyIII\Api\V1\Controllers\Chart\BudgetController::overview"]
        CHART --> CAT["FireflyIII\Api\V1\Controllers\Chart\CategoryController::overview"]
        ACCT --> STEAM["FireflyIII\Support\Facades\Steam::finalAccountBalanceInRange"]
        CAT --> OPS["FireflyIII\Repositories\Category\OperationsRepository::collectExpenses"]
    end
```
Sources: [app/Api/V1/Controllers/Chart/AccountController.php:48-96](), [app/Api/V1/Controllers/Chart/BudgetController.php:52-106](), [app/Api/V1/Controllers/Chart/CategoryController.php:49-151](), [app/Repositories/Category/OperationsRepository.php:42-62]()

---

## Pagination and Response Formatting

Pagination across API endpoints relies on Laravel's `LengthAwarePaginator` integrated with Fractal's `IlluminatePaginatorAdapter`. Parameters such as `limit`, `page`, `start`, and `end` are parsed from request attributes and appended to pagination link paths.

* **Pagination Headers**: Collection responses include pagination metadata blocks generated through Fractal resource managers.
* **Content Types**: Responses return `application/vnd.api+json` headers adhering to JSON:API standards.

Sources: [app/Api/V1/Controllers/Models/TransactionCurrency/ListController.php:74-126](), [app/Api/V1/Controllers/Models/Account/ListController.php:71-91]()

---

## Child Pages

- [Transformers and Enrichments](#5.1.1) — Detailed documentation on Fractal transformers for each model and the `JsonApi` Enrichment pipeline.

---

# Page: Transformers and Enrichments

# Transformers and Enrichments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Models/TransactionCurrency/ShowController.php](app/Api/V1/Controllers/Models/TransactionCurrency/ShowController.php)
- [app/Api/V1/Controllers/Models/TransactionCurrency/StoreController.php](app/Api/V1/Controllers/Models/TransactionCurrency/StoreController.php)
- [app/Api/V1/Controllers/Models/TransactionCurrency/UpdateController.php](app/Api/V1/Controllers/Models/TransactionCurrency/UpdateController.php)
- [app/Api/V1/Requests/Models/Rule/StoreRequest.php](app/Api/V1/Requests/Models/Rule/StoreRequest.php)
- [app/Api/V1/Requests/Models/Rule/UpdateRequest.php](app/Api/V1/Requests/Models/Rule/UpdateRequest.php)
- [app/Api/V1/Requests/Models/TransactionCurrency/StoreRequest.php](app/Api/V1/Requests/Models/TransactionCurrency/StoreRequest.php)
- [app/Api/V1/Requests/Models/TransactionCurrency/UpdateRequest.php](app/Api/V1/Requests/Models/TransactionCurrency/UpdateRequest.php)
- [app/Api/V1/Requests/Models/TransactionLink/StoreRequest.php](app/Api/V1/Requests/Models/TransactionLink/StoreRequest.php)
- [app/Api/V1/Requests/Models/TransactionLink/UpdateRequest.php](app/Api/V1/Requests/Models/TransactionLink/UpdateRequest.php)
- [app/Api/V1/Requests/System/UserUpdateRequest.php](app/Api/V1/Requests/System/UserUpdateRequest.php)
- [app/Support/Calendar/Calculator.php](app/Support/Calendar/Calculator.php)
- [app/Support/ExpandedForm.php](app/Support/ExpandedForm.php)
- [app/Support/Export/ExportDataGenerator.php](app/Support/Export/ExportDataGenerator.php)
- [app/Support/JsonApi/Enrichments/AccountEnrichment.php](app/Support/JsonApi/Enrichments/AccountEnrichment.php)
- [app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php](app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php)
- [app/Support/JsonApi/Enrichments/BudgetEnrichment.php](app/Support/JsonApi/Enrichments/BudgetEnrichment.php)
- [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php](app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php)
- [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php](app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php)
- [app/Support/JsonApi/Enrichments/PiggyBankEventEnrichment.php](app/Support/JsonApi/Enrichments/PiggyBankEventEnrichment.php)
- [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php](app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php)
- [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php](app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php)
- [app/Support/JsonApi/Enrichments/WebhookEnrichment.php](app/Support/JsonApi/Enrichments/WebhookEnrichment.php)
- [app/Support/Navigation.php](app/Support/Navigation.php)
- [app/Transformers/AccountTransformer.php](app/Transformers/AccountTransformer.php)
- [app/Transformers/AttachmentTransformer.php](app/Transformers/AttachmentTransformer.php)
- [app/Transformers/AvailableBudgetTransformer.php](app/Transformers/AvailableBudgetTransformer.php)
- [app/Transformers/BillTransformer.php](app/Transformers/BillTransformer.php)
- [app/Transformers/BudgetLimitTransformer.php](app/Transformers/BudgetLimitTransformer.php)
- [app/Transformers/BudgetTransformer.php](app/Transformers/BudgetTransformer.php)
- [app/Transformers/CategoryTransformer.php](app/Transformers/CategoryTransformer.php)
- [app/Transformers/CurrencyTransformer.php](app/Transformers/CurrencyTransformer.php)
- [app/Transformers/LinkTypeTransformer.php](app/Transformers/LinkTypeTransformer.php)
- [app/Transformers/PiggyBankEventTransformer.php](app/Transformers/PiggyBankEventTransformer.php)
- [app/Transformers/PiggyBankTransformer.php](app/Transformers/PiggyBankTransformer.php)
- [app/Transformers/PreferenceTransformer.php](app/Transformers/PreferenceTransformer.php)
- [app/Transformers/RecurrenceTransformer.php](app/Transformers/RecurrenceTransformer.php)
- [app/Transformers/RuleGroupTransformer.php](app/Transformers/RuleGroupTransformer.php)
- [app/Transformers/RuleTransformer.php](app/Transformers/RuleTransformer.php)
- [app/Transformers/TagTransformer.php](app/Transformers/TagTransformer.php)
- [app/Transformers/TransactionLinkTransformer.php](app/Transformers/TransactionLinkTransformer.php)
- [app/Transformers/UserTransformer.php](app/Transformers/UserTransformer.php)

</details>



## Purpose and Scope

The Firefly III V1 REST API relies on a decoupled presentation and data hydration pipeline to translate internal Eloquent models into standardized JSON:API responses. This pipeline consists of two primary phases: **Fractal Transformers**, which structure individual model attributes into consistent schemas (including multi-currency and primary currency fields), and the **JSON:API Enrichment Pipeline**, which batch-hydrates related relations—such as notes, object groups, balances, and currency conversions—to prevent N+1 query performance degradation across collections.

---

## Fractal Transformers Architecture

Firefly III uses transformers extending an abstract base class (`AbstractTransformer`) to format domain models for external API consumers. Each transformer maps model attributes, embedded metadata, currency settings, and primary currency equivalents (`pc_` prefixed fields) into a clean array structure.

### Key Transformer Implementations

- **`AccountTransformer`**: Formats `Account` models, including asset, expense, revenue, and liability account details, calculating balance variations and native primary currency conversions [app/Transformers/AccountTransformer.php:37-142]().
- **`BillTransformer`**: Formats `Bill` models with frequency, skip rules, and metadata structures containing expected match dates and amount ranges [app/Transformers/BillTransformer.php:34-102]().
- **`RecurrenceTransformer`**: Transforms `Recurrence` (recurring transaction) templates, mapping repetitions, transaction definitions, and active triggers [app/Transformers/RecurrenceTransformer.php:33-66]().

```mermaid
graph TD
    APIController["API Controller"] -->|Fetches Model Collection| Repository["Eloquent Repository"]
    Repository -->|Raw Models| EnrichmentPipeline["JsonApi Enrichment Pipeline"]
    EnrichmentPipeline -->|Hydrated Models| FractalTransformer["Fractal Transformers\nAccountTransformer\nBillTransformer\nRecurrenceTransformer"]
    FractalTransformer -->|Structured Array| JSONResponse["JSON:API Response"]

    subgraph "Code Entity Space"
        APIController
        Repository
        EnrichmentPipeline
        FractalTransformer
        AccountTransformer[AccountTransformer.php]
        BillTransformer[BillTransformer.php]
        RecurrenceTransformer[RecurrenceTransformer.php]
    end
```
*Sources: [app/Transformers/AccountTransformer.php:37-142](), [app/Transformers/BillTransformer.php:34-102](), [app/Transformers/RecurrenceTransformer.php:33-66]()*

---

## The JSON:API Enrichment Pipeline

When querying collections through the API, models lack certain aggregated statistics, notes, object groups, and multi-currency values that do not exist as direct database columns on the primary table. Executing lazy loads for these properties inside a collection loop would result in severe performance penalties. 

The enrichment subsystem solves this by implementing `EnrichmentInterface`, which processes an entire `Collection` in a single pass using batch SQL queries, memory maps, and specialized calculators.

### Core Enrichment Workflow

```mermaid
graph TD
    InputCol["Collection<Model>"] -->|enrichCollection| CollectIDs["Extract Model IDs"]
    CollectIDs -->|Batch Queries| FetchRelations["Fetch Notes, Meta, Balances, ObjectGroups"]
    FetchRelations -->|Build Hash Maps| MapData["Map Data by Model ID"]
    MapData -->|Collection Map| AttachMeta["Attach Meta and Converted Amounts"]
    AttachMeta -->|Return Enriched Collection| OutputCol["Enriched Collection"]

    subgraph "Code Entity Space"
        EnrichmentInterface["EnrichmentInterface.php"]
        AccountEnrichment[AccountEnrichment.php]
        SubscriptionEnrichment[SubscriptionEnrichment.php]
        BudgetLimitEnrichment[BudgetLimitEnrichment.php]
    end
```
*Sources: [app/Support/JsonApi/Enrichments/AccountEnrichment.php:89-112](), [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:68-144](), [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php:61-72]()*

---

## Specialized Enrichers

Various models utilize dedicated enrichers to inject domain-specific aggregates:

- **`AccountEnrichment`**: Collects account types, metadata, locations, opening balances, last activity timestamps, and current balances across currencies [app/Support/JsonApi/Enrichments/AccountEnrichment.php:93-111]().
- **`SubscriptionEnrichment`**: Enriching `Bill` models (subscriptions), this class calculates paid dates, pay dates, expected matches (`nem`), and converts minimum/maximum amounts into primary currency equivalents (`pc_amount_min`, `pc_amount_max`) [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:68-144]().
- **`BudgetLimitEnrichment`**: Collects budget limit bounds, retrieves expenses via `OperationsRepository`, and aggregates spent totals in both object and primary currencies [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php:61-72]().
- **`PiggyBankEnrichment`**: Gathers piggy bank account allocations, current amounts, left-to-save metrics, and object groups [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php:65-75]().
- **`TransactionGroupEnrichment`**: Batch-loads journal notes, tags, attachment counts, location metadata, and date-parsed custom fields for transaction group sub-journals [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php:65-81]().
- **`AvailableBudgetEnrichment`**: Computes spent sums inside and outside budgets for flexible budget tracking periods using `OperationsRepositoryInterface` and `NoBudgetRepositoryInterface` [app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php:66-77]().

Sources: 
- `app/Support/JsonApi/Enrichments/AccountEnrichment.php` [app/Support/JsonApi/Enrichments/AccountEnrichment.php:54-122]()
- `app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php` [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:46-144]()
- `app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php` [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php:40-108]()
- `app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php` [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php:43-84]()
- `app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php` [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php:46-95]()
- `app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php` [app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php:41-87]()

---

# Page: API Authentication and OAuth

# API Authentication and OAuth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Models/Recurrence/ShowController.php](app/Api/V1/Controllers/Models/Recurrence/ShowController.php)
- [app/Api/V1/Controllers/Models/Recurrence/TriggerController.php](app/Api/V1/Controllers/Models/Recurrence/TriggerController.php)
- [app/Api/V1/Controllers/System/BatchController.php](app/Api/V1/Controllers/System/BatchController.php)
- [app/Api/V1/Controllers/System/UserController.php](app/Api/V1/Controllers/System/UserController.php)
- [app/Api/V1/Controllers/User/PreferencesController.php](app/Api/V1/Controllers/User/PreferencesController.php)
- [app/Api/V1/Requests/Autocomplete/AutocompleteApiRequest.php](app/Api/V1/Requests/Autocomplete/AutocompleteApiRequest.php)
- [app/Console/Commands/Correction/CorrectsPiggyBanks.php](app/Console/Commands/Correction/CorrectsPiggyBanks.php)
- [app/Console/Commands/Correction/CreatesAccessTokens.php](app/Console/Commands/Correction/CreatesAccessTokens.php)
- [app/Console/Commands/Correction/RestoresOAuthKeys.php](app/Console/Commands/Correction/RestoresOAuthKeys.php)
- [app/Http/Controllers/HomeController.php](app/Http/Controllers/HomeController.php)
- [app/Http/Controllers/NewUserController.php](app/Http/Controllers/NewUserController.php)
- [app/Http/Controllers/PreferencesController.php](app/Http/Controllers/PreferencesController.php)
- [app/Http/Controllers/Profile/OAuthController.php](app/Http/Controllers/Profile/OAuthController.php)
- [app/Http/Controllers/ProfileController.php](app/Http/Controllers/ProfileController.php)
- [app/Http/Middleware/Authenticate.php](app/Http/Middleware/Authenticate.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [app/Providers/AuthServiceProvider.php](app/Providers/AuthServiceProvider.php)
- [app/Providers/RouteServiceProvider.php](app/Providers/RouteServiceProvider.php)
- [app/Support/Authentication/RemoteUserGuard.php](app/Support/Authentication/RemoteUserGuard.php)
- [app/Support/Authentication/RemoteUserProvider.php](app/Support/Authentication/RemoteUserProvider.php)
- [app/Support/Binder/PreferenceList.php](app/Support/Binder/PreferenceList.php)
- [app/Support/Preferences.php](app/Support/Preferences.php)
- [app/Support/System/OAuthKeys.php](app/Support/System/OAuthKeys.php)
- [config/bindables.php](config/bindables.php)
- [config/sentry.php](config/sentry.php)
- [database/migrations/2026_04_13_185808_migrations_04_2026.php](database/migrations/2026_04_13_185808_migrations_04_2026.php)
- [public/v1/js/.gitkeep](public/v1/js/.gitkeep)

</details>



Firefly III utilizes **Laravel Passport** to provide an OAuth2 server implementation for its REST API, enabling secure access via Personal Access Tokens (PATs), Authorization Code Grants for third-party clients, and CLI integration tokens. Additionally, the system supports Remote User authentication through reverse proxies for enterprise environments.

---

## OAuth2 Implementation and Key Management

The API relies on Laravel Passport for generating and validating OAuth2 tokens. Cryptographic keys used for signing JWT tokens are managed during installation and runtime.

- **Key Permissions**: The `AppServiceProvider` explicitly disables strict permission checks on Passport RSA keys to prevent environment-specific read failures [app/Providers/AppServiceProvider.php:48-49]().
- **Authorization Views**: Custom views for OAuth client authorizations are bound via `Passport::authorizationView()` [app/Providers/AppServiceProvider.php:68-68]().

### OAuth Flow and Code Entity Mapping

The following diagram bridges natural language management actions to the underlying controller methods and Passport database entities.

**Diagram: OAuth Management Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User manages API Access"]
        B["Third-party App requests Access"]
    end

    subgraph "Code Entity Space (FireflyIII\Http\Controllers\Profile\OAuthController)"
        C["index"]
        D["storeClient"]
        E["listClients"]
        F["destroyClient"]
        G["storePersonalAccessToken"]
        H["listPersonalAccessTokens"]
    end

    subgraph "Passport / Database"
        I[("oauth_clients table")]
        J[("oauth_access_tokens table")]
    end

    A --> C
    C --> E
    C --> H
    D -- "creates" --> I
    G -- "creates" --> J
    F -- "revokes" --> I
    E -- "queries" --> I
    H -- "queries" --> J
```
**Sources:** [app/Providers/AppServiceProvider.php:48-73]()

---

## Personal Access Tokens (PATs) and CLI Tokens

For headless environments, cron jobs, and CLI utilities, Firefly III supports Personal Access Tokens. Users generate these tokens through the profile interface, bypassing the full OAuth2 redirection authorization flow while retaining token scoping and revocation control.

- Tokens are validated against the `oauth_access_tokens` table managed by Passport.
- CLI scripts and automated jobs utilize static bearer tokens or environment-configured tokens to authenticate API requests without human interaction.

**Sources:** [app/Providers/AppServiceProvider.php:48-73]()

---

## Remote User Authentication

Firefly III supports reverse proxy authentication (e.g., via Authelia, Authentik, or Traefik) where the identity of an already-authenticated user is passed down via HTTP request headers.

### RemoteUserGuard
The `RemoteUserGuard` class implements `Illuminate\Contracts\Auth\Guard` to inspect incoming headers and resolve the corresponding `User` entity [app/Support/Authentication/RemoteUserGuard.php:39-40]().

- **Header Extraction**: The guard retrieves the user identifier based on the `auth.guard_header` configuration (defaulting to `REMOTE_USER`) using `request()->server($header)` or `apache_request_headers()` [app/Support/Authentication/RemoteUserGuard.php:69-75]().
- **Alternative Email Sync**: If `auth.guard_email` is configured, it synchronizes secondary email addresses into the user's preference storage [app/Support/Authentication/RemoteUserGuard.php:93-106]().
- **User Provider Integration**: It defers user retrieval to the `RemoteUserProvider` [app/Support/Authentication/RemoteUserGuard.php:49-50]().

### Remote Authentication Data Flow

**Diagram: Remote User Authentication Sequence**
```mermaid
sequenceDiagram
    participant Proxy as "Reverse Proxy"
    participant RUG as "RemoteUserGuard"
    participant Prov as "RemoteUserProvider"
    participant DB as "Database Users Table"

    Proxy->>RUG: "HTTP Request with REMOTE_USER header"
    RUG->>RUG: "authenticate()"
    RUG->>Prov: "retrieveById(userId)"
    Prov->>DB: "Query User record"
    DB-->>Prov: "User Model Instance"
    Prov-->>RUG: "Authenticatable User"
    RUG->>RUG: "setUser(User)"
```
**Sources:** [app/Support/Authentication/RemoteUserGuard.php:54-110](), [app/Providers/AppServiceProvider.php:63-72]()

---

## Authentication Middleware and API Responses

API requests pass through security checks enforced by the `Authenticate` middleware and auxiliary response macros defined in the application bootstrap.

- **Blocked User Validation**: The `Authenticate` middleware ensures that authenticated users are not marked as blocked in the database (`blocked = 1`), automatically logging out restricted users and dispatching locale-specific messages [app/Http/Middleware/Authenticate.php:131-148]().
- **API Response Macro**: The `Response::api` macro enforces strict `Cache-Control: no-store` headers and propagates `X-Trace-Id` headers for request tracing across the API layer [app/Providers/AppServiceProvider.php:53-61]().

**Sources:** [app/Http/Middleware/Authenticate.php:61-152](), [app/Providers/AppServiceProvider.php:53-61]()

---

## Summary of Key Classes

| Class | Responsibility |
| :--- | :--- |
| `RemoteUserGuard` | Implements a custom authentication guard for reverse-proxy-provided headers [app/Support/Authentication/RemoteUserGuard.php:39-40](). |
| `RemoteUserProvider` | Provides user retrieval logic for the `remote_user_guard` authentication driver [app/Providers/AppServiceProvider.php:70-72](). |
| `Authenticate` | Middleware enforcing authentication checks and blocking status validations [app/Http/Middleware/Authenticate.php:61-152](). |
| `AppServiceProvider` | Bootstraps Passport settings, `Response::api` macros, and custom authentication guards [app/Providers/AppServiceProvider.php:46-73](). |

**Sources:** [app/Support/Authentication/RemoteUserGuard.php:39-40](), [app/Providers/AppServiceProvider.php:46-73](), [app/Http/Middleware/Authenticate.php:61-152]()

---

# Page: Data Export and Import

# Data Export and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Data/DestroyController.php](app/Api/V1/Controllers/Data/DestroyController.php)
- [app/Api/V1/Controllers/Insight/Expense/AccountController.php](app/Api/V1/Controllers/Insight/Expense/AccountController.php)
- [app/Api/V1/Controllers/Insight/Expense/BillController.php](app/Api/V1/Controllers/Insight/Expense/BillController.php)
- [app/Api/V1/Controllers/Insight/Expense/BudgetController.php](app/Api/V1/Controllers/Insight/Expense/BudgetController.php)
- [app/Api/V1/Controllers/Insight/Expense/CategoryController.php](app/Api/V1/Controllers/Insight/Expense/CategoryController.php)
- [app/Api/V1/Controllers/Insight/Expense/PeriodController.php](app/Api/V1/Controllers/Insight/Expense/PeriodController.php)
- [app/Api/V1/Controllers/Insight/Expense/TagController.php](app/Api/V1/Controllers/Insight/Expense/TagController.php)
- [app/Api/V1/Controllers/Insight/Income/AccountController.php](app/Api/V1/Controllers/Insight/Income/AccountController.php)
- [app/Api/V1/Controllers/Insight/Income/CategoryController.php](app/Api/V1/Controllers/Insight/Income/CategoryController.php)
- [app/Api/V1/Controllers/Insight/Income/PeriodController.php](app/Api/V1/Controllers/Insight/Income/PeriodController.php)
- [app/Api/V1/Controllers/Insight/Transfer/AccountController.php](app/Api/V1/Controllers/Insight/Transfer/AccountController.php)
- [app/Api/V1/Controllers/Insight/Transfer/CategoryController.php](app/Api/V1/Controllers/Insight/Transfer/CategoryController.php)
- [app/Api/V1/Controllers/Insight/Transfer/PeriodController.php](app/Api/V1/Controllers/Insight/Transfer/PeriodController.php)
- [app/Support/Calendar/Calculator.php](app/Support/Calendar/Calculator.php)
- [app/Support/Export/ExportDataGenerator.php](app/Support/Export/ExportDataGenerator.php)
- [app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php](app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php)
- [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php](app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php)
- [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php](app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php)
- [app/Support/JsonApi/Enrichments/PiggyBankEventEnrichment.php](app/Support/JsonApi/Enrichments/PiggyBankEventEnrichment.php)
- [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php](app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php)
- [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php](app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php)
- [app/Support/JsonApi/Enrichments/WebhookEnrichment.php](app/Support/JsonApi/Enrichments/WebhookEnrichment.php)

</details>



The data export and import system in Firefly III provides mechanisms to extract financial datasets into structured file formats (such as CSV), perform bulk data destruction or maintenance via API endpoints, and enrich records with calculated runtime metadata when requested through the API.

## Export System Architecture

Export orchestration is centralized in `FireflyIII\Support\Export\ExportDataGenerator`. It maintains internal configuration flags (`$exportTransactions`, `$exportAccounts`, etc.) to determine which resource collections to generate.

### ExportDataGenerator
`ExportDataGenerator` [app/Support/Export/ExportDataGenerator.php:72-89]() coordinates calls across various domain repositories, converting domain models into structured array exports or writing them out via `League\Csv\Writer`.

- `export()`: Iterates over enabled export flags and builds the return array [app/Support/Export/ExportDataGenerator.php:110-142]().
- `setAccounts()`, `setEnd()`, `setExportAccounts()`, etc.: Configure parameters for the export run.

**Export Logic Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["User Export Request"] --> ExportEngine["Export Orchestration Engine"]
        ExportEngine --> FileOutput["Structured Array / CSV Output"]
    end

    subgraph "CodeEntitySpace"
        ExportController["ExportController"] --> ExportDataGeneratorExport["ExportDataGenerator::export()"]
        ExportDataGeneratorExport --> TransactionGroupRepo["TransactionGroupRepositoryInterface"]
        ExportDataGeneratorExport --> AccountRepo["AccountRepositoryInterface"]
        ExportDataGeneratorExport --> RuleRepo["RuleRepositoryInterface"]
        TransactionGroupRepo --> TransactionJournalModel["TransactionJournal"]
        RuleRepo --> RuleModel["Rule"]
        ExportDataGeneratorExport --> CsvWriter["League\\Csv\\Writer"]
    end
```
Sources: [app/Support/Export/ExportDataGenerator.php:72-142](), [app/Support/Export/ExportDataGenerator.php:46-55]()

## Supported Export Formats and Entities

`ExportDataGenerator` supports exporting the following core financial entities using their respective domain repository interfaces:

| Entity | Repository Interface | Implementation Method |
| :--- | :--- | :--- |
| Accounts | `AccountRepositoryInterface` | `exportAccounts()` |
| Bills | `BillRepositoryInterface` | `exportBills()` |
| Budgets | `BudgetRepositoryInterface` | `exportBudgets()` |
| Categories | `CategoryRepositoryInterface` | `exportCategories()` |
| Piggy Banks | `PiggyBankRepositoryInterface` | `exportPiggies()` |
| Recurrences | `RecurringRepositoryInterface` | `exportRecurring()` |
| Rules | `RuleRepositoryInterface` | `exportRules()` |
| Tags | `TagRepositoryInterface` | `exportTags()` |
| Transactions | `TransactionGroupRepositoryInterface` | `exportTransactions()` |

Sources: [app/Support/Export/ExportDataGenerator.php:46-55](), [app/Support/Export/ExportDataGenerator.php:110-142]()

## Bulk Data Operations and Destroy/Purge Endpoints

Bulk management and deletion of records are handled via API V1 data endpoints, primarily `FireflyIII\Api\V1\Controllers\Data\DestroyController`.

### DestroyController and Request Flow
`DestroyController::destroy()` accepts a `DestroyRequest`, extracts the target object category and boolean flags such as `unused`, and routes execution to specific internal destruction services [app/Api/V1/Controllers/Data/DestroyController.php:74-77]().

- `accounts` / `asset_accounts` / `expense_accounts`: Managed via `AccountDestroyService` [app/Api/V1/Controllers/Data/DestroyController.php:124-127]().
- `transactions`: Managed via `JournalDestroyService` [app/Api/V1/Controllers/Data/DestroyController.php:48]().
- `unused`: When specified, restricts deletion to records with zero associated child models (e.g., accounts with no transactions) [app/Api/V1/Controllers/Data/DestroyController.php:153-159]().

**Bulk Operation Mapping**
```mermaid
graph LR
    subgraph "APIRequestSpace"
        DestroyRequestAPI["DELETE /api/v1/data/destroy"] --> DestroyControllerClass["DestroyController::destroy()"]
    end

    subgraph "ServiceExecutionSpace"
        DestroyControllerClass --> MatchBlock["match($objects)"]
        MatchBlock --> AccountDestroyServiceClass["AccountDestroyService"]
        MatchBlock --> JournalDestroyServiceClass["JournalDestroyService"]
    end

    subgraph "DatabaseStorageSpace"
        AccountDestroyServiceClass --> AccountsTable["accounts table"]
        JournalDestroyServiceClass --> JournalsTable["transaction_journals table"]
    end
```
Sources: [app/Api/V1/Controllers/Data/DestroyController.php:74-139](), [app/Api/V1/Controllers/Data/DestroyController.php:144-159]()

## Data Enrichment Pipeline

When entities are serialized via the JSON API, they pass through enrichment classes implementing resource calculation logic.

### Enrichment Implementations
- `SubscriptionEnrichment`: Computes `last_paid_date`, `next_expected_match` (nem), and native/primary currency amounts for bills [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:46-120]().
- `PiggyBankEnrichment`: Aggregates account balances, `current_amount`, `target_amount`, and native primary conversions [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php:43-155]().
- `BudgetLimitEnrichment`: Calculates spent totals within budget limits using `OperationsRepository` [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php:40-145]().
- `TransactionGroupEnrichment`: Attaches notes, tags, attachment counts, location data, and date fields to transaction groups [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php:46-161]().

**Enrichment Pipeline Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        APIClient["API Resource Request"] --> EnricherPipeline["JSON API Enrichment Pipeline"]
        EnricherPipeline --> SerializedResponse["Enriched JSON Response"]
    end

    subgraph "CodeEntitySpace"
        EnrichmentInterfaceClass["EnrichmentInterface"] --> SubscriptionEnrichmentClass["SubscriptionEnrichment"]
        EnrichmentInterfaceClass --> PiggyBankEnrichmentClass["PiggyBankEnrichment"]
        EnrichmentInterfaceClass --> BudgetLimitEnrichmentClass["BudgetLimitEnrichment"]
        EnrichmentInterfaceClass --> TransactionGroupEnrichmentClass["TransactionGroupEnrichment"]
        SubscriptionEnrichmentClass --> BillDateCalculatorClass["BillDateCalculator"]
        BudgetLimitEnrichmentClass --> OperationsRepositoryClass["OperationsRepository"]
    end
```
Sources: [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:46-72](), [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php:43-75](), [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php:40-72](), [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php:46-81]()

---

# Page: Configuration and Installation

# Configuration and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.testing](.env.testing)
- [.gitignore](.gitignore)
- [app/Http/Controllers/System/InstallController.php](app/Http/Controllers/System/InstallController.php)
- [app/Http/Middleware/Installer.php](app/Http/Middleware/Installer.php)
- [app/Providers/FireflyServiceProvider.php](app/Providers/FireflyServiceProvider.php)
- [app/Support/System/IsOldVersion.php](app/Support/System/IsOldVersion.php)
- [bootstrap/app.php](bootstrap/app.php)
- [composer.json](composer.json)
- [config/app.php](config/app.php)
- [config/auth.php](config/auth.php)
- [config/broadcasting.php](config/broadcasting.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/logging.php](config/logging.php)
- [config/mail.php](config/mail.php)
- [config/queue.php](config/queue.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/view.php](config/view.php)
- [phpunit.xml](phpunit.xml)

</details>



This document provides a technical overview of setting up and configuring Firefly III. It details system requirements, environment-driven configuration, database setups, authentication methods, and the internal installation pipeline managed by the application. 

This is a parent wiki page. For comprehensive details on specific configuration domains, consult the child pages:
- [Environment Configuration](#6.1)
- [Authentication Options](#6.2)
- [Database Schema and Migrations](#6.3)
- [Installer and Upgrade Flow](#6.4)

## High-Level Installation Workflow

Firefly III is a Laravel-based application. The installation process bridges the gap between the environment configuration and the persistent data state.

Title: "High-Level Installation Workflow"
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Set Environment Variables"]
        B["Initialize Database"]
        C["Generate Security Keys"]
    end

    subgraph "Code Entity Space"
        D[".env / .env.example"]
        E["InstallController::runCommand"]
        F["Artisan::call('migrate')"]
        G["Passport::keyPath"]
    end

    A -.-> D
    B -.-> E
    E --> F
    C -.-> G
    
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```
Sources: [app/Http/Controllers/System/InstallController.php:58-67](), [composer.json:164-188]()

## System Requirements

The application defines its strict runtime requirements inside `composer.json` and `bootstrap/app.php`.

| Component | Requirement | Code Reference |
| :--- | :--- | :--- |
| **PHP Version** | `>= 8.5` | [composer.json:68-68]() |
| **BCMath Extension** | Required for precision financial math (`bcscale(12)`) | [composer.json:69-69](), [bootstrap/app.php:65-65]() |
| **Intl Extension** | Required for localization and formatting | [composer.json:73-73]() |
| **PDO Extension** | Required for database connectivity | [composer.json:77-77]() |
| **Database** | MySQL, PostgreSQL, or SQLite | [config/database.php:76-113]() |

Sources: [composer.json:67-83](), [bootstrap/app.php:64-65](), [config/database.php:75-114]()

## Summary of Configuration Child Topics

### 6.1 Environment Configuration
Firefly III relies heavily on environment variables defined in `.env` (seeded from `.env.example`). This includes database drivers and credentials for MySQL, PostgreSQL, or SQLite, mail server configurations, logging levels, caching/session drivers (File, Redis, Memcached), and feature flags in `config/firefly.php`.
For details, see [Environment Configuration](#6.1).

### 6.2 Authentication Options
The application supports multiple authentication guards and flows: standard internal session-based web authentication, password resets, Multi-Factor Authentication (MFA via Google2FA), admin/user management, and external `REMOTE_USER` headers processed via `AUTHENTICATION_GUARD` for reverse proxy setups. API access is managed through Laravel Passport.
For details, see [Authentication Options](#6.2).

### 6.3 Database Schema and Migrations
The database layer evolves through Laravel migrations. Notable migrations cover user groups, multi-piggy relationships, native amount handling, and period statistics. Seeders populate essential reference data including default currencies, transaction types, and user roles.
For details, see [Database Schema and Migrations](#6.3).

### 6.4 Installer and Upgrade Flow
The setup and automated upgrade lifecycle is controlled by `InstallController` and the `Installer` middleware. It checks for missing tables or outdated schema versions via `IsOldVersion`, executes migration and key-generation commands sequentially, and tracks the application version and build time.
For details, see [Installer and Upgrade Flow](#6.4).

## The Installation Pipeline and Middleware Lifecycle

Once installed, incoming HTTP requests traverse the middleware pipeline defined in `bootstrap/app.php`. The `Installer` middleware evaluates whether the database requires installation or upgrading before permitting normal application access.

Title: "Request Lifecycle and Installer Middleware"
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        N1["Incoming HTTP Request"]
        N2["Check If Installed or Outdated"]
        N3["Execute Request Pipeline"]
    end

    subgraph "Code Entity Space"
        C1["bootstrap/app.php"]
        C2["FireflyIII\\Http\\Middleware\\Installer"]
        C3["FireflyIII\\Http\\Controllers\\System\\InstallController"]
        C4["FireflyIII\\Http\\Middleware\\Authenticate"]
    end

    N1 --> C1
    C1 --> C2
    C2 -- "Has No Tables / Old Version" --> C3
    C2 -- "Up to Date" --> C4
    C4 --> N3
```
Sources: [bootstrap/app.php:75-140](), [app/Http/Middleware/Installer.php:50-80]()

Key middleware components in the request stack include:
* `SecureHeaders`: Enforces Content Security Policy and security HTTP headers [bootstrap/app.php:87-87]().
* `Installer`: Intercepts uninitialized instances and redirects to `/install` [app/Http/Middleware/Installer.php:66-73]().
* `StartFireflyIIISession`: Custom session initialization handling advanced return-URL features [bootstrap/app.php:99-99]().
* `Binder`: Handles custom route-model binding [bootstrap/app.php:102-102]().
* `Range`: Sets the global date range context for financial queries based on user session or preferences [bootstrap/app.php:134-134]().

Sources: [bootstrap/app.php:75-140](), [app/Http/Middleware/Installer.php:37-80]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.testing](.env.testing)
- [app/Api/V1/Controllers/Insight/Income/TagController.php](app/Api/V1/Controllers/Insight/Income/TagController.php)
- [app/Api/V1/Controllers/Insight/Transfer/TagController.php](app/Api/V1/Controllers/Insight/Transfer/TagController.php)
- [app/Http/Controllers/Budget/BudgetLimitController.php](app/Http/Controllers/Budget/BudgetLimitController.php)
- [app/Http/Controllers/Budget/IndexController.php](app/Http/Controllers/Budget/IndexController.php)
- [app/Http/Controllers/Chart/BudgetController.php](app/Http/Controllers/Chart/BudgetController.php)
- [app/Jobs/CreateAutoBudgetLimits.php](app/Jobs/CreateAutoBudgetLimits.php)
- [app/Providers/FireflyServiceProvider.php](app/Providers/FireflyServiceProvider.php)
- [app/Support/Http/Controllers/AugumentData.php](app/Support/Http/Controllers/AugumentData.php)
- [app/Support/JsonApi/Enrichments/RecurringEnrichment.php](app/Support/JsonApi/Enrichments/RecurringEnrichment.php)
- [bootstrap/app.php](bootstrap/app.php)
- [changelog.md](changelog.md)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/auth.php](config/auth.php)
- [config/broadcasting.php](config/broadcasting.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/firefly.php](config/firefly.php)
- [config/logging.php](config/logging.php)
- [config/mail.php](config/mail.php)
- [config/queue.php](config/queue.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/upgrade.php](config/upgrade.php)
- [config/view.php](config/view.php)
- [package-lock.json](package-lock.json)

</details>



## Purpose and Scope

This page documents the environment configuration system in Firefly III. It explains how environment variables—primarily managed via the `.env` file and parsed through configuration files in the `config/` directory—control application behavior, database connectivity, caching, sessions, mail transport, filesystem storage, logging channels, and runtime feature flags defined in `config/firefly.php`.

## Overview

Firefly III is built on the Laravel framework and utilizes standard configuration loading mechanisms. Environment variables are parsed at bootstrap and mapped to runtime configuration keys accessed via Laravel's `config()` helper or dedicated service providers.

### Configuration Flow

The following diagram illustrates how raw environment variables are loaded into configuration arrays and consumed across the application.

**Diagram: Configuration Data Flow**
```mermaid
flowchart TD
    subgraph "Storage Layer"
        ENV_FILE[".env / .env.example"]
    end

    subgraph "Laravel Bootstrap"
        LOADER["Dotenv Loader"]
        CFG_FILES["config/*.php"]
    end

    subgraph "Code Entities"
        APP_CFG["config('app')"]
        DB_CFG["config('database')"]
        MAIL_CFG["config('mail')"]
        FF_CFG["config('firefly')"]
    end

    ENV_FILE --> LOADER
    LOADER --> CFG_FILES
    CFG_FILES --> APP_CFG
    CFG_FILES --> DB_CFG
    CFG_FILES --> MAIL_CFG
    CFG_FILES --> FF_CFG
    
    APP_CFG --> FF_PROVIDER["FireflyServiceProvider"]
    FF_PROVIDER --> FF_CFG
```
Sources: [bootstrap/app.php:68-74](), [app/Providers/FireflyServiceProvider.php:109-109](), [.env.example:1-27]()

---

## Core Application Settings

Basic application parameters are mapped in `config/app.php`. These settings control debugging levels, application keys, localized date/time handling, and default languages.

| Variable | Code Reference | Description |
| :--- | :--- | :--- |
| `APP_ENV` | `config('app.env')` | Execution environment (e.g., `production`, `local`). [config/app.php:40-40]() |
| `APP_DEBUG` | `config('app.debug')` | Boolean flag enabling verbose stack traces on errors. [.env.example:6-6]() |
| `APP_KEY` | `config('app.key')` | Encryption key used by encrypter and session handlers. [.env.example:27-27]() |
| `TZ` | `config('app.timezone')` | Default application timezone (e.g., `Europe/Amsterdam`). [config/app.php:43-43]() |
| `DEFAULT_LANGUAGE` | `config('app.locale')` | Default user interface language code (e.g., `en_US`). [config/app.php:44-44]() |

Sources: [config/app.php:39-47](), [.env.example:1-42]()

---

## Database Configuration

Firefly III supports multiple database backends (`mysql`, `pgsql`, and `sqlite`), configured within `config/database.php`.

### Connection Logic & URL Parsing
The configuration checks for a unified `DATABASE_URL` string. If present, it parses connection parameters dynamically using `Safe\parse_url`. Otherwise, individual `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME`, and `DB_PASSWORD` variables are utilized.

**Diagram: Natural Language to Code Entity Space: Database Resolution**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ENV_DB["Database Environment Variables DB_HOST, DB_PORT, DATABASE_URL"]
    end

    subgraph "Code Entity Space"
        CONFIG_DB["config/database.php"]
        PARSE_URL["Safe\\parse_url()"]
        PDO_CONN["Illuminate\\Database\\DatabaseManager"]
    end

    ENV_DB -->| "Loaded via env()" | CONFIG_DB
    CONFIG_DB -->| "Evaluates DATABASE_URL" | PARSE_URL
    PARSE_URL -->| "Builds connection array" | PDO_CONN
```
Sources: [config/database.php:28-42](), [config/database.php:76-113]()

### SSL Parameters
Database secure connections are governed by driver-specific environment variables:
- **MySQL**: `MYSQL_USE_SSL`, `MYSQL_SSL_CAPATH`, `MYSQL_SSL_CA`, `MYSQL_SSL_CERT`, `MYSQL_SSL_KEY`, and `MYSQL_SSL_VERIFY_SERVER_CERT`. [config/database.php:45-73]()
- **PostgreSQL**: `PGSQL_SSL_MODE`, `PGSQL_SSL_CERT`, `PGSQL_SSL_KEY`, and `PGSQL_SSL_ROOTCERT`. [config/database.php:109-112]()

Sources: [config/database.php:45-112]()

---

## Cache, Session, and Queue Drivers

Temporary data persistence, background processing, and user session state rely on drivers defined across `config/cache.php`, `config/session.php`, and `config/queue.php`.

### Driver Selection Variables
- `CACHE_DRIVER`: Determines cache storage (e.g., `file`, `redis`, `memcached`). [.env.example:129-129]()
- `SESSION_DRIVER`: Determines where user session state is preserved (e.g., `file`, `cookie`, `database`, `redis`). [.env.example:130-130]()
- `QUEUE_CONNECTION`: Defines the queue backend for dispatching asynchronous jobs such as recurring transactions or auto-budget limit generators. [.env.example:140-140]()

### Redis Subsystem
When Redis is selected, `config/database.php` and specific driver configurations assign database indexes:
- `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`.
- `REDIS_DB`: Default database index for general operations. [config/database.php:150-150]()
- `REDIS_CACHE_DB`: Dedicated database index for caching. [config/database.php:160-160]()

Sources: [config/database.php:136-162](), [.env.example:129-152]()

---

## Mail Configuration

Mail settings are controlled via `config/mail.php` and support multiple mailers (`smtp`, `sendmail`, `log`, `mailgun`, etc.).

- `MAIL_MAILER`: Selects the active mail transport driver. [.env.example:166-166]()
- `MAIL_FROM_ADDRESS` / `MAIL_FROM_NAME`: Configures default sender metadata. [.env.example:169-172]()
- `MAIL_ALLOW_SELF_SIGNED`: Boolean flag allowing self-signed SSL certificates on SMTP connections. [.env.example:178-178]()

Sources: [config/mail.php:36-45](), [.env.example:163-181]()

---

## Filesystem Storage

File attachments, CSV imports, and export archives are handled by storage disks defined in `config/filesystems.php`.
- `FILESYSTEM_DISK`: Sets the default storage disk (typically `local` or `public`). [config/filesystems.php:45-55]()
- Storage paths resolve relative to `storage/app/`, where user attachments and export files are isolated.

Sources: [config/filesystems.php:45-55]()

---

## Logging and Auditing

Firefly III implements a dual-channel logging infrastructure separating standard application diagnostics from sensitive financial audit trails.

### Application Logging
- `LOG_CHANNEL`: Defines the logging handler stack (e.g., `stack`, `daily`, `syslog`, `stderr`). [.env.example:54-54]()
- `APP_LOG_LEVEL`: Minimum severity threshold for logs (e.g., `debug`, `notice`, `error`). [.env.example:60-60]()

### Audit Logging
Audit logs track critical financial mutations and are routed through specialized channels managed by repositories like `ALERepository`.
- `AUDIT_LOG_LEVEL`: Set to `info` to record audit events; defaults to `emergency`. [.env.example:69-69]()
- `AUDIT_LOG_CHANNEL`: Directs audit records to dedicated files or streams (e.g., `audit_daily`). [.env.example:79-79]()

Sources: [app/Providers/FireflyServiceProvider.php:131-131](), [.env.example:48-87]()

---

## Feature Flags and `firefly.php` Configuration

The `config/firefly.php` file defines core application metadata, system preference keys, and runtime feature flags that can be toggled via environment variables.

### Feature Flags Mapping

**Diagram: Natural Language to Code Entity Space: Feature Flags Resolution**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ENV_FLAGS["Environment Variables USE_RUNNING_BALANCE, IS_DOCKER, ALLOW_WEBHOOKS"]
    end

    subgraph "Code Entity Space"
        FF_CONFIG["config/firefly.php"]
        FEATURE_BLOCK["feature_flags array"]
        APP_CODE["FireflyIII\\Support\\Facades\\Preferences"]
    end

    ENV_FLAGS -->| "Read via env()" | FF_CONFIG
    FF_CONFIG -->| "Exposes boolean flags" | FEATURE_BLOCK
    FEATURE_BLOCK -->| "Consumed during runtime" | APP_CODE
```
Sources: [config/firefly.php:72-80](), [config/firefly.php:87-105]()

Key configuration keys inside `config/firefly.php`:
- `feature_flags.export`: Enables or disables data export capabilities. [config/firefly.php:73-73]()
- `feature_flags.telemetry`: Opt-in telemetry reporting flag. [config/firefly.php:74-74]()
- `feature_flags.webhooks`: Toggles webhook delivery subsystems. [config/firefly.php:75-75]()
- `feature_flags.expression_engine`: Enables rule expression parsing. [config/firefly.php:77-77]()
- `feature_flags.running_balance_column`: Defaults running balance display logic using `env('USE_RUNNING_BALANCE')`. [config/firefly.php:78-78]()
- `maxUploadSize`: Sets maximum file upload limits (default `1073741824` bytes / 1 GB). [config/firefly.php:93-93]()
- `authentication_guard`: Specifies the active authentication guard (defaults to `web`). [config/firefly.php:114-114]()

Sources: [config/firefly.php:65-135]()

---

# Page: Authentication Options

# Authentication Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Models/CurrencyExchangeRate/DestroyController.php](app/Api/V1/Controllers/Models/CurrencyExchangeRate/DestroyController.php)
- [app/Api/V1/Controllers/Models/CurrencyExchangeRate/IndexController.php](app/Api/V1/Controllers/Models/CurrencyExchangeRate/IndexController.php)
- [app/Api/V1/Controllers/Models/CurrencyExchangeRate/ShowController.php](app/Api/V1/Controllers/Models/CurrencyExchangeRate/ShowController.php)
- [app/Api/V1/Controllers/Models/CurrencyExchangeRate/StoreController.php](app/Api/V1/Controllers/Models/CurrencyExchangeRate/StoreController.php)
- [app/Api/V1/Controllers/Models/CurrencyExchangeRate/UpdateController.php](app/Api/V1/Controllers/Models/CurrencyExchangeRate/UpdateController.php)
- [app/Api/V1/Requests/Models/CurrencyExchangeRate/DestroyRequest.php](app/Api/V1/Requests/Models/CurrencyExchangeRate/DestroyRequest.php)
- [app/Api/V1/Requests/Models/CurrencyExchangeRate/StoreRequest.php](app/Api/V1/Requests/Models/CurrencyExchangeRate/StoreRequest.php)
- [app/Api/V1/Requests/Models/CurrencyExchangeRate/UpdateRequest.php](app/Api/V1/Requests/Models/CurrencyExchangeRate/UpdateRequest.php)
- [app/Console/Commands/Tools/ChecksForUpdates.php](app/Console/Commands/Tools/ChecksForUpdates.php)
- [app/Events/Model/CurrencyExchangeRate/CreatedCurrencyExchangeRate.php](app/Events/Model/CurrencyExchangeRate/CreatedCurrencyExchangeRate.php)
- [app/Events/Model/CurrencyExchangeRate/DestroyedCurrencyExchangeRate.php](app/Events/Model/CurrencyExchangeRate/DestroyedCurrencyExchangeRate.php)
- [app/Events/Model/CurrencyExchangeRate/UpdatedCurrencyExchangeRate.php](app/Events/Model/CurrencyExchangeRate/UpdatedCurrencyExchangeRate.php)
- [app/Helpers/Fiscal/FiscalHelper.php](app/Helpers/Fiscal/FiscalHelper.php)
- [app/Helpers/Fiscal/FiscalHelperInterface.php](app/Helpers/Fiscal/FiscalHelperInterface.php)
- [app/Helpers/Update/UpdateTrait.php](app/Helpers/Update/UpdateTrait.php)
- [app/Http/Controllers/Admin/ConfigurationController.php](app/Http/Controllers/Admin/ConfigurationController.php)
- [app/Http/Controllers/Admin/HomeController.php](app/Http/Controllers/Admin/HomeController.php)
- [app/Http/Controllers/Admin/LinkController.php](app/Http/Controllers/Admin/LinkController.php)
- [app/Http/Controllers/Admin/NotificationController.php](app/Http/Controllers/Admin/NotificationController.php)
- [app/Http/Controllers/Admin/UpdateController.php](app/Http/Controllers/Admin/UpdateController.php)
- [app/Http/Controllers/Admin/UserController.php](app/Http/Controllers/Admin/UserController.php)
- [app/Http/Controllers/Auth/ForgotPasswordController.php](app/Http/Controllers/Auth/ForgotPasswordController.php)
- [app/Http/Controllers/Auth/LoginController.php](app/Http/Controllers/Auth/LoginController.php)
- [app/Http/Controllers/Auth/RegisterController.php](app/Http/Controllers/Auth/RegisterController.php)
- [app/Http/Controllers/Auth/ResetPasswordController.php](app/Http/Controllers/Auth/ResetPasswordController.php)
- [app/Http/Controllers/ObjectGroup/EditController.php](app/Http/Controllers/ObjectGroup/EditController.php)
- [app/Http/Controllers/TransactionCurrency/CreateController.php](app/Http/Controllers/TransactionCurrency/CreateController.php)
- [app/Http/Controllers/TransactionCurrency/DeleteController.php](app/Http/Controllers/TransactionCurrency/DeleteController.php)
- [app/Http/Controllers/TransactionCurrency/EditController.php](app/Http/Controllers/TransactionCurrency/EditController.php)
- [app/Http/Controllers/TransactionCurrency/IndexController.php](app/Http/Controllers/TransactionCurrency/IndexController.php)
- [app/Http/Middleware/Authenticate.php](app/Http/Middleware/Authenticate.php)
- [app/Http/Middleware/SecureHeaders.php](app/Http/Middleware/SecureHeaders.php)
- [app/Http/Requests/ConfigurationRequest.php](app/Http/Requests/ConfigurationRequest.php)
- [app/Http/Requests/NotificationRequest.php](app/Http/Requests/NotificationRequest.php)
- [app/Http/Requests/PreferencesRequest.php](app/Http/Requests/PreferencesRequest.php)
- [app/Listeners/Model/CurrencyExchangeRate/ProcessesExchangeRates.php](app/Listeners/Model/CurrencyExchangeRate/ProcessesExchangeRates.php)
- [app/Models/GroupMembership.php](app/Models/GroupMembership.php)
- [app/Models/UserGroup.php](app/Models/UserGroup.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [app/Providers/AuthServiceProvider.php](app/Providers/AuthServiceProvider.php)
- [app/Providers/EventServiceProvider.php](app/Providers/EventServiceProvider.php)
- [app/Providers/RouteServiceProvider.php](app/Providers/RouteServiceProvider.php)
- [app/Repositories/ExchangeRate/ExchangeRateRepository.php](app/Repositories/ExchangeRate/ExchangeRateRepository.php)
- [app/Repositories/ExchangeRate/ExchangeRateRepositoryInterface.php](app/Repositories/ExchangeRate/ExchangeRateRepositoryInterface.php)
- [app/Repositories/User/UserRepository.php](app/Repositories/User/UserRepository.php)
- [app/Repositories/User/UserRepositoryInterface.php](app/Repositories/User/UserRepositoryInterface.php)
- [app/Services/FireflyIIIOrg/Update/UpdateRequestInterface.php](app/Services/FireflyIIIOrg/Update/UpdateRequestInterface.php)
- [app/Services/FireflyIIIOrg/Update/UpdateResponse.php](app/Services/FireflyIIIOrg/Update/UpdateResponse.php)
- [app/Services/Internal/Recalculate/PrimaryAmountRecalculationService.php](app/Services/Internal/Recalculate/PrimaryAmountRecalculationService.php)
- [app/Support/Authentication/RemoteUserGuard.php](app/Support/Authentication/RemoteUserGuard.php)
- [app/Support/Authentication/RemoteUserProvider.php](app/Support/Authentication/RemoteUserProvider.php)
- [config/notifications.php](config/notifications.php)
- [config/sentry.php](config/sentry.php)
- [database/migrations/2023_10_21_113213_add_currency_pivot_tables.php](database/migrations/2023_10_21_113213_add_currency_pivot_tables.php)
- [resources/views/emails/error/error-html.blade.php](resources/views/emails/error/error-html.blade.php)

</details>



## Purpose and Scope

This page details the authentication, user management, and security infrastructure in Firefly III. It covers web-based authentication (login, registration, and password recovery via `LoginController`, `RegisterController`, and `ForgotPasswordController`), remote user authentication via reverse proxy (`RemoteUserGuard`), API authentication using Laravel Passport, the security middleware pipeline (`Authenticate`, `SecureHeaders`), two-factor authentication (2FA/MFA), and administrative user management (`UserRepository` and `UserController`).

Sources: `[app/Http/Controllers/Auth/LoginController.php:60-81]()`, `[app/Http/Controllers/Auth/RegisterController.php:50-73]()`, `[app/Http/Controllers/Auth/ForgotPasswordController.php:46-61]()`, `[app/Support/Authentication/RemoteUserGuard.php:39-40]()`, `[app/Http/Middleware/Authenticate.php:38-39]()`

---

## Overview of Authentication Methods

Firefly III supports multiple authentication drivers depending on deployment constraints. The active driver is determined by the `firefly.authentication_guard` configuration property.

```mermaid
flowchart TD
    subgraph "Authentication Guards [app/Providers/AppServiceProvider.php]"
        web["SessionGuard (web)"]
        remote["RemoteUserGuard (remote_user_guard)"]
        api["TokenGuard (api / Passport)"]
    end

    subgraph "Controllers and Providers"
        LC[LoginController] --> web
        RC[RegisterController] --> web
        FPC[ForgotPasswordController] --> web
        RUG[RemoteUserGuard] --> RUP[RemoteUserProvider]
    end

    User --> LC
    User --> RUG
    User --> api
```

Sources: `[app/Providers/AppServiceProvider.php:63-72]()`, `[app/Http/Controllers/Auth/LoginController.php:60-61]()`, `[app/Support/Authentication/RemoteUserGuard.php:39-40]()`

---

## Web Authentication and Account Lifecycle

Web authentication uses Laravel's session guard backed by the database `users` table. The user lifecycle is governed by three primary controllers handling logins, registrations, and password resets.

### Login Pipeline and Throttling

`FireflyIII\Http\Controllers\Auth\LoginController` handles user authentication requests using the `AuthenticatesUsers` and `ThrottlesLogins` traits `[app/Http/Controllers/Auth/LoginController.php:62-63]`. 

1. **Attempt Logging & Throttling**: Every login attempt increments login attempts keyed by username and client IP `[app/Http/Controllers/Auth/LoginController.php:94]`. If thresholds are exceeded, a `LockedOutException` is thrown, accompanied by an audit warning `[app/Http/Controllers/Auth/LoginController.php:100-108]`.
2. **Credential Validation**: `validateLogin` validates the request inputs `[app/Http/Controllers/Auth/LoginController.php:112]`.
3. **Event Dispatching**: Upon successful authentication, `UserSuccessfullyLoggedIn` is fired `[app/Http/Controllers/Auth/LoginController.php:130]`. Failed attempts for unregistered emails trigger `UnknownUserTriedLogin`, while failed attempts for valid user records trigger `UserFailedLoginAttempt` `[app/Http/Controllers/Auth/LoginController.php:135-143]`.

```mermaid
sequenceDiagram
    participant U as User
    participant LC as LoginController
    participant TL as ThrottlesLogins
    participant UR as UserRepository
    participant ES as EventSystem

    U->>LC: POST /login (Request)
    LC->>TL: incrementLoginAttempts()
    alt Too Many Attempts
        TL-->>LC: hasTooManyLoginAttempts() == true
        LC->>ES: fire Lockout Event
        LC-->>U: throw LockedOutException
    else Within Limit
        LC->>LC: attemptLogin()
        alt Credentials Match
            LC->>ES: fire UserSuccessfullyLoggedIn
            LC-->>U: sendLoginResponse()
        else Credentials Mismatch
            LC->>UR: findByEmail()
            alt User Exists
                LC->>ES: fire UserFailedLoginAttempt
            else User Not Found
                LC->>ES: fire UnknownUserTriedLogin
            end
            LC-->>U: sendFailedLoginResponse()
        end
    end
```

Sources: `[app/Http/Controllers/Auth/LoginController.php:88-156]()`

### Registration and Single User Mode

`FireflyIII\Http\Controllers\Auth\RegisterController` manages user sign-ups `[app/Http/Controllers/Auth/RegisterController.php:50]`. 
- Registration is strictly blocked if `authentication_guard` is not set to `web` `[app/Http/Controllers/Auth/RegisterController.php:70-72]`.
- In `single_user_mode`, if the user count exceeds zero, public registration is disabled unless a valid invitation code is redeemed via `showInviteForm` `[app/Http/Controllers/Auth/RegisterController.php:114-137, 168-182]()`.

Sources: `[app/Http/Controllers/Auth/RegisterController.php:50-185]()`

### Password Reset Flow

`FireflyIII\Http\Controllers\Auth\ForgotPasswordController` utilizes `SendsPasswordResetEmails` `[app/Http/Controllers/Auth/ForgotPasswordController.php:48]`.
- Enforces host header validation against `APP_URL` to prevent host header poisoning attacks (`validateHost`) `[app/Http/Controllers/Auth/ForgotPasswordController.php:81, 139-160]()`.
- Refuses to send password reset links for demo users (`demo` role) `[app/Http/Controllers/Auth/ForgotPasswordController.php:89-91]`.

Sources: `[app/Http/Controllers/Auth/ForgotPasswordController.php:46-161]()`

---

## Remote User Authentication (Reverse Proxy Guard)

For deployments behind authenticated reverse proxies (e.g., Authelia, OAuth2 Proxy), Firefly III provides `FireflyIII\Support\Authentication\RemoteUserGuard` and `FireflyIII\Support\Authentication\RemoteUserProvider` `[app/Support/Authentication/RemoteUserGuard.php:39]`, `[app/Support/Authentication\RemoteUserProvider.php:1]`.

### Implementation Details

Registered via `AppServiceProvider` (`Auth::extend('remote_user_guard', ...)`) `[app/Providers/AppServiceProvider.php:63-65]`, the guard bypasses traditional credential forms:
1. **Header Extraction**: Reads the user identifier from server environment or Apache headers using the configured `auth.guard_header` (default `REMOTE_USER`) `[app/Support/Authentication/RemoteUserGuard.php:69-75]`.
2. **User Resolution**: Delegates to `RemoteUserProvider::retrieveById()` to retrieve or map the user model `[app/Support/Authentication/RemoteUserGuard.php:90]`.
3. **Alternative Email Synchronization**: If `auth.guard_email` header is defined, secondary emails are synchronized into user preferences `[app/Support/Authentication/RemoteUserGuard.php:93-106]`.

```mermaid
flowchart LR
    Proxy["Reverse Proxy (e.g. Authelia)"] -- "HTTP Header: REMOTE_USER" --> RUG["RemoteUserGuard::authenticate()"]
    RUG --> RUP["RemoteUserProvider::retrieveById()"]
    RUP --> DB[(MySQL / PostgreSQL / SQLite)]
    RUG --> User["Authenticated User Instance"]
```

Sources: `[app/Support/Authentication/RemoteUserGuard.php:39-110]`, `[app/Providers/AppServiceProvider.php:63-72]`

---

## API Authentication (Laravel Passport)

Firefly III integrates **Laravel Passport** to issue OAuth2 tokens and Personal Access Tokens for API consumers `[composer.json:91-91]`.
- **Key Initialization**: RSA encryption keys required by Passport are managed during installation or restored via system commands `[app/Providers/AppServiceProvider.php:49]`.
- **API Response Macro**: `AppServiceProvider` defines `Response::macro('api', ...)` which enforces `Cache-Control: no-store` headers and validates incoming `X-Trace-Id` UUID tracing headers `[app/Providers/AppServiceProvider.php:53-61]`.

Sources: `[app/Providers/AppServiceProvider.php:47-73]()`

---

## Security Middleware Pipeline

Requests pass through a robust security middleware pipeline defined in `FireflyIII\Http\Middleware`.

### The Authenticate Middleware

`FireflyIII\Http\Middleware\Authenticate` intercepts unauthenticated requests and performs active session validation `[app/Http/Middleware/Authenticate.php:38]`. It evaluates `validateBlockedUser()` to check if the authenticated user has been flagged as blocked `[app/Http/Middleware/Authenticate.php:131-151]`:
- If `user->blocked === 1`, it flashes an appropriate session logout message (`firefly.block_account_logout` or `firefly.email_changed_logout`), invokes `auth()->logout()`, and throws an `AuthenticationException` `[app/Http/Middleware/Authenticate.php:137-147]`.

### Secure Headers Middleware

`FireflyIII\Http\Middleware\SecureHeaders` injects robust security headers and Content Security Policies (CSP) into HTTP responses `[app/Http/Middleware/SecureHeaders.php:36]`:
- Generates a cryptographic nonce (`JS_NONCE`) shared with Vite and Debugbar `[app/Http/Middleware/SecureHeaders.php:47-53]`.
- Implements strict policies such as `X-Frame-Options: deny`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and `Permissions-Policy` restrictions `[app/Http/Middleware/SecureHeaders.php:103-138]`.

Sources: `[app/Http/Middleware/Authenticate.php:38-152]()`, `[app/Http/Middleware/SecureHeaders.php:36-155]()`

---

## Two-Factor Authentication (2FA / MFA)

Firefly III supports Time-based One-Time Passwords (TOTP) for multi-factor authentication using `pragmarx/google2fa` `[composer.json:99-99]`:
- **Secret Storage**: MFA secrets are stored in the user's `mfa_secret` database column `[app/Http/Controllers/Admin/UserController.php:182]`.
- **Management**: Users can configure, reset, or verify MFA codes from their profile settings via `UserRepository::setMFACode()` `[app/Repositories/User/UserRepositoryInterface.php:130]`.

Sources: `[app/Repositories/User/UserRepositoryInterface.php:130]`, `[app/Http/Controllers/Admin/UserController.php:182]`

---

## Administration and User Management

Administrative management of users, roles, and status codes is coordinated through `FireflyIII\Repositories\User\UserRepository` and `FireflyIII\Http\Controllers\Admin\UserController` `[app/Repositories/User/UserRepository.php:47]`, `[app/Http/Controllers/Admin/UserController.php:49]`.

### User Repository Operations

`UserRepositoryInterface` contract defines core management functions:
- **Role Assignment**: `attachRole(User $user, string $role)` and `hasRole(...)` check and assign system roles such as `owner` and `demo` `[app/Repositories/User/UserRepository.php:59-76, 192-203]`.
- **Email Change & Blocking**: `changeEmail(User $user, string $newEmail)` updates the user's email, creates undo/confirmation tokens in preferences, and blocks the account (`blocked = true`, `blocked_code = 'email_changed'`) until verified `[app/Repositories/User/UserRepository.php:86-105]`.
- **Status Management**: `changeStatus(User $user, bool $isBlocked, string $code)` handles administrative blocking with codes (`bounced`, `expired`, `email_changed`) `[app/Repositories/User/UserRepository.php:115-123]`, `[app/Http/Controllers/Admin/UserController.php:138-143]`.

```mermaid
classDiagram
    class UserRepositoryInterface {
        +all() Collection
        +attachRole(User user, string role) bool
        +changeEmail(User user, string newEmail) bool
        +changePassword(User user, string password)
        +changeStatus(User user, bool isBlocked, string code) bool
        +destroy(User user) bool
        +hasRole(Authenticatable user, string role) bool
        +setMFACode(User user, string code)
    }

    class UserRepository {
        +all() Collection
        +attachRole(User user, string role) bool
        +changeEmail(User user, string newEmail) bool
        +changePassword(User user, string password)
        +changeStatus(User user, bool isBlocked, string code) bool
        +destroy(User user) bool
        +hasRole(Authenticatable user, string role) bool
        +setMFACode(User user, string code)
    }

    class UserController {
        +index() View
        +edit(User user) View
        +destroy(User user) RedirectResponse
        +delete(User user) View
    }

    UserRepositoryInterface <|.. UserRepository
    UserController --> UserRepositoryInterface
```

Sources: `[app/Repositories/User/UserRepository.php:47-123]`, `[app/Repositories/User/UserRepositoryInterface.php:45-150]`, `[app/Http/Controllers/Admin/UserController.php:49-115]`

---

## Security Audit Events and Logging

Security events are channeled through Laravel's event system and written to dedicated audit logs (`Log::channel('audit')`) `[app/Http/Controllers/Auth/LoginController.php:90]`.

| Event Class | Trigger Condition | Source File |
|-------------|-------------------|-------------|
| `UserSuccessfullyLoggedIn` | Successful password verification or session restoration | `[app/Http/Controllers/Auth/LoginController.php:130]()` |
| `UserFailedLoginAttempt` | Known user provided invalid credentials | `[app/Http/Controllers/Auth/LoginController.php:142]()` |
| `UnknownUserTriedLogin` | Login attempted with an unrecognised email | `[app/Http/Controllers/Auth/LoginController.php:139]()` |
| `NewUserRegistered` | A new user account is successfully created | `[app/Http/Controllers/Auth/RegisterController.php:90]()` |
| `NewInvitationCreated` | Administrator generates an invite link | `[app/Http/Controllers/Admin/UserController.php:26]()` |

Sources: `[app/Http/Controllers/Auth/LoginController.php:130-143]`, `[app/Http/Controllers/Auth/RegisterController.php:90]`, `[app/Http/Controllers/Admin/UserController.php:26]`

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/Correction/RollbacksSingleMigration.php](app/Console/Commands/Correction/RollbacksSingleMigration.php)
- [app/Console/Commands/System/OutputsInstructions.php](app/Console/Commands/System/OutputsInstructions.php)
- [app/Console/Commands/System/RecalculatesRunningBalance.php](app/Console/Commands/System/RecalculatesRunningBalance.php)
- [app/Models/UserRole.php](app/Models/UserRole.php)
- [config/cer.php](config/cer.php)
- [config/user_roles.php](config/user_roles.php)
- [database/migrations/2016_06_16_000000_create_support_tables.php](database/migrations/2016_06_16_000000_create_support_tables.php)
- [database/migrations/2016_06_16_000001_create_users_table.php](database/migrations/2016_06_16_000001_create_users_table.php)
- [database/migrations/2016_06_16_000002_create_main_tables.php](database/migrations/2016_06_16_000002_create_main_tables.php)
- [database/migrations/2016_08_25_091522_changes_for_3101.php](database/migrations/2016_08_25_091522_changes_for_3101.php)
- [database/migrations/2016_09_12_121359_fix_nullables.php](database/migrations/2016_09_12_121359_fix_nullables.php)
- [database/migrations/2016_10_09_150037_expand_transactions_table.php](database/migrations/2016_10_09_150037_expand_transactions_table.php)
- [database/migrations/2016_10_22_075804_changes_for_v410.php](database/migrations/2016_10_22_075804_changes_for_v410.php)
- [database/migrations/2016_11_24_210552_changes_for_v420.php](database/migrations/2016_11_24_210552_changes_for_v420.php)
- [database/migrations/2016_12_22_150431_changes_for_v430.php](database/migrations/2016_12_22_150431_changes_for_v430.php)
- [database/migrations/2016_12_28_203205_changes_for_v431.php](database/migrations/2016_12_28_203205_changes_for_v431.php)
- [database/migrations/2017_04_13_163623_changes_for_v440.php](database/migrations/2017_04_13_163623_changes_for_v440.php)
- [database/migrations/2017_06_02_105232_changes_for_v450.php](database/migrations/2017_06_02_105232_changes_for_v450.php)
- [database/migrations/2017_11_04_170844_changes_for_v470a.php](database/migrations/2017_11_04_170844_changes_for_v470a.php)
- [database/migrations/2020_07_24_162820_changes_for_v540.php](database/migrations/2020_07_24_162820_changes_for_v540.php)
- [database/migrations/2020_11_12_070604_changes_for_v550.php](database/migrations/2020_11_12_070604_changes_for_v550.php)
- [database/migrations/2021_03_12_061213_changes_for_v550b2.php](database/migrations/2021_03_12_061213_changes_for_v550b2.php)
- [database/migrations/2021_08_28_073733_user_groups.php](database/migrations/2021_08_28_073733_user_groups.php)
- [database/migrations/2021_12_27_000001_create_local_personal_access_tokens_table.php](database/migrations/2021_12_27_000001_create_local_personal_access_tokens_table.php)
- [database/migrations/2022_08_21_104626_add_user_groups.php](database/migrations/2022_08_21_104626_add_user_groups.php)
- [database/migrations/2022_09_18_123911_create_notifications_table.php](database/migrations/2022_09_18_123911_create_notifications_table.php)
- [database/migrations/2022_10_01_074908_invited_users.php](database/migrations/2022_10_01_074908_invited_users.php)
- [database/migrations/2022_10_01_210238_audit_log_entries.php](database/migrations/2022_10_01_210238_audit_log_entries.php)
- [database/migrations/2024_03_03_174645_add_indices.php](database/migrations/2024_03_03_174645_add_indices.php)
- [database/migrations/2024_11_30_075826_multi_piggy.php](database/migrations/2024_11_30_075826_multi_piggy.php)
- [database/migrations/2024_12_19_061003_add_native_amount_column.php](database/migrations/2024_12_19_061003_add_native_amount_column.php)
- [database/migrations/2026_01_28_201901_migrations_01_2026.php](database/migrations/2026_01_28_201901_migrations_01_2026.php)
- [database/seeders/AccountTypeSeeder.php](database/seeders/AccountTypeSeeder.php)
- [database/seeders/ConfigSeeder.php](database/seeders/ConfigSeeder.php)
- [database/seeders/ExchangeRateSeeder.php](database/seeders/ExchangeRateSeeder.php)
- [database/seeders/LinkTypeSeeder.php](database/seeders/LinkTypeSeeder.php)
- [database/seeders/PermissionSeeder.php](database/seeders/PermissionSeeder.php)
- [database/seeders/TransactionCurrencySeeder.php](database/seeders/TransactionCurrencySeeder.php)
- [database/seeders/TransactionTypeSeeder.php](database/seeders/TransactionTypeSeeder.php)
- [database/seeders/UserRoleSeeder.php](database/seeders/UserRoleSeeder.php)
- [mago.toml](mago.toml)

</details>



This page details the database architecture, schema evolution, notable migrations from v4 onward, and seeders for system constants in Firefly III. It is intended for developers and database administrators seeking deep technical insight into how financial records and metadata are structured.

---

## 1. Database Architecture Overview

Firefly III relies on a relational database managed through Laravel's Eloquent ORM. The schema is engineered to enforce double-entry bookkeeping principles while maintaining flexibility for multi-currency operations and user-defined metadata.

The database tables are categorized into four logical groups:
1. **Support Tables**: System constants like `account_types`, `transaction_currencies`, and `transaction_types` [database/migrations/2016_06_16_000000_create_support_tables.php:62-64]().
2. **User & Security**: Authentication and access control tables including `users`, `roles`, `permissions`, and `sessions` [database/migrations/2016_06_16_000001_create_users_table.php:55-64](), [database/migrations/2016_06_16_000000_create_support_tables.php:67-70]().
3. **Financial Entities**: Core double-entry structures such as `accounts`, `transaction_groups`, `transaction_journals`, and `transactions` [database/migrations/2016_06_16_000002_create_main_tables.php:80-90](), [database/migrations/2024_03_03_174645_add_indices.php:52-62]().
4. **Organizational Entities**: Categorization constructs including `budgets`, `budget_limits`, `categories`, `tags`, and `bills` [database/migrations/2016_06_16_000002_create_main_tables.php:83-89]().

### Schema to Entity Mapping

The following diagram bridges the Natural Language Space to Code Entity Space by mapping underlying database tables to their respective Eloquent models and enums.

**Schema to Entity Mapping**
```mermaid
graph TD
    subgraph "Database Tables"
        T_USERS["users"]
        T_ACCOUNTS["accounts"]
        T_JOURNALS["transaction_journals"]
        T_TRANS["transactions"]
        T_CURR["transaction_currencies"]
    end

    subgraph "Code Entity Space (Models/Enums)"
        M_USER["FireflyIII\User"]
        M_ACC["FireflyIII\Models\Account"]
        M_JOURNAL["FireflyIII\Models\TransactionJournal"]
        M_TRANS["FireflyIII\Models\Transaction"]
        M_CURR["FireflyIII\Models\TransactionCurrency"]
        E_TYPE["FireflyIII\Enums\TransactionTypeEnum"]
    end

    T_USERS --> M_USER
    T_ACCOUNTS --> M_ACC
    T_JOURNALS --> M_JOURNAL
    T_TRANS --> M_TRANS
    T_CURR --> M_CURR
    
    M_JOURNAL -- "belongsTo" --> M_USER
    M_TRANS -- "belongsTo" --> M_JOURNAL
    M_ACC -- "hasMany" --> M_TRANS
```
Sources: [database/migrations/2016_06_16_000001_create_users_table.php:55-64](), [database/migrations/2016_06_16_000002_create_main_tables.php:97-110](), [database/migrations/2024_03_03_174645_add_indices.php:45-63]()

---

## 2. Migration History and Schema Evolution

Firefly III uses sequential Laravel migration files to evolve the database schema. Because upgrades often occur across multiple intermediate versions, migrations incorporate guard clauses (`Schema::hasTable`, `Schema::hasColumn`, `Schema::hasIndex`) and exception handlers to ensure resilience [database/migrations/2016_06_16_000002_create_main_tables.php:95-97](), [database/migrations/2020_11_12_070604_changes_for_v550.php:65-77]().

### Migration Execution Flow

```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant Artisan as Illuminate\Console\Command
    participant Migrator as Illuminate\Database\Migrations\Migrator
    participant DB as DatabaseEngine

    Admin->>Artisan: "php artisan migrate"
    Artisan->>Migrator: "run()"
    Migrator->>DB: "SELECT * FROM migrations"
    loop Pending Migrations
        Migrator->>DB: "Schema::create() / Schema::table()"
        Note over Migrator,DB: Execute "up()" method with try-catch block
        DB-->>Migrator: Query result / Exception
    end
    Migrator-->>Admin: Migration complete
```
Sources: [database/migrations/2016_06_16_000002_create_main_tables.php:78-91](), [database/migrations/2020_11_12_070604_changes_for_v550.php:118-120]()

---

## 3. Notable Migrations

Several schema updates introduced significant architectural pivots across versions:

### 3.1 User Groups (`2022_08_21_104626_add_user_groups.php`)
Introduced `user_group_id` across financial entity tables (`accounts`, `budgets`, `categories`, `transaction_groups`, `transaction_journals`) [database/migrations/2024_03_03_174645_add_indices.php:47-57](). This allows multi-user household setups or shared permission contexts where multiple users can view or edit overlapping groups of financial records.

### 3.2 Multi-Piggy Banks (`2024_11_30_075826_multi_piggy.php`)
Refactored the `piggy_banks` table by making `account_id` nullable, adding a `transaction_currency_id` foreign key pointing to `transaction_currencies`, and standardizing column names (e.g., renaming `targetamount` to `target_amount` and `startdate` to `start_date`) [database/migrations/2024_11_30_075826_multi_piggy.php:104-141](). This update also introduced the `account_piggy_bank` pivot relationship table to support savings goals spanning multiple accounts [database/migrations/2024_11_30_075826_multi_piggy.php:83]().

### 3.3 Native Amounts (`2024_12_19_061003_add_native_amount_column.php`)
Added native amount tracking columns to transaction tables, improving foreign currency conversion accuracy by persisting the exact amount in the user's primary currency alongside foreign currency values.

### 3.4 Period Statistics and Budget Limits (`2020_11_12_070604_changes_for_v550.php`, `2016_12_28_203205_changes_for_v431.php`)
Overhauled `budget_limits` by adding `period` and `generated` columns [database/migrations/2020_11_12_070604_changes_for_v550.php:84-103](), and transitioning date fields from `startdate`/`targetdate` to standard `start_date`/`end_date` formats [database/migrations/2016_12_28_203205_changes_for_v431.php:61-78](). It also synchronized Laravel background queue tables (`jobs`, `failed_jobs`) with modern queue schemas [database/migrations/2020_11_12_070604_changes_for_v550.php:121-155]().

Sources: [database/migrations/2022_08_21_104626_add_user_groups.php](), [database/migrations/2024_11_30_075826_multi_piggy.php:83-141](), [database/migrations/2024_12_19_061003_add_native_amount_column.php](), [database/migrations/2020_11_12_070604_changes_for_v550.php:84-155](), [database/migrations/2016_12_28_203205_changes_for_v431.php:61-78]()

---

## 4. Seeders and Initial Data

Seeders populate database tables with required foundational records. They are designed to be idempotent, safely catching `PDOException` or checking record existence before insertion [database/seeders/TransactionCurrencySeeder.php:93-101](), [database/seeders/TransactionTypeSeeder.php:40-48]().

### Core Seeders
1. **TransactionCurrencySeeder**: Populates `transaction_currencies` with global ISO currency codes, symbols, decimal precision, and enablement flags [database/seeders/TransactionCurrencySeeder.php:38-92]().
2. **TransactionTypeSeeder**: Iterates through `TransactionTypeEnum` cases to seed `transaction_types` (Withdrawal, Deposit, Transfer) [database/seeders/TransactionTypeSeeder.php:40-48]().
3. **UserRoleSeeder**: Seeds default authorization roles (`roles`, `permissions`, and `permission_role` pivot relations) [database/migrations/2016_06_16_000000_create_support_tables.php:48-50]().

### Seeding Flow

```mermaid
graph TD
    subgraph "Seeder Classes"
        S_CURR["Database\Seeders\TransactionCurrencySeeder"]
        S_TYPE["Database\Seeders\TransactionTypeSeeder"]
        S_ROLE["Database\Seeders\UserRoleSeeder"]
    end

    subgraph "Eloquent Models"
        M_CURR["FireflyIII\Models\TransactionCurrency"]
        M_TYPE["FireflyIII\Models\TransactionType"]
        M_ROLE["FireflyIII\Models\UserRole"]
    end

    subgraph "Database Tables"
        DB_CURR["transaction_currencies"]
        DB_TYPE["transaction_types"]
        DB_ROLE["roles"]
    end

    S_CURR -->|queries| M_CURR
    M_CURR -->|persists| DB_CURR
    S_TYPE -->|queries| M_TYPE
    M_TYPE -->|persists| DB_TYPE
    S_ROLE -->|queries| M_ROLE
    M_ROLE -->|persists| DB_ROLE
```
Sources: [database/seeders/TransactionCurrencySeeder.php:38-101](), [database/seeders/TransactionTypeSeeder.php:35-49](), [database/migrations/2016_06_16_000000_create_support_tables.php:43-51]()

---

## 5. Upgrades and Maintenance

Database upgrades are handled via Artisan migration commands coupled with version checking routines [app/Console/Commands/System/OutputsInstructions.php:48-53](). 

### Operational Commands
- `php artisan migrate`: Executes all pending database schema migrations.
- `php artisan firefly-iii:instructions {task=update}`: Renders upgrade status and instructions [app/Console/Commands/System/OutputsInstructions.php:40-50]().

Sources: [app/Console/Commands/System/OutputsInstructions.php:33-56]()

---

# Page: Installer and Upgrade Flow

# Installer and Upgrade Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/Console/Commands/Correction/ClearsEmptyForeignAmounts.php](app/Console/Commands/Correction/ClearsEmptyForeignAmounts.php)
- [app/Console/Commands/Correction/CorrectsDatabase.php](app/Console/Commands/Correction/CorrectsDatabase.php)
- [app/Console/Commands/Correction/CorrectsInvertedBudgetLimits.php](app/Console/Commands/Correction/CorrectsInvertedBudgetLimits.php)
- [app/Console/Commands/Correction/CorrectsOpeningBalanceCurrencies.php](app/Console/Commands/Correction/CorrectsOpeningBalanceCurrencies.php)
- [app/Console/Commands/Correction/RemovesLinksToDeletedObjects.php](app/Console/Commands/Correction/RemovesLinksToDeletedObjects.php)
- [app/Console/Commands/Export/ExportsData.php](app/Console/Commands/Export/ExportsData.php)
- [app/Console/Commands/Integrity/ReportsIntegrity.php](app/Console/Commands/Integrity/ReportsIntegrity.php)
- [app/Console/Commands/Integrity/ValidatesFilePermissions.php](app/Console/Commands/Integrity/ValidatesFilePermissions.php)
- [app/Console/Commands/System/VerifySecurityAlerts.php](app/Console/Commands/System/VerifySecurityAlerts.php)
- [app/Console/Commands/Upgrade/AddsTransactionIdentifiers.php](app/Console/Commands/Upgrade/AddsTransactionIdentifiers.php)
- [app/Console/Commands/Upgrade/UpgradesAccountCurrencies.php](app/Console/Commands/Upgrade/UpgradesAccountCurrencies.php)
- [app/Console/Commands/Upgrade/UpgradesAccountMetaData.php](app/Console/Commands/Upgrade/UpgradesAccountMetaData.php)
- [app/Console/Commands/Upgrade/UpgradesAttachments.php](app/Console/Commands/Upgrade/UpgradesAttachments.php)
- [app/Console/Commands/Upgrade/UpgradesBillsToRules.php](app/Console/Commands/Upgrade/UpgradesBillsToRules.php)
- [app/Console/Commands/Upgrade/UpgradesBudgetLimitPeriods.php](app/Console/Commands/Upgrade/UpgradesBudgetLimitPeriods.php)
- [app/Console/Commands/Upgrade/UpgradesBudgetLimits.php](app/Console/Commands/Upgrade/UpgradesBudgetLimits.php)
- [app/Console/Commands/Upgrade/UpgradesCreditCardLiabilities.php](app/Console/Commands/Upgrade/UpgradesCreditCardLiabilities.php)
- [app/Console/Commands/Upgrade/UpgradesCurrencyPreferences.php](app/Console/Commands/Upgrade/UpgradesCurrencyPreferences.php)
- [app/Console/Commands/Upgrade/UpgradesDatabase.php](app/Console/Commands/Upgrade/UpgradesDatabase.php)
- [app/Console/Commands/Upgrade/UpgradesJournalNotes.php](app/Console/Commands/Upgrade/UpgradesJournalNotes.php)
- [app/Console/Commands/Upgrade/UpgradesLiabilities.php](app/Console/Commands/Upgrade/UpgradesLiabilities.php)
- [app/Console/Commands/Upgrade/UpgradesMultiPiggyBanks.php](app/Console/Commands/Upgrade/UpgradesMultiPiggyBanks.php)
- [app/Console/Commands/Upgrade/UpgradesRecurrenceMetaData.php](app/Console/Commands/Upgrade/UpgradesRecurrenceMetaData.php)
- [app/Console/Commands/Upgrade/UpgradesTransferCurrencies.php](app/Console/Commands/Upgrade/UpgradesTransferCurrencies.php)
- [app/Http/Controllers/System/InstallController.php](app/Http/Controllers/System/InstallController.php)
- [app/Http/Middleware/Installer.php](app/Http/Middleware/Installer.php)
- [app/Support/System/IsOldVersion.php](app/Support/System/IsOldVersion.php)
- [composer.json](composer.json)
- [config/upgrade.php](config/upgrade.php)
- [phpunit.xml](phpunit.xml)

</details>



This page details the installation and upgrade architecture of Firefly III. It covers how incoming HTTP requests are intercepted by the installer middleware, how version checks are performed against the database, how the `InstallController` orchestrates sequential multi-step installations via AJAX, and how Artisan commands drive database structural migrations and integrity corrections.

---

## 1. The Installer Middleware & Entry Check

Firefly III intercepts HTTP web requests using the `FireflyIII\Http\Middleware\Installer` middleware. This middleware determines whether the application requires installation or an upgrade before allowing access to standard routes.

The middleware uses the `FireflyIII\Support\System\IsOldVersion` trait to inspect the database schema and version timestamps [app/Http/Middleware/Installer.php:37-40](), [app/Support/System/IsOldVersion.php:34-36]().

### Middleware Request Lifecycle

When a request enters `Installer::handle()`, the following checks occur:
1. **Test Environment Bypass:** If `config('app.env')` is set to `testing`, the middleware passes the request immediately [app/Http/Middleware/Installer.php:54-56]().
2. **Installer Route Exemption:** If the requested URL contains `/install`, the middleware permits execution to prevent infinite redirect loops [app/Http/Middleware/Installer.php:58-64]().
3. **Table Existence Check (`hasNoTables`)**: Queries the `users` table via `DB::table('users')->count()` [app/Support/System/IsOldVersion.php:105-110](). If a `QueryException` occurs with a missing table error (`noTablesExist`), it returns `true`, triggering a redirect to the installer [app/Support/System/IsOldVersion.php:95-98], [app/Support/System/IsOldVersion.php:121-126](). If an access denied error is detected, a `FireflyException` is thrown [app/Support/System/IsOldVersion.php:114-120]().
4. **Version Age Check (`isOldVersionInstalled`)**: Compares the build timestamp stored in the configuration (`config('firefly.build_time')`) with the database configuration value retrieved via `AppConfiguration::getFresh('ff3_build_time', 123)` [app/Support/System/IsOldVersion.php:71-90](). If the database build time is older than the codebase configuration time, it returns `true`, prompting an upgrade flow [app/Support/System/IsOldVersion.php:78-86]().
5. **OAuth Keys Verification**: If tables exist and versions match, `OAuthKeys::verifyKeysRoutine()` is invoked to guarantee encryption keys are present [app/Http/Middleware/Installer.php:74]().

```mermaid
graph TD
    IncomingRequest["IncomingRequest"] --> InstallerMiddleware["FireflyIII\Http\Middleware\Installer"]
    InstallerMiddleware --> CheckEnv{"app.env === testing?"}
    CheckEnv -- Yes --> PassThrough["$next($request)"]
    CheckEnv -- No --> CheckURL{"URL contains /install?"}
    CheckURL -- Yes --> PassThrough
    CheckURL -- No --> CheckTables["IsOldVersion::hasNoTables()"]
    
    CheckTables --> DBQuery["DB::table('users')"]
    DBQuery -- "QueryException (Table missing)" --> RedirectInstall["Redirect to installer.index"]
    DBQuery -- "OK" --> CheckVersion["IsOldVersion::isOldVersionInstalled()"]
    
    CheckVersion -- "DB build time < Config build time" --> RedirectInstall
    CheckVersion -- "Up-to-date" --> VerifyKeys["OAuthKeys::verifyKeysRoutine()"]
    VerifyKeys --> PassThrough
    
    sub5["Code Entity Mapping"]
    sub5 -.-> InstallerMiddleware
    sub5 -.-> CheckTables
    sub5 -.-> CheckVersion
```
*Sources: [app/Http/Middleware/Installer.php:37-80](), [app/Support/System/IsOldVersion.php:34-143]()*

---

## 2. Installation and Upgrade UI Controller

Once redirected to the installer, `FireflyIII\Http\Controllers\System\InstallController` coordinates the installation and upgrade process. It exposes a web interface and an AJAX endpoint to run commands sequentially.

### Key Properties and Upgrade Commands

The `InstallController` defines a strict sequence of upgrade commands in `$upgradeCommands` [app/Http/Controllers/System/InstallController.php:62-71]():
* `firefly-iii:create-database`: Ensures database structures are reachable.
* `migrate`: Executes Laravel database migrations with `--seed` and `--force` flags [app/Http/Controllers/System/InstallController.php:66]().
* `generate-keys`: Generates encryption and Passport OAuth keys (`$this->keys()`).
* `firefly-iii:upgrade-database`: Triggers complex data structure adjustments.
* `firefly-iii:set-latest-version`: Updates version tracking [app/Http/Controllers/System/InstallController.php:69]().
* `firefly-iii:verify-security-alerts`: Performs initial security checks [app/Http/Controllers/System/InstallController.php:70]().

### AJAX Execution Flow (`runCommand`)

The client-side UI polls `InstallController::runCommand()` index by index [app/Http/Controllers/System/InstallController.php:86-136](). 
* The requested index is clamped to valid bounds [app/Http/Controllers/System/InstallController.php:90-91]().
* Commands are executed via `executeCommand()`, which applies a cache-based throttling mechanism (requiring a 2-minute wait between identical rapid command calls) [app/Http/Controllers/System/InstallController.php:141-154]().
* If any command throws a `FireflyException` (such as `open_basedir` restrictions), it captures the error message and returns a JSON error response [app/Http/Controllers/System/InstallController.php:103-117]().
* Upon completion of the final command, `AppConfiguration::set()` records the current `ff3_version` and `ff3_build_time` into the database [app/Http/Controllers/System/InstallController.php:123-128]().

```mermaid
graph TD
    ClientUI["Client AJAX Request"] --> RunCmd["InstallController::runCommand()"]
    RunCmd --> ValidateState{"hasNoTables() || isOldVersionInstalled()"}
    ValidateState -- False --> ReturnForbidden["Return 403 JSON"]
    ValidateState -- True --> GetCommand["Fetch command by index from $upgradeCommands"]
    
    GetCommand --> ExecCmd["InstallController::executeCommand()"]
    ExecCmd --> CacheCheck{"Cache throttling check (< 120s?)"}
    CacheCheck -- Yes --> ThrowEx["Throw FireflyException"]
    CacheCheck -- No --> RunArtisan["Execute Artisan Command / Key Generation"]
    
    RunArtisan --> CheckNext{"Has next command?"}
    CheckNext -- Yes --> ReturnSuccess["JSON: hasNextCommand = true"]
    CheckNext -- No --> SetVersion["AppConfiguration::set('ff3_version', ...)<br/>AppConfiguration::set('ff3_build_time', ...)"]
    SetVersion --> ReturnDone["JSON: done = true, hasNextCommand = false"]
```
*Sources: [app/Http/Controllers/System/InstallController.php:51-161]*

---

## 3. Database Upgrades and Command Orchestration

Low-level database structural updates and integrity validations are organized into dedicated Artisan console commands.

### `UpgradesDatabase` Command

The `firefly-iii:upgrade-database` command (`FireflyIII\Console\Commands\Upgrade\UpgradesDatabase`) handles schema transformations [app/Console/Commands/Upgrade/UpgradesDatabase.php:42-50]():
1. **Initial Commands (`callInitialCommands`)**: Invokes `firefly-iii:verify-database-connection`, runs standard Laravel migrations (`migrate` with `--seed --force --no-interaction`), adjusts PostgreSQL sequences (`upgrade:600-pgsql-sequences`), and decrypts legacy records (`upgrade:480-decrypt-all`) [app/Console/Commands/Upgrade/UpgradesDatabase.php:103-110]().
2. **Version-Specific Upgrades**: Iterates through an array of upgrade commands (e.g., `upgrade:600-liabilities`, `upgrade:610-account-balance`, `upgrade:620-piggy-banks`, `upgrade:640-upgrade-webhooks`) [app/Console/Commands/Upgrade/UpgradesDatabase.php:56-82]().
3. **Database Correction**: Concludes by calling `firefly-iii:correct-database` [app/Console/Commands/Upgrade/UpgradesDatabase.php:81]().
4. **Finalization**: Updates `ff3_build_time` in `AppConfiguration` and generates an installation ID [app/Console/Commands/Upgrade/UpgradesDatabase.php:96-98]().

### `CorrectsDatabase` Command

The `firefly-iii:correct-database` command (`FireflyIII\Console\Commands\Correction\CorrectsDatabase`) validates and restores data integrity [app/Console/Commands/Correction/CorrectsDatabase.php:31-36](). It verifies table existence (`users`) and executes a suite of sub-commands such as `correction:restore-oauth-keys`, `correction:piggy-banks`, `correction:amounts`, `correction:orphaned-transactions`, and `firefly-iii:report-integrity` [app/Console/Commands/Correction/CorrectsDatabase.php:43-92]().

```mermaid
graph TD
    ArtisanCall["php artisan firefly-iii:upgrade-database"] --> UpgradesDbClass["FireflyIII\Console\Commands\Upgrade\UpgradesDatabase"]
    UpgradesDbClass --> CallInit["UpgradesDatabase::callInitialCommands()"]
    CallInit --> RunMigrate["migrate --seed --force"]
    CallInit --> RunDecryption["upgrade:480-decrypt-all"]
    
    UpgradesDbClass --> RunVersionCommands["Execute Version-Specific Upgrades<br/>(upgrade:600-liabilities, upgrade:620-piggy-banks, etc.)"]
    RunVersionCommands --> RunCorrect["Call firefly-iii:correct-database"]
    
    RunCorrect --> CorrectsDbClass["FireflyIII\Console\Commands\Correction\CorrectsDatabase"]
    CorrectsDbClass --> RunCorrections["Execute entity-level repairs<br/>(correction:amounts, correction:piggy-banks, etc.)"]
    RunCorrections --> ReportIntegrity["firefly-iii:report-integrity"]
    ReportIntegrity --> SaveMeta["AppConfiguration::set('ff3_build_time', ...)<br/>generateInstallationId()"]
```
*Sources: [app/Console/Commands/Upgrade/UpgradesDatabase.php:42-110]*, [app/Console/Commands/Correction/CorrectsDatabase.php:31-96]*

---

## 4. Version and Build-Time Tracking

Firefly III tracks the active application version and build timestamps using two mechanisms:
* **Configuration Constants:** Defined in `config/firefly.php` (such as `version` and `build_time`).
* **Database AppConfiguration Repository:** Key-value store managed by `FireflyIII\Support\Facades\AppConfiguration`, storing `ff3_version` and `ff3_build_time`.

### Composer Hooks

Composer lifecycle scripts automate clearing caches and triggering updates during package installation or updates [composer.json:163-186]():
* `post-update-cmd`: Clears configuration, routes, views, and compiled assets, then executes `@php artisan firefly-iii:upgrade-database` and `@php artisan firefly-iii:laravel-passport-keys` [composer.json:173-181]().
* `post-install-cmd`: Displays installation instructions and verifies security alerts [composer.json:183-186]().

---

# Page: Error Handling and Logging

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

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/fr.yml](.github/ISSUE_TEMPLATE/fr.yml)
- [.github/contributing.md](.github/contributing.md)
- [.github/label-actions.yml](.github/label-actions.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/security.md](.github/security.md)
- [.github/support.md](.github/support.md)
- [.github/workflows/cleanup.yml](.github/workflows/cleanup.yml)
- [.github/workflows/close-duplicates.yml](.github/workflows/close-duplicates.yml)
- [.github/workflows/closed-issues.yml](.github/workflows/closed-issues.yml)
- [.github/workflows/depsreview.yml](.github/workflows/depsreview.yml)
- [.github/workflows/issues-reply-old-versions.yml](.github/workflows/issues-reply-old-versions.yml)
- [.github/workflows/label-actions.yml](.github/workflows/label-actions.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [THANKS.md](THANKS.md)
- [agents.md](agents.md)
- [app/Handlers/Observer/DeletedAccountObserver.php](app/Handlers/Observer/DeletedAccountObserver.php)
- [app/Http/Controllers/Auth/TwoFactorController.php](app/Http/Controllers/Auth/TwoFactorController.php)
- [app/Http/Controllers/Json/IntroController.php](app/Http/Controllers/Json/IntroController.php)
- [app/Http/Controllers/Profile/MfaController.php](app/Http/Controllers/Profile/MfaController.php)
- [app/Providers/FireflySessionProvider.php](app/Providers/FireflySessionProvider.php)
- [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php](app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php)
- [config/breadcrumbs.php](config/breadcrumbs.php)
- [config/google2fa.php](config/google2fa.php)
- [config/intro.php](config/intro.php)
- [readme.md](readme.md)
- [releases.md](releases.md)

</details>



This guide provides a high-level overview for developers who want to contribute to Firefly III. It covers the development environment, project architecture, contribution rules, release process, and points to detailed child pages for testing, console commands, and CI/CD pipelines.

## Development Environment Setup

Firefly III is a Laravel-based application requiring standard PHP and Node.js tooling.

### Requirements
*   **PHP 8.3+**: The core runtime and language environment. [`composer.json:67-83`]()
*   **Extensions**: `mbstring`, `intl`, `zip`, `bcmath`, `gd`, and standard database drivers. `[.github/workflows/release.yml:83-86]()`
*   **Composer**: For PHP dependency management.
*   **Node.js & npm**: For compiling frontend assets via npm workspaces and Vite. `[.github/workflows/release.yml:45-47]()`

### Local Setup
1.  **Clone and Install**:
    ```bash
    git clone https://github.com/firefly-iii/firefly-iii.git
    composer install
    npm install
    ```
2.  **Environment Configuration**: Copy `.env.example` to `.env` and configure your database credentials.
3.  **Build Assets**: Compile frontend assets using npm workspaces.
    ```bash
    npm run build --workspace=v3
    ```
    Sources: `[.github/workflows/release.yml:184-189]()`

## Project Architecture

Firefly III follows a layered architecture that separates the HTTP and API request layers from core services, repositories, and Eloquent models.

### System Flow Diagram
This diagram maps high-level request handling to specific code entities across the system.

```mermaid
graph TD
    subgraph "Entry Points"
        Web["Web Routes"] --> Controller["BaseController"]
        API["API Routes"] --> APIController["FireflyIII\Api\V1\Controllers\Controller"]
        CLI["Artisan CLI"] --> Commands["Console Commands"]
    end

    subgraph "Logic Layer"
        APIController --> Services["Services"]
        APIController --> Repositories["Repositories"]
        Services --> Repositories
    end

    subgraph "Data Access"
        Repositories --> Models["Eloquent Models"]
        Models --> DB[("Database")]
    end

    subgraph "Response Formatting"
        APIController --> Transformers["FireflyIII\Transformers\AbstractTransformer"]
        Controller --> Twig["Blade/Twig Templates"]
    end
```
Sources: [`app/Api/V1/Controllers/Controller.php:1-60`]()

## Contribution Guidelines and Rules

To maintain code quality and prevent low-effort spam or automated pull requests, Firefly III enforces strict contribution policies:

*   **Pre-approval**: Pull requests introducing new financial concepts, or exceeding 25 lines of changes, must be discussed with the maintainer prior to submission. `[.github/pull_request_template.md:5-7]()`
*   **Security Policy**: Security vulnerabilities must be reported privately to `james@firefly-iii.org` rather than through public GitHub issues. `[.github/security.md:50-64]()`
*   **AI Disclosure**: Contributors must explicitly disclose any AI tool usage (such as for code generation or documentation) within the pull request template. `[.github/pull_request_template.md:38-54]()`

Sources: `[.github/pull_request_template.md:1-61]()`, `[.github/security.md:1-106]()`

## Child Pages Overview

For deeper technical details, refer to the following child pages:

-   **Testing Infrastructure** (#8.1) — Test suite structure, PHPUnit configuration, database factories, and common test patterns.
-   **Console Commands and Maintenance** (#8.2) — Artisan commands across Correction, Upgrade, Integrity, Tools, and System namespaces, plus the cron runner.
-   **CI, Code Quality and Release Pipeline** (#8.3) — GitHub Actions workflows, issue automation configurations, Mago, PHPStan, PHPCS rules, and the release mechanism.

## Release and Versioning Pipeline

Releases are handled automatically via GitHub Actions workflows defined in `[.github/workflows/release.yml]()`. The pipeline validates code style, runs static analysis, updates translations via Crowdin, builds frontend assets, and tags new versions.

```mermaid
graph LR
    Dev["develop"] -- "Merge" --> Main["main"]
    Main -- "Workflow: release.yml" --> Tag["Tag (vX.Y.Z)"]
    Tag --> Docker["Docker Build"]
    Tag --> GHRelease["GitHub Release"]
```
Sources: `[.github/workflows/release.yml:1-21]()`

### Key Development Entities

| Entity | Path | Role |
| :--- | :--- | :--- |
| **API Base Controller** | `app/Api/V1/Controllers/Controller.php` | Base controller class for all V1 REST API endpoints. |
| **Pull Request Template** | `.github/pull_request_template.md` | Enforces contribution rules and AI usage disclosures. |
| **Security Policy** | `.github/security.md` | Outlines vulnerability reporting procedures and private disclosure rules. |
| **Release Workflow** | `.github/workflows/release.yml` | CI/CD automation pipeline for testing, linting, and releases. |

Sources: [`app/Api/V1/Controllers/Controller.php:1-60`]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/Http/Controllers/System/InstallController.php](app/Http/Controllers/System/InstallController.php)
- [app/Http/Middleware/Installer.php](app/Http/Middleware/Installer.php)
- [app/Support/System/IsOldVersion.php](app/Support/System/IsOldVersion.php)
- [composer.json](composer.json)
- [phpunit.xml](phpunit.xml)
- [tests/integration/Support/Models/BillDateCalculatorTest.php](tests/integration/Support/Models/BillDateCalculatorTest.php)
- [tests/integration/Support/NavigationCustomEndOfPeriodTest.php](tests/integration/Support/NavigationCustomEndOfPeriodTest.php)
- [tests/unit/Support/Calendar/CalculatorTest.php](tests/unit/Support/Calendar/CalculatorTest.php)
- [tests/unit/Support/Calendar/Periodicity/IntervalTestCase.php](tests/unit/Support/Calendar/Periodicity/IntervalTestCase.php)
- [tests/unit/Support/NavigationAddPeriodTest.php](tests/unit/Support/NavigationAddPeriodTest.php)
- [tests/unit/Support/NavigationEndOfPeriodTest.php](tests/unit/Support/NavigationEndOfPeriodTest.php)
- [tests/unit/Support/NavigationPreferredCarbonFormatByPeriodTest.php](tests/unit/Support/NavigationPreferredCarbonFormatByPeriodTest.php)
- [tests/unit/Support/NavigationPreferredCarbonFormatTest.php](tests/unit/Support/NavigationPreferredCarbonFormatTest.php)
- [tests/unit/Support/NavigationPreferredEndOfPeriodTest.php](tests/unit/Support/NavigationPreferredEndOfPeriodTest.php)
- [tests/unit/Support/NavigationPreferredRangeFormatTest.php](tests/unit/Support/NavigationPreferredRangeFormatTest.php)
- [tests/unit/Support/NavigationPreferredSqlFormatTest.php](tests/unit/Support/NavigationPreferredSqlFormatTest.php)
- [tests/unit/Support/NavigationStartOfPeriodTest.php](tests/unit/Support/NavigationStartOfPeriodTest.php)
- [tests/unit/Support/Search/QueryParser/AbstractQueryParserInterfaceParseQueryTester.php](tests/unit/Support/Search/QueryParser/AbstractQueryParserInterfaceParseQueryTester.php)

</details>



The Firefly III test suite ensures the integrity of double-entry financial calculations, API consistency, and application stability. It utilizes PHPUnit as the primary testing framework, complemented by static analysis tools and code style enforcers configured via `composer.json` and `phpunit.xml`.

Sources: [composer.json:187-195](), [phpunit.xml:1-69]()

## Test Suite Structure

Firefly III categorizes tests into three primary test suites defined in `phpunit.xml`: `unit`, `integration`, and `feature`. These tests are organized under the `tests/` directory according to the application component they target.

### Unit Tests
Unit tests focus on isolated helper classes, calculation engines, and support logic that do not require an active database connection or full Laravel container boot.
*   **Support Logic**: Extensive testing of date manipulations, timezones, and period calculations within classes such as `FireflyIII\Support\Navigation` [tests/unit/Support/NavigationEndOfPeriodTest.php:27-27]() and `FireflyIII\Support\Calendar\Calculator` [tests/unit/Support/Calendar/CalculatorTest.php:28-28]().
*   **Data Providers**: Heavy use of PHPUnit `#[DataProvider]` attributes to feed various financial frequencies (e.g., `1D`, `weekly`, `MTD`, `3M`) into test assertions [tests/unit/Support/NavigationEndOfPeriodTest.php:46-51](), [tests/unit/Support/NavigationAddPeriodTest.php:47-56]().
*   **Mocking**: Use of `Log::spy()` to verify that expected error logs are generated when invalid parameters are passed to navigation or support methods [tests/unit/Support/NavigationEndOfPeriodTest.php:158-164]().

### Integration Tests
Integration tests verify interactions between multiple application components, including database queries, service containers, and Eloquent models.
*   **Base Class**: Most integration tests extend `Tests\integration\TestCase` [tests/unit/Support/NavigationEndOfPeriodTest.php:42-42]().
*   **Feature Verification**: Testing complex workflows like custom period calculations which rely on database or runtime configuration state [tests/integration/Support/NavigationCustomEndOfPeriodTest.php:36-49]().

### Feature Tests
Feature tests simulate end-to-end HTTP requests, routing, authentication tiers, and full controller logic responses.

**Test Flow to Code Entity Mapping**
This diagram maps abstract test requirements to concrete classes and configuration files within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UnitTesting"]
        B["IntegrationTesting"]
        C["PHPUnitExecution"]
    end

    subgraph "CodeEntitySpace"
        D["phpunit.xml"]
        E["Tests\unit\Support\NavigationEndOfPeriodTest"]
        F["FireflyIII\Support\Navigation"]
        G["Tests\integration\TestCase"]
    end

    C -->|"configured by"| D
    A -->|"contains"| E
    E -->|"exercises"| F
    B -->|"extends"| G

    style A stroke-width:2px
    style D stroke-dasharray: 5 5
```
Sources: [phpunit.xml:47-57](), [tests/unit/Support/NavigationEndOfPeriodTest.php:27-42](), [tests/integration/Support/NavigationCustomEndOfPeriodTest.php:36-49]()

## PHPUnit Configuration and Environment

The test environment is specified in `phpunit.xml`, enforcing strict error handling, high-performance in-memory drivers, and dedicated test suites.

| Configuration Item | Setting / Value | Source |
| :--- | :--- | :--- |
| **Framework Bootstrap** | `vendor/autoload.php` | [phpunit.xml:27-27]() |
| **Database Connection** | `sqlite` (in-memory) | [phpunit.xml:38-38]() |
| **Application Environment** | `testing` | [phpunit.xml:37-37]() |
| **Strictness Flags** | `failOnRisky="true"`, `failOnWarning="true"` | [phpunit.xml:31-32]() |
| **Execution Order** | `depends,defects` | [phpunit.xml:30-30]() |

```xml
<!-- Example testsuites definition from phpunit.xml -->
<testsuites>
    <testsuite name="unit">
        <directory suffix="Test.php">./tests/unit</directory>
    </testsuite>
    <testsuite name="integration">
        <directory suffix="Test.php">./tests/integration</directory>
    </testsuite>
    <testsuite name="feature">
        <directory suffix="Test.php">./tests/feature</directory>
    </testsuite>
</testsuites>
```
Sources: [phpunit.xml:22-69]()

## Factories and Common Test Patterns

### Data Providers for Financial Logic
Due to the complex nature of financial cycles and calendar periods, tests rely heavily on `yield`-based data providers. These provide comprehensive coverage for edge cases like leap years and month-end boundary conditions.

```php
// Example structure from NavigationEndOfPeriodTest.php
public static function provideDates(): iterable
{
    yield 'month' => ['month', Carbon::now(), Carbon::now()->addMonth()->subDay()->endOfDay()];
    yield 'MTD'   => ['MTD', Carbon::now(), Carbon::now()->endOfMonth()];
}
```
Sources: [tests/unit/Support/NavigationEndOfPeriodTest.php:53-150](), [tests/unit/Support/NavigationAddPeriodTest.php:58-164]()

### Test Execution Pipeline
Test suites and code quality checks are orchestrated via Composer scripts defined in `composer.json`.

**Testing Pipeline Execution**
```mermaid
graph LR
    Start["composer test scripts"] --> Unit["unit-test script"]
    Start --> Integ["integration-test script"]
    Start --> Cov["coverage script"]

    Unit --> PHPUnitUnit["phpunit --testsuite unit"]
    Integ --> PHPUnitInteg["phpunit --testsuite integration"]
    Cov --> PHPUnitAll["phpunit -c phpunit.xml"]

    style Start stroke-width:2px
    style PHPUnitAll stroke-dasharray: 5 5
```
Sources: [composer.json:187-195](), [phpunit.xml:47-57]()

---

# Page: Console Commands and Maintenance

# Console Commands and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Models/Transaction/StoreController.php](app/Api/V1/Controllers/Models/Transaction/StoreController.php)
- [app/Api/V1/Controllers/Models/Transaction/UpdateController.php](app/Api/V1/Controllers/Models/Transaction/UpdateController.php)
- [app/Api/V1/Controllers/System/CronController.php](app/Api/V1/Controllers/System/CronController.php)
- [app/Api/V1/Requests/Autocomplete/AutocompleteRequest.php](app/Api/V1/Requests/Autocomplete/AutocompleteRequest.php)
- [app/Api/V1/Requests/System/CronRequest.php](app/Api/V1/Requests/System/CronRequest.php)
- [app/Console/Commands/Correction/ClearsEmptyForeignAmounts.php](app/Console/Commands/Correction/ClearsEmptyForeignAmounts.php)
- [app/Console/Commands/Correction/CorrectsDatabase.php](app/Console/Commands/Correction/CorrectsDatabase.php)
- [app/Console/Commands/Correction/CorrectsGroupAccounts.php](app/Console/Commands/Correction/CorrectsGroupAccounts.php)
- [app/Console/Commands/Correction/CorrectsInvertedBudgetLimits.php](app/Console/Commands/Correction/CorrectsInvertedBudgetLimits.php)
- [app/Console/Commands/Correction/CorrectsOpeningBalanceCurrencies.php](app/Console/Commands/Correction/CorrectsOpeningBalanceCurrencies.php)
- [app/Console/Commands/Correction/RemovesLinksToDeletedObjects.php](app/Console/Commands/Correction/RemovesLinksToDeletedObjects.php)
- [app/Console/Commands/Export/ExportsData.php](app/Console/Commands/Export/ExportsData.php)
- [app/Console/Commands/Integrity/ReportsIntegrity.php](app/Console/Commands/Integrity/ReportsIntegrity.php)
- [app/Console/Commands/Integrity/ValidatesFilePermissions.php](app/Console/Commands/Integrity/ValidatesFilePermissions.php)
- [app/Console/Commands/System/VerifySecurityAlerts.php](app/Console/Commands/System/VerifySecurityAlerts.php)
- [app/Console/Commands/Tools/ApplyRules.php](app/Console/Commands/Tools/ApplyRules.php)
- [app/Console/Commands/Tools/Cron.php](app/Console/Commands/Tools/Cron.php)
- [app/Console/Commands/Upgrade/AddsTransactionIdentifiers.php](app/Console/Commands/Upgrade/AddsTransactionIdentifiers.php)
- [app/Console/Commands/Upgrade/UpgradesAccountCurrencies.php](app/Console/Commands/Upgrade/UpgradesAccountCurrencies.php)
- [app/Console/Commands/Upgrade/UpgradesAccountMetaData.php](app/Console/Commands/Upgrade/UpgradesAccountMetaData.php)
- [app/Console/Commands/Upgrade/UpgradesAttachments.php](app/Console/Commands/Upgrade/UpgradesAttachments.php)
- [app/Console/Commands/Upgrade/UpgradesBillsToRules.php](app/Console/Commands/Upgrade/UpgradesBillsToRules.php)
- [app/Console/Commands/Upgrade/UpgradesBudgetLimitPeriods.php](app/Console/Commands/Upgrade/UpgradesBudgetLimitPeriods.php)
- [app/Console/Commands/Upgrade/UpgradesBudgetLimits.php](app/Console/Commands/Upgrade/UpgradesBudgetLimits.php)
- [app/Console/Commands/Upgrade/UpgradesCreditCardLiabilities.php](app/Console/Commands/Upgrade/UpgradesCreditCardLiabilities.php)
- [app/Console/Commands/Upgrade/UpgradesCurrencyPreferences.php](app/Console/Commands/Upgrade/UpgradesCurrencyPreferences.php)
- [app/Console/Commands/Upgrade/UpgradesDatabase.php](app/Console/Commands/Upgrade/UpgradesDatabase.php)
- [app/Console/Commands/Upgrade/UpgradesJournalNotes.php](app/Console/Commands/Upgrade/UpgradesJournalNotes.php)
- [app/Console/Commands/Upgrade/UpgradesLiabilities.php](app/Console/Commands/Upgrade/UpgradesLiabilities.php)
- [app/Console/Commands/Upgrade/UpgradesMultiPiggyBanks.php](app/Console/Commands/Upgrade/UpgradesMultiPiggyBanks.php)
- [app/Console/Commands/Upgrade/UpgradesRecurrenceMetaData.php](app/Console/Commands/Upgrade/UpgradesRecurrenceMetaData.php)
- [app/Console/Commands/Upgrade/UpgradesTransferCurrencies.php](app/Console/Commands/Upgrade/UpgradesTransferCurrencies.php)
- [app/Events/Model/TransactionGroup/CreatedSingleTransactionGroup.php](app/Events/Model/TransactionGroup/CreatedSingleTransactionGroup.php)
- [app/Events/Model/TransactionGroup/TransactionGroupEventFlags.php](app/Events/Model/TransactionGroup/TransactionGroupEventFlags.php)
- [app/Events/Model/TransactionGroup/TransactionGroupEventObjects.php](app/Events/Model/TransactionGroup/TransactionGroupEventObjects.php)
- [app/Events/Model/TransactionGroup/UpdatedSingleTransactionGroup.php](app/Events/Model/TransactionGroup/UpdatedSingleTransactionGroup.php)
- [app/Http/Controllers/System/CronController.php](app/Http/Controllers/System/CronController.php)
- [app/Jobs/WarnAboutBills.php](app/Jobs/WarnAboutBills.php)
- [app/Listeners/Model/TransactionGroup/ProcessesNewTransactionGroup.php](app/Listeners/Model/TransactionGroup/ProcessesNewTransactionGroup.php)
- [app/Listeners/Model/TransactionGroup/ProcessesUpdatedTransactionGroup.php](app/Listeners/Model/TransactionGroup/ProcessesUpdatedTransactionGroup.php)
- [app/Listeners/Model/TransactionGroup/SupportsGroupProcessingTrait.php](app/Listeners/Model/TransactionGroup/SupportsGroupProcessingTrait.php)
- [app/Models/PeriodStatistic.php](app/Models/PeriodStatistic.php)
- [app/Repositories/PeriodStatistic/PeriodStatisticRepository.php](app/Repositories/PeriodStatistic/PeriodStatisticRepository.php)
- [app/Repositories/PeriodStatistic/PeriodStatisticRepositoryInterface.php](app/Repositories/PeriodStatistic/PeriodStatisticRepositoryInterface.php)
- [app/Services/Internal/Support/CreditRecalculateService.php](app/Services/Internal/Support/CreditRecalculateService.php)
- [app/Services/Internal/Update/GroupCloneService.php](app/Services/Internal/Update/GroupCloneService.php)
- [app/Support/Binder/CLIToken.php](app/Support/Binder/CLIToken.php)
- [app/Support/Cronjobs/AbstractCronjob.php](app/Support/Cronjobs/AbstractCronjob.php)
- [app/Support/Cronjobs/AutoBudgetCronjob.php](app/Support/Cronjobs/AutoBudgetCronjob.php)
- [app/Support/Cronjobs/BillWarningCronjob.php](app/Support/Cronjobs/BillWarningCronjob.php)
- [app/Support/Cronjobs/ExchangeRatesCronjob.php](app/Support/Cronjobs/ExchangeRatesCronjob.php)
- [app/Support/Cronjobs/RecurringCronjob.php](app/Support/Cronjobs/RecurringCronjob.php)
- [app/Support/Cronjobs/WebhookCronjob.php](app/Support/Cronjobs/WebhookCronjob.php)
- [app/Support/Http/Controllers/CronRunner.php](app/Support/Http/Controllers/CronRunner.php)
- [app/Support/Http/Controllers/PeriodOverview.php](app/Support/Http/Controllers/PeriodOverview.php)
- [database/migrations/2025_09_25_175248_create_period_statistics.php](database/migrations/2025_09_25_175248_create_period_statistics.php)
- [resources/views/partials/form/transaction/submission-options.blade.php](resources/views/partials/form/transaction/submission-options.blade.php)

</details>



The Firefly III maintenance and background task system is driven by Laravel Artisan console commands grouped into several namespaces: `Correction`, `Upgrade`, `Integrity`, `Tools`, and `System`. These commands handle scheduled automation via the cron runner, data repairs, schema upgrades, and rule processing.

Sources: `app/Console/Commands/Tools/Cron.php:44-60]`, `app/Console/Commands/Upgrade/UpgradesDatabase.php:42-50]()

---

## The Cron System and Cronjob Classes

The central entry point for scheduled background execution is the `firefly-iii:cron` command (`app/Console/Commands/Tools/Cron.php`) [app/Console/Commands/Tools/Cron.php:44](). It acts as an orchestrator that iterates through system users [app/Console/Commands/Tools/Cron.php:65-67]() and dispatches specialized cronjob classes extending `AbstractCronjob`.

### Cron Execution Logic and Options

The `Cron` command supports various flags to isolate or force specific tasks:
- `--force`: Bypasses default throttling intervals [app/Console/Commands/Tools/Cron.php:51]().
- `--date=YYYY-MM-DD`: Simulates execution on a specific historical or future date [app/Console/Commands/Tools/Cron.php:52]().
- Task-specific flags (`--download-cer`, `--create-recurring`, `--create-auto-budgets`, `--send-subscription-warnings`, `--check-version`, `--send-webhook-messages`) [app/Console/Commands/Tools/Cron.php:53-58]().

| Flag | Cronjob Class | Responsibility |
| :--- | :--- | :--- |
| `--download-cer` | `ExchangeRatesCronjob` [app/Support/Cronjobs/ExchangeRatesCronjob.php]() | Fetches and updates currency exchange rates. |
| `--create-recurring` | `RecurringCronjob` [app/Support/Cronjobs/RecurringCronjob.php]() | Generates recurring transactions due for the period. |
| `--create-auto-budgets` | `AutoBudgetCronjob` [app/Support/Cronjobs/AutoBudgetCronjob.php]() | Creates automatic budget limits. |
| `--send-subscription-warnings` | `BillWarningCronjob` [app/Support/Cronjobs/BillWarningCronjob.php]() | Scans for overdue bills/subscriptions and sends alerts. |
| `--check-version` | `UpdateCheckCronjob` [app/Support/Cronjobs/UpdateCheckCronjob.php]() | Queries remote version data to check for Firefly III updates. |
| `--send-webhook-messages` | `WebhookCronjob` [app/Support/Cronjobs/WebhookCronjob.php]() | Dispatches queued or stray webhook payloads. |

**Cron Task to Code Entity Mapping**
Title: "Cron System Natural Language to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Run scheduled cron tasks'"]
        NL2["'Fetch exchange rates'"]
        NL3["'Generate recurring items'"]
    end

    subgraph "Code Entity Space"
        CE1["FireflyIII\\Console\\Commands\\Tools\\Cron"]
        CE2["FireflyIII\\Support\\Cronjobs\\ExchangeRatesCronjob"]
        CE3["FireflyIII\\Support\\Cronjobs\\RecurringCronjob"]
        CE4["FireflyIII\\Support\\Cronjobs\\AutoBudgetCronjob"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> CE2
    CE1 --> CE3
    CE1 --> CE4
```
Sources: [app/Console/Commands/Tools/Cron.php:44-162](), [app/Support/Cronjobs/ExchangeRatesCronjob.php](), [app/Support/Cronjobs/RecurringCronjob.php](), [app/Support/Cronjobs/AutoBudgetCronjob.php]()

---

## Correction Commands (`Correction` Namespace)

Commands in the `Correction` namespace are designed to repair structural data inconsistencies, account misalignments, and legacy formatting issues.

### Group Account Correction (`correction:group-accounts`)
The `CorrectsGroupAccounts` command [app/Console/Commands/Correction/CorrectsGroupAccounts.php:38]() identifies transaction groups where multiple journals contain conflicting source or destination accounts. It queries grouped transaction journals with a count greater than 1 [app/Console/Commands/Correction/CorrectsGroupAccounts.php:60-69]() and dispatches an `UpdatedSingleTransactionGroup` event with the `unifyOnly` flag enabled [app/Console/Commands/Correction/CorrectsGroupAccounts.php:79-94]() to harmonize account mappings.

**Correction Workflow Mapping**
Title: "Correction Namespace Natural Language to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_FIX["'Fix split transaction accounts'"]
        NL_DB["'Correct database discrepancies'"]
    end

    subgraph "Code Entity Space"
        CMD_GA["FireflyIII\\Console\\Commands\\Correction\\CorrectsGroupAccounts"]
        CMD_DB["FireflyIII\\Console\\Commands\\Correction\\CorrectsDatabase"]
        EVT_UTG["FireflyIII\\Events\\Model\\TransactionGroup\\UpdatedSingleTransactionGroup"]
    end

    NL_FIX --> CMD_GA
    NL_DB --> CMD_DB
    CMD_GA --> EVT_UTG
```
Sources: [app/Console/Commands/Correction/CorrectsGroupAccounts.php:38-98](), [app/Console/Commands/Correction/CorrectsDatabase.php]()

---

## Upgrade Commands (`Upgrade` Namespace)

The upgrade subsystem manages schema evolution and data migration across major version releases.

### Database Upgrade Orchestration (`firefly-iii:upgrade-database`)
The `UpgradesDatabase` command [app/Console/Commands/Upgrade/UpgradesDatabase.php:42]() acts as the master migration runner for non-standard schema transitions. 

1. **Initial Setup**: Executes connection verification, database migrations with seeders, PostgreSQL sequence repairs, and decryption tasks [app/Console/Commands/Upgrade/UpgradesDatabase.php:103-109]().
2. **Sequential Upgrades**: Iterates through an array of upgrade commands (e.g., `upgrade:600-liabilities`, `upgrade:610-account-balance`, `upgrade:620-piggy-banks`) [app/Console/Commands/Upgrade/UpgradesDatabase.php:72-81]() with optional `--force` handling [app/Console/Commands/Upgrade/UpgradesDatabase.php:84-86]().
3. **Build Tracking**: Updates the `ff3_build_time` preference and generates a fresh installation ID upon completion [app/Console/Commands/Upgrade/UpgradesDatabase.php:97-98]().

Sources: [app/Console/Commands/Upgrade/UpgradesDatabase.php:42-110]()

---

## Integrity and System Commands (`Integrity` & `System` Namespaces)

- **Integrity (`FireflyIII\\Console\\Commands\\Integrity\\...`)**: Contains diagnostic commands such as `ReportsIntegrity` and `ValidatesFilePermissions` to inspect storage directories, file locks, and orphaned database references.
- **System (`FireflyIII\\Console\\Commands\\System\\...`)**: Houses operational utilities like `VerifySecurityAlerts` to check security parameters and notifications.

Sources: [app/Console/Commands/Integrity/ReportsIntegrity.php](), [app/Console/Commands/Integrity/ValidatesFilePermissions.php](), [app/Console/Commands/System/VerifySecurityAlerts.php]()

---

## Tooling and Automation (`Tools` Namespace)

### Retroactive Rule Application (`firefly-iii:apply-rules`)
The `ApplyRules` command [app/Console/Commands/Tools/ApplyRules.php:43]() allows users to apply transaction rules retroactively across historical data.

- **Authentication & Validation**: Verifies user access tokens via `VerifiesAccessToken` [app/Console/Commands/Tools/ApplyRules.php:46] and validates input ranges [app/Console/Commands/Tools/ApplyRules.php:89-92]().
- **Engine Execution**: Initializes `RuleEngineInterface`, injects rule selections, and appends filter operators (`account_id`, `date_after`, `date_before`) before triggering execution [app/Console/Commands/Tools/ApplyRules.php:113-134]().

Sources: [app/Console/Commands/Tools/ApplyRules.php:43-141]()

---

# Page: CI, Code Quality and Release Pipeline

# CI, Code Quality and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/php-cs-fixer/composer.lock](.ci/php-cs-fixer/composer.lock)
- [.ci/phpstan.neon](.ci/phpstan.neon)
- [.ci/phpstan.sh](.ci/phpstan.sh)
- [.github/label-actions.yml](.github/label-actions.yml)
- [.github/workflows/cleanup.yml](.github/workflows/cleanup.yml)
- [.github/workflows/close-duplicates.yml](.github/workflows/close-duplicates.yml)
- [.github/workflows/closed-issues.yml](.github/workflows/closed-issues.yml)
- [.github/workflows/depsreview.yml](.github/workflows/depsreview.yml)
- [.github/workflows/issues-reply-old-versions.yml](.github/workflows/issues-reply-old-versions.yml)
- [.github/workflows/label-actions.yml](.github/workflows/label-actions.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [app/Api/V1/Controllers/System/ReleaseNotesController.php](app/Api/V1/Controllers/System/ReleaseNotesController.php)
- [app/Api/V1/Requests/User/PreferenceStoreRequest.php](app/Api/V1/Requests/User/PreferenceStoreRequest.php)
- [app/Exceptions/GracefulNotFoundHandler.php](app/Exceptions/GracefulNotFoundHandler.php)
- [app/Handlers/Observer/DeletedAccountObserver.php](app/Handlers/Observer/DeletedAccountObserver.php)
- [app/Providers/FireflySessionProvider.php](app/Providers/FireflySessionProvider.php)
- [app/Repositories/Journal/JournalAPIRepository.php](app/Repositories/Journal/JournalAPIRepository.php)
- [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php](app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php)
- [releases.md](releases.md)
- [resources/assets/v3/js/api/system/release-notes.js](resources/assets/v3/js/api/system/release-notes.js)
- [resources/release-notes/6.7.8.md](resources/release-notes/6.7.8.md)
- [resources/release-notes/develop-2026-10-06.md](resources/release-notes/develop-2026-10-06.md)
- [resources/release-notes/develop-2026-10-07.md](resources/release-notes/develop-2026-10-07.md)
- [resources/release-notes/develop-2026-10-09.md](resources/release-notes/develop-2026-10-09.md)

</details>



## Purpose and Scope
This page documents the continuous integration (CI) workflows, code quality enforcement tools, static analysis configurations, repository automation scripts, and release/update-check mechanisms utilized in Firefly III. It covers GitHub Actions workflow definitions, PHPStan and Mago configurations, issue management automation, and the release verification logic.

Sources:
- [.github/workflows/release.yml:1-208]()
- [.ci/phpstan.neon:1-68]()
- [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php:1-110]()

---

## GitHub Actions Workflows and CI Pipeline
The primary CI and release orchestration pipeline is defined in `.github/workflows/release.yml` [.github/workflows/release.yml:1-208](). It supports manual dispatch (`workflow_dispatch`) with inputs for version strings, execution speed (`quick`), and PHP version, as well as scheduled weekly runs [.github/workflows/release.yml:4-20]().

The pipeline executes the following sequential stages:
1. **Validation & Checkout**: Validates the version argument (must start with `develop`, `v`, or `branch`) and checks out the repository with full history [.github/workflows/release.yml:26-44]().
2. **Environment Setup**: Configures Node.js (v24), PHP (via `shivammathur/setup-php@v2` with extensions `mbstring`, `intl`, `zip`, `bcmath`), and Git parameters [.github/workflows/release.yml:45-86]().
3. **PHP Linting**: Runs parallel syntax checks across all PHP files excluding the `vendor` directory [.github/workflows/release.yml:87-109]().
4. **Code Cleanup & Formatting**: Executes `JC5/firefly-iii-dev@main` with the `ff3:code` action, runs Mago formatting (`./vendor/bin/mago format`), and checks coding style via `.ci/phpcs.sh` [.github/workflows/release.yml:110-136]().
5. **Static Analysis & Lints**: Executes Mago linting (`./vendor/bin/mago lint`), PHPStan analysis (`.ci/phpstan.sh`), and Blade template linting (`php artisan blade:lint`) [.github/workflows/release.yml:137-152]().
6. **Asset & Translation Pipeline**: Interacts with Crowdin, generates JSON translation maps (`ff3:json-translations v3`), builds the frontend assets via Vite/npm, and updates `CHANGELOG.md` and `THANKS.md` [.github/workflows/release.yml:153-208]().

```mermaid
graph TD
    Trigger["workflow_dispatch / schedule"] --> Validate["Validate Input & Checkout"]
    Validate --> SetupPHP["Setup PHP & Node"]
    SetupPHP --> LintPHP["Parallel PHP Syntax Lint"]
    LintPHP --> Cleanup["JC5/firefly-iii-dev ff3:code"]
    Cleanup --> MagoFormat["mago format"]
    MagoFormat --> PHPCS[".ci/phpcs.sh"]
    PHPCS --> MagoLint["mago lint"]
    MagoLint --> PHPStan[".ci/phpstan.sh"]
    PHPStan --> BladeLint["artisan blade:lint"]
    BladeLint --> Assets["npm run build & Crowdin"]
    Assets --> Release["Changelog & Release Packaging"]

    style Trigger fill:#f9f,stroke:#333,stroke-width:2px
    style PHPStan fill:#f9f,stroke:#333,stroke-width:2px
    style MagoLint fill:#f9f,stroke:#333,stroke-width:2px
```
*Figure 1: CI Pipeline Workflow Execution Flow.*

Sources:
- [.github/workflows/release.yml:1-208]()

---

## Code Quality and Static Analysis Tools
Firefly III enforces strict static analysis and code style rules using PHPStan, Mago, and PHP_CodeSniffer.

### PHPStan Configuration
PHPStan is configured via `.ci/phpstan.neon` [.ci/phpstan.neon:1-68](). It targets the `app`, `database`, `routes`, `config`, and bootstrap files at analysis level `6` [.ci/phpstan.neon:25-31,67](). Certain diagnostic checks (such as deprecated properties, dynamic method names, and missing generic type declarations) are explicitly ignored to prevent noise while preserving critical strict typing checks [.ci/phpstan.neon:35-64]().

Execution is handled by `.ci/phpstan.sh`, which detects whether it is running within GitHub Actions (`$GITHUB_ACTIONS == "true"`), switching between GitHub-specific error formatting and tabular CLI output [.ci/phpstan.sh:32-46]().

```mermaid
graph TD
    Start["Execute .ci/phpstan.sh"] --> CheckEnv{"Is GITHUB_ACTIONS == true?"}
    CheckEnv -- Yes --> GitHubFormat["phpstan analyse --error-format=github"]
    CheckEnv -- No --> TableFormat["phpstan analyse --error-format=table > phpstan-report.txt"]
    GitHubFormat --> Exit["Exit with PHPStan Code"]
    TableFormat --> Exit

    style Start fill:#f9f,stroke:#333,stroke-width:2px
    style GitHubFormat fill:#f9f,stroke:#333,stroke-width:2px
    style TableFormat fill:#f9f,stroke:#333,stroke-width:2px
```
*Figure 2: PHPStan Execution Flow (`.ci/phpstan.sh`).*

Sources:
- [.ci/phpstan.neon:1-68]()
- [.ci/phpstan.sh:1-48]()

---

## Issue and PR Automation
Repository maintenance is heavily automated through specialized GitHub Actions workflows and configuration files.

### Workflow Automation Summary
- **Stale Issue Management**: `.github/workflows/stale.yml` flags issues and pull requests lacking activity after 14 days and closes them after 7 additional days, exempting items with milestones or the `triage` label [.github/workflows/stale.yml:1-40]().
- **Thread Locking**: `.github/workflows/lock.yml` locks issues, pull requests, and discussions inactive for more than 21 days [.github/workflows/lock.yml:1-29]().
- **Duplicate Issue Closing**: `.github/workflows/close-duplicates.yml` listens for the `.duplicate <issue-number>` command in issue comments, retrieves the reference issue title via `gh issue view`, posts an automated notification, and helps manage duplicate reports [.github/workflows/close-duplicates.yml:1-39]().
- **Old Version & Debug Info Enforcement**: `.github/workflows/issues-reply-old-versions.yml` checks newly opened issues against the latest releases of Firefly III and the Data Importer, prompting users to include debug information from `/debug` or upgrade if running outdated versions [.github/workflows/issues-reply-old-versions.yml:1-115]().
- **Label Actions**: `.github/label-actions.yml` defines automated comment responses and state transitions when labels such as `fixed`, `feature`, `epic`, `enhancement`, `triage`, `needs-moar-debug`, or `needs-moar-logs` are applied to issues [.github/label-actions.yml:1-125]().
- **Workflow Pruning**: `.github/workflows/cleanup.yml` prunes cancelled or skipped workflow runs and deletes workflow runs older than 3 days [.github/workflows/cleanup.yml:1-105]().

Sources:
- [.github/workflows/lock.yml:1-29]()
- [.github/workflows/cleanup.yml:1-105]()
- [.github/workflows/close-duplicates.yml:1-39]()
- [.github/workflows/issues-reply-old-versions.yml:1-115]()
- [.github/workflows/stale.yml:1-40]()
- [.github/label-actions.yml:1-125]()

---

## Release and Update-Check Mechanism
Firefly III incorporates an update-check mechanism implemented in `FireflyIII\Services\FireflyIIIOrg\Update\GitHubUpdateRequest` which implements `UpdateRequestInterface` [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php:37-45]().

### Version Comparison & Channel Filtering
The `getUpdateInformation()` method evaluates the running instance's version and build timestamp against remote GitHub releases across multiple distribution channels (`stable`, `beta`, `develop`) [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php:45-55]().

1. **Release Filtering (`filterReleases`)**: Excludes releases published before the current build timestamp, filters out releases less than a week old unless they belong to the `develop` channel, and enforces channel constraints (e.g., stable channels skip alpha and beta releases) [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php:111-146]().
2. **Newest Release Selection (`getNewest`)**: Compares candidate releases by build timestamp (for develop builds) or version number comparison (`version_compare`) [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php:148-167]().
3. **Availability Evaluation**: For develop installations, updates are flagged if the remote build timestamp is newer by more than 10 minutes [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php:72-84](). For tagged releases, standard semantic version comparison determines update availability [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php:99-108]().

```mermaid
graph TD
    Start["GitHubUpdateRequest::getUpdateInformation"] --> Fetch["Fetch GitHub Releases"]
    Fetch --> Filter["filterReleases() based on channel & age"]
    Filter --> Newest["getNewest() select highest version / build"]
    Newest --> CheckType{"Is currentVersion 'develop'?"}
    CheckType -- Yes --> CompareDate["Compare currentBuild with published_at (> 10 mins)"]
    CheckType -- No --> CompareVer["version_compare(newest, current)"]
    CompareDate --> Result["Return UpdateResponse"]
    CompareVer --> Result

    style Start fill:#f9f,stroke:#333,stroke-width:2px
    style GitHubUpdateRequest::getUpdateInformation fill:#f9f,stroke:#333,stroke-width:2px
    style Filter fill:#f9f,stroke:#333,stroke-width:2px
    style Newest fill:#f9f,stroke:#333,stroke-width:2px
```
*Figure 3: Update Check and Release Evaluation Data Flow.*

Sources:
- [app/Services/FireflyIIIOrg/Update/GitHubUpdateRequest.php:37-167]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Helpers/Collector/Extensions/AccountCollection.php](app/Helpers/Collector/Extensions/AccountCollection.php)
- [app/Helpers/Collector/Extensions/AmountCollection.php](app/Helpers/Collector/Extensions/AmountCollection.php)
- [app/Helpers/Collector/Extensions/CollectorProperties.php](app/Helpers/Collector/Extensions/CollectorProperties.php)
- [app/Helpers/Collector/Extensions/MetaCollection.php](app/Helpers/Collector/Extensions/MetaCollection.php)
- [app/Helpers/Collector/Extensions/TimeCollection.php](app/Helpers/Collector/Extensions/TimeCollection.php)
- [app/Helpers/Collector/GroupCollector.php](app/Helpers/Collector/GroupCollector.php)
- [app/Helpers/Collector/GroupCollectorInterface.php](app/Helpers/Collector/GroupCollectorInterface.php)
- [app/Http/Controllers/Json/AutoCompleteController.php](app/Http/Controllers/Json/AutoCompleteController.php)
- [app/Models/Account.php](app/Models/Account.php)
- [app/Models/Attachment.php](app/Models/Attachment.php)
- [app/Models/Bill.php](app/Models/Bill.php)
- [app/Models/Budget.php](app/Models/Budget.php)
- [app/Models/BudgetLimit.php](app/Models/BudgetLimit.php)
- [app/Models/Category.php](app/Models/Category.php)
- [app/Models/PiggyBank.php](app/Models/PiggyBank.php)
- [app/Models/PiggyBankEvent.php](app/Models/PiggyBankEvent.php)
- [app/Models/PiggyBankRepetition.php](app/Models/PiggyBankRepetition.php)
- [app/Models/Preference.php](app/Models/Preference.php)
- [app/Models/Rule.php](app/Models/Rule.php)
- [app/Models/RuleGroup.php](app/Models/RuleGroup.php)
- [app/Models/Tag.php](app/Models/Tag.php)
- [app/Models/Transaction.php](app/Models/Transaction.php)
- [app/Models/TransactionCurrency.php](app/Models/TransactionCurrency.php)
- [app/Models/TransactionGroup.php](app/Models/TransactionGroup.php)
- [app/Models/TransactionJournal.php](app/Models/TransactionJournal.php)
- [app/Support/Search/OperatorQuerySearch.php](app/Support/Search/OperatorQuerySearch.php)
- [app/User.php](app/User.php)
- [config/search.php](config/search.php)
- [resources/lang/en_US/auth.php](resources/lang/en_US/auth.php)
- [resources/lang/en_US/breadcrumbs.php](resources/lang/en_US/breadcrumbs.php)
- [resources/lang/en_US/components.php](resources/lang/en_US/components.php)
- [resources/lang/en_US/config.php](resources/lang/en_US/config.php)
- [resources/lang/en_US/demo.php](resources/lang/en_US/demo.php)
- [resources/lang/en_US/firefly.php](resources/lang/en_US/firefly.php)
- [resources/lang/en_US/form.php](resources/lang/en_US/form.php)
- [resources/lang/en_US/intro.php](resources/lang/en_US/intro.php)
- [resources/lang/en_US/list.php](resources/lang/en_US/list.php)
- [resources/lang/en_US/pagination.php](resources/lang/en_US/pagination.php)
- [resources/lang/en_US/passwords.php](resources/lang/en_US/passwords.php)
- [resources/lang/en_US/validation.php](resources/lang/en_US/validation.php)
- [routes/api.php](routes/api.php)
- [routes/breadcrumbs.php](routes/breadcrumbs.php)
- [routes/web.php](routes/web.php)

</details>



This wiki page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within Firefly III. It serves as a comprehensive reference for onboarding engineers to understand how financial concepts map directly to code entities.

## Purpose and Scope
The goal of this glossary is to bridge domain-specific personal finance terminology with the underlying PHP classes, database models, helper services, and architectural patterns implemented across the Firefly III codebase.

---

## Core Financial Entities

### Transaction Journal
The `TransactionJournal` is the central pivot for all financial records. While users see "transactions," the database stores a `TransactionJournal` to represent the event (date, description, type) and multiple `Transaction` entries to represent the movement of money between accounts (implementing double-entry bookkeeping).

*   **Implementation**: [app/Models/TransactionJournal.php:54-55]()
*   **Key Relationships**:
    *   `transactions()`: Returns the actual credit/debit rows [app/Models/TransactionJournal.php:212-215]().
    *   `transactionType()`: Defines if the event is a withdrawal, deposit, or transfer [app/Models/TransactionJournal.php:217-220]().
    *   `bill()`, `budgets()`, `categories()`, `tags()`: Metadata and organizational associations [app/Models/TransactionJournal.php:130-194]().

*Sources: [app/Models/TransactionJournal.php:54-220]()*

### Transaction Group
A container that groups one or more `TransactionJournal` objects together via a foreign key relationship. This is primarily used for complex "split" transactions where a single user action results in multiple distinct journal entries.

*   **Implementation**: [app/Models/TransactionJournal.php:202-205]()
*   **Source**: [app/Models/TransactionJournal.php:50-51]()

*Sources: [app/Models/TransactionJournal.php:50-205]()*

### Account Types
Firefly III categorizes user accounts using underlying database records and enums (`AccountTypeEnum`). The behavior of balance calculations, validations, and UI presentations depends heavily on this classification.

*   **Implementation**: [app/Models/Account.php:51-53]()
*   **Key Relationships**:
    *   `accountType()`: Links an account to its classification type [app/Models/Account.php:97-100]().
    *   `transactions()`: Associated transaction rows [app/Models/Account.php:147-150]().

*Sources: [app/Models/Account.php:51-150]()*

### Piggy Bank
A savings goal linked to one or more asset accounts. Piggy banks track accumulated savings over time using piggy bank events and repetitions, allowing users to allocate funds towards specific targets.

*   **Implementation**: [app/Models/PiggyBank.php:46-47]()
*   **Key Relationships**:
    *   `accounts()`: Belongs-to-many relationship with asset accounts, tracking current saved amounts via pivot data [app/Models/PiggyBank.php:98-101]().
    *   `piggyBankEvents()`: Tracks contributions and withdrawals [app/Models/PiggyBank.php:124-127]().

*Sources: [app/Models/PiggyBank.php:46-127]()*

---

## Technical Jargon & Systems

### Group Collector
A query builder extension helper (`GroupCollector`) used to construct complex SQL queries for transaction searches, reports, and charts. It handles the batch collection and joining of associated metadata (tags, categories, budgets, attachments) during query execution.

*   **Implementation**: [app/Helpers/Collector/GroupCollector.php:57-58]()
*   **Properties & Fields**: Initializes table selectors, sorting instructions, and field mappings for transaction journals and sources [app/Helpers/Collector/GroupCollector.php:70-161]().

*Sources: [app/Helpers/Collector/GroupCollector.php:57-161]()*

### Operator Query Search
The search parsing and execution engine (`OperatorQuerySearch`) responsible for interpreting search queries containing operators (e.g., `amount:>=50`, `tag:holiday`) and translating them into query builder constraints on the `GroupCollector`.

*   **Implementation**: [app/Support/Search/OperatorQuerySearch.php:62-63]()
*   **Key Methods**: `parseQuery()` processes raw query strings using the query parser interface [app/Support/Search/OperatorQuerySearch.php:175-184]().

*Sources: [app/Support/Search/OperatorQuerySearch.php:62-184]()*

---

## Data Flow Diagrams

### From Natural Language to Code: Transaction Creation
This diagram illustrates how a user's intent to record a financial event translates into the underlying data model classes.

```mermaid
graph TD
    User["User Input: 'Spend $50 at Store'"] --> Controller["TransactionController"]
    Controller --> Factory["TransactionFactory"]
    
    subgraph "Code Entity Space"
        Factory --> Journal["TransactionJournal (app/Models/TransactionJournal.php)"]
        Journal --> T1["Transaction (app/Models/Transaction.php): Source Asset Account (-50)"]
        Journal --> T2["Transaction (app/Models/Transaction.php): Expense Account (+50)"]
        Journal --> Type["TransactionType (Withdrawal)"]
    end
    
    Journal -.-> Metadata["Category / Budgets / Tags"]
```
*Sources: [app/Models/TransactionJournal.php:54-220](), [app/Models/Account.php:51-150]()*

### Query Collection Flow (GroupCollector)
How search queries and filters are processed into database queries via `GroupCollector`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Query["Search String: 'budget:Groceries amount:>10'"]
    end

    subgraph "Code Entity Space"
        Query --> Search["OperatorQuerySearch::parseQuery()"]
        Search --> Collector["GroupCollector (app/Helpers/Collector/GroupCollector.php)"]
        Collector --> Builder["Eloquent Builder Query Construction"]
        Builder --> DB[(Database Tables: transaction_journals & transactions)]
    end
```
*Sources: [app/Helpers/Collector/GroupCollector.php:57-161](), [app/Support/Search/OperatorQuerySearch.php:62-184]()*

---

## Abbreviations & Domain Terms

| Term | Meaning | Code Reference / Description |
| :--- | :--- | :--- |
| **PC** | **Primary Currency** | The user's main administration currency used for aggregate totals and conversions (`pc_amount`). |
| **Split** | **Split Transaction** | A single `TransactionJournal` container associated with multiple `Transaction` debit/credit rows. |
| **Auto-Budget** | **Automatic Budgeting** | A mechanism to automatically assign available funds to budgets based on previous period limits. |
| **Enrichment** | **API JSON Enrichment** | The pipeline that batch-hydrates balances, currency conversions, and notes for REST API responses. |
| **Magic Day** | **Recurrence Day Offset** | The specific day of the month used for monthly or yearly recurring transaction templates. |
| **MFA / 2FA** | **Multi-Factor Authentication** | Security verification layer managed via Google2FA integration. |
| **BIC / IBAN** | **Bank Identifiers** | International bank account and institution numbers validated during account management. |

*Sources: [resources/lang/en_US/firefly.php:34-37](), [resources/lang/en_US/validation.php:30-45]()*