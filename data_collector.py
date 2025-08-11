"""
Data collection module for gathering search results from Google and YouTube
"""
import requests
import json
from googleapiclient.discovery import build
from typing import List, Dict, Any, Optional
from config import Config

class DataCollector:
    """Handles data collection from Google and YouTube APIs"""
    
    def __init__(self):
        self.config = Config()
        
    def search_google(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search Google using Custom Search API
        
        Args:
            query: Search query string
            num_results: Number of results to retrieve (default from config)
            
        Returns:
            List of search result dictionaries
        """
        if not self.config.GOOGLE_API_KEY or not self.config.GOOGLE_CSE_ID:
            print("Warning: Google API credentials not configured")
            return []
            
        if num_results is None:
            num_results = self.config.TOP_N_RESULTS
            
        try:
            service = build("customsearch", "v1", developerKey=self.config.GOOGLE_API_KEY)
            
            results = []
            start_index = 1
            
            # Google Custom Search API returns max 10 results per request
            while len(results) < num_results and start_index <= 91:  # API limit
                batch_size = min(10, num_results - len(results))
                
                res = service.cse().list(
                    q=query,
                    cx=self.config.GOOGLE_CSE_ID,
                    num=batch_size,
                    start=start_index
                ).execute()
                
                if 'items' in res:
                    for item in res['items']:
                        results.append({
                            'platform': 'Google',
                            'title': item.get('title', ''),
                            'snippet': item.get('snippet', ''),
                            'link': item.get('link', ''),
                            'query': query
                        })
                else:
                    break
                    
                start_index += 10
                
            return results[:num_results]
            
        except Exception as e:
            print(f"Error searching Google: {str(e)}")
            return []
    
    def search_youtube(self, query: str, num_results: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search YouTube using YouTube Data API
        
        Args:
            query: Search query string
            num_results: Number of results to retrieve (default from config)
            
        Returns:
            List of video result dictionaries
        """
        if not self.config.YOUTUBE_API_KEY:
            print("Warning: YouTube API key not configured")
            return []
            
        if num_results is None:
            num_results = self.config.TOP_N_RESULTS
            
        try:
            youtube = build('youtube', 'v3', developerKey=self.config.YOUTUBE_API_KEY)
            
            # Search for videos
            search_response = youtube.search().list(
                q=query,
                part='id,snippet',
                type='video',
                maxResults=min(num_results, 50),  # API limit
                order='relevance'
            ).execute()
            
            video_ids = [item['id']['videoId'] for item in search_response['items']]
            
            # Get video statistics
            videos_response = youtube.videos().list(
                part='statistics,snippet',
                id=','.join(video_ids)
            ).execute()
            
            results = []
            for video in videos_response['items']:
                stats = video.get('statistics', {})
                snippet = video.get('snippet', {})
                
                results.append({
                    'platform': 'YouTube',
                    'title': snippet.get('title', ''),
                    'description': snippet.get('description', ''),
                    'channel': snippet.get('channelTitle', ''),
                    'video_id': video['id'],
                    'view_count': int(stats.get('viewCount', 0)),
                    'like_count': int(stats.get('likeCount', 0)),
                    'comment_count': int(stats.get('commentCount', 0)),
                    'query': query
                })
                
            return results
            
        except Exception as e:
            print(f"Error searching YouTube: {str(e)}")
            return []
    
    def collect_all_data(self, keywords: Optional[List[str]] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Collect data from all platforms for all keywords
        
        Args:
            keywords: List of keywords to search (default from config)
            
        Returns:
            Dictionary with keyword as key and list of results as value
        """
        if keywords is None:
            keywords = self.config.KEYWORDS
            
        all_data = {}
        
        for keyword in keywords:
            print(f"Collecting data for keyword: '{keyword}'")
            
            keyword_results = []
            
            # Collect Google results
            google_results = self.search_google(keyword)
            keyword_results.extend(google_results)
            print(f"  Found {len(google_results)} Google results")
            
            # Collect YouTube results
            youtube_results = self.search_youtube(keyword)
            keyword_results.extend(youtube_results)
            print(f"  Found {len(youtube_results)} YouTube results")
            
            all_data[keyword] = keyword_results
            
        return all_data
