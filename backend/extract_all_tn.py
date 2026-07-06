import requests
import json
import time

API_URL = "https://ingres.iith.ac.in/api/gec/getBusinessDataForUserOpen"

def call_api(locname, loctype, locuuid, parentuuid):
    """Call INGRES API"""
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
        "stateuuid": "e98cd5b7-6556-4c0f-a778-3429e1c14a6b",
        "verificationStatus": 1,
        "year": "2024-2025"
    }
    
    try:
        response = requests.post(API_URL, json=payload, timeout=15)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"  Error: {e}")
    return None

def extract_all_tamilnadu():
    """Extract all districts and taluks from Tamil Nadu"""
    
    print("Extracting Tamil Nadu groundwater data...\n")
    
    # Tamil Nadu state
    tn_uuid = "e98cd5b7-6556-4c0f-a778-3429e1c14a6b"
    
    print("Step 1: Getting all districts from Tamil Nadu...")
    districts_data = call_api("TAMILNADU", "STATE", tn_uuid, "e98cd5b7-6556-4c0f-a778-3429e1c14a6b")
    
    if not districts_data:
        print("Failed to get districts")
        return
    
    print(f"Found {len(districts_data)} districts\n")
    
    all_locations = {}
    
    # Process each district
    for i, district in enumerate(districts_data, 1):
        district_name = district.get("locationName", "").upper()
        district_uuid = district.get("locationUUID")
        
        if not district_name or not district_uuid:
            continue
        
        print(f"[{i}/{len(districts_data)}] Processing {district_name}...")
        
        # Add district to database
        all_locations[district_name] = {
            "locuuid": district_uuid,
            "parentuuid": tn_uuid,
            "state": "Tamil Nadu",
            "district": district_name,
            "loctype": "DISTRICT"
        }
        
        # Get taluks for this district
        time.sleep(0.5)  # Be nice to the server
        taluks_data = call_api(district_name, "DISTRICT", district_uuid, tn_uuid)
        
        if taluks_data:
            print(f"  Found {len(taluks_data)} taluks")
            
            for taluk in taluks_data:
                taluk_name = taluk.get("locationName", "").upper()
                taluk_uuid = taluk.get("locationUUID")
                
                if taluk_name and taluk_uuid and taluk_name != district_name:
                    all_locations[f"{district_name}_{taluk_name}"] = {
                        "locuuid": taluk_uuid,
                        "parentuuid": district_uuid,
                        "state": "Tamil Nadu",
                        "district": district_name,
                        "loctype": "TALUK"
                    }
        else:
            print(f"  No taluks found")
    
    # Save to file
    with open('backend/location_uuids.json', 'w') as f:
        json.dump(all_locations, f, indent=2)
    
    print(f"\n{'='*60}")
    print(f"SUCCESS! Extracted {len(all_locations)} locations")
    print(f"Saved to: backend/location_uuids.json")
    print(f"{'='*60}")
    
    # Show summary
    districts = [k for k, v in all_locations.items() if v['loctype'] == 'DISTRICT']
    taluks = [k for k, v in all_locations.items() if v['loctype'] == 'TALUK']
    
    print(f"\nSummary:")
    print(f"  Districts: {len(districts)}")
    print(f"  Taluks: {len(taluks)}")
    print(f"\nSample locations:")
    for loc in list(all_locations.keys())[:10]:
        print(f"  - {loc}")

if __name__ == "__main__":
    extract_all_tamilnadu()
