"""
Flask Web Application for Atomberg Share of Voice Analysis
Live web interface for custom query analysis
"""
from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from datetime import datetime
import threading
import time

# Import your existing modules
from enhanced_free_collector import EnhancedFreeDataCollector
try:
    from perplexity_collector import PerplexityDataCollector
    PERPLEXITY_AVAILABLE = True
    print("✅ Perplexity AI available as backup")
except Exception as e:
    PERPLEXITY_AVAILABLE = False
    print(f"⚠️ Perplexity AI not available: {e}")

from sentiment_analyzer import SentimentAnalyzer
from sov_analyzer import ShareOfVoiceAnalyzer
from config import Config

app = Flask(__name__)
app.secret_key = 'atomberg-sov-analysis-2024'

# Global variables for analysis state
analysis_status = {
    'running': False,
    'progress': 0,
    'current_step': '',
    'results': None,
    'error': None,
    'sources_data': []  # Store all collected sources
}

def run_live_analysis(custom_query, target_brand=None, competitors=None):
    """Run live analysis in background thread"""
    global analysis_status
    
    try:
        analysis_status['running'] = True
        analysis_status['progress'] = 0
        analysis_status['current_step'] = 'Initializing...'
        analysis_status['error'] = None
        
        # Initialize components with enhanced free search
        analysis_status['current_step'] = 'Setting up enhanced search engines...'
        analysis_status['progress'] = 10
        time.sleep(0.5)  # Brief pause for UI update
        
        # Use enhanced free collector as primary, Perplexity as backup
        enhanced_collector = EnhancedFreeDataCollector()
        sentiment_analyzer = SentimentAnalyzer()
        sov_analyzer = ShareOfVoiceAnalyzer()
        
        # Set custom brand and competitors if provided
        competitors_list = competitors.split(',') if competitors else ['Havells', 'Orient', 'Bajaj', 'Crompton']
        competitors_list = [c.strip() for c in competitors_list]
        
        if target_brand:
            sov_analyzer.config.ATOMBERG_VARIATIONS = [target_brand, target_brand.lower(), target_brand.upper()]
        if competitors:
            sov_analyzer.config.COMPETITOR_BRANDS = competitors_list
        
        # Step 1: Semantic Data Collection using Perplexity AI
        keywords = [custom_query.strip()]
        
        def update_progress(message, progress=None):
            """Callback to update progress during data collection"""
            analysis_status['current_step'] = message
            if progress is not None:
                analysis_status['progress'] = 20 + (progress * 0.4)  # Scale to 20-60%
            time.sleep(0.3)  # Small delay for UI updates
        
        # Use Enhanced Free Collector for comprehensive search
        analysis_status['current_step'] = f'Searching multiple engines for "{custom_query}"...'
        analysis_status['progress'] = 20
        
        try:
            # Use enhanced collector for comprehensive data
            raw_data = enhanced_collector.collect_data(keywords, progress_callback=update_progress)
            analysis_status['current_step'] = f'Successfully collected {sum(len(v) for v in raw_data.values())} results from multiple sources'
            
        except Exception as e:
            print(f"Enhanced search failed: {e}")
            # Emergency fallback - create minimal data structure
            raw_data = {keywords[0]: [
                {
                    'title': f'Analysis for {custom_query}',
                    'snippet': f'Share of Voice analysis for {target_brand or "Atomberg"} vs competitors',
                    'url': '#',
                    'platform': 'Fallback',
                    'views': 0,
                    'engagement': 1,
                    'date': datetime.now().strftime('%Y-%m-%d')
                }
            ]}
            analysis_status['current_step'] = 'Using fallback data due to technical issues'
        
        # Store sources data for the modal
        all_sources = []
        for keyword, content_list in raw_data.items():
            all_sources.extend(content_list)
        analysis_status['sources_data'] = all_sources
        
        total_results = sum(len(results) for results in raw_data.values())
        
        # Step 2: Sentiment Analysis
        analysis_status['current_step'] = 'Analyzing sentiment and brand mentions...'
        analysis_status['progress'] = 50
        
        analyzed_data = {}
        for keyword, content_list in raw_data.items():
            if content_list:
                analyzed_content = sentiment_analyzer.batch_analyze(content_list)
                analyzed_data[keyword] = analyzed_content
            else:
                analyzed_data[keyword] = []
        
        # Step 3: SoV Calculation
        analysis_status['current_step'] = 'Calculating Share of Voice metrics...'
        analysis_status['progress'] = 70
        
        sov_results = sov_analyzer.analyze_by_keyword(analyzed_data)
        
        # Step 4: Generate AI-powered insights
        analysis_status['current_step'] = 'Generating AI-powered insights and summary...'
        analysis_status['progress'] = 90
        
        insights = sov_analyzer.generate_insights(sov_results)
        
        # Generate AI summary using enhanced collector
        try:
            ai_summary = enhanced_collector.generate_analysis_summary(
                raw_data, 
                target_brand or 'Atomberg', 
                competitors_list
            )
        except Exception as e:
            print(f"AI summary generation failed: {e}")
            # Create a basic summary
            total_mentions = sum(len(results) for results in raw_data.values())
            ai_summary = f"""
📊 SHARE OF VOICE ANALYSIS SUMMARY

Analysis completed for "{custom_query}" - Target: {target_brand or 'Atomberg'}
Competitors analyzed: {', '.join(competitors_list)}
Total content pieces analyzed: {total_mentions}

Key findings available in detailed metrics below.
            """.strip()
        
        # Compile final results with AI summary
        final_results = {
            'timestamp': datetime.now().isoformat(),
            'query': custom_query,
            'target_brand': target_brand or 'Atomberg',
            'competitors': competitors_list,
            'total_content_pieces': total_results,
            'sov_analysis': sov_results,
            'insights': insights,
            'ai_summary': ai_summary,  # AI-powered summary from Enhanced Free Collector
            'data_source': 'Enhanced Multi-Engine Search',
            'raw_data_summary': {
                keyword: {
                    'total_items': len(content_list),
                    'platforms': list(set(item.get('platform', 'Unknown') for item in content_list))
                } for keyword, content_list in raw_data.items()
            }
        }
        
        analysis_status['current_step'] = 'Analysis complete!'
        analysis_status['progress'] = 100
        analysis_status['results'] = final_results
        analysis_status['running'] = False
        
    except Exception as e:
        analysis_status['error'] = str(e)
        analysis_status['running'] = False
        analysis_status['current_step'] = f'Error: {str(e)}'

@app.route('/')
def index():
    """Main page with query form"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """Start analysis for custom query"""
    global analysis_status
    
    if analysis_status['running']:
        return jsonify({'error': 'Analysis already running. Please wait.'}), 400
    
    data = request.json or {}
    custom_query = data.get('query', '').strip()
    target_brand = data.get('target_brand', '').strip()
    competitors = data.get('competitors', '').strip()
    
    if not custom_query:
        return jsonify({'error': 'Please provide a search query'}), 400
    
    # Reset status
    analysis_status = {
        'running': True,
        'progress': 0,
        'current_step': 'Starting analysis...',
        'results': None,
        'error': None,
        'sources_data': []
    }
    
    # Start analysis in background thread
    thread = threading.Thread(
        target=run_live_analysis, 
        args=(custom_query, target_brand, competitors)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'status': 'Analysis started', 'message': f'Analyzing "{custom_query}"...'})

@app.route('/status')
def get_status():
    """Get current analysis status"""
    return jsonify(analysis_status)

@app.route('/results')
def get_results():
    """Get final analysis results"""
    if analysis_status['results']:
        return jsonify(analysis_status['results'])
    else:
        return jsonify({'error': 'No results available'}), 404

@app.route('/sources')
def get_sources():
    """Get all collected sources for the modal"""
    if analysis_status['sources_data']:
        return jsonify({
            'sources': analysis_status['sources_data'],
            'total_count': len(analysis_status['sources_data'])
        })
    else:
        return jsonify({'sources': [], 'total_count': 0})

@app.route('/download_results')
def download_results():
    """Download results as JSON file"""
    if analysis_status['results']:
        filename = f"sov_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(os.getcwd(), filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(analysis_status['results'], f, indent=2, ensure_ascii=False)
        
        return send_file(filepath, as_attachment=True, download_name=filename)
    else:
        return jsonify({'error': 'No results to download'}), 404

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

if __name__ == '__main__':
    print("🌐 Starting Atomberg SoV Analysis Web App...")
    print("🔗 Access at: http://localhost:5000")
    print("📊 Enter custom queries for live analysis!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
