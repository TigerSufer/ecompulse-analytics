from __future__ import annotations
from dataclasses import dataclass
from typing import Dict
import numpy as np
import pandas as pd
from .config import Config

CATEGORIES=np.array(["food","hotel","entertainment","beauty","electronics","apparel","family","travel"])
CHANNELS=np.array(["recommendation_feed","search","following","paid_ads","other"])
DEVICES=np.array(["Android","iOS","Web"])
CITY_TIERS=np.array(["T1","T2","T3","T4"])
AGE_GROUPS=np.array(["18-24","25-30","31-35","36-45","46+"])
GENDERS=np.array(["female","male","unknown"])
MEMBERSHIP=np.array(["normal","silver","gold","platinum"])

@dataclass
class GeneratedData:
    users: pd.DataFrame; items: pd.DataFrame; contents: pd.DataFrame; experiment_assignments: pd.DataFrame; impressions: pd.DataFrame; event_log: pd.DataFrame; orders: pd.DataFrame

def _sigmoid(x: np.ndarray)->np.ndarray:
    return 1/(1+np.exp(-np.clip(x,-30,30)))

def _weighted_date_offsets(rng:np.random.Generator,days:int,n:int)->np.ndarray:
    offsets=np.arange(days); weekday=np.array([.92,.95,1,1.03,1.12,1.25,1.18]); trend=1+.0025*offsets
    promo=1+.22*np.exp(-((offsets-int(days*.82))**2)/(2*2.3**2)); w=weekday[offsets%7]*trend*promo; w/=w.sum()
    return rng.choice(offsets,size=n,p=w)

def generate_data(cfg:Config)->GeneratedData:
    rng=np.random.default_rng(cfg.project.seed); start=pd.Timestamp(cfg.data.start_date)
    n_users=cfg.data.users; user_ids=np.array([f"U{i:07d}" for i in range(1,n_users+1)])
    activity=np.clip(rng.gamma(1.8,1,size=n_users),.1,None); uw=activity/activity.sum()
    users=pd.DataFrame({
        "user_id":user_ids,"register_date":start-pd.to_timedelta(rng.integers(7,720,n_users),unit="D"),
        "city_tier":rng.choice(CITY_TIERS,n_users,p=[.24,.33,.28,.15]),"age_group":rng.choice(AGE_GROUPS,n_users,p=[.24,.31,.21,.17,.07]),
        "gender":rng.choice(GENDERS,n_users,p=[.49,.48,.03]),"preferred_device":rng.choice(DEVICES,n_users,p=[.66,.30,.04]),
        "acquisition_channel":rng.choice(["organic","creator","paid","referral","offline"],n_users,p=[.36,.21,.22,.14,.07]),
        "membership_level":rng.choice(MEMBERSHIP,n_users,p=[.68,.18,.10,.04]),"interest_category":rng.choice(CATEGORIES,n_users),
        "price_sensitivity":np.round(rng.beta(2.2,2,n_users),4),"activity_score":np.round(activity,4)})
    n_items=cfg.data.items; item_ids=np.array([f"I{i:06d}" for i in range(1,n_items+1)])
    item_cat=rng.choice(CATEGORIES,n_items,p=[.25,.10,.15,.10,.10,.12,.09,.09])
    anchor={"food":88,"hotel":520,"entertainment":160,"beauty":210,"electronics":780,"apparel":260,"family":180,"travel":950}
    prices=np.clip(rng.lognormal(np.log(np.array([anchor[x] for x in item_cat])),.38),15,5000)
    items=pd.DataFrame({"item_id":item_ids,"merchant_id":[f"M{x:05d}" for x in rng.integers(1,max(60,n_items//2),n_items)],"category":item_cat,
        "city_tier":rng.choice(CITY_TIERS,n_items,p=[.28,.34,.25,.13]),"price":np.round(prices,2),
        "discount_rate":np.round(rng.choice([0,.05,.10,.15,.20],n_items,p=[.24,.18,.30,.18,.10]),2),
        "item_quality":np.round(rng.beta(4.5,2,n_items),4),"commission_rate":np.round(rng.uniform(.03,.18,n_items),4)})
    n_contents=cfg.data.contents; content_ids=np.array([f"C{i:07d}" for i in range(1,n_contents+1)])
    iw=items.item_quality.to_numpy()+.15; iw/=iw.sum(); c_item_idx=rng.choice(np.arange(n_items),n_contents,p=iw)
    contents=pd.DataFrame({"content_id":content_ids,"creator_id":[f"CR{x:05d}" for x in rng.integers(1,max(120,n_contents//3),n_contents)],
        "item_id":item_ids[c_item_idx],"video_duration_sec":rng.integers(8,121,n_contents),"content_quality":np.round(rng.beta(4,2.2,n_contents),4),
        "publish_date":start-pd.to_timedelta(rng.integers(0,120,n_contents),unit="D")})
    assignment=np.where(rng.random(n_users)<cfg.experiment.treatment_share,"treatment","control")
    assignments=pd.DataFrame({"experiment_id":cfg.experiment.id,"user_id":user_ids,"variant":assignment,"assigned_at":start+pd.to_timedelta(cfg.experiment.start_day-1,unit="D")})
    n=cfg.data.impressions; uidx=rng.choice(np.arange(n_users),n,p=uw); day=_weighted_date_offsets(rng,cfg.data.days,n)
    hw=np.array([.3,.2,.15,.12,.12,.18,.35,.65,.75,.70,.65,.72,.80,.72,.68,.72,.88,1.10,1.38,1.55,1.48,1.18,.82,.50]); hw/=hw.sum()
    hours=rng.choice(np.arange(24),n,p=hw); minutes=rng.integers(0,60,n); seconds=rng.integers(0,60,n)
    etime=start+pd.to_timedelta(day,unit="D")+pd.to_timedelta(hours,unit="h")+pd.to_timedelta(minutes,unit="m")+pd.to_timedelta(seconds,unit="s")
    cw=contents.content_quality.to_numpy()+.20; cw/=cw.sum(); cidx=rng.choice(np.arange(n_contents),n,p=cw); cc=contents.iloc[cidx].reset_index(drop=True)
    item_lookup=pd.Series(np.arange(n_items),index=items.item_id).to_dict(); iidx=np.array([item_lookup[x] for x in cc.item_id.to_numpy()])
    channel=rng.choice(CHANNELS,n,p=[.60,.16,.10,.09,.05]); device=np.where(rng.random(n)<.83,users.preferred_device.to_numpy()[uidx],rng.choice(DEVICES,n,p=[.65,.30,.05]))
    position=np.clip(rng.geometric(.17,n),1,30); variant=assignment[uidx]; post=day>=(cfg.experiment.start_day-1); treatment=((variant=="treatment")&post).astype(float)
    interest=users.interest_category.to_numpy()[uidx]; cat=items.category.to_numpy()[iidx]; imatch=(interest==cat).astype(float)
    cmatch=(users.city_tier.to_numpy()[uidx]==items.city_tier.to_numpy()[iidx]).astype(float); cq=cc.content_quality.to_numpy(float); iq=items.item_quality.to_numpy()[iidx]
    price=items.price.to_numpy()[iidx]; discount=items.discount_rate.to_numpy()[iidx]; ps=users.price_sensitivity.to_numpy()[uidx]
    pplay=_sigmoid(.20+1.35*(cq-.5)+pd.Series(channel).map({"recommendation_feed":.22,"search":.10,"following":.30,"paid_ads":-.08,"other":-.04}).to_numpy()-.018*position)
    played=rng.random(n)<pplay
    bug=(day==cfg.anomaly.bug_day)&(device==cfg.anomaly.bug_device)&(channel==cfg.anomaly.bug_channel)
    clogit=-3.05+.62*played+1.25*(cq-.5)+.95*(iq-.5)+.58*imatch+.17*cmatch-.095*np.log1p(position)+pd.Series(channel).map({"recommendation_feed":.08,"search":.46,"following":.13,"paid_ads":-.10,"other":-.18}).to_numpy()+np.where(bug,np.log(max(1e-4,1-cfg.anomaly.click_loss)),0)
    pclick=np.clip(_sigmoid(clogit)*(1+cfg.experiment.expected_ctr_lift*treatment),0,.95); clicked=played&(rng.random(n)<pclick)
    duration=cc.video_duration_sec.to_numpy(int); wr=np.clip(rng.beta(2.2+2*cq,2.4,n)+.08*imatch,0,1.25); watch=np.where(played,np.minimum(duration,duration*wr),0); watch_ratio=np.where(duration>0,watch/duration,0)
    padd=_sigmoid(-2.05+1.05*imatch+.52*discount-.42*ps*np.log1p(price/100)); added=clicked&(rng.random(n)<padd)
    promo=(day>=int(cfg.data.days*.80))&(day<=int(cfg.data.days*.86))&(cat=="food")
    porder=_sigmoid(-3.12+1.48*added+.62*imatch+.58*iq+.75*discount-.48*ps*np.log1p(price/150)+.35*promo)
    porder=np.clip(porder*(1+cfg.experiment.expected_cvr_lift*treatment),0,.90); ordered=clicked&(rng.random(n)<porder); paid=ordered&(rng.random(n)<(.92+.025*iq))
    qty=np.where(paid,rng.choice([1,2,3],n,p=[.88,.10,.02]),0); gross=np.where(paid,price*qty*(1-discount),0); refunded=paid&(rng.random(n)<(.045+.035*(1-iq)))
    refund=np.where(refunded,gross*rng.uniform(.75,1,n),0)
    sb=(pd.Series(etime).dt.floor("30min").astype("int64")//10**9).to_numpy(); session=np.array([f"S{u[1:]}_{b}" for u,b in zip(user_ids[uidx],sb)])
    impids=np.array([f"IMP{i:010d}" for i in range(1,n+1)])
    impressions=pd.DataFrame({"impression_id":impids,"event_time":pd.to_datetime(etime),"event_date":pd.to_datetime(etime).date.astype(str),"user_id":user_ids[uidx],"session_id":session,
        "content_id":cc.content_id.to_numpy(),"item_id":cc.item_id.to_numpy(),"category":cat,"channel":channel,"device":device,"position":position,"experiment_id":cfg.experiment.id,
        "variant":variant,"experiment_phase":np.where(post,"post","pre"),"played":played.astype(int),"clicked":clicked.astype(int),"added_cart":added.astype(int),"ordered":ordered.astype(int),
        "paid":paid.astype(int),"refunded":refunded.astype(int),"video_duration_sec":duration,"watch_seconds":np.round(watch,2),"watch_ratio":np.round(watch_ratio,4),"quantity":qty.astype(int),
        "gross_amount":np.round(gross,2),"refund_amount":np.round(refund,2),"net_gmv":np.round(gross-refund,2)}).sort_values("event_time",ignore_index=True)
    frames=[]; specs:Dict[str,str|None]={"impression":None,"play":"played","click":"clicked","add_cart":"added_cart","order":"ordered","pay":"paid","refund":"refunded"}; offsets={"impression":0,"play":1,"click":3,"add_cart":8,"order":20,"pay":24,"refund":48*60}
    base=["impression_id","user_id","session_id","content_id","item_id","category","channel","device","experiment_id","variant","experiment_phase"]
    for et,flag in specs.items():
        sub=impressions if flag is None else impressions.loc[impressions[flag]==1]; fr=sub[base].copy(); fr["event_type"]=et; fr["event_time"]=pd.to_datetime(sub.event_time)+pd.to_timedelta(offsets[et],unit="m"); fr["event_date"]=fr.event_time.dt.date.astype(str)
        fr["event_value"]=np.where(et=="pay",sub.gross_amount.to_numpy(),np.where(et=="refund",sub.refund_amount.to_numpy(),1.0)); frames.append(fr)
    event_log=pd.concat(frames,ignore_index=True).sort_values("event_time",ignore_index=True); event_log.insert(0,"event_id",[f"EV{i:011d}" for i in range(1,len(event_log)+1)])
    pr=impressions.loc[impressions.paid==1].copy(); orders=pd.DataFrame({"order_id":[f"O{i:09d}" for i in range(1,len(pr)+1)],"impression_id":pr.impression_id.to_numpy(),"user_id":pr.user_id.to_numpy(),"item_id":pr.item_id.to_numpy(),
        "order_time":pd.to_datetime(pr.event_time)+pd.to_timedelta(24,unit="m"),"order_date":pr.event_date.to_numpy(),"quantity":pr.quantity.to_numpy(),"gross_amount":pr.gross_amount.to_numpy(),"refund_amount":pr.refund_amount.to_numpy(),"net_gmv":pr.net_gmv.to_numpy(),"refund_flag":pr.refunded.to_numpy(),"variant":pr.variant.to_numpy()})
    return GeneratedData(users,items,contents,assignments,impressions,event_log,orders)
