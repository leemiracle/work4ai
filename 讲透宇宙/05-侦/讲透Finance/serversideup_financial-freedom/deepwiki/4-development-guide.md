<!-- source: DeepWiki mcp.deepwiki.com · repo serversideup/financial-freedom · page 4 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/content/docs/6.community/1.contributing.md](docs/content/docs/6.community/1.contributing.md)

</details>



This page provides a comprehensive overview of the development processes and guidelines for Financial Freedom. It covers environment setup, workflow, and best practices for contributing to the project. For specific installation instructions, see [Installation Guide](#2), and for detailed architecture information, see [Architecture Overview](#3).

## Development Environment Overview

Financial Freedom is designed to provide a consistent development experience across different platforms. The project uses Docker as the foundation for all development environments, ensuring that every developer works with the same stack regardless of their local machine.

```mermaid
flowchart TD
    subgraph "Development Environments"
        Local["Local Development"] --> DockerCompose["Docker Compose Environment"]
        Cloud["Cloud Development"] --> Gitpod["Gitpod Environment"]
        
        DockerCompose --> Spin["Spin CLI Tool"]
        
        subgraph "Docker Services"
            Spin --> PHP["PHP Service (Laravel)"]
            Spin --> Node["Node Service (Frontend)"]
            Spin --> Traefik["Traefik (Reverse Proxy)"]
            Spin --> Mailpit["Mailpit (Mail Testing)"]
        end
        
        Gitpod --> GitpodWorkspace["Gitpod Workspace"]
        GitpodWorkspace --> GitpodServices["Docker Services"]
    end
```

Sources: [docs/content/docs/6.community/1.contributing.md:17-65]()

### Local Development with Docker and Spin

Financial Freedom uses a tool called [Spin](https://serversideup.net/open-source/spin/) to improve the developer experience with Docker. Spin is a lightweight bash wrapper for Docker Compose that streamlines common tasks and provides consistency across development environments.

#### Setup Process

```mermaid
flowchart TD
    Clone["Clone Repository"] --> CopyEnv["Copy .env File"]
    CopyEnv --> InstallComposer["Install PHP Dependencies"]
    InstallComposer --> InstallNode["Install Node Dependencies"]
    InstallNode --> GenerateKey["Generate App Key"]
    GenerateKey --> RunMigrations["Run Database Migrations"]
    RunMigrations --> ConfigureHosts["Configure Hosts File"]
    ConfigureHosts --> StartContainers["Start Containers"]
    StartContainers --> RunVite["Run Vite for Frontend (if needed)"]
```

Sources: [docs/content/docs/6.community/1.contributing.md:67-178]()

The local development setup involves the following steps:

1. **Docker Installation**: Docker must be installed on your machine.

2. **Spin Setup**: You can either:
   - Install Spin globally following the [official documentation](https://serversideup.net/open-source/spin/docs)
   - Use the version included with the project via Composer

3. **Repository Setup**:
   ```bash
   # Clone the repository
   git clone git@github.com:serversideup/financial-freedom.git
   
   # Navigate to the project directory
   cd financial-freedom
   
   # Copy environment file
   cp .env.example .env
   ```

4. **Installing Dependencies**:
   ```bash
   # Install PHP dependencies
   spin run php composer install
   
   # Install Node.js dependencies
   spin run node yarn install
   ```

5. **Application Setup**:
   ```bash
   # Generate Laravel application key
   spin run php php artisan key:generate
   
   # Run database migrations
   spin run php php artisan migrate
   ```

6. **Configure Hosts File**:
   Add the following entries to your hosts file:
   ```
   127.0.0.1 financialfreedom.dev.test
   127.0.0.1 mailpit.dev.test
   127.0.0.1 vite.dev.test
   ```

7. **Start the Development Environment**:
   ```bash
   spin up
   ```

8. **Frontend Development**:
   ```bash
   spin run node yarn dev
   ```

Sources: [docs/content/docs/6.community/1.contributing.md:67-178]()

## Development Workflow

The Financial Freedom development workflow follows a structured approach to ensure code quality and maintainability.

```mermaid
stateDiagram-v2
    [*] --> SetupEnvironment
    SetupEnvironment --> CreateBranch
    CreateBranch --> ImplementChanges
    ImplementChanges --> RunTests
    RunTests --> TestsFail
    RunTests --> TestsPass
    TestsFail --> ImplementChanges
    TestsPass --> CreatePR
    CreatePR --> ReviewProcess
    ReviewProcess --> ChangesRequested
    ReviewProcess --> Approved
    ChangesRequested --> ImplementChanges
    Approved --> Merged
    Merged --> [*]
```

Sources: [CONTRIBUTING.md:1-2]() [docs/content/docs/6.community/1.contributing.md:9-15]()

### Project Structure

Financial Freedom follows the standard Laravel and Vue.js project structure with some specific directories:

```mermaid
graph TD
    Root["Project Root"] --> App["app/ (PHP Backend Code)"]
    Root --> Resources["resources/ (Frontend Code)"]
    Root --> Database["database/ (Migrations & Seeds)"]
    Root --> Routes["routes/ (API & Web Routes)"]
    Root --> Tests["tests/ (PHP & JS Tests)"]
    Root --> Config["config/ (Laravel Config)"]
    Root --> Docker["docker/ (Container Configs)"]
    
    App --> Models["Models/"]
    App --> Http["Http/"]
    App --> Services["Services/"]
    
    Http --> Controllers["Controllers/"]
    Http --> Middleware["Middleware/"]
    
    Resources --> JS["js/ (Vue Components)"]
    Resources --> Views["views/ (Blade Templates)"]
    Resources --> CSS["css/ (Styling)"]
    
    JS --> Components["Components/"]
    JS --> Pages["Pages/"]
    JS --> Layouts["Layouts/"]
```

### Code Organization

The codebase follows a typical Laravel + Inertia.js + Vue.js structure:

| Directory | Purpose |
|-----------|---------|
| `app/Models/` | Database models (Account, Transaction, Category, etc.) |
| `app/Http/Controllers/` | Request handlers (AccountController, TransactionController, etc.) |
| `app/Services/` | Business logic services |
| `resources/js/Pages/` | Vue.js page components for Inertia.js |
| `resources/js/Components/` | Reusable Vue.js components |
| `resources/js/Layouts/` | Layout components for pages |
| `routes/web.php` | Web route definitions |
| `database/migrations/` | Database schema migrations |
| `tests/` | Automated tests |

## Frontend Development

The frontend of Financial Freedom is built with Vue.js and uses Inertia.js to connect with the Laravel backend. Vite is used as the build tool.

```mermaid
graph TD
    ViteEntryPoint["resources/js/app.js"]
    InertiaSetup["Inertia.js Setup"]
    VueComponents["Vue.js Components"]
    Pages["Page Components"]
    
    ViteEntryPoint --> InertiaSetup
    InertiaSetup --> CreateApp["Create Vue App"]
    CreateApp --> MountApp["Mount App to DOM"]
    
    VueComponents --> Pages
    Pages --> Layouts["Layout Components"]
    Pages --> SharedComponents["Shared Components"]
    
    subgraph "Vue Component Hierarchy"
        Layouts --> AppLayout["Authenticated Layout"]
        AppLayout --> PageContent["Page Content"]
        PageContent --> Dashboard["Dashboard"]
        PageContent --> Transactions["Transactions Page"]
        PageContent --> Accounts["Accounts Page"]
        PageContent --> Settings["Settings Page"]
    end
```

### Running Frontend Development Server

To work on the frontend, you need to run the Vite development server:

```bash
spin run node yarn dev
```

This will watch for changes in your frontend files and automatically rebuild them.

### Frontend Structure

The frontend code follows a component-based architecture with the following organization:

1. **Pages**: Located in `resources/js/Pages/`, these are the main page components rendered by Inertia.js.
2. **Layouts**: Located in `resources/js/Layouts/`, these provide the common structure for pages.
3. **Components**: Located in `resources/js/Components/`, these are reusable UI components.

## Backend Development

The backend of Financial Freedom is built with Laravel and follows the MVC pattern.

```mermaid
graph TD
    subgraph "HTTP Request Flow"
        Request["HTTP Request"] --> WebRoutes["routes/web.php"]
        WebRoutes --> Controllers["App\Http\Controllers"]
        Controllers --> Models["App\Models"]
        Models --> Database["Database"]
        Controllers --> Services["App\Services"]
        Controllers --> Response["HTTP Response"]
    end
    
    subgraph "Key Controllers"
        AccountController["AccountController"]
        TransactionController["TransactionController"]
        CategoryController["CategoryController"] 
        InstitutionController["InstitutionController"]
    end
    
    subgraph "Key Models"
        Account["Account"]
        Transaction["Transaction"]
        Category["Category"]
        Institution["Institution"]
        User["User"]
    end
```

### Database Migrations

Database schema changes are managed through Laravel migrations. To create a new migration:

```bash
spin run php php artisan make:migration create_new_table
```

To run migrations:

```bash
spin run php php artisan migrate
```

To rollback the last migration:

```bash
spin run php php artisan migrate:rollback
```

### Artisan Commands

Laravel's Artisan command-line tool provides various utilities for development:

| Command | Purpose |
|---------|---------|
| `php artisan make:controller ControllerName` | Create a new controller |
| `php artisan make:model ModelName` | Create a new model |
| `php artisan make:migration create_table_name` | Create a new migration |
| `php artisan make:seeder SeederName` | Create a new database seeder |
| `php artisan make:test TestName` | Create a new test class |

## Testing

Financial Freedom uses PHPUnit for backend testing and Jest for frontend testing.

### Running Tests

```bash
# Run PHP tests
spin run php php artisan test

# Run JavaScript tests
spin run node yarn test
```

### Writing Tests

Backend tests are located in the `tests/` directory, with feature tests in `tests/Feature/` and unit tests in `tests/Unit/`.

Frontend tests are located alongside the components they test, with a `.spec.js` or `.test.js` extension.

## Accessing the Application

Once your development environment is up and running, you can access the application at:

- Main application: https://financialfreedom.dev.test
- Mail testing: https://mailpit.dev.test

You'll need to register a new account at https://financialfreedom.dev.test/register to begin using the application.

Sources: [docs/content/docs/6.community/1.contributing.md:180-182]()

## Contributing Guidelines

Before making contributions to Financial Freedom, please note the following guidelines:

1. This project is in the early stages of development.
2. For feature requests, open a discussion first before submitting a pull request.
3. Follow the Laravel and Vue.js coding standards.
4. Ensure all tests pass before submitting a pull request.
5. Document any new features or changes.

Sources: [CONTRIBUTING.md:1-2]() [docs/content/docs/6.community/1.contributing.md:9-15]()

## Development Tools

Financial Freedom uses several tools to support development:

| Tool | Purpose |
|------|---------|
| Docker | Containerization platform for consistent development |
| Spin | CLI tool to simplify Docker Compose workflows |
| Laravel | PHP framework for the backend |
| Vue.js | JavaScript framework for the frontend |
| Inertia.js | Library to connect Laravel and Vue.js |
| Vite | Frontend build tool |
| PHPUnit | PHP testing framework |
| Mailpit | Email testing tool |
| Traefik | Reverse proxy for local development |

## Troubleshooting

Here are solutions to common development issues:

1. **Port conflicts**: If you see errors about ports being in use, make sure you've stopped other services like MAMP or XAMPP.

2. **Container issues**: If containers aren't starting properly, try:
   ```bash
   spin down
   spin up
   ```

3. **Database issues**: If you're having database problems, try refreshing the database:
   ```bash
   spin run php php artisan migrate:fresh
   ```

4. **Frontend build issues**: If the frontend isn't building correctly, try:
   ```bash
   spin run node yarn clean
   spin run node yarn install
   spin run node yarn dev
   ```

5. **Hosts file issues**: If you can't access the development URLs, make sure your hosts file is configured correctly.

For more detailed information about development environments, see [Local Development Setup](#4.1).

---

