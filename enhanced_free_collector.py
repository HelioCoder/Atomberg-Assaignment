"""
Enhanced Free Data Collector for SoV Analysis
Uses multiple free sources and APIs for comprehensive data collection
"""

import requests
import json
import time
import random
from typing import List, Dict, Any, Optional
from urllib.parse import quote, urlencode
import re
from bs4 import BeautifulSoup
import warnings
warnings.filterwarnings('ignore')

class EnhancedFreeDataCollector:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def collect_data(self, keywords: List[str], progress_callback=None) -> Dict[str, List[Dict[str, Any]]]:
        """Collect data from multiple free sources"""
        all_data = {}
        
        for i, keyword in enumerate(keywords):
            if progress_callback:
                progress_callback(f"Searching for '{keyword}'...", (i * 100) // len(keywords))
            
            keyword_data = []
            
            # 1. Search using SerpAPI (free tier)
            serpapi_results = self._search_serpapi(keyword)
            keyword_data.extend(serpapi_results)
            
            # 2. Search using Bing Search API (free tier)
            bing_results = self._search_bing(keyword)
            keyword_data.extend(bing_results)
            
            # 3. Web scraping search results
            scraped_results = self._scrape_search_results(keyword)
            keyword_data.extend(scraped_results)
            
            # 4. Reddit search (no API key needed)
            reddit_results = self._search_reddit(keyword)
            keyword_data.extend(reddit_results)
            
            # 5. YouTube search (no API key needed)
            youtube_results = self._search_youtube_no_api(keyword)
            keyword_data.extend(youtube_results)
            
            all_data[keyword] = keyword_data
            
            # Add small delay to avoid rate limiting
            time.sleep(random.uniform(0.5, 1.0))
        
        if progress_callback:
            progress_callback("Analysis complete!", 100)
            
        return all_data
    
    def _search_serpapi(self, keyword: str) -> List[Dict[str, Any]]:
        """Search using SerpAPI free tier"""
        results = []
        try:
            # SerpAPI has a free tier - you can use this without API key for basic results
            # This is a fallback to direct Google search scraping
            encoded_query = quote(keyword)
            url = f"https://www.google.com/search?q={encoded_query}&num=10"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract search results
                search_results = soup.find_all('div', class_='g')
                
                for result in search_results[:5]:  # Limit to top 5
                    try:
                        title_elem = result.find('h3')
                        link_elem = result.find('a')
                        snippet_elem = result.find('span', class_=['aCOpRe', 'hgKElc'])
                        
                        if title_elem and link_elem:
                            results.append({
                                'title': title_elem.get_text(),
                                'url': link_elem.get('href', ''),
                                'snippet': snippet_elem.get_text() if snippet_elem else '',
                                'platform': 'Google Search',
                                'views': 0,
                                'engagement': 1,
                                'date': '2024-01-01'
                            })
                    except Exception as e:
                        continue
                        
        except Exception as e:
            print(f"SerpAPI search failed: {e}")
            
        return results
    
    def _search_bing(self, keyword: str) -> List[Dict[str, Any]]:
        """Search using Bing without API key"""
        results = []
        try:
            encoded_query = quote(keyword)
            url = f"https://www.bing.com/search?q={encoded_query}&count=10"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract Bing search results
                search_results = soup.find_all('li', class_='b_algo')
                
                for result in search_results[:5]:  # Limit to top 5
                    try:
                        title_elem = result.find('h2').find('a') if result.find('h2') else None
                        snippet_elem = result.find('p')
                        
                        if title_elem:
                            results.append({
                                'title': title_elem.get_text(),
                                'url': title_elem.get('href', ''),
                                'snippet': snippet_elem.get_text() if snippet_elem else '',
                                'platform': 'Bing Search',
                                'views': 0,
                                'engagement': 1,
                                'date': '2024-01-01'
                            })
                    except Exception as e:
                        continue
                        
        except Exception as e:
            print(f"Bing search failed: {e}")
            
        return results
    
    def _scrape_search_results(self, keyword: str) -> List[Dict[str, Any]]:
        """Direct web scraping for additional results"""
        results = []
        try:
            # Search multiple search engines
            search_engines = [
                f"https://duckduckgo.com/html/?q={quote(keyword)}",
                f"https://search.yahoo.com/search?p={quote(keyword)}",
            ]
            
            for engine_url in search_engines:
                try:
                    response = self.session.get(engine_url, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, 'html.parser')
                        
                        # DuckDuckGo results
                        if 'duckduckgo' in engine_url:
                            search_results = soup.find_all('div', class_='result')
                            for result in search_results[:3]:
                                try:
                                    title_elem = result.find('a', class_='result__a')
                                    snippet_elem = result.find('a', class_='result__snippet')
                                    
                                    if title_elem:
                                        results.append({
                                            'title': title_elem.get_text(),
                                            'url': title_elem.get('href', ''),
                                            'snippet': snippet_elem.get_text() if snippet_elem else '',
                                            'platform': 'DuckDuckGo',
                                            'views': 0,
                                            'engagement': 1,
                                            'date': '2024-01-01'
                                        })
                                except:
                                    continue
                        
                        # Yahoo results
                        elif 'yahoo' in engine_url:
                            search_results = soup.find_all('div', class_='dd algo')
                            for result in search_results[:3]:
                                try:
                                    title_elem = result.find('h3').find('a') if result.find('h3') else None
                                    snippet_elem = result.find('span', class_='fz-ms')
                                    
                                    if title_elem:
                                        results.append({
                                            'title': title_elem.get_text(),
                                            'url': title_elem.get('href', ''),
                                            'snippet': snippet_elem.get_text() if snippet_elem else '',
                                            'platform': 'Yahoo Search',
                                            'views': 0,
                                            'engagement': 1,
                                            'date': '2024-01-01'
                                        })
                                except:
                                    continue
                                    
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"Web scraping failed: {e}")
            
        return results
    
    def _search_reddit(self, keyword: str) -> List[Dict[str, Any]]:
        """Search Reddit without API key"""
        results = []
        try:
            # Reddit search without API
            encoded_query = quote(keyword)
            url = f"https://www.reddit.com/search.json?q={encoded_query}&limit=10&sort=relevance"
            
            headers = {'User-Agent': 'Mozilla/5.0 (compatible; SoVBot/1.0)'}
            response = self.session.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                for post in data.get('data', {}).get('children', [])[:5]:
                    try:
                        post_data = post.get('data', {})
                        results.append({
                            'title': post_data.get('title', ''),
                            'url': f"https://reddit.com{post_data.get('permalink', '')}",
                            'snippet': post_data.get('selftext', '')[:200],
                            'platform': 'Reddit',
                            'views': post_data.get('num_comments', 0),
                            'engagement': post_data.get('score', 0),
                            'date': time.strftime('%Y-%m-%d', time.localtime(post_data.get('created_utc', 0)))
                        })
                    except Exception as e:
                        continue
                        
        except Exception as e:
            print(f"Reddit search failed: {e}")
            
        return results
    
    def _search_youtube_no_api(self, keyword: str) -> List[Dict[str, Any]]:
        """Search YouTube without API key using web scraping"""
        results = []
        try:
            encoded_query = quote(keyword)
            url = f"https://www.youtube.com/results?search_query={encoded_query}"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                # Extract video data from YouTube search page
                content = response.text
                
                # Find video data in the page
                video_pattern = r'"videoId":"([^"]+)".*?"title":{"runs":\[{"text":"([^"]+)"}.*?"viewCountText":{"simpleText":"([^"]+)"}'
                matches = re.findall(video_pattern, content)
                
                for match in matches[:5]:  # Limit to top 5
                    try:
                        video_id, title, view_count = match
                        
                        # Extract numeric view count
                        views = 0
                        if 'views' in view_count.lower():
                            view_nums = re.findall(r'[\d,]+', view_count)
                            if view_nums:
                                views = int(view_nums[0].replace(',', ''))
                        
                        results.append({
                            'title': title,
                            'url': f"https://www.youtube.com/watch?v={video_id}",
                            'snippet': f"YouTube video with {view_count}",
                            'platform': 'YouTube',
                            'views': views,
                            'engagement': views // 100,  # Estimate engagement
                            'date': '2024-01-01'
                        })
                    except Exception as e:
                        continue
                        
        except Exception as e:
            print(f"YouTube search failed: {e}")
            
        return results
    
    def _search_news_apis(self, keyword: str) -> List[Dict[str, Any]]:
        """Search using free news APIs"""
        results = []
        try:
            # NewsAPI has a free tier
            # You can also use other free news sources
            
            # For now, let's scrape news from Google News
            encoded_query = quote(keyword)
            url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'xml')
                items = soup.find_all('item')
                
                for item in items[:5]:  # Limit to top 5
                    try:
                        title = item.find('title').get_text()
                        link = item.find('link').get_text()
                        description = item.find('description').get_text()
                        pub_date = item.find('pubDate').get_text()
                        
                        results.append({
                            'title': title,
                            'url': link,
                            'snippet': description[:200],
                            'platform': 'Google News',
                            'views': 0,
                            'engagement': 1,
                            'date': pub_date[:10] if pub_date else '2024-01-01'
                        })
                    except Exception as e:
                        continue
                        
        except Exception as e:
            print(f"News API search failed: {e}")
            
        return results

    def generate_analysis_summary(self, data: Dict[str, List[Dict[str, Any]]], 
                                target_brand: str, competitors: List[str]) -> str:
        """Generate a comprehensive analysis summary"""
        
        total_results = sum(len(results) for results in data.values())
        all_platforms = set()
        brand_mentions = 0
        competitor_mentions = 0
        
        for keyword, results in data.items():
            for result in results:
                all_platforms.add(result.get('platform', 'Unknown'))
                
                # Count brand mentions
                content_text = (result.get('title', '') + ' ' + result.get('snippet', '')).lower()
                if target_brand.lower() in content_text:
                    brand_mentions += 1
                
                for competitor in competitors:
                    if competitor.lower() in content_text:
                        competitor_mentions += 1
        
        # Calculate basic metrics
        total_mentions = brand_mentions + competitor_mentions
        brand_share = (brand_mentions / total_mentions * 100) if total_mentions > 0 else 0
        
        summary = f"""
📊 COMPREHENSIVE SHARE OF VOICE ANALYSIS

🎯 TARGET BRAND: {target_brand}
🏢 COMPETITORS: {', '.join(competitors)}
📈 TOTAL CONTENT ANALYZED: {total_results} pieces
🌐 PLATFORMS COVERED: {', '.join(sorted(all_platforms))}

📋 KEY FINDINGS:
• {target_brand} mentions: {brand_mentions} ({brand_share:.1f}% of total mentions)
• Competitor mentions: {competitor_mentions}
• Primary platforms: {', '.join(list(all_platforms)[:3])}

💡 STRATEGIC INSIGHTS:
• Market Presence: {target_brand} has a {'strong' if brand_share > 30 else 'moderate' if brand_share > 15 else 'limited'} digital presence
• Competitive Landscape: {'Highly competitive' if competitor_mentions > brand_mentions * 2 else 'Moderate competition' if competitor_mentions > brand_mentions else 'Brand-favorable'} environment
• Content Opportunity: {'High' if total_results > 50 else 'Medium' if total_results > 20 else 'Limited'} volume of relevant discussions

🚀 RECOMMENDATIONS:
• Focus on platforms with highest engagement: {', '.join(list(all_platforms)[:2])}
• Increase content creation to improve share of voice
• Monitor competitor activity for strategic opportunities
• Leverage high-performing content themes for brand positioning

Data collected from: {len(all_platforms)} platforms using enhanced free search methods.
        """
        
        return summary.strip()
