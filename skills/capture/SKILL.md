---
name: capture
description: Scripted capture of web pages through one warm browser, with no per-repo dependency: batches of URLs or entity IDs, PDF/print export, full-page or wide-viewport shots, waiting for a selector, multi-step flows behind a login. Use for any capture that needs a script or more than one page; a single screen goes through T3's browser tools.
---

# Capture

`cap` is a CLI over one long-running headless Chromium. The first call starts the browser (about 0.5 s); every later call reuses it (about 0.2 s per shot, 0.07 s per shot in a batch). It replaces ad-hoc Playwright scripts: no `node_modules` in the app repo, no fresh Chromium per task.

```bash
cap=~/.agents/skills/capture/scripts/cap     # works on Linux and macOS
```

If `$cap` fails with `playwright-core is missing`, run `hangar setup` (it installs this skill's dependencies and the browser).

## Shoot

```bash
$cap shot http://localhost:3000/orgs/42 -o /tmp/evidence/org-42-before.png
$cap shot localhost:3000/orgs/42 -o after.png --viewport 2600x1200 --full --wait-for '[data-ready]'
$cap shot localhost:3000/orgs/42 -o card.png --element '.summary-card'
```

- `<url>` takes `http(s)://`, `file://`, `host:port` or a local file path.
- Viewport defaults to 1440x900 (`--viewport WxH`); `--full` captures the whole scroll height.
- A shot waits for the `load` event. Add `--wait-for <css>` (visible) for content that renders later, or `--wait <ms>` for a fixed pause. `--until domcontentloaded|commit` loads sooner; `networkidle` never settles on dev servers with HMR sockets.
- Without `-o`/`-d`, files land in `$TMPDIR/cap/` and the path is printed.

## Many pages

Pass several URLs, or a list file, and name the output directory. Shots run 4 at a time (`-j N`); one failing URL does not stop the rest.

```bash
$cap shot http://localhost:3000/orgs/{1,2,3} -d shots/after --viewport 2600x1400
printf 'localhost:3000/orgs/1 org-1\nlocalhost:3000/orgs/2 org-2\n' | $cap shot --list - -d shots/before
```

List lines are `url [name]`; `#` starts a comment. The output is one line per URL, `ok <path> <size> <ms>` or `FAIL <url> <ms> <reason>`, and the exit code is 1 when any failed. A line ending `[HTTP 404]` (or any 4xx/5xx) captured the server's error page. A batch is done when every line says `ok` without an HTTP flag; open the failures' pages in T3's browser to see why.

## PDF

```bash
$cap pdf localhost:3000/docs/19 -o doc-19.pdf                 # print media, A4, backgrounds on
$cap pdf localhost:3000/docs/19 -o doc-19.pdf --format Letter --landscape --screen
```

`--screen` renders with screen CSS instead of the print stylesheet. Several URLs and `-d` work as in `shot`.

## Flows and login

`cap run` executes a script against a fresh tab of the same browser. The script exports an async function receiving `{page, context, args}`; whatever it returns is printed.

```js
// login.mjs
export default async ({ page, args }) => {
  await page.goto(args[0] + '/login');
  await page.fill('#email', process.env.APP_EMAIL);
  await page.fill('#password', process.env.APP_PASSWORD);
  await page.click('button[type=submit]');
  await page.waitForURL('**/dashboard');
  return page.title();
};
```

```bash
$cap run login.mjs http://localhost:3000
$cap state save ~/.cache/hangar/capture/myapp.json     # cookies and localStorage, mode 600
```

The login now holds for every later `shot`, `pdf` and `run`, until the browser stops. Load it again after a stop with `$cap start --state ~/.cache/hangar/capture/myapp.json`, or into a running browser with `$cap state load <file>`. Keep state files outside repos: they carry live session cookies. Use `--session <name>` for a separate browser (another user or app) beside the default one.

## Timeouts

Every navigation, wait and click fails after 10 s (`--timeout <ms>` on any command), with the Playwright message on one line. A `--wait-for` that times out means the selector is wrong or the page broke: look at the page, then change the selector; raise `--timeout` only for a page that is slow to compile on first hit.

## Lifecycle

```bash
$cap status    # running pid, browser version, cookie count
$cap stop      # closes the browser; it also exits after 30 min without a call
```

Stop it when the task ends. `cap start --headed` opens a visible window where a display exists.
