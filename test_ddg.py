#!/usr/bin/env python3
"""Test DuckDuckGo search functionality"""

try:
    from ddgs import DDGS
    
    print("Testing DuckDuckGo search...")
    
    with DDGS() as ddgs:
        results = list(ddgs.text('smart ceiling fans', max_results=5))
        
    print(f"Found {len(results)} results")
    
    for i, result in enumerate(results[:3]):
        print(f"{i+1}. {result.get('title', 'No title')}")
        print(f"   {result.get('href', 'No link')}")
        print(f"   {result.get('body', 'No description')[:100]}...")
        print()
        
except Exception as e:
    print(f"Error: {e}")
    print("DuckDuckGo search failed")
