"""
Test script to verify all category listings work
"""
import sys
sys.path.append('backend')

from chatbot import process_query

# Test all 4 categories
test_queries = [
    "List over-exploited districts",
    "List critical districts",
    "List semi-critical districts",
    "List safe districts"
]

print("=" * 80)
print("TESTING ALL CATEGORY LISTINGS")
print("=" * 80)

for query in test_queries:
    print(f"\n\n{'='*80}")
    print(f"QUERY: {query}")
    print('='*80)
    
    result = process_query(query)
    
    if result['type'] == 'list' and 'formatted' in result:
        formatted = result['formatted']
        print(f"\nTitle: {formatted['title']}")
        print(f"Explanation: {formatted['explanation']}")
        print(f"\nTotal Districts: {formatted.get('total_districts', 0)}")
        print(f"Total Taluks: {formatted.get('total_taluks', 0)}")
        
        if formatted.get('state_risk_pct'):
            print(f"State Risk: {formatted['state_risk_pct']}%")
        
        print(f"\nTop 5 Districts:")
        for i, district in enumerate(formatted['ranked_districts'][:5], 1):
            print(f"  {i}. {district['district'].title()} - {district['count']} taluks")
        
        print(f"\nInsight: {formatted['insight']}")
        
        if len(formatted['ranked_districts']) > 5:
            print(f"\n... and {len(formatted['ranked_districts']) - 5} more districts")
    else:
        print(f"ERROR: {result.get('answer', 'Unknown error')}")

print("\n\n" + "="*80)
print("TEST COMPLETE")
print("="*80)
