"""
CORRECTED Data Extraction Script
Fixes the draft extraction issue
"""
import requests
import json
import time
import csv

API_URL = "https://ingres.iith.ac.in/api/gec/getBusinessDataForUserOpen"

def call_api(locname, loctype, locuuid, parentuuid, year):
    """Call INGRES API for specific location and year"""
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
        "year": year
    }
    
    try:
        response = requests.post(API_URL, json=payload, timeout=15)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"    Error: {e}")
    return None

def extract_metrics_corrected(record):
    """Extract groundwater metrics with CORRECTED draft parsing"""
    try:
        # Get draft - try multiple possible structures
        draft_value = 0
        draft_obj = record.get("draft", {})
        
        # Path 1: draft.total (if total is a number)
        if isinstance(draft_obj.get("total"), (int, float)):
            draft_value = draft_obj.get("total", 0)
        # Path 2: draft.total.total (if total is an object)
        elif isinstance(draft_obj.get("total"), dict):
            total_obj = draft_obj.get("total", {})
            if isinstance(total_obj.get("total"), (int, float)):
                draft_value = total_obj.get("total", 0)
            # Path 3: Sum of agriculture + domestic + industry
            elif "agriculture" in draft_obj or "domestic" in draft_obj:
                agri = draft_obj.get("agriculture", {})
                domestic = draft_obj.get("domestic", {})
                industry = draft_obj.get("industry", {})
                
                # Try to extract values from nested structure
                agri_val = agri.get("total", 0) if isinstance(agri, dict) else 0
                dom_val = domestic.get("total", 0) if isinstance(domestic, dict) else 0
                ind_val = industry.get("total", 0) if isinstance(industry, dict) else 0
                
                draft_value = agri_val + dom_val + ind_val
        
        metrics = {
            "location_name": record.get("locationName", ""),
            "total_availability": record.get("totalGWAvailability", {}).get("total", 0),
            "total_draft": draft_value,
            "total_recharge": record.get("rainfall", {}).get("total", 0),
            "stage_category": record.get("category", {}).get("total", ""),
        }
        return metrics
    except Exception as e:
        print(f"    Parse error: {e}")
        return None

def extract_corrected_data():
    """Re-extract data with corrected draft parsing"""
    
    print("="*70)
    print("CORRECTED DATA EXTRACTION - FIXING DRAFT VALUES")
    print("="*70)
    
    # Load locations
    with open('backend/location_uuids.json', 'r') as f:
        locations = json.load(f)
    
    # Years to extract
    years = ["2021-2022", "2022-2023", "2023-2024", "2024-2025"]
    
    # Filter only districts
    districts = {k: v for k, v in locations.items() if v.get('loctype') == 'DISTRICT'}
    
    print(f"\nDistricts: {len(districts)}")
    print(f"Years: {len(years)}")
    print(f"Total API calls: {len(districts) * len(years)}")
    print(f"\nStarting extraction...\n")
    
    all_data = []
    success_count = 0
    fail_count = 0
    
    for i, (district_name, district_info) in enumerate(districts.items(), 1):
        print(f"\n[{i}/{len(districts)}] {district_name}")
        
        for year in years:
            print(f"  {year}...", end=" ", flush=True)
            
            data = call_api(
                district_name,
                district_info['loctype'],
                district_info['locuuid'],
                district_info['parentuuid'],
                year
            )
            
            if data:
                # District call returns multiple taluks
                for taluk_record in data:
                    metrics = extract_metrics_corrected(taluk_record)
                    if metrics:
                        record = {
                            "state": "Tamil Nadu",
                            "district": district_name,
                            "taluk": metrics["location_name"],
                            "year": year,
                            "total_availability": metrics["total_availability"],
                            "total_draft": metrics["total_draft"],
                            "total_recharge": metrics["total_recharge"],
                            "stage_category": metrics["stage_category"]
                        }
                        all_data.append(record)
                print(f"✓ ({len(data)} taluks)")
                success_count += len(data)
            else:
                print("✗")
                fail_count += 1
            
            time.sleep(0.5)  # Be nice to the server
        
        # Save progress every 5 districts
        if i % 5 == 0:
            with open('backend/groundwater_data_temp.json', 'w') as f:
                json.dump(all_data, f, indent=2)
            print(f"  Progress saved ({len(all_data)} records)")
    
    # Final save
    print(f"\n{'='*70}")
    print(f"EXTRACTION COMPLETE")
    print(f"{'='*70}")
    print(f"Success: {success_count}")
    print(f"Failed: {fail_count}")
    print(f"Total records: {len(all_data)}")
    
    # Save as JSON
    with open('backend/groundwater_data_corrected.json', 'w') as f:
        json.dump(all_data, f, indent=2)
    print(f"\nSaved to: backend/groundwater_data_corrected.json")
    
    # Save as CSV
    if all_data:
        with open('backend/groundwater_data_corrected.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=all_data[0].keys())
            writer.writeheader()
            writer.writerows(all_data)
        print(f"Saved to: backend/groundwater_data_corrected.csv")
        
        # Show sample with draft values
        print(f"\nSample records (checking draft values):")
        for record in all_data[:5]:
            print(f"  {record['district']}/{record['taluk']} ({record['year']})")
            print(f"    Draft: {record['total_draft']}, Recharge: {record['total_recharge']}, Status: {record['stage_category']}")

if __name__ == "__main__":
    extract_corrected_data()
