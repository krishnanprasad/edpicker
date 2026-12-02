# EdPicker static website

This repository is the source of truth for the EdPicker static website, replacing
the former Angular project. The website was imported from the supplied
`edpicker-static-website.zip`.

Repository: `krishnanprasad/edpicker`

Branch: `Edpicker-Office-System`

Existing website: https://www.edpicker.com/

Canonical URLs in the supplied pages: https://edpicker.com/

## Development

Edit the HTML pages, `styles.css`, `script.js`, and assets directly. No Node, npm,
dependency installation, compilation, or application backend is required.

Run a local static server from the repository root:

```sh
python3 -m http.server 4200 --bind 127.0.0.1 --directory .
```

In the cloud checkout, the repository root is `/workspace/edpicker`.
Each cloud task is already isolated; use the existing checkout rather than
creating a Git worktree unless explicitly requested.

## Files and services

- Root HTML files: homepage, services, products, contact, privacy, and city pages.
- `blog/`: 13 articles.
- `assets/` and `clients/`: website images.
- `styles.css` and `script.js`: shared presentation and browser behavior.
- `sitemap.xml` and `robots.txt`: search discovery configuration.
- `google-sheets-form-setup.md`: documentation for the existing enquiry service.

The enquiry form calls Google Apps Script. Google Fonts, Google Tag Manager, and
Microsoft Clarity are third-party browser services. Local machine configuration
under `.claude/` is excluded from version control.

## Focus and redirects (December 2026)

The site now presents one product: the free school website check (run at
https://schoollens.edpicker.com), the Rs 4,999 Admission Readiness Audit, and
website builds. The workshop, consulting, AI solutions, automation and products
pages were removed.

The site runs on the Hostinger VPS, where the `edpicker-caddy` container
serves it. The five removed pages are now tiny redirect pages (an instant
refresh plus a canonical tag): `products.html` points to `audit.html`, the rest
to the home page. Google treats an instant refresh as a permanent redirect, so
no server configuration is needed. Keep `sitemap.xml` in step whenever pages are
added or removed.

## Deploying

Every push to `Edpicker-Office-System` deploys automatically
(`.github/workflows/deploy.yml`): GitHub Actions uploads changed files over SSH
to the edpicker.com site folder on the VPS, then checks that the live home page
matches the commit. Progress and logs are in the repo's **Actions** tab.

- **Files on the server that are not in this repo get deleted.** Add, change or
  remove site files only through git, never by uploading to the server directly.
- To preview a deploy without changing anything: **Actions > Deploy to VPS >
  Run workflow**, tick *dry run*.
- The SSH key is the `DEPLOY_SSH_KEY` repository secret. On the server it belongs
  to the `edpicker-deploy` user and is restricted with `rrsync` to the site
  folder only (no shell, no other folders). To revoke it, empty
  `/home/edpicker-deploy/.ssh/authorized_keys` on the VPS.
- `README.md`, `google-sheets-form-setup.md`, `assets/task.md`, `.gitignore` and
  `.github/` are never uploaded.

## Validation and known issues

The imported website was inspected across all 27 HTML pages on desktop and mobile.
All 603 internal file/anchor references resolve; all 27 sitemap targets exist;
all 45 JSON-LD blocks parse; all local images load. Menu navigation, FAQ disclosure,
required form fields, and network-error handling were exercised. External fonts
and analytics were isolated during the local browser checks.

The import preserves the supplied website files, including these known issues:

- The enquiry form reports receipt and clears fields without confirming the
  Google Sheets write. A simulated HTTP 500 reproduced this behavior.
- Three blog articles have garbled punctuation and hide header navigation on
  mobile without a replacement menu: `future-ready-school-checklist.html`,
  `smart-classroom-vs-ai-ready-school.html`, and
  `cbse-school-safety-wellbeing-checklist-2026.html`.
- `privacy-policy.html` uses a different phone/WhatsApp number from other pages.

Real enquiry delivery remains a separate check. Changes should be committed and
pushed to this branch going forward; the deploy workflow publishes them.
