#!/usr/bin/env python3
"""Genera dist/coolify-es.js a partir de translations/es.json y src/overlay.js.

Uso:  python3 src/build.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PH = re.compile(r"\{(\d+)\}")
# Palabras que sí se pueden traducir con un número delante («5 minutes»).
UNIT_WORDS = {"seconds", "minutes", "hours", "days", "weeks", "months", "years",
              "variables", "resources", "requests", "responses", "domains"}


def ws(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    src = json.load(open(os.path.join(ROOT, "translations", "es.json"), encoding="utf-8"))
    exact, pats = {}, []
    for en, es in src.items():
        en, es = ws(en), ws(es)
        if not en or not es or en == es:
            continue
        if not PH.search(en):
            exact[en] = es
            continue
        # Frases con datos variables ({0}, {1}...): se convierten en expresiones regulares.
        nums = PH.findall(en)
        if len(re.sub(r"[^A-Za-z]", "", PH.sub("", en))) < 4:
            continue  # demasiado genérica, podría traducir lo que no debe
        parts = PH.split(en)
        words = re.findall(r"[A-Za-z']+", PH.sub(" ", en))
        if len(nums) == 1 and len(words) == 1 and words[0].lower() not in UNIT_WORDS:
            continue  # «{0} token», «Open {0}»…: demasiado ambiguo
        rx = "".join(re.escape(p) if k % 2 == 0 else "(.+?)" for k, p in enumerate(parts))
        if len(set(nums)) == len(nums):
            idx = {n: k + 1 for k, n in enumerate(nums)}
            es_t = PH.sub(lambda m: "$" + str(idx.get(m.group(1), 1)), es)
        else:
            cnt = iter(range(1, 100))
            es_t = PH.sub(lambda m: "$" + str(next(cnt, 1)), es)
        lit = max(parts[::2], key=len)
        pats.append([rx.replace("\\ ", " "), es_t, lit])
    pats.sort(key=lambda p: -len(p[0]))
    # Palabras sueltas que solo se traducen dentro de una frase con variables
    # (por ejemplo «Sort by {0}»), nunca solas, para no tocar datos del usuario.
    frag = json.load(open(os.path.join(ROOT, "translations", "es-fragmentos.json"), encoding="utf-8"))
    data = json.dumps({"e": exact, "p": pats, "s": frag}, ensure_ascii=False, separators=(",", ":"))
    js = open(os.path.join(ROOT, "src", "overlay.js"), encoding="utf-8").read()
    out = js.replace("/*DATA*/null", data)
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    open(os.path.join(ROOT, "dist", "coolify-es.js"), "w", encoding="utf-8").write(out)
    print(f"dist/coolify-es.js: {len(exact)} frases fijas, {len(pats)} frases con variables")


if __name__ == "__main__":
    main()
