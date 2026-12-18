# Sharp generic identifiability thresholds for two-tree mixtures and obstructions on phylogenetic networks

**Bio1 · v1.0.0 · December 18, 2026**

1. Peiwei Wu — ORCID [0009-0008-3096-1669](https://orcid.org/0009-0008-3096-1669)
2. Qian Peng — ORCID [0009-0009-2486-2485](https://orcid.org/0009-0009-2486-2485), corresponding author, `qianpeng@student.unimelb.edu.au`

`affiliations: []` for both authors. The CFF record omits the optional singular string field and records the empty lists in comments. The JSON record carries the empty arrays.

## Findings

Read [the manuscript](main.pdf) or start at [the source](main.tex). The observation is an exact joint distribution on labeled leaves, not a sampled alignment. The thresholds concern **both topologies, both sets of numerical parameters and the mixing proportion**. For every true tree pair, including a repeated tree, the generic conclusion is against all admissible pairs in the same model, up to the symmetries in Section 1.

| Model | Least number of leaves | Argument |
| --- | ---: | --- |
| Independent GM(4) or K3P | 4 | Two quartet pair types, followed by single-tree inversion |
| Independent ATR, GTR, GTR+I, GTR+Γ or GTR+Γ+I | 3 | Tripod separation, then inversion; one continuous rate per variable site |
| Shared stationary GTR generator, no rate variation | 3 | Rank-two moment decomposition and a monotone mass equation |

Allman–Petrović–Rhodes–Sullivant (APRS), arXiv:0909.1854v2, **Proposition\* 25**, previously stated generic two-to-oneness on component points for repeated-quartet K3P on computational evidence. Sections 2–3 give an unconditional algebraic proof, address different quartets and compare all competing topology pairs. The ordered point degree of two is not the unquotiented complex edge degree of 512. Topology identification alone was already known.

Sections 6–8 distinguish GM closures from numerical recovery with one common reversible generator. Both level-one results require a simple semi-directed graph after root suppression, with nonempty ports. The level-two example equates two **raw stacks**, not a level-one graph and a reduced level-two graph. Appendix A gives supplementary finite checks. Appendix B exhibits one nonzero minimal class in each of five grades of total degrees five through nine; it does not claim generation through degree nine.

## Reproduce

Run from this directory. The proof calculations require Python 3.8 or later, standard library only. The program resolves the stored certificate relative to its own path. There are no external data inputs, network calls, random trials or optional proof downloads.

```sh
python3 -B verify.py
python3 -I -B -O verify.py --export-nine | cmp - DEGREE9.json
TMPDIR=/tmp python3 -B check_mutations.py
```

The first command must end with `All certificates passed.` and exit 0. It checks the gamma two-jet before computing ranks. Each modular rank is a lower bound until combined with the column count or a symbolic upper bound in the manuscript. The analytic argument is in Section 4; the interval calculation there uses a second construction at positive reciprocal shape. The larger tree ranks in Appendix A are deduced from the checked restrictions, not obtained by materializing every pair matrix.

`DEGREE9.json` is generated output, not a premise for computing the kernel. The ordinary run requires a byte-for-byte match to its reconstruction, including the 164 coefficients, the functional, its pairing and the lower-row count. `--export-nine` independently emits the reconstructed bytes without reading this file. The mutation command runs a clean copy and two corrupt copies in a temporary directory. It requires child exit codes **0, 1, 1** and checks the failure diagnostics. The driver itself exits 0 on success and removes the copies.

## Build and inspect

```sh
tectonic --keep-logs main.tex
python3 -B scrub.py
```

The build uses Tectonic with its ordinary TeX resources. With a populated Tectonic cache, add `--only-cached` for an offline build. The separate publication scrub uses `pdftotext` or macOS Swift with PDFKit to extract the rendered text. Neither is needed by `verify.py`. The scrub checks the TeX log, byline, correspondence, date, disclosure, metadata and manuscript exclusions. The PDF and all manuscript sources are included.

| File | Purpose |
| --- | --- |
| `main.tex` | Model conventions, thresholds and article structure |
| `separation.tex` | Tangent-space criterion, incidence argument and quartet certificates |
| `reversible.tex` | Analytic ranks, profile inverses, shared generator, lifting and sharpness |
| `networks.tex` | Graph class, local GM tests, GTR inverse and stack example |
| `certificates.tex` | Additional finite checks and the graded ideal computation |
| `references.tex` | Edition-specific bibliography, compiled directly with the article |
| `verify.py`, `DEGREE9.json` | Exact witnesses, computations and canonical polynomial with separator |
| `check_mutations.py`, `scrub.py` | Isolated negative controls and publication checks |
| `VERIFY.txt`, `main.log` | Successful normal-run transcript and final TeX pass |
| `RELEASE_CHECKLIST.md`, `SHA256SUMS` | Local checks and checksums of the distributed files |

Check the delivered files with `shasum -a 256 -c SHA256SUMS` **before** rebuilding. PDF creation times and the TeX log can differ on another build. The verifier transcript is deterministic and can be checked with `python3 -B verify.py | cmp - VERIFY.txt`.

## Bibliographic provenance

References are comparisons, not verification inputs. In particular, the APRS comparison uses arXiv:0909.1854v2, pp. 9–12, journal DOI `10.1109/TCBB.2010.79`. The [Two Trees supplement](https://sethsullivant.wordpress.ncsu.edu/twotrees/), Proposition\* 25, K3P, `prop25-k3p.sing`, inspected December 18, 2026, had SHA-256 `bea9c80f14dcb23ac19127e4b38db13e8ce5b8f99ab428711fa61ea681df8bbc`. Section 3.4 gives the coordinate, line numbers and explicit discrepancy. No historical solver output is assumed correct or attributed to a particular run. No third-party papers or scripts are required.
