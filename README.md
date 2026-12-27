# governed-receipt-verifier (GitHub backing repo: WIRED)

Operational GitHub-side source mirror of the Hugging Face Space [SZLHOLDINGS/governed-receipt-verifier](https://huggingface.co/spaces/SZLHOLDINGS/governed-receipt-verifier), wired by the estate wiring lap on 2026-12-08. This repo carries the Space frontend, backend and Dockerfile so the app builds and runs from GitHub, aligned with the live Space.

## Scope and data boundary

The repository mirrors an informational Space that does not accept a receipt or return a verification verdict. Non-clinical status and any restrictions on patient data, PHI, or clinical records are UNKNOWN.

## Run it

- ```bash
docker build -t governed-receipt-verifier . && docker run -p 7860:7860 governed-receipt-verifier
## What this is NOT

- Browser receipt verification is BLOCKED.
- The Space does not accept a receipt or return a verification verdict.
- The former browser prototype was not qualified against the current receipt verifier and could report PASS without validating claimed hashes or cryptographic signatures.
- A successful integrity check alone does not authenticate the signer or authorize a governed action.
- The deployed source binding does not claim that later source changes are deployed; the Space trails the observed source default-branch head.

```
- Live instance: https://huggingface.co/spaces/SZLHOLDINGS/governed-receipt-verifier

## Alignment facts

- Text files mirrored from the Space tree: 11
- Skipped (binary or >256KB): Dockerfile, default.conf. Binaries remain on the Space; nothing was fabricated to fill them.
- Alignment receipt: SZLHOLDINGS/wave-logs mesh/2026-12-08/ouroboros/github-wiring-lap/

## Original backing README (verbatim, preserved)

> # governed-receipt-verifier
> Backing repo for HF Space SZLHOLDINGS/governed-receipt-verifier (szl-holdings estate alignment, LAP133 fire)

## Space card (from the Space README)

---
title: governed-receipt-verifier
emoji: "🧾"
sdk: docker
app_port: 7860
app_file: index.html
pinned: false
license: apache-2.0
---

<!-- SZL-ESTATE-CARD:v2:START -->
<p align="center"><a href="https://a-11-oy.com/"><img src="https://huggingface.co/spaces/SZLHOLDINGS/README/resolve/main/assets/estate-banner-v2.svg" alt="SZL Holdings — governed, receipted, verifiable" width="100%"></a></p>

**Control before action. Evidence after.**

[Product](https://a-11-oy.com) · [Proof](https://a11oy.net) · [GitHub](https://github.com/szl-holdings) · [HF org](https://huggingface.co/SZLHOLDINGS)
<!-- SZL-ESTATE-CARD:v2:END -->


# Governed receipt verifier status
<!-- HOLO3D:v1 -->
## SZL Holo-Stats 3D

![SZL Holo-Stats 3D](assets/holo_stats_3d.svg)

*Live hub metrics, isometric holo render, geometrically non-overlapping, 2026-11-26T23:32Z. Receipts: SZLHOLDINGS/wave-logs mesh/2026-11-26/ouroboros/holo3d-cards/*

<p align="center"><img src="https://huggingface.co/spaces/SZLHOLDINGS/governed-receipt-verifier/resolve/main/holo/banner.svg" alt="SZL Holo Banner"></p>


The browser verifier is **BLOCKED**. This Space is an informational page; it
does not accept a receipt or return a verification verdict. The former browser
prototype was not qualified against the current receipt verifier and could
report PASS without validating claimed hashes or cryptographic signatures.

Use the maintained [offline Python verifier](https://github.com/szl-holdings/governed-receipt-spec)
with a public key obtained and trusted independently. A successful integrity
check alone does not authenticate the signer or authorize a governed action.

Source for this informational page:
[`space/governed-receipt-verifier/`](https://github.com/szl-holdings/governed-receipt-spec/tree/main/space/governed-receipt-verifier).

## Immutable deployed source binding

The deployed static app file, `index.html`, is byte-identical to
[`governed-receipt-spec@09a30a2bc547cad0bcbeb1017e250438badd9727`](https://github.com/szl-holdings/governed-receipt-spec/tree/09a30a2bc547cad0bcbeb1017e250438badd9727/space/governed-receipt-verifier).
Its Git blob is `11a599fe00620da4eb678ed4dc71ba8a8711f0c1` and its SHA-256 is
`cd4c2639349905bb99c0a62d113f9e0bb8d89ea5160490d30326109031d36716`.

The source repository's observed default-branch head is
[`4da114ac9632c8f9257cb7a3acc24d4fe9bb60a9`](https://github.com/szl-holdings/governed-receipt-spec/commit/4da114ac9632c8f9257cb7a3acc24d4fe9bb60a9),
so this Space truthfully trails current source. This binding does not claim
that later source changes are deployed. See
[`SPACE_SOURCE_BINDING.json`](./SPACE_SOURCE_BINDING.json) for the
machine-readable record. Browser receipt verification remains **BLOCKED**.


---

## SZL estate showcase card

# governed receipt verifier

A receipt-bearing dataset of the [SZL Holdings](https://huggingface.co/SZLHOLDINGS) estate: every artifact family carries its dated audit and source links.

- **Repo:** [SZLHOLDINGS/governed-receipt-verifier](https://huggingface.co/spaces/SZLHOLDINGS/governed-receipt-verifier)
- **Canonical source:** https://github.com/szl-holdings (org)

<p><img src="assets/szl-card/mesh-receipts.svg" alt="Receipt families" width="720" /></p>

<!-- szl:showcase-card v1 generated 2026-11-20T06:18:01Z by szl-holdings/estate-cards weaver v0.1.0 -->

<sub>Generated by the [estate-cards weaver](https://github.com/szl-holdings/estate-cards) (stdlib Python, deterministic SVG, KANCHAY palette). Numbers labeled MEASURED/REPORTED/UNKNOWN with capture time 2026-11-20T06:18:01Z UTC; verify at source. Card id 3f880e08b83d69e2.</sub>
