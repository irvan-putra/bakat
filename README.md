# bakat

public listings for jobs and opportunities. audience filters say who it is for;
type filters say what kind of opportunity it is. every entry links back to its
source.

live site: https://vanipy.com/bakat/ (audience chips: engineers · data ·
security · students; type chips: job · cfp · ctf · hackathon · scholarship ·
funding · bug bounty)

bakat is a list, not a recruiter or an events desk. it gathers postings that
people and communities publish publicly, keeps the source link next to every
entry, and sends you to the source to apply, submit or sign up. it does not take
applications, does not collect a CV, and does not stand between you and the
organiser.

## audience and type filters

The first row narrows by audience: **engineers**, **data**, **security** and
**students**. The second row narrows by opportunity type: **job**, **cfp**,
**ctf**, **hackathon**, **scholarship**, **funding** and **bug bounty**. Selecting one from each row combines the filters;
select the same chip again to clear it. The glosses under the chips explain the
acronyms and less familiar types.

- **cfp** - call for papers: invitation to propose something for
  event/publication.
- **ctf** - capture the flag: competition to hunt for planted flaws.
- **bug bounty** - rewards valid vulnerability reports.

When a selected audience/type combination has no matching listings, the page
says so. bakat only lists opportunities it has actually seen, so empty filters
stay empty instead of showing something made up.

## how it works

- `postings.json` holds each entry: the org, its type, the roles and/or audience, location, apply link and source link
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
  "type": "job",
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

non-job types have no role chips, but carry an audience list so the audience
filter can still narrow them. `closes` is the deadline that matters:

```json
{
  "id": "example-cfp-2027",
  "org": "an event",
  "headline": "call for papers: talks and workshops",
  "type": "cfp",
  "audiences": ["security"],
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

Every posting type must be an id in `types` (`job`, `cfp`, `ctf`, `hackathon`,
`scholarship`, `funding`, `bug-bounty`). Every role
audience and non-job `audiences` entry must be an id in the audience list
(`engineers`, `data`, `security`, `students`). A job needs at least one role with an audience. A non-job opportunity needs
an `audiences` list so it can be filtered within the audience row. Add a gloss
to a type in `types`; the page prints it under the chips.

## honest limits

- **four entries so far, each from one source.** the first (2026-12-09) is the
  iCCom referral program: iCCom collects CVs and refers candidates to its
  partner companies, so those roles belong to the partners, not to iCCom. the
  second (2026-12-10) is Google Summer of Code 2027, from Google's own
  announcement. the third (2026-12-10) is the OpenSSF LFX mentorship, shared as
  a LinkedIn post; its application link opens one of the nine projects, and the
  closing date comes from the program page, not the post. that window closed on
  17 December 2026, so the card now says the next cycle is not announced and
  gives the dates the last three opened, instead of carrying a deadline that
  has passed. the fourth
  (2026-12-18) is Scopely's careers search, which Irvan sent as one link: it is
  a search over every Scopely opening rather than a single posting, so the
  entry names the kinds of role on it and says how many openings it listed when
  checked.
- **job and funding have a listing.** cfp, ctf, hackathon, scholarship and bug
  bounty are empty until a real source is added. no example listings are made up to fill them.
  the mentorship sits under funding because it pays a stipend, the same reason
  Summer of Code does; scholarship stays empty.
- **best effort.** a posting that is not shared with Irvan does not appear. this
  is a personal list, not a job board with coverage.
- **audience mapping is a judgment call.** which audience an opportunity belongs
  in is decided when it is listed, not by the employer.
- **no closing dates unless the post gives one.** entries without one say so
  rather than guessing.
- **links rot.** when a source or form disappears, the entry is removed rather
  than left pointing at nothing.

## license

AGPL-3.0. see LICENSE.

## Roadmap

- The listing page's filter is measured in a browser: `tools/coverage.mjs` loads `site/`, presses the audience and type chips, and prints the ranges the page actually runs (21 of 23 today). The empty-state message and the role-level show/hide inside a card are the two ranges it misses. [#1](https://github.com/irvan-putra/bakat/issues/1)
- [Mutation testing: mutmut, the gate and the first measurement](https://github.com/irvan-putra/bakat/issues/2)

---

Built with AI assistance (Instinct and others). Not everything has been reviewed by Irvan.
