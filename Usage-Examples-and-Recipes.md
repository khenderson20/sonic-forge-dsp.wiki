# Usage Examples & Recipes

This page provides practical, annotated examples demonstrating common tasks with SonicForge DSP.

---

## Example 1: Basic Oscillator with All Waveforms

**Goal:** Generate and examine all four waveform types.

```cpp
#include <sonicforge/oscillator.hpp>
#include <iostream>
#include <iomanip>

int main() {
    constexpr float sample_rate = 48000.0F;
    constexpr float frequency = 440.0F;
    constexpr int num_samples = 10;

    // Array of all waveforms
    const sonicforge::Waveform waveforms[] = {
        sonicforge::Waveform::SINE,
        sonicforge::Waveform::SAW,
        sonicforge::Waveform::SQUARE,
        sonicforge::Waveform::TRIANGLE
    };

    const char* names[] = {"Sine", "Saw", "Square", "Triangle"};

    for (int w = 0; w < 4; ++w) {
        std::cout << "\n=== " << names[w] << " Wave ===\n";

        sonicforge::Oscillator osc{waveforms[w], frequency, sample_rate};

        float buffer[256];
        osc.process_block(buffer, num_samples);

        for (int i = 0; i < num_samples; ++i) {
            std::cout << std::fixed << std::setprecision(6)
                      << "  [" << i << "]: " << buffer[i] << "\n";
        }
    }

    return 0;
}
```

**Explanation:** Creates four oscillators, one per waveform type, and prints the first 10 samples of each. Demonstrates that all waveforms output values in [-1, 1].

**Compile:**

```bash
g++ -std=c++17 example1.cpp -I include -o example1 && ./example1
```

---

## Example 2: Complete Synth Signal Chain

**Goal:** Build a classic subtractive synthesis chain: saw oscillator → lowpass filter → tanh distortion → delay.

```cpp
#include <sonicforge/oscillator.hpp>
#include <sonicforge/smoothed_value.hpp>
#include <sonicforge/state_variable_filter.hpp>
#include <sonicforge/waveshaper.hpp>
#include <sonicforge/delayline.hpp>
#include <iostream>
#include <iomanip>

int main() {
    constexpr float sample_rate = 48000.0F;

    // 1. Oscillator: Saw wave at 440 Hz
    sonicforge::Oscillator osc{sonicforge::Waveform::SAW, 440.0F, sample_rate};

    // 2. Filter: Lowpass at 2000 Hz, resonance 0.3
    sonicforge::StateVariableFilter filter{
        sonicforge::FilterMode::Lowpass, 2000.0F, 0.3F, sample_rate};

    // 3. Waveshaper: tanh saturation with 2x drive
    sonicforge::WaveshaperProcessor ws{sonicforge::WaveshaperShape::Tanh, 2.0F};

    // 4. Delay: Linear interpolation, 100 ms delay, 30% feedback
    sonicforge::DelayLine<sonicforge::DelayInterpolation::Linear> delay{24000};
    delay.set_delay(4800.0F);   // 100 ms at 48 kHz
    delay.set_feedback(0.3F);

    // Process one block
    float buffer[256];
    osc.process_block(buffer, 256);        // Step 1: Generate saw wave
    filter.process_block(buffer, 256);     // Step 2: Apply lowpass filter
    ws.process_block(buffer, 256);         // Step 3: Add tanh distortion
    delay.process_block(buffer, 256);      // Step 4: Add echo/delay

    // Print first 10 output samples
    std::cout << "Output (first 10 samples):\n";
    for (int i = 0; i < 10; ++i) {
        std::cout << std::fixed << std::setprecision(6)
                  << "  [" << i << "]: " << buffer[i] << "\n";
    }

    return 0;
}
```

**Explanation:** Demonstrates the recommended signal flow for a subtractive synth voice. Each module processes the buffer in-place, passing it to the next stage.

---

## Example 3: Click-Free Parameter Modulation with SmoothedValue

**Goal:** Sweep a filter cutoff frequency without clicks using exponential smoothing.

```cpp
#include <sonicforge/smoothed_value.hpp>
#include <sonicforge/state_variable_filter.hpp>
#include <sonicforge/oscillator.hpp>
#include <iostream>
#include <iomanip>

int main() {
    constexpr float sample_rate = 48000.0F;

    // Signal source: saw wave
    sonicforge::Oscillator osc{sonicforge::Waveform::SAW, 110.0F, sample_rate};

    // Filter with smoothable cutoff
    sonicforge::StateVariableFilter filter{
        sonicforge::FilterMode::Lowpass, 200.0F, 0.5F, sample_rate};

    // Exponential smoother for cutoff frequency
    sonicforge::SmoothedValue<sonicforge::SmoothingMode::Multiplicative> cutoff;
    cutoff.reset(200.0F, sample_rate);
    cutoff.set_ramp_duration(0.5F);  // 500 ms sweep

    // Start at 200 Hz, sweep to 4000 Hz
    cutoff.set_target(4000.0F);

    float buffer[256];
    osc.process_block(buffer, 256);

    // Apply smoothed cutoff to filter over time
    for (int i = 0; i < 256; ++i) {
        float smooth_cutoff = cutoff.process();
        filter.set_cutoff_hz(smooth_cutoff);
        buffer[i] = filter.process(buffer[i]);
    }

    // Print samples showing the sweep
    std::cout << "Filtered output with cutoff sweep:\n";
    for (int i = 0; i < 10; ++i) {
        std::cout << std::fixed << std::setprecision(6)
                  << "  [" << i << "]: " << buffer[i] << "\n";
    }

    return 0;
}
```

**Explanation:** Uses `SmoothedValue` in multiplicative mode to create a smooth 500 ms filter sweep from 200 Hz to 4000 Hz. The sample-by-sample processing applies the smoothed cutoff to avoid clicks.

---

## Example 4: Fractional Delay with Different Interpolation Modes

**Goal:** Compare the three delay interpolation modes.

```cpp
#include <sonicforge/delayline.hpp>
#include <sonicforge/oscillator.hpp>
#include <iostream>
#include <iomanip>

int main() {
    constexpr float sample_rate = 48000.0F;
    constexpr float frequency = 440.0F;

    // Generate a reference signal
    sonicforge::Oscillator osc{sonicforge::Waveform::SINE, frequency, sample_rate};
    float dry[256];
    osc.process_block(dry, 256);

    // Test each interpolation mode with a fractional delay
    float fractional_delay = 100.7F;  // Non-integer delay

    std::cout << "=== Delay Interpolation Comparison ===\n";
    std::cout << "Fractional delay: " << fractional_delay << " samples\n\n";

    // None (integer-only, rounds delay)
    {
        sonicforge::DelayLine<sonicforge::DelayInterpolation::None> dl{24000};
        dl.set_delay(fractional_delay);

        float buffer[256];
        for (int i = 0; i < 256; ++i) buffer[i] = dry[i];
        dl.process_block(buffer, 256);

        std::cout << "None:     [" << std::fixed << std::setprecision(6)
                  << buffer[100] << ", " << buffer[101] << ", " << buffer[102] << "]\n";
    }

    // Linear (2-tap interpolation)
    {
        sonicforge::DelayLine<sonicforge::DelayInterpolation::Linear> dl{24000};
        dl.set_delay(fractional_delay);

        float buffer[256];
        for (int i = 0; i < 256; ++i) buffer[i] = dry[i];
        dl.process_block(buffer, 256);

        std::cout << "Linear:   [" << std::fixed << std::setprecision(6)
                  << buffer[100] << ", " << buffer[101] << ", " << buffer[102] << "]\n";
    }

    // Lagrange3rd (4-tap cubic interpolation)
    {
        sonicforge::DelayLine<sonicforge::DelayInterpolation::Lagrange3rd> dl{24000};
        dl.set_delay(fractional_delay);

        float buffer[256];
        for (int i = 0; i < 256; ++i) buffer[i] = dry[i];
        dl.process_block(buffer, 256);

        std::cout << "Lagrange: [" << std::fixed << std::setprecision(6)
                  << buffer[100] << ", " << buffer[101] << ", " << buffer[102] << "]\n";
    }

    return 0;
}
```

**Explanation:** Creates three delay lines with the same fractional delay length (100.7 samples) and compares the output. The `None` mode rounds to the nearest integer, while `Linear` and `Lagrange3rd` interpolate for higher accuracy.

---

## Example 5: Waveshaper Comparison — All Transfer Functions

**Goal:** Compare the sonic character of each waveshaping algorithm.

```cpp
#include <sonicforge/waveshaper.hpp>
#include <sonicforge/oscillator.hpp>
#include <iostream>
#include <iomanip>

int main() {
    constexpr float sample_rate = 48000.0F;
    constexpr float drive = 3.0F;  // Heavy distortion

    // Generate a clean sine wave
    sonicforge::Oscillator osc{sonicforge::Waveform::SINE, 220.0F, sample_rate};
    float input[256];
    osc.process_block(input, 256);

    const char* names[] = {"Tanh", "Poly", "HardClip", "WaveFold"};
    sonicforge::WaveshaperShape shapes[] = {
        sonicforge::WaveshaperShape::Tanh,
        sonicforge::WaveshaperShape::Poly,
        sonicforge::WaveshaperShape::HardClip,
        sonicforge::WaveshaperShape::WaveFold
    };

    std::cout << "=== Waveshaper Comparison (drive = " << drive << ") ===\n\n";

    for (int s = 0; s < 4; ++s) {
        // Copy input
        float buffer[256];
        for (int i = 0; i < 256; ++i) buffer[i] = input[i];

        // Apply waveshaper
        sonicforge::WaveshaperProcessor ws{shapes[s], drive};
        ws.process_block(buffer, 256);

        std::cout << "--- " << names[s] << " ---\n";
        std::cout << "  Input[0]:  " << std::fixed << std::setprecision(6) << input[0] << "\n";
        std::cout << "  Output[0]: " << std::fixed << std::setprecision(6) << buffer[0] << "\n";
        std::cout << "  Min:       " << buffer[0] << "\n";  // Placeholder
        std::cout << "  Max:       " << buffer[0] << "\n";  // Placeholder
        std::cout << "\n";
    }

    return 0;
}
```

**Explanation:** Processes the same sine wave through all four waveshaper types with a drive of 3.0, showing how each algorithm distorts the signal differently.

---

## Example 6: Real-Time Parameter Modulation (Thread-Safe)

**Goal:** Demonstrate thread-safe parameter changes from a simulated UI thread.

```cpp
#include <sonicforge/oscillator.hpp>
#include <sonicforge/state_variable_filter.hpp>
#include <thread>
#include <atomic>
#include <chrono>
#include <iostream>

std::atomic<bool> running{true};

int main() {
    constexpr float sample_rate = 48000.0F;

    sonicforge::Oscillator osc{sonicforge::Waveform::SAW, 440.0F, sample_rate};
    sonicforge::StateVariableFilter filter{
        sonicforge::FilterMode::Lowpass, 1000.0F, 0.5F, sample_rate};

    // Simulated "UI thread" that modulates parameters
    std::thread ui_thread([&]() {
        for (int i = 0; i < 10; ++i) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));

            // Thread-safe: can be called while audio is processing
            osc.set_frequency(440.0F + i * 100.0F);
            filter.set_cutoff_hz(1000.0F + i * 500.0F);
        }
        running = false;
    });

    // Simulated "audio thread" processing blocks
    float buffer[256];
    while (running) {
        osc.process_block(buffer, 256);
        filter.process_block(buffer, 256);
    }

    ui_thread.join();
    std::cout << "Modulation complete.\n";

    return 0;
}
```

**Explanation:** Demonstrates the thread safety model where a UI thread can safely call `set_frequency()` and `set_cutoff_hz()` while the audio thread is processing blocks. The `std::atomic` parameters ensure lock-free, data-race-free access.

---

## Example 7: Stateless Waveshaper Functions (Header-Only)

**Goal:** Use waveshaper functions directly without the `WaveshaperProcessor` wrapper.

```cpp
#include <sonicforge/waveshaper.hpp>
#include <iostream>
#include <iomanip>

int main() {
    std::cout << "=== Stateless Waveshaper Functions ===\n\n";

    float inputs[] = {-2.0F, -1.0F, -0.5F, 0.0F, 0.5F, 1.0F, 2.0F};

    std::cout << std::fixed << std::setprecision(6);
    std::cout << "Input\t\ttanh\t\tpoly\t\thard\t\tfold\n";
    std::cout << "----------------------------------------------------------------\n";

    for (float x : inputs) {
        std::cout << x << "\t\t"
                  << sonicforge::soft_clip_tanh(x) << "\t\t"
                  << sonicforge::soft_clip_poly(x) << "\t\t"
                  << sonicforge::hard_clip(x) << "\t\t"
                  << sonicforge::wavefold_buchla(x) << "\n";
    }

    return 0;
}
```

**Explanation:** Demonstrates that all waveshaper transfer functions are header-only and stateless — they can be called directly without creating a `WaveshaperProcessor` object. This is useful for inline processing loops or custom DSP chains.

---

## Quick Reference: Module Selection Guide

| Task | Module | Notes |
|------|--------|-------|
| Generate tones | `Oscillator` | Sine, saw, square, triangle |
| EQ / Tone shaping | `StateVariableFilter` | LP, HP, BP, notch |
| Distortion / Saturation | `Waveshaper` | tanh, poly, hard clip, wavefold |
| Delay / Echo | `DelayLine` | None, linear, or Lagrange interpolation |
| Smooth parameters | `SmoothedValue` | Linear or multiplicative ramping |

---

[Diagram: Visual comparison of all four waveshaper transfer function curves]
