# Deploying Your Study Hub Live

This site is 100% static (HTML + CSS + JS + pre-built `data.js`). No server or database is needed.

## Rebuild data after editing Markdown notes

```bash
python3 site/build_site.py
```

## Preview locally

```bash
python3 -m http.server 8000 --directory site
```

Then open http://localhost:8000

## Go Live (pick any one — all free)

### Option 1: Vercel (fastest)
1. Push this repo to GitHub.
2. Import the repo at https://vercel.com/new
3. Set **Root Directory** to `site` (leave build command blank).
4. Click **Deploy**.

### Option 2: Netlify Drop (no Git needed)
1. Visit https://app.netlify.com/drop
2. Drag and drop the `site/` folder.
3. Done — you get a live HTTPS URL immediately.

### Option 3: Cloudflare Pages
1. Connect your GitHub repo at https://pages.cloudflare.com
2. Set **Build output directory** to `site` (no build command).
3. Click **Save and Deploy**.

### Option 4: GitHub Pages
1. In your GitHub repo, go to **Settings → Pages**.
2. Set **Source** to **Deploy from a branch**, or publish the `site/` folder via GitHub Actions.
