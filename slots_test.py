import requests

API_BASE_URL = "http://localhost:8080/api"

doctor_id = 1
appointment_date = "2026-12-09"
try:
    response = requests.get(f"{API_BASE_URL}/doctors/{doctor_id}/slots",
                            params={"date": appointment_date}, timeout=10
                            )

    response.raise_for_status()

    slots = response.json()

    print("\nDoctor ID:", doctor_id)
    print("Appointment Date:", appointment_date)
    print("\nAvailable Slots: \n")

    for slot in slots:
        print(slot)

except requests.exceptions.RequestException as error:
    print("Error:", error)
