# Waveshapers


### 5.9 Waveshaping: tanh Soft Clipper

#### 5.9.1 Definition
$$\boxed{f_\text{tanh}(x) = \tanh(x) = \frac{e^x - e^{-x}}{e^x + e^{-x}}}$$

#### 5.9.2 Mathematical Properties
**Domain/Range:** $f : \mathbb{R} \to (-1, +1)$
$$f'(x) = 1 - \tanh^2(x) = \text{sech}^2(x), \quad f'(0) = 1$$
$$f''(x) = -2\tanh(x)\,\text{sech}^2(x), \quad \text{odd function} \to f'' \text{ is even}$$
**Taylor expansion** around $x = 0$:
$$\tanh(x) = x - \frac{x^3}{3} + \frac{2x^5}{15} - \frac{17x^7}{315} + \cdots$$
The dominant nonlinear term is $-x^3/3$, generating a strong **third harmonic** (odd
**Asymptotic behaviour:** $\tanh(x) \to \pm 1$ as $x \to \pm\infty$ (soft saturation).

#### 5.9.3 Harmonic Content
For input $x = A\sin(\omega t)$ with drive $A > 1$:
The third harmonic amplitude relative to the fundamental is approximately $-A^2/12$ for
small $A$, growing as $A$ increases. The tanh clipper produces a warm, tube-amp-like

#### 5.9.4 Project Example
```cpp
// From waveshaper.hpp: soft_clip_tanh()
[[nodiscard]] inline float soft_clip_tanh(float x) noexcept {
    return std::tanh(x);
}

// Usage with drive:
buffer[i] = sonicforge::soft_clip_tanh(buffer[i] * drive);
// = tanh(drive · x)
```
At `drive = 2.0`, input $x = 0.5$:
$$\tanh(2.0 \times 0.5) = \tanh(1.0) = \frac{e - e^{-1}}{e + e^{-1}} = \frac{2.718 - 0.368}{2.718 + 0.368} \approx 0.762$$
The signal is compressed from $0.5$ to $0.762$ relative to unity — saturation is beginning.
At $x = 2.0$: $\tanh(4.0) \approx 0.9993$ — near full saturation.

### 5.10 Waveshaping: Polynomial Soft Clipper

#### 5.10.1 Definition
$$\boxed{f_\text{poly}(x) = \begin{cases} x & |x| < \tfrac{1}{3} \\ x\!\left(\frac{3}{2} - \frac{x^2}{2}\right) & \tfrac{1}{3} \leq |x| < \tfrac{2}{3} \\ \text{sgn}(x) & |x| \geq \tfrac{2}{3} \end{cases}}$$
Note that $x(3/2 - x^2/2) = \frac{3x - x^3}{2}$, a cubic polynomial.

#### 5.10.2 Derivation and Smoothness Analysis
linear to saturated over the interval $[1/3, 2/3]$.
- $f(1/3) = 1/3$ (continuity at lower boundary)
- $f(2/3) = 1$ (continuity at upper boundary)
- $f'(1/3) = 1$ (derivative continuity at lower boundary — matches linear segment slope)
- $f'(2/3) = 0$ (derivative continuity at upper boundary — matches saturated segment slope)
**Cubic ansatz:** $f(x) = ax^3 + bx^2 + cx + d$ on $[1/3, 2/3]$.
Since $f$ must be an **odd function** ($f(-x) = -f(x)$), even-power terms vanish: $b = d = 0$.
$$f(x) = ax^3 + cx$$
$$f(2/3) = a(8/27) + c(2/3) = 1 \implies 8a + 18c = 27 \quad (1)$$
$$f'(2/3) = 3a(4/9) + c = 0 \implies 4a/3 + c = 0 \implies c = -4a/3 \quad (2)$$
Substituting $(2)$ into $(1)$: $8a + 18(-4a/3) = 27 \implies 8a - 24a = 27 \implies -16a = 27$
formula `x * (1.5F - 0.5F * x * x)` operates directly on the original (not remapped) $x$:
$$f_\text{transition}(x) = x\!\left(\frac{3}{2} - \frac{x^2}{2}\right) = \frac{3x - x^3}{2}$$
Check at $x = 2/3$:
$$f(2/3) = \frac{3(2/3) - (8/27)}{2} = \frac{2 - 8/27}{2} = \frac{46/27}{2} = \frac{23}{27} \approx 0.852$$
$\approx 0.148$ in the transition region, which is by design (the polynomial approximates

#### 5.10.3 Comparison with tanh
| Property | tanh | Polynomial |
|----------|------|------------|
| Exact soft saturation | Yes | Approximate |
| Output range | $(-1, 1)$ | $[-1, 1]$ |
| CPU cost | High (`exp` calls) | Very low (3 mults) |
| Harmonic content | All odd harmonics | Primarily $3\omega$ |
| Continuity | $C^{\infty}$ | $C^1$ only |

### 5.11 Waveshaping: Hard Clipper

#### 5.11.1 Definition
$$\boxed{f_\text{hard}(x) = \text{clip}(x, -1, 1) = \max\!\bigl(-1,\, \min(x,\, 1)\bigr)}$$

#### 5.11.2 Mathematical Properties
$$f_\text{hard}(x) = \begin{cases} -1 & x < -1 \\ x & -1 \leq x \leq 1 \\ +1 & x > 1 \end{cases}$$
$$f'(x) = \begin{cases} 0 & |x| > 1 \\ 1 & |x| < 1 \end{cases}$$
$f'$ is discontinuous at $x = \pm 1$, making $f$ only $C^0$. This produces **all harmonics**

#### 5.11.3 Harmonic Content
For input $A\sin(\omega t)$ with $A > 1$:
$$f_\text{hard}\bigl(A\sin(\omega t)\bigr) = \frac{4}{\pi}\!\left[\sin(\omega t) - \frac{\sin(3\omega t)}{3}(\ldots) + \text{higher terms}\right]$$
The exact Fourier coefficients depend on $A$. Hard clipping produces the richest harmonic

### 5.12 Waveshaping: Buchla 259 Wavefolder

#### 5.12.1 Definition
The wavefolder maps input $x$ by reflecting it at each $\pm\tau$ boundary, producing
$$\boxed{f_\text{fold}(x; \tau) = F\!\left(\frac{x}{\tau}\right) \cdot \tau}$$
where $F$ is the unit-threshold folder:
$$F(u) = \begin{cases}
\end{cases}$$
The code implements a **double fold** correcting for inputs with $|u| > 3$:
```cpp
x /= threshold;
if (x > 1.0F)  { x = 2.0F - x; if (x < -1.0F) x = -2.0F - x; }
else if (x < -1.0F) { x = -2.0F - x; if (x > 1.0F) x = 2.0F - x; }
return x * threshold;
```

#### 5.12.2 Geometric Interpretation
Wavefolding is equivalent to "folding" the $y$-axis of the transfer curve at each ±1 boundary,
producing a **triangular transfer function** — the signal is reflected back into $[-1,+1]$

#### 5.12.3 Harmonic Content
For a sinusoidal input $A\sin(\theta)$ with $A > \tau$:
content depends on $A/\tau$ (the **fold index**). As $A/\tau$ increases:
- Fold index 1: fundamental with soft fold → smooth sound
- Fold index 2: strong second and higher harmonics → bright, complex
- Fold index 3+: chaotic, dense harmonic spectrum → harsh, metallic

### 5.13 Full-Wave Rectifier

#### 5.13.1 Definition
$$\boxed{f_\text{rect}(x) = |x|}$$

#### 5.13.2 Harmonic Content
For input $x = A\sin(\omega t)$:
$$|A\sin(\omega t)| = \frac{2A}{\pi}\left[1 + \sum_{k=1}^{\infty} \frac{(-1)^{k+1}}{4k^2-1}\cos(2k\omega t)\right]$$
- A DC offset of $2A/\pi$
- Strong **even harmonics** at $2\omega, 4\omega, 6\omega, \ldots$ (no odd harmonics)
- All outputs non-negative ($|x| \geq 0$)
