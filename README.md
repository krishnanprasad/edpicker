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

The site is on Hostinger web hosting (LiteSpeed, managed in hPanel), which
reads `.htaccess`. Its rules send each removed page to its closest page with a
301 (`products.html` to `audit.html`, the rest to the home page), send `http://`
and `www.` requests to `https://edpicker.com` in one hop, and hide `.md` notes.
The small redirect pages with the old names are a fallback. Keep `sitemap.xml`
in step whenever pages are added or removed.

## Real report picture, video and first phone screen (25 December 2026)

- `assets/real-free-report-phone.webp` is a real free report as a phone shows
  it; `assets/school-website-check.mp4` is a 67-second silent recording of a
  check, with captions. The school's name, address, people, phone, email and
  website were replaced before the page drew them, and the identity block is
  blurred. Both are made in the audit app's repository
  (`scripts/report-demo`, see its README); copy new versions here. Both were
  made again on 26 December 2026, after the app's home page got its new
  headline, top bar and check button, so the recording opens on the page as it
  is now.
- The picture is on the home page, `audit.html` and `about.html`. The video is
  fetched only when "Watch a check from start to end" is pressed (`script.js`,
  `data-watch-video`); without JavaScript the link opens the video file.
- `audit.html` is written in parents' words and leads with the free check. Its
  seven areas and 105 checks are the audit app's own (its handbook), and its six
  questions under the price match the app's `offer-faq.ts`. Change both together.
- On phones (720 px and under) the contact strip is one line and the button
  comes straight after the headline (`.hero-lead` in `styles.css`), so "Check my
  school website, free" is on the first screen.

## Search housekeeping (26 December 2026)

Three small things that search engines and audit tools (Ahrefs Site Audit) look
at. All three were found from the report emails and a check of the live site.

- **`/blog/` goes to the list of posts.** The blog's folder has no page of its
  own, so `https://edpicker.com/blog/` answered "403 Forbidden". `.htaccess` now
  sends it to `blogs.html` with a 301. The posts inside the folder are not
  touched. The deploy checks this redirect on the live site.
- **IndexNow: changed pages are announced.** After each real deploy,
  `.github/scripts/indexnow.py` tells Bing (which shares it with Yandex, Naver,
  Seznam and Yep; Google does not take part) the address of every page in
  `sitemap.xml` whose file changed in that deploy. The key is the `.txt` file in
  the top folder whose name and content are the same 32 characters. It is not a
  secret: IndexNow asks for it to be published on the site. Do not rename or
  remove it. The first deploy that carries the key sends every page once. On a
  dry run the step only lists what it would send. It can never fail a deploy;
  problems show as warnings in the log.
  By hand: `python3 .github/scripts/indexnow.py --all --send`.
- **A page's date follows its words.** A page says when it last changed in up to
  four places: `dateModified` in its structured data, the
  `article:modified_time` tag, a visible "Updated 3 December 2026" line, and
  `<lastmod>` in `sitemap.xml`. When a new post adds a link to itself inside
  older posts, their words change and their dates must move too. Before
  publishing, run:

  ```bash
  python3 .github/scripts/page_dates.py --fix
  ```

  It finds, from git, the day each page's words last changed and brings every
  date that is behind up to that day (it never moves a date back, and the commit
  that first added a file does not count as a change). Without `--fix` it only
  lists. The deploy runs it with `--warn` and prints a warning for every page
  that is behind. On 26 December it corrected eight posts and fourteen sitemap
  lines, and later that day three more posts that the child-safety post had
  added a link to.
- **The About page names the same company as the home page.** The Organization
  in its structured data carries the same `@id`, logo, phone, email and other
  names as the one on the home page. Change both together.

## The free check comes first (28 December 2026)

Search Console showed which four posts Google shows, and a check of every post
showed that the first link to the free check came 58 to 100% of the way down.
This round moves the offer up and repairs what stood in its way.

- **A box near the top of every post.** `<aside class="check-nudge">` sits after
  the opening of each of the 23 posts: one bold question taken from the post,
  one line, one button to `https://schoollens.edpicker.com`. Styles are in
  `styles.css`; the three long posts that carry their own styles have the box
  with inline styles. The Tamil post's box is in Tamil. Every new post needs
  one. The line in the strip under the header is now a link on the posts where
  it already offered the check.
- **The audit checklist post is the full list.** `blog/school-website-audit-checklist-india.html`
  was 300 words. It now lists all 105 checks in the seven areas the product
  scores, in plain words, with a print button and FAQ markup. The list comes
  from the product's rule book; when a check is added or removed there, change
  it here and keep the count in the title, the heading and the text the same.
  The six "missing most" figures are from the product's public numbers and
  carry their date.
- **The home page has a title of its own**, "EdPicker: School Website Audit and
  Free Check for Indian Schools". Before, it had the same title as the product's
  home page at `schoollens.edpicker.com`. Its blog block now links the six posts
  people find on Google, and each card's title is the link.
- **Posts once uploaded one folder too deep** (`/blog/blog/…`, seven files) go
  to the real post with a 301 in `.htaccess`. Two of them have no post of the
  same name at `/blog/`; they go to the closest post. The files stay in the
  repo: `school-safety-measures-parents-should-see-online.html` and
  `what-is-atal-tinkering-lab.html` are finished long posts that were never
  published at a proper address. To publish one, move it to `blog/`, add it to
  `blogs.html` and `sitemap.xml`, and take its line out of `.htaccess`.
- **The About page speaks of India**, not Tamil Nadu only, in its text and its
  structured data, and its figures are today's (2,000+ websites, 105 checks).
  The older posts' closing panel does too, and its button says what happens:
  "Check my school website, free" (it said "Book Audit").
- **One share picture made for sharing.** `assets/edpicker-free-check-og.jpg`
  (1200x630, drawn from the real report picture, no school named) is the picture
  WhatsApp and LinkedIn show for the home, audit, About and blog list pages and
  the checklist post.
- **Links inside an article's text look like links** on the older posts (they
  were the same colour as the text).
- **`page_dates.py` leaves out the free-check box and the closing panel** when it
  compares a page's words. They are the site's, not the article's, so adding the
  box did not mark 23 posts as "updated".
- **The check button is on the first screen of a laptop too.** On a 1366 or
  1536 wide screen the home page's button ended at 910 px, below the first
  screen. For the home and audit pages (`.hero-lead` inside `.hero-grid-top`)
  the button now comes straight after the headline at every width, and the two
  columns start at the top; it ends at about 570 px.
- Small: two titles over 65 characters shortened, the audit page's description
  cut to 160 characters, sizes given for the logo pictures, a screen-reader label
  on each "Read article" link.

## Deploying

`.github/workflows/deploy.yml` ("Deploy to Hostinger") publishes the site over
FTP to `domains/edpicker.com/public_html` on Hostinger:

- **Pull requests** into `Edpicker-Office-System` get a dry run: the log lists
  what would be uploaded, and nothing on the server changes.
- **Merging** (a push to `Edpicker-Office-System`) deploys for real, then checks
  the live home page, the redirects and that notes stay hidden. It then
  announces the changed pages (IndexNow) and warns about stale page dates; see
  "Search housekeeping" above.
- Only changed files are uploaded. The upload tool deletes only files it
  uploaded itself, so files placed on the server by hand stay until removed by
  hand. Make every change through git from now on.
- Secrets: `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD` (hPanel > Files > FTP
  Accounts). This repository is public, so the workflow never uploads
  artifacts and never prints the secrets.

In December 2026 the repo was brought up to date with the live folder, which
had newer posts uploaded directly (including the nested `blog/blog/` folder,
whose addresses redirect to `/blog/` since 28 December). Stray server-only files (`blog/blogs.html`,
`blog/privacy-policy.html`, `blog/sitemap.xml`, `old_edpicker.html.zip`,
`schoollens/default.php`, `.claude/`) are not in the repo; `.htaccess` hides
the hidden files, notes and backups.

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

Real enquiry delivery remains a separate check.
