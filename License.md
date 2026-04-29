# License & Attribution

---

## License

SonicForge DSP is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2025 khenderson20

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Full license text:** [LICENSE](https://github.com/khenderson20/sonic-forge-dsp/blob/main/LICENSE)

---

## What This Means

### You Can

- **Use** SonicForge DSP in personal and commercial projects
- **Modify** the source code to suit your needs
- **Distribute** the library with your projects
- **Sublicense** it under different terms (if you modify it)
- **Private use** without any obligation to share your modifications

### You Must

- **Include** the copyright notice and license text in copies of the software
- **Accept** the software "as is" — no warranty is provided

### You Cannot

- **Hold** the authors liable for damages arising from use of the software

---

## Third-Party Dependencies

### GoogleTest

- **Used for:** Unit testing only
- **License:** BSD 3-Clause
- **Note:** Fetched automatically by CPM.cmake during build. Not linked into the installed library and does not affect the licensing of `libsonicforge`.
- **Repository:** [https://github.com/google/googletest](https://github.com/google/googletest)

### CPM.cmake

- **Used for:** Dependency management during build
- **License:** MIT
- **Repository:** [https://github.com/cpm-cmake/CPM.cmake](https://github.com/cpm-cmake/CPM.cmake)

---

## Citation

If you use SonicForge DSP in academic or research work, please cite it as:

```bibtex
@software{sonicforge_dsp,
  title = {SonicForge DSP: A High-Performance Real-Time C++ Digital Signal Processing Library},
  author = {khenderson20},
  year = {2025},
  url = {https://github.com/khenderson20/sonic-forge-dsp},
  license = {MIT}
}
```

**APA format:**

khenderson20. (2025). *SonicForge DSP: A high-performance real-time C++ digital signal processing library* [Computer software]. GitHub. https://github.com/khenderson20/sonic-forge-dsp

---

## Acknowledgments

SonicForge DSP builds upon established DSP algorithms and formulations:

- **PolyBLEP:** Polynomial Bandlimited Step algorithm for anti-aliased waveform generation
- **Cytomic SVF:** State Variable Filter formulation by Andy Simper
- **Zavalishin ZDF:** Zero-Delay Feedback filter topology by Vadim Zavalishin
- **Lagrange Interpolation:** Classical polynomial interpolation for fractional delay

---

## Trademark

"SonicForge DSP" is a project name and not a registered trademark. Use of the name in derivative works is permitted under the MIT License.
