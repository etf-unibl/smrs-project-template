# 3. Detailed design

*One section per module. Describe the interface, internal state, algorithms and error handling –
enough for another engineer to review the code against it.*

## heartbeat

- **Interface:** `hb_init()`, `hb_tick_1ms()`, `hb_led_is_on()` (see `src/app/heartbeat.h`)
- **State:** `s_led_on`, `s_elapsed_ms` (static, module-private)
- **Behaviour:** counts 1 ms ticks; at `HB_HALF_PERIOD_MS` toggles the LED and restarts the count.
- **Error handling:** none needed – the module has no inputs that can be invalid.
- **Requirements:** SWR-HB-001, SWR-HB-002

## limit_monitor (example)

- **Interface:** `lm_init()`, `lm_tick_1ms()`, `lm_warning_is_on()` (see `src/app/limit_monitor.h`)
- **State:** `s_warning_on`, `s_since_read_ms` (static, module-private)
- **Behaviour:** reads the sensor every `LM_PERIOD_MS`; writes the warning LED only when the state changes.
- **Error handling:** none in this example. A real sensor needs a plausibility check (range, rate of change).
- **Requirements:** SWR-LM-001 to SWR-LM-004
