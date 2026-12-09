# bakat

job postings, calls for papers (cfp) and capture-the-flag competitions (ctf)
for engineers, data and security people, in one list - each entry links back to
where it came from.

live site: https://vanipy.com/bakat/ (tabs: engineers · data · security ·
students · cfp · ctf · hackathon)

bakat is a list, not a recruiter or an events desk. it gathers postings that
people and communities publish publicly, keeps the source link next to every
entry, and sends you to the source to apply, submit or sign up. it does not take
applications, does not collect a CV, and does not stand between you and the
organiser.

## what the tabs mean

the first four tabs are who a job is for. the last three are a different kind of
opportunity, so they get their own tabs:

- **engineers**, **data**, **security**, **students** - job postings, split by
  the work the role is in, with `students` for traineeships and roles open to
  people still studying.
- **cfp** - call for papers. an open invitation to send a talk, workshop or
  proposal to an event or a publication. the entry's closing date is the
  submission deadline.
- **ctf** - capture the flag. a security competition where you hunt for planted
  flaws and collect flags for points. usually a date range, sometimes online.
- **hackathon** - a time-limited event where people build a project, often in
  teams.

a tab with nothing in it says so. bakat only lists postings it has actually
seen, so an empty tab stays empty instead of showing something made up.

## how it works

- `postings.json` holds every entry: the org, the roles or the tab it belongs
  to, where it is, the apply link and the source link
- `scripts/build.py` (python 3, standard library only, no network) renders
  `site/index.html` from it, and refuses to build an entry that is missing its
  apply or source link, or that would belong to no tab at all
- a github actions job runs that build on every change and deploys `site/` to
  github pages
- the page is fully static: no server, no accounts, no analytics, no keys. it
  works with javascript off, and the tab chips are the only script on it

## what it is not

- **not a verification.** nothing here is checked with the employer or the
  organiser. a posting can close, change or go stale without this page knowing.
- **not an endorsement.** a listing says a posting exists in public, not that it
  is good, still open, or a good fit.
- **not a middleman.** the apply button goes to the poster's own form or page.

## add a posting

edit `postings.json` and open a pull request - that is the whole process. a job
entry looks like this:

```json
{
  "id": "iccom-referral-2026-12",
  "org": "iCCom (Indonesia Cloud Community)",
  "headline": "cloud, data and security roles through iCCom's referral program",
  "roles": [{"name": "Cloud Engineer", "audience": "engineers"}],
  "where": "Indonesia (the post names no city)",
  "kind": "referral program",
  "apply_url": "https://...",
  "apply_label": "upload your CV",
  "source_url": "https://...",
  "source_label": "Instagram reel by @id_cloudcommunity",
  "seen": "2026-12-09",
  "closes": null,
  "note": "one line of context, including what the post does not say"
}
```

a cfp or a ctf has no roles, so it names its tab directly, and `closes` is the
deadline that matters:

```json
{
  "id": "example-cfp-2027",
  "org": "an event",
  "headline": "call for papers: talks and workshops",
  "audiences": ["cfp"],
  "where": "online or the venue",
  "kind": "call for papers",
  "apply_url": "https://...",
  "apply_label": "send a proposal",
  "source_url": "https://...",
  "source_label": "the announcement",
  "seen": "2026-12-09",
  "closes": "2027-01-31",
  "note": "what the call does not say"
}
```

every `audience` and `audiences` value must be an id in `audiences`
(`engineers`, `data`, `security`, `students`, `cfp`, `ctf`, `hackathon`). add an audience
there if a posting needs a new one, with a `gloss` line if the label is not
plain english - that gloss is what the page prints under the tabs.

## honest limits

- **one source, one entry so far.** the first entry (2026-12-09) is the iCCom
  referral program: iCCom collects CVs and refers candidates to its partner
  companies, so those roles belong to the partners, not to iCCom.
- **the cfp, ctf and hackathon tabs are empty.** no call for papers, competition
  or hackathon has been listed yet. they are there so the first one has a home,
  not because something is coming.
- **best effort.** a posting that is not shared with Irvan does not appear. this
  is a personal list, not a job board with coverage.
- **audience mapping is a judgment call.** which tab a role belongs in was
  decided when it was listed, not by the employer.
- **no closing dates unless the post gives one.** entries without one say so
  rather than guessing.
- **links rot.** when a source or form disappears, the entry is removed rather
  than left pointing at nothing.

## license

AGPL-3.0. see LICENSE.

---

Built with AI assistance (Instinct). Not everything has been reviewed by Irvan.
