#!/bin/bash
cd /home/proart/projects/qb
git config user.name "SuperInstance CI"
git config user.email "ci@superinstance.dev"
git checkout -b fix/per-arch-tags-and-attestation
git add -A
git commit -q -F - <<"MSGEOF"
ci: per-architecture tags, and an attestation with a real digest

Both architecture legs of a variant pushed the same tag, so whichever leg
finished last overwrote the other image. The scan that followed then ran
against the other architecture image and failed:

    remote error: no child with platform linux/amd64 in index
    ghcr.io/superinstance/quilt-base:distroless-<sha>

The architecture is now part of the tag each leg pushes, so a leg always
finds the image it just built. The shared tags (variant-sha,
variant-latest, and for alpine the bare variant and latest) are assembled
into a manifest list in the finalize job, so a consumer on either
architecture still gets an image for their own.

The provenance attestation was reading the digest out of the metadata
labels, where it is empty, and the action refused to run with "One of
subject-path or subject-digest must be provided". It now takes the digest
from the build step, which is where the pushed manifest digest lives.
MSGEOF
git push -u origin fix/per-arch-tags-and-attestation 2>&1 | tail -2
echo
gh pr create --base main --head fix/per-arch-tags-and-attestation \
  --title "ci: per-architecture tags, and an attestation with a real digest" \
  --body "Both architecture legs of a variant pushed the same tag, so whichever leg finished last overwrote the other image. The scan that followed then ran against the other architecture image and failed with *no child with platform linux/amd64 in index*. The architecture is now part of the tag each leg pushes, so a leg always finds the image it just built, and the shared tags are assembled into a manifest list in the finalize job." 2>&1 | tail -2