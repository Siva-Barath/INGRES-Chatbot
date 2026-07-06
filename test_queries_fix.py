#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from chatbot import process_query

def test_queries():
    """Test the problematic queries"""
    
    test_cases = [
        "Show trend for Coimbatore",
        "List over-exploited districts",
        "Show trend for Salem",
        "List critical districts",
        "What is the status of Coimbatore?"
    ]
    
    print("Testing queries that were causing blank screens...")
    print("=" * 60)
    
    for query in test_cases:
        print(f"\nQuery: {query}")
        print("-" * 40)
        
        try:
            result = process_query(query)
            print(f"Type: {result.get('type', 'unknown')}")
            print(f"Answer: {result.get('answer', 'No answer')[:100]}...")
            
            if result.get('data'):
                print(f"Data: Location={result['data'].get('location', 'N/A')}")
            
            if result.get('trend'):
                print(f"Trend: {len(result['trend'])} data points")
            
            print("SUCCESS")
            
        except Exception as e:
            print(f"ERROR: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Test completed!")

if __name__ == "__main__":
    test_queries()