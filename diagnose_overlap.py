from pathlib import Path
from collections import Counter
import json
import numpy as np
import pandas as pd
import joblib

root=Path.cwd()
out=root/"results"
s=joblib.load(out/".cache"/"baseline_state.joblib")
names=["train","validation","test"]
arrays=[s["Xtr"],s["Xva"],s["Xte"]]
hashes=[pd.util.hash_pandas_object(pd.DataFrame(a),index=False).to_numpy(dtype=np.uint64) for a in arrays]
manifest=pd.read_csv(out/"split_manifest.csv.gz",usecols=["original_row","source_file","split"])
orig=[manifest.loc[manifest.split==n,"original_row"].to_numpy() for n in names]
assert all(len(a)==len(r) for a,r in zip(arrays,orig))
pairs=[]
for a,b in [(0,1),(0,2),(1,2)]:
    common,ai,bi=np.intersect1d(hashes[a],hashes[b],return_indices=True)
    for i,j in zip(ai,bi):
        pairs.append((names[a]+"/"+names[b],int(orig[a][i]),int(orig[b][j]),bool(np.array_equal(arrays[a][i],arrays[b][j]))))
print("Shared transformed hash groups:",len(pairs),"actually equal:",sum(p[3] for p in pairs))
needed=set(p[1] for p in pairs)|set(p[2] for p in pairs)
rows={}; offset=0
keep=s["keep"]
for path in sorted((root/"data").glob("*.csv")):
    hdr=pd.read_csv(path,nrows=0,encoding="latin1").columns
    df=pd.read_csv(path,dtype={c:"float32" for c in hdr if c.strip()!="Label"},encoding="latin1")
    df.columns=df.columns.str.strip()
    selected=sorted(r for r in needed if offset<=r<offset+len(df))
    if selected:
        part=df.iloc[[r-offset for r in selected]][keep].copy()
        for c in keep:
            low=-1 if c in {"Init_Win_bytes_forward","Init_Win_bytes_backward"} else 0
            part[c]=part[c].replace([np.inf,-np.inf],np.nan).clip(lower=low)
        rows.update(zip(selected,part.to_numpy()))
    offset+=len(df)
    del df
assert set(rows)==needed
rawA=np.array([rows[p[1]] for p in pairs])
rawB=np.array([rows[p[2]] for p in pairs])
diff=~((rawA==rawB)|(np.isnan(rawA)&np.isnan(rawB)))
prep=s["prep"]
def transform_steps(raw):
    frame=pd.DataFrame(raw,columns=keep,dtype=np.float64)
    imputed=prep.named_steps["impute"].transform(frame)
    filtered=prep.named_steps["variance"].transform(imputed)
    scaled=prep.named_steps["scale"].transform(filtered)
    return imputed,filtered,scaled
ia,fa,sa=transform_steps(rawA)
ib,fb,sb=transform_steps(rawB)
detail=[]
for i,p in enumerate(pairs):
    differing=[keep[j] for j in np.flatnonzero(diff[i])]
    if not p[3]: cause="hash_collision"
    elif np.array_equal(rawA[i],rawB[i],equal_nan=True): cause="raw_duplicate"
    elif np.array_equal(ia[i],ib[i]): cause="imputation"
    elif np.array_equal(fa[i],fb[i]): cause="constant_feature_removal"
    elif np.array_equal(sa[i],sb[i]): cause="float64_rounding"
    elif np.array_equal(sa[i].astype(np.float32),sb[i].astype(np.float32)): cause="float32_rounding"
    else: cause="float32_intermediate_rounding"
    detail.append({"split_pair":p[0],"cause":cause,"differing_features":"; ".join(differing)})
table=pd.DataFrame(detail)
summary=table.groupby(["split_pair","cause"]).size().unstack(fill_value=0)
print(summary.to_string())
print("Affected columns:",Counter(c for x in table.differing_features for c in x.split("; ") if c))
table.to_csv(out/"transformed_overlap_diagnostic.csv",index=False)
summary.to_csv(out/"transformed_overlap_causes.csv")
