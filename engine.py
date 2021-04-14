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


def panel(seed=12,months=120,assets=100,premium=30,external=None):
    if not 60<=months<=600 or not 50<=assets<=1000 or assets%10 or not -200<=premium<=200:
        raise ValueError("Invalid panel size or premium")
    rng=np.random.default_rng(seed)
    beta=rng.normal([1.,0,0],[.3,.45,.4],(assets,3))
    z=rng.standard_normal((months,assets))
    for i in range(1,months):
        z[i]=.8*z[i-1]+.6*z[i]
    z=(z-z.mean(1,keepdims=True))/z.std(1,keepdims=True)
    factors=rng.normal([.005,.002,.002],[.045,.026,.031],(months,3))
    if external is not None:
        if external.shape[0]<months or external.shape[1:]!=(3,) or not np.isfinite(external).all():
            raise ValueError("Insufficient monthly factors for this sample")
        factors=external[-months:]
    noise=rng.standard_normal((months,assets))*.035
    # Row t holds a score known at formation and the NEXT month's response.
    returns=factors@beta.T+z*premium/10000+noise
    return z,beta,factors,returns


def fit(x,y,lag):
    if not 0<=lag<len(y) or np.linalg.matrix_rank(x)!=x.shape[1]:
        raise ValueError("Invalid HAC lag or rank-deficient regression")
    return OLS(y,x).fit(cov_type="HAC",cov_kwds={"maxlags":lag,"use_correction":False},use_t=False)


def stability(ic, spread, window):
    """Trailing descriptive estimates. Preserve missing warmup rows."""
    ic,spread=np.asarray(ic,float),np.asarray(spread,float)
    if (ic.ndim!=1 or spread.shape!=ic.shape or not isinstance(window,int)
            or not 2<=window<=len(ic)//2 or not np.isfinite(spread).all()
            or not np.isfinite(ic).all() or np.any(np.abs(ic)>1+1e-12)):
        raise ValueError("Choose two complete windows of valid monthly observations")
    frame=pd.DataFrame({"Rank IC":ic,"Spread":spread},index=pd.RangeIndex(1,len(ic)+1,name="Month"))
    result=frame.rolling(window,min_periods=window).mean()
    result["Positive share"]=frame["Rank IC"].gt(0).rolling(window).mean()
    return result


def ranks(z):
    r=rankdata(z,axis=1)
    if np.any(r.std(axis=1)==0):
        raise ValueError("Constant cross-section")
    return (r-r.mean(1,keepdims=True))/r.std(1,keepdims=True)


def deciles(z,y):
    idx=np.argsort(z,axis=1,kind="stable")
    return np.take_along_axis(y,idx,axis=1).reshape(len(y),10,-1).mean(2)


def analyze(seed=12,months=120,assets=100,premium=30,lag=3,external=None):
    z,beta,f,y=panel(seed,months,assets,premium,external)
    coeff=[]
    base=np.column_stack((np.ones(assets),beta))
    for signal,obs in zip(z,y):
        b,_,rank,_=np.linalg.lstsq(np.column_stack((base,signal)),obs,rcond=None)
        if rank!=5:
            raise ValueError("Rank-deficient exposures")
        coeff.append(b)
    coeff=np.array(coeff)
    one=np.ones((months,1))
    estimates=[]
    for key,series in zip(["Intercept",*FACTORS,"Value score"],coeff.T):
        stat=fit(one,series,lag)
        estimates.append([key,stat.params[0]*10000,stat.bse[0]*10000,stat.tvalues[0]])
    fm=pd.DataFrame(estimates,columns=["Exposure","Mean bp","HAC SE bp","z"]).set_index("Exposure")
    buckets=deciles(z,y)
    spread=buckets[:,-1]-buckets[:,0]
    ff=fit(np.column_stack((one,f)),spread,lag)
    time=pd.DataFrame({"Estimate":ff.params,"HAC SE":ff.bse,"z":ff.tvalues},index=["Alpha",*FACTORS])
    yr=ranks(y)
    def ic(sig):
        return (ranks(sig)*yr).mean(axis=1)
    true_ic=ic(z)
    rng=np.random.default_rng(seed+73001)
    tests=[]
    for i in range(10):
        series=true_ic if i==0 else ic(rng.standard_normal(z.shape))
        stat=fit(one,series,lag)
        tests.append(["Value score" if i==0 else f"Placebo {i}",series.mean(),stat.pvalues[0]])
    table=pd.DataFrame(tests,columns=["Signal","Mean IC","p"]).set_index("Signal")
    reject,adjusted,_,_=multipletests(table["p"],alpha=.05,method="fdr_bh")
    table["q"]=adjusted
    table["Pass 5%"]=reject
    return fm,time,table,buckets,true_ic,spread
