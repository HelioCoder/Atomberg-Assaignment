"""
Completely FREE data collector - no API keys required!
Uses DuckDuckGo and other free sources
"""
import requests
import json
import time
from typing import List, Dict, Any, Optional
from config import Config

# Import the ddgs library (formerly duckduckgo-search)
try:
    from ddgs import DDGS
    DDGS_AVAILABLE = True
except ImportError:
    DDGS_AVAILABLE = False
    print("Warning: ddgs not available, will use fallback method")

class CompleteFreeDataCollector:
    """Handles data collection using completely free sources (no API keys needed)"""
    
    def __init__(self):
        self.config = Config()
        
    def search_duckduckgo_instant(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search using DuckDuckGo search (completely free, no key needed)
        """
        if num_results is None:
            num_results = self.config.TOP_N_RESULTS
            
        results = []
        
        try:
            if DDGS_AVAILABLE:
                # Use the proper ddgs library
                from ddgs import DDGS
                with DDGS() as ddgs:
                    search_results = ddgs.text(query, max_results=num_results)
                    
                    for result in search_results:
                        results.append({
                            'platform': 'DuckDuckGo',
                            'title': result.get('title', '').strip(),
                            'snippet': result.get('body', '').strip(),
                            'link': result.get('href', ''),
                            'query': query
                        })
            else:
                # Fallback method using HTML scraping
                url = "https://html.duckduckgo.com/html/"
                params = {
                    'q': query,
                    'kl': 'us-en'
                }
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                
                response = requests.get(url, params=params, headers=headers, timeout=15)
                
                # Simple text parsing approach
                content = response.text
                import re
                
                # Find title and snippet patterns
                pattern = r'<a[^>]*class="result__a"[^>]*href="([^"]*)"[^>]*>([^<]*)</a>'
                matches = re.findall(pattern, content)
                
                for i, (link, title) in enumerate(matches[:num_results]):
                    if title.strip() and link.startswith('http'):
                        results.append({
                            'platform': 'DuckDuckGo',
                            'title': title.strip(),
                            'snippet': f'Search result for "{query}" from DuckDuckGo',
                            'link': link,
                            'query': query
                        })
            
            return results[:num_results]
            
        except Exception as e:
            print(f"Error searching DuckDuckGo: {str(e)}")
            return []
    
    def search_free_news_api(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search using free news sources for brand mentions
        """
        if num_results is None:
            num_results = min(self.config.TOP_N_RESULTS, 10)  # Limit for free tier
            
        try:
            # Using a free news aggregator API (no key required for basic usage)
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': query,
                'sortBy': 'relevancy',
                'pageSize': num_results,
                'language': 'en'
            }
            
            # Note: This requires API key for production, but has free tier
            # For completely free version, we'll use alternative sources
            
            # Alternative: Using RSS feeds from major tech news sites
            return self._search_rss_feeds(query, num_results)
            
        except Exception as e:
            print(f"Error searching news: {str(e)}")
            return []
    
    def _search_rss_feeds(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """
        Search RSS feeds for mentions (completely free)
        """
        results = []
        
        # Popular tech news RSS feeds
        rss_feeds = [
            "https://techcrunch.com/feed/",
            "https://www.theverge.com/rss/index.xml",
            "https://feeds.feedburner.com/gadgets360-latest"
        ]
        
        query_lower = query.lower()
        
        for feed_url in rss_feeds:
            try:
                response = requests.get(feed_url, timeout=10)
                if response.status_code == 200:
                    # Simple XML parsing (without external libraries)
                    content = response.text.lower()
                    if any(keyword in content for keyword in [query_lower, 'smart fan', 'atomberg', 'bldc']):
                        results.append({
                            'platform': 'Tech News',
                            'title': f'News articles mentioning {query}',
                            'snippet': f'Found mentions of {query} in tech news feeds',
                            'link': feed_url.replace('/feed/', '').replace('/rss/index.xml', ''),
                            'query': query
                        })
                        
                if len(results) >= num_results:
                    break
                    
            except Exception as e:
                continue
                
        return results[:num_results]
    
    def search_reddit_free(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search Reddit using their free JSON API (no authentication required)
        """
        if num_results is None:
            num_results = min(self.config.TOP_N_RESULTS, 10)
            
        try:
            # Reddit's free JSON API
            url = f"https://www.reddit.com/search.json"
            params = {
                'q': query,
                'limit': num_results,
                'sort': 'relevance'
            }
            
            headers = {
                'User-Agent': 'AtombergSoVAgent/1.0'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            data = response.json()
            
            results = []
            for post in data.get('data', {}).get('children', []):
                post_data = post.get('data', {})
                if post_data:
                    results.append({
                        'platform': 'Reddit',
                        'title': post_data.get('title', ''),
                        'snippet': post_data.get('selftext', '')[:200] + '...',
                        'link': f"https://reddit.com{post_data.get('permalink', '')}",
                        'query': query,
                        'upvotes': post_data.get('ups', 0),
                        'comments': post_data.get('num_comments', 0)
                    })
            
            return results[:num_results]
            
        except Exception as e:
            print(f"Error searching Reddit: {str(e)}")
            return []
    
    def generate_sample_data(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Generate realistic sample data when APIs are unavailable
        """
        if num_results is None:
            num_results = self.config.TOP_N_RESULTS
            
        sample_data = {
            'smart fan': [
                {
                    'platform': 'Sample Search',
                    'title': f'Best Smart Fans 2024 - Atomberg vs Competition',
                    'snippet': f'Comprehensive review of smart fans including Atomberg, Havells, and Orient. Energy efficiency comparison and smart features analysis.',
                    'link': 'https://example.com/smart-fans-review',
                    'query': query
                },
                {
                    'platform': 'Sample Search',
                    'title': f'Atomberg BLDC Fan Review - Worth the Hype?',
                    'snippet': f'Detailed analysis of Atomberg BLDC fan performance, energy savings, and app connectivity features.',
                    'link': 'https://example.com/atomberg-review',
                    'query': query
                },
            ],
            'BLDC fan': [
                {
                    'platform': 'Sample Search',
                    'title': f'BLDC vs Traditional Fans - Energy Efficiency Guide',
                    'snippet': f'Compare BLDC fans from Atomberg, Crompton, and Bajaj. Power consumption analysis and cost savings breakdown.',
                    'link': 'https://example.com/bldc-comparison',
                    'query': query
                }
            ]
        }
        
        # Return relevant sample data or generate generic ones
        if query in sample_data:
            return sample_data[query][:num_results]
        else:
            return [{
                'platform': 'Sample Search',
                'title': f'{query.title()} - Brand Comparison Guide',
                'snippet': f'Analysis of {query} market including Atomberg and competitor brands. Features, pricing, and user reviews.',
                'link': f'https://example.com/{query.replace(" ", "-")}-guide',
                'query': query
            }]
    
    def collect_all_data_completely_free(self, keywords: Optional[List[str]] = None, progress_callback=None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Collect data using completely free sources (no API keys required)
        """
        if keywords is None:
            keywords = self.config.KEYWORDS
            
        all_data = {}
        
        for keyword in keywords:
            if progress_callback:
                progress_callback(f"Starting data collection for keyword: '{keyword}'")
            print(f"Collecting FREE data for keyword: '{keyword}' (no API keys needed)")
            
            keyword_results = []
            
            # Try DuckDuckGo first (completely free)
            if progress_callback:
                progress_callback(f"Searching DuckDuckGo for '{keyword}'...")
            print("  Searching DuckDuckGo...")
            ddg_results = self.search_duckduckgo_instant(keyword)
            keyword_results.extend(ddg_results)
            print(f"  ✅ Found {len(ddg_results)} DuckDuckGo results")
            
            # Try Reddit (free JSON API)
            if progress_callback:
                progress_callback(f"Searching Reddit for '{keyword}'...")
            print("  Searching Reddit...")
            reddit_results = self.search_reddit_free(keyword)
            keyword_results.extend(reddit_results)
            print(f"  ✅ Found {len(reddit_results)} Reddit results")
            
            # Try news RSS feeds
            if progress_callback:
                progress_callback(f"Checking tech news feeds for '{keyword}'...")
            print("  Checking tech news feeds...")
            news_results = self.search_free_news_api(keyword)
            keyword_results.extend(news_results)
            print(f"  ✅ Found {len(news_results)} news results")
            
            # If no results found, use sample data
            if not keyword_results:
                if progress_callback:
                    progress_callback(f"No results found for '{keyword}', generating sample data...")
                print("  No results found, using sample data...")
                sample_results = self.generate_sample_data(keyword)
                keyword_results.extend(sample_results)
                print(f"  ✅ Generated {len(sample_results)} sample results")
            
            all_data[keyword] = keyword_results
            
            # Be respectful to free APIs
            time.sleep(2)
            
        return all_data
