# Parameter Modulation

**Goal:** Modulate parameters safely and smoothly.

## 1. Click-Free Smoothing

Sweep a filter cutoff without clicks using exponential smoothing:

```cpp
#include <sonicforge/smoothed_value.hpp>
#include <sonicforge/state_variable_filter.hpp>
#include <sonicforge/oscillator.hpp>

int main() {
    constexpr float sample_rate = 48000.0F;

    sonicforge::Oscillator osc{sonicforge::Waveform::SAW, 110.0F, sample_rate};
    sonicforge::StateVariableFilter filter{
        sonicforge::FilterMode::Lowpass, 200.0F, 0.5F, sample_rate};

    sonicforge::SmoothedValue<sonicforge::SmoothingMode::Multiplicative> cutoff;
    cutoff.reset(200.0F, sample_rate);
    cutoff.set_ramp_duration(0.5F);
    cutoff.set_target(4000.0F);

    float buffer[256];
    osc.process_block(buffer, 256);

    for (int i = 0; i < 256; ++i) {
        filter.set_cutoff_hz(cutoff.process());
        buffer[i] = filter.process(buffer[i]);
    }

    return 0;
}
```

## 2. Real-Time Thread-Safe Modulation

Demonstrate thread-safe parameter changes from a simulated UI thread:

```cpp
#include <sonicforge/oscillator.hpp>
#include <thread>
#include <atomic>
#include <chrono>

std::atomic<bool> running{true};

int main() {
    constexpr float sample_rate = 48000.0F;
    sonicforge::Oscillator osc{sonicforge::Waveform::SAW, 440.0F, sample_rate};

    std::thread ui_thread([&]() {
        for (int i = 0; i < 10; ++i) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
            // Thread-safe lock-free atomic parameter update
            osc.set_frequency(440.0F + i * 100.0F);
        }
        running = false;
    });

    float buffer[256];
    while (running) {
        osc.process_block(buffer, 256);
    }

    ui_thread.join();
    return 0;
}
```
