import requests

url = "https://httpbin.org/get"
response = requests.get(url)
data = response.json()

print("IP:", data["origin"])
print("Headers:", data["headers"])
print("Args:", data["args"])
