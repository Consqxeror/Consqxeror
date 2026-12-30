export function infer(weights,d,n){
 const x=[d,n],leaf=t=>typeof t==='number'?t:leaf(t[x[t[0]]<=t[1]?2:3])
 return weights.map(([a,b,c],i)=>i?a+b*c.reduce((s,t)=>s+leaf(t),0):a+b*d+c*n)
}
