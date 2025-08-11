"""
Demo using completely FREE APIs - no API keys required!
"""
import json
from datetime import datetime
from completely_free_collector import CompleteFreeDataCollector
from sentiment_analyzer import SentimentAnalyzer
from sov_analyzer import ShareOfVoiceAnalyzer
from config import Config

def demo_completely_free():
    """
    Run analysis using completely free data sources (no API keys needed!)
    """
    print("🆓 Atomberg SoV Agent - COMPLETELY FREE VERSION")
    print("=" * 55)
    print("📢 This demo uses NO API keys - completely free!")
    print("🔍 Data sources: DuckDuckGo, Reddit, Tech News RSS")
    print("=" * 55)
    
    # Initialize components
    free_collector = CompleteFreeDataCollector()
    sentiment_analyzer = SentimentAnalyzer()
    sov_analyzer = ShareOfVoiceAnalyzer()
    
    # Use a subset of keywords for faster free demo
    free_keywords = ['smart fan', 'BLDC fan', 'energy efficient fan']
    
    print(f"\n📊 Step 1: Collecting FREE data for {len(free_keywords)} keywords...")
    raw_data = free_collector.collect_all_data_completely_free(free_keywords)
    
    total_results = sum(len(results) for results in raw_data.values())
    print(f"✅ Collected {total_results} total results using FREE sources!")
    
    print(f"\n🧠 Step 2: Analyzing sentiment and brand mentions...")
    analyzed_data = {}
    
    for keyword, content_list in raw_data.items():
        if content_list:
            analyzed_content = sentiment_analyzer.batch_analyze(content_list)
            analyzed_data[keyword] = analyzed_content
            print(f"  ✅ Analyzed {len(analyzed_content)} items for '{keyword}'")
        else:
            analyzed_data[keyword] = []
    
    print(f"\n📈 Step 3: Calculating Share of Voice metrics...")
    sov_results = sov_analyzer.analyze_by_keyword(analyzed_data)
    
    print(f"\n💡 Step 4: Generating insights...")
    insights = sov_analyzer.generate_insights(sov_results)
    
    # Compile results
    free_results = {
        'timestamp': datetime.now().isoformat(),
        'data_source': 'COMPLETELY FREE (DuckDuckGo + Reddit + News RSS)',
        'keywords_analyzed': list(raw_data.keys()),
        'total_content_pieces': total_results,
        'sov_analysis': sov_results,
        'insights': insights
    }
    
    # Display results
    print("\n" + "=" * 60)
    print("📋 FREE ATOMBERG SHARE OF VOICE ANALYSIS")
    print("=" * 60)
    
    print(f"\n🔍 Analysis Overview:")
    print(f"  • Data source: FREE APIs only (no cost)")
    print(f"  • Keywords analyzed: {len(free_results['keywords_analyzed'])}")
    print(f"  • Total content pieces: {total_results}")
    
    if sov_results:
        avg_sov = sum(analysis['composite_sov_percentage'] for analysis in sov_results.values()) / len(sov_results)
        print(f"  • Average composite SoV: {avg_sov:.1f}%")
        
        print(f"\n📊 Keyword Performance:")
        for keyword, analysis in sov_results.items():
            print(f"  • {keyword:<22}: {analysis['composite_sov_percentage']:>6.1f}% SoV")
        
        print(f"\n💡 Key Insights:")
        for i, insight in enumerate(insights[:5], 1):
            print(f"  {i}. {insight}")
        
        # Show best performing keyword details
        best_keyword = max(sov_results.items(), key=lambda x: x[1]['composite_sov_percentage'])
        keyword, metrics = best_keyword
        
        print(f"\n🏆 Best Performing Keyword: '{keyword}'")
        print(f"  • Composite SoV: {metrics['composite_sov_percentage']:.1f}%")
        print(f"  • Mention SoV: {metrics['mention_metrics']['mention_sov_percentage']:.1f}%")
        print(f"  • Atomberg mentions: {metrics['mention_metrics']['atomberg_mentions']}")
        print(f"  • Competitor mentions: {metrics['mention_metrics']['competitor_mentions']}")
    
    # Save results
    with open('free_analysis_results.json', 'w', encoding='utf-8') as f:
        clean_results = free_results.copy()
        json.dump(clean_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n📁 FREE analysis results saved to: free_analysis_results.json")
    
    print(f"\n✨ FREE Analysis Complete!")
    print(f"\n🎯 This analysis cost you: $0.00")
    print(f"💡 For better data quality, consider:")
    print(f"  • YouTube API (10,000 free quota/day)")
    print(f"  • SerpAPI (100 free searches/month)")
    print(f"  • Bing Search API (1000 free searches/month)")
    
    return free_results

def main():
    """Run the completely free demo"""
    try:
        results = demo_completely_free()
        return results
    except Exception as e:
        print(f"❌ Error in free demo: {str(e)}")
        return None

if __name__ == "__main__":
    main()
