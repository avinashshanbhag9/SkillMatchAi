import requests

print("Attempting to connect to Google.com...")
try:
    response = requests.get("https://www.google.com", timeout=10)
    print(f"SUCCESS! Status Code: {response.status_code}")
except requests.exceptions.RequestException as e:
    print(f"FAILED. Could not connect to Google.com.")
    print(f"Error details: {e}")