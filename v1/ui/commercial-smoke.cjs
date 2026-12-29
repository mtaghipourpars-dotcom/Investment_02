const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const ctx=vm.createContext({});vm.runInContext(fs.readFileSync(__dirname+'/commercial.js','utf8'),ctx);
let count=0;function check(expr,label){assert.ok(vm.runInContext(expr,ctx),label);count++}
check('priceOf("plus","month")===390000 && priceOf("pro","year")===8900000','toman and period');
check('priceOf("pro","invalid")===null && priceOf("toString","month")===null','invalid plan and period');
check('var c=commercialInitial(); activePlan(c)==="free" && !canUse(c,"advanced") && canUse(c,"quality")','default');
check('beginOffer(c,"plus","year") && c.pending.amount===3900000 && activePlan(c)==="free"','pending no grant');
check('!beginOffer(c,"pro","month") && failMock(c) && activePlan(c)==="free"','pending cannot overwrite, failure no grant');
check('beginOffer(c,"plus","month") && verifyMock(c) && activePlan(c)==="plus" && canUse(c,"advanced") && canUse(c,"research") && !canUse(c,"deep")','verified mock grant');
check('!verifyMock(c) && c.events.length===4','duplicate confirm rejected');
check('cancelMock(c) && activePlan(c)==="plus"','cancel retains access');
check('expireMock(c) && activePlan(c)==="free" && !canUse(c,"advanced") && PROTECTED.every(k=>canUse(c,k))','expiry protected functions');
check('c=commercialInitial();startTrial(c) && !startTrial(c) && canUse(c,"advanced")','trial once');
check('expireMock(c) && !startTrial(c)','expired trial not repeated');
check('c=commercialInitial();buyReportMock(c) && !buyReportMock(c) && canUse(c,"report") && activePlan(c)==="free"','one-time report independent');
check('var e=commercialInitial().econ;var x=economics(e);x.monthly===540000000 && x.net===224000000 && x.target===1852','independent monthly arithmetic');
check('e.annual=100;x=economics(e);x.monthly===450000000 && x.net===134000000','annual normalized');
check('e.plus=0;e.pro=0;x=economics(e);x.target===null&&x.arppu===null&&x.breakEven===null','zero paid no division');
check('e.annual=101;economics(e)===null','invalid assumption');
check('c=commercialInitial();beginOffer(c,"pro","month");verifyMock(c);beginOffer(c,"plus","month");failMock(c);activePlan(c)==="pro" && canUse(c,"deep")','failed change preserves active entitlement');
console.log('PASS: '+count+' commercial model assertions; synthetic only');

