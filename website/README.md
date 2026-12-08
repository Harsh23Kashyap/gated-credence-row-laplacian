# website

Static page for this study: pick a realization and a point (E or F) and see the six p_s rows under both Laplacians, the paired difference, the hub weight share and the settled and K checks, with a JSON export.

- `npm ci`, then `npm run build` (runs build/project_data.py, which asserts the validation passed and checks input hashes, then vite build into dist/).
- `npm run check`: build/check_projection.py compares dist/data.json back to the results.
- `npm run preview` serves dist/ on 127.0.0.1.
- SITE_BASE sets the base path (default ./).
- tools/check_export.py checks an exported JSON file against dist/data.json.
