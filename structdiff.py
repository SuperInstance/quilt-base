import subprocess, yaml, json, os

main = subprocess.run(["git", "show", "origin/main:.github/workflows/build.yml"],
                      cwd="/home/proart/projects/qb", capture_output=True, text=True).stdout
mine = open("/home/proart/projects/qb/.github/workflows/build.yml", encoding="utf-8").read()

a = yaml.safe_load(main)
b = yaml.safe_load(mine)

def walk(node, path=""):
    """every (path, key) in a parsed yaml"""
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            out.append((path + "/" + str(k), type(v).__name__))
            out += walk(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            out += walk(v, path + "[%d]" % i)
    return out

ka = set(p for p, t in walk(a))
kb = set(p for p, t in walk(b))

print("only in main:")
for p in sorted(ka - kb):
    print("   ", p)
print("only in mine:")
for p in sorted(kb - ka):
    print("   ", p)

# type differences on shared paths
ta = dict(walk(a))
tb = dict(walk(b))
print("type changes:")
for p in sorted(set(ta) & set(tb)):
    if ta[p] != tb[p]:
        print("   ", p, ta[p], "->", tb[p])
