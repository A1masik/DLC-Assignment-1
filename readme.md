# Deep Learning in Cybersecurity - Assignment 1

Group: CS-2430

- Almas Gabdisalim
- Farkhad Akanov
- Abylaikhan Sapargaliuly

## Open the project

- Report: `report/DLC_CS-2430_IEEE.pdf` (4 main pages, 30 appendix pages).
- Code and outputs: `notebooks/executed_assignment.ipynb`.
- Notebook to run again: `notebooks/prepared_assignment.ipynb`.
- Experiment tables and graphs: `results/`.
- IEEE report source: `report/DLC_IEEE_Overleaf.zip`.

## Run the notebook

Keep the eight official CIC-IDS2017 CSV files, the ZIP archive and its checksum in `data/`. Download them from the official dataset page. Do not include the dataset in a Git repository or submission archive.

If the virtual environment does not work after moving the project, create it again:

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Open the prepared notebook in VS Code. Select the local virtual environment as the kernel and click Run All. You can also run it from the project folder:

    .\.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/prepared_assignment.ipynb

The notebook runs Tasks 1-6 in order and saves results, plots, split information and checkpoints to `results/`. It took about 13 minutes on this computer, excluding the extra exact-row audit and setup. It uses four CPU threads. The run used seed 42 for the split and the baseline models, plus seeds 123 and 2027 for extra MLP runs.

## Important results

- 2,830,743 original flows; 2,199,160 after cleaning.
- No matching cleaned feature hashes between training, validation and test.
- Some model inputs became equal after float32 rounding. The extra check is saved in `results/transformed_overlap.json` and `results/transformed_overlap_causes.csv`.
- Logistic regression reached the iteration limit. The warning is kept in the notebook.
- The leaky pipeline had copied test records. AP and F1 fell, recall rose a little and false alarms increased. We report the actual results.

## Evidence and review

The IEEE PDF was compiled successfully in Overleaf (27 pages: 4 main report, 1 appendix overview, 22 screenshot pages). The appendix contains 14 actual full-page Chrome screenshots of the executed notebook HTML, covering Tasks 1-6. The original PNGs are in report/evidence/. See report/EVIDENCE_CHECKLIST.md. The full notebook PDF render is separate.

Planned review and defense:
- Almas: implementation, data preparation, training and leakage checks.
- Farkhad: data analysis, model comparison and errors.
- Abylaikhan: dataset description, evidence, report formatting and submission checklist.

Each student must verify their own work and confirm their contribution before submission. AI assistance is disclosed in the report.

## Git notes

The original setup accidentally tracked the dataset because the ignore file had the wrong name. The initial commit was amended with permission to exclude it. The data is still on disk. The exported Git log lists the actual local commits.

For recovery after Task 3, run `.\.venv\Scripts\python.exe resume_notebook.py`. Recovery uses a local checkpoint, not included in the archive. For a clean experiment, run the full prepared notebook.
