import os, sys
from pathlib import Path
import nbformat
from nbclient import NotebookClient
root=Path(__file__).resolve().parent
os.environ["IPYTHONDIR"]=str(root/".venv"/"ipython")
os.environ["JUPYTER_RUNTIME_DIR"]=str(root/".venv"/"jupyter_runtime")
sys.stdout.reconfigure(errors="replace")
code="""# Additional exact raw-row check (all original features + original label, no day).
from pathlib import Path
import numpy as np
import pandas as pd
import json
from sklearn.model_selection import train_test_split
base=Path.cwd()
if base.name=="notebooks": base=base.parent
raw_hash_parts=[]
for file in sorted((base/"data").glob("*.csv")):
    header=pd.read_csv(file,nrows=0,encoding="latin1").columns
    frame=pd.read_csv(file,dtype={c:"float32" for c in header if c.strip()!="Label"},encoding="latin1")
    frame.columns=frame.columns.str.strip()
    frame["Label"]=frame["Label"].str.strip()
    raw_hash_parts.append(pd.util.hash_pandas_object(frame,index=False).to_numpy(dtype=np.uint64))
    del frame
raw_hash=np.concatenate(raw_hash_parts)
raw_train,raw_rest=train_test_split(np.arange(len(raw_hash)),test_size=.30,random_state=42)
raw_val,raw_test=train_test_split(raw_rest,test_size=.50,random_state=42)
exact_raw_test_copies=int(np.isin(raw_hash[raw_test],raw_hash[raw_train]).sum())
print("Naive test rows:",len(raw_test))
print("Exact raw rows also in naive train:",exact_raw_test_copies)
print("Share:",exact_raw_test_copies/len(raw_test))
(base/"results"/"naive_exact_raw_overlap.json").write_text(json.dumps({"test_rows":len(raw_test),"exact_raw_copies":exact_raw_test_copies}))
del raw_hash_parts,raw_hash,raw_train,raw_rest,raw_val,raw_test
"""
temp=nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(code)])
client=NotebookClient(temp,timeout=None,kernel_name="python3",resources={"metadata":{"path":str(root)}})
client.execute()
for out in temp.cells[0].outputs:
    if out.output_type=="stream": print(out.text,flush=True)
for name in ["prepared_assignment.ipynb","executed_assignment.ipynb"]:
    p=root/"notebooks"/name
    nb=nbformat.read(p,as_version=4)
    # Insert before the report checklist.
    if any("Additional exact raw-row check" in c.source for c in nb.cells): continue
    cell=nbformat.v4.new_code_cell(code)
    if name.startswith("executed"):
        cell.outputs=temp.cells[0].outputs
        cell.execution_count=16
    cell.pop("id",None)
    nb.cells.insert(len(nb.cells)-1,cell)
    nbformat.validate(nb)
    nbformat.write(nb,p)
print("Exact row verification appended to both notebooks.")

