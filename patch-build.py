P = "/home/proart/projects/qb/.github/workflows/build.yml"
s = open(P, encoding="utf-8").read()

old_tags = """          tags: |
            type=raw,value=${{ matrix.variant }}-${{ github.sha }},enable=${{ github.event_name == 'push' }}
            type=raw,value=${{ matrix.variant }}-latest,enable=${{ github.event_name == 'push' }}
            type=raw,value=${{ matrix.variant }},enable=${{ matrix.variant == 'alpine' && github.event_name == 'push' }}
            type=raw,value=latest,enable=${{ matrix.variant == 'alpine' && github.event_name == 'push' }}
"""
new_tags = """          # The architecture is part of the tag: both legs of a variant
          # pushed the same tag, so whichever leg finished last overwrote
          # the other's image and the scan that followed could not find an
          # image for its own platform. The shared tags are assembled into
          # a manifest list in the finalize job.
          tags: |
            type=raw,value=${{ matrix.variant }}-${{ matrix.arch }}-${{ github.sha }},enable=${{ github.event_name == 'push' }}
            type=raw,value=${{ matrix.variant }}-${{ matrix.arch }}-latest,enable=${{ github.event_name == 'push' }}
            type=raw,value=${{ matrix.variant }}-${{ github.sha }},enable=${{ github.event_name == 'push' && matrix.arch == 'amd64' }}
            type=raw,value=${{ matrix.variant }}-latest,enable=${{ github.event_name == 'push' && matrix.arch == 'amd64' }}
            type=raw,value=${{ matrix.variant }},enable=${{ matrix.variant == 'alpine' && github.event_name == 'push' && matrix.arch == 'amd64' }}
            type=raw,value=latest,enable=${{ matrix.variant == 'alpine' && github.event_name == 'push' && matrix.arch == 'amd64' }}
"""
assert old_tags in s, "tags anchor missing"
s = s.replace(old_tags, new_tags, 1)

old_att = """          subject-name: ${{ fromJSON(steps.meta.outputs.json).tags[0] }}
          subject-digest: ${{ fromJSON(steps.meta.outputs.json).labels['org.opencontainers.image.digest'] }}"""
new_att = """          subject-name: ${{ fromJSON(steps.meta.outputs.json).tags[0] }}
          subject-digest: ${{ steps.build.outputs.digest }}"""
assert old_att in s, "attestation anchor missing"
s = s.replace(old_att, new_att, 1)

old_fin = """  finalize:
    name: "Finalize"
    needs: build
    if: always() && github.event_name != 'pull_request'
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    steps:
      - name: Summary"""
new_fin = """  finalize:
    name: "Finalize"
    needs: build
    if: always() && github.event_name != 'pull_request'
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    steps:
      - name: Log in to GHCR
        uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      # Each leg pushed a single-architecture image under its own tag. The
      # shared tags are assembled here into a manifest list, so a consumer
      # on either architecture gets an image for their own.
      - name: Assemble the multi-architecture tags
        env:
          SHA: ${{ github.sha }}
        run: |
          set -euo pipefail
          for variant in alpine ubuntu distroless scratch; do
            amd="ghcr.io/SuperInstance/quilt-base:${{ variant }-amd64-${{ SHA }"
            arm="ghcr.io/SuperInstance/quilt-base:${{ variant }-arm64-${{ SHA }"
            docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{ variant }-${{ SHA }" "$amd" "$arm"
            docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{ variant }-latest" "$amd" "$arm"
            if [ "$variant" = "alpine" ]; then
              docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:${{ variant }" "$amd" "$arm"
              docker buildx imagetools create --tag "ghcr.io/SuperInstance/quilt-base:latest" "$amd" "$arm"
            fi
          done

      - name: Summary"""
assert old_fin in s, "finalize anchor missing"
s = s.replace(old_fin, new_fin, 1)

open(P, "w", encoding="utf-8").write(s)
print("  build.yml patched")
