# Fractional Delay

**Goal:** Compare the three delay interpolation modes for fractional delays.

```cpp
#include <sonicforge/delayline.hpp>
#include <sonicforge/oscillator.hpp>
#include <iostream>

int main() {
    constexpr float sample_rate = 48000.0F;
    float fractional_delay = 100.7F; 

    // Generate a reference signal
    sonicforge::Oscillator osc{sonicforge::Waveform::SINE, 440.0F, sample_rate};
    float dry[256];
    osc.process_block(dry, 256);

    // None (integer-only, zero-order hold)
    {
        sonicforge::DelayLine<sonicforge::DelayInterpolation::None> dl{24000};
        dl.set_delay(fractional_delay);
        float buffer[256];
        for (int i=0; i<256; ++i) buffer[i] = dry[i];
        dl.process_block(buffer, 256);
    }

    // Linear (2-tap interpolation)
    {
        sonicforge::DelayLine<sonicforge::DelayInterpolation::Linear> dl{24000};
        dl.set_delay(fractional_delay);
        float buffer[256];
        for (int i=0; i<256; ++i) buffer[i] = dry[i];
        dl.process_block(buffer, 256);
    }

    // Lagrange3rd (4-tap cubic interpolation)
    {
        sonicforge::DelayLine<sonicforge::DelayInterpolation::Lagrange3rd> dl{24000};
        dl.set_delay(fractional_delay);
        float buffer[256];
        for (int i=0; i<256; ++i) buffer[i] = dry[i];
        dl.process_block(buffer, 256);
    }

    return 0;
}
```
