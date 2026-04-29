# SonicForge DSP Wiki

Welcome to the official wiki for [SonicForge DSP](https://github.com/khenderson20/sonic-forge-dsp) — a lightweight, high-performance C++ oscillator and effects library for real-time audio synthesis, with WebAssembly support for browser-based DSP.

---

## Project Overview

**SonicForge DSP** is a zero-allocation, thread-safe audio processing library written in modern C++17. It provides a collection of modular DSP components suitable for synthesizers, effects plugins, and modular audio systems.

### Primary Goal

To deliver a lightweight, real-time safe DSP library with no heap allocation in the audio path, lock-free parameter access, and zero runtime dependencies — making it ideal for low-latency audio applications ranging from desktop synthesizers to browser-based AudioWorklets.

### Core Problem Solved

Real-time audio processing requires strict guarantees:
- **Zero dynamic memory allocation** during audio callbacks to prevent dropouts
- **Thread-safe parameter modulation** for UI/control thread interaction
- **Deterministic, bounded execution time** for stable audio processing
- **Anti-aliased waveform generation** to prevent harmonic distortion

SonicForge DSP addresses all of these concerns while providing a clean, modern C++ API.

### Target Audience

- **Audio plugin developers** building VST/AU/AAX effects and instruments
- **Synthesizer programmers** implementing real-time oscillators and filters
- **Web audio developers** using WebAssembly and AudioWorklet APIs
- **Researchers and students** studying DSP algorithms and real-time audio systems
- **Modular synthesis enthusiasts** building custom audio processing chains

### What This Library Provides

| Module | Purpose |
|--------|---------|
| `Oscillator` | Band-limited sine (4096-entry LUT), saw/square (PolyBLEP anti-aliased), triangle |
| `StateVariableFilter` | Resonant LP/HP/BP/notch (Cytomic/Zavalishin ZDF topology) |
| `DelayLine` | Fractional-sample delay with none, linear, and 3rd-order Lagrange interpolation |
| `Waveshaper` | tanh, polynomial soft clip, hard clip, Buchla-style wavefolder |
| `SmoothedValue` | Linear and multiplicative (exponential) sub-sample parameter ramping |

### What This Library Does NOT Provide

- **No envelopes** — no ADSR or envelope generator
- **No DSP chaining** — no `connect()` or node graph; each module is standalone
- **No polyphony management** — no voice pool or voice stealing
- **No wavetable oscillator** — waveforms are generated algorithmically; no wavetable loading

---

## Quick Links

- [Getting Started](./Getting-Started) — Installation and first steps
- [Key Features](./Key-Features) — Standout capabilities and design decisions
- [DSP Concepts & Architecture](./DSP-Concepts-and-Architecture) — Underlying DSP principles
- [Usage Examples & Recipes](./Usage-Examples-and-Recipes) — Practical, annotated examples
- [Configuration & Customization](./Configuration-and-Customization) — Build options and linking
- [API Reference](./API-Reference) — Module documentation
- [Troubleshooting & FAQ](./Troubleshooting-and-FAQ) — Common issues and solutions
- [Contributing](./Contributing) — How to contribute
- [License & Attribution](./License-and-Attribution) — MIT License details

---

## Badges

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/khenderson20/sonic-forge-dsp/actions/workflows/ci.yml/badge.svg)](https://github.com/khenderson20/sonic-forge-dsp/actions/workflows/ci.yml)

---

## Navigation Tips

1. **New users:** Start with [Getting Started](./Getting-Started) → [Usage Examples](./Usage-Examples-and-Recipes)
2. **Plugin developers:** Explore [API Reference](./API-Reference) → [Configuration](./Configuration-and-Customization)
3. **Web developers:** Read [Getting Started > WebAssembly Build](./Getting-Started#webassembly-build) → [Examples](./Usage-Examples-and-Recipes)
4. **Contributors:** Review [Contributing](./Contributing) → [Troubleshooting](./Troubleshooting-and-FAQ)

---

*For maintainers: Edit the corresponding `.md` file in the `sonic-forge-dsp.wiki` git repository. Changes are published immediately.*
