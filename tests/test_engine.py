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


