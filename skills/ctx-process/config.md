# Context library configuration

`ctx-process` and `ctx-summarize` read `ctx-config.md` at the root of the library's git
repository. It says where things are. What belongs in each folder is said only by the
`README.md` files in the output folders.

## Format

```markdown
# Context library configuration

Read by the ctx- skills. Paths are relative to the repository root.

| Setting | Value |
| --- | --- |
| Input | `inbox/` |
| Processed | `processed/` |
| Output | `contracts/`, `finance/` |
| Journal | `journal.md` |
```

- **Input**: where the user puts new files.
- **Processed**: where originals go once their content is filed, in one subfolder per date.
- **Output**: one or more folders that hold the documents, subfolders included.
- **Journal**: the file where `ctx-summarize` records what changed and what it affects.

The input, processed and output folders must not contain each other, and the journal must be
outside all of them. Otherwise originals or journal entries could be taken for documents. The
repository root is therefore never a value for any folder; list the folders inside it.

## Reading it

Use the values without asking. If a setting is missing, or a folder or the journal in the
configuration does not exist, ask the user: it was probably renamed. Do not create a new one
in its place. The exception is a journal that has never been written: create it with the
first entry.

## Creating it

1.  If the folder is not inside a git repository, stop and say that the library needs one.
2.  Look at the repository's folders and propose a value for every setting. Folders with a
    `README.md` about what belongs there are output folders. Propose `inbox/`, `processed/`
    and `journal.md` when nothing existing fits.
3.  In the same message, propose this block for the agent instructions: `AGENTS.md`, or
    `.github/copilot-instructions.md` if only that exists. Documents are never edited when
    something newer replaces them, so a reader needs to be told where to look.

    ```markdown
    ## Context library

    Documents are never edited after they are added. Before relying on one, search the
    journal (`journal.md`) for its file name: a newer document may supersede or contradict
    it, from a date that the journal gives.
    ```

    If the user's agent reads neither file (Claude Code reads `CLAUDE.md`), use the file it
    does read.

4.  Ask once for a yes or corrections. Then write `ctx-config.md`, create missing input and
    processed folders, and add the block if the user agreed, keeping the rest of that file as
    it is. Put an empty `.gitkeep` in the input and processed folders: git does not keep empty
    folders, and they would be missing from a fresh clone.
5.  Stage the files from item 4. If the instructions file already had uncommitted changes, do
    not stage it, and tell the user. These files go into the first commit, also when this run
    ends without filing anything: then tell the user that they are waiting to be committed.
6.  If no output folder has a `README.md`, stop here. Filing needs at least one; offer to
    help the user write it.
