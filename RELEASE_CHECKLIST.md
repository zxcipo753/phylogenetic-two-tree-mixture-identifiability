# Bio1 · v1.0.0 · December 18, 2026

Local manuscript and verification bundle. No publication, deposit, push or release DOI. This record documents checks performed on the files, not independent certification of the mathematical arguments.

## Findings and dispositions

| Finding | Change and check |
| --- | --- |
| P1.1 | Section 1.2 credits Allman–Petrović–Rhodes–Sullivant, arXiv:0909.1854v2, Proposition\* 25, for the repeated-quartet K3P statement on computational evidence. Sections 2–3 prove it algebraically and treat distinct quartets and all competing pairs. Section 3.4 distinguishes ordered point degree 2 from ordered raw degree 512. The cited supplement's `qAGTC` factor and solver-list entry were checked at lines 57 and 188 of the file identified in the README. No claim about historical runs. |
| P1.2 | Removed external file dependencies and private-copy instructions. The bibliography identifies the editions compared. All computational witnesses are here; the checker runs with only its script and the degree-nine file in an isolated working directory. All TeX inputs are local apart from standard TeX resources. |
| P2.1 | The scalar gamma oracle checks value, first derivatives and all four second partials, including both mixed orders. Reversing the cubic sign changes the scaled `zz` answer from −5 to 11 at argument 1; the checker fails before the rank calculations. |
| P2.2 | Appendix B and `verify.py` distinguish generated output from proof input. Direct expansion checks the degree-nine kernel basis. Normal execution checks all 164 terms, pairing 1, the single-coordinate functional, the 368 lower relations and the complete canonical JSON. A non-distinguished coefficient mutation fails. |
| P2.3 | Sections 1–2, 6–8 and Appendix B specify the ATR, tangential contact, single-profile, random-walk quadratic and network antecedents. The journal comparison uses Kagy–Sullivant Corollary 2.7. The Englander et al. comparison uses the December 8, 2026 posting. Recent preprints are comparisons only. |
| P2.4 | Theorem 2.1 restricts the incidence argument to the regular locus for all nontrivial coefficients. Lemma 4.1 stratifies roots by multiplicity. Lemma 6.3 treats one representative per port in both directions. Lemma 7.2 and Example 7.3 force the matching on four active triples, illustrated by distances 1, 1, 2, 2. |
| P2.5 | Theorem 1.1 leads with the full thresholds. Sections 6–7 give separate graph hypotheses and inverses. Section 8 confines the obstruction to two raw stacks. Appendix A isolates the redundant checks; Appendix B separates the graded ideal result. |

## Execution record

Commands below are relative to the bundle directory. Tested with Python 3.8.10 and Tectonic 0.17.0.

- [x] `tectonic --keep-logs main.tex` — 25 pages; zero errors, warnings, overfull boxes and underfull boxes. Rebuilt with `--only-cached` in a separate output directory and compared all extracted text and the page count.
- [x] `python3 -B verify.py` — exit 0, `All certificates passed.` Repeated run matched `VERIFY.txt` byte for byte.
- [x] `python3 -I -B -O verify.py --export-nine | cmp - DEGREE9.json` — exit 0, exact match.
- [x] `TMPDIR=/tmp python3 -B check_mutations.py` — driver exit 0. The three separate `python3 -I -B -O` subprocesses gave the results below. Only temporary copies were edited.
- [x] `python3 -B scrub.py` — exit 0. Checked rendered text with PDFKit and inspected the title page, theorem, diagram, appendix and disclosure. The PDF has bare names in order, one correspondence footnote, the plain date, no researcher identifiers, institutional bylines or release strings, and no unresolved references.
- [x] CFF metadata validated against the Citation File Format 1.2.0 schema. Both identifiers, order, correspondence and empty institutional lists agree across the external records. No DOI or license has been assigned to the manuscript by these files.

| Isolated case | Exit | Required result |
| --- | ---: | --- |
| Unmodified script and JSON | 0 | `All certificates passed.` |
| Replace `(-pow(3, -1, PRIME))` with `pow(3, -1, PRIME)` | 1 | `ArithmeticError: gamma Hessian zz at D=1, z=0: expected 12*g_zz/g = -5 mod 8191, got 11` |
| Change the first generator coefficient from 1 to −1 | 1 | `ArithmeticError: DEGREE9.json differs from the reconstructed polynomial and separator` |

## Author confirmation before submission

The supplied material did not contain a literal disclosure. The first sentence matches the authors’ [Wu-first contribution statement](https://hexagonmath.org/2612.01698v1); the second matches their [disclosure for a manuscript with Python verification](https://hexagonmath.org/2612.02351v1). The scrub pins that text and checks the rendered copy. These are precedents, not evidence of the tool used on this work. The wording names Antigravity; this preparation pass used Codex. The authors should confirm the tool attribution and contribution statement for this manuscript before submission. The identifier pairs were cross-checked against the creators in public record `10.5281/zenodo.25235033`.

`SHA256SUMS` covers the delivered article, build log, source files, verification artifacts, metadata, this checklist and the completion marker. It does not hash itself. Verify the delivered snapshot before rebuilding; PDF timestamps need not be reproducible.
