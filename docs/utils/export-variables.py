#!/usr/bin/env python3
"""
Codebook HTML BRFSS -> dictionnaire des variables en Markdown (pour une IA).

    python docs/utils/export-variables.py docs/dataset/USCODE24_LLCP_082125.HTML
    # -> docs/dataset/USCODE24_LLCP_082125-variables.md
"""
import html
import re
import sys
from collections import Counter
from pathlib import Path

src = Path(sys.argv[1])
dst = src.with_name(src.stem + "-variables.md")
page = src.read_text(encoding="utf-8", errors="replace")


def clean(fragment: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", fragment)
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).replace("\xa0", " ").replace("�", " ")
    return re.sub(r"[ \t]+", " ", text).strip()


variables = []
# Un tableau par variable : un en-tête "linecontent" puis des lignes de 5 cellules.
for table in re.findall(r"<table class=\"table\".*?</table>", page, re.S):
    head = re.search(r'class="[^"]*linecontent[^"]*"[^>]*>(.*?)</td>', table, re.S)
    if not head:
        continue
    info, key = {}, None
    for line in clean(head.group(1)).split("\n"):
        m = re.match(r"([A-Za-z ]+):\s*(.*)", line)
        if m and len(m.group(1)) < 30:
            key = m.group(1).strip()
            info[key] = m.group(2).strip()
        elif key:  # suite d'un champ sur plusieurs lignes
            info[key] = (info[key] + " " + line.strip()).strip()
    if "SAS Variable Name" not in info:
        continue
    body = table.split("</thead>", 1)[-1]
    rows = [
        [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        for tr in re.findall(r"<tr>(.*?)</tr>", body, re.S)
    ]
    info["values"] = [r for r in rows if len(r) == 5]
    variables.append(info)

sections = Counter(v.get("Section Name", "?") for v in variables)
out = [
    f"# Dictionnaire des variables ({len(variables)} variables)",
    "",
    f"Source : `{src.name}`. Pour chaque variable : intitulé, section, question posée, "
    "codes possibles avec leur signification et leur fréquence (effectif, %, % pondéré).",
    "",
    "## Sections",
    "",
    "| Section | Variables |",
    "|---|---|",
    *[f"| {s} | {n} |" for s, n in sections.items()],
    "",
]

current_section = None
for v in variables:
    section = v.get("Section Name", "?")
    if section != current_section:
        out += [f"## Section : {section}", ""]
        current_section = section
    out += [f"### {v['SAS Variable Name']} — {v.get('Label', '')}", ""]
    for k in ("Type of Variable", "Core Section Number", "Module Number", "Question Number",
              "Column", "Question Prologue", "Question", "Notes", "Calculated Variable", "Description"):
        if v.get(k):
            out.append(f"- **{k}** : {v[k]}")
    extra = [k for k in v if k not in {"values", "SAS Variable Name", "Label", "Section Name", "Type of Variable",
             "Core Section Number", "Module Number", "Question Number", "Column", "Question Prologue",
             "Question", "Notes", "Calculated Variable", "Description"} and v[k]]
    out += [f"- **{k}** : {v[k]}" for k in extra]
    if v["values"]:
        out += ["", "| Valeur | Signification | Effectif | % | % pondéré |", "|---|---|---|---|---|"]
        out += ["| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in r) + " |" for r in v["values"]]
    out.append("")

dst.write_text("\n".join(out), encoding="utf-8")
print(f"{len(variables)} variables, {len(sections)} sections -> {dst}")
