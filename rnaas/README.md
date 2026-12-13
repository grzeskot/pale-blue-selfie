# Research Note of the AAS (RNAAS): draft

| File | Content |
|---|---|
| `pale-blue-selfie-rnaas.tex` | Manuscript (AASTeX v7, `aastex701`) |
| `figure1.pdf` | The single figure: probability map (from `results/probability_map.npy`) |
| `make_figure.py` | Rebuilds `figure1.pdf` (`python rnaas/make_figure.py`, needs Cartopy) |

Every number in the note is taken from `docs/METHODS.md` / `results/*.json` (analysis v0.2.1, approved by the
independent technical review). Wording rules: the photon count is an upper bound ("at most"); the probabilities are
order-of-magnitude estimates.

## Journal requirements (journals.aas.org, checked 2026-12-12)

* ≤ 1500 words including title, headings, figure caption, acknowledgments and references; abstract ≤ 150 words.
  Draft: abstract ≈ 140 words, whole note ≈ 1000 words (own count; the AAS office count is final).
* One figure **or** one table. Figure formats: PDF, EPS, TIFF, JPEG (not PNG).
* LaTeX (AASTeX v7) preferred; Overleaf template "AASTeX v7" works. No line numbers.
* Not peer reviewed; an editor checks scope and format; published as submitted, usually within 72 h.
  No publication charge; open access under CC BY 4.0.
* Single author: first person singular ("I").
* AI: may not be an author; use must be disclosed (tool and purpose); authors take full responsibility
  (journals.aas.org/author-llm-guidelines).
* Submission: aas.msubmit.net.

## Checklist before submitting (author)

1. [ ] Read the whole note. You are the sole author and take responsibility for every statement.
2. [ ] Decide the author line. The journal needs real people; the AI is disclosed, not listed. Add co-authors only
       if real people contributed.
3. [x] E-mail and ORCID added; affiliation "Independent researcher".
4. [x] Zenodo release v1.0.0 done (2026-12-13): concept DOI 10.5281/zenodo.25149986 (in the note), version DOI 10.5281/zenodo.25149987.
5. [x] GitHub repository public (the note and Zenodo point to it).
6. [x] Compiles with AASTeX v7.0.1 (`aastex701.cls` 2025/05/09, from github.com/AASJournals/AASTeX7): 3 pages,
       figure and caption on one page. Overleaf: upload `rnaas-overleaf.zip` (project files) as a new project.
7. [x] UAT keywords in the note, checked against the official UAT (astrothesaurus/UAT, 2026-12-13):
       Earth (planet) 439, Photometry 1234, Phase angle 1217, Albedo 2321, Space probes 1545,
       Astronomy data analysis 1858. Enter the same ones in the submission form.
8. [ ] Check the AI disclosure paragraph describes the work truthfully, and declare the AI use in the submission form too.
9. [ ] Submit at aas.msubmit.net: article type "Research Note", upload `.tex` + `figure1.pdf` (or the PDF built
       on Overleaf).
10. [ ] After publication: add the RNAAS DOI to `README.md`, `CITATION.cff` (`preferred-citation`) and
        `.zenodo.json` (`related_identifiers`, relation `isDocumentedBy`), then cut a new release.
