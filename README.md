# Atomberg Share of Voice AI Agent

An intelligent AI agent that analyzes Atomberg's Share of Voice (SoV) across Google and YouTube search results for smart fan related keywords.

## 🎯 Features

- **Multi-Platform Analysis**: Collects data from Google Search and YouTube
- **Brand Tracking**: Monitors Atomberg mentions vs. competitors (Havells, Orient, Bajaj, Crompton, Usha, Luminous)
- **Sentiment Analysis**: Analyzes positive, negative, and neutral sentiment using NLP
- **Comprehensive SoV Metrics**:
  - Mention-based Share of Voice
  - Engagement-based Share of Voice (YouTube)
  - Sentiment-based Share of Voice
  - Composite weighted SoV score
- **Automated Insights**: Generates actionable recommendations for marketing teams
- **Visualizations**: Creates charts, graphs, and word clouds
- **Multiple Keywords**: Analyzes various smart fan related terms

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** installed
2. **API Keys** (see Setup section)
3. **Dependencies** (install via requirements.txt)

### Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API Keys**:
   Edit the `.env` file with your API credentials:
   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   GOOGLE_CSE_ID=your_custom_search_engine_id_here
   YOUTUBE_API_KEY=your_youtube_api_key_here
   ```

3. **Run the Analysis**:
   ```bash
   python atomberg_sov_agent.py
   ```

## 🔧 API Setup Guide

### Google Custom Search API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the "Custom Search API"
4. Create credentials (API Key)
5. Set up a Custom Search Engine at [Google CSE](https://cse.google.com/)
6. Get your Search Engine ID

### YouTube Data API

1. In Google Cloud Console, enable "YouTube Data API v3"
2. Use the same API key or create a new one
3. Ensure quota limits are sufficient for your analysis needs

## 📊 Analysis Metrics

### Share of Voice Calculation

The agent calculates SoV using multiple dimensions:

1. **Mention SoV**: `(Atomberg mentions / Total brand mentions) × 100`
2. **Engagement SoV**: `(Atomberg engagement / Total brand engagement) × 100`
3. **Sentiment SoV**: `(Positive Atomberg mentions / Total positive mentions) × 100`
4. **Composite SoV**: Weighted average (40% mentions, 40% engagement, 20% sentiment)

### Keywords Analyzed

- smart fan
- energy efficient fan
- BLDC fan
- smart ceiling fan
- IoT fan
- wifi enabled fan
- app controlled fan

## 📈 Output Files

The analysis generates several output files:

- `atomberg_sov_analysis_[timestamp].json`: Complete analysis results
- `atomberg_sov_summary_[timestamp].csv`: SoV metrics summary
- `atomberg_sov_analysis_[timestamp].png`: Visualization charts
- `atomberg_wordcloud_[timestamp].png`: Word cloud from content

## 🏗️ Project Structure

```
atomberg-sov-agent/
├── atomberg_sov_agent.py      # Main orchestrator
├── data_collector.py          # API data collection
├── sentiment_analyzer.py      # NLP and sentiment analysis
├── sov_analyzer.py           # Share of Voice calculations
├── config.py                 # Configuration management
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (API keys)
└── README.md                 # This file
```

## 🔍 Usage Examples

### Basic Analysis
```python
from atomberg_sov_agent import AtombergSoVAgent

agent = AtombergSoVAgent()
results = agent.run_analysis()
```

### Custom Keywords
```python
custom_keywords = ['smart fan', 'energy efficient fan']
results = agent.run_analysis(keywords=custom_keywords)
```

### Generate Only Visualizations
```python
agent.generate_visualizations(results)
agent.create_word_cloud(results)
```

## 📋 Sample Output

```
🚀 Starting Atomberg Share of Voice Analysis...
============================================================

📊 Step 1: Collecting search results...
  Found 20 Google results for 'smart fan'
  Found 20 YouTube results for 'smart fan'
✅ Collected 280 total results across 7 keywords

🧠 Step 2: Analyzing sentiment and brand mentions...
  ✅ Analyzed 40 items for 'smart fan'
  ✅ Analyzed 40 items for 'energy efficient fan'
  ...

📈 Step 3: Calculating Share of Voice metrics...

💡 Step 4: Generating insights and recommendations...

============================================================
📋 ATOMBERG SHARE OF VOICE ANALYSIS SUMMARY
============================================================

🔍 Analysis Overview:
  • Keywords analyzed: 7
  • Total content pieces: 280
  • Average composite SoV: 23.4%

📊 Keyword Performance:
  • smart fan           :   28.5% SoV
  • BLDC fan            :   31.2% SoV
  • energy efficient fan:   18.7% SoV
  ...

💡 Key Insights:
  1. Atomberg's average Share of Voice across all keywords: 23.4%
  2. Best performing keyword: 'BLDC fan' with 31.2% SoV
  3. Opportunity keyword: 'energy efficient fan' with 18.7% SoV
  4. Strong positive sentiment for: smart fan, BLDC fan
  5. Low engagement SoV for: app controlled fan - Consider creating more engaging content
```

## 🎨 Customization

### Adding New Competitors
Edit `config.py`:
```python
COMPETITOR_BRANDS = ['Havells', 'Orient', 'Bajaj', 'Crompton', 'Usha', 'Luminous', 'NewBrand']
```

### Adjusting SoV Weights
Modify weights in `sov_analyzer.py`:
```python
mention_weight = 0.5      # Increase mention importance
engagement_weight = 0.3   # Decrease engagement importance
sentiment_weight = 0.2    # Keep sentiment weight same
```

### Adding Keywords
Update `config.py`:
```python
KEYWORDS = [
    'smart fan',
    'your_new_keyword',
    # ... existing keywords
]
```

## 🚨 Limitations & Considerations

- **API Quotas**: Google/YouTube APIs have daily limits
- **Rate Limiting**: Built-in delays to respect API limits
- **Data Privacy**: Ensure compliance with platform terms of service
- **Sample Size**: Results quality depends on search result volume
- **Temporal Variations**: SoV can vary by time, seasonality, and trending topics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for educational and analytical purposes. Ensure compliance with all API terms of service and data usage policies.

## 🆘 Troubleshooting

### Common Issues

1. **"No data collected"**: Check API keys in `.env` file
2. **Import errors**: Run `pip install -r requirements.txt`
3. **Quota exceeded**: Wait for quota reset or upgrade API plan
4. **Empty results**: Try different keywords or check search engine configuration

### API Debugging

Enable debug logging by adding to your script:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation
3. Check quota usage in Google Cloud Console
4. Verify API key permissions and restrictions
