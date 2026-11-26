import os
import re

secret_patterns = [
    re.compile(r'(?i)api[_-]?key\s*[:=]\s*[\'"][a-zA-Z0-9_\-]{16,}[\'"]'),
    re.compile(r'(?i)secret\s*[:=]\s*[\'"][a-zA-Z0-9_\-]{16,}[\'"]'),
    re.compile(r'(?i)bearer\s+[a-zA-Z0-9_\-]{20,}'),
    re.compile(r'ghp_[a-zA-Z0-9]{36}'),
    re.compile(r'AKIA[0-9A-Z]{16}')
]

found = []
for root, dirs, files in os.walk('.'):
    norm_root = root.replace('\\', '/')
    if any(x in norm_root for x in ['node_modules', '.git', 'output', 'dataset', 'venv', '__pycache__', 'frontend/dist']):
        continue
    for f in files:
        if f.endswith(('.py', '.json', '.env', '.yaml', '.yml', '.js', '.jsx', '.sh')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fh:
                    for idx, line in enumerate(fh, 1):
                        for sp in secret_patterns:
                            if sp.search(line):
                                found.append((p, idx, line.strip()[:80]))
            except Exception:
                pass

print('=== SECRET SCAN FINDINGS ===')
for fpath, line_no, content in found:
    print(f'{fpath}:{line_no} -> {content}')
if not found:
    print('No hardcoded secrets found!')
