// Fixed schema from the V4 operational reference. No credentials or raw financial PII.
export const OPTIONS=Object.freeze({
goal:['preserve','growth','income','learn','unspecified'],horizon:['lt1','1to3','gt3','unspecified'],
liquidity:['low','mid','high','unspecified'],experience:['beginner','intermediate','advanced','unspecified'],
risk:['low','mid','high','unspecified'],market:['mixed','funds','equity','gold','fixed','unspecified'],
unit:['IRR','TOMAN'],language:['fa','en'],timezone:['Asia/Tehran','UTC'],notification:['internal','none'],
quietHours:['none','22-07','20-08'],researchConsent:[true,false],activityConsent:[true,false]});
for(const list of Object.values(OPTIONS)) Object.freeze(list);
export const DEFAULT_PROFILE=Object.freeze(Object.fromEntries(Object.entries(OPTIONS).map(([k,a])=>[k,a.includes('unspecified')?'unspecified':k==='unit'?'TOMAN':typeof a[0]==='boolean'?false:a[0]])));
export const UUID=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export class HttpError extends Error{constructor(status,code){super(code);this.status=status;this.code=code}}
const exact=(obj,keys)=>obj&&typeof obj==='object'&&!Array.isArray(obj)&&Object.keys(obj).length===keys.length&&keys.every(k=>Object.hasOwn(obj,k));
export function parseProfile(body){
 if(!exact(body,['expectedVersion','requestId','values'])||!Number.isSafeInteger(body.expectedVersion)||body.expectedVersion<0||typeof body.requestId!=='string'||!UUID.test(body.requestId)||!exact(body.values,Object.keys(OPTIONS))||!Object.entries(OPTIONS).every(([k,v])=>v.includes(body.values[k])))throw new HttpError(400,'INVALID_PROFILE');
 return {expectedVersion:body.expectedVersion,requestId:body.requestId,values:Object.fromEntries(Object.keys(OPTIONS).map(k=>[k,body.values[k]]))};
}
export function toProfile(row){
 if(!row)return {version:0,values:DEFAULT_PROFILE,createdAt:null,schemaVersion:1};
 const version=Number(row.version);if(!Number.isSafeInteger(version)||version<1)throw Error('INVALID_DB_VERSION');
 return {version,values:row.payload,createdAt:row.created_at,schemaVersion:row.schema_version};
}
