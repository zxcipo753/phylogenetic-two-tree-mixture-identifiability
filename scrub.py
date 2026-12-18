"""Check the rendered paper, final TeX diagnostics and release metadata."""

import hashlib
import json
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parent
AUTHORS = [('Peiwei', 'Wu', '0009-0008-3096-1669'), ('Qian', 'Peng', '0009-0009-2486-2485')]
EMAIL = 'qianpeng@student.unimelb.edu.au'
DISCLOSURE = 'c48704eab78af38b950911f68af05a1ed95f6fb62caa76a1a5bfd812fd2bfa92'


def require(condition, message):
    if not condition:
        raise SystemExit('Scrub failed: ' + message)


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def rendered_text():
    if shutil.which('pdftotext'):
        command = ['pdftotext', '-layout', '-enc', 'UTF-8', 'main.pdf', '-']
    elif shutil.which('swift'):
        command = ['swift', '-e', '''
import PDFKit
let paper = PDFDocument(url: URL(fileURLWithPath: "main.pdf"))!
for index in 0..<paper.pageCount { print(paper.page(at: index)!.string!) }
''']
    else:
        raise SystemExit('PDF text extraction needs pdftotext or macOS Swift with PDFKit')
    raw = subprocess.check_output(command, cwd=ROOT).decode('utf-8')
    text = unicodedata.normalize('NFKC', raw)
    return ' '.join(re.sub(r'(?<=\w)-\s*\n\s*(?=[a-z])', '', text).split())


def check_build():
    log = read('main.log')
    diagnostics = re.findall(r'^.*(?:\bWarning\b|\bError\b|Overfull|Underfull|Missing character|^!).*$',
                             log, flags=re.MULTILINE)
    require(not diagnostics, '\n'.join(diagnostics))
    require('Output written on main.' in log, 'no completed TeX pass')
    print('TeX: 0 errors, 0 warnings, 0 overfull boxes, 0 underfull boxes')


def check_paper(title):
    source = read('main.tex')
    require(r'\author{Peiwei Wu \and Qian Peng}' in source, 'author order')
    require(r'\date{December 18, 2026}' in source, 'date')
    tex = '\n'.join(path.read_text(encoding='utf-8') for path in ROOT.glob('*.tex'))
    require(tex.count(r'\footnote') == 1 and tex.count(EMAIL) == 1, 'single correspondence note')
    body = rendered_text()
    require(body.startswith(title + ' Peiwei Wu Qian Peng December 18, 2026 Abstract'),
            'rendered title, byline or date')
    require(body.count('@') == 1 and 'Corresponding author: Qian Peng, ' + EMAIL in body,
            'rendered correspondence')
    excluded = (r'\borcid\b|\d{4}-\d{4}-\d{4}-\d{3}[\dX]|\baffiliat\w*|\b(?:university|faculty|'
                r'department|institute)\b|\b(?:v|version\s+)\d+\.\d+|\b1\.0\.0\b|'
                r'\b(?:TODO|FIXME|TBD)\b|\?\?')
    for content in (tex, body):
        found = re.search(excluded, content, re.IGNORECASE)
        require(not found, 'unexpected text: ' + (found.group() if found else ''))
        require(content.count('Peiwei Wu and Qian Peng conceived') == 1, 'disclosure count')
        start = content.index('Peiwei Wu and Qian Peng conceived')
        stop = content.index('manuscript drafting.', start) + len('manuscript drafting.')
        compact = ''.join(content[start:stop].split()).encode('utf-8')
        require(hashlib.sha256(compact).hexdigest() == DISCLOSURE, 'two-sentence disclosure changed')
    require('manuscript drafting. References' in body, 'unexpected disclosure suffix')
    require('Proposition* 25' in body and 'arXiv:0909.1854' in body and 'APRS' in body,
            'repeated-quartet attribution')
    print('PDF and TeX: bare ordered byline, single email, date, disclosure, exclusions and APRS passed')


def check_metadata():
    record = json.loads(read('.zenodo.json'))
    cff = read('CITATION.cff')
    readme = read('README.md')
    require(record['version'] == 'v1.0.0' and record['publication_date'] == '2026-12-18',
            'release version or date')
    require(len(record['creators']) == len(AUTHORS), 'creator count')
    for creator, (given, family, identifier) in zip(record['creators'], AUTHORS):
        require(creator['name'] == f'{family}, {given}' and creator['orcid'] == identifier
                and creator['affiliations'] == [], 'creator record for ' + family)
        require(f'given-names: {given}\n    family-names: {family}\n    orcid: "https://orcid.org/{identifier}"'
                in cff and f'{given} {family} — ORCID [{identifier}]' in readme, 'identity for ' + family)
    for content in (cff, readme):
        require(all(value in content for value in (record['title'], record['version'], EMAIL,
                                                    'affiliations: []')), 'metadata mismatch')
        require(content.index(AUTHORS[0][2]) < content.index(AUTHORS[1][2]), 'metadata ordering')
    print('Metadata: title, author order, identifiers, contact, empty lists and release match')
    return record['title']


if __name__ == '__main__':
    check_build()
    check_paper(check_metadata())
    print('Scrub passed.')
