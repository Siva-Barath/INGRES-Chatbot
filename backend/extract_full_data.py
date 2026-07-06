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

def extract_key_metrics(data):
    """Extract only essential groundwater metrics from API response"""
    if not data or len(data) == 0:
        return None
    
    record = data[0]
    
    try:
        metrics = {
            "location_name": record.get("locationName", ""),
            "total_availability": record.get("totalGWAvailability", {}).get("total", 0),
            "total_draft": record.get("draft", {}).get("total", {}).get("total", 0),
            "total_recharge": record.get("rainfall", {}).get("total", 0),
            "stage_category": record.get("category", {}).get("total", ""),
            "non_command_availability": record.get("availability", {}).get("non_command", {}).get("av", 0),
            "agriculture_draft": record.get("draft", {}).get("agriculture", {}).get("unit_draft", {}).get("non_command", {}).get("dr", 0),
            "domestic_draft": record.get("draft", {}).get("domestic", {}).get("unit_draft", {}).get("non_command", {}).get("dr", 0),
            "industry_draft": record.get("draft", {}).get("industry", {}).get("unit_draft", {}).get("non_command", {}).get("dr", 0)
        }
        return metrics
    except Exception as e:
        print(f"    Parse error: {e}")
        return None

def extract_all_data():
    """Extract groundwater data for all Tamil Nadu locations across multiple years"""
    
    print("="*70)
    print("EXTRACTING TAMIL NADU GROUNDWATER DATA")
    print("="*70)
    
    # Load locations
    with open('backend/location_uuids.json', 'r') as f:
        locations = json.load(f)
    
    # Years to extract
    years = ["2019-2020", "2020-2021", "2021-2022", "2022-2023", "2023-2024", "2024-2025"]
    
    # Filter only districts (not taluks)
    districts = {k: v for k, v in locations.items() if v.get('loctype') == 'DISTRICT'}
    
    print(f"\nLocations: {len(districts)} districts")
    print(f"Years: {len(years)}")
    print(f"Total API calls: {len(districts) * len(years)}")
    print(f"\nThis will take approximately {(len(districts) * len(years) * 1.5) / 60:.1f} minutes\n")
    print("Starting extraction...\n")
    
    all_data = []
    success_count = 0
    fail_count = 0
    
    for i, (district_name, district_info) in enumerate(districts.items(), 1):
        print(f"\n[{i}/{len(districts)}] {district_name}")
        
        for year in years:
            print(f"  {year}...", end=" ")
            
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
                    metrics = extract_key_metrics([taluk_record])
                    if metrics:
                        record = {
                            "state": "Tamil Nadu",
                            "district": district_name,
                            "taluk": metrics["location_name"],
                            "year": year,
                            **{k: v for k, v in metrics.items() if k != "location_name"}
                        }
                        all_data.append(record)
                print(f"OK ({len(data)} taluks)")
                success_count += len(data)
            else:
                print("NO_DATA")
                fail_count += 1
            
            time.sleep(1)
        
        # Save progress every 10 taluks
        if i % 10 == 0:
            with open('backend/groundwater_data_temp.json', 'w') as f:
                json.dump(all_data, f, indent=2)
            print(f"\n  Progress saved ({len(all_data)} records)")
    
    # Save final data
    print(f"\n{'='*70}")
    print(f"EXTRACTION COMPLETE")
    print(f"{'='*70}")
    print(f"Success: {success_count}")
    print(f"Failed: {fail_count}")
    print(f"Total records: {len(all_data)}")
    
    # Save as JSON
    with open('backend/groundwater_data.json', 'w') as f:
        json.dump(all_data, f, indent=2)
    print(f"\nSaved to: backend/groundwater_data.json")
    
    # Save as CSV
    if all_data:
        with open('backend/groundwater_data.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=all_data[0].keys())
            writer.writeheader()
            writer.writerows(all_data)
        print(f"Saved to: backend/groundwater_data.csv")
    
    # Show sample
    print(f"\nSample record:")
    if all_data:
        sample = all_data[0]
        for key, value in sample.items():
            print(f"  {key}: {value}")

if __name__ == "__main__":
    extract_all_data()
