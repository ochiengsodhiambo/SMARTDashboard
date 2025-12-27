import requests

r = requests.post("https://smart-tomcat:8443/server/auth/token", verify=False, data={
    "grant_type": "client_credentials",
    "client_id": "smartadmin",
    "client_secret": "o4)}6Fw2S)/M-2dnC8Ms"
})

print(r)

print(r.json()["access_token"])