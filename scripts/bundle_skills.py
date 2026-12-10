#!/usr/bin/env python3
"""Builds self-contained skills from skills/ into an output folder.

    scripts/bundle_skills.py <skills dir> <out dir>

In skills/, a skill may refer to another skill's files with relative links
(`../sdd-epic/format.md`, `../roles/coder.md`). That works where the skills sit side by
side (a project's .agents/skills/), but not when one skill is imported on its own, for
example as a zip uploaded to Claude. For every skill <name> this script writes
<out>/<name>/, where:

- the skill's own files are copied as they are;
- every file of another skill that it refers to, and any file those refer to in turn, is
  copied to references/<other skill>/<path>, together with a LICENSE file next to it if
  there is one;
- links to another skill's SKILL.md, or to an openspec-* skill (installed by
  `openspec init`), name that skill instead: the agent runs it, it does not read it;
- links and `../`-paths in inline code are rewritten to the new locations.

Code blocks are left alone. The script fails if a skill's frontmatter name differs from
its folder, if a reference does not exist, or if any link in a built skill points outside
that skill's folder.
"""
import os
import re
import shutil
import sys
from pathlib import Path

LINK = re.compile(r'\[([^\]]*)\]\(([^)\s]+)\)')
INLINE = re.compile(r'(`+)(.+?)\1')
IGNORED = {'.DS_Store'}


def fail(messages):
    for m in messages:
        print(f'error: {m}', file=sys.stderr)
    sys.exit(1)


def skill_name(skill_md):
    lines = skill_md.read_text().splitlines()
    if not lines or lines[0] != '---':
        return None
    for line in lines[1:]:
        if line == '---':
            break
        m = re.match(r'name:\s*"?([^"]+?)"?\s*$', line)
        if m:
            return m.group(1)
    return None


def is_external(target):
    return target.startswith('#') or re.match(r'[a-z][a-z0-9+.-]*:', target)


def scan(line):
    """Finds the links and inline-code ../ paths in one line outside a code block.

    Returns (start, end, kind, text, target) items, kind 'link' or 'path'. Link text may
    contain inline code; a link written inside inline code is not a link.
    """
    spans = [(m.start(), m.end()) for m in INLINE.finditer(line)]
    masked = list(line)
    for a, b in spans:
        for i in range(a, b):
            masked[i] = 'x'
    masked = ''.join(masked)
    items = []
    for m in LINK.finditer(masked):
        if any(a <= m.start() < b for a, b in spans):
            continue
        text = line[m.start(1):m.end(1)]
        target = line[m.start(2):m.end(2)]
        if not is_external(target):
            items.append((m.start(), m.end(), 'link', text, target))
    for a, b in spans:
        if any(s <= a < e for s, e, *_ in items):
            continue
        inner = line[a:b].strip('`')
        # A path with a placeholder (<name>, {{name}}) is an example, not a reference.
        if inner.startswith('../') and not any(c in inner for c in ' <>{}'):
            items.append((a, b, 'path', line[a:b], inner))
    return sorted(items)


def lines_outside_code(md_file):
    fenced = False
    for line in md_file.read_text().split('\n'):
        if line.lstrip().startswith('```'):
            fenced = not fenced
            yield line, False
        else:
            yield line, not fenced


def references(md_file):
    """Yields every link target and inline ../ path outside code blocks."""
    for line, live in lines_outside_code(md_file):
        if live:
            for item in scan(line):
                yield item[4]


class Skill:
    def __init__(self, root, name, names):
        self.root, self.name, self.names = root, name, names
        self.files = {}  # source path -> path relative to the built skill
        self.errors = []

    def classify(self, src_file, target):
        """Returns ('map', source path) | ('name', skill) | ('error', message)."""
        path = target.split('#', 1)[0]
        source = Path(os.path.normpath(src_file.parent / path))
        try:
            rel = source.relative_to(self.root)
        except ValueError:
            return 'error', f'{src_file}: {target} points outside the skills folder'
        other = rel.parts[0]
        if other.startswith('openspec-'):
            return 'name', other
        if other not in self.names:
            return 'error', f'{src_file}: {target} points to unknown skill folder {other}'
        if not source.exists():
            return 'error', f'{src_file}: {target} does not exist'
        if other != self.name and rel.parts[1:] == ('SKILL.md',):
            return 'name', other
        return 'map', source

    def dest(self, source):
        rel = source.relative_to(self.root)
        if rel.parts[0] == self.name:
            return Path(*rel.parts[1:]) if len(rel.parts) > 1 else Path('.')
        return Path('references', *rel.parts)

    def add(self, source, queue):
        files = [source] if source.is_file() else sorted(
            p for p in source.rglob('*') if p.is_file())
        for f in files:
            if f.name in IGNORED or f in self.files:
                continue
            self.files[f] = self.dest(f)
            if f.suffix == '.md':
                queue.append(f)
            licence = f.parent / 'LICENSE'
            if licence.is_file() and licence not in self.files:
                self.files[licence] = self.dest(licence)

    def collect(self):
        queue = []
        self.add(self.root / self.name, queue)
        while queue:
            f = queue.pop()
            for target in references(f):
                kind, value = self.classify(f, target)
                if kind == 'error':
                    self.errors.append(value)
                elif kind == 'map':
                    self.add(value, queue)
        seen = {}
        for src, dst in self.files.items():
            if dst in seen:
                self.errors.append(f'{self.name}: {src} and {seen[dst]} both build to {dst}')
            seen[dst] = src

    def rewrite_target(self, src_file, target):
        kind, value = self.classify(src_file, target)
        if kind != 'map':
            return kind, value
        anchor = '#' + target.split('#', 1)[1] if '#' in target else ''
        new = os.path.relpath(self.dest(value), self.files[src_file].parent)
        if value.is_dir() and not new.endswith('/'):
            new += '/'
        return 'map', new + anchor

    def rewrite(self, src_file):
        out = []
        for line, live in lines_outside_code(src_file):
            if not live:
                out.append(line)
                continue
            for start, end, kind, text, target in reversed(scan(line)):
                k, v = self.rewrite_target(src_file, target)
                if kind == 'link':
                    if k == 'map' and text.strip('`') == target.split('#', 1)[0]:
                        ticks = text[:len(text) - len(text.lstrip('`'))]
                        text = f'{ticks}{v.split("#", 1)[0]}{ticks}'
                    new = f'[{text}]({v})' if k == 'map' else text
                else:
                    ticks = text[:len(text) - len(text.lstrip('`'))]
                    new = f'{ticks}{v}{ticks}'
                line = line[:start] + new + line[end:]
            out.append(line)
        return '\n'.join(out)

    def write(self, out_root):
        base = out_root / self.name
        for src, dst in sorted(self.files.items()):
            target = base / dst
            target.parent.mkdir(parents=True, exist_ok=True)
            if src.suffix == '.md':
                target.write_text(self.rewrite(src))
            else:
                shutil.copy2(src, target)
        return base


def verify(built):
    """Every link and inline ../ path in a built skill resolves inside its folder."""
    errors = []
    for f in built.rglob('*.md'):
        for target in references(f):
            path = target.split('#', 1)[0]
            resolved = Path(os.path.normpath(f.parent / path))
            if not resolved.is_relative_to(built) or not resolved.exists():
                errors.append(f'{f.relative_to(built.parent)}: {target} does not resolve inside {built.name}/')
    return errors


def main():
    if len(sys.argv) != 3:
        fail(['usage: bundle_skills.py <skills dir> <out dir>'])
    root = Path(sys.argv[1]).resolve()
    out_root = Path(sys.argv[2]).resolve()
    names = sorted(p.name for p in root.iterdir() if p.is_dir())
    errors = []
    for name in names:
        md = root / name / 'SKILL.md'
        if not md.is_file():
            errors.append(f'{root.name}/{name} has no SKILL.md')
        elif skill_name(md) != name:
            errors.append(f'{md}: name in frontmatter is {skill_name(md)!r} but the folder is {name!r}')
    if errors:
        fail(errors)
    for name in names:
        skill = Skill(root, name, set(names))
        skill.collect()
        if skill.errors:
            fail(skill.errors)
        built = skill.write(out_root)
        errors += verify(built)
        bundled = sorted({d.parts[1] for d in skill.files.values() if d.parts[0] == 'references'})
        print(f'{name}' + (f'  (bundles: {", ".join(bundled)})' if bundled else ''))
    if errors:
        fail(errors)


if __name__ == '__main__':
    main()
