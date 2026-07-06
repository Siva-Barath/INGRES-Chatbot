import requests
import json

def test_location_endpoints():
    """Test if INGRES has location discovery endpoints"""
    
    base_url = "https://ingres.iith.ac.in/api/gec/"
    
    # Known parent UUID for testing
    namakkal_parent = "e98cd5b7-6556-4c0f-a778-3429e1c14a6b"
    
    endpoints = [
        ("getLocations", {}),
        ("getChildLocations", {"parentuuid": namakkal_parent}),
        ("getChildrenByParentUUID", {"parentuuid": namakkal_parent}),
        ("getAllTaluks", {}),
        ("getTaluksByDistrict", {"parentuuid": namakkal_parent}),
        ("searchLocation", {"name": "SALEM"}),
    ]
    
    print("Testing location discovery endpoints...\n")
    
    for endpoint, payload in endpoints:
        url = base_url + endpoint
        print(f"Testing: {endpoint}")
        
        try:
            # Try POST
            response = requests.post(url, json=payload, timeout=5)
            if response.status_code == 200 and response.text and len(response.text) > 2:
                print(f"  SUCCESS! POST returned data")
                data = response.json()
                print(f"  Data: {str(data)[:200]}")
                
                # Save if found
                with open(f'backend/discovered_{endpoint}.json', 'w') as f:
                    json.dump(data, f, indent=2)
                print(f"  Saved to: discovered_{endpoint}.json\n")
                continue
        except:
            pass
        
        try:
            # Try GET
            response = requests.get(url, params=payload, timeout=5)
            if response.status_code == 200 and response.text and len(response.text) > 2:
                print(f"  SUCCESS! GET returned data")
                data = response.json()
                print(f"  Data: {str(data)[:200]}\n")
        except:
            pass
        
        print(f"  No data\n")

if __name__ == "__main__":
    test_location_endpoints()
