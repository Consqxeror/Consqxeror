"""Optional Python service. Load only the local model produced by train.py."""
import os,pickle,gzip,json
from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
import numpy as np
api=FastAPI(title='RailSense AI')
with open('models.pkl','rb') as file: models=pickle.load(file)
with gzip.open('web/data.gz') as file:data=json.load(file)
@api.get('/api/predict')
def predict(km:int=Query(ge=1,le=4260),stations:int=Query(ge=2,le=118)):
    return dict(minutes=[float(m.predict(np.array([[km,stations]]))[0]) for m in models.values()],models=list(models),unit='minutes',scope='Timetable estimates only')
@api.get('/api/trains/{number}')
def train(number:int):
    if os.getenv('DATABASE_URL'):
        import psycopg
        with psycopg.connect(os.environ['DATABASE_URL']) as conn:
            row=conn.execute('SELECT timeline FROM railsense_train WHERE number=%s',(number,)).fetchone()
            r=row[0] if row else None
    else:r=data['routes'].get(str(number))
    if not r:raise HTTPException(404,'Unknown train')
    return dict(duration=r[0],route=[dict(code=data['stations'][i][0],name=data['stations'][i][1],km=d) for i,d in zip(*r[1:])])
@api.get('/api/metrics')
def metrics():return data['scores']
api.mount('/',StaticFiles(directory='web',html=True))
