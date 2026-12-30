# Build ordered journeys and infer day rollovers from consecutive events.
import csv,sys,json,gzip,pickle,collections
import numpy as np
from sklearn.model_selection import GroupShuffleSplit
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor,GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import r2_score
from xgboost import XGBRegressor
raw=collections.defaultdict(list); names={}; codes={}
def minute(t):
 h,m,s=map(int,t.split(':'));return h*60+m
for r in csv.DictReader(open(sys.argv[1])):
 c=r['Station_Code'].strip();names[c]=r['Station_Name'].strip();j=codes.setdefault(c,len(codes))
 raw[int(r['Train_No'])].append([int(r['SN']),j,int(r['Distance']),minute(r['Arrival_time']),minute(r['Departure_Time'])])
routes={};X=[];Y=[];ids=[];groups=[]
for k,R in sorted(raw.items()):
 R.sort();duration=0;valid=True
 for a,b in zip(R,R[1:]):
  leg=(b[3]-a[4])%1440;wait=(b[4]-b[3])%1440 if b is not R[-1] else 0
  duration+=leg+wait
  if b[0]!=a[0]+1 or b[2]<a[2] or wait>180 or leg>720 or (b[2]-a[2])*60>200*leg:valid=False
 d=R[-1][2]-R[0][2]
 valid=valid and duration>0 and 5*duration<=60*d<=180*duration and d>0
 routes[k]=[duration if valid else None,[a[1] for a in R],[a[2]-R[0][2] for a in R]]
 if valid:
  ids.append(k);groups.append(str(sorted([R[0][1],R[-1][1]])));X.append([d,len(R)]);Y.append(duration)
X=np.array(X);Y=np.array(Y);groups=np.array(groups)
def split(ix,p):
 a,b=next(GroupShuffleSplit(n_splits=1,test_size=p,random_state=42).split(X[ix],groups=groups[ix]));return ix[a],ix[b]
dev,test=split(np.arange(len(Y)),.2);train,val=split(dev,.2)
# Select by validation MAE, keeping reverse endpoints together.
models={'Linear regression':LinearRegression(),'Decision tree':DecisionTreeRegressor(max_depth=7,min_samples_leaf=8,random_state=42),'Random forest':RandomForestRegressor(n_estimators=36,max_depth=8,min_samples_leaf=5,random_state=42),'Gradient boosting':GradientBoostingRegressor(n_estimators=90,max_depth=3,random_state=42),'XGBoost':XGBRegressor(n_estimators=85,max_depth=4,learning_rate=.09,base_score=0.0,n_jobs=2,random_state=42)}
def tree(t,i=0):
 if t.children_left[i]<0:return round(float(t.value[i,0,0]),6)
 return [int(t.feature[i]),float(t.threshold[i]),tree(t,t.children_left[i]),tree(t,t.children_right[i])]
def xt(t):
 if 'leaf' in t:return t['leaf']
 return [int(t['split'][1:]),t['split_condition']-.5,*map(xt,t['children'])]
score=[];weights=[];pred=[]
for i,(name,m) in enumerate(models.items()):
 m.fit(X[train],Y[train]);v=np.abs(m.predict(X[val])-Y[val]).mean()
 m.fit(X[dev],Y[dev]);p=m.predict(X[test]);e=p-Y[test];pred.append(p)
 score.append([name,*[round(float(x),3) for x in (v,abs(e).mean(),np.sqrt((e**2).mean()),r2_score(Y[test],p))]])
 if i==0:w=[m.intercept_,*m.coef_]
 if i==1:w=[0,1,[tree(m.tree_)]]
 if i==2:w=[0,1/len(m.estimators_),[tree(t.tree_) for t in m.estimators_]]
 if i==3:w=[m.init_.constant_[0,0],m.learning_rate,[tree(t.tree_) for t in m.estimators_[:,0]]]
 if i==4:w=[0,1,[xt(json.loads(t)) for t in m.get_booster().get_dump(dump_format='json')]]
 weights.append(w)
winner=int(np.argmin([a[1] for a in score]))
data=dict(stations=list(names.items()),routes=routes,scores=score,winner=winner,weights=weights,test=[ids[j] for j in test],sizes=list(map(len,[train,val,test])),multi=int(sum(Y>=1440)),limits=X.max(axis=0).tolist())
print(score,data['sizes'],winner,data['multi'],data['limits'],routes[12123])
with gzip.open('web/data.gz','wt') as f:json.dump(data,f,separators=(',',':'))
json.dump(weights,open('weights.json','w'),separators=(',',':'))
json.dump(np.array(pred).T.tolist(),open('expected.json','w'))
pickle.dump(models,open('models.pkl','wb'))
