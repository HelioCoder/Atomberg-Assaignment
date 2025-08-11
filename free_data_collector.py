"""
Alternative data collector using free APIs and web scraping
"""
import requests
import json
import time
import os
from typing import List, Dict, Any, Optional
from config import Config

class FreeDataCollector:
    """Handles data collection using free APIs and web scraping"""
    
    def __init__(self):
        self.config = Config()
        
    def search_duckduckgo(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search using DuckDuckGo Instant Answer API (completely free)
        
        Args:
            query: Search query string
            num_results: Number of results to retrieve
            
        Returns:
            List of search result dictionaries
        """
        if num_results is None:
            num_results = self.config.TOP_N_RESULTS
            
        try:
            # DuckDuckGo Instant Answer API
            url = "https://api.duckduckgo.com/"
            params = {
                'q': query,
                'format': 'json',
                'no_html': '1',
                'skip_disambig': '1'
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            results = []
            
            # Process instant answer if available
            if data.get('Abstract'):
                results.append({
                    'platform': 'DuckDuckGo',
                    'title': data.get('Heading', query),
                    'snippet': data.get('Abstract', ''),
                    'link': data.get('AbstractURL', ''),
                    'query': query
                })
            
            # Process related topics
            for topic in data.get('RelatedTopics', [])[:num_results]:
                if isinstance(topic, dict) and 'Text' in topic:
                    results.append({
                        'platform': 'DuckDuckGo',
                        'title': topic.get('Text', '')[:100] + '...',
                        'snippet': topic.get('Text', ''),
                        'link': topic.get('FirstURL', ''),
                        'query': query
                    })
            
            return results[:num_results]
            
        except Exception as e:
            print(f"Error searching DuckDuckGo: {str(e)}")
            return []
    
    def search_bing_free(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search using Bing Search API (1000 free searches/month)
        Note: Requires Bing API key in .env as BING_API_KEY
        """
        if num_results is None:
            num_results = self.config.TOP_N_RESULTS
            
        bing_key = os.getenv('BING_API_KEY')
        if not bing_key:
            print("Bing API key not found. Add BING_API_KEY to .env file")
            return []
            
        try:
            endpoint = "https://api.bing.microsoft.com/v7.0/search"
            headers = {'Ocp-Apim-Subscription-Key': bing_key}
            params = {'q': query, 'count': num_results}
            
            response = requests.get(endpoint, headers=headers, params=params)
            data = response.json()
            
            results = []
            for item in data.get('webPages', {}).get('value', []):
                results.append({
                    'platform': 'Bing',
                    'title': item.get('name', ''),
                    'snippet': item.get('snippet', ''),
                    'link': item.get('url', ''),
                    'query': query
                })
                
            return results
            
        except Exception as e:
            print(f"Error searching Bing: {str(e)}")
            return []
    
    def search_youtube_free(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search YouTube using Invidious API (free, no key required)
        """
        if num_results is None:
            num_results = self.config.TOP_N_RESULTS
            
        try:
            # Use public Invidious instance
            base_url = "https://invidious.io/api/v1/search"
            params = {
                'q': query,
                'type': 'video',
                'sort_by': 'relevance'
            }
            
            response = requests.get(base_url, params=params)
            data = response.json()
            
            results = []
            for video in data[:num_results]:
                results.append({
                    'platform': 'YouTube',
                    'title': video.get('title', ''),
                    'description': video.get('description', ''),
                    'channel': video.get('author', ''),
                    'video_id': video.get('videoId', ''),
                    'view_count': video.get('viewCount', 0),
                    'like_count': 0,  # Not available in free API
                    'comment_count': 0,  # Not available in free API
                    'query': query
                })
                
            return results
            
        except Exception as e:
            print(f"Error searching YouTube (Invidious): {str(e)}")
            # Fallback to another instance
            try:
                base_url = "https://vid.puffyan.us/api/v1/search"
                response = requests.get(base_url, params=params)
                data = response.json()
                
                results = []
                for video in data[:num_results]:
                    results.append({
                        'platform': 'YouTube',
                        'title': video.get('title', ''),
                        'description': video.get('description', ''),
                        'channel': video.get('author', ''),
                        'video_id': video.get('videoId', ''),
                        'view_count': video.get('viewCount', 0),
                        'like_count': 0,
                        'comment_count': 0,
                        'query': query
                    })
                    
                return results
                
            except:
                print("All Invidious instances failed")
                return []
    
    def search_serpapi_free(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search using SerpAPI (100 free searches/month)
        Note: Requires SerpAPI key in .env as SERPAPI_KEY
        """
        if num_results is None:
            num_results = self.config.TOP_N_RESULTS
            
        serpapi_key = os.getenv('SERPAPI_KEY')
        if not serpapi_key:
            print("SerpAPI key not found. Add SERPAPI_KEY to .env file")
            return []
            
        try:
            url = "https://serpapi.com/search.json"
            params = {
                'engine': 'google',
                'q': query,
                'api_key': serpapi_key,
                'num': num_results
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            results = []
            for item in data.get('organic_results', []):
                results.append({
                    'platform': 'Google (SerpAPI)',
                    'title': item.get('title', ''),
                    'snippet': item.get('snippet', ''),
                    'link': item.get('link', ''),
                    'query': query
                })
                
            return results
            
        except Exception as e:
            print(f"Error searching SerpAPI: {str(e)}")
            return []
    
    def collect_all_data_free(self, keywords: Optional[List[str]] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Collect data using free APIs for all keywords
        """
        if keywords is None:
            keywords = self.config.KEYWORDS
            
        all_data = {}
        
        for keyword in keywords:
            print(f"Collecting FREE data for keyword: '{keyword}'")
            
            keyword_results = []
            
            # Try DuckDuckGo first (completely free)
            ddg_results = self.search_duckduckgo(keyword)
            keyword_results.extend(ddg_results)
            print(f"  Found {len(ddg_results)} DuckDuckGo results")
            
            # Try YouTube via Invidious (free)
            youtube_results = self.search_youtube_free(keyword)
            keyword_results.extend(youtube_results)
            print(f"  Found {len(youtube_results)} YouTube results")
            
            # If you have SerpAPI key, try it
            serpapi_results = self.search_serpapi_free(keyword)
            keyword_results.extend(serpapi_results)
            print(f"  Found {len(serpapi_results)} SerpAPI results")
            
            # If you have Bing API key, try it
            bing_results = self.search_bing_free(keyword)
            keyword_results.extend(bing_results)
            print(f"  Found {len(bing_results)} Bing results")
            
            all_data[keyword] = keyword_results
            
            # Add delay to be respectful to free APIs
            time.sleep(1)
            
        return all_data
