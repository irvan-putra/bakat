#!/usr/bin/env python3
"""Render the bakat page from postings.json.

Reads postings.json, writes site/index.html and site/postings.json. Python 3
standard library only, no network: the page is a plain static file, so the
list can be read with javascript off and nothing about a visitor is collected.

Usage:
    python3 scripts/build.py
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "postings.json")
SITE = os.path.join(ROOT, "site")


def esc(value):
    return html.escape(str(value), quote=True)


def posting_audiences(posting):
    auds = set(posting.get("audiences", []))
    for role in posting.get("roles", []):
        if role.get("audience"):
            auds.add(role["audience"])
    return sorted(auds)


def card(posting):
    chips = "".join(
        '<span class="role" data-aud="%s">%s</span>'
        % (esc(role.get("audience", "")), esc(role["name"]))
        for role in posting.get("roles", [])
    )
    closes = posting.get("closes")
    closing = (
        '<span class="tag">closes %s</span>' % esc(closes)
        if closes
        else '<span class="tag tbd">no closing date given</span>'
    )
    note = posting.get("note")
    note_html = '<p class="n">%s</p>' % esc(note) if note else ""
    roles_html = '<div class="roles">%s</div>' % chips if chips else ""
    return """
<article class="ev" data-aud="%s" data-type="%s">
  <div class="b">
    <div class="t">%s</div>
    <div class="m">%s &middot; %s &middot; %s %s</div>
    %s
    <div class="links">
      <a class="btn" href="%s" rel="noopener">%s &rarr;</a>
      <a class="src" href="%s" rel="noopener">%s</a>
      <span class="seen">seen %s</span>
    </div>
    %s
  </div>
</article>""" % (
        esc(" ".join(posting_audiences(posting))),
        esc(posting.get("type", "job")),
        esc(posting["headline"]),
        esc(posting["org"]),
        esc(posting.get("kind", "")),
        esc(posting.get("where", "")),
        closing,
        roles_html,
        esc(posting["apply_url"]),
        esc(posting.get("apply_label", "apply")),
        esc(posting["source_url"]),
        esc(posting.get("source_label", "source")),
        esc(posting.get("seen", "")),
        note_html,
    )


def render(data):
    audiences = data.get("audiences", [])
    types = data.get("types", [])
    postings = data.get("postings", [])
    if types and not any(t["id"] == "job" for t in types):
        raise ValueError("types must include job")
    audience_chips = "".join(
        '<button class="chip" data-aud="%s">%s</button>' % (esc(a["id"]), esc(a["label"]))
        for a in audiences
    )
    type_chips = "".join(
        '<button class="chip%s" data-type="%s">%s</button>'
        % (" on" if t["id"] == "job" else "", esc(t["id"]), esc(t["label"]))
        for t in types
    )
    legend = "".join(
        '<p><b>%s</b> - %s</p>' % (esc(t["label"]), esc(t["gloss"]))
        for t in types
        if t.get("gloss")
    )
    legend_html = '<div class="legend">%s</div>' % legend if legend else ""
    cards = "\n".join(card(p) for p in postings)
    if not cards:
        cards = '<div class="empty">nothing listed yet. bakat only lists postings it has actually seen.</div>'
    page = PAGE.replace("__AUDIENCE_CHIPS__", audience_chips)
    page = page.replace("__TYPE_CHIPS__", type_chips)
    page = page.replace("__LEGEND__", legend_html)
    page = page.replace("__CARDS__", cards)
    page = page.replace("__COUNT__", str(len(postings)))
    page = page.replace("__CHECKED__", esc(data.get("checked", "")))
    return page


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>bakat - jobs and opportunities</title>
<meta name="description" content="public listings for jobs and opportunities, each linked back to where it came from.">
<style>
:root{--bg:#0e0f13;--panel:#171a21;--line:#262b36;--text:#e8eaf0;--dim:#9aa3b2;--accent:#7ee0a3;--accent2:#7ec3e0;--warn:#e0b47e}
*{box-sizing:border-box;margin:0}
body{background:var(--bg);color:var(--text);font:16px/1.5 -apple-system,system-ui,"Segoe UI",roboto,sans-serif;max-width:760px;margin:0 auto;padding:20px 16px 80px;-webkit-text-size-adjust:100%;text-size-adjust:100%}
h1{font-size:1.6rem;letter-spacing:-.02em}
h1 small{font-size:.62em;letter-spacing:0;color:var(--dim);font-weight:400;white-space:nowrap}
.sub{color:var(--dim);margin:.2rem 0 1rem;font-size:.95rem}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 .5rem}
.chip{border:1px solid var(--line);background:var(--panel);color:var(--dim);border-radius:999px;padding:5px 14px;font-size:.9rem;cursor:pointer;font-family:inherit}
.chip.on{color:#0c0d10;background:var(--accent2);border-color:var(--accent2);font-weight:600}
.filter-label{color:var(--dim);font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;margin:.25rem 0 .15rem}
.filter-help{color:var(--dim);font-size:.75rem;margin:0 0 .45rem}
.legend{color:var(--dim);font-size:.78rem;margin:0 0 1rem;padding-left:2px}
.legend p{margin:.15rem 0}
.legend b{color:var(--accent2);font-weight:600}
.ev{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px;margin:10px 0}
.ev .t{font-weight:600;font-size:1.05rem}
.ev .m{color:var(--dim);font-size:.85rem;margin-top:4px}
.ev .roles{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 0}
.role{font-size:.78rem;border:1px solid var(--line);border-radius:6px;padding:2px 8px;color:var(--text)}
.ev .links{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:10px;font-size:.85rem}
.btn{background:var(--accent);color:#0c0d10;text-decoration:none;font-weight:600;border-radius:8px;padding:6px 12px}
.src{color:var(--accent2);text-decoration:none}
.seen{color:var(--dim);font-size:.78rem}
.ev .n{color:var(--dim);font-size:.8rem;margin-top:8px;font-style:italic}
.tag{display:inline-block;font-size:.72rem;border:1px solid var(--line);border-radius:6px;padding:1px 7px;margin-left:6px;color:var(--dim)}
.tag.tbd{color:var(--warn);border-color:var(--warn)}
.empty{color:var(--dim);background:var(--panel);border:1px dashed var(--line);border-radius:12px;padding:20px;text-align:center}
.empty[hidden]{display:none}
footer{margin-top:3rem;color:var(--dim);font-size:.85rem;border-top:1px solid var(--line);padding-top:1rem}
footer p{margin:.4rem 0}
footer a{color:var(--accent2);text-decoration:none}
@media (max-width:640px){
body{padding:10px 12px 60px;line-height:1.4}
h1{font-size:1.3rem}
h1 small{font-size:.62em}
.sub{font-size:.8rem;margin:.1rem 0 .5rem}
.chips{gap:5px;margin:0 0 .4rem;flex-wrap:wrap;overflow:visible}
.chip{padding:3px 10px;font-size:.76rem;white-space:nowrap;flex:none}
.legend{font-size:.72rem;margin:0 0 .7rem;line-height:1.35}
.ev{padding:11px;border-radius:10px}
.ev .t{font-size:.98rem}
.ev .m{font-size:.78rem}
}
</style>
</head>
<body>
<h1>bakat <small>(talent in Indonesian)</small></h1>
<p class="sub">public listing where to apply for your talent - each one links back to where it came from.</p>
<p class="filter-label">audience</p>
<div class="chips" id="audiences">__AUDIENCE_CHIPS__</div>
<p class="filter-label">type</p>
<div class="chips" id="types">__TYPE_CHIPS__</div>
<p class="filter-help">choose one chip from either row to filter, or one in each row to combine. tap a selected chip again to clear it.</p>
__LEGEND__
<div id="list">
__CARDS__
</div>
<div class="empty" id="empty" hidden>nothing listed here yet. bakat only lists opportunities it has actually seen; no listings match these filters.</div>
<footer>
<p>bakat is a list, not a recruiter or an events desk. it does not take applications, submissions or sign-ups, and nothing here is checked with the organiser: a posting can close, change or go stale without this page knowing.</p>
<p>entries are listed by instinct, an ai assistant, from public posts. __COUNT__ posting(s), last looked at __CHECKED__. spot something wrong? <a href="https://github.com/irvan-putra/bakat/issues">open an issue</a>.</p>
<p>built with ai assistance (instinct). not everything has been reviewed by irvan.</p>
</footer>
<script>
(function(){
  var audienceRow = document.getElementById('audiences');
  var typeRow = document.getElementById('types');
  var list = document.getElementById('list');
  var empty = document.getElementById('empty');
  var cards = [].slice.call(list.querySelectorAll('.ev'));
  var selectedAudience = '';
  var selectedType = 'job';
  function apply(){
    var shown = 0;
    cards.forEach(function(c){
      var auds = (c.getAttribute('data-aud')||'').split(' ');
      var audienceMatch = !selectedAudience || auds.indexOf(selectedAudience) > -1;
      var typeMatch = !selectedType || c.getAttribute('data-type') === selectedType;
      var on = audienceMatch && typeMatch;
      c.style.display = on ? '' : 'none';
      if (on) { shown++; }
      [].forEach.call(c.querySelectorAll('.role'), function(r){
        r.style.display = (!selectedAudience || r.getAttribute('data-aud') === selectedAudience) ? '' : 'none';
      });
    });
    empty.hidden = shown > 0;
    empty.textContent = shown ? '' : 'nothing listed here yet. bakat only lists opportunities it has actually seen; no listings match these filters.';
    [].forEach.call(audienceRow.querySelectorAll('.chip'), function(chip){
      chip.classList.toggle('on', chip.getAttribute('data-aud') === selectedAudience);
    });
    [].forEach.call(typeRow.querySelectorAll('.chip'), function(chip){
      chip.classList.toggle('on', chip.getAttribute('data-type') === selectedType);
    });
  }
  audienceRow.addEventListener('click', function(e){
    var chip = e.target.closest('.chip');
    if (chip) {
      var next = chip.getAttribute('data-aud');
      selectedAudience = selectedAudience === next ? '' : next;
      apply();
    }
  });
  typeRow.addEventListener('click', function(e){
    var chip = e.target.closest('.chip');
    if (chip) {
      var next = chip.getAttribute('data-type');
      selectedType = selectedType === next ? '' : next;
      apply();
    }
  });
  apply();
})();
</script>
</body>
</html>
"""


def main():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    ids = {a["id"] for a in data.get("audiences", [])}
    type_ids = {t["id"] for t in data.get("types", [])}
    for posting in data.get("postings", []):
        for key in ("id", "org", "headline", "apply_url", "source_url"):
            if not posting.get(key):
                raise SystemExit("posting %r is missing %s" % (posting.get("id", "?"), key))
        posting_type = posting.get("type", "job")
        if posting_type not in type_ids:
            raise SystemExit("posting %r has type %r, which is not in types"
                             % (posting.get("id", "?"), posting_type))
        for aud in posting.get("audiences", []):
            if aud not in ids:
                raise SystemExit("posting %r has audience %r, which is not in audiences"
                                 % (posting.get("id", "?"), aud))
        for role in posting.get("roles", []):
            if role.get("audience") not in ids:
                raise SystemExit(
                    "posting %r role %r has audience %r, which is not in audiences"
                    % (posting.get("id", "?"), role.get("name"), role.get("audience"))
                )
        if posting_type == "job" and not posting.get("roles"):
            raise SystemExit("job posting %r has no roles, so no audience chip would show it"
                             % posting.get("id", "?"))
        if posting_type == "job" and not posting_audiences(posting):
            raise SystemExit("job posting %r has no audience, so no audience chip would show it"
                             % posting.get("id", "?"))
        if posting_type != "job" and not posting.get("audiences"):
            raise SystemExit("non-job posting %r has no audiences, so no audience filter could show it"
                             % posting.get("id", "?"))
    os.makedirs(SITE, exist_ok=True)
    with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8") as f:
        f.write(render(data))
    with open(os.path.join(SITE, "postings.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote site/index.html and site/postings.json (%d postings)" % len(data.get("postings", [])))


if __name__ == "__main__":
    main()
