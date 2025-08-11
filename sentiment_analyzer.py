"""
Sentiment analysis module for analyzing text sentiment using TextBlob and NLTK
"""
import re
from typing import Dict, List, Tuple, Union, Any
from textblob import TextBlob
import nltk
from config import Config

class SentimentAnalyzer:
    """Handles sentiment analysis of text content"""
    
    def __init__(self):
        self.config = Config()
        self._download_nltk_data()
        
    def _download_nltk_data(self):
        """Download required NLTK data"""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
            
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
    
    def clean_text(self, text: str) -> str:
        """
        Clean and preprocess text for analysis
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
            
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def analyze_sentiment(self, text: str) -> Dict[str, Union[float, str]]:
        """
        Analyze sentiment of given text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with polarity and subjectivity scores
        """
        if not text:
            return {'polarity': 0.0, 'subjectivity': 0.0, 'sentiment': 'neutral'}
        
        cleaned_text = self.clean_text(text)
        blob = TextBlob(cleaned_text)
        
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        
        # Classify sentiment based on polarity
        if polarity > self.config.POSITIVE_THRESHOLD:
            sentiment = 'positive'
        elif polarity < self.config.NEGATIVE_THRESHOLD:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        return {
            'polarity': polarity,
            'subjectivity': subjectivity,
            'sentiment': sentiment
        }
    
    def find_brand_mentions(self, text: str) -> Dict[str, List[str]]:
        """
        Find mentions of Atomberg and competitor brands in text
        
        Args:
            text: Text to search for brand mentions
            
        Returns:
            Dictionary with 'atomberg' and 'competitors' keys containing found mentions
        """
        if not text:
            return {'atomberg': [], 'competitors': []}
        
        text_lower = text.lower()
        
        # Find Atomberg mentions
        atomberg_mentions = []
        for variation in self.config.ATOMBERG_VARIATIONS:
            if variation.lower() in text_lower:
                atomberg_mentions.append(variation)
        
        # Find competitor mentions
        competitor_mentions = []
        for brand in self.config.COMPETITOR_BRANDS:
            if brand.lower() in text_lower:
                competitor_mentions.append(brand)
        
        return {
            'atomberg': list(set(atomberg_mentions)),
            'competitors': list(set(competitor_mentions))
        }
    
    def analyze_content_sentiment(self, content: Dict) -> Dict:
        """
        Analyze sentiment and brand mentions for a piece of content
        
        Args:
            content: Content dictionary from data collector
            
        Returns:
            Content dictionary enriched with sentiment and brand mention data
        """
        # Combine title and description/snippet for analysis
        text_to_analyze = ""
        
        if content.get('title'):
            text_to_analyze += content['title'] + " "
        
        if content.get('snippet'):
            text_to_analyze += content['snippet']
        elif content.get('description'):
            text_to_analyze += content['description']
        
        # Analyze sentiment
        sentiment_result = self.analyze_sentiment(text_to_analyze)
        
        # Find brand mentions
        brand_mentions = self.find_brand_mentions(text_to_analyze)
        
        # Enrich content with analysis results
        enriched_content = content.copy()
        enriched_content.update({
            'sentiment_polarity': sentiment_result['polarity'],
            'sentiment_subjectivity': sentiment_result['subjectivity'],
            'sentiment_label': sentiment_result['sentiment'],
            'atomberg_mentions': brand_mentions['atomberg'],
            'competitor_mentions': brand_mentions['competitors'],
            'has_atomberg': len(brand_mentions['atomberg']) > 0,
            'has_competitors': len(brand_mentions['competitors']) > 0
        })
        
        return enriched_content
    
    def batch_analyze(self, content_list: List[Dict]) -> List[Dict]:
        """
        Analyze sentiment and brand mentions for multiple pieces of content
        
        Args:
            content_list: List of content dictionaries
            
        Returns:
            List of enriched content dictionaries
        """
        analyzed_content = []
        
        for content in content_list:
            analyzed = self.analyze_content_sentiment(content)
            analyzed_content.append(analyzed)
        
        return analyzed_content
