from collections import Counter,defaultdict
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.metrics.pairwise import cosine_similarity
from .database import query_df
def evaluate_item_cf(conn,k=10,max_users=3000):
    inter=query_df(conn,"SELECT user_id,item_id,MAX(event_time) last_click_time,COUNT(*) click_count FROM dwd_impression_detail WHERE clicked=1 GROUP BY user_id,item_id ORDER BY user_id,last_click_time");meta=query_df(conn,"SELECT item_id,category FROM raw_items");catmap=dict(zip(meta.item_id,meta.category));uc=inter.groupby("user_id").item_id.nunique();elig=uc[uc>=2].index;inter=inter[inter.user_id.isin(elig)].copy();selected=uc.loc[elig].sort_values(ascending=False).head(max_users).index;inter=inter[inter.user_id.isin(selected)].sort_values(["user_id","last_click_time"]);hold=inter.groupby("user_id").tail(1).index;test=inter.loc[hold,["user_id","item_id"]].rename(columns={"item_id":"holdout_item"});train=inter.drop(index=hold)
    users=sorted(train.user_id.unique());items=sorted(inter.item_id.unique());ui={u:i for i,u in enumerate(users)};ii={x:i for i,x in enumerate(items)};icat=np.array([catmap.get(x,"unknown") for x in items]);r=train.user_id.map(ui).to_numpy();c=train.item_id.map(ii).to_numpy();mat=csr_matrix((np.ones(len(train),dtype=np.float32),(r,c)),shape=(len(users),len(items)));mat.data[:]=1;sim=cosine_similarity(mat.T,dense_output=True);np.fill_diagonal(sim,0);pop=np.asarray(mat.sum(axis=0)).ravel().astype(float);pn=np.log1p(pop);pn/=max(pn.max(),1)
    seen=defaultdict(set);cc=defaultdict(Counter)
    for x in train.itertuples(index=False): idx=ii[x.item_id];seen[x.user_id].add(idx);cc[x.user_id][catmap.get(x.item_id,"unknown")]+=1
    names=["global_popularity","item_item_collaborative_filtering","category_popularity_hybrid","hybrid_itemcf_category"];hits={x:[] for x in names};rr={x:[] for x in names};cov={x:set() for x in names};examples=[]
    def top(score,s):
        score=score.copy();
        if s: score[list(s)]=-np.inf
        cnt=min(k,len(score)-len(s));
        if cnt<=0:return np.array([],dtype=int)
        a=np.argpartition(-score,cnt-1)[:cnt];return a[np.argsort(-score[a])]
    for x in test.itertuples(index=False):
        if x.user_id not in ui or x.holdout_item not in ii:continue
        s=seen[x.user_id];target=ii[x.holdout_item];cf=sim[list(s)].sum(axis=0) if s else pn.copy();
        if np.nanmax(cf)>0:cf=cf/np.nanmax(cf)
        cnt=cc[x.user_id];mx=max(cnt.values()) if cnt else 1;aff=np.array([cnt.get(cat,0)/mx for cat in icat],float);scores={"global_popularity":pn,"item_item_collaborative_filtering":cf,"category_popularity_hybrid":.72*aff+.28*pn,"hybrid_itemcf_category":.35*cf+.45*aff+.20*pn};recs={m:top(sc,s) for m,sc in scores.items()}
        for m,a in recs.items():pos=np.where(a==target)[0];h=int(len(pos)>0);hits[m].append(h);rr[m].append(1/(int(pos[0])+1) if h else 0);cov[m].update(a.tolist())
        a=recs["category_popularity_hybrid"];examples.append({"user_id":x.user_id,"holdout_item":x.holdout_item,"holdout_category":catmap.get(x.holdout_item),f"hybrid_hit_at_{k}":int(target in a),"recommended_items":",".join(items[j] for j in a)})
    summary=pd.DataFrame([{"model":m,"eligible_users":len(hits[m]),"items":len(items),f"hit_rate_at_{k}":float(np.mean(hits[m])),f"mrr_at_{k}":float(np.mean(rr[m])),"catalog_coverage":len(cov[m])/len(items)} for m in names]).sort_values(f"hit_rate_at_{k}",ascending=False).reset_index(drop=True)
    return summary,pd.DataFrame(examples).head(50)
