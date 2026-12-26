P = "/home/proart/projects/qb/.github/workflows/build.yml"
s = open(P, encoding="utf-8").read()
D = chr(36)

# a bare name is not a valid GitHub expression; the shell expands these
pairs = [(D + "{{ variant }}", D + "{variant}"),
         (D + "{{ SHA }}", D + "{SHA}")]
for old, new in pairs:
    n = s.count(old)
    print("  replacing %d occurrence(s) of %s" % (n, old))
    s = s.replace(old, new)

open(P, "w", encoding="utf-8").write(s)
print("  done")
