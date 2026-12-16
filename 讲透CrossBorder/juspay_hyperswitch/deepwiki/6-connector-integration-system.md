<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 6 Connector Integration System · fetched 2026-11-17 -->

# Connector Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hyperswitch_connectors/src/connectors.rs](crates/hyperswitch_connectors/src/connectors.rs)
- [crates/hyperswitch_connectors/src/default_implementations.rs](crates/hyperswitch_connectors/src/default_implementations.rs)
- [crates/hyperswitch_connectors/src/default_implementations_v2.rs](crates/hyperswitch_connectors/src/default_implementations_v2.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the connector integration framework within HyperSwitch. This system standardizes how HyperSwitch interfaces with external payment service providers (PSPs) and payment gateways, supporting a large set of connectors such as Stripe, Adyen, Santander, and over 100 more [crates/hyperswitch_connectors/src/connectors.rs:1-61](), [crates/hyperswitch_connectors/src/connectors.rs:168-206]().

The framework encapsulates several critical capabilities including:

- **Standardized request and response transformation** using the `Connector` trait, defining how internal domain models map to connector-specific API payloads and back [crates/hyperswitch_interfaces/src/api.rs:113-136]().
- **Support for both legacy direct connectors and a next-generation Unified Connector Service (UCS)** through architecture abstractions such as `ConnectorEnum`, `BoxedConnector`, and `BoxedConnectorV2` [crates/hyperswitch_interfaces/src/connector_integration_interface.rs:73-79]().
- **Sophisticated authentication modeling** that supports diverse connector authentication mechanisms via `ConnectorAuthType` [crates/hyperswitch_domain_models/src/router_data.rs:52-52]().
- **Orchestration of complex payment flows**, including authorization, capture, refunds, disputes, and post-processing managed with traits like `Feature` and flow-specific data constructors [crates/hyperswitch_domain_models/src/router_flow_types.rs:1-27]().
- **Unified error handling and status mapping** to harmonize external API responses into internal HyperSwitch status codes and error types [crates/hyperswitch_domain_models/src/router_data.rs:53-53]().

Overall, this system enables HyperSwitch to maintain a scalable, maintainable, and extensible platform decoupled from individual PSP quirks, supporting both existing and future connector architectures.

For payment flow specifics, see [Core Payment Processing](#3). For routing logic, see [Routing & Payment Orchestration](#7).

Sources: [crates/hyperswitch_connectors/src/connectors.rs:1-61](), [crates/hyperswitch_connectors/src/connectors.rs:168-206](), [crates/hyperswitch_interfaces/src/api.rs:113-136](), [crates/hyperswitch_interfaces/src/connector_integration_interface.rs:73-79](), [crates/hyperswitch_domain_models/src/router_data.rs:52-53](), [crates/hyperswitch_domain_models/src/router_flow_types.rs:1-27]()

---

## 6.1 Connector Framework & Type System

The foundation of the connector integration system is the `Connector` trait, which encapsulates all connector-specific implementation details such as request construction, response parsing, and feature support.

To manage the extensive list of supported connectors, the `ConnectorEnum` enumerates all defined connectors, acting as a registry and switching mechanism within the routing logic.

There are two main categories of connectors reflected in the code and architecture:

- **Legacy Direct Connectors:** Fully embedded within the HyperSwitch binary, wrapped via the `BoxedConnector` type. These connectors handle request/response over HTTP using synchronous or asynchronous Rust code.
- **Unified Connector Service (UCS):** A modernized approach where connectors run as independent gRPC microservices. UCS connectors implement `BoxedConnectorV2`, communicating with HyperSwitch over protobuf-defined APIs to offload connector logic.

These pathways coexist to enable gradual migration without disruption.

```mermaid
%% Connector Type System & Registry
graph TB
    subgraph "Natural Language Space: Connector Registry"
        Registry["Connector Registry"]
        OldDirect["Legacy Direct Connector"]
        NewUCS["Unified Connector Service (UCS)"]
    end

    subgraph "Code Entity Space: Types & Enums"
        ConnectorEnum["ConnectorEnum (connector_integration_interface.rs:73-79)"]
        BoxedConnector["BoxedConnector (connector_integration_interface.rs:73-79)"]
        BoxedConnectorV2["BoxedConnectorV2 (connector_integration_interface.rs:73-79)"]
        ConnectorTrait["Connector Trait (api.rs:113-136)"]
    end

    Registry --> ConnectorEnum
    OldDirect -->|encapsulates| BoxedConnector
    NewUCS -->|encapsulates| BoxedConnectorV2
    ConnectorEnum -->|Old| BoxedConnector
    ConnectorEnum -->|New| BoxedConnectorV2
    BoxedConnector -->|implements| ConnectorTrait
```

For detailed discussion of the connector enum, trait interfaces, and architectural design decisions, see [Connector Framework & Type System](#6.1).

Sources: [crates/hyperswitch_interfaces/src/connector_integration_interface.rs:73-79](), [crates/hyperswitch_interfaces/src/api.rs:113-136]()

---

## 6.2 Connector Utilities & Helper Traits

The core data container in the connector integration pipeline is the generic `RouterData<T, Req, Resp>` struct, which carries all necessary contextual, configuration, request, and response information through the stages of connector processing.

Utility traits, including `RouterDataConversion`, provide seamless conversions between `RouterData` and the newer `RouterDataV2` variant, facilitating interoperability between legacy connectors and the UCS infrastructure.

This abstraction layer streamlines boilerplate, centralizes common utilities, and supports multiple versions of connector implementations.

```mermaid
%% RouterData Pipeline Structure
graph LR
    subgraph "Natural Language Space"
        UniversalCarrier["Universal Data Carrier (RouterData)"]
        ConversionLogic["Version Conversion (RouterDataConversion)"]
    end

    subgraph "Code Entity Space"
        RouterData["RouterData (router_data.rs:49-55)"]
        RouterDataV2["RouterDataV2 (router_data_v2.rs)"]
        RouterDataConversion["RouterDataConversion (connector_integration_interface.rs:37-66)"]
    end

    UniversalCarrier --> RouterData
    UniversalCarrier --> RouterDataV2
    ConversionLogic --> RouterDataConversion
```

For implementation specifics of these helper traits and utilities, see [Connector Utilities & Helper Traits](#6.2).

Sources: [crates/hyperswitch_domain_models/src/router_data.rs:49-55](), [crates/hyperswitch_interfaces/src/connector_integration_interface.rs:37-66]()

---

## 6.3 Data Transformation Pipeline

HyperSwitch employs a comprehensive data transformation pipeline leveraging Rust’s `TryFrom` trait implementations and transformer modules. These map internal domain types to connector-specific request formats (e.g., JSON, XML, form data) and parse connector responses back to standardized internal types.

The files `default_implementations.rs` (legacy v1 connectors) and `default_implementations_v2.rs` (UCS v2 connectors) define extensive scaffolding, types, and flow handlers covering payment operations, disputes, mandates, authentication flows, subscriptions, and more.

This pipeline ensures consistency across connectors and versioned interfaces, supporting a wide set of payment and auxiliary operations.

For detailed explanations of the transformation mechanisms and the request/response mappings, see [Data Transformation Pipeline](#6.3).

Sources: [crates/hyperswitch_connectors/src/default_implementations.rs:1-133](), [crates/hyperswitch_connectors/src/default_implementations_v2.rs:1-132]()

---

## 6.4 Connector Authentication & Configuration

Connector authentication methods vary widely across payment providers. HyperSwitch models these schemes through the enum `ConnectorAuthType`, supporting variants such as `HeaderKey`, `BodyKey`, and others, reflecting where credentials reside in the request.

Merchant-level secrets and connector metadata are managed securely within configuration stores, enabling dynamic validation and connector-specific authentication customization.

This design abstracts authentication details cleanly and enables flexible, connector-aware credential management.

For a detailed overview of authentication types, configuration patterns, metadata validation, and feature flags per connector, see [Connector Authentication & Configuration](#6.4).

Sources: [crates/hyperswitch_domain_models/src/router_data.rs:52-52](), [crates/hyperswitch_connectors/src/connectors/santander/requests.rs:46-51]()

---

## 6.5 Connector Implementation Guide

HyperSwitch offers a structured approach to adding new connectors via the `connector-template` scaffold and developer tooling such as the `add_connector.sh` script.

The guide walks through setting up connector skeletons, implementing required traits (especially the `Connector` trait), defining request/response transformers, and registering the connector.

This step-by-step approach ensures new connectors align with platform standards and integrate smoothly with the flow orchestration.

For the full implementation walkthrough, see [Connector Implementation Guide](#6.5).

Sources: [scripts/add_connector.sh:1-120]()

---

## 6.6 Connector Examples

The codebase features a rich catalog of connectors, maintained in `connectors.rs`, exposing many global and regional payment providers including Santander, Stripe, Adyen, and more.

Example implementations such as the Santander connector demonstrate complex flows involving multiple payment methods (Pix, Boleto), showcasing advanced connector logic, state transitions, and integration patterns.

These concrete examples serve as reference points for connector developers and maintainers.

For code walkthroughs and example connectors, see [Connector Examples](#6.6).

Sources: [crates/hyperswitch_connectors/src/connectors.rs:1-165]()

---

## 6.7 Unified Connector Service (UCS)

The Unified Connector Service (UCS) represents the next-generation architecture for externalizing connector processing into dedicated microservices.

Using gRPC and protobuf definitions, UCS connectors live outside HyperSwitch’s monolith and communicate remotely, improving scalability, fault isolation, and deployment agility.

Features include shadow mode for testing new connector logic and phased migration paths from legacy direct connectors.

For a comprehensive description of UCS architecture, proto contracts, and migration strategies, see [Unified Connector Service (UCS)](#6.7).

Sources: [crates/hyperswitch_interfaces/src/connector_integration_interface.rs:69-70]()

---

## 6.8 Connector Testing Infrastructure

To enforce connector integration quality, HyperSwitch incorporates extensive connector testing frameworks.

Traits such as `Connector` and `ConnectorActions` define expected behaviors for connectors, with utility test functions supporting mock flows, sanity checks, and feature coverage validation.

These tools help maintain reliable, consistent connector implementations enforcing platform contract adherence.

For detailed connector testing guides and utilities, see [Connector Testing Infrastructure](#6.8).

Sources: [crates/hyperswitch_interfaces/src/api.rs:113-136]()

---

## 6.9 Fraud Risk Management (FRM)

The Fraud Risk Management (FRM) integration is built atop the connector framework to centralize fraud risk checks across payment flows.

The framework includes specialized flow types for fraud lifecycle events like Checkout, Fulfillment, Sale, and Record Return.

These flows are modeled in both legacy and UCS variants in the `default_implementations` files and integrated with routing and scoring mechanisms for holistic fraud risk mitigation.

For full details on FRM integration, flow types, and routing behavior, see [Fraud Risk Management (FRM)](#6.9).

Sources: [crates/hyperswitch_connectors/src/default_implementations.rs:105-115](), [crates/hyperswitch_connectors/src/default_implementations_v2.rs:85-96](), [crates/hyperswitch_interfaces/src/api.rs:11-14]()

---

