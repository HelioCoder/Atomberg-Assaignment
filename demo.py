"""
Demo script showing how to use the Atomberg SoV Agent with sample data
"""
import json
from datetime import datetime
from atomberg_sov_agent import AtombergSoVAgent
from config import Config

def demo_with_sample_data():
    """
    Demonstrates the agent functionality using sample data
    (useful when API keys are not configured)
    """
    print("🎭 Running Atomberg SoV Agent Demo with Sample Data")
    print("=" * 55)
    
    # Sample data that mimics real API responses
    sample_data = {
        'smart fan': [
            {
                'platform': 'Google',
                'title': 'Best Smart Fans in India 2024 - Atomberg BLDC Review',
                'snippet': 'Atomberg smart fans are energy efficient and app controlled. Compare with Havells and Orient smart ceiling fans.',
                'link': 'https://example.com/atomberg-review',
                'query': 'smart fan'
            },
            {
                'platform': 'YouTube',
                'title': 'Havells vs Atomberg Smart Fan Comparison',
                'description': 'Detailed comparison between Havells and Atomberg smart fans. Which brand offers better value?',
                'channel': 'TechReviews',
                'video_id': 'sample123',
                'view_count': 15000,
                'like_count': 250,
                'comment_count': 45,
                'query': 'smart fan'
            },
            {
                'platform': 'Google',
                'title': 'Orient Electric Smart Fans - Latest Models',
                'snippet': 'Orient Electric launches new smart fan series with IoT features. Price comparison with competitors.',
                'link': 'https://example.com/orient-fans',
                'query': 'smart fan'
            },
            {
                'platform': 'YouTube',
                'title': 'Atomberg Efficio Plus Review - Best Smart Fan?',
                'description': 'Comprehensive review of Atomberg Efficio Plus smart fan. Energy savings, app features, and performance analysis.',
                'channel': 'GadgetGuru',
                'video_id': 'sample456',
                'view_count': 8500,
                'like_count': 180,
                'comment_count': 32,
                'query': 'smart fan'
            }
        ],
        'BLDC fan': [
            {
                'platform': 'Google',
                'title': 'Atomberg BLDC Fans - Energy Efficient Ceiling Fans',
                'snippet': 'Atomberg BLDC fans consume 65% less energy. Compare features with Crompton and Bajaj BLDC fans.',
                'link': 'https://example.com/atomberg-bldc',
                'query': 'BLDC fan'
            },
            {
                'platform': 'YouTube',
                'title': 'Why BLDC Fans are Better - Atomberg vs Others',
                'description': 'Learn about BLDC technology and why Atomberg leads in this segment. Energy savings comparison.',
                'channel': 'EnergyEfficient',
                'video_id': 'sample789',
                'view_count': 12000,
                'like_count': 300,
                'comment_count': 58,
                'query': 'BLDC fan'
            }
        ]
    }
    
    # Initialize the agent
    agent = AtombergSoVAgent()
    
    # Simulate the analysis process
    print("\n📊 Processing sample data...")
    
    # Step 1: Analyze sentiment and brand mentions
    analyzed_data = {}
    total_results = 0
    
    for keyword, content_list in sample_data.items():
        analyzed_content = agent.sentiment_analyzer.batch_analyze(content_list)
        analyzed_data[keyword] = analyzed_content
        total_results += len(analyzed_content)
        print(f"  ✅ Analyzed {len(analyzed_content)} items for '{keyword}'")
    
    # Step 2: Calculate SoV metrics
    print("\n📈 Calculating Share of Voice metrics...")
    sov_results = agent.sov_analyzer.analyze_by_keyword(analyzed_data)
    
    # Step 3: Generate insights
    print("\n💡 Generating insights...")
    insights = agent.sov_analyzer.generate_insights(sov_results)
    
    # Compile results
    demo_results = {
        'timestamp': datetime.now().isoformat(),
        'keywords_analyzed': list(sample_data.keys()),
        'total_content_pieces': total_results,
        'sov_analysis': sov_results,
        'insights': insights,
        'analyzed_data': analyzed_data,
        'note': 'This is demo data for illustration purposes'
    }
    
    # Display results
    agent._display_summary(demo_results)
    
    # Save demo results
    with open('demo_results.json', 'w', encoding='utf-8') as f:
        clean_results = demo_results.copy()
        clean_results.pop('analyzed_data', None)
        json.dump(clean_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n📁 Demo results saved to: demo_results.json")
    
    return demo_results

def demo_api_configuration():
    """Show how to configure API keys"""
    print("\n🔧 API Configuration Guide")
    print("=" * 30)
    
    config = Config()
    
    print("Current API Configuration Status:")
    print(f"  Google API Key: {'✅ Configured' if config.GOOGLE_API_KEY else '❌ Missing'}")
    print(f"  Google CSE ID:  {'✅ Configured' if config.GOOGLE_CSE_ID else '❌ Missing'}")
    print(f"  YouTube API Key: {'✅ Configured' if config.YOUTUBE_API_KEY else '❌ Missing'}")
    
    if not all([config.GOOGLE_API_KEY, config.GOOGLE_CSE_ID, config.YOUTUBE_API_KEY]):
        print("\n📝 To configure APIs:")
        print("1. Edit the .env file in the project directory")
        print("2. Add your API keys:")
        print("   GOOGLE_API_KEY=your_actual_api_key")
        print("   GOOGLE_CSE_ID=your_search_engine_id")
        print("   YOUTUBE_API_KEY=your_youtube_api_key")
        print("3. Save the file and run the analysis again")
        print("\n📖 See README.md for detailed API setup instructions")

def main():
    """Main demo function"""
    print("🏭 Atomberg Share of Voice AI Agent - DEMO")
    print("==========================================")
    
    # Check configuration
    demo_api_configuration()
    
    # Run demo with sample data
    print("\n" + "="*50)
    demo_results = demo_with_sample_data()
    
    print("\n✨ Demo completed successfully!")
    print("\n📋 Next steps:")
    print("  1. Configure real API keys in .env file")
    print("  2. Run: python atomberg_sov_agent.py")
    print("  3. Check generated visualization files")
    
    return demo_results

if __name__ == "__main__":
    main()
