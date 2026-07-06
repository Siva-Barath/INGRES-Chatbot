"""Test chatbot queries to debug blank screen issue"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from chatbot import process_query
import json

# Test queries that cause blank screen
test_queries = [
    "Show trend for Coimbatore",
    "List over-exploited districts",
    "What is the status of Salem?"
]

for query in test_queries:
    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print('='*60)
    
    result = process_query(query)
    print(json.dumps(result, indent=2, default=str))
