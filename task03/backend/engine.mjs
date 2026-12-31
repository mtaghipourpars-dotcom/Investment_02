// One implementation of suitability, using existing frozen IFRM model.
import {captureAssessment,replayAssessment} from '../web/assessment-model.mjs';
import {outlook,referencePatterns} from '../web/fit-model.mjs';
let raw='';for await(const chunk of process.stdin)raw+=chunk;
try {
 const parsed=JSON.parse(raw);
 if(parsed.operation==='outlook'){const {pattern,...params}=parsed.inputs;if(!Number.isInteger(pattern)||pattern<0||pattern>=referencePatterns.length)throw Error('pattern');process.stdout.write(JSON.stringify(outlook({...params,weights:referencePatterns[pattern]})));}else{
 const {summary,metadata,profile}=parsed;
 const assessment=captureAssessment(summary,metadata,profile);
 const fit=replayAssessment(assessment);
 process.stdout.write(JSON.stringify({assessment,fit},(_,v)=>typeof v==='bigint'?v.toString():v));}
} catch {process.exitCode=2}
