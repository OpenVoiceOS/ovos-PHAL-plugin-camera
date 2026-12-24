#!/usr/bin/env python3
"""Compare the tables and config blocks of README.md and docs/ with the source.

Reads the plugin source as an AST and pyproject.toml as data. It imports only
the standard library and runs no code of the package.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "ovos_PHAL_plugin_camera" / "__init__.py"
# read by the PHAL service and by ovos-plugin-manager, not by this repository
EXTERNAL_KEYS = {"enabled": "true"}

errors = []


def compare(what, documented, actual):
    print(f"compared {what}: {actual}")
    if documented != actual:
        errors.append(f"{what}\n  documented: {documented}\n  source:     {actual}")


def read_source():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    keys, received, sent, fields, routes, hosts, handlers = {}, set(), set(), set(), [], [], {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = ast.unparse(node.func)
        first = node.args[0].value if node.args and isinstance(node.args[0], ast.Constant) else None
        if func == "self.config.get":
            default = node.args[1].value if len(node.args) > 1 else None
            # a key with no default reads as None, which the code treats as false
            keys[first] = json.dumps(False if default is None else default)
        elif func == "self.bus.on":
            received.add(first)
            handlers[node.args[1].attr] = first
        elif func in ("Message", "message.reply"):
            sent.add(first)
        elif func == "app.route":
            routes.append(first)
        elif func == "app.run":
            hosts += [k.value.value for k in node.keywords if k.arg == "host"]
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef) or node.name not in handlers:
            continue
        for call in ast.walk(node):
            if isinstance(call, ast.Call) and ast.unparse(call.func) == "message.response":
                sent.add(handlers[node.name] + ".response")
                fields.update(k.value for k in call.args[0].keys)
    return keys, received, sent, fields, routes[0], hosts[0]


def table(page, header):
    """Rows of the table whose first header cell is `header`, as lists of cells."""
    lines = (ROOT / page).read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.startswith(f"| {header} |"):
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                rows.append([c.strip().strip("`") for c in row.strip("|").split("|")])
            return rows
    errors.append(f"{page}: no table with the header '{header}'")
    return []


def json_blocks(page):
    text = (ROOT / page).read_text(encoding="utf-8")
    return [json.loads(b) for b in re.findall(r"^```json\n(.*?)^```", text, re.S | re.M)]


def main():
    keys, received, sent, fields, route, host = read_source()
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    [plugin] = project["entry-points"]["opm.phal"]
    all_keys = {**EXTERNAL_KEYS, **keys}

    for page in ("README.md", "docs/configuration.md"):
        rows = table(page, "Key")
        compare(f"{page} keys and defaults", {r[0]: r[1] for r in rows}, all_keys)
        for block in json_blocks(page):
            [(name, section)] = block["PHAL"].items()
            compare(f"{page} section name", name, plugin)
            compare(f"{page} keys in the config block",
                    sorted(set(section) - set(all_keys)), [])
            if page == "README.md":
                compare(f"{page} values in the config block",
                        {k: json.dumps(v) for k, v in section.items()}, keys)

    page = "docs/bus-messages.md"
    compare("received messages",
            sorted(r[0] for r in table(page, "Message the plugin receives")), sorted(received))
    compare("sent messages",
            sorted(r[0] for r in table(page, "Message the plugin sends")), sorted(sent))
    compare("reply fields", sorted(r[0] for r in table(page, "Reply field")), sorted(fields))

    text = (ROOT / "docs/configuration.md").read_text(encoding="utf-8")
    url = f"http://<device address>:{keys['mjpeg_port']}{route}"
    compare("stream URL", url if url in text else None, url)
    compare("listen address", host if f"(`{host}`)" in text else None, host)

    marker = next(d for d in project["dependencies"] if d.startswith("picamera2"))
    machines = re.findall(r"platform_machine == '(\w+)'", marker)
    text = (ROOT / "docs/raspberry-pi.md").read_text(encoding="utf-8")
    compare("picamera2 processors",
            [m for m in machines if f"`{m}`" in text], machines)

    text = (ROOT / "docs/index.md").read_text(encoding="utf-8")
    compare("pages in the index",
            sorted(re.findall(r"^\| \[[^\]]+\]\(([\w-]+\.md)\)", text, re.M)),
            sorted(p.name for p in (ROOT / "docs").glob("*.md") if p.name != "index.md"))

    for error in errors:
        print(f"DIFF {error}")
    print(f"{len(errors)} difference(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
