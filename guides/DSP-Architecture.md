# DSP Architecture

SonicForge DSP uses a modular, graph-free architecture. Modules are standalone C++ classes; you manually chain them together.

## Signal Flow Structure
```text
[Oscillator] -> [StateVariableFilter] -> [Waveshaper] -> [DelayLine] -> Output
```

## Core Algorithms
- **Oscillator:** Phase accumulation with PolyBLEP anti-aliasing for Saw/Square and a 4096-entry lookup table for Sine.
- **Filter (SVF):** Cytomic Zero-Delay Feedback topology using the bilinear transform and trapezoidal integration.
- **DelayLine:** Circular buffer with None, Linear, or 3rd-Order Lagrange fractional interpolation.
- **Waveshaper:** Static nonlinear transfer functions (tanh, cubic poly, Buchla wavefold).
- **SmoothedValue:** Linear (constant delta) or Multiplicative (constant ratio) sub-sample interpolation to eliminate zipper noise.

## Memory Model
- **Construction:** One-time heap allocation.
- **Processing (`process_block`):** Zero allocation, real-time safe.
- **Destruction:** Memory freed.

## Design Philosophy
- **No Node Graph:** You control the audio buffers directly.
- **No Built-in Envelopes:** Bring your own ADSR logic.
- **No Polyphony Management:** Voice pooling is left to the application layer.
