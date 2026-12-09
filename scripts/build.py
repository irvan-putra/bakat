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
<article class="ev" data-aud="%s">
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
    postings = data.get("postings", [])
    tabs = ['<button class="chip on" data-aud="all">all</button>']
    for a in audiences:
        tabs.append('<button class="chip" data-aud="%s">%s</button>' % (esc(a["id"]), esc(a["label"])))
    legend = "".join(
        '<p><b>%s</b> - %s</p>' % (esc(a["label"]), esc(a["gloss"]))
        for a in audiences
        if a.get("gloss")
    )
    legend_html = '<div class="legend">%s</div>' % legend if legend else ""
    cards = "\n".join(card(p) for p in postings)
    if not cards:
        cards = '<div class="empty">nothing listed yet. bakat only lists postings it has actually seen.</div>'
    page = PAGE.replace("__TABS__", "".join(tabs))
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
<title>bakat - jobs, cfp and ctf for engineers, data and security people</title>
<meta name="description" content="public job postings, calls for papers (cfp) and capture-the-flag competitions (ctf) for engineers, data and security people, each one linked back to where it came from. a list, not a recruiter.">
<style>
:root{--bg:#0e0f13;--panel:#171a21;--line:#262b36;--text:#e8eaf0;--dim:#9aa3b2;--accent:#7ee0a3;--accent2:#7ec3e0;--warn:#e0b47e}
*{box-sizing:border-box;margin:0}
body{background:var(--bg);color:var(--text);font:16px/1.5 -apple-system,system-ui,"Segoe UI",roboto,sans-serif;max-width:760px;margin:0 auto;padding:20px 16px 80px;-webkit-text-size-adjust:100%;text-size-adjust:100%}
h1{font-size:1.6rem;letter-spacing:-.02em}
.sub{color:var(--dim);margin:.2rem 0 1rem;font-size:.95rem}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 .5rem}
.chip{border:1px solid var(--line);background:var(--panel);color:var(--dim);border-radius:999px;padding:5px 14px;font-size:.9rem;cursor:pointer;font-family:inherit}
.chip.on{color:#0c0d10;background:var(--accent2);border-color:var(--accent2);font-weight:600}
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
footer{margin-top:3rem;color:var(--dim);font-size:.85rem;border-top:1px solid var(--line);padding-top:1rem}
footer p{margin:.4rem 0}
footer a{color:var(--accent2);text-decoration:none}
@media (max-width:640px){
body{padding:10px 12px 60px;line-height:1.4}
h1{font-size:1.3rem}
.sub{font-size:.8rem;margin:.1rem 0 .5rem}
.chips{gap:5px;margin:0 0 .4rem;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{padding:3px 10px;font-size:.76rem;white-space:nowrap;flex:none}
.legend{font-size:.72rem;margin:0 0 .7rem;line-height:1.35}
.ev{padding:11px;border-radius:10px}
.ev .t{font-size:.98rem}
.ev .m{font-size:.78rem}
}
</style>
</head>
<body>
<h1>bakat</h1>
<p class="sub">public job postings, calls for papers (cfp) and capture-the-flag competitions (ctf) for engineers, data and security people - each one links back to where it came from. applying, submitting and playing all happen at the source, never here.</p>
<div class="chips" id="tabs">__TABS__</div>
__LEGEND__
<div id="list">
__CARDS__
</div>
<div class="empty" id="empty" hidden>nothing listed here yet. bakat only lists postings it has actually seen, and nothing has come in for this tab so far.</div>
<footer>
<p>bakat is a list, not a recruiter or an events desk. it does not take applications, submissions or sign-ups, and nothing here is checked with the organiser: a posting can close, change or go stale without this page knowing.</p>
<p>entries are listed by instinct, an ai assistant, from public posts. __COUNT__ posting(s), last looked at __CHECKED__. spot something wrong? <a href="https://github.com/irvan-putra/bakat/issues">open an issue</a>.</p>
<p>built with ai assistance (instinct). not everything has been reviewed by irvan.</p>
</footer>
<script>
(function(){
  var tabs = document.getElementById('tabs');
  var list = document.getElementById('list');
  var empty = document.getElementById('empty');
  var cards = [].slice.call(list.querySelectorAll('.ev'));
  function apply(aud){
    var shown = 0;
    cards.forEach(function(c){
      var auds = (c.getAttribute('data-aud')||'').split(' ');
      var on = (aud === 'all' || auds.indexOf(aud) > -1);
      c.style.display = on ? '' : 'none';
      if (on) { shown++; }
      [].forEach.call(c.querySelectorAll('.role'), function(r){
        r.style.display = (aud === 'all' || r.getAttribute('data-aud') === aud) ? '' : 'none';
      });
    });
    if (cards.length) { empty.hidden = shown > 0; }
    [].forEach.call(tabs.querySelectorAll('.chip'), function(chip){
      chip.classList.toggle('on', chip.getAttribute('data-aud') === aud);
    });
    if (aud === 'all') { history.replaceState(null, '', location.pathname); }
    else { history.replaceState(null, '', '#' + aud); }
  }
  tabs.addEventListener('click', function(e){
    var chip = e.target.closest('.chip');
    if (chip) apply(chip.getAttribute('data-aud'));
  });
  var start = (location.hash || '').replace('#','');
  if (start) apply(start);
})();
</script>
</body>
</html>
"""


def main():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    ids = {a["id"] for a in data.get("audiences", [])}
    for posting in data.get("postings", []):
        for key in ("id", "org", "headline", "apply_url", "source_url"):
            if not posting.get(key):
                raise SystemExit("posting %r is missing %s" % (posting.get("id", "?"), key))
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
        if not posting.get("roles") and not posting.get("audiences"):
            raise SystemExit("posting %r has no roles and no audiences, so no tab would show it"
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
