#!/usr/bin/env python3
"""Render a week folder into one self-contained HTML page.

Usage: build.py <week-folder>    (e.g. ~/Dev/99x/ola-updates/2026-11-09)
Reads <week-folder>/week.json, entries/*.json and progress/*.json (each in name order),
writes <week-folder>/ola-updates-<week>.html and prints its path and size.
The formats are in ~/Dev/99x/ola-updates/README.md.
"""
import base64
import datetime
import hashlib
import html
import json
import pathlib
import sys

SECTION_ORDER = [
    "Search",
    "Ranking by Referrals",
    "Tables",
    "Profiles and Organizations",
    "Access and Exports",
]
LAYOUT_CLASS = {
    "pair": "shots",
    "stack": "shots stack",
    "single": "shots single",
    "narrow": "shots single narrow",
}
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
TEMPLATE = pathlib.Path(__file__).with_name("template.html")


def main():
    week_dir = pathlib.Path(sys.argv[1]).expanduser().resolve()
    data = json.loads((week_dir / "week.json").read_text())
    monday = datetime.date.fromisoformat(data["week"])
    week_label = f"Week of {monday:%B} {monday.day}, {monday.year}"

    body = []
    entries = [json.loads(p.read_text()) for p in sorted((week_dir / "entries").glob("*.json"))]
    shipped = [e for e in entries if not e.get("next")]
    for section in ordered_sections(shipped):
        items = [e for e in shipped if e["section"] == section]
        body.append(render_section(section, [render_entry(e, week_dir) for e in items]))
    upcoming = [e for e in entries if e.get("next")]
    if upcoming:
        body.append(render_section("Ready for the Next Release", [render_entry(e, week_dir) for e in upcoming], "next"))

    script = ""
    progress = [json.loads(p.read_text()) for p in sorted((week_dir / "progress").glob("*.json"))]
    if progress:
        items, script = render_progress(progress, week_dir)
        body.append(render_section("In Progress", items, "progress"))
    if data.get("list"):
        body.append(render_section("On Our List", [f"<li>{esc(t)}</li>" for t in data["list"]], "next"))

    page = (
        TEMPLATE.read_text()
        .replace("<!--TITLE-->", esc(f"OLA Updates, Week of {monday:%B} {monday.day}"))
        .replace("<!--DATE-->", esc(week_label))
        .replace("<!--BODY-->", "\n".join(body))
        .replace("<!--SCRIPT-->", script)
    )
    out = week_dir / f"ola-updates-{data['week']}.html"
    out.write_text(page)
    print(f"{out} {len(page) // 1024} KB")


def ordered_sections(entries):
    seen = []
    for e in entries:
        if e["section"] not in seen:
            seen.append(e["section"])
    known = [s for s in SECTION_ORDER if s in seen]
    return known + [s for s in seen if s not in SECTION_ORDER]


def render_section(title, items, cls=""):
    attr = f' class="{cls}"' if cls else ""
    return f"  <section{attr}>\n    <h2>{esc(title)}</h2>\n    <ul>\n" + "\n".join(items) + "\n    </ul>\n  </section>\n"


def render_entry(entry, week_dir):
    return f"      <li>{esc(entry['text'])}{render_shots(entry, week_dir)}</li>"


def render_shots(entry, week_dir):
    shots = entry.get("shots", [])
    if not shots:
        return ""
    layout = entry.get("layout") or ("pair" if len(shots) == 2 else "single")
    figures = "".join(
        f'<figure><figcaption>{esc(s.get("caption", "After"))}</figcaption>'
        f'<img src="{data_uri(week_dir / s["src"])}" alt="{esc(s.get("alt", ""))}"></figure>'
        for s in shots
    )
    return f'\n        <div class="{LAYOUT_CLASS[layout]}">{figures}</div>\n      '


def render_progress(progress, week_dir):
    items, script = [], ""
    for p in progress:
        parts = [f"<strong>{esc(p['title'])}</strong> {esc(p.get('text', ''))}"]
        if p.get("stats"):
            parts.append('<div class="stats">' + "".join(
                f'<div class="stat"><b>{esc(s["value"])}</b><span>{esc(s["label"])}</span></div>' for s in p["stats"]
            ) + "</div>")
        if p.get("player"):
            markup, script = render_player(p["player"], week_dir)
            parts.append(markup)
        if p.get("shots"):
            parts.append(render_shots(p, week_dir))
        if p.get("table"):
            parts.append(render_table(p["table"]))
        items.append("      <li>" + "\n        ".join(parts) + "</li>")
    return items, script


def render_table(table):
    head = "".join(f"<th>{esc(h)}</th>" for h in table["head"])
    rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in table["rows"])
    note = f'<p class="note">{esc(table["note"])}</p>' if table.get("note") else ""
    return f"<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>{note}"


def render_player(player, week_dir):
    start, end, step = player.get("from", 250), player.get("to", 5000), player.get("step", 250)
    labels = player.get("labels", ["Today", "New"])
    frames, frame_map = {}, {}
    for page in player["pages"]:
        for side in ("before", "after"):
            for ms in range(start, end + 1, step):
                path = week_dir / player["frames"] / f"{page['id']}-{side}-{ms}.webp"
                raw = path.read_bytes()
                key = hashlib.sha256(raw).hexdigest()[:10]
                frames.setdefault(key, data_uri(path))
                frame_map[f"{page['id']}-{side}-{ms}"] = key
    buttons = "".join(
        f'<button type="button" data-page="{esc(pg["id"])}" aria-pressed="{str(i == 0).lower()}">{esc(pg["label"])}</button>'
        for i, pg in enumerate(player["pages"])
    )
    markup = f'''<div class="player">
          <div class="controls">
            <div class="seg" role="group" aria-label="Page">{buttons}</div>
            <button type="button" class="play" id="play">▶ Play</button>
            <label class="slider"><input type="range" id="time" min="{start}" max="{end}" step="{step}" value="{start}" aria-label="Time since the page was opened"><output id="time-out"></output></label>
          </div>
          <div class="shots">
            <figure><figcaption>{esc(labels[0])}</figcaption><span class="state" id="state-before"></span><div class="shot"><img id="img-before" alt="{esc(labels[0])}: the page loading" width="960" height="600"></div></figure>
            <figure><figcaption>{esc(labels[1])}</figcaption><span class="state" id="state-after"></span><div class="shot"><img id="img-after" alt="{esc(labels[1])}: the page loading" width="960" height="600"></div></figure>
          </div>
          <p class="note">{esc(player.get("note", ""))}</p>
        </div>'''
    config = {
        "frames": frames,
        "map": frame_map,
        "ready": {pg["id"]: pg["ready"] for pg in player["pages"]},
        "first": player["pages"][0]["id"],
        "start": start, "end": end, "step": step,
    }
    script = "<script>\nvar PLAYER = " + json.dumps(config, separators=(",", ":")) + ";\n" + PLAYER_JS + "</script>"
    return markup, script


PLAYER_JS = r"""(function (P) {
  var page = P.first, t = P.start, timer = null;
  var input = document.getElementById("time"), out = document.getElementById("time-out"), play = document.getElementById("play");
  render();
  input.addEventListener("input", function () { stop(); t = Number(input.value); render(); });
  document.querySelectorAll("[data-page]").forEach(function (b) {
    b.addEventListener("click", function () {
      page = b.dataset.page;
      document.querySelectorAll("[data-page]").forEach(function (o) { o.setAttribute("aria-pressed", String(o === b)); });
      render();
    });
  });
  play.addEventListener("click", function () {
    if (timer) { stop(); return; }
    if (t >= P.end) { t = P.start; }
    play.textContent = "❚❚ Pause";
    render();
    timer = setInterval(function () { t = Math.min(P.end, t + P.step); render(); if (t >= P.end) { stop(); } }, P.step);
  });
  function render() {
    input.value = t;
    out.textContent = (t / 1000).toFixed(2) + " s";
    ["before", "after"].forEach(function (side, i) {
      document.getElementById("img-" + side).src = P.frames[P.map[page + "-" + side + "-" + t]];
      var el = document.getElementById("state-" + side), ready = t >= P.ready[page][i];
      el.textContent = ready ? "Ready" : "Loading";
      el.className = "state" + (ready ? " ready" : "");
    });
  }
  function stop() { clearInterval(timer); timer = null; play.textContent = "▶ Play"; }
})(PLAYER);
"""


def data_uri(path):
    return f"data:{MIME[path.suffix.lower()]};base64," + base64.b64encode(path.read_bytes()).decode()


def esc(text):
    return html.escape(str(text), quote=True)


if __name__ == "__main__":
    main()
