"""Haitian Creole text of the Constitution of the Republic of Haiti as published in Le Moniteur No. 36-A
(extraordinary issue, 142nd year, Tuesday 28 April 1987), added in constitution/ht/ next to the French text.

    python -X utf8 tools/constitution/append_ht_1987.py <clone of the repo, main == origin/main> [--push]

The Creole text exists only as a printed gazette issue. The scan (page images 5-42 of the item, sha256 of each image in
ht1987_sources.txt) was rendered page by page, each page split into its two columns, read with character recognition,
and then corrected by hand against the page images, article by article. The corrected page text is ht1987_transcription.txt
(next to this script). This script turns that page text into one Markdown file per article (and per numbered paragraph
"N-M" of the scan), checks the result and makes one commit on top of origin/main by plumbing.
"""
import sys, os, re, subprocess, tempfile, datetime, hashlib

BASE = 'constitution'
SRC = 'https://ufdc.ufl.edu/AA00000626/00001'
HERE = os.path.dirname(os.path.abspath(__file__))

HEAD = re.compile(r'^(TIT|Tit|CHAPIT|Chapit|Chapitre|SEKSYON|Seksyon)\s+[IVXLA-Z]+\b')
ART = re.compile(r'^(?:Atik\s+)?(\d+(?:-\d+)?)\s*:\s*(.*)$|^Atik\s+(\d+(?:-\d+)?)\s+(.*)$')
LIST = re.compile(r'^(?:[a-zè]{1,2}|\d)\)\s')
KEEP = {'a', 'an', 'la', 'lan', 'yo', 'li', 'nan', 'ou'}

def parse(text):
    lines = []
    for l in text.split('\n'):
        if l.startswith('=== image') or l.strip() == '@@COL@@':
            continue
        lines.append(l.rstrip())
    out, skip = [], False
    for l in lines:
        s = l.strip()
        if HEAD.match(s) and not ART.match(s):
            skip = True
            continue
        if skip:
            if ART.match(s) and (s.startswith('Atik') or re.match(r'^\d+-\d+:', s)):
                skip = False
            else:
                continue
        out.append(l)
    items, cur, pre = [], None, []
    for l in out:
        s = l.strip()
        m = ART.match(s)
        if m and (s.startswith('Atik') or re.match(r'^\d+-\d+:', s)):
            num = m.group(1) or m.group(3)
            rest = m.group(2) if m.group(1) else m.group(4)
            cur = {'num': num, 'lines': [rest]}
            items.append(cur)
        elif cur is None:
            pre.append(l)
        else:
            cur['lines'].append(l)
    return pre, items

def para(lines):
    paras, buf, blank = [], '', False
    for l in lines:
        s = l.strip()
        if not s:
            blank = True
            continue
        newp = (buf == '' or bool(LIST.match(s)) or s.startswith('- ') or
                (blank and re.search(r'[.:;»)”]$', buf.rstrip()) and re.match(r'[A-ZÀ-Ý«"\'“]', s)))
        if newp:
            if buf:
                paras.append(buf)
            buf = s
        elif buf.endswith('-'):
            w = re.match(r"[^\W\d_]+", s)
            nxt = w.group().lower() if w else ''
            buf = buf + s if nxt in KEEP else buf[:-1] + s
        else:
            buf = buf + ' ' + s
        blank = False
    if buf:
        paras.append(buf)
    return paras

def fname(num):
    p = num.split('-')
    return 'art-%03d' % int(p[0]) + ('-%02d' % int(p[1]) if len(p) > 1 else '')

def build(text):
    pre, items = parse(text)
    files = {'preambule': '# Premye koze\n' + '\n'.join(para(pre)) + '\n'}
    sig = []
    for it in items:
        ls = it['lines']
        if it['num'] == '298':
            i = [k for k, l in enumerate(ls) if l.strip().startswith('Sekretè yo')][0]
            sig = [l.strip() for l in ls[i:] if l.strip()]
            ls = ls[:i]
            k = [i for i, l in enumerate(ls) if l.strip().startswith('Me Emile')][0]
            ps = para(ls[:k]) + [l.strip() for l in ls[k:] if l.strip()]
        else:
            ps = para(ls)
        files[fname(it['num'])] = '# Atik ' + it['num'].replace('-', '.') + '\n' + '\n'.join(ps) + '\n'
    files['siyati'] = '# Siyati yo\n' + '\n'.join(sig) + '\n'
    return files, items

README = '''# Konstitisyon Repiblik Ayiti 1987 (Haitian Creole, ht)

Official Haitian Creole text of the Constitution of the Republic of Haiti, as published in Le Moniteur No. 36-A
(extraordinary issue, 142nd year, Tuesday 28 April 1987): "Konstitisyon Repiblik Ayiti 1987". The text gives 10 March 1987
as the date it was passed by the Constituent Assembly and 29 March 1987 as the date it was ratified (Atik 298 and the
publication order printed at the end of the issue). Version dated 1987-03-29, the same date as the French text as enacted
held in `constitution/`.

Later amendments are not reflected. Current text: French, in `constitution/`.

- Source: scan of the Moniteur issue, University of Florida Digital Collections, %s (page images 5 to 42; sha256 of each
  image in `tools/constitution/ht1987_sources.txt`). No digital text of the Creole version is published by the state.
- Method: pages rendered, split into their two columns, read by character recognition, then corrected by hand against the
  page images, every article, line by line; cross-checked against two further independent recognition runs.
  `tools/constitution/ht1987_transcription.txt` is the corrected page text, `tools/constitution/append_ht_1987.py`
  rebuilds these files from it.
- Spelling, accents, capitals, hyphens and punctuation follow the scan, including its printing irregularities (for
  example "Asamble", "asannble", "lôt", "Ui (8) jou", "is Minis" in Atik 166). Stray specks and marks of the scan are not reproduced.
- Layout: `preambule.md` (the unnumbered opening, "Premye koze"), `art-NNN.md` for "Atik N", `art-NNN-MM.md` for the numbered
  paragraphs the scan prints as "N-M:" (heading "Atik N.M", as in the French files), `siyati.md` (secretaries and members
  of the Assembly named at the end). Titles, chapters and sections (Tit, Chapit, Seksyon) are not reproduced; the
  unnumbered paragraphs that follow an article stay in that article's file.
- Numbering as printed, normalised in the file names: the scan prints "Atik 131" for the article that follows Atik 137
  (file `art-137-01.md`), "Atik 236:2", "Atik 284: 3:", "Atik 267:4:", "Atik 24:", "Atik. 207" and "200--1".
- Words that the scan prints damaged or lost, read from context (Atik 32 list item, 54, 131 item 4, 142, 150, 153, 250,
  264-3, 267-5; Atik 293 "(10)"), and the faded left margin of the page carrying Atik 129 to 131, were read from the page
  images; nothing was supplied from the French text except the number in Atik 293.
- Article set compared with the French text as enacted in 1987 held in this repository: the same, except that the French has
  art-041-01 (a numbered paragraph of Atik 41 that the Creole prints inside Atik 41) and the Creole numbers `art-003-01` to
  `art-003-03`, `art-036-07` and `art-195-01` as separate paragraphs. Against today's French text the Creole also has the
  articles the 2011 amendment removed or renumbered.
'''

def git(repo, *a, env=None, inp=None):
    e = dict(os.environ); e.update(env or {})
    r = subprocess.run(['git', '-c', 'core.quotepath=off', '-C', repo, *a], input=inp, capture_output=True, env=e)
    if r.returncode:
        raise SystemExit('git %s failed: %s' % (a[:2], r.stderr.decode('utf8', 'replace')[:300]))
    return r.stdout

def commit_files(repo, files, msg, author, email, date_iso, slug, parent='origin/main'):
    idx = tempfile.mktemp(suffix='.idx')
    env = {'GIT_INDEX_FILE': idx}
    git(repo, 'read-tree', parent, env=env)
    for p, b in sorted(files.items()):
        sha = git(repo, 'hash-object', '-w', '--stdin', inp=b).decode().strip()
        git(repo, 'update-index', '--add', '--cacheinfo', '100644,%s,%s' % (sha, p), env=env)
    tree = git(repo, 'write-tree', env=env).decode().strip()
    os.remove(idx)
    pc = int(git(repo, 'log', '-1', '--format=%ct', parent).decode())
    now = max(int(datetime.datetime.now().timestamp()), pc)
    cenv = {'GIT_AUTHOR_NAME': author, 'GIT_AUTHOR_EMAIL': email, 'GIT_AUTHOR_DATE': date_iso,
            'GIT_COMMITTER_NAME': 'Lexifina', 'GIT_COMMITTER_EMAIL': '%s-law@lexifina.com' % slug,
            'GIT_COMMITTER_DATE': '%d +0000' % now}
    return git(repo, 'commit-tree', tree, '-p', git(repo, 'rev-parse', parent).decode().strip(), env=cenv, inp=msg.encode()).decode().strip()

def main():
    repo = sys.argv[1]
    text = open(os.path.join(HERE, 'ht1987_transcription.txt'), encoding='utf8').read()
    files, items = build(text)
    nart = len(set(it['num'].split('-')[0] for it in items))
    assert nart == 298 and len(items) == 503, (nart, len(items))
    held = set(re.findall(r'constitution/(art-[\d-]+)\.md', git(repo, 'ls-tree', '-r', '--name-only', 'origin/main', BASE + '/').decode('utf8')))
    mine = set(k for k in files if k.startswith('art-'))
    print('articles %d, files %d; only in current French text: %s; only in Creole: %s' % (nart, len(files), sorted(held - mine), sorted(mine - held)))
    out = {BASE + '/ht/%s.md' % k: v.encode('utf8') for k, v in files.items()}
    out[BASE + '/ht/README.md'] = (README % SRC).encode('utf8')
    for n in ('ht1987_transcription.txt', 'ht1987_sources.txt'):
        out['tools/constitution/' + n] = open(os.path.join(HERE, n), 'rb').read()
    out['tools/constitution/append_ht_1987.py'] = open(__file__, 'rb').read()
    msg = ('Konstitisyon Repiblik Ayiti 1987: Haitian Creole text as published in Le Moniteur No. 36-A\n\n'
           'Official Haitian Creole text of the 1987 Constitution as printed in the extraordinary issue of Le Moniteur No. 36-A '
           '(28 April 1987), in constitution/ht/. Preamble, 298 articles with their numbered paragraphs, and the signatories; '
           'later amendments are not reflected (current text: French, in constitution/).\n\n'
           'Kind: constitution\nIn-force: 1987-03-29\nSource: %s\nAct-path: %s/ht\n') % (SRC, BASE)
    c = commit_files(repo, out, msg, 'Konstitisyon Repiblik Ayiti 1987 (Kreyol)', 'constitution-1987-ht@moniteur.ht.invalid', '1987-03-29T12:00:00-0500', 'haiti')
    print(c)
    if '--push' in sys.argv:
        print(git(repo, 'push', 'origin', '%s:refs/heads/main' % c).decode())

if __name__ == '__main__':
    main()
