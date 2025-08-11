"""
Main AI Agent for Atomberg Share of Voice Analysis
"""
import json
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any, Optional
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

from config import Config
from data_collector import DataCollector
from sentiment_analyzer import SentimentAnalyzer
from sov_analyzer import ShareOfVoiceAnalyzer

class AtombergSoVAgent:
    """
    Main AI Agent that orchestrates the entire Share of Voice analysis process
    """
    
    def __init__(self):
        self.config = Config()
        self.data_collector = DataCollector()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.sov_analyzer = ShareOfVoiceAnalyzer()
        
    def run_analysis(self, keywords: Optional[List[str]] = None, save_results: bool = True) -> Dict[str, Any]:
        """
        Run the complete Share of Voice analysis
        
        Args:
            keywords: List of keywords to analyze (default from config)
            save_results: Whether to save results to files
            
        Returns:
            Complete analysis results
        """
        print("🚀 Starting Atomberg Share of Voice Analysis...")
        print("=" * 60)
        
        # Step 1: Data Collection
        print("\n📊 Step 1: Collecting search results...")
        raw_data = self.data_collector.collect_all_data(keywords)
        
        if not any(raw_data.values()):
            print("❌ No data collected. Please check API credentials.")
            return {}
        
        total_results = sum(len(results) for results in raw_data.values())
        print(f"✅ Collected {total_results} total results across {len(raw_data)} keywords")
        
        # Step 2: Sentiment Analysis
        print("\n🧠 Step 2: Analyzing sentiment and brand mentions...")
        analyzed_data = {}
        
        for keyword, content_list in raw_data.items():
            if content_list:
                analyzed_content = self.sentiment_analyzer.batch_analyze(content_list)
                analyzed_data[keyword] = analyzed_content
                print(f"  ✅ Analyzed {len(analyzed_content)} items for '{keyword}'")
            else:
                analyzed_data[keyword] = []
        
        # Step 3: Share of Voice Calculation
        print("\n📈 Step 3: Calculating Share of Voice metrics...")
        sov_results = self.sov_analyzer.analyze_by_keyword(analyzed_data)
        
        # Step 4: Generate Insights
        print("\n💡 Step 4: Generating insights and recommendations...")
        insights = self.sov_analyzer.generate_insights(sov_results)
        
        # Compile final results
        final_results = {
            'timestamp': datetime.now().isoformat(),
            'keywords_analyzed': list(raw_data.keys()),
            'total_content_pieces': total_results,
            'sov_analysis': sov_results,
            'insights': insights,
            'raw_data': raw_data,
            'analyzed_data': analyzed_data
        }
        
        # Step 5: Save and Display Results
        if save_results:
            self._save_results(final_results)
        
        self._display_summary(final_results)
        
        print("\n🎯 Analysis Complete!")
        return final_results
    
    def _save_results(self, results: Dict[str, Any]) -> None:
        """Save results to JSON and CSV files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save complete results as JSON
        json_filename = f"atomberg_sov_analysis_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            # Remove raw_data and analyzed_data for cleaner JSON (they're too large)
            clean_results = results.copy()
            clean_results.pop('raw_data', None)
            clean_results.pop('analyzed_data', None)
            json.dump(clean_results, f, indent=2, ensure_ascii=False)
        
        # Save SoV summary as CSV
        sov_summary = []
        for keyword, analysis in results['sov_analysis'].items():
            sov_summary.append({
                'keyword': keyword,
                'composite_sov_percentage': analysis['composite_sov_percentage'],
                'mention_sov_percentage': analysis['mention_metrics']['mention_sov_percentage'],
                'engagement_sov_percentage': analysis['engagement_metrics']['engagement_sov_percentage'],
                'positive_sov_percentage': analysis['sentiment_metrics']['positive_sov_percentage'],
                'atomberg_mentions': analysis['mention_metrics']['atomberg_mentions'],
                'competitor_mentions': analysis['mention_metrics']['competitor_mentions'],
                'total_content': analysis['total_content_analyzed']
            })
        
        df = pd.DataFrame(sov_summary)
        csv_filename = f"atomberg_sov_summary_{timestamp}.csv"
        df.to_csv(csv_filename, index=False)
        
        print(f"📁 Results saved:")
        print(f"  - Complete analysis: {json_filename}")
        print(f"  - SoV summary: {csv_filename}")
    
    def _display_summary(self, results: Dict[str, Any]) -> None:
        """Display analysis summary"""
        print("\n" + "=" * 60)
        print("📋 ATOMBERG SHARE OF VOICE ANALYSIS SUMMARY")
        print("=" * 60)
        
        sov_analysis = results['sov_analysis']
        
        # Overall metrics
        total_content = sum(analysis['total_content_analyzed'] for analysis in sov_analysis.values())
        avg_composite_sov = sum(analysis['composite_sov_percentage'] for analysis in sov_analysis.values()) / len(sov_analysis)
        
        print(f"\n🔍 Analysis Overview:")
        print(f"  • Keywords analyzed: {len(results['keywords_analyzed'])}")
        print(f"  • Total content pieces: {total_content}")
        print(f"  • Average composite SoV: {avg_composite_sov:.1f}%")
        
        # Keyword-wise breakdown
        print(f"\n📊 Keyword Performance:")
        for keyword, analysis in sov_analysis.items():
            print(f"  • {keyword:<20}: {analysis['composite_sov_percentage']:>6.1f}% SoV")
        
        # Top insights
        print(f"\n💡 Key Insights:")
        for i, insight in enumerate(results['insights'][:5], 1):
            print(f"  {i}. {insight}")
        
        # Detailed metrics for best performing keyword
        best_keyword = max(sov_analysis.items(), key=lambda x: x[1]['composite_sov_percentage'])
        keyword, metrics = best_keyword
        
        print(f"\n🏆 Best Performing Keyword: '{keyword}'")
        print(f"  • Composite SoV: {metrics['composite_sov_percentage']:.1f}%")
        print(f"  • Mention SoV: {metrics['mention_metrics']['mention_sov_percentage']:.1f}%")
        print(f"  • Engagement SoV: {metrics['engagement_metrics']['engagement_sov_percentage']:.1f}%")
        print(f"  • Positive Sentiment SoV: {metrics['sentiment_metrics']['positive_sov_percentage']:.1f}%")
    
    def generate_visualizations(self, results: Dict[str, Any]) -> None:
        """Generate visualizations of the analysis results"""
        try:
            # Set up the plotting style
            plt.style.use('seaborn-v0_8')
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Atomberg Share of Voice Analysis', fontsize=16, fontweight='bold')
            
            sov_data = results['sov_analysis']
            keywords = list(sov_data.keys())
            composite_sov = [sov_data[kw]['composite_sov_percentage'] for kw in keywords]
            mention_sov = [sov_data[kw]['mention_metrics']['mention_sov_percentage'] for kw in keywords]
            engagement_sov = [sov_data[kw]['engagement_metrics']['engagement_sov_percentage'] for kw in keywords]
            sentiment_sov = [sov_data[kw]['sentiment_metrics']['positive_sov_percentage'] for kw in keywords]
            
            # 1. Composite SoV by Keyword
            axes[0,0].bar(keywords, composite_sov, color='skyblue', alpha=0.8)
            axes[0,0].set_title('Composite Share of Voice by Keyword')
            axes[0,0].set_ylabel('SoV Percentage')
            axes[0,0].tick_params(axis='x', rotation=45)
            
            # 2. SoV Metrics Comparison
            x_pos = range(len(keywords))
            width = 0.25
            axes[0,1].bar([x - width for x in x_pos], mention_sov, width, label='Mention SoV', alpha=0.8)
            axes[0,1].bar(x_pos, engagement_sov, width, label='Engagement SoV', alpha=0.8)
            axes[0,1].bar([x + width for x in x_pos], sentiment_sov, width, label='Sentiment SoV', alpha=0.8)
            axes[0,1].set_title('SoV Metrics Comparison')
            axes[0,1].set_ylabel('SoV Percentage')
            axes[0,1].set_xticks(x_pos)
            axes[0,1].set_xticklabels(keywords, rotation=45)
            axes[0,1].legend()
            
            # 3. Brand Mentions Distribution
            total_atomberg = sum(sov_data[kw]['mention_metrics']['atomberg_mentions'] for kw in keywords)
            total_competitors = sum(sov_data[kw]['mention_metrics']['competitor_mentions'] for kw in keywords)
            
            if total_atomberg + total_competitors > 0:
                axes[1,0].pie([total_atomberg, total_competitors], 
                            labels=['Atomberg', 'Competitors'],
                            autopct='%1.1f%%',
                            colors=['lightgreen', 'lightcoral'])
                axes[1,0].set_title('Overall Brand Mentions Distribution')
            else:
                axes[1,0].text(0.5, 0.5, 'No brand mentions found', 
                              ha='center', va='center', transform=axes[1,0].transAxes)
                axes[1,0].set_title('Overall Brand Mentions Distribution')
            
            # 4. Sentiment Analysis
            sentiment_data = []
            for kw in keywords:
                metrics = sov_data[kw]['sentiment_metrics']
                sentiment_data.append([
                    metrics['atomberg_positive'],
                    metrics['atomberg_negative'], 
                    metrics['atomberg_neutral']
                ])
            
            sentiment_df = pd.DataFrame(sentiment_data, 
                                      index=keywords,
                                      columns=['Positive', 'Negative', 'Neutral'])
            
            sentiment_df.plot(kind='bar', stacked=True, ax=axes[1,1], 
                            color=['lightgreen', 'lightcoral', 'lightgray'])
            axes[1,1].set_title('Atomberg Sentiment Distribution by Keyword')
            axes[1,1].set_ylabel('Number of Mentions')
            axes[1,1].tick_params(axis='x', rotation=45)
            axes[1,1].legend()
            
            plt.tight_layout()
            
            # Save the plot
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            plt.savefig(f'atomberg_sov_analysis_{timestamp}.png', dpi=300, bbox_inches='tight')
            print(f"📊 Visualization saved: atomberg_sov_analysis_{timestamp}.png")
            
            plt.show()
            
        except Exception as e:
            print(f"Error generating visualizations: {str(e)}")
    
    def create_word_cloud(self, results: Dict[str, Any]) -> None:
        """Create word clouds from content analysis"""
        try:
            analyzed_data = results.get('analyzed_data', {})
            
            # Collect text from Atomberg-related content
            atomberg_text = []
            competitor_text = []
            
            for keyword, content_list in analyzed_data.items():
                for content in content_list:
                    text = f"{content.get('title', '')} {content.get('snippet', '')} {content.get('description', '')}"
                    
                    if content.get('has_atomberg', False):
                        atomberg_text.append(text)
                    elif content.get('has_competitors', False):
                        competitor_text.append(text)
            
            if atomberg_text:
                atomberg_combined = ' '.join(atomberg_text)
                wordcloud = WordCloud(width=800, height=400, 
                                    background_color='white',
                                    colormap='Blues').generate(atomberg_combined)
                
                plt.figure(figsize=(10, 5))
                plt.imshow(wordcloud, interpolation='bilinear')
                plt.axis('off')
                plt.title('Atomberg Content Word Cloud', fontsize=16, fontweight='bold')
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                plt.savefig(f'atomberg_wordcloud_{timestamp}.png', dpi=300, bbox_inches='tight')
                plt.show()
                
                print(f"☁️ Word cloud saved: atomberg_wordcloud_{timestamp}.png")
            else:
                print("No Atomberg content found for word cloud generation")
                
        except Exception as e:
            print(f"Error generating word cloud: {str(e)}")

def main():
    """Main function to run the Atomberg SoV analysis"""
    print("🏭 Atomberg Share of Voice AI Agent")
    print("===================================")
    
    # Initialize the agent
    agent = AtombergSoVAgent()
    
    # Run the analysis
    results = agent.run_analysis()
    
    if results:
        # Generate visualizations
        print("\n📊 Generating visualizations...")
        agent.generate_visualizations(results)
        
        # Create word cloud
        print("\n☁️ Creating word cloud...")
        agent.create_word_cloud(results)
        
        print("\n✨ All analysis complete! Check the generated files for detailed results.")
    else:
        print("\n❌ Analysis failed. Please check your API configuration in .env file.")

if __name__ == "__main__":
    main()
