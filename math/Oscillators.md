# Oscillators


### 5.1 Phase Accumulation

#### 5.1.1 Definition
The **phase accumulator** maintains a normalised phase value $\phi[n] \in [0, 1)$
$$\boxed{\phi[n+1] = \{\phi[n] + \Delta\phi\}}$$
$$\boxed{\Delta\phi = \frac{f_0}{f_s}}$$
where $\{x\} = x - \lfloor x \rfloor$ denotes the fractional part (mod-1 wrap).

#### 5.1.2 Derivation
**Assumption:** We wish to synthesize a periodic signal $x(t)$ with period $T = 1/f_0$.
**Step 1.** Parameterise by normalised phase $\varphi(t) = (t/T) \bmod 1 = (f_0 t) \bmod 1$.
**Step 2.** Sample at times $t_n = n/f_s$:
$$\varphi(t_n) = \left(\frac{f_0 \cdot n}{f_s}\right) \bmod 1 = (n \cdot \Delta\phi) \bmod 1$$
**Step 3.** Express as a recurrence. Since $\varphi(t_{n+1}) - \varphi(t_n) = \Delta\phi$ (mod 1):
$$\phi[n+1] = (\phi[n] + \Delta\phi) \bmod 1 = \{\phi[n] + \Delta\phi\}$$
**Step 4.** Implementation detail: since $\Delta\phi \leq 0.5$ (frequency $\leq$ Nyquist),

#### 5.1.3 Operational Role
take $\phi$ as input and produce a sample value. By changing $\Delta\phi = f_0/f_s$
(equivalent to changing $f_0$), any frequency within $[0, f_N]$ can be synthesized.

#### 5.1.4 IEEE 754 Phase Drift Analysis
Over $K$ samples at frequency $f_0$, the accumulated phase is:
$$\phi[K] = \{K \cdot \Delta\phi\}$$
Using floating-point addition, each step incurs a rounding error of at most $\epsilon_m/2$,
where $\epsilon_m \approx 1.192 \times 10^{-7}$. After $K$ steps, the total accumulated
error is bounded by $K \cdot \epsilon_m / 2$.
At $f_0 = 440$ Hz, $f_s = 48000$ Hz, after one hour of playback ($K = 3600 \times 48000 \approx
1.73 \times 10^8$ samples):
$$\text{error} \leq 1.73 \times 10^8 \times \frac{1.192 \times 10^{-7}}{2} \approx 0.010$$
This $\sim 1\%$ phase error after one hour is imperceptible, confirming that normalised-phase
accumulation with $\phi \in [0,1)$ is numerically stable for indefinite playback.

#### 5.1.5 Project Example
```cpp
// From oscillator.cpp: advance_phase()
void Oscillator::advance_phase() noexcept {
    const float freq = frequency_.load(std::memory_order_relaxed);
    const float sr   = sample_rate_.load(std::memory_order_relaxed);
    phase_ += freq / sr;        // φ[n+1] = φ[n] + Δφ
    if (phase_ >= 1.0F) {
        phase_ -= 1.0F;         // wrap: {φ[n+1]}
    }
}
```
At $f_0 = 440$ Hz, $f_s = 48000$ Hz: $\Delta\phi = 440/48000 \approx 9.167 \times 10^{-3}$.
After 109 samples: $\phi \approx 1.0$, one full cycle complete.

### 5.2 Sine Look-Up Table with Linear Interpolation

#### 5.2.1 Definition
The sine is precomputed into a table $T$ of $N = 4096$ entries:
$$\boxed{T_i = \sin\!\left(\frac{2\pi i}{N}\right)}, \quad i = 0, 1, \ldots, N-1$$
Given phase $\phi \in [0, 1)$, the LUT-interpolated sine is:
$$\boxed{s = T_i + \alpha(T_{i+1} - T_i)}$$
where $i = \lfloor \phi \cdot N \rfloor$, $\alpha = \{\phi \cdot N\}$, and indices wrap modulo $N$.

#### 5.2.2 Derivation
then stored as `float`. Each entry $T_i$ is the sine evaluated at the exact phase
$2\pi i / N$, quantised to the nearest `float` representable value.
**Step 2. Phase-to-index.** For a query phase $\phi \in [0,1)$:
$$\text{pos} = \phi \cdot N, \quad i = \lfloor \text{pos} \rfloor, \quad \alpha = \text{pos} - i$$
This linearly maps $[0,1)$ onto $[0, N)$.
$$s(\phi) \approx T_i + \alpha(T_{i+1} - T_i) = (1-\alpha)T_i + \alpha T_{i+1}$$
This is the unique polynomial of degree 1 passing through $(i, T_i)$ and $(i+1, T_{i+1})$.
$$|\sin(2\pi\phi) - s(\phi)| \leq \frac{h^2}{8} \max_\phi\!\left|\frac{d^2\sin(2\pi\phi)}{d\phi^2}\right|$$
where $h = 1/N$ is the table spacing in normalised-phase units.
$$\frac{d^2\sin(2\pi\phi)}{d\phi^2} = -(2\pi)^2\sin(2\pi\phi) \implies \max = (2\pi)^2$$
$$\text{error} \leq \frac{(1/N)^2}{8} \cdot (2\pi)^2 = \frac{\pi^2}{2N^2}$$
For $N = 4096$:
$$\text{error} \leq \frac{\pi^2}{2 \times 4096^2} = \frac{9.870}{33\,554\,432} \approx 2.94 \times 10^{-7}$$
Converting to dBFS: $20\log_{10}(2.94 \times 10^{-7}) \approx -130\ \text{dB}$. The code

#### 5.2.3 Operational Role

#### 5.2.4 Project Example
```cpp
// From oscillator.cpp: sine_at() free function
[[nodiscard]] inline float sine_at(float phase) noexcept {
    constexpr auto lut_scale = static_cast<float>(SINE_LUT_SIZE);  // 4096.0f
    const float pos  = phase * lut_scale;                           // pos ∈ [0, 4096)
    const auto  idx0 = static_cast<std::size_t>(pos);               // i = ⌊pos⌋
    const float frac = pos - static_cast<float>(idx0);              // α = {pos}
    const std::size_t idx1 = (idx0 + 1U) & (SINE_LUT_SIZE - 1U);  // wrap at N
    return SINE_LUT[idx0] + (frac * (SINE_LUT[idx1] - SINE_LUT[idx0]));
    //     T_i           + α · (T_{i+1} - T_i)
}
```
For $\phi = 0.25$ (quarter-cycle, expected output $= +1.0$):
$$\text{pos} = 0.25 \times 4096 = 1024, \quad i = 1024, \quad \alpha = 0$$
$$s = T_{1024} + 0 \cdot (\ldots) = \sin(\pi/2) = 1.0 \checkmark$$

### 5.3 PolyBLEP Anti-Aliasing

#### 5.3.1 The Aliasing Problem
$$x_\text{naive}[\phi] = 2\phi - 1, \qquad \phi \in [0, 1)$$
This contains a step discontinuity of magnitude $2$ each period (at $\phi = 0^+$),
$$x_\text{saw}(t) = \frac{2}{\pi}\sum_{k=1}^{\infty} \frac{(-1)^{k+1}}{k}\sin(2\pi k f_0 t)$$
Harmonics above $f_N$ fold back as aliases. At $f_0 = 4000$ Hz, $f_s = 48000$ Hz
($f_N = 24000$ Hz), harmonics $k \geq 6$ alias into the audible spectrum, producing

#### 5.3.2 The BLEP Correction
transition that contains no energy above $f_N$. The ideal BLEP is derived from the

#### 5.3.3 PolyBLEP Correction Definition
Let $\phi \in [0,1)$ be the current phase, $\Delta\phi = f_0/f_s$ the increment.
$$\boxed{\text{polyBLEP}(\phi, \Delta\phi) =
\end{cases}}$$
where $t = \phi / \Delta\phi$ in the first case and $t = (\phi - 1) / \Delta\phi$ in the second.
| Region | Normalised position $t$ | Correction |
|--------|------------------------|------------|
| Just **after** wrap: $0 \le \phi < \Delta\phi$ | $t = \phi / \Delta\phi \in [0,1)$ | $2t - t^2 - 1$ |
| Just **before** wrap: $1 - \Delta\phi < \phi < 1$ | $t = (\phi-1)/\Delta\phi \in (-1, 0)$ | $t^2 + 2t + 1$ |
| Everywhere else | — | $0$ |

#### 5.3.4 Derivation from the Residual Integral
**Step 1.** The ideal bandlimited step BL$(t)$ at time $t_0$ is:
$$\text{BL}(t) = \frac{1}{2} + \frac{1}{T}\int_{-T/2}^{t-t_0} \text{sinc}(f_s \tau)\, d\tau$$
$t = t_0$ gives, to quadratic order, the PolyBLEP correction:
$$\text{residual}(t) \approx \frac{1}{2}\left[(t - t_0)^2 / T_s^2 - 2|t-t_0|/T_s\right]$$
**Step 3.** Nondimensionalise: let $t = \phi / f_0$ so one period $T = 1/f_0$, and
let $\tau = (t - t_0) f_s$ be the offset in samples. For $0 \le \tau < 1$ (one sample
after the discontinuity), the normalised residual $= \tau^2/2 - \tau$ ... which after
$$\text{corr} = 2\left(\frac{\tau}{1}\right) - \left(\frac{\tau}{1}\right)^2 - 1$$
which matches the correction at $t = \tau = \phi/\Delta\phi \in [0,1)$.

#### 5.3.5 Sawtooth with PolyBLEP
$$\boxed{x_\text{saw}[\phi] = (2\phi - 1) - \text{polyBLEP}(\phi, \Delta\phi)}$$

#### 5.3.6 Square Wave with PolyBLEP
A naive square wave has two discontinuities per period: at $\phi = 0$ (rising edge,
$-1 \to +1$, magnitude $+2$) and at $\phi = 0.5$ (falling edge, $+1 \to -1$, magnitude $-2$).
$$\boxed{x_\text{sq}[\phi] = \text{sgn}(0.5 - \phi) + \text{polyBLEP}(\phi, \Delta\phi) - \text{polyBLEP}(\{\phi + 0.5\}, \Delta\phi)}$$
where `sgn(0.5 - φ)` =  $+1$ for $\phi < 0.5$, $-1$ otherwise, and the second polyBLEP
applies to the half-period shifted phase $\{\phi + 0.5\}$.

#### 5.3.7 Aliasing Suppression
naive waveform. The residual alias energy falls off as $1/k^3$ (third power) compared to
$1/k$ for the uncorrected waveform, making the correction most beneficial at high

#### 5.3.8 Project Example
```cpp
// From oscillator.cpp: poly_blep() and saw_at()
[[nodiscard]] inline float poly_blep(float t, float dt) noexcept {
    if (t < dt) {                         // just after wrap: φ ∈ [0, Δφ)
        t /= dt;                          // t ← φ / Δφ ∈ [0,1)
        return (t + t) - (t * t) - 1.0F; // 2t - t² - 1
    }
    if (t > 1.0F - dt) {                  // just before wrap: φ ∈ (1-Δφ, 1)
        t = (t - 1.0F) / dt;              // t ← (φ-1) / Δφ ∈ (-1, 0)
        return (t * t) + (t + t) + 1.0F; // t² + 2t + 1
    }
    return 0.0F;
}

[[nodiscard]] inline float saw_at(float phase, float dt) noexcept {
    return ((2.0F * phase) - 1.0F) - poly_blep(phase, dt);
}
```
At $f_0 = 8000$ Hz ($\Delta\phi = 8000/48000 \approx 0.1667$), for $\phi = 0.05$
(in the post-wrap region, $t = 0.05/0.1667 \approx 0.3$):
$$\text{polyBLEP} = 2(0.3) - (0.3)^2 - 1 = 0.6 - 0.09 - 1 = -0.49$$
$$x_\text{saw} = (2 \times 0.05 - 1) - (-0.49) = -0.9 + 0.49 = -0.41$$
Without correction: $x_\text{naive} = -0.9$. The correction lifts the sample by $0.49$,

### 5.4 Triangle Wave Generation

#### 5.4.1 Definition
$$\boxed{x_\text{tri}[\phi] = \begin{cases} 4\phi - 1 & \phi < 0.5 \\ 3 - 4\phi & \phi \geq 0.5 \end{cases}}$$

#### 5.4.2 Derivation
A triangle wave alternates linearly between $-1$ and $+1$ with no discontinuity.
**First half-period** $\phi \in [0, 0.5)$: rises linearly from $-1$ to $+1$:
$$x = -1 + \frac{2}{0.5} \cdot \phi = -1 + 4\phi = 4\phi - 1$$
Check: $x(0) = -1$, $x(0.5) = 1$. ✓
**Second half-period** $\phi \in [0.5, 1)$: falls from $+1$ to $-1$:
$$x = 1 - \frac{2}{0.5}(\phi - 0.5) = 1 - 4\phi + 2 = 3 - 4\phi$$
Check: $x(0.5) = 1$, $x(1^-) = -1$. ✓

#### 5.4.3 Why No Anti-Aliasing Needed
applies a $1/k^2$ roll-off to all harmonics. The Fourier series is:
$$x_\text{tri}(t) = \frac{8}{\pi^2}\sum_{k=0}^{\infty} \frac{(-1)^k}{(2k+1)^2} \sin\!\bigl(2\pi(2k+1)f_0 t\bigr)$$
The $1/(2k+1)^2$ envelope means that by the time harmonics approach $f_N$, their amplitude
is negligibly small. For $f_0 = 8000$ Hz at $f_s = 48000$ Hz ($f_N = 24000$ Hz), the
harmonic $k=1$ ($3f_0 = 24000$ Hz) has amplitude $1/9 \approx -19$ dB — already very small.

#### 5.4.4 Project Example
```cpp
// From oscillator.cpp: triangle_at()
[[nodiscard]] inline float triangle_at(float phase) noexcept {
    if (phase < 0.5F)
        return (4.0F * phase) - 1.0F;   // 4φ - 1
    return 3.0F - (4.0F * phase);       // 3 - 4φ
}
```
At $\phi = 0.25$: $x = 4(0.25) - 1 = 0.0$. Correct — quarter period is the zero crossing.
At $\phi = 0.75$: $x = 3 - 4(0.75) = 0.0$. Correct — three-quarter period is the zero crossing.
