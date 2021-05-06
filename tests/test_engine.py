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


