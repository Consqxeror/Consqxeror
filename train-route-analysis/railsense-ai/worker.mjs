import {infer} from './infer.mjs'
import weights from './weights.json' with {type:'json'}
export default {async fetch(request,env){
 const url=new URL(request.url)
 if(url.pathname!='/api/predict')return env.ASSETS.fetch(request)
 const d=Number(url.searchParams.get('km')),n=Number(url.searchParams.get('stations'))
 if(!Number.isInteger(d)||!Number.isInteger(n)||d<1||d>4260||n<2||n>118)return Response.json({error:'Expected km 1–4260 and stations 2–118'},{status:400})
 return Response.json({minutes:infer(weights,d,n),models:['Linear regression','Decision tree','Random forest','Gradient boosting','XGBoost'],unit:'minutes',scope:'Timetable estimates only'})
}}
