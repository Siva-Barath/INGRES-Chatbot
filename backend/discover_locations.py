"""
Script to discover INGRES location UUIDs
Run this to find UUIDs for different locations
"""

import requests

def test_ingres_locations():
    """Test different approaches to get location data"""
    
    # Known working example
    working_payload = {
        "parentLocName": "INDIA",
        "locname": "NAMAKKAL",
        "loctype": "TALUK",
        "view": "admin",
        "approvalLevel": 1,
        "category": "all",
        "component": "recharge",
        "computationType": "normal",
        "locuuid": "37ca2ac1-73f8-41bd-ba60-2e2e1fef68ed",
        "mapOnClickParams": "true",
        "parentuuid": "e98cd5b7-6556-4c0f-a778-3429e1c14a6b",
        "period": "annual",
        "stateuuid": None,
        "verificationStatus": 1,
        "year": "2024-2025"
    }
    
    print("Testing NAMAKKAL (known working)...")
    response = requests.post(
        "https://ingres.iith.ac.in/api/gec/getBusinessDataForUserOpen",
        json=working_payload
    )
    print(f"Status: {response.status_code}")
    print(f"Data returned: {len(response.json())} records")
    if response.json():
        print(f"Location: {response.json()[0].get('locationName')}")
    print()
    
    # Try to find location search endpoint
    print("Trying to find location search endpoints...")
    base_url = "https://ingres.iith.ac.in/api/"
    
    endpoints_to_try = [
        "gec/getLocations",
        "gec/searchLocation", 
        "gec/getAllLocations",
        "location/search",
        "search",
    ]
    
    for endpoint in endpoints_to_try:
        try:
            url = base_url + endpoint
            response = requests.get(url, timeout=5)
            if response.status_code == 200 and response.text:
                print(f"✓ {endpoint} - Status: {response.status_code}, Has data: {len(response.text) > 0}")
        except:
            pass

if __name__ == "__main__":
    test_ingres_locations()
