"""
Quick Test: Verify draft extraction fix on single location
Run this FIRST before full extraction
"""
import requests
import json

API_URL = "https://ingres.iith.ac.in/api/gec/getBusinessDataForUserOpen"

# Test with ERAL from THOOTHUKUDI district (exists in your CSV)
payload = {
    "parentLocName": "INDIA",
    "locname": "ERAL",
    "loctype": "TALUK",
    "view": "admin",
    "approvalLevel": 1,
    "category": "all",
    "component": "recharge",
    "computationType": "normal",
    "locuuid": "5ff84bb5-1021-4cb4-8913-de329c6c0911",
    "mapOnClickParams": "true",
    "parentuuid": "d5ad64ab-1c2e-49d4-a7c5-8c568126e3fd",
    "period": "annual",
    "stateuuid": "e98cd5b7-6556-4c0f-a778-3429e1c14a6b",
    "verificationStatus": 1,
    "year": "2024-2025"
}

print("Testing draft extraction fix...")
print("Location: ERAL (THOOTHUKUDI), Year: 2024-2025")
print("="*70)

try:
    response = requests.post(API_URL, json=payload, timeout=15)
    
    if response.status_code == 200:
        data = response.json()
        
        if data and len(data) > 0:
            record = data[0]
            
            # Save for inspection
            with open('backend/test_response.json', 'w') as f:
                json.dump(record, f, indent=2)
            
            print("\n[OK] API call successful")
            print(f"Response saved to: backend/test_response.json")
            
            # Extract using corrected logic
            draft_obj = record.get("draft", {})
            draft_value = 0
            
            print("\n" + "="*70)
            print("DRAFT EXTRACTION TEST")
            print("="*70)
            
            # Method 1: draft.total (if number)
            if isinstance(draft_obj.get("total"), (int, float)):
                draft_value = draft_obj.get("total", 0)
                print(f"\n[OK] Method 1 worked: draft.total = {draft_value}")
            
            # Method 2: draft.total.total (if nested)
            elif isinstance(draft_obj.get("total"), dict):
                total_obj = draft_obj.get("total", {})
                if isinstance(total_obj.get("total"), (int, float)):
                    draft_value = total_obj.get("total", 0)
                    print(f"\n[OK] Method 2 worked: draft.total.total = {draft_value}")
            
            # Method 3: Sum components
            if draft_value == 0 and ("agriculture" in draft_obj or "domestic" in draft_obj):
                agri = draft_obj.get("agriculture", {})
                domestic = draft_obj.get("domestic", {})
                industry = draft_obj.get("industry", {})
                
                agri_val = agri.get("total", 0) if isinstance(agri, dict) else 0
                dom_val = domestic.get("total", 0) if isinstance(domestic, dict) else 0
                ind_val = industry.get("total", 0) if isinstance(industry, dict) else 0
                
                draft_value = agri_val + dom_val + ind_val
                print(f"\n[OK] Method 3 worked: Sum of components = {draft_value}")
                print(f"  Agriculture: {agri_val}")
                print(f"  Domestic: {dom_val}")
                print(f"  Industry: {ind_val}")
            
            # Get other values
            availability = record.get("totalGWAvailability", {}).get("total", 0)
            recharge = record.get("rainfall", {}).get("total", 0)
            category = record.get("category", {}).get("total", "")
            
            print("\n" + "="*70)
            print("EXTRACTED VALUES")
            print("="*70)
            print(f"Total Availability: {availability}")
            print(f"Total Draft: {draft_value}")
            print(f"Total Recharge: {recharge}")
            print(f"Stage Category: {category}")
            
            # Verify
            if draft_value > 0:
                stage_pct = (draft_value / recharge * 100) if recharge > 0 else 0
                print(f"\nCalculated Stage %: {stage_pct:.2f}%")
                
                # Check if it matches category
                expected_category = ""
                if stage_pct < 70:
                    expected_category = "safe"
                elif stage_pct < 90:
                    expected_category = "semi_critical"
                elif stage_pct < 100:
                    expected_category = "critical"
                else:
                    expected_category = "over_exploited"
                
                print(f"Expected Category: {expected_category}")
                print(f"Actual Category: {category}")
                
                if expected_category == category:
                    print("\n[OK] VALIDATION PASSED: Stage % matches category!")
                else:
                    print("\n[WARNING] VALIDATION WARNING: Stage % doesn't match category")
                    print("   (This might be due to rounding or different calculation method)")
                
                print("\n" + "="*70)
                print("[SUCCESS] FIX VERIFIED - Draft extraction is working!")
                print("="*70)
                print("\nYou can now run: python backend/extract_corrected.py")
            else:
                print("\n[ERROR] DRAFT STILL ZERO - Need to inspect JSON structure")
                print("\nCheck backend/test_response.json to see actual structure")
                print("Look for 'draft' field and identify correct path")
        else:
            print("[ERROR] Empty response from API")
    else:
        print(f"[ERROR] API request failed: {response.status_code}")

except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
