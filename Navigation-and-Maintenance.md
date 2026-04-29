# Navigation & Maintenance Tips

This page provides guidance on how to effectively browse this wiki and maintain the documentation.

---

## How to Use This Wiki

### For New Users

1. **Start here:** [Home](./Home) — Get an overview of the project
2. **Then:** [Getting Started](./Getting-Started) — Install and build the library
3. **Next:** [Usage Examples & Recipes](./Usage-Examples-and-Recipes) — Learn by example
4. **Reference:** [API Reference](./API-Reference) — Look up modules and functions

### For Plugin Developers

1. **Architecture:** [DSP Concepts & Architecture](./DSP-Concepts-and-Architecture) — Understand the design
2. **Integration:** [Configuration & Customization](./Configuration-and-Customization) — Link to your project
3. **API:** [API Reference](./API-Reference) — Module documentation
4. **Examples:** [Usage Examples & Recipes](./Usage-Examples-and-Recipes) — Practical patterns

### For Web Developers

1. **WASM Setup:** [Getting Started > WebAssembly Build](./Getting-Started#webassembly-build) — Build for the browser
2. **AudioWorklet:** [Configuration > AudioWorklet Integration](./Configuration-and-Customization#audioworklet-integration) — Browser integration
3. **Examples:** [Usage Examples](./Usage-Examples-and-Recipes) — DSP patterns to port

### For Contributors

1. **Guidelines:** [Contributing](./Contributing) — Process and style guide
2. **Quality:** [Configuration > Code Quality Tools](./Configuration-and-Customization#code-quality-tools) — clang-format and clang-tidy
3. **Issues:** [Troubleshooting & FAQ](./Troubleshooting-and-FAQ) — Common problems and solutions
4. **License:** [License & Attribution](./License-and-Attribution) — MIT License details

---

## Wiki Page Structure

| Page | Purpose |
|------|---------|
| [Home](./Home) | Project overview, quick links, navigation guide |
| [Getting Started](./Getting-Started) | Prerequisites, installation, basic usage, platform instructions |
| [Key Features](./Key-Features) | Standout capabilities, unique algorithms, design philosophy |
| [DSP Concepts & Architecture](./DSP-Concepts-and-Architecture) | DSP principles, signal flow diagrams, thread safety model |
| [Usage Examples & Recipes](./Usage-Examples-and-Recipes) | Practical, annotated code examples |
| [Configuration & Customization](./Configuration-and-Customization) | Build options, linking, custom modules, environment setup |
| [API Reference](./API-Reference) | Structured module, class, and function documentation |
| [Troubleshooting & FAQ](./Troubleshooting-and-FAQ) | Common errors, solutions, frequently asked questions |
| [Contributing](./Contributing) | Bug reports, PR process, coding style, testing |
| [License & Attribution](./License-and-Attribution) | MIT License, citation, third-party dependencies |
| [Navigation & Maintenance](./Navigation-and-Maintenance) | This page — navigation tips and maintenance guide |

---

## For Maintainers: How to Update This Wiki

### Editing Pages

This wiki is backed by a Git repository. To edit:

```bash
# Clone the wiki repository
git clone https://github.com/khenderson20/sonic-forge-dsp.wiki.git
cd sonic-forge-dsp.wiki

# Edit pages (all .md files)
# ... make changes ...

# Commit and push
git add .
git commit -m "Update [page name]: [brief description]"
git push origin main
```

### Page Naming Convention

- Use **Title Case** with hyphens for spaces: `Getting-Started.md`, `API-Reference.md`
- Keep names concise and descriptive
- Match page names to their `[[Page Name]]` wiki links

### Adding New Pages

1. Create a new `.md` file in the wiki repository:

```bash
touch New-Page-Name.md
```

2. Add content in GitHub-flavored Markdown
3. Update the [Home](./Home) page to include a link
4. Update this page's [Wiki Page Structure](#wiki-page-structure) table
5. Commit and push

### Updating Diagrams

Diagrams are described inline with `[Diagram: ...]` placeholders. To add visual diagrams:

1. Create the image using your preferred tool (draw.io, Mermaid, etc.)
2. Upload to the repository or an image hosting service
3. Replace the placeholder with:

```markdown
![Diagram description](./path/to/diagram.png)
```

### Keeping Content in Sync

- **When source code changes:** Update [API Reference](./API-Reference) and relevant [Examples](./Usage-Examples-and-Recipes)
- **When CMakeLists.txt changes:** Update [Configuration & Customization](./Configuration-and-Customization)
- **When adding new modules:** Add to [Key Features](./Key-Features), [API Reference](./API-Reference), and [Examples](./Usage-Examples-and-Recipes)
- **When CI/tooling changes:** Update [Contributing](./Contributing) and [Troubleshooting](./Troubleshooting-and-FAQ)

---

## Auto-Generation Opportunities

### API Reference from Doxygen

The project includes a `Doxyfile` for generating API documentation. To regenerate:

```bash
cd /path/to/sonic-forge-dsp
doxygen Doxyfile
# Output in docs/html/index.html
```

Consider using tools like:
- **doxygen2markdown** to convert Doxygen output to wiki-compatible markdown
- **GitHub Actions** to auto-generate and commit API docs on release

### Test Coverage Reports

```bash
# Build with coverage
cmake -B build -DCMAKE_BUILD_TYPE=Debug -DSONICFORGE_BUILD_TESTS=ON \
    -DCMAKE_CXX_FLAGS="--coverage"
cmake --build build --parallel
ctest --test-dir build

# Generate report
lcov --capture --directory build --output-file coverage.info
genhtml coverage.info --output-directory coverage_html
```

---

## Linking Between Pages

Use relative links without the `.md` extension:

```markdown
[Getting Started](./Getting-Started)
[API Reference > Oscillator](./API-Reference#oscillator)
```

For internal anchors (within the same page):

```markdown
[WebAssembly Build](#webassembly-build)
```

---

## Placeholder Conventions

Placeholders are marked with brackets and clearly indicate what information is needed:

```markdown
[Placeholder: Add screenshot of build output here]
[Placeholder: Link to binary/release]
[Placeholder: Insert benchmark results]
```

Review all placeholders before publishing updates.

---

## Version History

| Date | Change |
|------|--------|
| 2025-04-28 | Initial wiki creation with comprehensive documentation |
| [Placeholder] | [Placeholder: Track future updates here] |
