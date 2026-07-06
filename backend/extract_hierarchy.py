import requests
import json
import time

API_URL = "https://ingres.iith.ac.in/api/gec/getBusinessDataForUserOpen"

def call_ingres_api(locname, loctype, locuuid, parentuuid, year="2024-2025"):
    """Call INGRES API with given parameters"""
    payload = {
        "parentLocName": "INDIA",
        "locname": locname,
        "loctype": loctype,
        "view": "admin",
        "approvalLevel": 1,
        "category": "all",
        "component": "recharge",
        "computationType": "normal",
        "locuuid": locuuid,
        "mapOnClickParams": "true",
        "parentuuid": parentuuid,
        "period": "annual",
        "stateuuid": None,
        "verificationStatus": 1,
        "year": year
    }
    
    try:
        response = requests.post(API_URL, json=payload, timeout=10)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error: {e}")
    return None

def extract_locations_from_response(data):
    """Extract location names and UUIDs from API response"""
    locations = []
    if data and isinstance(data, list):
        for item in data:
            if "locationName" in item and "locationUUID" in item:
                locations.append({
                    "name": item["locationName"],
                    "uuid": item["locationUUID"]
                })
    return locations

def discover_hierarchy():
    """
    Discover location hierarchy starting from known NAMAKKAL
    """
    print("Starting location discovery...\n")
    
    # Known working location
    namakkal = {
        "name": "NAMAKKAL",
        "locuuid": "37ca2ac1-73f8-41bd-ba60-2e2e1fef68ed",
        "parentuuid": "e98cd5b7-6556-4c0f-a778-3429e1c14a6b",
        "loctype": "TALUK"
    }
    
    print(f"Testing with NAMAKKAL...")
    data = call_ingres_api(
        namakkal["name"],
        namakkal["loctype"],
        namakkal["locuuid"],
        namakkal["parentuuid"]
    )
    
    if data:
        print(f"Success! Got {len(data)} records")
        
        # Extract sub-locations (FIRKAs)
        sub_locations = extract_locations_from_response(data)
        print(f"Found {len(sub_locations)} sub-locations:")
        for loc in sub_locations[:5]:
            print(f"  - {loc['name']}: {loc['uuid']}")
        
        # Save discovered locations
        all_locations = {
            "NAMAKKAL": namakkal
        }
        
        # Add sub-locations
        for loc in sub_locations:
            all_locations[loc["name"].upper()] = {
                "locuuid": loc["uuid"],
                "parentuuid": namakkal["locuuid"],
                "state": "Tamil Nadu",
                "district": "Namakkal",
                "loctype": "FIRKA"
            }
        
        # Save to file
        with open('backend/location_uuids.json', 'w') as f:
            json.dump(all_locations, f, indent=2)
        
        print(f"\nSaved {len(all_locations)} locations to location_uuids.json")
        
        return all_locations
    else:
        print("Failed to get data")
        return None

def manual_add_from_url():
    """
    Instructions to manually add locations from browser
    """
    print("\n" + "="*60)
    print("TO ADD MORE DISTRICTS/TALUKS:")
    print("="*60)
    print("\n1. Go to: https://ingres.iith.ac.in")
    print("2. Click on a location on the map")
    print("3. Look at the URL, it will show:")
    print("   locname=SALEM&locuuid=xxxxx-xxxxx-xxxxx")
    print("\n4. Copy those values and add to location_uuids.json:")
    print('   "SALEM": {')
    print('     "locuuid": "paste-uuid-here",')
    print('     "parentuuid": "paste-parent-uuid-here",')
    print('     "state": "Tamil Nadu",')
    print('     "district": "Salem",')
    print('     "loctype": "TALUK"')
    print('   }')
    print("\n" + "="*60)

if __name__ == "__main__":
    discovered = discover_hierarchy()
    manual_add_from_url()
