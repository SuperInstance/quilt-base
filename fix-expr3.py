import re
P = "/home/proart/projects/qb/.github/workflows/build.yml"
s = open(P, encoding="utf-8").read()

D = chr(36)
# a bare name in an expression is not a GitHub expression, and the ones
# written here are malformed as well; the shell expands them instead
pat = re.compile(re.escape(D) + r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}?\}")
found = pat.findall(s)
print("  malformed / bare-name expressions found:", found)
s2 = pat.sub(lambda m: D + "{" + m.group(1) + "}", s)

# every expression left must be well formed
bad = []
i = 0
while True:
    i = s2.find(D + "{{", i)
    if i < 0:
        break
    j = s2.find("}}", i)
    if j < 0:
        bad.append(s2[i:i + 60])
        break
    i = j + 2
print("  malformed expressions remaining:", bad)
open(P, "w", encoding="utf-8").write(s2)
print("  done")
