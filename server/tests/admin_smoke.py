import requests
BASE='http://127.0.0.1:8000/api'
print('Logging in as admin...')
res = requests.post(f'{BASE}/auth/admin-login', json={'email':'jayanthp083@gmail.com','password':'JayanthP0022'})
print(res.status_code, res.text)
if res.status_code!=200:
    raise SystemExit('Admin login failed')
data=res.json()
token=data['access_token']
headers={'Authorization':f'Bearer {token}'}
print('Fetching metrics...')
print(requests.get(f'{BASE}/admin/metrics', headers=headers).json())
print('Fetching users list...')
users = requests.get(f'{BASE}/admin/users', headers=headers).json()
print('Users count:', len(users))
if users:
    uid=users[0]['id']
    print('Suspending user', uid)
    r = requests.put(f'{BASE}/admin/users/{uid}/suspend', headers=headers)
    print('suspend', r.status_code, r.text)
    print('Reactivating user', uid)
    r = requests.put(f'{BASE}/admin/users/{uid}/reactivate', headers=headers)
    print('reactivate', r.status_code, r.text)
print('Fetching audit logs...')
print(requests.get(f'{BASE}/admin/audit', headers=headers).json())
