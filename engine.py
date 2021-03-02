"""Synthetic excess returns and known-exposure Fama–MacBeth estimates."""
import csv
import io
import re
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests

FACTORS=["Mkt-RF","SMB","HML"]

def monthly(raw):
    if len(raw)>2_000_000:
        raise ValueError("CSV exceeds 2 MB")
    try:
        rows=csv.reader(io.StringIO(raw.decode("utf-8-sig")),strict=True)
        for row in rows:
            if [s.strip() for s in row[1:]]==FACTORS+["RF"]:
                break
        else:
            raise ValueError
        months=[]
        data=[]
        for row in rows:
            if not row or not any(x.strip() for x in row):
                break
            if len(row)!=5 or not re.fullmatch(r"[0-9]{6}",row[0].strip()):
                raise ValueError
            y,m=divmod(int(row[0]),100)
            if not 1900<=y<=2100 or not 1<=m<=12 or months and months[-1]+1!=12*y+m:
                raise ValueError
            months.append(12*y+m)
            data.append([float(x) for x in row[1:]])
        a=np.asarray(data)
        if len(a)<60 or not np.isfinite(a).all() or abs(a).max()>=90:
            raise ValueError
        return a[:,:3]/100
    except (ValueError,csv.Error):
        raise ValueError("Use contiguous monthly YYYYMM,Mkt-RF,SMB,HML,RF rows in percent with no missing values.") from None


