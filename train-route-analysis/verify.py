# Reproduce the internship baseline and compare it with a constant prediction.
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error

df = pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'Dataset1.csv')
# Preserve input order, matching Level 6. Each row is a station record.
for col in ['Departure_Time','Arrival_time']:
    df[col] = pd.to_datetime(df[col], format='%H:%M:%S', errors='raise')
g = df.groupby('Train_No')
routes = g.agg(start=('Departure_Time','first'), end=('Arrival_time','last'),
               records=('Station_Code','size'), lo=('Distance','min'), hi=('Distance','max'))
routes['km'] = routes.hi - routes.lo
# This is a clock-time proxy, so whole days cannot be recovered.
y = ((routes.end - routes.start).dt.total_seconds()/60) % 1440
X = routes[['km','records']]
a,b,c,d = train_test_split(X,y,test_size=.2,random_state=42)
model = LinearRegression().fit(a,c)
pred = model.predict(b)
base = mean_absolute_error(d,np.full(len(d),c.median()))
mae = mean_absolute_error(d,pred)
print(len(df),len(routes),df.Station_Code.nunique(),len(d), (y==0).sum())
print(g.Distance.max().head(),X.km.corr(y))
print('MAE, RMSE, median baseline MAE, relative reduction',mae,np.sqrt(mean_squared_error(d,pred)),base,1-mae/base)
print('Coefficients, intercept',model.coef_,model.intercept_)
print(df.groupby('Station_Code').Train_No.nunique().nlargest(5))
fig,ax=plt.subplots(figsize=(9,5))
ax.scatter(d/60,pred/60,s=11,alpha=.42,color='#b22a46')
ax.plot([0,24],[0,24],'--',color='#485063',label='Perfect agreement')
ax.set(xlabel='Schedule clock difference (hours)',ylabel='Predicted duration (hours)',title='Journey time estimates for held-out train numbers')
ax.legend()
fig.tight_layout()
fig.savefig('evaluation.png',dpi=150)
