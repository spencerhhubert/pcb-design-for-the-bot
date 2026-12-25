import json
import re
import uuid

NAMESPACE = uuid.UUID('5f1d0f8e-3c7a-4d2b-9a61-0e8b6f2c4a19')
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+')


def getUuid(value):
    return str(uuid.uuid5(NAMESPACE, str(value)))


def quote(value):
    return json.dumps(str(value))


def atom(value):
    return json.loads(value) if isinstance(value, str) and value.startswith('"') else value


def parse(text):
    stack, root = [], None
    for token in TOKEN.findall(text):
        if token == '(':
            node = []
            if stack:
                stack[-1].append(node)
            else:
                root = node
            stack.append(node)
        elif token == ')':
            stack.pop()
        else:
            stack[-1].append(token)
    return root


def write(node, indent=0):
    if not isinstance(node, list):
        return node
    pad = '\t' * indent
    if all(not isinstance(item, list) for item in node) or len(writeFlat(node)) < 90:
        return pad + writeFlat(node)
    head = [item for item in node if not isinstance(item, list)]
    lines = [pad + '(' + ' '.join(head)]
    for item in node:
        if isinstance(item, list):
            lines.append(write(item, indent + 1))
    lines.append(pad + ')')
    return '\n'.join(lines)


def writeFlat(node):
    if not isinstance(node, list):
        return node
    return '(' + ' '.join(writeFlat(item) for item in node) + ')'


def children(node, name):
    return [item for item in node if isinstance(item, list) and item and item[0] == name]


def child(node, name):
    found = children(node, name)
    return found[0] if found else None


def setChild(node, name, values):
    existing = child(node, name)
    if existing is not None:
        existing[:] = [name] + values
    else:
        node.append([name] + values)


def number(value):
    text = f'{value:.6f}'.rstrip('0').rstrip('.')
    return '0' if text in ('-0', '') else text
