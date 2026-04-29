# Thread Safety Model

SonicForge DSP guarantees real-time thread safety for parameter modulation.

## Thread Safety Contract

| Operation | Thread Safety | Context |
|-----------|---------------|---------|
| `process()` / `process_block()` | Audio thread only | Modifies internal DSP state |
| Parameter Setters (`set_frequency`, `set_cutoff_hz`, etc.) | **Thread-safe** | Can be called from UI/control threads |
| Getters / State reset | Not safe during `process()` | May return inconsistent data or corrupt state if run concurrently |

## Implementation
Lock-free parameter access is achieved using `std::atomic` with `memory_order_relaxed`. This ensures no mutex locks or priority inversions ever block the audio callback.
