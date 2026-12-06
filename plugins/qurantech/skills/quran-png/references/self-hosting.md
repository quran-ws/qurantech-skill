# Self-hosting quran-png, the composer, and the Canva app

Checked 2026-12-06 against `origin/main` @ `b81638d`. Repo: https://github.com/quran-ws/quran-png.

## Run the service

```sh
git clone https://github.com/quran-ws/quran-png && cd quran-png
npm ci && npm run data    # fetch-data (gh release download or an anonymous URL) + build-store
npm start                 # http://localhost:8787
npm test                  # node --test test/
```

Environment variables: `PORT` (default 8787), `CACHE_BYTES` (default 192 MiB), `RATE_PER_MIN` (default 120). For the data step: `BUNDLE_REPO` and `BUNDLE_TAG`.

The tests in `compose.test.mjs` cover layouts, the basmalah rules, justification and validation.

## Data

- `scripts/fetch-data.mjs` downloads `quran-svg-hafs-kfgqpc.tar.gz` from `BUNDLE_REPO=quran-ws/quran-png`, `BUNDLE_TAG=artwork-v1.0.0` (SHA-256 `2bff7bcc…914d17`). This asset is a mirror of the `quran-svg-elements` v1.0.0 bundle.
- The release `artwork-v1.0.1` mirrors elements v1.0.1 (`4e4f983a…254ec`), but `main` does not pin it. The asset name (`ASSET`) and `SHA256` are hard-coded constants in `fetch-data.mjs`, and the script stops with `checksum mismatch` when the hash differs. So setting `BUNDLE_TAG` alone is not enough: you must also edit those constants. This is untested.
- `scripts/build-store.mjs` converts the 604 SVGs into `.data/store/NNN.json.gz` (raw snippets and page-space boxes) and the committed `data/index.json` (surah metadata, the pages and lines of each ayah; 604 pages, 77,432 words, 6,236 ayahs).

## Docker and deploy

- `Dockerfile` (node:20-slim) runs fetch-data, build-store and build-pages, then `CMD node apps/api/server.mjs`. The healthcheck is `/healthz`.
- `.github/workflows/deploy.yml` builds `ghcr.io/quran-ws/quran-png:sha-…` and opens a PR in the `quran.ws-server` infra repo (Hetzner, Docker, Traefik, Cloudflare Tunnel). See `deploy/README.md` and `deploy/site.yaml`.
- `scripts/build-pages.mjs` builds the static picker pages during the Docker build.

## Composer library (`packages/composer`, MIT, only in the repo)

These are the exports. The repo does not document them as a supported interface. They need the built store (`npm run data`).

| Module | Exports |
|---|---|
| `compose.mjs` | `compose(options)` returns `{svg, width, height, meta}`. Also `resolveRange({surah, from, to})`, `ComposeError(message, status)`, `RENDER_VERSION`, `LAYOUTS`, `ALIGNMENTS`. |
| `render.mjs` | `toPNG(svg, {width})`, `toPDF(svg, {width, height})`, `FORMATS`, `MAX_PIXELS` |
| `store.mjs` | `loadIndex()`, `loadPage(n)` |
| `path-bbox.mjs` | path geometry |

`meta` holds `surah, surah_name_ar, surah_name_en, from, to, layout, justified, basmalah, lines, words, padding, lineExtents, pages`.

This example is unverified as a supported use:

```js
import fs from 'node:fs'
import { compose } from './packages/composer/compose.mjs'
import { toPNG } from './packages/composer/render.mjs'
const r = await compose({ surah: 2, from: 255, to: 255, layout: 'fit', aspect: 5/4 })  // aspect = h/w
fs.writeFileSync('2-255.png', toPNG(r.svg, { width: 2000 }))
```

## Canva app (`apps/quran-canva`)

- Files: `src/intents/design_editor/app.tsx` and `messages_en.json`. Dependencies: `@canva/asset`, `@canva/design`, `@canva/app-ui-kit`, React 18, react-intl.
- The app reads `https://png.quran.ws/api/v1/surahs` and builds `…/image/{surah}/{range}.png?…&width=…`. On "Add to design", it calls `upload()` (Canva fetches the URL on its server) and then `addElementAtPoint`, or `addElementAtCursor` if that fails. It inserts a transparent PNG 3000 px wide.
- Scope: only `canva:asset:private:write`. There is no auth. `aiDisclosure: "none"`.
- Build: copy `src/*` into the canva-apps-sdk-starter-kit (Node 22 or 24), delete `src/intents/design_editor/__tests__`, then run `npm start` or `npm run build`. Canva cannot reach localhost. To use a local API, put it behind an HTTPS tunnel.
- Status: "built and pending Canva's marketplace review" (`apps/web/canva/index.html`). It is not listed yet (unverified beyond that page).
