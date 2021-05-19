import numpy as np
import pytest
from engine import analyze,fit,panel,deciles,monthly,ranks


def test_hac():
    y=np.array([1,4,7,3,2,7,2,5.])
    e=y-y.mean()
    variance=(e@e+2*sum((1-j/4)*(e[j:]@e[:-j]) for j in range(1,4)))/len(y)**2
    assert fit(np.ones((len(y),1)),y,3).bse[0]**2==pytest.approx(variance)
    with pytest.raises(ValueError):
        fit(np.ones((len(y),2)),y,3)


def test_premium():
    fm,ff,tests,d,ic,spread=analyze(123,240,300,45)
    assert fm.loc["Value score","Mean bp"]==pytest.approx(45,abs=4)
    assert ff.loc["Alpha","Estimate"]>0 and ic.mean()>0
    np.testing.assert_allclose(spread,d[:,-1]-d[:,0])
    p=np.sort(tests["p"])
    np.testing.assert_allclose(np.sort(tests.q),np.minimum.accumulate((p*10/np.arange(1,11))[::-1])[::-1])
    assert tests.iloc[0]["Pass 5%"]


def test_timing():
    data=panel()
    for a,b in zip(data,panel()):
        np.testing.assert_array_equal(a,b)
    f=data[2].copy()
    f[60:]+=.01
    z,_,_,r=panel(external=f)
    np.testing.assert_array_equal(data[0],z)
    np.testing.assert_allclose(data[3][:60],r[:60])
    with pytest.raises(ValueError):
        ranks(np.ones((2,10)))
    tied=np.zeros((2,20))
    np.testing.assert_allclose(deciles(tied,np.tile(np.arange(20),(2,1)))[0],np.arange(0,20,2)+.5)


def test_local_factors():
    raw=",Mkt-RF,SMB,HML,RF\n"+"\n".join(f"{2000+i//12}{i%12+1:02},1,2,-3,0.1" for i in range(60))
    np.testing.assert_allclose(monthly(raw.encode())[0],[.01,.02,-.03])
    for bad in ("",raw.replace("200002","200003"),raw.replace(",2,",",NaN,"),raw.replace(",1,",",-99.99,")):
        with pytest.raises(ValueError):
            monthly(bad.encode())
    with pytest.raises(ValueError):
        analyze(external=np.zeros((120,3)))
