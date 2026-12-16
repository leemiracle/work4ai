<!-- source: DeepWiki mcp.deepwiki.com · repo activemerchant/active_merchant · page 7 Testing & Development · fetched 2026-11-17 -->

# Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [CONTRIBUTORS](CONTRIBUTORS)
- [Gemfile](Gemfile)
- [README.md](README.md)
- [activemerchant.gemspec](activemerchant.gemspec)
- [lib/active_merchant/version.rb](lib/active_merchant/version.rb)
- [shipit.rubygems.yml](shipit.rubygems.yml)
- [test/fixtures.yml](test/fixtures.yml)

</details>



This document covers the testing infrastructure and development practices for Active Merchant. It provides guidance on running tests, setting up development environments, and contributing to the codebase. For information about contributing new gateways or bug fixes, see [Contributing Guidelines](#7.2).

## Testing Infrastructure Overview

Active Merchant employs a comprehensive testing strategy that supports over 100 payment gateways through both unit tests and remote integration tests. The testing infrastructure is designed to handle the complexity of testing against live payment APIs while maintaining reliability and security.

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Configuration"
        Fixtures["test/fixtures.yml"]
        TestHelper["test_helper.rb"]
        Gemfile["Gemfile (test groups)"]
    end
    
    subgraph "Unit Testing"
        UnitTests["Gateway Unit Tests"]
        Mocks["HTTP Mocks/Stubs"]
        CoreTests["Core Component Tests"]
    end
    
    subgraph "Remote Testing"
        RemoteTests["Remote Integration Tests"]
        LiveAPIs["Live Gateway APIs"]
        TestCredentials["Test Account Credentials"]
    end
    
    subgraph "Development Tools"
        RuboCop["RuboCop (Code Quality)"]
        Mocha["Mocha (Mocking)"]
        TestUnit["Test::Unit Framework"]
        Pry["Pry (Debugging)"]
    end
    
    Fixtures --> UnitTests
    Fixtures --> RemoteTests
    TestHelper --> UnitTests
    TestHelper --> RemoteTests
    
    UnitTests --> Mocks
    RemoteTests --> LiveAPIs
    RemoteTests --> TestCredentials
    
    Gemfile --> RuboCop
    Gemfile --> Mocha
    Gemfile --> TestUnit
    Gemfile --> Pry
```

Sources: [test/fixtures.yml:1-1400](), [Gemfile:1-16](), [activemerchant.gemspec:31-36]()

## Test Configuration System

The testing system centers around a comprehensive configuration file that manages credentials and settings for all supported gateways.

### Fixtures Configuration

```mermaid
graph LR
    subgraph "Gateway Categories"
        PublicCreds["Public Test Credentials"]
        WorkingCreds["Working Test Accounts"]
        ContactRequired["Contact Required"]
        IPRestricted["IP Whitelist Only"]
    end
    
    subgraph "fixtures.yml Structure"
        GatewayName["gateway_name:"]
        Login["login: credential"]
        Password["password: credential"]
        Merchant["merchant_id: credential"]
        TestURL["test_url: endpoint"]
        Options["gateway_options: settings"]
    end
    
    PublicCreds --> GatewayName
    WorkingCreds --> GatewayName
    ContactRequired --> GatewayName
    IPRestricted --> GatewayName
    
    GatewayName --> Login
    GatewayName --> Password
    GatewayName --> Merchant
    GatewayName --> TestURL
    GatewayName --> Options
```

The `fixtures.yml` file contains three types of gateway configurations:

| Configuration Type | Description | Examples |
|-------------------|-------------|----------|
| **Public Credentials** | Gateways with publicly available test accounts | `authorize_net`, `blue_snap`, `payflow` |
| **Working Test Accounts** | Gateways with functional test credentials | `stripe`, `braintree_blue`, `cybersource_rest` |
| **Contact Required** | Gateways requiring manual setup | `credorax`, `cyber_source`, `commerce_hub` |

Sources: [test/fixtures.yml:1-50](), [test/fixtures.yml:33-36](), [test/fixtures.yml:97-100]()

## Unit Testing Framework

Active Merchant uses Ruby's `Test::Unit` framework with `Mocha` for mocking external HTTP requests during unit tests.

### Test Dependencies

```mermaid
graph TB
    subgraph "Core Test Framework"
        TestUnit["test-unit ~> 3"]
        Mocha["mocha ~> 1"]
        Rake["rake"]
    end
    
    subgraph "Development Tools"
        Pry["pry"]
        PryByebug["pry-byebug"]
        Thor["thor"]
    end
    
    subgraph "Gateway Specific"
        Braintree["braintree >= 4.26.0"]
        ConcurrentRuby["concurrent-ruby 1.3.4"]
        Jose["jose ~> 1.2.0"]
        JWE["jwe"]
        Mechanize["mechanize"]
        Timecop["timecop"]
    end
    
    TestUnit --> Mocha
    Mocha --> Rake
    
    Pry --> PryByebug
    
    Braintree --> ConcurrentRuby
    Jose --> JWE
    JWE --> Mechanize
    Mechanize --> Timecop
```

Gateway-specific dependencies are intentionally kept in the `Gemfile` rather than `activemerchant.gemspec` to avoid forcing these dependencies on all users.

Sources: [activemerchant.gemspec:31-36](), [Gemfile:7-15]()

## Remote Testing Infrastructure

Remote tests execute against live payment gateway APIs using real test credentials. This provides end-to-end validation but requires careful credential management.

### Remote Test Configuration

```mermaid
graph TB
    subgraph "Remote Test Setup"
        LocalFixtures["~/.active_merchant/fixtures.yml"]
        RepoFixtures["test/fixtures.yml"]
        TestGroups["Gemfile test groups"]
    end
    
    subgraph "Gateway Categories"
        Tier1["Tier 1: Major Gateways"]
        Tier2["Tier 2: Regional Gateways"]
        Tier3["Tier 3: Specialty Gateways"]
    end
    
    subgraph "Credential Types"
        Public["Public Test Accounts"]
        Private["Private Test Accounts"]
        Whitelisted["IP Whitelisted Accounts"]
    end
    
    LocalFixtures --> RepoFixtures
    RepoFixtures --> TestGroups
    
    TestGroups --> Tier1
    TestGroups --> Tier2
    TestGroups --> Tier3
    
    Tier1 --> Public
    Tier2 --> Private
    Tier3 --> Whitelisted
```

Remote tests can be run using the `:remote_test` group in the Gemfile configuration.

Sources: [test/fixtures.yml:1-10](), [Gemfile:7-8](), [test/fixtures.yml:252-256]()

## Code Quality and Standards

The project maintains code quality through automated tools and consistent standards.

### Development Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **RuboCop** | Code style and quality | `~> 1.26.0` |
| **Mocha** | Test mocking framework | `~> 1` |
| **Pry** | Interactive debugging | Development dependency |
| **Test::Unit** | Testing framework | `~> 3` |

### Ruby Version Requirements

Active Merchant requires Ruby 3.1+ for security and performance reasons, as documented in the gemspec:

```ruby
s.required_ruby_version = '>= 3.1'
```

Sources: [activemerchant.gemspec:16](), [Gemfile:5](), [activemerchant.gemspec:31-36]()

## Gateway Test Patterns

### Test Credential Management

```mermaid
flowchart TD
    subgraph "Credential Sources"
        HomeDir["~/.active_merchant/fixtures.yml"]
        RepoDefault["test/fixtures.yml"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Gateway Test Types"
        UnitTest["Unit Tests (Mocked)"]
        RemoteTest["Remote Tests (Live API)"]
        CertTest["Certification Tests"]
    end
    
    subgraph "Test Execution"
        LocalDev["Local Development"]
        CI["Continuous Integration"]
        GatewayCert["Gateway Certification"]
    end
    
    HomeDir --> UnitTest
    RepoDefault --> UnitTest
    EnvVars --> RemoteTest
    
    UnitTest --> LocalDev
    RemoteTest --> CI
    CertTest --> GatewayCert
```

### Example Gateway Configurations

Working credentials are provided for several major gateways:

- **Authorize.Net**: `login: 7Tt72zseSzH`, `password: 7gTh55rdy92ZkP4z`
- **Blue Snap**: `api_username: API_146117371665767340423`
- **CyberSource REST**: `merchant_id: testrest`
- **D Local**: `login: aeaf9bbfa1`, `trans_key: 9de3769b7e`

Sources: [test/fixtures.yml:33-36](), [test/fixtures.yml:97-100](), [test/fixtures.yml:286-289](), [test/fixtures.yml:291-295]()

## Development Workflow

### Version Management

Active Merchant follows semantic versioning with regular releases. The current version is managed in a dedicated file:

```ruby
module ActiveMerchant
  VERSION = '1.137.0'
end
```

### Release Process

Based on the CHANGELOG, releases follow this pattern:
- **Major versions**: Significant architectural changes
- **Minor versions**: New gateway support, feature additions
- **Patch versions**: Bug fixes, security updates

Recent development shows active maintenance with contributions from multiple developers working on gateway updates, bug fixes, and feature enhancements.

Sources: [lib/active_merchant/version.rb:1-4](), [CHANGELOG:1-50](), [CHANGELOG:178-211]()

## Testing Best Practices

1. **Use Working Credentials**: Always verify fixtures contain working test credentials
2. **Mock External Calls**: Unit tests should mock HTTP requests to external APIs
3. **Test Edge Cases**: Include tests for error conditions and boundary cases
4. **Validate Responses**: Ensure response objects contain expected fields
5. **Security Testing**: Verify sensitive data scrubbing works correctly

The testing infrastructure supports both rapid development iteration through unit tests and comprehensive validation through remote testing against live payment gateway APIs.

---

