from __future__ import annotations
import math
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.stats import chi2,norm,ttest_ind
from .database import query_df
@dataclass(frozen=True)
class ProportionTestResult:
    control_rate:float; treatment_rate:float; absolute_lift:float; relative_lift:float; z_stat:float; p_value:float; ci_low:float; ci_high:float
def two_proportion_z_test(sc,nc,st,nt,alpha=.05):
    pc=sc/nc; pt=st/nt; pooled=(sc+st)/(nc+nt); sep=math.sqrt(max(1e-15,pooled*(1-pooled)*(1/nc+1/nt))); z=(pt-pc)/sep; pv=2*(1-norm.cdf(abs(z))); seu=math.sqrt(max(1e-15,pc*(1-pc)/nc+pt*(1-pt)/nt)); crit=norm.ppf(1-alpha/2); d=pt-pc
    return ProportionTestResult(pc,pt,d,d/pc if pc else float("nan"),z,pv,d-crit*seu,d+crit*seu)
def required_sample_size_for_proportion(baseline,relative_mde,alpha=.05,power=.8):
    p1=baseline;p2=baseline*(1+relative_mde);pb=(p1+p2)/2;za=norm.ppf(1-alpha/2);zb=norm.ppf(power);return math.ceil((za*math.sqrt(2*pb*(1-pb))+zb*math.sqrt(p1*(1-p1)+p2*(1-p2)))**2/(p2-p1)**2)
def analyze_experiment(conn,expected_treatment_share=.5):
    u=query_df(conn,"SELECT user_id,variant,COUNT(*) impressions,SUM(clicked) clicks,SUM(paid) paid_orders,SUM(net_gmv) net_gmv,CASE WHEN SUM(clicked)>0 THEN 1 ELSE 0 END clicked_user,CASE WHEN SUM(paid)>0 THEN 1 ELSE 0 END buyer FROM dwd_impression_detail WHERE experiment_phase='post' GROUP BY user_id,variant")
    a=u.groupby("variant").agg(users=("user_id","nunique"),impressions=("impressions","sum"),clicks=("clicks","sum"),paid_orders=("paid_orders","sum"),net_gmv=("net_gmv","sum"),clicked_users=("clicked_user","sum"),buyers=("buyer","sum")); c=a.loc["control"];t=a.loc["treatment"]; rows=[]
    for metric,sc,nc,st,nt in [("CTR",c.clicks,c.impressions,t.clicks,t.impressions),("user_click_rate",c.clicked_users,c.users,t.clicked_users,t.users),("buyer_rate",c.buyers,c.users,t.buyers,t.users)]:
        r=two_proportion_z_test(int(sc),int(nc),int(st),int(nt)); rows.append({"metric":metric,"control":r.control_rate,"treatment":r.treatment_rate,"absolute_lift":r.absolute_lift,"relative_lift":r.relative_lift,"test_stat":r.z_stat,"p_value":r.p_value,"ci_low":r.ci_low,"ci_high":r.ci_high,"significant_0_05":r.p_value<.05})
    cr=u[u.variant=="control"].net_gmv.to_numpy(float);tr=u[u.variant=="treatment"].net_gmv.to_numpy(float);stat,p=ttest_ind(tr,cr,equal_var=False);mc=cr.mean();mt=tr.mean();se=math.sqrt(cr.var(ddof=1)/len(cr)+tr.var(ddof=1)/len(tr));d=mt-mc
    rows.append({"metric":"revenue_per_user","control":mc,"treatment":mt,"absolute_lift":d,"relative_lift":d/mc,"test_stat":float(stat),"p_value":float(p),"ci_low":d-1.96*se,"ci_high":d+1.96*se,"significant_0_05":p<.05})
    total=c.users+t.users;exp=np.array([total*(1-expected_treatment_share),total*expected_treatment_share]);obs=np.array([c.users,t.users]);chi=float(((obs-exp)**2/exp).sum());srm=float(1-chi2.cdf(chi,1));n=required_sample_size_for_proportion(float(c.clicks/c.impressions),.08)
    diag=pd.DataFrame([{"diagnostic":"control_users","value":int(c.users),"interpretation":"observed"},{"diagnostic":"treatment_users","value":int(t.users),"interpretation":"observed"},{"diagnostic":"SRM_chi_square","value":chi,"interpretation":"smaller is better"},{"diagnostic":"SRM_p_value","value":srm,"interpretation":"pass when >= 0.05"},{"diagnostic":"required_impressions_per_group_for_8pct_relative_CTR_MDE","value":n,"interpretation":"80% power, alpha=0.05"}])
    return pd.DataFrame(rows),diag
