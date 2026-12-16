<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · extra page Mocking at System Boundaries · fetched 2026-12-01 -->

# Mocking at System Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/engineering/tdd/mocking.md](skills/engineering/tdd/mocking.md)

</details>



## Purpose and Scope

This page documents the guidance in `skills/engineering/tdd/mocking.md`: mock at system boundaries, pass external dependencies into code rather than creating them internally, and design specific operations as independently mockable functions. It also explains how to use seams—the places where behavior can be substituted—to keep mocks at those boundaries. [skills/engineering/tdd/mocking.md:3-23]()

Sources: [skills/engineering/tdd/mocking.md:3-23]()

---

## The Boundary Principle

The guidance is to mock at **system boundaries**: external APIs, databases (sometimes), time and randomness, and the file system (sometimes). It says not to mock your own classes or modules, internal collaborators, or anything you control. [skills/engineering/tdd/mocking.md:3-14]()

### System Boundary Definition

The file identifies these boundary categories and gives their mocking guidance: [skills/engineering/tdd/mocking.md:3-8]()

| Boundary type | Examples or guidance |
|---|---|
| External APIs | Payment and email APIs; listed as a boundary to mock. [skills/engineering/tdd/mocking.md:3-5]() |
| Databases | Sometimes mock; prefer a test database. [skills/engineering/tdd/mocking.md:6-6]() |
| Time and randomness | Listed as boundaries to mock. [skills/engineering/tdd/mocking.md:7-7]() |
| File system | Sometimes mock. [skills/engineering/tdd/mocking.md:8-8]() |

### Internal Collaborators (Do Not Mock)

Do not mock your own classes or modules, internal collaborators, or other components you control. The boundary rule distinguishes those internal components from external dependencies. [skills/engineering/tdd/mocking.md:10-14]()

Sources: [skills/engineering/tdd/mocking.md:3-14]()

---

## Architecture: Mock vs Real Implementation

This diagram maps the guidance’s system-boundary categories to the example operations and dependencies named in `mocking.md`. It illustrates the boundary principle, not a specific application architecture. [skills/engineering/tdd/mocking.md:3-14, 24-34, 41-53]()

**Diagram: Boundary Categories and Named Code Entities**

```mermaid
graph LR
    payment["Payment API"] --> paymentClient["paymentClient"]
    paymentClient --> processPayment["processPayment(order, paymentClient)"]
    email["Email API"] --> externalApi["External API boundary"]
    database["Database"] --> testDB["Prefer test DB"]
    time["Time and randomness"] --> boundary["System boundary"]
    filesystem["File system"] --> boundary
    processPayment --> internal["Internal code"]
    internal -.->|"Do not mock"| internalCollaborators["Your classes, modules, collaborators"]
```

Sources: [skills/engineering/tdd/mocking.md:3-14, 24-34]()

---

## Dependency Injection Patterns

At a system boundary, pass external dependencies into the function that needs them instead of creating them inside that function. The file contrasts `processPayment(order, paymentClient)`, which receives its client as a parameter, with `processPayment(order)`, which constructs a `StripeClient` using `process.env.STRIPE_KEY`. [skills/engineering/tdd/mocking.md:20-34]()

The injected form exposes the dependency at the function boundary; the internally constructed form does not. This makes the external dependency available to substitute when testing the function. [skills/engineering/tdd/mocking.md:20-34]()

**Diagram: Dependency Flow into `processPayment`**

```mermaid
graph LR
    test["Test"] --> mock["Mock paymentClient"]
    production["Production caller"] --> real["Real payment client"]
    mock --> processPayment["processPayment(order, paymentClient)"]
    real --> processPayment
    processPayment --> charge["paymentClient.charge(order.total)"]
```

Sources: [skills/engineering/tdd/mocking.md:20-34]()

---

## SDK-Style Interface Design

At system boundaries, prefer specific functions for external operations over a generic fetcher with conditional logic. The example SDK-style interface has `getUser`, `getOrders`, and `createOrder`; the generic alternative has one `fetch(endpoint, options)` function. [skills/engineering/tdd/mocking.md:37-53]()

### Interface Pattern Comparison

The specific-operation design allows each function to be mocked independently. The guidance identifies four benefits: each mock returns a specific shape, test setup needs no conditional logic, tests make exercised endpoints easier to see, and each endpoint can have its own type safety. [skills/engineering/tdd/mocking.md:55-59]()

| Interface choice | Shape | Testing implication |
|---|---|---|
| SDK-style | Separate operations such as `api.getUser`, `api.getOrders`, and `api.createOrder`. [skills/engineering/tdd/mocking.md:41-47]() | Each operation is independently mockable. [skills/engineering/tdd/mocking.md:42-47]() |
| Generic fetcher | One `api.fetch(endpoint, options)` operation. [skills/engineering/tdd/mocking.md:49-52]() | Mocking requires conditional logic inside the mock. [skills/engineering/tdd/mocking.md:49-53]() |

**Diagram: External Operations as Code Entities**

```mermaid
graph LR
    boundary["External API boundary"] --> api["api"]
    api --> getUser["getUser(id)"]
    api --> getOrders["getOrders(userId)"]
    api --> createOrder["createOrder(data)"]
    api --> genericFetch["fetch(endpoint, options)"]
    getUser --> mock["Operation-specific mock"]
    getOrders --> mock
    createOrder --> mock
    genericFetch --> conditional["Conditional logic in mock"]
```

Sources: [skills/engineering/tdd/mocking.md:37-59]()

### Benefits of the SDK Approach

- **Specific mock shape:** Each mock returns one specific shape. [skills/engineering/tdd/mocking.md:55-56]()
- **Less conditional test setup:** The design avoids conditional logic in test setup. [skills/engineering/tdd/mocking.md:57-57]()
- **Visible operations:** It is easier to see which endpoints a test exercises. [skills/engineering/tdd/mocking.md:58-58]()
- **Per-endpoint type safety:** Each endpoint can have its own type safety. [skills/engineering/tdd/mocking.md:59-59]()

Sources: [skills/engineering/tdd/mocking.md:55-59]()

---

## Seams and Codebase Design

A seam is the place in the design where a dependency can be supplied or an external operation can be isolated from internal code. In the guidance here, dependency injection creates such a point at the function parameter: `processPayment` receives `paymentClient` rather than constructing it internally. [skills/engineering/tdd/mocking.md:20-34]()

The same boundary-oriented approach applies to external APIs: specific operations such as `getUser`, `getOrders`, and `createOrder` provide distinct points for substitution. Mocks therefore belong at the seams around external dependencies, not around internal collaborators that the guidance says not to mock. [skills/engineering/tdd/mocking.md:10-14, 37-59]()

**Diagram: Boundary Seams from External System to Function Interface**

```mermaid
graph LR
    external["External payment system"] --> seam["Injected dependency seam"]
    seam --> paymentClient["paymentClient"]
    paymentClient --> processPayment["processPayment(order, paymentClient)"]
    processPayment --> internal["Internal implementation"]
    test["Test substitute"] --> seam
```

Sources: [skills/engineering/tdd/mocking.md:10-14, 20-34]()

---

## Boundary Mocking Checklist

- [ ] Is the dependency a system boundary, such as an external API, database, time/randomness, or file system? [skills/engineering/tdd/mocking.md:3-8]()
- [ ] If the dependency is a database or file system, have you considered the guidance that it may be preferable not to mock? [skills/engineering/tdd/mocking.md:6-8]()
- [ ] Are your own classes/modules and internal collaborators left unmocked? [skills/engineering/tdd/mocking.md:10-14]()
- [ ] Are external dependencies passed in rather than created inside the function? [skills/engineering/tdd/mocking.md:20-34]()
- [ ] Does the external interface use specific operations rather than a generic fetcher? [skills/engineering/tdd/mocking.md:37-53]()
- [ ] Do specific operations make mock shapes and exercised endpoints clear without conditional mock logic? [skills/engineering/tdd/mocking.md:55-59]()

Sources: [skills/engineering/tdd/mocking.md:3-59]()

---

