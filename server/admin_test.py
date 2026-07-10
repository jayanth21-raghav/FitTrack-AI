from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

res = client.post('/api/auth/admin-login', json={'email': 'jayanthp083@gmail.com', 'password': 'JayanthP0022'})
print('login', res.status_code, res.text)

if res.status_code == 200:
    token = res.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    w = client.post('/api/admin/users/2/workouts', json={'type': 'strength', 'duration': 45, 'intensity': 'high', 'notes': 'test admin add'}, headers=headers)
    print('workout', w.status_code, w.text)
    m = client.post('/api/admin/users/2/meals', json={'type': 'other', 'name': 'Test Meal', 'calories': 350, 'protein': 30, 'carbs': 40, 'fat': 10}, headers=headers)
    print('meal', m.status_code, m.text)
