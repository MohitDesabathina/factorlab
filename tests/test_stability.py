import numpy as np
import pytest
from engine import stability

def test_causal_and_nonoverlapping():
    x=np.r_[np.ones(12)*.1,np.ones(12)*-.2]
    r=stability(x,x/10,12)
    assert r.iloc[:11].isna().all().all()
    np.testing.assert_allclose(r.iloc[11],[.1,.01,1])
    np.testing.assert_allclose(r.iloc[-1],[-.2,-.02,0])
    x[-1]=0
    np.testing.assert_allclose(stability(x,x/10,12).iloc[:-1],r.iloc[:-1])
    with pytest.raises(ValueError):
        stability(x,x,13)
    x[-1]=np.nan
    with pytest.raises(ValueError):
        stability(x,x,12)
