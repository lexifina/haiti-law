"""Corrections to constitution/ found after the first build.

Run from the repository root with standard-library Python 3.10 or later:

    python tools/constitution/corrections.py      # apply them (idempotent)

1. Article 15 (double nationality) was repealed by the constitutional law of 9 May 2011 (text corrected in the
   Moniteur of 19 June 2012), like Articles 13 and 14, whose files were removed in the 2012 version. art-015.md
   still held the three headings that precede Article 16 (Titre III "Du citoyen", "Des droits et devoirs
   fondamentaux", Chapitre I "De la qualité de citoyen"). As elsewhere in this folder, headings stay at the end of
   the file before the article they precede: they move to the end of art-012.md, and art-015.md is removed.
"""
from pathlib import Path
D = Path(__file__).resolve().parents[2] / 'constitution'
f15, f12 = D / 'art-015.md', D / 'art-012.md'
if f15.exists():
    lines = f15.read_text(encoding='utf-8').splitlines()
    assert lines == ['# Article 15', 'Du citoyen', 'Des droits et devoirs fondamentaux', 'De la qualité de citoyen'], lines
    f12.write_text(f12.read_text(encoding='utf-8').rstrip('\n') + '\n' + '\n'.join(lines[1:]) + '\n', encoding='utf-8', newline='\n')
    f15.unlink()
print('ok')
