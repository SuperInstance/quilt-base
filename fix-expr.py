P = "/home/proart/projects/qb/.github/workflows/build.yml"
s = open(P, encoding="utf-8").read()

old = """          set -euo pipefail
          for variant in alpine ubuntu distroless scratch; do
            amd="ghcr.io/SuperInstance/quilt-base:${{ variant }}-amd64-${{ SHA }"
            arm="ghcr.io/SuperInstance/quilt-base:${{ variant }}-arm64-${{ SHA }"
            docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{ variant }}-${{ SHA }" "$amd" "$arm"
            docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{ variant }}-latest" "$amd" "$arm"
            if [ "$variant" = "alpine" ]; then
              docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{ variant }" "$amd" "$arm"
              docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:latest" "$amd" "$arm"
            fi
          done
"""
new = """          set -euo pipefail
          for variant in alpine ubuntu distroless scratch; do
            amd="ghcr.io/SuperInstance/quilt-base:${{variant}-amd64-${{SHA}"
            arm="ghcr.io/SuperInstance/quilt-base:${{variant}-arm64-${{SHA}"
            docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{variant}-${{SHA}" "$amd" "$arm"
            docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{variant}-latest" "$amd" "$arm"
            if [ "$variant" = "alpine" ]; then
              docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{variant}" "$amd" "$arm"
              docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:latest" "$amd" "$arm"
            fi
          done
"""
assert old in s, "run block anchor missing"
s = s.replace(old, new, 1)
open(P, "w", encoding="utf-8").write(s)
print("  the run block now uses shell expansions, not GitHub expressions")
