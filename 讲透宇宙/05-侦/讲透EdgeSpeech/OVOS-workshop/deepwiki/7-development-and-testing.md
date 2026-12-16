<!-- source: DeepWiki mcp.deepwiki.com · repo OpenVoiceOS/OVOS-workshop · page 7 Development and Testing · fetched 2026-11-25 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [test/unittests/skills/test_base.py](test/unittests/skills/test_base.py)
- [test/unittests/skills/test_fallback_skill.py](test/unittests/skills/test_fallback_skill.py)
- [test/unittests/skills/test_ovos.py](test/unittests/skills/test_ovos.py)
- [test/unittests/test_abstract_app.py](test/unittests/test_abstract_app.py)
- [test/unittests/test_decorators.py](test/unittests/test_decorators.py)
- [test/unittests/test_skill.py](test/unittests/test_skill.py)

</details>



This document covers the development workflows, testing methodologies, and debugging practices for building skills and applications with the OVOS Workshop framework. It provides guidance on writing effective unit tests, using the testing infrastructure, and leveraging continuous integration pipelines to ensure code quality.

For information about the testing framework infrastructure details, see [Testing Framework](#7.1). For debugging techniques and troubleshooting common issues, see [Debugging and Troubleshooting](#7.2).

## Testing Framework Overview

The OVOS Workshop provides a comprehensive testing framework built around the `FakeBus` system and specialized testing utilities. The framework supports testing all skill types, from basic OVOSSkill implementations to specialized skills like FallbackSkill and OVOSCommonPlaybackSkill.

### Core Testing Components

```mermaid
graph TB
    subgraph "Testing Infrastructure"
        FB["FakeBus"]
        SL["SkillLoader"]
        TU["TestCase Classes"]
        MK["Mock Objects"]
    end
    
    subgraph "Skill Under Test"
        OS["OVOSSkill Instance"]
        SH["Skill Handlers"]
        SE["Skill Events"]
        SS["Skill Settings"]
    end
    
    subgraph "Test Verification"
        EM["Emitted Messages"]
        EV["Event Registration"]
        IH["Intent Handling"]
        SC["State Changes"]
    end
    
    FB --> OS
    SL --> OS
    TU --> FB
    TU --> SL
    MK --> SH
    
    OS --> EM
    SE --> EV
    SH --> IH
    SS --> SC
    
    TU --> EM
    TU --> EV
    TU --> IH
    TU --> SC
    
    style FB fill:#e1f5fe
    style OS fill:#f3e5f5
    style TU fill:#fff3e0
```

Sources: [test/unittests/test_skill.py:1-160](), [test/unittests/skills/test_base.py:1-535]()

The testing framework centers around `FakeBus`, which simulates the message bus infrastructure without requiring a running OVOS instance. This allows isolated testing of skill functionality and message handling.

### FakeBus Integration Pattern

```mermaid
graph LR
    subgraph "Test Setup"
        TC["TestCase.setUp()"]
        FB_INIT["FakeBus()"]
        MSG_CAP["Message Capture"]
        SL_INIT["SkillLoader()"]
    end
    
    subgraph "Skill Loading"
        SL_LOAD["skill.load()"]
        SI["Skill Instance"]
        EH["Event Handlers"]
        IR["Intent Registration"]
    end
    
    subgraph "Test Execution"
        MSG_EMIT["bus.emit(Message)"]
        HANDLER_CALL["Handler Execution"]
        MSG_VERIFY["Message Verification"]
        STATE_CHECK["State Assertions"]
    end
    
    TC --> FB_INIT
    FB_INIT --> MSG_CAP
    MSG_CAP --> SL_INIT
    SL_INIT --> SL_LOAD
    SL_LOAD --> SI
    SI --> EH
    SI --> IR
    
    EH --> MSG_EMIT
    IR --> MSG_EMIT
    MSG_EMIT --> HANDLER_CALL
    HANDLER_CALL --> MSG_VERIFY
    MSG_VERIFY --> STATE_CHECK
    
    style FB_INIT fill:#e1f5fe
    style SI fill:#f3e5f5
    style MSG_VERIFY fill:#fff3e0
```

Sources: [test/unittests/test_skill.py:45-59](), [test/unittests/skills/test_base.py:16-27]()

## Unit Testing Patterns

### Basic Skill Testing Structure

The framework provides standard patterns for testing skill initialization, intent registration, and message handling:

```python
class TestSkill(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus()
        self.bus.emitted_msgs = []
        
        def get_msg(msg):
            msg = json.loads(msg)
            self.bus.emitted_msgs.append(msg)
        
        self.bus.on("message", get_msg)
        self.skill = SkillLoader(self.bus, skill_directory)
        self.skill.load()
```

### Testing Intent Registration and Event Handling

The testing framework verifies that skills properly register intents and handle events according to expected patterns:

| Test Category | Verification Method | Key Assertions |
|---------------|-------------------|----------------|
| Intent Registration | Message capture from `padatious:register_intent` | Intent names, file paths, languages |
| Event Handlers | Registered event list inspection | Handler function binding |
| Message Context | Context field validation | `skill_id` propagation |
| Skill Lifecycle | Initialization state checks | `is_fully_initialized`, startup completion |

Sources: [test/unittests/test_skill.py:72-98](), [test/unittests/skills/test_base.py:314-367]()

### Testing Specialized Skill Types

Different skill types require specific testing approaches:

```mermaid
graph TB
    subgraph "FallbackSkill Testing"
        FBT["FallbackSkill"]
        FP["Priority Testing"]
        FCA["can_answer() Testing"]
        FH["Fallback Handler Testing"]
    end
    
    subgraph "CommonPlaybackSkill Testing"
        CPS["OVOSCommonPlaybackSkill"]
        OCH["OCP Handler Testing"]
        MS["Media Search Testing"]
        PB["Playback Testing"]
    end
    
    subgraph "Application Testing"
        OAA["OVOSAbstractApplication"]
        SP["Settings Path Testing"]
        SD["Shutdown Testing"]
        IC["Intent Clearing"]
    end
    
    subgraph "Decorator Testing"
        DT["Decorator Functions"]
        KI["Killable Intent Testing"]
        AE["Abort Event Testing"]
        CC["Cleanup Callback Testing"]
    end
    
    FBT --> FP
    FBT --> FCA
    FBT --> FH
    
    CPS --> OCH
    CPS --> MS
    CPS --> PB
    
    OAA --> SP
    OAA --> SD
    OAA --> IC
    
    DT --> KI
    DT --> AE
    DT --> CC
    
    style FBT fill:#e1f5fe
    style CPS fill:#f3e5f5
    style OAA fill:#fff3e0
    style DT fill:#e8f5e8
```

Sources: [test/unittests/skills/test_fallback_skill.py:1-184](), [test/unittests/test_abstract_app.py:1-76](), [test/unittests/test_decorators.py:1-413]()

### Advanced Testing Scenarios

#### Killable Intent Testing

The framework supports testing killable intents and abort mechanisms:

```python
def test_skills_abort_event(self):
    # Test infinite loop skill behavior
    self.bus.emit(Message(f"{self.skill.skill_id}:test.intent"))
    sleep(2)
    
    # Verify intent execution
    start_msg = {'type': 'mycroft.skill.handler.start'}
    self.assertIn(start_msg, self.bus.emitted_msgs)
    
    # Test abort mechanism
    self.bus.emit(Message("mycroft.skills.abort_execution"))
    sleep(2)
    
    # Verify cleanup
    self.assertTrue(self.skill.instance.stop_called)
    tts_stop = {'type': 'mycroft.audio.speech.stop'}
    self.assertIn(tts_stop, self.bus.emitted_msgs)
```

#### Settings and State Testing

Testing patterns for skill settings and state management:

| Test Pattern | Purpose | Implementation |
|-------------|---------|----------------|
| Settings initialization | Verify initial settings loading | `_init_settings()` testing |
| Settings file watching | Test file change detection | `_start_filewatcher()` verification |
| Runtime state changes | Validate state transitions | Threading and event synchronization |
| Settings persistence | Ensure settings save correctly | File system mock verification |

Sources: [test/unittests/test_decorators.py:106-192](), [test/unittests/skills/test_base.py:90-164]()

## Continuous Integration Pipeline

The project uses GitHub Actions for automated testing across multiple Python versions and dependency configurations.

### CI/CD Workflow Structure

```mermaid
graph TD
    subgraph "Trigger Events"
        PR["Pull Request to dev"]
        PUSH["Push to master"]
        WD["Workflow Dispatch"]
    end
    
    subgraph "Build Matrix"
        P39["Python 3.9"]
        P310["Python 3.10"]
        P311["Python 3.11"]
    end
    
    subgraph "Setup Phase"
        CO["actions/checkout@v4"]
        PY["actions/setup-python@v5"]
        SYS["System Dependencies"]
        TEST_DEPS["Test Dependencies"]
    end
    
    subgraph "Test Execution"
        INSTALL["pip install -e ."]
        PYTEST["pytest --cov=ovos_workshop"]
        COV_XML["Coverage XML Report"]
    end
    
    subgraph "Coverage Reporting"
        CODECOV["codecov/codecov-action@v2"]
        UP["Upload Coverage"]
    end
    
    PR --> P39
    PR --> P310
    PR --> P311
    PUSH --> P39
    PUSH --> P310
    PUSH --> P311
    WD --> P39
    WD --> P310
    WD --> P311
    
    P39 --> CO
    P310 --> CO
    P311 --> CO
    CO --> PY
    PY --> SYS
    SYS --> TEST_DEPS
    TEST_DEPS --> INSTALL
    INSTALL --> PYTEST
    PYTEST --> COV_XML
    COV_XML --> CODECOV
    CODECOV --> UP
    
    style PYTEST fill:#e1f5fe
    style COV_XML fill:#f3e5f5
    style UP fill:#fff3e0
```

Sources: [.github/workflows/unit_tests.yml:1-68]()

### CI Configuration Details

The continuous integration pipeline includes several key phases:

| Phase | Components | Purpose |
|-------|------------|---------|
| Environment Setup | System dependencies, Python versions | Ensure consistent build environment |
| Dependency Installation | `libssl-dev`, `libfann-dev`, `portaudio19-dev` | Support audio and ML functionality |
| Test Execution | `pytest` with coverage reporting | Validate functionality across Python versions |
| Coverage Analysis | `codecov` integration | Track test coverage metrics |

The pipeline excludes certain paths from triggering builds to optimize CI resource usage: version files, documentation, examples, and configuration files that don't affect core functionality.

### Development Workflow Integration

```mermaid
graph LR
    subgraph "Developer Workflow"
        CODE["Code Changes"]
        LOCAL["Local Testing"]
        COMMIT["Git Commit"]
        PR_CREATE["Create PR"]
    end
    
    subgraph "CI Validation"
        CI_TRIGGER["CI Triggered"]
        MULTI_TEST["Multi-Python Testing"]
        COV_CHECK["Coverage Analysis"]
        PASS_FAIL["Pass/Fail Status"]
    end
    
    subgraph "Integration"
        REVIEW["Code Review"]
        MERGE["Merge to dev"]
        RELEASE["Release Process"]
    end
    
    CODE --> LOCAL
    LOCAL --> COMMIT
    COMMIT --> PR_CREATE
    PR_CREATE --> CI_TRIGGER
    CI_TRIGGER --> MULTI_TEST
    MULTI_TEST --> COV_CHECK
    COV_CHECK --> PASS_FAIL
    PASS_FAIL --> REVIEW
    REVIEW --> MERGE
    MERGE --> RELEASE
    
    style CI_TRIGGER fill:#e1f5fe
    style MULTI_TEST fill:#f3e5f5
    style PASS_FAIL fill:#fff3e0
```

Sources: [.github/workflows/unit_tests.yml:2-31]()

## Mock Objects and Test Utilities

The testing framework provides extensive mocking capabilities for isolating skill functionality:

### Common Mock Patterns

| Mock Target | Implementation | Use Case |
|-------------|----------------|----------|
| Bus Communication | `FakeBus` | Message passing simulation |
| GUI Interface | `Mock()` objects | UI interaction testing |
| File System | Path mocking | Settings and resource testing |
| External Services | API response mocking | Network-dependent skill testing |

### Test Data Management

Test skills and resources are organized in dedicated directories:

- Test skill implementations in `test/unittests/ovos_tskill_abort/`
- Locale-specific test data in `test/unittests/skills/test_locale/`
- GUI test resources in `test/unittests/skills/test_gui/`

These provide realistic testing scenarios while maintaining isolation from production code.

Sources: [test/unittests/test_skill.py:13-43](), [test/unittests/skills/test_base.py:520-535](), [test/unittests/test_abstract_app.py:48-61]()

---

