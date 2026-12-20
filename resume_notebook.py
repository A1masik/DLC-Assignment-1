from pathlib import Path
import ast, os, sys, time, traceback
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parent
source=root/"notebooks"/"prepared_assignment.ipynb"
output=root/"notebooks"/"executed_assignment.ipynb"
checkpoint=root/"results"/".cache"/"baseline_state.joblib"
if not checkpoint.exists():
    raise SystemExit("No baseline checkpoint; run run_notebook.py first.")
os.environ["IPYTHONDIR"]=str(root/".venv"/"ipython")
os.environ["JUPYTER_RUNTIME_DIR"]=str(root/".venv"/"jupyter_runtime")
sys.stdout.reconfigure(errors="replace")
nb=nbformat.read(source,as_version=4)
previous=nbformat.read(output,as_version=4)
for i in range(12):
    assert nb.cells[i].source==previous.cells[i].source, "Notebook changed; full run required."
    if nb.cells[i].cell_type=="code":
        assert previous.cells[i].execution_count is not None, "Baseline execution incomplete."
        assert not any(o.output_type=="error" for o in previous.cells[i].outputs)
        nb.cells[i].outputs=previous.cells[i].outputs
        nb.cells[i].execution_count=previous.cells[i].execution_count
required={"load_data","feature_hash","labels_fixed","clean_features","preprocessor","tree"}
defs=[]
for cell in nb.cells[:12]:
    if cell.cell_type=="code":
        for node in ast.parse(cell.source).body:
            if isinstance(node,ast.FunctionDef) and node.name in required:
                defs.append(ast.get_source_segment(cell.source,node))
resume_code="\n\n".join(defs)+"\nimport joblib\nglobals().update(joblib.load(OUT/'.cache'/'baseline_state.joblib'))\nprint('Restored baseline checkpoint')"
client=NotebookClient(nb,timeout=None,kernel_name="python3",resources={"metadata":{"path":str(root)}})
with client.setup_kernel():
    old=nb.cells[0]
    client.execute_cell(nbformat.v4.new_code_cell(nb.cells[1].source+"\n"+resume_code),0,execution_count=1)
    nb.cells[0]=old
    count=8
    start_index=12
    if (root/"results"/"clean_test_metrics.csv").exists() and previous.cells[18].execution_count is not None and not any(o.output_type=="error" for o in previous.cells[18].outputs):
        # Final evaluation already completed; never recompute it simply to resume Task 6.
        for i in range(12,19):
            if nb.cells[i].cell_type=="code":
                nb.cells[i].outputs=previous.cells[i].outputs
                nb.cells[i].execution_count=previous.cells[i].execution_count
        old=nb.cells[0]
        helper=previous.cells[16].source
        helper=helper[:helper.index("thresholds={}")]
        helper+="\ncomparison=pd.read_csv(OUT/'clean_test_metrics.csv',index_col=0)\ntest_scores=None"
        client.execute_cell(nbformat.v4.new_code_cell(helper),0,execution_count=1)
        nb.cells[0]=old
        count=13
        start_index=19
    for i in range(start_index,len(nb.cells)):
        cell=nb.cells[i]
        if cell.cell_type=="markdown":
            print(cell.source.splitlines()[0],flush=True); continue
        count+=1
        print(f"START cell {i}",flush=True)
        started=time.perf_counter()
        original=cell.source
        if i==14:
            cell.source=cell.source.replace("seed_rows=[]; histories={}", """seed_rows=[]; histories={}
partial=OUT/"mlp_seeds_partial.csv"
previous_seeds={}
if partial.exists() and partial.stat().st_mtime > (OUT/".cache"/"baseline_state.joblib").stat().st_mtime:
    previous_seeds={int(row["seed"]):row for row in pd.read_csv(partial).to_dict("records")}""")
            cell.source=cell.source.replace("    model,h,ap,elapsed=train_mlp(seed)", """    weights=OUT/f"mlp_seed_{seed}.pt"
    history_file=OUT/f"mlp_history_{seed}.csv"
    if seed in previous_seeds and weights.exists() and history_file.exists():
        model=MLP(Xtr.shape[1])
        model.load_state_dict(torch.load(weights,map_location="cpu",weights_only=True))
        h=pd.read_csv(history_file)
        ap=float(previous_seeds[seed]["best_validation_AP"])
        elapsed=float(previous_seeds[seed]["training_seconds"])
        print(f"Restored completed seed {seed}: AP={ap:.6f}")
    else:
        model,h,ap,elapsed=train_mlp(seed)""")
        try:
            client.execute_cell(cell,i,execution_count=count)
        finally:
            cell.source=original
            nbformat.write(nb,output)
        print(f"FINISHED cell {i}: {time.perf_counter()-started:.1f}s",flush=True)
print("ALL TASKS COMPLETE",flush=True)
