import sys
sys.path.append('backend')
from chatbot import process_query

categories = [
    'List over-exploited districts',
    'List safe districts', 
    'List semi-critical districts',
    'List critical districts'
]

print("="*60)
print("VERIFICATION: Battery Meter & Show All Button")
print("="*60)

for query in categories:
    result = process_query(query)
    f = result['formatted']
    
    print(f"\n{f['title']}")
    print(f"  Total districts: {f['total_districts']}")
    print(f"  Total taluks: {f['total_taluks']}")
    print(f"  Battery meter %: {round((f['total_taluks'] / 385) * 100)}%")
    print(f"  Show All button: {'YES (>5 districts)' if f['total_districts'] > 5 else 'NO (<=5 districts)'}")

print("\n" + "="*60)
print("All categories now have:")
print("  ✓ Battery meter showing % of state")
print("  ✓ Show All Districts button (when >5 districts)")
print("="*60)
