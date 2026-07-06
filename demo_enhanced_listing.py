"""
Interactive Demo: Enhanced District Listing Feature
Run this to see all the new features in action!
"""
import sys
sys.path.append('backend')

from chatbot import process_query
import time

def print_header(text):
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80 + "\n")

def print_section(title):
    print(f"\n{'─'*80}")
    print(f"  {title}")
    print('─'*80)

def demo_category(query, category_name):
    print_header(f"DEMO: {category_name}")
    print(f"Query: \"{query}\"\n")
    time.sleep(1)
    
    result = process_query(query)
    
    if result['type'] == 'list' and 'formatted' in result:
        formatted = result['formatted']
        
        # Title
        print(f"📊 {formatted['title']}")
        print(f"\n{formatted['explanation']}\n")
        
        # Statistics
        print_section("Statistics")
        print(f"  Total Districts: {formatted.get('total_districts', 0)}")
        print(f"  Total Taluks: {formatted.get('total_taluks', 0)}")
        
        if formatted.get('state_risk_pct'):
            print(f"  State Risk: {formatted['state_risk_pct']}% stressed")
            print(f"  Safe Taluks: {385 - formatted['total_taluks']}")
            print(f"  Stressed Taluks: {formatted['total_taluks']}")
        
        # Top 5 Districts
        print_section("Top 5 Districts (Ranked by Severity)")
        for i, district in enumerate(formatted['ranked_districts'][:5], 1):
            print(f"  {i}. {district['district'].title():20s} - {district['count']:2d} taluks")
        
        if len(formatted['ranked_districts']) > 5:
            print(f"\n  ... and {len(formatted['ranked_districts']) - 5} more districts")
            print(f"  (Click 'Show All Districts' in UI to see complete list)")
        
        # Insight
        print_section("Intelligent Insight")
        print(f"  💡 {formatted['insight']}")
        
        # Suggested Actions
        if len(formatted['ranked_districts']) >= 2:
            print_section("Suggested Actions")
            top1 = formatted['ranked_districts'][0]['district'].title()
            top2 = formatted['ranked_districts'][1]['district'].title()
            print(f"  🔹 Compare {top1} and {top2}")
            print(f"  🔹 Status of {top1}")
        
        print("\n")
    else:
        print(f"❌ Error: {result.get('answer', 'Unknown error')}\n")

def main():
    print("\n" + "="*80)
    print("  🎉 ENHANCED DISTRICT LISTING FEATURE - INTERACTIVE DEMO")
    print("="*80)
    print("\n  This demo showcases all 5 groundwater categories with:")
    print("  ✅ Complete district coverage (not just top 7)")
    print("  ✅ Expandable tables")
    print("  ✅ Category-specific colors and insights")
    print("  ✅ State-level statistics")
    print("  ✅ Interactive action buttons")
    print("\n  Press Enter to continue...")
    input()
    
    # Demo all categories
    categories = [
        ("List over-exploited districts", "Over-Exploited Districts (🔴 Red)"),
        ("List critical districts", "Critical Districts (🟠 Orange)"),
        ("List semi-critical districts", "Semi-Critical Districts (🟡 Yellow)"),
        ("List safe districts", "Safe Districts (🟢 Green)"),
        ("List salinity districts", "Salinity Districts (🔵 Gray)")
    ]
    
    for query, name in categories:
        demo_category(query, name)
        print("\n  Press Enter for next category...")
        input()
    
    # Summary
    print_header("DEMO COMPLETE!")
    print("  ✅ All 5 categories demonstrated")
    print("  ✅ Complete district listings shown")
    print("  ✅ Statistics and insights displayed")
    print("  ✅ Suggested actions provided")
    print("\n  Key Features:")
    print("  • Expandable tables (top 10 → all districts)")
    print("  • Color-coded by category")
    print("  • State-level risk indicators")
    print("  • Intelligent, context-aware insights")
    print("  • Multiple action buttons")
    print("\n  Try it in the UI:")
    print("  1. Start backend: cd backend && python main.py")
    print("  2. Start frontend: cd frontend && npm run dev")
    print("  3. Ask: 'List over-exploited districts'")
    print("  4. Click 'Show All Districts' to expand")
    print("  5. Click action buttons to explore further")
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    main()
