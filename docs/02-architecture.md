# 2. Software architecture

## 2.1 Context

*Show the device and everything it interacts with (sensors, actuators, operator, other systems).*

```mermaid
flowchart LR
  Operator((Operator)) -- sees --> LED[Status and warning LED]
  Sensor[Example sensor] --> FW
  subgraph Device
    FW[Firmware]
  end
  FW --> LED
```

## 2.2 Static view – layers and components

```mermaid
flowchart TB
  subgraph Application["Application (src/app)"]
    HB[heartbeat]
    LM[limit_monitor]
  end
  subgraph Drivers["Drivers (src/drivers)"]
    D[ ]
  end
  subgraph HAL["HAL interfaces (src/hal)"]
    GPIO[hal_gpio.h]
    SENS[hal_sensor.h]
  end
  subgraph Platform["Platform (platform/host or platform/target)"]
    PH[hal_gpio_host.c]
    PT[hal_gpio_target.c, console, startup, main]
    PS[platform/sim: sim_sensors.c]
  end
  HB --> GPIO
  LM --> GPIO
  LM --> SENS
  GPIO -. implemented by .-> PH
  GPIO -. implemented by .-> PT
  SENS -. implemented by .-> PS
```

| Component | Responsibility | Requirements | Integrity |
|---|---|---|---|
| heartbeat | Liveness indication | SWR-HB-001, SWR-HB-002 | QM |
| limit_monitor (example) | Warning above a sensor limit | SWR-LM-001 to SWR-LM-004 | QM |

*Rules: dependencies point downwards only. The application never touches registers. Every HAL
interface has a host implementation or a fake, so all application code can be unit-tested.*

## 2.3 Dynamic view

*State machines (Mermaid `stateDiagram-v2`) and sequence diagrams for the main scenarios.*

## 2.4 Execution model and timing (Session 6)

| Task / ISR | Trigger / period | Priority | WCET (measured / estimated) | Deadline |
|---|---|---|---|---|
| SysTick ISR | 1 ms | highest | | 1 ms |
| main loop: `hb_tick_1ms`, `lm_tick_1ms` | 1 ms | – | | 1 ms |

*If you use an RTOS: response-time analysis or utilisation test for the task set.*

## 2.5 Freedom from interference

*How are modules of different integrity separated (memory protection, timing, communication)?*

## 2.6 Resource budget

| Resource | Budget | Used (from map file) |
|---|---|---|
| Flash | | |
| RAM (incl. stacks) | | |
| CPU load | | |
