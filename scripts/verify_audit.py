"""Additional boundary/concurrency checks after verify_api.py, on its isolated DB only."""
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlparse
from threading import Barrier
import json
import uuid
import pymysql
from prepare_verification import ROOT, credentials

values = credentials()
endpoint = urlparse(values['DB_URL'].removeprefix('jdbc:'))
database = json.loads((ROOT/'docs/evidence/database.json').read_text())['database']
assert database.startswith('lenshub_verify_')
connection = pymysql.connect(host=endpoint.hostname, port=endpoint.port or 3306,
    user=values['DB_USERNAME'], password=values['DB_PASSWORD'], database=database, autocommit=True)
records = []

def call(name, method, path, expected=(200,), body=None):
    request = Request('http://localhost:8080/api'+path, method=method,
        data=None if body is None else json.dumps(body).encode(), headers={'Content-Type':'application/json'})
    try:
        with urlopen(request, timeout=30) as response: status, data = response.status, json.load(response)
    except HTTPError as response: status, data = response.code, json.load(response)
    assert status in expected, (name, status, data)
    if status >= 400: assert isinstance(data.get('error'), str)
    records.append(dict(name=name,method=method,path=path,body=body,status=status,response=data,passed=True))
    return status, data

with connection.cursor() as cursor:
    marker = 'Concurrent audit '+uuid.uuid4().hex
    cursor.execute('INSERT INTO devices(name,category,daily_rate,deposit) VALUES(%s,%s,%s,%s)',(marker,'LENS',123457,900001))
    device_id = cursor.lastrowid
_, devices = call('verify isolated DB identity','GET','/devices')
assert any(d['id']==device_id and d['name']==marker for d in devices['devices'])

def race(name, path, body, expected, method='POST'):
    barrier = Barrier(2)
    def run(index):
        barrier.wait()
        return call(name+' '+str(index),method,path,tuple(set(expected)),body)
    with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(run,[1,2]))
    assert sorted(status for status, _ in results)==sorted(expected), results
    return [data for status,data in results if status<400][0]

payload=dict(deviceId=device_id,customerName='Concurrency test',startDate='2026-12-21',endDate='2026-12-21')
created=race('simultaneous same-device creation','/rentals',payload,[201,409])
rid=created['rental']['id']
assert created['rental']['rentalFee']==123457
race('simultaneous pickup',f'/rentals/{rid}/pickup',{},[200,409])
race('simultaneous extension',f'/rentals/{rid}/extend',{'newEndDate':'2026-12-22'},[200,400])
_, detail=call('history coherent after race','GET',f'/rentals/{rid}')
assert detail['rental']['extensionCount']==1 and detail['rental']['extensionFee']==123457 and len(detail['history'])==1
call('second extension succeeds','POST',f'/rentals/{rid}/extend',body={'newEndDate':'2026-12-23'})
call('third extension rejected after race','POST',f'/rentals/{rid}/extend',(409,),{'newEndDate':'2026-12-24'})
race('simultaneous return',f'/rentals/{rid}/return',{'damageFee':1000000},[200,409])
_, detail=call('settlement coherent after race','GET',f'/rentals/{rid}')
assert detail['rental']['refundAmount']==0 and detail['rental']['extraCharge']==99999 and len(detail['history'])==2
for rental_id in [12,13]:
    call('pickup cancelled/returned '+str(rental_id),'POST',f'/rentals/{rental_id}/pickup',(409,))
    call('return cancelled/returned '+str(rental_id),'POST',f'/rentals/{rental_id}/return',(409,),{})
call('invalid numeric path','POST','/rentals/not-a-number/pickup',(400,))
call('extension numeric date','POST','/rentals/4/extend',(400,),{'newEndDate':20261226})
call('return invalid non-object','POST','/rentals/7/return',(400,),[])
with connection.cursor() as cursor:
    cursor.execute('SELECT end_date,extension_count FROM rentals WHERE id=4')
    end, count=cursor.fetchone()
    assert str(end)=='2026-12-25' and count==0
    cursor.execute('SELECT COUNT(*) FROM extension_logs WHERE rental_id=4')
    assert cursor.fetchone()[0]==0
    cursor.execute("SELECT COUNT(*), SUM(returned_date>end_date), SUM(CAST(rental_fee AS SIGNED)+extension_fee+late_fee+damage_fee) FROM rentals WHERE status='RETURNED' AND returned_date BETWEEN '2026-12-21' AND '2026-12-21'")
    count,late,revenue=cursor.fetchone()
    cursor.execute('SELECT VERSION()')
    version=cursor.fetchone()[0]
_, report=call('report independently matches stored settlement','GET','/reports/returns?from=2026-12-21&to=2026-12-21')
assert report['returnedCount']==count and report['lateCount']==late and report['revenue']==revenue
connection.close()
output=dict(databaseVersion=version,checks=len(records),records=records,concurrentRaces=4,failedExtensionLeftNoChanges=True)
(ROOT/'docs/evidence/audit-results.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
print(f'ALL {len(records)} ADDITIONAL HTTP CHECKS PASSED on MySQL {version}; 4 concurrent races and rollback checks passed.')
