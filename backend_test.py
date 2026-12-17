import requests

API_BASE_URL = "http://localhost:8080/api"

try:
    response = requests.get(f"{API_BASE_URL}/doctors",timeout =10)
    response.raise_for_status()
    doctors = response.json()
    print("\nSpring Boot connection successfully")
    print("\nDoctors available:\n")

    for doctor in doctors:
        print(doctor)

except requests.exceptions.RequestException as error:
    print("Backend connection error:",error)

