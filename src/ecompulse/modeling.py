from __future__ import annotations
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,log_loss,roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.tree import DecisionTreeClassifier
from .database import query_df
CAT=["category","channel","device","variant","user_city_tier","age_group","membership_level","user_lifecycle"]
NUM=["position","video_duration_sec","watch_ratio","price","discount_rate","item_quality","content_quality","price_sensitivity"]
def train_ctr_models(conn,model_dir=None):
    df=query_df(conn,"SELECT event_date,clicked,category,channel,device,variant,user_city_tier,age_group,membership_level,user_lifecycle,position,video_duration_sec,watch_ratio,price,discount_rate,item_quality,content_quality,price_sensitivity FROM dwd_impression_detail ORDER BY event_date,impression_id")
    dates=sorted(df.event_date.unique());split=dates[max(1,int(len(dates)*.8))-1];train=df[df.event_date<=split];test=df[df.event_date>split];Xtr=train[CAT+NUM];ytr=train.clicked.astype(int);Xte=test[CAT+NUM];yte=test.clicked.astype(int)
    cat=Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore",sparse_output=True))]);num=Pipeline([("imputer",SimpleImputer(strategy="median")),("scale",StandardScaler())]);prep=ColumnTransformer([("categorical",cat,CAT),("numeric",num,NUM)])
    models={"logistic_regression":LogisticRegression(max_iter=500,class_weight="balanced",C=.8),"decision_tree":DecisionTreeClassifier(max_depth=7,min_samples_leaf=200,class_weight="balanced",random_state=42)};rows=[];fit={}
    for name,est in models.items():
        pipe=Pipeline([("preprocess",prep),("model",est)]);pipe.fit(Xtr,ytr);prob=pipe.predict_proba(Xte)[:,1];pred=(prob>=.5).astype(int);rows.append({"model":name,"train_rows":len(train),"test_rows":len(test),"split_date":split,"positive_rate_test":float(yte.mean()),"roc_auc":float(roc_auc_score(yte,prob)),"log_loss":float(log_loss(yte,prob)),"accuracy_at_0_5":float(accuracy_score(yte,pred))});fit[name]=pipe
    log=fit["logistic_regression"];names=log.named_steps["preprocess"].get_feature_names_out();coefs=log.named_steps["model"].coef_[0];imp=pd.DataFrame({"feature":names,"coefficient":coefs,"abs_importance":np.abs(coefs)}).sort_values("abs_importance",ascending=False).head(30).reset_index(drop=True)
    if model_dir:
        p=Path(model_dir);p.mkdir(parents=True,exist_ok=True)
        for name,pipe in fit.items(): joblib.dump(pipe,p/f"{name}.joblib")
    return pd.DataFrame(rows),imp
