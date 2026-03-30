FASTAPI_URL = "http://127.0.0.1:8000/tickets"
from keys import EDESK_API_KEY
import requests
def get_open_list():
    token = EDESK_API_KEY.strip()
    headers = {
            "accept": "application/json",
            "authorization": token
        }
    url = "https://api.edesk.com/v1/tickets?filter_status_equals=Pending"

    

    response = requests.get(url, headers=headers)
    result = []
    for ticket in response.json()["data"]:
        result.append(ticket["id"])
    return result