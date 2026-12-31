"""R02 transport seam for the pinned TSETMC05 *fictional* read-only service.
Loopback only, no credentials/production data, no customer admission.
"""
import http.client,json
from urllib.parse import urlencode
from contracts.tsetmc_replay import TsetmcReplayAdapter,BINDINGS,qualification_report
from contracts.canonical import utc

class LoopbackTsetmc(TsetmcReplayAdapter):
    def __init__(self,port):
        if type(port) is not int or not 1<=port<=65535:raise ValueError('invalid port')
        self.port=port
    def fetch(self,asset_id,as_of):
        utc(as_of)
        if asset_id not in BINDINGS:return None
        params=urlencode({'endpoint':'closing_info','instrument_code':BINDINGS[asset_id][0],'limit':100,'offset':0})
        conn=http.client.HTTPConnection('127.0.0.1',self.port,timeout=3)
        try:
            conn.request('GET','/api/tsetmc/observations?'+params,headers={'Accept':'application/json'})
            response=conn.getresponse()
            if response.status!=200 or response.getheader('Content-Type','').split(';')[0]!='application/json':raise OSError('source unavailable')
            data=response.read(512001)
            if len(data)>512000:raise OSError('oversized response')
            return json.loads(data)
        except (http.client.HTTPException,ValueError,UnicodeError) as e:raise OSError('invalid source response') from e
        finally:conn.close()

def qualify(port,asset,cut):
    return qualification_report(LoopbackTsetmc(port),asset,cut)
