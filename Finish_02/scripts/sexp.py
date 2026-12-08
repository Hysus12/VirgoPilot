"""Minimal, lossless-enough KiCad s-expression reader/writer."""

BS = chr(92)
QT = '"'


class Sym(str):
    """Bare atom (unquoted)."""
    __slots__ = ()


def parse(text):
    n = len(text)
    i = 0
    stack = []
    root = []
    cur = root
    while i < n:
        c = text[i]
        if c == '(':
            new = []
            cur.append(new)
            stack.append(cur)
            cur = new
            i += 1
        elif c == ')':
            cur = stack.pop()
            i += 1
        elif c == QT:
            j = i + 1
            buf = []
            while j < n:
                if text[j] == BS:
                    buf.append(text[j + 1])
                    j += 2
                elif text[j] == QT:
                    break
                else:
                    buf.append(text[j])
                    j += 1
            cur.append(''.join(buf))  # plain str == quoted string
            i = j + 1
        elif c in ' \t\r\n':
            i += 1
        else:
            j = i
            while j < n and text[j] not in ' \t\r\n()' + QT:
                j += 1
            cur.append(Sym(text[i:j]))
            i = j
    return root[0]


def esc(s):
    return s.replace(BS, BS + BS).replace(QT, BS + QT)


def dump(node):
    out = []
    _dump(node, out)
    return ''.join(out)


def _dump(node, out):
    if isinstance(node, list):
        out.append('(')
        for k, ch in enumerate(node):
            if k:
                out.append(' ')
            _dump(ch, out)
        out.append(')')
    elif isinstance(node, Sym):
        out.append(str(node))
    else:
        out.append(QT + esc(node) + QT)


def tag(node):
    if isinstance(node, list) and node and isinstance(node[0], Sym):
        return str(node[0])
    return None


def children(node, name):
    return [c for c in node if isinstance(c, list) and tag(c) == name]


def child(node, name):
    for c in node:
        if isinstance(c, list) and tag(c) == name:
            return c
    return None


def val(node, name, idx=1, default=None):
    c = child(node, name)
    if c is None or len(c) <= idx:
        return default
    return c[idx]


def fmt(x):
    """KiCad-ish float formatting."""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    if s in ('', '-0'):
        return '0'
    return s
