# website

Static site built with Vite and TypeScript from index.html and src/. `npm run data` (build/project_data.py) writes public/data.json from claims.json and the dataset records; `npm run build` runs it and writes dist/; `npm run check` (build/check_projection.py) compares every case, chart value, claim and the data hash in dist/data.json back to the sources. tools/check_export.py checks a JSON export from the page against the site data and the dataset records. SITE_BASE sets the base path at build time. UI-SPEC.md holds the design decisions and UNSLOP_REVIEW.md the design review.
