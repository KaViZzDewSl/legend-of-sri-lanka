# small helper: exact, once-only text edits
import io
def ed(p, L):
    s = io.open(p, encoding='utf8', newline='').read()
    for x in L:
        a, b = x[0], x[1]; n = x[2] if len(x) > 2 else 1
        assert s.count(a) == n, (p, s.count(a), a[:90])
        s = s.replace(a, b)
    io.open(p, 'w', encoding='utf8', newline='').write(s)
def cut(p, a, z, b):  # replace from a up to (not including) z
    s = io.open(p, encoding='utf8', newline='').read(); i = s.index(a); assert s.count(a) == 1, a; j = s.index(z, i + len(a))
    io.open(p, 'w', encoding='utf8', newline='').write(s[:i] + b + s[j:])
