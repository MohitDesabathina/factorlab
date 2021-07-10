import streamlit as st
import numpy as np
import pandas as pd
from engine import analyze,monthly,stability
from controls import controls

st.set_page_config(page_title="FactorLab",layout="wide")
st.caption("FACTORLAB    /    SYNTHETIC PANEL")
st.title("Does the signal survive?")
st.write("Rank stocks at formation, then measure next month’s excess returns. Compare the estimated value premium with the input.")
params,upload=controls({
 "seed":("Seed",0,99999,12,1),"premium":("Monthly premium (bp)",-200,200,30,1),
 "assets":("Stocks",50,1000,100,10),"months":("Months",60,600,120,12),
 "lag":("Newey–West lags",0,24,3,1)
},"Optional monthly French factor CSV · percentage points")
try:
    external=None if upload is None else monthly(upload.getvalue())
    key=(tuple(params.items()),None if external is None else external.tobytes())
    if st.session_state.get("panel_key")!=key:
        st.session_state.panel_result=analyze(**params,external=external)
        st.session_state.panel_key=key
    fm,ff,tests,d,ic,spread=st.session_state.panel_result
except (ValueError,np.linalg.LinAlgError) as err:
    st.error(str(err))
    st.stop()
v=fm.loc["Value score"]
a,b,c=st.columns(3)
a.metric("Estimated premium",f'{v["Mean bp"]:.2f} bp')
b.metric("Planted premium",f'{params["premium"]} bp')
c.metric("Mean rank IC",f'{ic.mean():.3f}')
st.subheader("Next-month return by decile")
st.caption("Average excess return in basis points · 1 is the lowest score and 10 is the highest.")
st.bar_chart(pd.DataFrame({"Decile":np.arange(1,11),"Mean bp":10000*d.mean(axis=0)}),x="Decile",y="Mean bp",height=260,color="#158477")
st.caption(f"High minus low · {spread.mean()*10000:.2f} bp per month · {len(d)} months · {params['assets']} synthetic stocks")
st.subheader("Signal stability")
window=st.selectbox("Trailing months",[12,24,30])
rolling=stability(ic,spread,window)
pair=rolling.iloc[[-1-window,-1]].copy()
pair.index=["Previous window","Latest window"]
if pair["Rank IC"].prod()<0:
    st.warning("Mean rank IC changed sign between the two latest non-overlapping windows.")
st.line_chart(rolling[["Rank IC"]].dropna(),height=190)
st.table(pair.rename(columns={"Spread":"Monthly spread"}).map(lambda v:f"{v:.2%}"))
st.caption("Each point uses only the trailing months shown. Positive share counts months with rank IC above zero. Adjacent points overlap. These comparisons are descriptive and do not replace the full-sample tests.")
st.download_button("Download rolling estimates",rolling.to_csv(),"stability.csv","text/csv")
st.subheader("Fama–MacBeth estimates")
st.write(f"Cross-sectional OLS uses known exposures and a standardized score. Time averages use Bartlett HAC errors with {params['lag']} lags. The z statistics use a normal approximation.")
st.table(fm.round(4))
st.subheader("Three-factor regression")
st.write("The dependent series is the equal-weight top-minus-bottom decile return. Alpha is a monthly decimal. Other coefficients are factor loadings.")
st.table(ff.round(5))
st.subheader("Discovery control")
st.caption("Two-sided HAC tests of average rank IC. Benjamini–Hochberg adjusts the ten p values together. The nine placebos use independent random scores.")
st.table(tests.map(lambda v:f"{v:.4g}" if isinstance(v,float) else v))
st.line_chart(pd.DataFrame({"Rank IC":ic}),height=190)
st.download_button("Download monthly diagnostics",pd.DataFrame({"Rank IC":ic,"Spread":spread}).to_csv(index_label="Month"),"diagnostics.csv")
st.write("Synthetic responses demonstrate estimator behavior. Even with imported factors these are simulated stocks, with no trading costs or claims about market performance.")
