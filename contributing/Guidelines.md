# Contributing Guidelines

## Reporting Issues
Please include:
- Compiler version (`g++ --version` or `clang++ --version`)
- CMake version
- OS and version
- Build type (Debug, Release)
- Full error output

## Pull Request Process
1. Fork and clone the repository.
2. Create a feature branch: `git checkout -b feature/name`
3. Install hooks: `bash scripts/install-hooks.sh`
4. Write code following the C++17 style guide.
5. Add unit tests (GoogleTest).
6. Ensure `clang-format-18` and `clang-tidy-18` pass.
7. Submit a PR.

## Coding Style
- **Language:** Modern C++17
- **Audio path:** Zero heap allocation
- **Thread safety:** Use `std::atomic` for concurrent parameters
- **clang-format:** 100 column limit, 4 spaces indent
- **Naming:** 
  - Classes: `PascalCase`
  - Methods/Parameters: `snake_case`
  - Member variables: `snake_case_`

## Testing Requirements
All new modules require:
1. Construction tests
2. Processing tests
3. Parameter range/edge case tests
4. State reset tests

Run tests:
```bash
cmake -B build -DSONICFORGE_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build
```
