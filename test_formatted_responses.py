#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from chatbot import process_query

def test_formatted_responses():
    """Test the new formatted responses"""
    
    test_cases = [
        ("Show trend for Coimbatore", "trend"),
        ("List over-exploited districts", "list"),
        ("Compare Salem and Coimbatore", "compare"),
        ("What is the status of Salem?", "status")
    ]
    
    print("Testing formatted responses...")
    print("=" * 60)
    
    for query, expected_type in test_cases:
        print(f"\nQuery: {query}")
        print("-" * 40)
        
        try:
            result = process_query(query)
            print(f"Type: {result.get('type', 'unknown')}")
            print(f"Answer: {result.get('answer', 'No answer')}")
            
            if result.get('formatted'):
                formatted = result['formatted']
                print(f"Formatted Title: {formatted.get('title', 'N/A')}")
                
                if 'insight' in formatted:
                    print(f"Insight: {formatted['insight']}")
                
                if 'comparison_data' in formatted:
                    print("Comparison Data: Available")
                
                if 'districts' in formatted:
                    print(f"Districts: {len(formatted['districts'])} listed")
            
            print("SUCCESS")
            
        except Exception as e:
            print(f"ERROR: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Formatted response test completed!")

if __name__ == "__main__":
    test_formatted_responses()