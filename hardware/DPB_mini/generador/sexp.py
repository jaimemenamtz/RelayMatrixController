import re

TOK = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)')


class Q(str):
    """A quoted string atom."""


def parse(text):
    pos = 0
    stack = [[]]
    n = len(text)
    while pos < n:
        m = TOK.match(text, pos)
        if not m:
            break
        tok = m.group(1)
        pos = m.end()
        if tok == '(':
            stack.append([])
        elif tok == ')':
            node = stack.pop()
            stack[-1].append(node)
        elif tok.startswith('"'):
            stack[-1].append(Q(tok[1:-1].replace('\\"', '"').replace('\\\\', '\\')))
        else:
            stack[-1].append(tok)
    return stack[0]


def dump(node, ind=0):
    if isinstance(node, list):
        simple = all(not isinstance(c, list) for c in node)
        if simple:
            return '(' + ' '.join(dump(c) for c in node) + ')'
        out = '('
        first = True
        for c in node:
            if isinstance(c, list):
                out += '\n' + '  ' * (ind + 1) + dump(c, ind + 1)
            else:
                out += ('' if first else ' ') + dump(c)
            first = False
        return out + ')'
    if isinstance(node, Q):
        return '"' + node.replace('\\', '\\\\').replace('"', '\\"') + '"'
    return str(node)


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def lib_symbol(libfile, name):
    tree = parse(open(libfile).read())[0]
    syms = {c[1]: c for c in find(tree, 'symbol')}
    s = syms[name]
    ext = find(s, 'extends')
    if ext:
        parent = syms[ext[0][1]]
        pname = parent[1]
        newsym = ['symbol', Q(name)]
        props = find(s, 'property')
        for c in parent[2:]:
            if isinstance(c, list) and c[0] == 'property':
                continue
            if isinstance(c, list) and c[0] == 'symbol':
                c = [c[0], Q(c[1].replace(pname, name, 1))] + c[2:]
                newsym.append(c)
                continue
            if isinstance(c, list):
                newsym.append(c)
            else:
                newsym.append(c)
        # put properties right after flags
        idx = next(i for i, c in enumerate(newsym) if isinstance(c, list) and c[0] == 'symbol')
        newsym[idx:idx] = props
        s = newsym
    return s


def pins_of(sym):
    """return list of dicts: number, name, x, y, angle, unit, type"""
    out = []
    for sub in find(sym, 'symbol'):
        m = re.match(r'.*_(\d+)_(\d+)$', sub[1])
        unit = int(m.group(1))
        for p in find(sub, 'pin'):
            at = find(p, 'at')[0]
            out.append(dict(type=p[1], number=str(find(p, 'number')[0][1]),
                            name=str(find(p, 'name')[0][1]), x=float(at[1]), y=float(at[2]),
                            angle=int(float(at[3])) if len(at) > 3 else 0, unit=unit,
                            hidden='hide' in p))
    return out
