# Fix the "Alternate page with proper canonical tag" notice

## What I found

- Your screenshot is the list of pages Google **has indexed** (Home, Blog, Market Intel, plus two pages you hid). Search Console confirms Home and Blog are "Submitted and indexed" with the right address chosen, so your main pages are not the ones affected.
- "Alternate page with proper canonical tag" means Google found a second address for a page that already has a main address, and skipped the copy. That is normal for copies such as the `www.` address or `/index.html` (Google reports it reached Blog from `www.vzlasportselite.com/index.html`). Those copies do not need fixing.
- There is one real weakness. Every page on the live site is delivered with a built-in tag saying "the main address is the home page". Each page then adds its own correct tag on top, so pages like Blog and Market Intel carry two conflicting tags. Google is currently picking the right one, but it can switch and start treating inner pages as copies of the home page.
- The three hidden pages (Market Data, Checklist Intel, MLB Leaders) send visitors to the home page, so Google will correctly count them as alternates. That is intended while they are hidden.

## Steps

1. Remove the built-in "main address is the home page" tag from the site's base page, so each page declares only its own address. The home page keeps its own tag through the same per-page mechanism as the others.
2. Open Home, Blog, Market Intel, Auctions and one blog post in the browser and confirm each shows exactly one main-address tag pointing to itself.
3. Confirm the hidden pages still land on Home with Home's tag.
4. After you publish, re-read Home and Blog in Search Console to confirm they remain indexed.

## What stays as is

- Titles, descriptions, sitemap, robots rules and page content.
- The `www.` to non-`www.` redirect, which already works.

## What I could not check

- Search Console does not give me the exact list of addresses under this new reason. If you open that reason in Search Console and send the examples, I can confirm whether any are pages you want indexed.

## Technical details

- `index.html` line 12: delete `<link rel="canonical" href="https://vzlasportselite.com/" />`. Keep the static `og:*` tags as the fallback for link previews.
- `src/components/SEOHead.tsx` already emits a self-referencing canonical per route (used by all public pages, including `Index.tsx`); no change needed.
- Live check done this turn: `/`, `/blog`, `/data`, `/market-data` all return the same static canonical to `/`; `www` returns 301 to the apex.
- The change reaches the live site only after the next publish.
