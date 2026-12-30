import {infer} from './infer.mjs'
import fs from 'node:fs'
import {gunzipSync} from 'node:zlib'
const D=JSON.parse(gunzipSync(fs.readFileSync('web/data.gz'))),E=JSON.parse(fs.readFileSync('expected.json'))
console.log(D.test.reduce((max,k,i)=>{let [,s,d]=D.routes[k];return Math.max(max,...infer(D.weights,d.at(-1),s.length).map((p,j)=>Math.abs(p-E[i][j])))},0))
