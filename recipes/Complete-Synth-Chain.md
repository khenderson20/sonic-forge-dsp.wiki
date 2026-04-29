# Complete Synth Signal Chain

**Goal:** Build a classic subtractive synthesis chain: saw oscillator → lowpass filter → tanh distortion → delay.

```cpp
#include <sonicforge/oscillator.hpp>
#include <sonicforge/state_variable_filter.hpp>
#include <sonicforge/waveshaper.hpp>
#include <sonicforge/delayline.hpp>
#include <iostream>
#include <iomanip>

int main() {
    constexpr float sample_rate = 48000.0F;

    // 1. Oscillator
    sonicforge::Oscillator osc{sonicforge::Waveform::SAW, 440.0F, sample_rate};

    // 2. Filter
    sonicforge::StateVariableFilter filter{
        sonicforge::FilterMode::Lowpass, 2000.0F, 0.3F, sample_rate};

    // 3. Waveshaper
    sonicforge::WaveshaperProcessor ws{sonicforge::WaveshaperShape::Tanh, 2.0F};

    // 4. Delay
    sonicforge::DelayLine<sonicforge::DelayInterpolation::Linear> delay{24000};
    delay.set_delay(4800.0F);
    delay.set_feedback(0.3F);

    // Process one block
    float buffer[256];
    osc.process_block(buffer, 256);        // Generate saw wave
    filter.process_block(buffer, 256);     // Apply lowpass filter
    ws.process_block(buffer, 256);         // Add tanh distortion
    delay.process_block(buffer, 256);      // Add echo/delay

    return 0;
}
```
