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
3. [ ] Replace `AUTHOR-EMAIL-PLACEHOLDER`; check the affiliation ("Independent researcher"); add your ORCID
       (`\author[orcid=0000-...]{Grzegorz Kot}` in AASTeX v7) if you have one.
4. [x] Zenodo release v1.0.0 done (2026-12-13): concept DOI 10.5281/zenodo.25149986 (in the note), version DOI 10.5281/zenodo.25149987.
5. [ ] GitHub repository public (the note and Zenodo point to it).
6. [ ] Compile with AASTeX v7 (Overleaf), check it fits and the figure is on one page with its caption.
       The draft was test-compiled only with AASTeX 6.3.1.
7. [ ] Choose UAT keywords in the submission system (the `\keywords` line is a placeholder; the AAS asks for
       Unified Astronomy Thesaurus concepts).
8. [ ] Check the AI disclosure paragraph describes the work truthfully, and declare the AI use in the submission form too.
9. [ ] Submit at aas.msubmit.net: article type "Research Note", upload `.tex` + `figure1.pdf` (or the PDF built
       on Overleaf).
10. [ ] After publication: add the RNAAS DOI to `README.md`, `CITATION.cff` (`preferred-citation`) and
        `.zenodo.json` (`related_identifiers`, relation `isDocumentedBy`), then cut a new release.
