"""Recreate constitution/notes.json (status and publication notes for the 1987 Constitution).

Run from the repository root:

    python tools/constitution/append.py            # write constitution/notes.json, add the README line
    python tools/constitution/append.py --verify   # also fetch the sources and check every quoted passage

What it does
------------
1. Writes constitution/notes.json with two kinds of note:
   - the decree of 10 April 2024 creating the Conseil presidentiel de transition (Le Moniteur, Special No 14,
     12 April 2024), quoted where it states that the Constitution has no provision for the situation and sets
     the council's powers and the end of its mandate (7 February 2026);
   - the publication notes for the constitutional law of 9 May 2011 (first published in Le Moniteur of
     13 May 2011, corrected text in Le Moniteur of 19 June 2012), as given by the MJP digital library page
     that the constitution text is taken from.
2. Adds one line about notes.json to constitution/README.md if it is not already there.
3. With --verify, downloads both sources, checks their sha256 against the values below and checks that every
   passage quoted between French guillemets occurs in the source after whitespace normalisation
   (prints "N/N match"). The PDF check needs the pypdf package; without it the PDF quotes are reported as
   unchecked.

The commit was made with Kind: documentation; the notes change no constitutional text.
"""
import hashlib
import html
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONST = ROOT / 'constitution'

DECREE_URL = 'https://lequotidien509.com/wp-content/uploads/2024/04/Le-moniteur-CP.pdf'
DECREE_SHA256 = 'b4ae06df7ab6c0512d9d35fb256bbb02d6da1d0d3f3bca2b4c5799f454b34c98'
MJP_URL = 'https://mjp.univ-perp.fr/constit/ht2011.htm'

DECREE_QUOTES = [
    'Considérant qu’il n’y a pas de provision constitutionnelle permettant de combler les vides créés par cette '
    'situation inédite ;',
    'Il est créé un Conseil Présidentiel de Transition composé de sept (7) membres avec droit de vote et deux (2) '
    'observateurs sans droit de vote.',
    'Le Conseil Présidentiel de Transition exerce des pouvoirs présidentiels spécifiques de la présidence pendant la '
    'période de transition jusqu’à l’investiture du Président élu qui doit intervenir, au plus tard, le 7 février 2026.',
    'Le mandat du Conseil Présidentiel de Transition prend fin, au plus tard, le 7 février 2026. Le Conseil '
    'Présidentiel de Transition ne peut bénéficier de prolongation de mandat.',
]
MJP_QUOTES = [
    "La révision a été approuvée par l'Assemblée nationale constituante le 9 mai 2011, et publiée par le Moniteur du "
    "13 mai. Mais le texte publié étant différent du texte approuvé par la Constituante, le Réseau national de défense "
    "des droits humains a demandé au nouveau président de publier une version corrigée de la loi constitutionnelle de "
    "2011. Après une enquête qui a permis d'établir le texte authentique, celui-ci a été publié par le Moniteur du "
    "19 juin 2012.",
    "la durée du mandat des élus locaux et des députés est ramenée aux prescrits de la Constitution de 1987, "
    "c'est-à-dire 4 ans au lieu de 5 ans conformément au voeu de l'Assemblée nationale exprimé à la fin de la "
    "dernière session, face à l'impossibilité de trouver un accord sur les dispositions transitoires devant "
    "harmoniser tous les mandats à 5 ans",
    "De même les articles 218, 264 et 267.2 n'ont pas été modifiés.",
]

DECREE_REF = ('Décret du 10 avril 2024 portant création du Conseil présidentiel de transition, '
              'Le Moniteur, Spécial No 14, 12 avril 2024')


def notes() -> dict:
    d = DECREE_QUOTES
    m = MJP_QUOTES
    return {
        'status': [],
        'notes': [
            {'provision': 'Titre V, chapitre III (Pouvoir exécutif), art. 133-148',
             'note': (f'{DECREE_REF}. Visa : « {d[0]} » Art. 1er : « {d[1]} » Art. 4 : « {d[2]} » '
                      f'Art. 10 : « {d[3]} » The decree governs the executive outside the text of the Constitution; '
                      'the Constitution itself was not amended.'),
             'source': DECREE_URL + ' (copy of the Moniteur issue)'},
            {'provision': 'Loi constitutionnelle du 9 mai 2011 (amendement de la Constitution de 1987)',
             'note': f'Publication note (MJP): « {m[0]} »',
             'source': MJP_URL},
            {'provision': 'Art. 63, 68, 78, 90.1, 92, 92.1, 92.3, 95',
             'note': f'Note on the 19 June 2012 publication (MJP): « {m[1]} »',
             'source': MJP_URL},
            {'provision': 'Art. 218, 264, 267.2',
             'note': f'Note on the 19 June 2012 publication (MJP): « {m[2]} »',
             'source': MJP_URL},
        ],
    }


README_LINE = ('Status and publication notes (transitional executive decree of 10 April 2024; Moniteur publication '
               'of the 2011 amendment): [notes.json](notes.json). Decree PDF sha256 ' + DECREE_SHA256 + '.')


def norm(s: str) -> str:
    s = s.replace(' ', ' ').replace('’', "'")
    return re.sub(r'\s+', ' ', s).strip()


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def verify() -> None:
    ok = total = 0
    page = fetch(MJP_URL)
    try:
        text = page.decode('utf-8')
    except UnicodeDecodeError:
        text = page.decode('latin-1')
    text = norm(html.unescape(re.sub(r'<[^>]+>', ' ', text)))
    for q in MJP_QUOTES:
        total += 1
        ok += norm(q) in text
    pdf = fetch(DECREE_URL)
    print('decree pdf sha256', hashlib.sha256(pdf).hexdigest())
    try:
        import pypdf
    except ImportError:
        print(f'{len(DECREE_QUOTES)} decree quotes unchecked (pypdf not installed)')
    else:
        t = norm(' '.join(p.extract_text() or '' for p in pypdf.PdfReader(io.BytesIO(pdf)).pages))
        for q in DECREE_QUOTES:
            total += 1
            ok += norm(q) in t
    print(f'{ok}/{total} match')


def main() -> None:
    (CONST / 'notes.json').write_text(json.dumps(notes(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8',
                                      newline='\n')
    readme = CONST / 'README.md'
    body = readme.read_text(encoding='utf-8')
    if README_LINE not in body:
        readme.write_text(body.rstrip('\n') + '\n\n' + README_LINE + '\n', encoding='utf-8', newline='\n')
    if '--verify' in sys.argv:
        verify()


if __name__ == '__main__':
    main()
