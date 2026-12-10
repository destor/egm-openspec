# Backlog: local markdown

Epics and features live as markdown files in this repository. This file maps the
artifacts and operations of the epic layer (`sdd-epic/format.md` in the skills) onto those
files. Edit it to match the project's conventions; the skills follow what it says.

## Settings

- **Epics folder:** `docs/epics/` <!-- never inside openspec/ -->
- **Views:** none <!-- none | obsidian -->
- **Open tickets:** none <!-- none | a folder | a read-only command, e.g. gh issue list --state open --json number,title,body -->

## Where each artifact lives

```text
<epics folder>/<epic-id>/
  epic.md               Epic brief
  epic-review.md        Epic review
  progress.md           Progress
  feature-map.md        Feature map
  features-review.md    Features review
  features/<feature-id>.md   one Feature each
  drafts/style.md       Style record
  drafts/<feature-id>/<name>.html   Drafts of a feature
  features.base         Views: obsidian only
```

## Properties

Properties are YAML frontmatter at the top of the file.

```markdown
---
type: epic
id: <epic-id>
status: draft            # draft | agreed | closed
author: <name>
created: YYYY-MM-DD
agreed:
---
```

```markdown
---
type: feature
epic: <epic-id>
id: <feature-id>
status: stub             # stub | ready | brainstorming | specified | done | dropped
kind: slice              # slice | enabler
wave: 1
size: M                  # S | M | L
outcomes: [O1]
depends_on: []
change:
---
```

## Reference

Relative markdown links, `[text](relative/path.md)`, never `[[wikilinks]]`, so they work
on GitHub, in editors and in Obsidian alike.

- The brief's reference line (with Views: obsidian, link `features.base` instead of
  `features/`):

  ```markdown
  [Feature map](feature-map.md) · [Features](features/) · [Review](epic-review.md) · [Progress](progress.md)
  ```

- A feature's epic reference: `Epic: [<epic title>](../epic.md)`.
- In the feature map: `[<feature-id>](features/<feature-id>.md)`.

## Operations

- **Create epic:** check that `<epics folder>/<epic-id>/` does not exist; write
  `epic.md`. Also write `progress.md`, an empty `feature-map.md`, and with Views: obsidian
  the `features.base` view below.
- **Read epic / Update epic / Set epic status:** read or edit `epic.md`; status and
  `agreed` are frontmatter lines.
- **Create feature / Read feature / Update feature:** write, read or edit
  `features/<feature-id>.md`.
- **List features:** read the frontmatter of every file in `features/`.
- **Set feature status:** edit only the `status:` line.
- **Link feature to change:** set the `change:` line, and write or replace one line under
  the `Epic:` line:

  ```markdown
  Change: [<change-id>](<relative path to the change's proposal.md>) — requirements now live in the change; this feature is the seed it started from.
  ```

  The path points to `openspec/changes/<change-id>/proposal.md`, or after archiving to
  `openspec/changes/archive/YYYY-MM-DD-<change-id>/proposal.md`.
- **Find feature by change:** search `<epics folder>` for feature files whose frontmatter
  has `change: <change-id>`.
- **Write feature map:** replace `feature-map.md`.
- **Write epic review / Write features review:** add the new dated section at the top of
  `epic-review.md` / `features-review.md` (create the file on first use).
- **Read progress / Append journal / Rewrite resume:** read or edit `progress.md`.
- **Write draft / Read drafts:** write or read `drafts/<feature-id>/<name>.html`; a
  feature's **Drafts** section links them relatively (`../drafts/<feature-id>/<name>.html`).
- **Write style record / Read style record:** write or read `drafts/style.md`.
- **List open tickets:** as the Open tickets setting says; none → skip.

## Reviewer access

Give reviewers the absolute paths of the files they review and of the epic folder. They
may search and list files and run read-only commands (`rg`, `grep`, `ls`,
`openspec list`, `openspec show`, the Open tickets command).

## Views: obsidian

The repository can be opened as an Obsidian vault: the graph shows epic → features →
proposal → tasks. `features.base` (Obsidian Bases) is written once, with the epic folder
path relative to the repository root:

```yaml
filters:
  and:
    - file.inFolder("<epics folder>/<epic-id>/features")
views:
  - type: table
    name: By wave
    order: [file.name, status, wave, size, outcomes, depends_on, change]
    sort:
      - property: wave
        direction: ASC
  - type: table
    name: By status
    groupBy:
      property: status
      direction: ASC
    order: [file.name, wave, size, change]
  - type: table
    name: No outcome
    filters:
      and:
        - outcomes.isEmpty()
        - kind != "enabler"
    order: [file.name, status]
```

The vault owns nothing: every file in it belongs to a skill or to OpenSpec.
