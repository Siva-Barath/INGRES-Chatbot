"""
INGRES Location UUID Scraper
Extracts location names and their UUIDs from the INGRES portal
"""

import requests
from bs4 import BeautifulSoup
import json
import re

def scrape_ingres_locations():
    """Scrape INGRES website to extract location UUIDs"""
    
    print("Scraping INGRES portal for location UUIDs...\n")
    
    # Main INGRES portal URL
    base_url = "https://ingres.iith.ac.in"
    
    try:
        # Get the main page
        print("Fetching main page...")
        response = requests.get(base_url, timeout=10)
        
        if response.status_code != 200:
            print(f"Failed to fetch page: {response.status_code}")
            return
        
        # Look for JavaScript files that might contain location data
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find all script tags
        scripts = soup.find_all('script', src=True)
        
        print(f"Found {len(scripts)} script files\n")
        
        location_data = {}
        
        # Check each script file for location data
        for script in scripts:
            script_url = script['src']
            if not script_url.startswith('http'):
                script_url = base_url + script_url
            
            try:
                print(f"Checking: {script_url}")
                script_response = requests.get(script_url, timeout=10)
                script_content = script_response.text
                
                # Look for UUID patterns (format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
                uuid_pattern = r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
                uuids = re.findall(uuid_pattern, script_content, re.IGNORECASE)
                
                if uuids:
                    print(f"  Found {len(set(uuids))} unique UUIDs")
                    
                    # Try to find location names near UUIDs
                    for uuid in set(uuids):
                        # Look for location name patterns near the UUID
                        context_start = max(0, script_content.find(uuid) - 200)
                        context_end = min(len(script_content), script_content.find(uuid) + 200)
                        context = script_content[context_start:context_end]
                        
                        # Look for common location name patterns
                        name_patterns = [
                            r'"name"\s*:\s*"([^"]+)"',
                            r'"locname"\s*:\s*"([^"]+)"',
                            r'"locationName"\s*:\s*"([^"]+)"',
                        ]
                        
                        for pattern in name_patterns:
                            matches = re.findall(pattern, context, re.IGNORECASE)
                            if matches:
                                location_data[matches[0]] = uuid
                                break
                
            except Exception as e:
                print(f"  ⚠ Error: {str(e)}")
        
        print(f"\nExtracted {len(location_data)} locations with UUIDs\n")
        
        if location_data:
            print("Sample locations found:")
            for i, (name, uuid) in enumerate(list(location_data.items())[:10]):
                print(f"  {name}: {uuid}")
            
            # Save to file
            with open('backend/location_uuids.json', 'w') as f:
                json.dump(location_data, f, indent=2)
            print(f"\nSaved to backend/location_uuids.json")
        else:
            print("No location data found in scripts")
            print("\nAlternative: Inspect network requests on INGRES website")
            print("   1. Open https://ingres.iith.ac.in in browser")
            print("   2. Open Developer Tools (F12)")
            print("   3. Go to Network tab")
            print("   4. Click on different locations on the map")
            print("   5. Look for API calls with location UUIDs")
        
    except Exception as e:
        print(f"Error: {str(e)}")

def scrape_from_api_calls():
    """Try to get locations from INGRES API endpoints"""
    
    print("\nTrying INGRES API endpoints...\n")
    
    base_url = "https://ingres.iith.ac.in/api/gec/"
    
    endpoints = [
        ("getStates", {}),
        ("getDistricts", {"state": "Tamil Nadu"}),
        ("getTaluks", {"state": "Tamil Nadu", "district": "Salem"}),
        ("getLocations", {}),
        ("getAllLocations", {}),
    ]
    
    for endpoint, params in endpoints:
        try:
            url = base_url + endpoint
            print(f"Trying: {url}")
            
            # Try GET
            response = requests.get(url, params=params, timeout=5)
            if response.status_code == 200 and response.text and len(response.text) > 2:
                print(f"  GET returned data: {len(response.text)} bytes")
                try:
                    data = response.json()
                    print(f"  JSON data: {str(data)[:200]}")
                except:
                    pass
            
            # Try POST
            response = requests.post(url, json=params, timeout=5)
            if response.status_code == 200 and response.text and len(response.text) > 2:
                print(f"  POST returned data: {len(response.text)} bytes")
                try:
                    data = response.json()
                    print(f"  JSON data: {str(data)[:200]}")
                except:
                    pass
                    
        except Exception as e:
            pass

if __name__ == "__main__":
    scrape_ingres_locations()
    scrape_from_api_calls()
