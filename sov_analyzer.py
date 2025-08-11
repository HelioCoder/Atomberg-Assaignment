"""
Share of Voice (SoV) calculation and analysis module
"""
import pandas as pd
from typing import Dict, List, Any, Tuple
from collections import defaultdict
from config import Config

class ShareOfVoiceAnalyzer:
    """Calculates and analyzes Share of Voice metrics for Atomberg vs competitors"""
    
    def __init__(self):
        self.config = Config()
    
    def calculate_mention_sov(self, analyzed_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate Share of Voice based on brand mentions
        
        Args:
            analyzed_data: List of analyzed content with brand mentions
            
        Returns:
            Dictionary with mention-based SoV metrics
        """
        atomberg_mentions = 0
        competitor_mentions = 0
        total_content = len(analyzed_data)
        
        atomberg_content = []
        competitor_content = []
        
        for content in analyzed_data:
            if content.get('has_atomberg', False):
                atomberg_mentions += 1
                atomberg_content.append(content)
            
            if content.get('has_competitors', False):
                competitor_mentions += 1
                competitor_content.append(content)
        
        total_brand_mentions = atomberg_mentions + competitor_mentions
        
        if total_brand_mentions == 0:
            return {
                'mention_sov_percentage': 0.0,
                'atomberg_mentions': 0,
                'competitor_mentions': 0,
                'total_mentions': 0,
                'atomberg_content_percentage': 0.0,
                'atomberg_content': [],
                'competitor_content': []
            }
        
        mention_sov = (atomberg_mentions / total_brand_mentions) * 100
        content_percentage = (atomberg_mentions / total_content) * 100 if total_content > 0 else 0
        
        return {
            'mention_sov_percentage': mention_sov,
            'atomberg_mentions': atomberg_mentions,
            'competitor_mentions': competitor_mentions,
            'total_mentions': total_brand_mentions,
            'atomberg_content_percentage': content_percentage,
            'atomberg_content': atomberg_content,
            'competitor_content': competitor_content
        }
    
    def calculate_engagement_sov(self, analyzed_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate Share of Voice based on engagement metrics (YouTube only)
        
        Args:
            analyzed_data: List of analyzed content with engagement data
            
        Returns:
            Dictionary with engagement-based SoV metrics
        """
        atomberg_engagement = 0
        competitor_engagement = 0
        total_engagement = 0
        
        atomberg_views = 0
        competitor_views = 0
        total_views = 0
        
        for content in analyzed_data:
            # Only YouTube content has engagement metrics
            if content.get('platform') != 'YouTube':
                continue
                
            view_count = content.get('view_count', 0)
            like_count = content.get('like_count', 0)
            comment_count = content.get('comment_count', 0)
            
            engagement = view_count + (like_count * 10) + (comment_count * 5)  # Weighted engagement
            total_engagement += engagement
            total_views += view_count
            
            if content.get('has_atomberg', False):
                atomberg_engagement += engagement
                atomberg_views += view_count
            
            if content.get('has_competitors', False):
                competitor_engagement += engagement
                competitor_views += view_count
        
        total_brand_engagement = atomberg_engagement + competitor_engagement
        total_brand_views = atomberg_views + competitor_views
        
        engagement_sov = 0.0
        view_sov = 0.0
        
        if total_brand_engagement > 0:
            engagement_sov = (atomberg_engagement / total_brand_engagement) * 100
        
        if total_brand_views > 0:
            view_sov = (atomberg_views / total_brand_views) * 100
        
        return {
            'engagement_sov_percentage': engagement_sov,
            'view_sov_percentage': view_sov,
            'atomberg_engagement': atomberg_engagement,
            'competitor_engagement': competitor_engagement,
            'total_brand_engagement': total_brand_engagement,
            'atomberg_views': atomberg_views,
            'competitor_views': competitor_views,
            'total_brand_views': total_brand_views
        }
    
    def calculate_sentiment_sov(self, analyzed_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate Share of Positive Voice based on sentiment analysis
        
        Args:
            analyzed_data: List of analyzed content with sentiment data
            
        Returns:
            Dictionary with sentiment-based SoV metrics
        """
        atomberg_positive = 0
        atomberg_negative = 0
        atomberg_neutral = 0
        
        competitor_positive = 0
        competitor_negative = 0
        competitor_neutral = 0
        
        for content in analyzed_data:
            sentiment = content.get('sentiment_label', 'neutral')
            
            if content.get('has_atomberg', False):
                if sentiment == 'positive':
                    atomberg_positive += 1
                elif sentiment == 'negative':
                    atomberg_negative += 1
                else:
                    atomberg_neutral += 1
            
            if content.get('has_competitors', False):
                if sentiment == 'positive':
                    competitor_positive += 1
                elif sentiment == 'negative':
                    competitor_negative += 1
                else:
                    competitor_neutral += 1
        
        total_positive = atomberg_positive + competitor_positive
        total_negative = atomberg_negative + competitor_negative
        total_neutral = atomberg_neutral + competitor_neutral
        
        positive_sov = 0.0
        negative_sov = 0.0
        
        if total_positive > 0:
            positive_sov = (atomberg_positive / total_positive) * 100
        
        if total_negative > 0:
            negative_sov = (atomberg_negative / total_negative) * 100
        
        return {
            'positive_sov_percentage': positive_sov,
            'negative_sov_percentage': negative_sov,
            'atomberg_positive': atomberg_positive,
            'atomberg_negative': atomberg_negative,
            'atomberg_neutral': atomberg_neutral,
            'competitor_positive': competitor_positive,
            'competitor_negative': competitor_negative,
            'competitor_neutral': competitor_neutral,
            'total_positive': total_positive,
            'total_negative': total_negative,
            'total_neutral': total_neutral
        }
    
    def calculate_comprehensive_sov(self, analyzed_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate comprehensive Share of Voice combining all metrics
        
        Args:
            analyzed_data: List of analyzed content
            
        Returns:
            Dictionary with all SoV metrics combined
        """
        mention_sov = self.calculate_mention_sov(analyzed_data)
        engagement_sov = self.calculate_engagement_sov(analyzed_data)
        sentiment_sov = self.calculate_sentiment_sov(analyzed_data)
        
        # Calculate weighted composite SoV
        # Weights: Mentions (40%), Engagement (40%), Positive Sentiment (20%)
        mention_weight = 0.4
        engagement_weight = 0.4
        sentiment_weight = 0.2
        
        composite_sov = (
            mention_sov['mention_sov_percentage'] * mention_weight +
            engagement_sov['engagement_sov_percentage'] * engagement_weight +
            sentiment_sov['positive_sov_percentage'] * sentiment_weight
        )
        
        return {
            'composite_sov_percentage': composite_sov,
            'mention_metrics': mention_sov,
            'engagement_metrics': engagement_sov,
            'sentiment_metrics': sentiment_sov,
            'total_content_analyzed': len(analyzed_data)
        }
    
    def analyze_by_keyword(self, all_data: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Dict[str, Any]]:
        """
        Analyze SoV for each keyword separately
        
        Args:
            all_data: Dictionary with keyword as key and analyzed content list as value
            
        Returns:
            Dictionary with keyword-wise SoV analysis
        """
        keyword_analysis = {}
        
        for keyword, content_list in all_data.items():
            if not content_list:
                keyword_analysis[keyword] = {
                    'composite_sov_percentage': 0.0,
                    'mention_metrics': {},
                    'engagement_metrics': {},
                    'sentiment_metrics': {},
                    'total_content_analyzed': 0
                }
                continue
            
            analysis = self.calculate_comprehensive_sov(content_list)
            keyword_analysis[keyword] = analysis
        
        return keyword_analysis
    
    def generate_insights(self, keyword_analysis: Dict[str, Dict[str, Any]]) -> List[str]:
        """
        Generate actionable insights from SoV analysis
        
        Args:
            keyword_analysis: Keyword-wise SoV analysis results
            
        Returns:
            List of insight strings
        """
        insights = []
        
        # Overall performance insights
        avg_sov = sum(analysis['composite_sov_percentage'] for analysis in keyword_analysis.values()) / len(keyword_analysis)
        insights.append(f"Atomberg's average Share of Voice across all keywords: {avg_sov:.1f}%")
        
        # Best and worst performing keywords
        best_keyword = max(keyword_analysis.items(), key=lambda x: x[1]['composite_sov_percentage'])
        worst_keyword = min(keyword_analysis.items(), key=lambda x: x[1]['composite_sov_percentage'])
        
        insights.append(f"Best performing keyword: '{best_keyword[0]}' with {best_keyword[1]['composite_sov_percentage']:.1f}% SoV")
        insights.append(f"Opportunity keyword: '{worst_keyword[0]}' with {worst_keyword[1]['composite_sov_percentage']:.1f}% SoV")
        
        # Sentiment insights
        positive_keywords = []
        negative_keywords = []
        
        for keyword, analysis in keyword_analysis.items():
            sentiment_metrics = analysis.get('sentiment_metrics', {})
            if sentiment_metrics.get('positive_sov_percentage', 0) > 60:
                positive_keywords.append(keyword)
            elif sentiment_metrics.get('negative_sov_percentage', 0) > 40:
                negative_keywords.append(keyword)
        
        if positive_keywords:
            insights.append(f"Strong positive sentiment for: {', '.join(positive_keywords)}")
        
        if negative_keywords:
            insights.append(f"Areas needing sentiment improvement: {', '.join(negative_keywords)}")
        
        # Engagement insights
        low_engagement_keywords = []
        for keyword, analysis in keyword_analysis.items():
            engagement_metrics = analysis.get('engagement_metrics', {})
            if engagement_metrics.get('engagement_sov_percentage', 0) < 20:
                low_engagement_keywords.append(keyword)
        
        if low_engagement_keywords:
            insights.append(f"Low engagement SoV for: {', '.join(low_engagement_keywords)} - Consider creating more engaging content")
        
        return insights
