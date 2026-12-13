# Archiving a release on Zenodo (DOI)

Zenodo archives a snapshot of the repository each time a GitHub **release** is published, and gives it a DOI.
Metadata come from `.zenodo.json` (Zenodo ignores `CITATION.cff` when `.zenodo.json` exists; `CITATION.cff` is
still used by GitHub's "Cite this repository" button). Only the repository owner can do these steps.

## Once

1. Make the repository public (GitHub → Settings → General → Danger Zone → Change visibility). Zenodo's GitHub
   integration only archives public repositories. Before that, note: the whole history becomes public, including the
   e-mail address recorded in commits made on the GitHub website.
2. Log in at zenodo.org with "Log in with GitHub" (or log in and link GitHub under Account → Linked accounts).
   Optional: link your ORCID in the Zenodo profile.
3. In Zenodo open the **GitHub** page (user menu → GitHub), press "Sync now", and switch on
   `grzeskot/pale-blue-selfie`.

## Each release

Zenodo takes the version number from the release tag (`.zenodo.json` deliberately has no `version` field).
Before tagging, set `version:` in `CITATION.cff` to the new number.

1. On GitHub: Releases → "Draft a new release" → tag `v1.0.0` on `main`, title
   `Pale Blue Selfie v1.0.0`, short notes (e.g. "Analysis v0.2.1 (reviewed), technical write-up, RNAAS draft").
   Press **Publish release**.
2. Within a few minutes the record appears on the Zenodo GitHub page with a DOI badge. Zenodo issues two DOIs:
   a **version DOI** (this release only) and a **concept DOI** (always resolves to the latest version). Cite the
   concept DOI in the press material and the RNAAS note.
3. Check the record (title, authors, licence, description). Mistakes in metadata can be fixed with "Edit" on Zenodo;
   files of a published version cannot be changed, only replaced by a new release.
4. Add the DOI badge and the concept DOI to `README.md` and `CITATION.cff` (`doi:`), commit, and (optionally)
   publish `v1.0.1` so that the archived copy contains the DOI too.

If nothing appears: check that the repository is switched on in Zenodo **before** the release was published
(an earlier release is not picked up; publish a new one), and that `.zenodo.json` is valid JSON.
