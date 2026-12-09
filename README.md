# bakat

job postings for engineers, data and security people, in one list - each entry
links back to where it came from.

live site: https://vanipy.com/bakat/ (tabs: engineers · data · security · students)

bakat is a list, not a recruiter. it gathers postings that people and communities
publish publicly, keeps the source link next to every entry, and sends you to the
source to apply. it does not take applications, does not collect a CV, and does
not stand between you and the employer.

## how it works

- `postings.json` holds every entry: the org, the roles, where it is, the apply
  link and the source link
- `scripts/build.py` (python 3, standard library only, no network) renders
  `site/index.html` from it, and refuses to build an entry that is missing its
  apply or source link
- a github actions job runs that build on every change and deploys `site/` to
  github pages
- the page is fully static: no server, no accounts, no analytics, no keys. it
  works with javascript off, and the tab chips are the only script on it

## what it is not

- **not a verification.** nothing here is checked with the employer. a posting
  can close, change or go stale without this page knowing.
- **not an endorsement.** a listing says a posting exists in public, not that it
  is good, still open, or a good fit.
- **not a middleman.** the apply button goes to the poster's own form or page.

## add a posting

edit `postings.json` and open a pull request - that is the whole process. one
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
  "source_label": "Instagram reel",
  "seen": "2026-12-09",
  "closes": null,
  "note": "one line of context, including what the post does not say"
}
```

`audience` must be one of the ids in `audiences` (`engineers`, `data`,
`security`, `students`). add an audience there if a posting needs a new one. a
role that is genuinely open to several audiences is listed once per audience,
so the tabs stay honest about who a role is for.

## honest limits

- **one source, one entry so far.** the first entry (2026-12-09) is the iCCom
  referral program: iCCom collects CVs and refers candidates to its partner
  companies, so those roles belong to the partners, not to iCCom.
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
