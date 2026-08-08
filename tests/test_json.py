import json
try:
    json.loads('{"second": 00}')
except Exception as e:
    print(e)
