# Agent notes for setdaemon/Apropos

This repository is a small static site. If you are here to add a daily article, do **not** read the whole project or either HTML file from top to bottom to get oriented. Read this file, then insert at the marked points only.

如果任务是插入一篇新文章：不要为了熟悉项目而通读整个仓库或整份 HTML。先读本说明，再只在插入点写入。

## Hard rules (save usage)

- Edit only the one archive file you are updating.
- Do not start a separate from-scratch pass. Insert and `git push` in the same session.
- Do not open a Cursor cloud agent or a pull request for this update.
- Do not preview, screenshot, browse, or check the live GitHub Pages site.
- Do not restyle the typography or change existing chapter wording.
- Articles are English only. Do not add Chinese text, per-paragraph translation buttons, a “show all Chinese” control, or sentence-pair highlighting.

## Which file

- Apropos essays: `apropos.html` only.
- Epoch essays: `epoch.html` only.
- `index.html` is the hub that links to the two archives. Do not edit it unless the owner asked you to change the hub. It may still contain Chinese labels on the hub cards; leave them unless asked.

Both archive pages share the same chapter markup. They differ only in content.

## How to insert a new chapter

Follow the shared skill “档案页插入新章节” if you have it. In this repo the concrete landmarks are:

1. In the file you are updating, search — do not read the file through — for:
   - `<!-- Newest chapter first. Insert later essays above the previous newest. -->`
   - the first `<li>` under `<nav aria-label="Articles">` (that is the current newest chapter).
2. The new chapter number is the first `.nav__no` plus one, in Roman numerals (`I`, `II`, `III`, `IV`, …). Do not renumber older chapters.
3. Prepend one new `<li>` at the top of the `<ol>`. Insert the new `<article class="chapter">` immediately after the comment, before the previous newest article.
4. Commit that one HTML file and `git push` to `main`.

### Contents item

```html
        <li>
          <a href="#your-kebab-case-id">
            <span class="nav__no">IV</span>
            <span class="nav__title">Your English Title</span>
            <time datetime="2026-12-06">6 December 2026</time>
          </a>
        </li>
```

### Chapter block

```html
      <article class="chapter" id="your-kebab-case-id">
        <header class="chapter__head">
          <p class="chapter__no">IV</p>
          <h1 class="chapter__title">Your English Title</h1>
          <p class="chapter__date"><time datetime="2026-12-06">6 December 2026</time></p>
        </header>

        <div class="body">

          <div class="graf">
            <p class="graf__en">First paragraph.</p>
          </div>

          <div class="graf">
            <p class="graf__en">Next paragraph.</p>
          </div>

        </div>
      </article>
```

Copy this structure from the current newest chapter if needed, but only that header and one paragraph’s tags — not the rest of the file.

### Details

- `id` must be unique, kebab-case, derived from the English title.
- Date display looks like `6 December 2026`; the `datetime` value is `YYYY-MM-DD`.
- Match existing typography in titles: typographic apostrophes, and `&nbsp;` around `×` or in number phrases where the current pages already do that.
- Leave typography chrome alone: Width (60–120ch, shared `apropos-measure`), the hide-sidebar control, the back-to-`index.html` control, fonts, and colors.

## Git

- Push straight to `main`. No feature branch, no pull request.
- Commit only the one HTML file you changed, unless you were asked to change something else.
- Keep `origin` as `https://github.com/setdaemon/Apropos.git` with no credential in the URL.
- Use already-configured git credentials for the bot doing the push; never print a token or embed it in the remote URL.
- Match existing history for the commit author: Vincent / `38806604+setdaemon@users.noreply.github.com`.

Live pages (do not open them just to verify an update):

- https://setdaemon.github.io/Apropos/
- https://setdaemon.github.io/Apropos/apropos.html
- https://setdaemon.github.io/Apropos/epoch.html
