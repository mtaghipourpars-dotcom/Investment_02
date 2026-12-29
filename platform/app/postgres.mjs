// Driver interface is node-postgres Pool/Client compatible. No real credentials or pool hard-coded.
import {HttpError,toProfile} from './profile.mjs';
export function createPostgresStore({authPool,apiPool}){
 if(!authPool||!apiPool||authPool===apiPool)throw Error('SEPARATE_DB_POOLS_REQUIRED');
 async function resolveIdentity({issuer,subject,tenantId,sessionId,issuedAt}){
  const r=await authPool.query('SELECT * FROM investment.resolve_identity($1,$2,$3::uuid,$4,$5::bigint)',[issuer,subject,tenantId,sessionId,issuedAt]);
  if(r.rows.length!==1)return null;return r.rows[0];
 }
 async function transaction(context,operation){
  const client=await apiPool.connect();let destroy=false;
  try{
   await client.query('BEGIN');
   await client.query("SELECT set_config('statement_timeout','4000',true),set_config('lock_timeout','2000',true),set_config('app.tenant_id',$1,true),set_config('app.principal_id',$2,true),set_config('app.session_id',$3,true),set_config('app.token_iat',$4,true)",[context.tenantId,context.principalId,context.sessionId,String(context.issuedAt)]);
   const active=await client.query('SELECT tenant_id,principal_id,membership_role FROM investment.request_context()');
   if(active.rows.length!==1||active.rows[0].tenant_id!==context.tenantId||active.rows[0].principal_id!==context.principalId||active.rows[0].membership_role!==context.role)throw new HttpError(403,'ACCESS_DENIED');
   const val=await operation(client);
   await client.query('COMMIT');return val;
  }catch(e){try{await client.query('ROLLBACK')}catch{destroy=true}throw e}
  finally{client.release(destroy)}
 }
  // Only fixed table/column/projection definitions are used; cursor and scope are bound.
 const histories=Object.freeze({
  consent:{table:'consent_event',at:'occurred_at',fields:'id,profile_version,purpose,granted,notice_version'},
  audit:{table:'audit_event',at:'occurred_at',fields:'id,action,target_type,target_ref,outcome,correlation_id'},
  decision:{table:'decision_snapshot',at:'created_at',fields:'id,profile_version,source_version,evidence'}
 });
 function history(ctx,{before,limit},kind){return transaction(ctx,async c=>{
  const {table,at,fields}=histories[kind];
  const sql=`SELECT ${fields},to_char(${at} AT TIME ZONE 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US"Z"') AS at FROM investment.${table} WHERE tenant_id=$1 AND principal_id=$2 AND ($3::timestamptz IS NULL OR (${at},id)<($3::timestamptz,$4::uuid)) ORDER BY ${at} DESC,id DESC LIMIT $5`;
  const r=await c.query(sql,[ctx.tenantId,ctx.principalId,before?.at??null,before?.id??null,limit+1]);
  const items=r.rows.slice(0,limit);return {items,nextBefore:r.rows.length>limit?items.at(-1).at+'|'+items.at(-1).id:null};
 })}
 return {resolveIdentity,
  listConsents(ctx,page){return history(ctx,page,'consent')},
  listAudit(ctx,page){return history(ctx,page,'audit')},
  listDecisions(ctx,page){return history(ctx,page,'decision')},
  appendDecision(ctx,body,cid){return transaction(ctx,async c=>{
    try{const r=await c.query('SELECT id,profile_version,source_version,evidence,created_at FROM investment.append_decision($1::uuid,$2::bigint,$3::text,$4::jsonb,$5::uuid)',[body.id,body.profileVersion,body.sourceVersion,JSON.stringify(body.evidence),cid]);if(r.rows.length!==1)throw Error('INVALID_DB_RESULT');return r.rows[0]}
    catch(e){if(['40001','23505','23503','22023'].includes(e.code))throw new HttpError(409,'VERSION_OR_REQUEST_CONFLICT');if(e.code==='42501')throw new HttpError(403,'ACCESS_DENIED');throw e}
  })},
  getProfile(ctx){return transaction(ctx,async c=>toProfile((await c.query('SELECT version,schema_version,payload,created_at FROM investment.profile_version WHERE tenant_id=$1 AND principal_id=$2 ORDER BY version DESC LIMIT 1',[ctx.tenantId,ctx.principalId])).rows[0]))},
  listProfiles(ctx,{before,limit}){return transaction(ctx,async c=>{const r=await c.query('SELECT version,schema_version,payload,created_at FROM investment.profile_version WHERE tenant_id=$1 AND principal_id=$2 AND ($3::bigint IS NULL OR version<$3) ORDER BY version DESC LIMIT $4',[ctx.tenantId,ctx.principalId,before,limit+1]);const items=r.rows.slice(0,limit).map(toProfile);return {items,nextBefore:r.rows.length>limit?items.at(-1).version:null}})},
  appendProfile(ctx,body,cid){return transaction(ctx,async c=>{
   try{const r=await c.query('SELECT * FROM investment.append_profile($1::bigint,$2::uuid,$3::integer,$4::jsonb,$5::uuid)',[body.expectedVersion,body.requestId,1,JSON.stringify(body.values),cid]);if(r.rows.length!==1)throw Error('INVALID_DB_RESULT');return toProfile(r.rows[0])}
   catch(e){if(e.code==='40001'||e.code==='23505'||e.code==='22023')throw new HttpError(409,'VERSION_OR_REQUEST_CONFLICT');if(e.code==='42501')throw new HttpError(403,'ACCESS_DENIED');throw e}
  })},
 };
}
