# Basic Oscillator

**Goal:** Generate and examine all four waveform types.

```cpp
#include <sonicforge/oscillator.hpp>
#include <iostream>
#include <iomanip>

int main() {
    constexpr float sample_rate = 48000.0F;
    constexpr float frequency = 440.0F;
    constexpr int num_samples = 10;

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

**Compile:**
```bash
g++ -std=c++17 example.cpp -I include -o example && ./example
```
