"""
Enhanced data collector using Perplexity API for semantic search and high-relevance results
"""
import os
import requests
import json
import time
from typing import List, Dict, Any, Optional, Union
from openai import OpenAI
from config import Config

class PerplexityDataCollector:
    """Handles data collection using Perplexity API for high-quality semantic search"""
    
    def __init__(self, api_key: str = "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"):
        self.config = Config()
        self.api_key = api_key
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.perplexity.ai"
        )
    
    def semantic_search(self, query: str, target_brand: Optional[str] = None, competitors: Optional[List[str]] = None, num_results: int = 20) -> List[Dict[str, Any]]:
        """
        Perform semantic search using Perplexity API for highly relevant results
        """
        try:
            # Construct a semantic search prompt
            brands_context = ""
            if target_brand or competitors:
                all_brands = [target_brand] if target_brand else []
                if competitors:
                    all_brands.extend(competitors)
                brands_context = f" focusing on brands like {', '.join(all_brands)}"
            
            search_prompt = f"""
            Search for comprehensive information about "{query}"{brands_context}.
            
            I need detailed information about:
            1. Product reviews and comparisons
            2. User experiences and discussions
            3. Technical specifications and features
            4. Market analysis and brand positioning
            5. Recent news and developments
            
            Focus on finding content that mentions specific brand names, product features, 
            pricing, user feedback, and comparative analysis.
            
            Please provide factual, up-to-date information from reliable sources.
            """
            
            # Make API call to Perplexity
            response = self.client.chat.completions.create(
                model="llama-3.1-sonar-huge-128k-online",  # Perplexity's most capable model with web access
                messages=[
                    {"role": "user", "content": search_prompt}
                ],
                max_tokens=4000,
                temperature=0.1,  # Low temperature for factual content
                stream=False
            )
            
            # Extract the response content
            content = response.choices[0].message.content
            
            # Parse and structure the response
            results = self._parse_perplexity_response(content, query, target_brand, competitors)
            
            return results[:num_results]
            
        except Exception as e:
            print(f"Error in Perplexity semantic search: {e}")
            return []
    
    def _parse_perplexity_response(self, content: str, query: str, target_brand: Optional[str], competitors: Optional[List[str]]) -> List[Dict[str, Any]]:
        """
        Parse Perplexity response into structured data
        """
        results = []
        
        # Split content into sections/paragraphs
        sections = content.split('\n\n')
        
        for i, section in enumerate(sections):
            if len(section.strip()) > 50:  # Filter out very short sections
                results.append({
                    'platform': 'Perplexity AI',
                    'title': f"Semantic Search Result {i+1}: {query}",
                    'snippet': section.strip(),
                    'link': 'https://perplexity.ai',
                    'query': query,
                    'relevance_score': self._calculate_relevance(section, target_brand, competitors),
                    'brands_mentioned': self._extract_brands(section, target_brand, competitors)
                })
        
        # Sort by relevance score
        results.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return results
    
    def _calculate_relevance(self, text: str, target_brand: Optional[str], competitors: Optional[List[str]]) -> float:
        """
        Calculate relevance score based on brand mentions and context
        """
        text_lower = text.lower()
        score = 0.0
        
        # Base score for text length and quality
        score += min(len(text) / 1000, 1.0) * 0.2
        
        # Brand mention scoring
        if target_brand and target_brand.lower() in text_lower:
            score += 0.5
        
        if competitors:
            for competitor in competitors:
                if competitor.lower() in text_lower:
                    score += 0.3
        
        # Keyword relevance (product-related terms)
        relevant_keywords = ['product', 'review', 'comparison', 'features', 'price', 'performance', 'quality']
        for keyword in relevant_keywords:
            if keyword in text_lower:
                score += 0.1
        
        return min(score, 1.0)
    
    def _extract_brands(self, text: str, target_brand: Optional[str], competitors: Optional[List[str]]) -> List[str]:
        """
        Extract brand mentions from text
        """
        mentioned_brands = []
        text_lower = text.lower()
        
        if target_brand and target_brand.lower() in text_lower:
            mentioned_brands.append(target_brand)
        
        if competitors:
            for competitor in competitors:
                if competitor.lower() in text_lower:
                    mentioned_brands.append(competitor)
        
        return mentioned_brands
    
    def generate_analysis_summary(self, query: str, target_brand: str, competitors: List[str], sov_results: Dict) -> str:
        """
        Generate AI-powered analysis summary using Perplexity
        """
        try:
            # Prepare context for analysis
            competitors_str = ', '.join(competitors) if competitors else 'various competitors'
            
            summary_prompt = f"""
            Based on the Share of Voice analysis for "{query}" comparing {target_brand} against {competitors_str}, 
            provide a comprehensive business intelligence summary.
            
            Key metrics from the analysis:
            - Total content pieces analyzed: {sov_results.get('total_content', 'N/A')}
            - {target_brand} Share of Voice: {sov_results.get('target_sov', 'N/A')}%
            - Competitor performance: {competitors_str}
            
            Please provide:
            1. Market Position Analysis: How does {target_brand} position in the {query} market?
            2. Competitive Landscape: Key strengths and weaknesses vs competitors
            3. Brand Perception: What are users saying about {target_brand}?
            4. Strategic Recommendations: 3-5 actionable insights for {target_brand}
            5. Market Trends: Current trends in the {query} industry
            
            Make this actionable for business decision-making.
            """
            
            response = self.client.chat.completions.create(
                model="llama-3.1-sonar-huge-128k-online",
                messages=[
                    {"role": "user", "content": summary_prompt}
                ],
                max_tokens=2000,
                temperature=0.3,
                stream=False
            )
            
            return response.choices[0].message.content or "Analysis summary not available"
            
        except Exception as e:
            print(f"Error generating analysis summary: {e}")
            return f"Analysis Summary: {target_brand} shows competitive performance in the {query} market based on collected data."
    
    def collect_semantic_data(self, keywords: List[str], target_brand: Optional[str] = None, competitors: Optional[List[str]] = None, progress_callback=None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Collect data using semantic search for high relevance
        """
        all_data = {}
        
        for keyword in keywords:
            if progress_callback:
                progress_callback(f"Performing semantic search for '{keyword}' using Perplexity AI...")
            
            print(f"🔍 Semantic search for keyword: '{keyword}' using Perplexity AI")
            
            # Perform semantic search
            semantic_results = self.semantic_search(keyword, target_brand, competitors)
            
            if progress_callback:
                progress_callback(f"Found {len(semantic_results)} high-relevance results for '{keyword}'")
            
            print(f"  ✅ Found {len(semantic_results)} semantic results")
            
            all_data[keyword] = semantic_results
            
            # Be respectful to API rate limits
            time.sleep(1)
        
        return all_data
