import requests
import json

API_URL = "https://ingres.iith.ac.in/api/gec/getBusinessDataForUserOpen"

# Test with NAMAKKAL district
payload = {
    "parentLocName": "INDIA",
    "locname": "NAMAKKAL",
    "loctype": "DISTRICT",
    "view": "admin",
    "approvalLevel": 1,
    "category": "all",
    "component": "recharge",
    "computationType": "normal",
    "locuuid": "e98cd5b7-6556-4c0f-a778-3429e1c14a6b",
    "mapOnClickParams": "true",
    "parentuuid": "e98cd5b7-6556-4c0f-a778-3429e1c14a6b",
    "period": "annual",
    "stateuuid": "e98cd5b7-6556-4c0f-a778-3429e1c14a6b",
    "verificationStatus": 1,
    "year": "2024-2025"
}

response = requests.post(API_URL, json=payload, timeout=15)
data = response.json()

if data and len(data) > 0:
    record = data[0]
    
    print("JSON Structure Analysis:")
    print("="*70)
    
    # Check draft structure
    print("\n1. DRAFT Structure:")
    if "draft" in record:
        print(json.dumps(record["draft"], indent=2)[:500])
    
    # Check all top-level keys
    print("\n2. Top-level keys:")
    print(list(record.keys()))
    
    # Save full record for inspection
    with open('backend/sample_response.json', 'w') as f:
        json.dump(record, f, indent=2)
    
    print("\n3. Full response saved to: backend/sample_response.json")
    
    # Try to find draft values
    print("\n4. Looking for draft values:")
    draft = record.get("draft", {})
    print(f"  draft keys: {list(draft.keys())}")
    
    if "total" in draft:
        print(f"  draft.total type: {type(draft['total'])}")
        print(f"  draft.total: {draft['total']}")
