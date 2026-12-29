import {createVerifier,authenticate,authorize as checkPermission} from '../identity/identity.mjs';
import {createHandler} from './handler.mjs';
import {createPostgresStore} from './postgres.mjs';
// Composition root. Supply distinct restricted-role pools and explicitly trusted public JWKS.
// Live OIDC login, JWKS rotation and provisioning are separate release gates.
export function createPlatform({identityConfig,authPool,apiPool}){
 const verifyAccessToken=createVerifier(identityConfig);
 const store=createPostgresStore({authPool,apiPool});
 const authorize=async(request,tenantId,action)=>{
  const actor=await authenticate({authorization:request.headers.get('authorization'),tenantId,verifyAccessToken,lookupContext:store.resolveIdentity});
  return checkPermission(actor,action,{tenantId:actor.tenantId,principalId:actor.principalId},{clock:identityConfig.clock});
 };
 return createHandler({authorize,store});
}
