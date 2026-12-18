"""Real HTTP integration checks against a FRESH isolated sample database.
Run prepare_verification.py and start the backend with that database first.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlparse
import json
import pymysql
import uuid
from prepare_verification import ROOT, credentials

records = []
def call(name, method, path, expected=200, body=None, check=None):
    request = Request('http://localhost:8080/api' + path, method=method,
                      data=json.dumps(body).encode() if body is not None else None,
                      headers={'Content-Type': 'application/json'})
    try:
        with urlopen(request, timeout=15) as response:
            status, data = response.status, json.load(response)
    except HTTPError as response:
        status, data = response.code, json.load(response)
    ok = status == expected and (check(data) if check else True)
    if expected >= 400: ok = ok and isinstance(data.get('error'), str)
    records.append(dict(name=name, method=method, path=path, body=body, status=status, response=data, passed=bool(ok)))
    (ROOT/'docs/evidence/api-results.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print(('PASS' if ok else 'FAIL') + ' ' + name + ' -> ' + str(status))
    assert ok, (name, expected, status, data)
    return data

values = credentials()
endpoint = urlparse(values['DB_URL'].removeprefix('jdbc:'))
database = json.loads((ROOT/'docs/evidence/database.json').read_text())['database']
assert database.startswith('lenshub_verify_')
connection = pymysql.connect(host=endpoint.hostname, port=endpoint.port or 3306,
    user=values['DB_USERNAME'], password=values['DB_PASSWORD'], database=database, autocommit=True)
with connection.cursor() as cursor:
    cursor.execute('SELECT COUNT(*) FROM rentals')
    assert cursor.fetchone()[0] == 20, 'Use a fresh verification database'
    # A SQL nonce must be visible over HTTP before any HTTP mutation. This prevents
    # accidentally testing a backend still connected to the normal database.
    marker = 'Verification-' + uuid.uuid4().hex
    cursor.execute('INSERT INTO devices(name,category,daily_rate,deposit) VALUES(%s,%s,%s,%s)', (marker, 'CAMERA', 1, 1))
    marker_id = cursor.lastrowid
    try:
        with urlopen('http://localhost:8080/api/devices', timeout=15) as response:
            devices = json.load(response)['devices']
        assert any(d['id'] == marker_id and d['name'] == marker for d in devices), 'Backend is NOT using the verification database; no HTTP mutations performed'
    finally:
        cursor.execute('DELETE FROM devices WHERE id=%s', (marker_id,))

call('today unchanged', 'GET', '/health', check=lambda d: d['today']=='2026-12-21')
call('inclusive end date', 'GET', '/rentals?date=2026-12-22', check=lambda d: [r['id'] for r in d['rentals']]==[1,3,6,7])
call('combined filters', 'GET', '/rentals?date=2026-12-22&status=PICKED_UP&category=CAMERA', check=lambda d: [r['id'] for r in d['rentals']]==[3])
call('lens filter', 'GET', '/rentals?category=LENS', check=lambda d: len(d['rentals'])==10)
for query in ['date=2026-13-01','date=2026-02-30','date=2026-2-01','category=OTHER','status=OTHER']:
    call('invalid filter '+query, 'GET', '/rentals?'+query,400)
call('baseline report', 'GET', '/reports/returns?from=2026-12-01&to=2026-12-20', check=lambda d: all(d[k]==v for k,v in dict(returnedCount=5,lateCount=3,latePercentage=60,revenue=4280000).items()))
call('report inclusive single day', 'GET', '/reports/returns?from=2026-12-18&to=2026-12-18', check=lambda d:d['returnedCount']==1 and d['revenue']==680000)
call('report empty', 'GET', '/reports/returns?from=2027-01-01&to=2027-01-01', check=lambda d:d['returnedCount']==0 and d['latePercentage']==0 and d['revenue']==0)
for query in ['', '?from=2026-12-01','?from=2026-02-30&to=2026-12-21','?from=2026-12-22&to=2026-12-21']:
    call('invalid report '+query,'GET','/reports/returns'+query,400)
call('pickup before period','POST','/rentals/2/pickup',409)
call('pickup active','POST','/rentals/3/pickup',409)
call('pickup missing','POST','/rentals/999999/pickup',404)
call('pickup success','POST','/rentals/1/pickup',check=lambda d:d['rental']['status']=='PICKED_UP')
call('pickup repeat','POST','/rentals/1/pickup',409)
for date in ['2026-13-01','2026-02-30','2026-12-23','2026-12-22','2026-12-31',None]:
    call('invalid extension '+str(date),'POST','/rentals/1/extend',400,{'newEndDate':date})
call('extend 3 days full price','POST','/rentals/1/extend',body={'newEndDate':'2026-12-26'},check=lambda d:d['fee']==900000 and len(d['history'])==1)
call('extend 4 days tiered','POST','/rentals/1/extend',body={'newEndDate':'2026-12-30'},check=lambda d:d['fee']==1140000 and d['rental']['extensionFee']==2040000 and len(d['history'])==2)
call('third extension rejected','POST','/rentals/1/extend',409,{'newEndDate':'2026-12-31'})
call('seed count two rejected','POST','/rentals/9/extend',409,{'newEndDate':'2026-12-30'})
for rental_id in [10,11,12,13]:
    call('extend invalid state or overdue '+str(rental_id),'POST',f'/rentals/{rental_id}/extend',409,{'newEndDate':'2026-12-24'})
call('extend missing','POST','/rentals/999999/extend',404,{'newEndDate':'2026-12-24'})
call('conflict exactly last added day','POST','/rentals/4/extend',409,{'newEndDate':'2026-12-28'})
call('conflict next day','POST','/rentals/7/extend',409,{'newEndDate':'2026-12-24'})
call('cancelled rental does not block','POST','/rentals/6/extend',body={'newEndDate':'2026-12-24'},check=lambda d:d['fee']==240000)
call('other reservation blocks','POST','/rentals/6/extend',409,{'newEndDate':'2026-12-26'})
call('history detail','GET','/rentals/1',check=lambda d:len(d['history'])==2 and d['history'][0]['oldEndDate']=='2026-12-23' and d['history'][1]['addedDays']==4)
for damage in [-1,1.5,'100','abc',None,True,2147483648]:
    call('invalid damage '+str(damage),'POST','/rentals/3/return',400,{'damageFee':damage})
call('return wrong state','POST','/rentals/2/return',409,{})
call('return missing','POST','/rentals/999999/return',404,{})
call('early return no rental refund','POST','/rentals/3/return',body={},check=lambda d:all(d['rental'][k]==v for k,v in dict(status='RETURNED',rentalFee=1000000,lateFee=0,refundAmount=800000,extraCharge=0,returnedDate='2026-12-21').items()))
call('returned pickup rejected','POST','/rentals/3/pickup',409)
call('returned extension rejected','POST','/rentals/3/extend',409,{'newEndDate':'2026-12-24'})
call('returned return rejected','POST','/rentals/3/return',409,{})
call('late two days','POST','/rentals/10/return',body={},check=lambda d:d['rental']['lateFee']==300000 and d['rental']['refundAmount']==700000)
call('late five days damage excess','POST','/rentals/11/return',body={'damageFee':150000},check=lambda d:d['rental']['lateFee']==1200000 and d['rental']['refundAmount']==0 and d['rental']['extraCharge']==150000)

def fixture(name, end, rate=101, deposit=1000, start='2026-12-18', status='PICKED_UP'):
    with connection.cursor() as cursor:
        cursor.execute('INSERT INTO devices(name,category,daily_rate,deposit) VALUES(%s,%s,%s,%s)',(name,'CAMERA',rate,deposit))
        device_id=cursor.lastrowid
        cursor.execute('INSERT INTO rentals(device_id,customer_name,start_date,end_date,rental_fee,deposit,status) VALUES(%s,%s,%s,%s,%s,%s,%s)',(device_id,name,start,end,rate,deposit,status))
        return cursor.lastrowid

for days,fee in [(1,101),(2,202),(5,465),(7,626)]:
    rid=fixture('Extension '+str(days),'2026-12-22')
    call('varied data extension '+str(days),'POST',f'/rentals/{rid}/extend',body={'newEndDate':f'2026-12-{22+days}'},check=lambda d,fee=fee:d['fee']==fee)
for end,rate,deposit,fee in [('2026-12-20',101,1000,51),('2026-12-18',300000,2000000,600000),('2026-12-15',100000,120000,120000),('2026-12-21',101,1000,0)]:
    rid=fixture('Return boundary',end,rate,deposit)
    call('return late boundary '+end,'POST',f'/rentals/{rid}/return',body={},check=lambda d,fee=fee:d['rental']['lateFee']==fee)
rid=fixture('Expired reservation','2026-12-20',status='RESERVED')
call('pickup after period','POST',f'/rentals/{rid}/pickup',409)
call('create existing conflict','POST','/rentals',409,{'deviceId':4,'customerName':'Conflict','startDate':'2026-12-28','endDate':'2026-12-29'})
created=call('create valid inclusive fees','POST','/rentals',201,{'deviceId':4,'customerName':'New customer','startDate':'2027-01-01','endDate':'2027-01-02'},lambda d:d['rental']['rentalFee']==300000)['rental']
call('create invalid date','POST','/rentals',400,{'deviceId':4,'customerName':'Invalid','startDate':'2027-02-30','endDate':'2027-03-01'})
call('create exceeds 14 days','POST','/rentals',400,{'deviceId':4,'customerName':'Invalid','startDate':'2027-02-01','endDate':'2027-02-15'})
call('create missing device','POST','/rentals',404,{'deviceId':999999,'customerName':'Invalid','startDate':'2027-02-01','endDate':'2027-02-02'})
with connection.cursor() as cursor:
    cursor.execute('SELECT old_end_date,new_end_date,added_days,fee,created_at FROM extension_logs WHERE rental_id=1 ORDER BY id')
    rows=cursor.fetchall()
    assert len(rows)==2 and rows[0][3]==900000 and rows[1][3]==1140000
    (ROOT/'docs/evidence/mysql-history.json').write_text(json.dumps(rows,default=str,indent=2),encoding='utf-8')
connection.close()
table=['# Actual HTTP results','',f'{len(records)} checks passed. Full requests and responses: api-results.json.','', '| Check | Request | HTTP | Result |','|---|---|---|---|']
for r in records:
    detail=r['response'].get('error')
    if not detail:
        data=r['response']
        if 'fee' in data: detail='fee='+str(data['fee'])+', history='+str(len(data['history']))
        elif 'rental' in data: detail=json.dumps({k:v for k,v in data['rental'].items() if k in ['id','status','lateFee','refundAmount','extraCharge']})
        elif 'rentals' in data: detail='IDs '+str([v['id'] for v in data['rentals']])
        else: detail=json.dumps(data)
    table.append(f"| {r['name']} | `{r['method']} {r['path']}` | {r['status']} | {detail} |")
(ROOT/'docs/evidence/api-summary.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
print(f'ALL {len(records)} REAL HTTP CHECKS PASSED; MySQL history verified.')
