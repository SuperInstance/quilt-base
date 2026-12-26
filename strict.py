import yaml, sys

class Strict(yaml.SafeLoader):
    pass

def no_dup(loader, node, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            print("  DUPLICATE KEY:", key, "at line", key_node.start_mark.line + 1)
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping

Strict.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, no_dup)

P = "/home/proart/projects/qb/.github/workflows/build.yml"
src = open(P, encoding="utf-8").read()

try:
    yaml.load(src, Loader=Strict)
    print("  no duplicate keys")
except Exception as e:
    print("  PARSE ERROR:", type(e).__name__, e)

print()
print("  tabs in the file:", src.count("\t"))
for i, line in enumerate(src.splitlines(), 1):
    if "\t" in line:
        print("    line", i, repr(line[:90]))
print("  trailing whitespace lines:",
      sum(1 for l in src.splitlines() if l != l.rstrip()))
for i, l in enumerate(src.splitlines(), 1):
    if l != l.rstrip():
        print("    line", i, repr(l[-40:]))
print("  CRLF present:", "\r\n" in src)
print("  ends with newline:", src.endswith("\n"))
