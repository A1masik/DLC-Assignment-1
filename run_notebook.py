from pathlib import Path
import time, traceback
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parent
source=root/"notebooks"/"prepared_assignment.ipynb"
output=root/"notebooks"/"executed_assignment.ipynb"
nb=nbformat.read(source,as_version=4)
client=NotebookClient(nb,timeout=None,kernel_name="python3",resources={"metadata":{"path":str(root)}})
try:
    with client.setup_kernel():
        execution_count=0
        for i, cell in enumerate(nb.cells):
            if cell.cell_type=="markdown":
                print(cell.source.splitlines()[0],flush=True)
                continue
            execution_count+=1
            print(f"START cell {i} (execution {execution_count})",flush=True)
            started=time.perf_counter()
            try:
                client.execute_cell(cell,i,execution_count=execution_count)
            finally:
                nbformat.write(nb,output)
            for out in cell.get("outputs",[]):
                if out.output_type=="stream":
                    print(out.text[-2500:],flush=True)
            print(f"FINISHED cell {i}: {time.perf_counter()-started:.1f}s",flush=True)
    print("ALL TASKS COMPLETE",flush=True)
except BaseException:
    traceback.print_exc()
    raise
