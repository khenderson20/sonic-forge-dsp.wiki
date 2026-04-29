# Waveshaper Comparison

**Goal:** Compare the sonic character of each waveshaping algorithm.

## 1. Using the Processor Wrapper
```cpp
#include <sonicforge/waveshaper.hpp>
#include <sonicforge/oscillator.hpp>

int main() {
    constexpr float sample_rate = 48000.0F;
    constexpr float drive = 3.0F;

    sonicforge::Oscillator osc{sonicforge::Waveform::SINE, 220.0F, sample_rate};
    float input[256];
    osc.process_block(input, 256);

    sonicforge::WaveshaperShape shapes[] = {
        sonicforge::WaveshaperShape::Tanh,
        sonicforge::WaveshaperShape::Poly,
        sonicforge::WaveshaperShape::HardClip,
        sonicforge::WaveshaperShape::WaveFold
    };

    for (auto shape : shapes) {
        float buffer[256];
        for (int i = 0; i < 256; ++i) buffer[i] = input[i];

        sonicforge::WaveshaperProcessor ws{shape, drive};
        ws.process_block(buffer, 256);
    }

    return 0;
}
```

## 2. Using Stateless Functions (Header-Only)
You can directly call the stateless math functions.

```cpp
#include <sonicforge/waveshaper.hpp>
#include <iostream>

int main() {
    float x = 0.5F;
    std::cout << "tanh: " << sonicforge::soft_clip_tanh(x) << "\n";
    std::cout << "poly: " << sonicforge::soft_clip_poly(x) << "\n";
    std::cout << "hard: " << sonicforge::hard_clip(x) << "\n";
    std::cout << "fold: " << sonicforge::wavefold_buchla(x) << "\n";
    
    return 0;
}
```
