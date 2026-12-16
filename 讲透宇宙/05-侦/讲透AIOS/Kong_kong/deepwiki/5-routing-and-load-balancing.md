<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 5 Routing and Load Balancing · fetched 2026-11-16 -->

# Routing and Load Balancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/fix-consistent-hashing-for-hyphenated-pascal-case-headers.yml](changelog/unreleased/kong/fix-consistent-hashing-for-hyphenated-pascal-case-headers.yml)
- [changelog/unreleased/kong/fix-target-deletion.yml](changelog/unreleased/kong/fix-target-deletion.yml)
- [kong/router/atc.lua](kong/router/atc.lua)
- [kong/router/compat.lua](kong/router/compat.lua)
- [kong/router/expressions.lua](kong/router/expressions.lua)
- [kong/router/fields.lua](kong/router/fields.lua)
- [kong/router/init.lua](kong/router/init.lua)
- [kong/router/traditional.lua](kong/router/traditional.lua)
- [kong/router/transform.lua](kong/router/transform.lua)
- [kong/router/utils.lua](kong/router/utils.lua)
- [kong/runloop/balancer/balancers.lua](kong/runloop/balancer/balancers.lua)
- [kong/runloop/balancer/init.lua](kong/runloop/balancer/init.lua)
- [kong/runloop/balancer/targets.lua](kong/runloop/balancer/targets.lua)
- [kong/runloop/balancer/upstreams.lua](kong/runloop/balancer/upstreams.lua)
- [spec/01-unit/08-router_spec.lua](spec/01-unit/08-router_spec.lua)
- [spec/02-integration/05-proxy/02-router_spec.lua](spec/02-integration/05-proxy/02-router_spec.lua)
- [spec/02-integration/05-proxy/05-dns_spec.lua](spec/02-integration/05-proxy/05-dns_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua](spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua](spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua)
- [spec/02-integration/05-proxy/10-balancer/04-round-robin_spec.lua](spec/02-integration/05-proxy/10-balancer/04-round-robin_spec.lua)
- [spec/02-integration/06-invalidations/04-balancer_cache_correctness_spec.lua](spec/02-integration/06-invalidations/04-balancer_cache_correctness_spec.lua)
- [spec/fixtures/balancer_utils.lua](spec/fixtures/balancer_utils.lua)
- [spec/fixtures/https_server.lua](spec/fixtures/https_server.lua)
- [spec/fixtures/mock_webserver_tpl.lua](spec/fixtures/mock_webserver_tpl.lua)
- [spec/fixtures/router_path_handling_tests.lua](spec/fixtures/router_path_handling_tests.lua)

</details>



This document covers Kong Gateway's request routing engine and traffic distribution mechanisms. The routing system determines which service should handle incoming requests based on various matching criteria, while the load balancing system distributes traffic across multiple upstream targets and monitors their health.

For information about plugin execution during request processing, see [Request Processing Pipeline](#2.3). For upstream configuration and management via Admin API, see [Admin API Endpoints](#3.1).

## Router Architecture Overview

Kong Gateway provides multiple router implementations that can be selected via the `router_flavor` configuration option [spec/01-unit/08-router_spec.lua:7-12](). The routing system matches incoming requests to configured routes and their associated services.

### Router Flavors and Components

```mermaid
graph TB
    Request["Incoming Request"] --> RouterInit["kong.router.init"]
    RouterInit --> FlavorSelect{{"router_flavor config"}}
    
    FlavorSelect -->|"traditional"| TradRouter["kong.router.traditional"]
    FlavorSelect -->|"expressions"| ExprRouter["kong.router.expressions"]  
    FlavorSelect -->|"traditional_compatible"| CompatRouter["kong.router.compat"]
    
    TradRouter --> RouterExec["Router:exec()"]
    ExprRouter --> ATCRouter["kong.router.atc"]
    CompatRouter --> ATCRouter
    
    ATCRouter --> RouterExec
    RouterExec --> MatchResult["Route Match Result"]
    
    MatchResult --> BalancerInit["kong.runloop.balancer.init"]
    BalancerInit --> TargetSelection["Target Selection"]
    TargetSelection --> UpstreamTarget["Upstream Target"]
```

Sources: [kong/router/atc.lua:1-50](), [kong/router/compat.lua:25-27](), [spec/01-unit/08-router_spec.lua:7-23]()

### Route Matching Process

The router evaluates incoming requests against configured routes using various matching criteria. The available fields depend on whether the subsystem is `http` or `stream` [kong/router/fields.lua:20-49]().

| Matching Field | Traditional Router | Expression Router | Description |
|---|---|---|---|
| **Host** | ✅ | ✅ | HTTP Host header matching [kong/router/fields.lua:69-72]() |
| **Path** | ✅ | ✅ | URI path prefix/regex matching [kong/router/fields.lua:64-67]() |
| **Method** | ✅ | ✅ | HTTP method matching [kong/router/fields.lua:55-62]() |
| **Headers** | ✅ | ✅ | Custom header matching [kong/router/fields.lua:274-282]() |
| **Query Parameters** | ❌ | ✅ | Query string parameter matching [kong/router/fields.lua:285-292]() |
| **Source IP** | ❌ | ✅ | Client IP address matching [kong/router/fields.lua:76-83]() |
| **SNI** | ✅ | ✅ | TLS SNI matching [kong/router/fields.lua:109-116]() |

Sources: [kong/router/fields.lua:20-49](), [kong/router/traditional.lua:183-207](), [kong/router/atc.lua:71-75]()

## Router Implementation Details

For deep technical details on matching logic, see [Router Implementation](#5.1).

### Traditional Router

The traditional router (`kong.router.traditional`) uses categorical indexes for different route attributes. It supports legacy matching logic including path prefixing and regex matching [kong/router/traditional.lua:51-54]().

### Expression Router and ATC Integration

The expression router converts routes into expression syntax and uses the ATC (Atc Tree Compiler) engine for matching [kong/router/atc.lua:159-164](). It uses `resty.router.router` as the underlying execution engine [kong/router/atc.lua:53-56]().

```mermaid
graph TB
    RouteEntity["Route Entity"] --> TransformExp["transform.get_expression()"]
    TransformExp --> ATCExp["ATC Expression String"]
    ATCExp --> ATCCompile["ATC Router Compilation"]
    
    ATCCompile --> ATCContext["resty.router.context"]
    ATCCompile --> ATCRouter["resty.router.router"] 
    ATCCompile --> ATCFields["kong.router.fields"]
    
    RequestParams["Request Parameters"] --> FieldFill["fields:fill_atc_context()"]
    FieldFill --> ContextExec["router:execute(context)"]
    ContextExec --> MatchUUID["Matched Route UUID"]
    
    MatchUUID --> ServiceLookup["services_t[uuid]"]
    MatchUUID --> RouteLookup["routes_t[uuid]"]
    ServiceLookup --> MatchResult["Match Result"]
    RouteLookup --> MatchResult
```

Sources: [kong/router/atc.lua:77-88](), [kong/router/atc.lua:197-206](), [kong/router/compat.lua:12-22]()

## Load Balancing System

For details on balancing algorithms and upstream configuration, see [Balancer and Upstream Management](#5.2).

### Upstream and Target Management

Kong's load balancing system manages upstreams (logical service groups) and targets (individual backend servers). Targets are resolved via DNS and maintained in memory [kong/runloop/balancer/targets.lua:128-136]().

```mermaid
graph TB
    Upstream["Upstream Configuration"] --> BalancerCreate["balancers.create_balancer()"]
    
    Targets["Target List"] --> TargetLoad["load_targets_into_memory()"]
    TargetLoad --> DNSResolve["queryDns(target)"]
    DNSResolve --> BalancerRing["Ring Balancer"]
    
    BalancerRing --> HealthChecker["Health Checker"]
    HealthChecker --> TargetHealth["Target Health Status"]
    
    RequestRouting["Route Match"] --> BalancerExec["balancer.execute()"]
    BalancerExec --> HashCalc["get_value_to_hash()"]
    BalancerExec --> TargetSelect["balancer:getPeer()"]
```

Sources: [kong/runloop/balancer/targets.lua:83-105](), [kong/runloop/balancer/init.lua:107-111](), [kong/runloop/balancer/targets.lua:163-218]()

### Hash-Based Load Balancing

Kong supports consistent hashing for session affinity based on various request attributes such as `consumer`, `ip`, `header`, `cookie`, `path`, `query_arg`, and `uri_capture` [kong/runloop/balancer/init.lua:107-193]().

Sources: [kong/runloop/balancer/init.lua:120-174](), [spec/02-integration/05-proxy/10-balancer/03-consistent-hashing_spec.lua:36-60]()

## Health Checking System

Kong monitors upstream target health through both active and passive health checks. For details, see [Health Checking](#5.3).

```mermaid
graph TB
    UpstreamConfig["Upstream Health Config"] --> ActiveHC["Active Health Checks"]
    UpstreamConfig --> PassiveHC["Passive Health Checks"]
    
    ActiveHC --> Probes["HTTP/TCP Probes"]
    PassiveHC --> Monitor["Response Monitoring"]
    
    Probes --> HealthStatus["Target Health Status"]
    Monitor --> HealthStatus
    
    HealthStatus --> BalancerUpdate["balancer:setAddressStatus()"]
```

Sources: [spec/fixtures/balancer_utils.lua:14-46](), [spec/02-integration/05-proxy/10-balancer/01-healthchecks_spec.lua:104-114]()

## Request Processing Flow

The following sequence illustrates the transition from routing to load balancing:

### End-to-End Request Routing and Load Balancing

```mermaid
sequenceDiagram
    participant Client
    participant Router as "Router (atc.lua)"
    participant Matcher as "ATC Engine"
    participant Balancer as "Balancer (init.lua)" 
    participant Target as "Upstream Target"
    
    Client->>Router: Incoming Request
    Router->>Router: get_atc_context()
    Router->>Matcher: router:execute(context)
    
    Matcher->>Router: Route ID + Service ID
    Router->>Balancer: execute(balancer_data)
    
    Balancer->>Balancer: get_value_to_hash()
    Balancer->>Balancer: get_peer(hash)
    Balancer->>Target: Proxy to IP:Port
    Target->>Client: Response
```

Sources: [kong/router/atc.lua:197-206](), [kong/runloop/balancer/init.lua:107-193](), [spec/02-integration/05-proxy/02-router_spec.lua:186-198]()

---

