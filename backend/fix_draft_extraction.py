"""
Fix Draft Extraction - Diagnose and correct the JSON path
"""
import requests
import json

API_URL = "https://ingres.iith.ac.in/api/gec/getBusinessDataForUserOpen"

# Test with a known location
payload = {
    "parentLocName": "INDIA",
    "locname": "TAMBARAM",
    "loctype": "TALUK",
    "view": "admin",
    "approvalLevel": 1,
    "category": "all",
    "component": "recharge",
    "computationType": "normal",
    "locuuid": "39252733-2bf3-4056-a179-1305cf21d641",
    "mapOnClickParams": "true",
    "parentuuid": "70f2da31-929b-4977-8610-da37d3a3be73",
    "period": "annual",
    "stateuuid": "e98cd5b7-6556-4c0f-a778-3429e1c14a6b",
    "verificationStatus": 1,
    "year": "2024-2025"
}

print("Fetching sample data from INGRES API...")
response = requests.post(API_URL, json=payload, timeout=15)

if response.status_code == 200:
    data = response.json()
    if data and len(data) > 0:
        record = data[0]
        
        # Save full response for inspection
        with open('backend/sample_api_response.json', 'w') as f:
            json.dump(record, f, indent=2)
        
        print("\n✅ Sample response saved to: backend/sample_api_response.json")
        
        # Analyze draft structure
        print("\n" + "="*70)
        print("DRAFT STRUCTURE ANALYSIS")
        print("="*70)
        
        if "draft" in record:
            draft = record["draft"]
            print(f"\n1. draft type: {type(draft)}")
            print(f"2. draft keys: {list(draft.keys()) if isinstance(draft, dict) else 'Not a dict'}")
            
            # Check different possible paths
            paths_to_check = [
                ("draft.total", lambda: draft.get("total")),
                ("draft.total.total", lambda: draft.get("total", {}).get("total") if isinstance(draft.get("total"), dict) else None),
                ("draft.total.total.total", lambda: draft.get("total", {}).get("total", {}).get("total") if isinstance(draft.get("total"), dict) else None),
            ]
            
            print("\n3. Testing different JSON paths:")
            for path, getter in paths_to_check:
                try:
                    value = getter()
                    print(f"   {path}: {value} (type: {type(value).__name__})")
                except Exception as e:
                    print(f"   {path}: ERROR - {e}")
            
            # Show actual draft structure
            print("\n4. Actual draft structure (first 500 chars):")
            print(json.dumps(draft, indent=2)[:500])
            
            # Check for agriculture, domestic, industry
            print("\n5. Checking sub-categories:")
            for category in ["agriculture", "domestic", "industry", "total"]:
                if category in draft:
                    print(f"   draft.{category}: {type(draft[category]).__name__}")
                    if isinstance(draft[category], dict):
                        print(f"      Keys: {list(draft[category].keys())[:5]}")
        else:
            print("❌ No 'draft' field found in response!")
        
        # Check other important fields
        print("\n" + "="*70)
        print("OTHER KEY FIELDS")
        print("="*70)
        print(f"totalGWAvailability: {record.get('totalGWAvailability', {}).get('total', 'N/A')}")
        print(f"rainfall.total: {record.get('rainfall', {}).get('total', 'N/A')}")
        print(f"category.total: {record.get('category', {}).get('total', 'N/A')}")
        
    else:
        print("❌ Empty response from API")
else:
    print(f"❌ API request failed: {response.status_code}")
