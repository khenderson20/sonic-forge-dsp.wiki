# Maintenance Tips

## Editing the Wiki

```bash
git clone https://github.com/khenderson20/sonic-forge-dsp.wiki.git
cd sonic-forge-dsp.wiki
```

## Adding New Pages
1. Create a new `.md` file in the appropriate directory.
2. Update the `_Sidebar.md` navigation file.
3. Commit and push to `main`.

## Keeping Content in Sync
- **Code Changes:** Update `/api/` references and relevant `/recipes/`.
- **CMake Changes:** Update `/getting-started/Configuration.md`.
- **New Modules:** Add to `/getting-started/Features.md` and `/api/`.

## Linking Between Pages
Use relative links without the `.md` extension.
```markdown
[Installation](../getting-started/Installation)
[Oscillator API](../api/Oscillator)
```
