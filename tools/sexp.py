"""Minimaler S-Ausdruck-Parser/Schreiber für KiCad-Dateien."""
import re
TOK = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))')
class Sym(str):
    pass
def parse(text):
    pos, stack, cur = 0, [], []
    n = len(text)
    while pos < n:
        m = TOK.match(text, pos)
        if not m:
            if text[pos:].strip() == "": break
            raise ValueError("Parsefehler bei %d" % pos)
        pos = m.end()
        if m.group(1): stack.append(cur); cur = []
        elif m.group(2): done = cur; cur = stack.pop(); cur.append(done)
        elif m.group(3) is not None: cur.append(m.group(3)[1:-1].replace('\\"', '"').replace('\\\\', '\\'))
        elif m.group(4) is not None: cur.append(Sym(m.group(4)))
    return cur[0] if len(cur) == 1 else cur
def q(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'
def dump(x, ind=0):
    if isinstance(x, list):
        if not x: return "()"
        simple = all(not isinstance(e, list) for e in x)
        if simple: return "(" + " ".join(dump(e) for e in x) + ")"
        out = "(" + dump(x[0])
        for e in x[1:]:
            out += ("\n" + "  " * (ind + 1) + dump(e, ind + 1)) if isinstance(e, list) else " " + dump(e)
        return out + ")"
    if isinstance(x, Sym): return str(x)
    if isinstance(x, bool): return "yes" if x else "no"
    if isinstance(x, (int, float)):
        return ("%.4f" % x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)
    return q(x)
def find(x, key):
    return [e for e in x if isinstance(e, list) and e and e[0] == key]
def find1(x, key):
    r = find(x, key); return r[0] if r else None
