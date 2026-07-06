"""
Manual Location UUID Manager
Use this to add location UUIDs discovered from browser network inspection
"""

import json

def add_location(name, locuuid, parentuuid, state, district, loctype="TALUK"):
    """Add a new location to the database"""
    
    # Load existing data
    try:
        with open('backend/location_uuids.json', 'r') as f:
            data = json.load(f)
    except:
        data = {}
    
    # Add new location
    data[name.upper()] = {
        "locuuid": locuuid,
        "parentuuid": parentuuid,
        "state": state,
        "district": district,
        "loctype": loctype
    }
    
    # Save
    with open('backend/location_uuids.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"Added: {name}")
    print(f"Total locations: {len(data)}")

def list_locations():
    """List all stored locations"""
    try:
        with open('backend/location_uuids.json', 'r') as f:
            data = json.load(f)
        
        print(f"\nStored Locations ({len(data)}):")
        print("-" * 50)
        for name, info in data.items():
            print(f"{name:20} | {info['state']:15} | {info['district']}")
    except:
        print("No locations stored yet")

if __name__ == "__main__":
    print("INGRES Location UUID Manager")
    print("=" * 50)
    print("\nTo add locations:")
    print("1. Open https://ingres.iith.ac.in in browser")
    print("2. Open Developer Tools (F12) -> Network tab")
    print("3. Click on a location on the map")
    print("4. Find the API call to 'getBusinessDataForUserOpen'")
    print("5. Copy the locuuid and parentuuid from the request")
    print("6. Run: add_location('LOCATION_NAME', 'locuuid', 'parentuuid', 'State', 'District')")
    print("\n" + "=" * 50)
    
    list_locations()
    
    # Example of how to add more locations:
    # add_location('SALEM', 'uuid-here', 'parent-uuid-here', 'Tamil Nadu', 'Salem')
