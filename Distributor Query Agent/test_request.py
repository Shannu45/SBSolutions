import requests
import sys

try:
    r = requests.post('http://127.0.0.1:5000/ask', json={'query': 'customer'})
    print('status', r.status_code)
    print(r.text)
except Exception as e:
    print('error', e)
    sys.exit(1)

