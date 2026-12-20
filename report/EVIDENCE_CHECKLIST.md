# IEEE report assembly

## Actual evidence
Open notebook_evidence.html in a browser or notebooks/executed_assignment.ipynb in VS Code. Capture the relevant code cell together with its actual output and visible execution counter. Split a long cell into multiple screenshots if necessary; do not fabricate or edit results.
- Fig. A1–A3: execution 2 (label distribution), 3 (duplicate counts), 4 (audit table).
- Fig. A4–A6: execution 5 (cleaning), 6 (split sizes and zero hash overlap), 7 (fit/transform and remaining shapes).
- Fig. A7: execution 8 (baseline search and validation scores).
- Fig. A8–A10: execution 9 (MLP class and training loop), 10 (three seeds, loss/AP curves), timing table in execution 12.
- Fig. A11–A13: execution 12 (final clean metrics), 13 (confusion matrix, per-attack recall and misclassified examples).
- Fig. A14–A16: execution 14 (leaky preprocessing and copy counts), 15 (side-by-side metrics), 16 (exact raw copies).
Include captions, for example: Fig. A6. Task 2: cross-split overlap before preprocessing.
Keep screenshots in report/evidence/ and add them to Appendix A in main.tex using includegraphics. Report main text is IEEEtran conference format.

## Compile
main.tex uses the standard IEEEtran conference document class. Upload main.tex and figures/ to an Overleaf project, select main.tex, compile, and verify 4–6 main-text pages excluding references and appendices. Local TeX cannot compile because its package bundle is not cached and network access is restricted. Main-text page count has therefore not yet been verified.

Replace the author/team and contribution placeholders after confirming names and Git history. Do not submit this draft before inserting actual evidence screenshots, verifying page count and PDF layout, and completing the contribution disclosure.
