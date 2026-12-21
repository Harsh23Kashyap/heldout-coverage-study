"""Re-read every claims.json evidence pointer and compare it with the claim's display values.

For each pointer: the file must exist and the JSON pointer must resolve. When the pointer lands on a
number or on an interval object (mean, lo, hi or rho, lo, hi), the number or centre, rounded to the
decimals used in the claim, must appear in display_values; if either bound appears as a decimal,
both must. Every display value must also appear in the claim text. Exit 1 on any problem.
"""
import json
import os
import sys


def resolve(doc, pointer):
    for part in pointer.strip("/").split("/") if pointer.strip("/") else []:
        part = part.replace("~1", "/").replace("~0", "~")
        doc = doc[int(part)] if isinstance(doc, list) else doc[part]
    return doc


def shown(value, displays):
    for d in displays:
        try:
            x = float(d.replace(",", ""))
        except ValueError:
            continue
        decimals = len(d.split(".")[1]) if "." in d else 0
        if abs(round(value, decimals) - x) < 1e-9 or abs(value - x) <= 0.5 * 10 ** -decimals + 1e-9:
            return True
    return False


def main(pkg):
    claims = json.load(open(os.path.join(pkg, "claims.json")))["claims"]
    problems, leaves = [], 0
    for c in claims:
        for d in c.get("display_values", []):
            if d not in c["text"]:
                problems.append(f"{c['id']}: display value {d} not in text")
        for ev in c["evidence"]:
            path, _, pointer = ev.partition("#")
            full = os.path.join(pkg, path)
            if not os.path.exists(full):
                problems.append(f"{c['id']}: missing file {path}")
                continue
            if not pointer:
                continue
            try:
                node = resolve(json.load(open(full)), pointer)
            except (KeyError, IndexError, ValueError, TypeError) as e:
                problems.append(f"{c['id']}: pointer {ev} does not resolve ({e!r})")
                continue
            values = []
            displays = c.get("display_values", [])
            if isinstance(node, (int, float)) and not isinstance(node, bool):
                values = [node]
            elif isinstance(node, dict):
                centre = "rho" if "rho" in node else "mean"
                if centre in node and "lo" in node and "hi" in node:
                    values = [node[centre]]
                    decimal_displays = [d for d in displays if "." in d]
                    if shown(node["lo"], decimal_displays) or shown(node["hi"], decimal_displays):
                        values += [node["lo"], node["hi"]]
            for v in values:
                leaves += 1
                if not shown(v, c.get("display_values", [])):
                    problems.append(f"{c['id']}: {ev} value {v} not among display values")
    print(f"claims {len(claims)}, numeric leaves compared {leaves}, problems {len(problems)}")
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
