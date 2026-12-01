"""Make a local, image-free snapshot of the five requested output directories."""
from datetime import datetime
from pathlib import Path
import csv
import hashlib
import json
import re
import zipfile
from revision_data import ROOT

DIRECTORIES = ('code', 'results', 'reports', 'logs', 'runs')
ALLOWED = {'.py', '.md', '.json', '.jsonl', '.csv', '.npz', '.png', '.log', '.txt', '.vbs', '.ps1', '.cmd'}
FIGURES = {'reports/B2_operating_points.png', 'reports/B4_distributions.png'}
TOKEN = re.compile(rb'(?:hf_[A-Za-z0-9]{22,}|github_pat_[A-Za-z0-9_]{35,}|gh[pousr]_[A-Za-z0-9]{36,}|sk-[A-Za-z0-9_-]{30,}|AKIA[0-9A-Z]{16})')

def verify_source():
    source = ROOT / 'source'
    release = 'GROVE/03_release/GROVE_github_repo_final_2026-11-11/'
    with (source / 'GROVE/_ARCHIVE_INFO/FILE_MANIFEST.csv').open(encoding='utf-8-sig') as manifest:
        rows = [r for r in csv.DictReader(manifest) if r['archive_path'].startswith(release)]
    assert len(rows) == 405
    for row in rows:
        with (source / row['archive_path']).open('rb') as src:
            if hashlib.file_digest(src, 'sha256').hexdigest() != row['sha256_or_crc32']:
                raise ValueError('Source content differs from manifest: ' + row['archive_path'])

def package():
    verify_source()
    assert json.loads((ROOT/'results/acceptance.json').read_bytes())['passed']
    dest = ROOT / 'GROVE_revision_results.zip'
    if dest.exists():
        with zipfile.ZipFile(dest) as previous:
            if not previous.comment.startswith(b'GROVE revision evidence'):
                raise ValueError('Unrecognized existing archive left in place')
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    stage = ROOT / 'private' / ('package-' + stamp + '.zip')
    paths = []
    for dirname in DIRECTORIES:
        for path in sorted((ROOT/dirname).rglob('*')):
            if not path.is_file() or path.is_symlink() or '__pycache__' in path.parts or path.name.endswith('.tmp'):
                continue
            relative = path.relative_to(ROOT).as_posix()
            if path.suffix.lower() not in ALLOWED or (path.suffix == '.png' and relative not in FIGURES):
                raise ValueError('Unreviewed artifact: ' + relative)
            paths.append((path, relative))
    with zipfile.ZipFile(stage, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=4) as archive:
        for path, relative in paths:
            data = path.read_bytes()
            if path.suffix == '.jsonl' and data and not data.endswith(b'\n'):
                # The inference worker flushes after each image. Snapshot complete lines only.
                data = data[:data.rfind(b'\n') + 1]
            if path.suffix == '.json':
                json.loads(data)
            if path.suffix in {'.json', '.jsonl', '.log', '.md', '.csv', '.txt'}:
                if TOKEN.search(data) or any(marker in data for marker in (b'data:image/', b'/9j/4A', b'-----BEGIN PRIVATE KEY-----', b'-----BEGIN OPENSSH PRIVATE KEY-----')):
                    raise ValueError('Review private material in ' + relative)
                if path.suffix == '.jsonl':
                    for line in data.splitlines():
                        if line:
                            json.loads(line)
            archive.writestr(relative, data)
        archive.comment = b'GROVE revision evidence. See reports/REVISION_RESULTS.md for completion status.'
    with zipfile.ZipFile(stage) as archive:
        names = archive.namelist()
        assert archive.testzip() is None and len(set(names)) == len(paths)
        assert {x.split('/', 1)[0] for x in names} == set(DIRECTORIES)
    if dest.exists():
        previous = ROOT / '_to_delete' / ('GROVE_revision_results-before-' + stamp + '.zip')
        # Preserve the prior file and install the validated snapshot atomically.
        previous.hardlink_to(dest)
        print('Previous snapshot preserved at', previous.relative_to(ROOT))
    stage.replace(dest)
    print('Verified release files', 405, 'archive entries', len(paths), 'bytes', dest.stat().st_size)
if __name__ == '__main__':
    package()
