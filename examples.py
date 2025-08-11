"""
Example usage of the Atomberg SoV Agent with different configurations
"""
from atomberg_sov_agent import AtombergSoVAgent

def example_basic_analysis():
    """Run basic analysis with default settings"""
    print("🔧 Example 1: Basic Analysis")
    print("=" * 40)
    
    agent = AtombergSoVAgent()
    results = agent.run_analysis()
    
    if results:
        print("\n✅ Analysis completed successfully!")
        return results
    else:
        print("\n❌ Analysis failed - check API configuration")
        return None

def example_custom_keywords():
    """Run analysis with custom keywords"""
    print("\n🔧 Example 2: Custom Keywords Analysis")
    print("=" * 45)
    
    custom_keywords = [
        'smart fan',
        'BLDC fan',
        'energy efficient fan'
    ]
    
    agent = AtombergSoVAgent()
    results = agent.run_analysis(keywords=custom_keywords)
    
    if results:
        print(f"\n✅ Custom analysis completed for {len(custom_keywords)} keywords!")
        return results
    else:
        print("\n❌ Custom analysis failed")
        return None

def example_analysis_with_visualizations():
    """Run complete analysis with visualizations"""
    print("\n🔧 Example 3: Analysis with Visualizations")
    print("=" * 47)
    
    agent = AtombergSoVAgent()
    results = agent.run_analysis()
    
    if results:
        print("\n📊 Generating visualizations...")
        agent.generate_visualizations(results)
        
        print("\n☁️ Creating word cloud...")
        agent.create_word_cloud(results)
        
        print("\n✅ Complete analysis with visualizations done!")
        return results
    else:
        print("\n❌ Analysis failed")
        return None

def example_insights_only():
    """Extract and display only the insights from analysis"""
    print("\n🔧 Example 4: Insights Extraction")
    print("=" * 38)
    
    agent = AtombergSoVAgent()
    results = agent.run_analysis(save_results=False)  # Don't save files
    
    if results and 'insights' in results:
        print("\n💡 Key Insights:")
        for i, insight in enumerate(results['insights'], 1):
            print(f"  {i}. {insight}")
        
        # Show specific metrics
        sov_analysis = results.get('sov_analysis', {})
        if sov_analysis:
            print("\n📊 SoV Summary:")
            for keyword, metrics in sov_analysis.items():
                composite_sov = metrics.get('composite_sov_percentage', 0)
                print(f"  • {keyword}: {composite_sov:.1f}% SoV")
        
        return results
    else:
        print("\n❌ Could not extract insights")
        return None

def main():
    """Run all examples"""
    print("🏭 Atomberg SoV Agent - Usage Examples")
    print("======================================")
    
    # Example 1: Basic analysis
    try:
        example_basic_analysis()
    except Exception as e:
        print(f"Example 1 failed: {str(e)}")
    
    # Example 2: Custom keywords
    try:
        example_custom_keywords()
    except Exception as e:
        print(f"Example 2 failed: {str(e)}")
    
    # Example 3: With visualizations (commented out to avoid plot windows in automation)
    # try:
    #     example_analysis_with_visualizations()
    # except Exception as e:
    #     print(f"Example 3 failed: {str(e)}")
    
    # Example 4: Insights only
    try:
        example_insights_only()
    except Exception as e:
        print(f"Example 4 failed: {str(e)}")
    
    print("\n🎯 All examples completed!")
    print("\n📖 Tips:")
    print("  • Configure API keys in .env file for real data")
    print("  • Run demo.py to test with sample data")
    print("  • Check generated files for detailed results")
    print("  • Use VS Code tasks for easy execution")

if __name__ == "__main__":
    main()
