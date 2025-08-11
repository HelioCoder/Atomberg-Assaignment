"""
Configuration module for the Atomberg Share of Voice AI Agent
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for API keys and settings"""
    
    # API Keys
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    GOOGLE_CSE_ID = os.getenv('GOOGLE_CSE_ID')
    YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
    
    # Free API Keys (optional)
    SERPAPI_KEY = os.getenv('SERPAPI_KEY')
    BING_API_KEY = os.getenv('BING_API_KEY')
    
    # Free mode setting
    USE_FREE_MODE = os.getenv('USE_FREE_MODE', 'false').lower() == 'true'
    
    # Analysis Settings
    TOP_N_RESULTS = int(os.getenv('TOP_N_RESULTS', 20))
    
    # Brand Configuration
    ATOMBERG_VARIATIONS = os.getenv('ATOMBERG_VARIATIONS', 'Atomberg,atomberg,ATOMBERG').split(',')
    COMPETITOR_BRANDS = os.getenv('COMPETITOR_BRANDS', 'Havells,Orient,Bajaj,Crompton,Usha,Luminous').split(',')
    
    # Keywords to analyze
    KEYWORDS = [
        'smart fan',
        'energy efficient fan',
        'BLDC fan', 
        'smart ceiling fan',
        'IoT fan',
        'wifi enabled fan',
        'app controlled fan'
    ]
    
    # Sentiment thresholds
    POSITIVE_THRESHOLD = 0.1
    NEGATIVE_THRESHOLD = -0.1
