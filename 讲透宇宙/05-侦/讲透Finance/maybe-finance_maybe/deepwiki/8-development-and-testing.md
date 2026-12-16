<!-- source: DeepWiki mcp.deepwiki.com · repo maybe-finance/maybe · page 8 Development and Testing · fetched 2026-11-12 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [app/models/account_import.rb](app/models/account_import.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/trade.rb](app/models/trade.rb)
- [app/models/trade/create_form.rb](app/models/trade/create_form.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/models/valuation/name.rb](app/models/valuation/name.rb)
- [config/initializers/version.rb](config/initializers/version.rb)
- [db/migrate/20240206031739_replace_money_field.rb](db/migrate/20240206031739_replace_money_field.rb)
- [db/migrate/20240209174912_redo_money_storage.rb](db/migrate/20240209174912_redo_money_storage.rb)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/models/trade_test.rb](test/models/trade_test.rb)
- [test/models/valuation/name_test.rb](test/models/valuation/name_test.rb)
- [test/system/trades_test.rb](test/system/trades_test.rb)

</details>



This page covers the development tools, testing infrastructure, and contribution guidelines for the Maybe Finance project. For detailed information on setting up the development environment itself, please refer to [Development Environment](#2.1).

## Demo Data Generation

Maybe Finance includes a comprehensive demo data generation system built around the `Demo::Generator` class. This system creates realistic financial scenarios for development and testing, with deterministic data generation capabilities.

### Demo Data Generation Architecture

```mermaid
flowchart TD
    subgraph "Demo Data System"
        rake["lib/tasks/demo_data.rake"]
        generator["Demo::Generator"]
        cleaner["Demo::DataCleaner"]
        
        rake -->|"instantiates"| generator
        generator -->|"uses"| cleaner
    end
    
    subgraph "Generation Methods"
        empty["generate_empty_data!()"]
        newUser["generate_new_user_data!()"]
        default["generate_default_data!()"]
        
        generator -->|"implements"| empty
        generator -->|"implements"| newUser
        generator -->|"implements"| default
    end
    
    subgraph "Data Creation Pipeline"
        family["create_family_and_users!()"]
        categories["create_realistic_categories!()"]
        accounts["create_realistic_accounts!()"]
        transactions["create_realistic_transactions!()"]
        budget["generate_budget_auto_fill!()"]
        
        default -->|"calls"| family
        default -->|"calls"| categories
        default -->|"calls"| accounts
        default -->|"calls"| transactions
        default -->|"calls"| budget
    end
    
    subgraph "Safety & Performance"
        seeding["Deterministic PRNG Seeding"]
        timing["Performance Monitoring"]
        safety["Environment Safety Checks"]
        
        generator -->|"includes"| seeding
        generator -->|"includes"| timing
        cleaner -->|"enforces"| safety
    end
```

Sources: [app/models/demo/generator.rb](), [lib/tasks/demo_data.rake](), [app/models/demo/data_cleaner.rb]()

### Available Rake Tasks

The demo data system provides three main rake tasks for different development scenarios:

| Rake Task | Description | Generated Data | Use Case |
|-----------|-------------|----------------|----------|
| `demo_data:empty` | Creates family with no financial data | Family, 2 users (admin + member), onboarded and subscribed | Testing user flows, empty state UI |
| `demo_data:new_user` | Creates family needing onboarding | Family, 2 users, not onboarded or subscribed | Testing onboarding flow |
| `demo_data:default` | Creates comprehensive realistic dataset | Full financial portfolio with 12+ years of data | General development, testing features |

### Deterministic Data Generation

The `Demo::Generator` uses a seeded PRNG for reproducible datasets:

```mermaid
flowchart LR
    subgraph "Seeding System"
        envSeed["ENV['DEMO_DATA_SEED']"]
        randomSeed["Random.new_seed"]
        prng["@rng = Random.new(@seed)"]
        globalSeed["srand(@seed)"]
        
        envSeed -->|"if present"| prng
        randomSeed -->|"if not present"| prng
        prng -->|"seeds global RNG"| globalSeed
    end
    
    subgraph "Usage"
        rand["rand()"]
        arrayMethods["Array#sample"]
        kernelRand["Kernel.rand"]
        
        prng -->|"overrides"| rand
        globalSeed -->|"affects"| arrayMethods
        globalSeed -->|"affects"| kernelRand
    end
```

Sources: [app/models/demo/generator.rb:11-27](), [lib/tasks/demo_data.rake:25-28]()

### Using Demo Data Generator

Run these rake tasks in your development environment to generate demo data:

```bash
# Empty family (for testing UI flows)
bin/rails demo_data:empty

# New user family (for testing onboarding)
bin/rails demo_data:new_user

# Full realistic dataset (for general development)
bin/rails demo_data:default

# Use specific seed for reproducible data
DEMO_DATA_SEED=12345 bin/rails demo_data:default
```

### Generated Financial Data

The `generate_default_data!` method creates a comprehensive financial portfolio:

#### Account Types and Structure
| Account Type | Examples | Currency Support |
|-------------|----------|------------------|
| Depository | Chase Checking, Ally Checking, Marcus Savings | USD, EUR |
| Credit Cards | Amex Gold, Chase Sapphire Reserve | USD |
| Investment | Vanguard 401k, Schwab Brokerage, Fidelity Roth IRA | USD, GBP |
| Property | Primary Residence | USD |
| Vehicles | Honda Accord, Tesla Model 3 | USD |
| Loans | Home Mortgage, Car Loan, Student Loan | USD |
| Crypto | Coinbase USDC | USD |

#### Transaction Generation Overview
```mermaid
flowchart TD
    subgraph "Transaction Generation Pipeline"
        salary["generate_salary_history!()"]
        housing["generate_housing_transactions!()"]
        food["generate_food_transactions!()"]
        transport["generate_transportation_transactions!()"]
        investment["generate_investment_transactions!()"]
        transfers["generate_transfers_and_payments!()"]
        reconcile["reconcile_balances!()"]
        
        salary -->|"bi-weekly payroll"| housing
        housing -->|"monthly utilities"| food
        food -->|"groceries, restaurants"| transport
        transport -->|"gas, car payments"| investment
        investment -->|"401k, brokerage trades"| transfers
        transfers -->|"credit card cycles"| reconcile
    end
    
    subgraph "Supporting Data"
        categories["create_realistic_categories!()"]
        accounts["create_realistic_accounts!()"]
        securities["load_securities!()"]
        
        categories -->|"13 top-level categories"| salary
        accounts -->|"16 accounts across types"| salary  
        securities -->|"VTI, other securities"| investment
    end
```

Sources: [app/models/demo/generator.rb:63-84](), [app/models/demo/generator.rb:233-291](), [app/models/demo/generator.rb:156-188]()

### Data Safety and Performance

#### Environment Safety
The `Demo::DataCleaner` enforces safety constraints to prevent accidental data loss:

```mermaid
flowchart TD
    subgraph "Safety System"
        cleaner["Demo::DataCleaner"]
        safeEnvs["SAFE_ENVIRONMENTS = ['development', 'test']"]
        check["ensure_safe_environment!()"]
        
        cleaner -->|"initializes with"| check
        check -->|"validates against"| safeEnvs
    end
    
    subgraph "Data Clearing Operations"
        familyCount["family_count = Family.count"]
        threshold["if family_count > 50"]
        error["raise 'Too much data'"]
        destroy["Demo::DataCleaner.destroy_everything!"]
        
        familyCount -->|"checks"| threshold
        threshold -->|"true"| error
        threshold -->|"false"| destroy
    end
```

#### Performance Monitoring
The generator includes timing and validation systems:

```mermaid
flowchart LR
    subgraph "Performance System"
        timing["with_timing()"]
        maxSeconds["max_seconds parameter"]
        validation["validate_demo_data!()"]
        
        timing -->|"monitors duration"| maxSeconds
        timing -->|"after generation"| validation
    end
    
    subgraph "Validation Metrics"
        totalEntries["Total entries: 8k-12k"]
        tradeEntries["Trade entries: 500-1000"]
        categorization["Categorization: >=75%"]
        
        validation -->|"checks"| totalEntries
        validation -->|"checks"| tradeEntries
        validation -->|"checks"| categorization
    end
```

Sources: [app/models/demo/data_cleaner.rb:3-28](), [app/models/demo/generator.rb:92-103](), [lib/tasks/demo_data.rake:40-62]()

## Contributing and Issue Management

Maybe Finance uses a structured approach to issue management with specific templates and workflows for different types of contributions.

### Issue Template System

```mermaid
flowchart TD
    subgraph "Issue Types"
        bugIssue["Bug Report Issue"]
        otherIssue["Other Issue"]
        featureDiscussion["Feature Request Discussion"]
        dockerDiscussion["Docker Discussion"]
    end
    
    subgraph "Templates"
        bugTemplate[".github/ISSUE_TEMPLATE/bug_report.md"]
        otherTemplate[".github/ISSUE_TEMPLATE/other.md"]
        
        bugIssue -->|"uses"| bugTemplate
        otherIssue -->|"uses"| otherTemplate
    end
    
    subgraph "Routing Logic"
        isBug["Is this broken functionality?"]
        isFeature["Is this a feature request?"]
        isDocker["Is this Docker/hosting?"]
        isSensitive["Contains sensitive info?"]
        
        isBug -->|"yes"| bugIssue
        isFeature -->|"yes"| featureDiscussion
        isDocker -->|"yes"| dockerDiscussion
        isSensitive -->|"yes (paying user)"| intercom["Intercom Support"]
    end
```

### Bug Report Requirements

The bug report template requires comprehensive information for effective triage:

#### Pre-submission Checklist
- Personal/sensitive data removed from screenshots
- Search existing issues and discussions for duplicates
- Identify usage type (paying customer vs self-hosted)

#### Self-hosted User Requirements
| Field | Required Information |
|-------|---------------------|
| Commit SHA | Found in user menu, must be latest version |
| Hosting Platform | Render, Docker Compose, Umbrel, or Other |
| Reproduction Steps | Specific step-by-step instructions |
| Expected Behavior | Clear description of intended functionality |
| Evidence | Screenshots and/or recordings recommended |

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:11-62]()

### Issue Routing and Support Channels

#### Feature Requests → GitHub Discussions
Feature requests are handled through GitHub Discussions to enable community collaboration:

1. Check existing roadmap for planned features
2. Search feature request discussions for duplicates  
3. Open new discussion in "Feature Requests" category

#### Self-Hosting Support → Multiple Channels
Docker and hosting issues have dedicated support paths:

| Issue Type | Recommended Channel |
|------------|-------------------|
| Docker configuration | Docker Discussion category |
| General self-hosting | Docker hosting guide documentation |
| Dockerfile bugs | GitHub Issues (after bug identification) |

#### Sensitive Information → Intercom
Paying Maybe customers can use Intercom for support requests containing sensitive information.

Sources: [.github/ISSUE_TEMPLATE/other.md:20-34]()

### Development Workflow Integration

#### Environment Configuration
The project includes comprehensive development environment configuration:

```mermaid
flowchart TD
    subgraph "Development Files"
        gitignore[".gitignore"]
        devcontainer[".devcontainer/"]
        compose["compose-dev.yaml"]
        
        gitignore -->|"excludes"| compose
        gitignore -->|"excludes"| devcontainer
    end
    
    subgraph "Ignored Artifacts"
        logs["logs/, *.log"]
        env[".env files"]
        build["app/assets/builds/"]
        storage["storage/, tmp/"]
        coverage["coverage/"]
        
        gitignore -->|"ignores"| logs
        gitignore -->|"ignores"| env  
        gitignore -->|"ignores"| build
        gitignore -->|"ignores"| storage
        gitignore -->|"ignores"| coverage
    end
    
    subgraph "IDE Support"
        vscode[".vscode/ settings"]
        idea[".idea/ (Jetbrains)"]
        cursor[".cursor/ rules"]
        
        gitignore -->|"ignores"| vscode
        gitignore -->|"ignores"| idea
        gitignore -->|"ignores"| cursor
    end
```

Sources: [.gitignore:1-108]()

## Development Best Practices

When developing features or fixing bugs for Maybe Finance, consider the following best practices:

1. **Generate appropriate demo data** for the feature you're working on
2. **Test with multiple families** if your feature affects multi-user functionality
3. **Test with multi-currency data** if your feature deals with financial data
4. **Clear existing data** before generating new demo data to avoid conflicts
5. **Reference existing demo data generation methods** when creating new demo data generators

For specific development environment setup instructions, refer to [Development Environment](#2.1).

Sources: [app/models/demo/generator.rb](), [lib/tasks/demo_data.rake]()

---

