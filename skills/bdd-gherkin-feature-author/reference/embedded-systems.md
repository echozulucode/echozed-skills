# BDD for Embedded Systems

**When to read this:** The system under test is firmware (bare-metal microcontroller, RTOS), an embedded Linux device with multiple services, an IoT product, or any context where "the application" is a physical device rather than a web/desktop UI.

---

## Why BDD for embedded?

Embedded teams often skip BDD because Cucumber/Behave don't run on a microcontroller. That misses the point. BDD is mainly a **specification and conversation** practice; the executable-test side is secondary. Even on bare-metal firmware, Gherkin scenarios serve as:

- A common language between firmware engineers, hardware engineers, product owners, and integrators
- Living documentation that survives team turnover
- A driver for off-target tests (run the logic on a host with stubbed hardware, executed via a higher-level language)
- A traceability artifact for safety-critical or regulated products

The Gherkin best practices don't change in embedded contexts - the **what** stays the same. A few patterns are specific to embedded, covered below.

---

## Describe behavior at the interface, not the hardware

For a bare-metal device, the "user" is whoever observes the device's outputs - LEDs, displays, actuators, network packets, log messages, GPIO pins. Scenarios describe what those external signals do in response to inputs and conditions.

**Bad (internal hardware detail):**
```gherkin
When the ADC register reads above 0xC8
Then bit 3 of GPIOA is set high
```

**Good (interface-level):**
```gherkin
When the temperature sensor reads above 80 degrees Celsius
Then the overheat warning LED turns on
```

The step definition (or hardware-in-the-loop harness) handles the ADC register, the GPIO bit, and the actual measurement. The scenario describes what an integrator or end-user observes.

For embedded Linux, "interface" usually means the daemon's public API: D-Bus signals, CLI commands, log output, file system effects, network responses.

---

## One behavior per scenario - even for firmware

The temptation to script a long device sequence in a single scenario is strong in embedded contexts ("power on, connect, send data, receive update"). Resist it. Each distinct behavior gets its own scenario.

**Bad (one giant end-to-end):**
```gherkin
Scenario: Full device lifecycle
  When the device is powered on
  Then it boots within 5 seconds
  When the device joins the network
  Then it appears in the gateway's device list
  When the device sends a sensor reading
  Then the cloud API receives the data
```

**Good (split):**
```gherkin
Scenario: Device boots into operational state
  When the device is powered on
  Then the device reaches operational state within 5 seconds

Scenario: Device joins the network on startup
  Given the device is powered on
  When the device attempts to join the gateway
  Then the device appears in the gateway's device list

Scenario: Sensor readings reach the cloud
  Given the device is connected to the gateway
  When the device sends a sensor reading
  Then the cloud API receives the data within one second
```

A failure pinpoints the broken behavior instead of leaving you to guess where in a 12-step chain things went wrong.

---

## Two-tier scenarios for multi-service devices

Embedded Linux devices often run multiple custom services or daemons - `SensorService`, `UpdateService`, `PowerMonitor`, etc. Apply two layers of BDD:

### Service-level scenarios

Each service gets its own feature file describing its behavior in isolation. Other services are stubbed or bypassed. This is structurally similar to microservices BDD on a server.

```gherkin
Feature: Sensor Service Data Collection

  Scenario: Service stores readings during normal operation
    Given the sensor service is running
    When a sensor reports a reading of 22.5°C
    Then the reading is recorded in the local store
```

### Device-level scenarios

A separate set of feature files describes the entire device's behavior, with all services running together. These are the integration tests.

```gherkin
@device @integration
Feature: Device Power Management

  Scenario: Low battery triggers low-power mode
    Given the device is running on battery
      And the battery is above 10%
    When the battery falls below 10%
    Then all services enter low-power mode
      And a low-battery warning is logged
```

Tag the integration scenarios so they can be run separately - they're slower and require a real device or full simulation. Service scenarios run faster and can execute on every commit.

---

## Tag for hardware variants and modes

Embedded products often have hardware variants (`@HWv1`, `@HWv2`), build variants (`@baremetal`, `@linux`, `@rtos`), or feature flags (`@with-cellular`). Use tags to control which scenarios run on which targets.

```gherkin
@HWv2 @cellular
Scenario: Device falls back to cellular when WiFi is unavailable
  Given the device has a cellular modem
  When WiFi connectivity is lost
  Then the device connects via cellular within 30 seconds
```

Optional pattern: bracket the scenario title with the variant when it helps readability.

```gherkin
Scenario: [Bare Metal] Motor shuts off on overload
Scenario: [Linux] Service auto-recovers after crash
```

---

## Off-target and hardware-in-the-loop testing

Most embedded BDD setups don't run Cucumber on the device. Instead:

- **Off-target / host simulation**: compile the firmware logic for the host (with hardware abstraction stubbed out) and run BDD scenarios against the simulation. Fast, runs in CI on every commit.
- **Hardware-in-the-loop (HIL)**: a test harness toggles real GPIO/UART/CAN inputs and observes outputs (sensors, robot actuators, screen-OCR cameras for displays). Slow, runs on a dedicated rig nightly or per-PR for critical paths.
- **On-target with remote control**: for embedded Linux, run the device and drive it from a test runner machine over SSH/serial/network.

The Gherkin doesn't change between these. Step definitions translate the high-level steps into whatever interaction the test layer supports.

---

## Timing in embedded scenarios

Time-sensitive behavior is common (boot times, response latencies, debounces). The same intent-first rule applies: specific timings shouldn't pollute scenarios unless they're part of the contract.

**Spelled-out time as part of a requirement** - acceptable:
```gherkin
Scenario: Device boots within startup window
  When the device is powered on
  Then the device reaches operational state within 5 seconds
```

**Implementation-detail timing** - push to YAML:
```gherkin
# Bad - the 200ms debounce is an internal tuning value
When the user presses the button for 200 ms
Then the button press is registered
```

```gherkin
# Good - "briefly" maps to the debounce threshold in YAML
When the user presses the button briefly
Then the button press is not registered

When the user presses the button deliberately
Then the button press is registered
```

For asynchronous behavior, the test harness polls or waits for events (using callbacks or polling intervals) rather than burning fixed sleeps into scenarios.

---

## Maintain alignment with requirements

In regulated embedded development (medical, automotive, aerospace), scenarios often need traceability to requirements documents.

- Use tags like `@REQ-1234` to link scenarios to requirement IDs.
- For values driven by standards (a 50ms response latency mandated by spec), tag the scenario `@regulatory` and reference the requirement in the scenario name or a comment.
- Keep the YAML interaction contract's `reference` field populated - it ties values back to source documents.

When requirements change, scenarios change first; implementation follows.

---

## Quick adapt of the principles

| General BDD principle | Embedded context |
| --- | --- |
| Describe what, not how | Describe the device's externally observable behavior, not registers or interrupts |
| One behavior per scenario | Each device state change or response is its own scenario |
| Background sparingly | Use Background for "device is powered on and idle" type setup |
| Externalize constants | Timings, ADC thresholds, retry counts → YAML |
| Tag with intent | Use tags for hardware variants, build types, integration vs unit, regulated values |
| Three Amigos | Include hardware engineers; "implementable in firmware" is part of the conversation |

---

## When *not* to use Gherkin in embedded

- Pure timing-loop or interrupt-priority logic where there's no human-observable behavior
- Driver-level register manipulation - that's a unit test concern
- Performance benchmarks (use a benchmarking framework, not BDD)
- Anything where the test pyramid says "this should be a unit test" - BDD is for acceptance, not exhaustive verification
