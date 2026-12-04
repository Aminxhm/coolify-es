import re, os, json, sys, html
ROOT = sys.argv[1]
OUT = sys.argv[2]
strings = {}

def add(s, src):
    s = html.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    if not s or len(s) < 2:
        return
    if not re.search(r'[A-Za-z]{2}', s):
        return
    # skip code-ish
    if re.search(r'[\$;{}]|=>|::|\(\)|^\w+\.\w+$|^[a-z0-9_\-\.]+$|^https?://|^[#\.\/]', s):
        # allow placeholders like {0}
        if not re.fullmatch(r'[^\$;]*', s.replace('{0}', '').replace('{1}', '').replace('{2}', '')) or re.search(r'[;\$]|=>|::', s):
            return
        if re.search(r'^[a-z0-9_\-\.]+$|^https?://|^[#\.\/]', s):
            return
    if re.fullmatch(r'[A-Z0-9_]+', s):  # ENV_VARS
        return
    strings.setdefault(s, set()).add(src)

ATTRS = r'(?:label|helper|placeholder|title|description|buttonTitle|confirmationText|confirmationLabel|shortConfirmationLabel|submitButtonText|aria-label|tooltip|subtitle|buttonText|emptyText|empty|heading|hint|message|content|text|step1ButtonText|step2ButtonText|step3ButtonText|alt|header|warning|info|badge|loadingText|actionText|confirmText|cancelText|value)'

def tpl(s):
    # replace blade echoes with placeholders
    i = 0
    def rep(m):
        nonlocal i
        r = '{%d}' % i; i += 1; return r
    return re.sub(r'\{\{.*?\}\}|\{!!.*?!!\}', rep, s, flags=re.S)

for dp, dn, fn in os.walk(os.path.join(ROOT, 'resources/views')):
    for f in fn:
        if not f.endswith('.blade.php'): continue
        p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT)
        t = open(p, encoding='utf-8', errors='ignore').read()
        t = re.sub(r'\{\{--.*?--\}\}', '', t, flags=re.S)
        t = re.sub(r'@php.*?@endphp', '', t, flags=re.S)
        t = re.sub(r'<script\b.*?</script>', '', t, flags=re.S)
        t = re.sub(r'<style\b.*?</style>', '', t, flags=re.S)
        t = re.sub(r'<svg\b.*?</svg>', '', t, flags=re.S)
        # literal strings inside echoes
        for m in re.finditer(r'\{\{(.*?)\}\}', t, flags=re.S):
            for q in re.finditer(r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"", m.group(1)):
                v = (q.group(1) or q.group(2) or '').replace("\\'", "'")
                if re.match(r'[A-Z]', v) and ' ' in v or re.fullmatch(r'[A-Z][a-z]+', v or ''):
                    add(v, rel)
        # static attributes
        for m in re.finditer(r'(?<![:\w\-])' + ATTRS + r'\s*=\s*"([^"]*)"', t):
            v = m.group(1)
            if '{{' in v: v = tpl(v)
            for part in re.split(r'<[^>]+>', v):
                add(part, rel)
        for m in re.finditer(r'(?<![:\w\-])' + ATTRS + r"\s*=\s*'([^']*)'", t):
            for part in re.split(r'<[^>]+>', m.group(1)):
                add(part, rel)
        # bound attributes containing string literals e.g. :actions="['a','b']"
        for m in re.finditer(r':(?:actions|checkboxes|label|helper|title|placeholder|buttonTitle|description|confirmationText)\s*=\s*"([^"]*)"', t):
            for q in re.finditer(r"'((?:[^'\\]|\\.)*)'", m.group(1)):
                v = q.group(1)
                if re.match(r'[A-Z]', v):
                    for part in re.split(r'<[^>]+>', v): add(part, rel)
        # text nodes: strip tags
        body = re.sub(r'<[^>]*>', '\n<TAG>\n', t)
        for seg in body.split('<TAG>'):
            lines = []
            for ln in seg.split('\n'):
                s = ln.strip()
                if not s: continue
                if re.match(r'@\w+', s) and not re.match(r'@(?:lang|choice)', s):
                    # directive line; keep text after a closing paren if any? skip
                    continue
                lines.append(s)
            txt = ' '.join(lines)
            if not txt: continue
            # inline directives within text
            if re.search(r'@(if|else|endif|foreach|endforeach|isset|endisset|can|endcan)\b', txt):
                for piece in re.split(r'@\w+(?:\s*\((?:[^()]|\([^()]*\))*\))?', txt):
                    add(tpl(piece), rel)
            else:
                add(tpl(txt), rel)

# PHP: dispatch messages, exceptions, notifications
for sub in ['app', 'bootstrap/helpers']:
    for dp, dn, fn in os.walk(os.path.join(ROOT, sub)):
        for f in fn:
            if not f.endswith('.php'): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT)
            t = open(p, encoding='utf-8', errors='ignore').read()
            pats = [r"dispatch\(\s*'(?:success|error|info|warning)'\s*,\s*(['\"])(.*?)(?<!\\)\1",
                    r"Exception\(\s*(['\"])(.*?)(?<!\\)\1",
                    r"->(?:title|description|helper|label|placeholder)\(\s*(['\"])(.*?)(?<!\\)\1"]
            for pat in pats:
                for m in re.finditer(pat, t, flags=re.S):
                    v = m.group(2)
                    v = re.sub(r'\{?\$[\w\->\[\]\'\(\)]+\}?', '{0}', v) if m.group(1) == '"' else v
                    if "'." in v or ".'" in v: continue
                    for part in re.split(r'<[^>]+>', v): add(part, rel)

out = {k: sorted(v)[:3] for k, v in sorted(strings.items())}
json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=0)
print(len(out))
