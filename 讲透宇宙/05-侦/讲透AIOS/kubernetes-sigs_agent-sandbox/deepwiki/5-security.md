<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 5 Security · fetched 2026-11-16 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [OWNERS](OWNERS)
- [RELEASE.md](RELEASE.md)
- [SECURITY.md](SECURITY.md)
- [SECURITY_CONTACTS](SECURITY_CONTACTS)
- [code-of-conduct.md](code-of-conduct.md)

</details>



The purpose of this page is to provide a high-level overview of the `agent-sandbox` security model, which enforces a "Secure-by-Default" execution environment for untrusted workloads such as LLM-generated scripts or interactive agent sessions [docs/security/threat_model.md:58-60](). The architecture relies on multi-tenant network isolation, secure container runtimes, and cluster-level admission guardrails managed by the core controller and extension controllers [docs/security/threat_model.md:8-12]().

This is a parent page. For deep technical details, implementation mechanics, and advanced rules, please refer to the child pages:
- [Network Policy Management](#5.1) — Managed vs Unmanaged NetworkPolicy modes, Secure Default rules, DNS isolation, KRO composition, Cilium egress allowlisting.
- [Admission Policies and Guardrails](#5.2) — Validating Admission Policies for gVisor/host namespaces, Gatekeeper, Policy Controller, Kyverno, command governance, mutating webhook example.

---

## Threat Model and Trust Boundaries

The `agent-sandbox` security model treats workloads as potentially untrusted and malicious [docs/security/threat_model.md:58-60](). The system defines strict trust boundaries to prevent container escapes, cross-tenant lateral movement, and unauthorized access to control plane components or cloud metadata endpoints [docs/security/threat_model.md:48-55]().

The primary trust boundaries include:
1. **System Control Plane to Workloads**: Trusted controllers (`SandboxTemplateReconciler`, `SandboxWarmPoolReconciler`) versus untrusted ephemeral sandbox pods [docs/security/threat_model.md:48-52]()
2. **Cross-Tenant Isolation**: Workloads belonging to different tenants must be completely isolated from each other using network policies and secure runtimes [docs/security/threat_model.md:52-53]()
3. **Workload to Host/Node**: Untrusted code must not escape the container or compromise the underlying node kernel [docs/security/threat_model.md:53-54]()

**Figure 1: Security Entity Mapping and Code Entities**
```mermaid
graph TD
    subgraph Admission_Layer_Global ["Admission Layer Global"]
        VAP["ValidatingAdmissionPolicy"]
        VAB["ValidatingAdmissionPolicyBinding"]
    end

    subgraph Control_Plane_Extensions ["extensions/controllers/sandboxtemplate_controller.go"]
        STR["SandboxTemplateReconciler"]
        SWPR["SandboxWarmPoolReconciler"]
        NP["NetworkPolicy"]
    end

    subgraph Data_Plane_Pod_Boundary ["Pod Security Boundary"]
        POD["Pod"]
        GVISOR["gVisorRuntimeClass"]
        SA["ServiceAccountToken"]
        DNS["DNSIsolation"]
    end

    VAP -->|"Validates_CEL"| POD
    STR -->|"buildDefaultNetworkPolicySpec"| NP
    NP -->|"Isolates"| POD
    POD -->|"runtimeClassName"| GVISOR
    POD -->|"automountServiceAccountToken"| SA
    SWPR -->|"Adopts"| POD
```
Sources: [extensions/controllers/sandboxtemplate_controller.go:38-44](), [docs/security/threat_model.md:33-46]()

Sources: [docs/security/threat_model.md:48-55]()

---

## Network Policy Management

Network isolation is managed centrally via `SandboxTemplate` resources and reconciled by the `SandboxTemplateReconciler` [docs/security/threat_model.md:64-66](). The system enforces a template-level shared network policy model to guarantee uniform isolation across derived sandboxes.

In `Managed` mode (the default), the controller ensures a secure `NetworkPolicy` is active by executing `buildDefaultNetworkPolicySpec` to deny internal cluster traffic while allowing public egress [extensions/controllers/sandboxtemplate_controller.go:79-107](). In `Unmanaged` mode, the controller relinquishes network policy ownership to external tools like Cilium or KRO [extensions/controllers/sandboxtemplate_controller.go:85-102](). Additionally, framework compositions using tools like KRO (`ResourceGraphDefinition`) can declaratively assemble sandboxes, services, and network policies together [examples/composing-sandbox-nw-policies/rgd.yaml:1-35]().

For details on Managed vs Unmanaged modes, Secure Default egress/ingress rules, DNS isolation, and Cilium-based per-identity egress allowlisting, see [Network Policy Management](#5.1).

Sources: [extensions/controllers/sandboxtemplate_controller.go:79-230](), [docs/security/threat_model.md:64-66](), [examples/composing-sandbox-nw-policies/rgd.yaml:1-35]()

---

## Admission Policies and Guardrails

To protect the cluster against misconfiguration and privilege escalation, `agent-sandbox` relies on Kubernetes Validating Admission Policies (VAP) defined in manifests such as `secure-sandbox-policy.yaml`, mutating webhooks, and controller-level guardrails [docs/security/threat_model.md:66-67](), [examples/policy/vap/secure-sandbox-policy.yaml:1-25](). These guardrails enforce strict defaults such as disabling `hostNetwork`, `hostPID`, and automatic service account token mounting, while mandating secure runtimes like `gVisor` via `RuntimeClass` [docs/security/threat_model.md:64-66](), [examples/policy/vap/secure-sandbox-policy.yaml:23-47]().

The `SandboxTemplateReconciler` further protects against label spoofing and privilege escalation by filtering unauthorized system annotations and injecting template hash selectors [extensions/controllers/sandboxtemplate_controller.go:169-189](). Comprehensive integration tests in `policy_test.go` validate these admission restrictions against multiple violation vectors [examples/policy/vap/policy_test.go:41-116]().

**Figure 2: Security Policy Enforcement Flow**
```mermaid
sequenceDiagram
    participant User as "UserClient"
    participant API as "K8sAPIServer"
    participant VAP as "AdmissionController"
    participant STR as "SandboxTemplateReconciler"
    participant Pod as "SandboxPod"

    User->>API: Create Sandbox
    API->>VAP: Validate Admission Policies
    Note over VAP: Check runtimeClassName & hostNetwork
    VAP-->>API: Allow/Deny
    API->>STR: Reconcile SandboxTemplate
    STR->>API: Create NetworkPolicy
    Note over STR: buildDefaultNetworkPolicySpec
    API->>Pod: Enforce ServiceAccountToken & Runtime
```
Sources: [extensions/controllers/sandboxtemplate_controller.go:52-167](), [docs/security/threat_model.md:62-67]()

For details on cluster-level security enforcement using Validating Admission Policies, OPA Gatekeeper, Kyverno policies, command governance, and mutating webhooks, see [Admission Policies and Guardrails](#5.2).

Sources: [docs/security/threat_model.md:62-82](), [extensions/controllers/sandboxtemplate_controller.go:106-122](), [examples/policy/vap/secure-sandbox-policy.yaml:1-142]()

---

