# Key Features

## Core Capabilities
- **Zero-Allocation Audio Path:** Deterministic execution with no dynamic memory allocation during audio processing.
- **Lock-Free Parameter Access:** Thread-safe modulation using `std::atomic` (perfect for concurrent audio/UI threads).
- **Zero Runtime Dependencies:** Pure C++17.
- **WebAssembly Ready:** Compiles to `.wasm` for AudioWorklet use.

## Algorithms & Techniques
- **PolyBLEP Anti-Aliasing:** Bandlimited sawtooth and square waves for suppression of high-frequency aliasing.
- **High-Accuracy Sine LUT:** 4096-entry table with linear interpolation for ultra-fast, low-error sine generation.
- **Zero-Delay Feedback (ZDF) SVF:** Cytomic/Zavalishin topology for numerically stable filtering up to Nyquist without blowing up.
- **Fractional-Sample Delay:** Support for None, Linear, and 3rd-Order Lagrange interpolation via compile-time templates.
- **Parameter Smoothing:** Sub-sample linear and multiplicative ramping to avoid audible clicks/zipper noise.
- **Stateless Waveshaping:** Assorted transfer functions (tanh, cubic, hard clip, fold) for various distortion types.
