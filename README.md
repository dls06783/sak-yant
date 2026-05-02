# 泰國刺符 Sak Yant — 15 款常見圖騰

Schema-driven static landing page introducing 15 traditional Thai sacred tattoos (Sak Yant / สักยันต์), with a CTA for monthly Thai temple ceremonies.

## Structure

```
sak-yant/
├── index.html         Pure renderer, fetches yants.json
├── yants.json         Single source of truth (schema-locked)
├── yants/
│   └── <slug>/image.jpg
└── update.py          Single-slug image swap tool
```

## Edit content

- **Text**: edit `yants.json` directly, save, refresh.
- **Image**: `python3 update.py <slug> <path/to/new.jpg>` — backups previous as `image.bak.<hash>.jpg`.

## Local preview

```
python3 -m http.server 8000
open http://localhost:8000/
```

## Deploy

GitHub Pages — set repo Settings → Pages → Source: `main` / `/` (root).
