# Finish_08 drawing / export review

2026-09-13. Reviewed rendered fabrication drawing and top/bottom assembly PDFs with Poppler, after fresh native KiCad exports.

The original plot configuration put the board against the page edge, overlapped the border and rendered pale layer colors. Updated PDF-only output uses autoscaling and monochrome. The top assembly plot omits long value strings and includes pad numbers. The bottom is mirrored as viewed from the bottom; its border was removed to prevent title-block overlap. Board geometry, CPL origin, Gerbers and drill coordinates were not changed.

Fabrication notes and outline now fit within the page. Top placement and bottom logo are visible. Dense top reference clusters still require zoom and cross-check with the BOM/CPL. These PDFs are scaled views: use the stated dimensions, not measurements from a printed page. The embedded PCB title date remains 2026-09-11; the Finish_08 release manifest identifies this 2026-09-13 export and matching source hashes.

The existing drawing contains an unverified 85–90 ohm USB estimate. FAB-NOTES.txt and RELEASE-REVIEW.md explicitly supersede that estimate as unverified; no controlled-impedance claim is made. Copper geometry has not been altered to fit an assumed stackup.

STEP export succeeds but four referenced 3D files are absent from the installed library: J2, Y1, U20 and J1. The delivered STEP is consequently incomplete for component-body/enclosure clearance. Actual package drawings and assembly audits remain necessary. A successfully written STEP must not be presented as complete 3D verification. Full log: build-logs/step.log.

Rendering previews are reproducible via installed Poppler pdftoppm; disposable PNGs are in Finish_08/work/pdf-preview. Gerbonara 1.6.3 independently resolves the fresh Gerber objects. All 13 Gerber layers plus both drill files preserve the reviewed Finish_07 geometry (aperture-ID/object ordering and generator dates may differ).
