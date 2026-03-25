"""
report_fixed_final.py - Works with your actual log file format
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DrowsinessReport:
    def __init__(self, log_file="drowsiness_log.csv"):
        self.log_file = log_file
        self.report_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Create reports directory
        self.reports_dir = "reports"
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)
    
    def parse_log_file(self, file_path):
        """
        Parse your specific log file format
        Format: timestamp,event_type,details,count
        Example: 2026-03-18 22:52:59,YAWN,MAR: 1.048,2
        """
        data = []
        
        if not os.path.exists(file_path):
            print(f"⚠ File {file_path} not found")
            return self._create_sample_data()
        
        try:
            with open(file_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    parts = line.split(',')
                    if len(parts) >= 3:
                        timestamp = parts[0]
                        event_type = parts[1]
                        details = parts[2]
                        count = parts[3] if len(parts) > 3 else '1'
                        
                        # Extract numerical values from details
                        ear_value = None
                        mar_value = None
                        score_value = None
                        
                        if 'EAR:' in details:
                            try:
                                ear_value = float(details.split('EAR:')[1].strip().split(',')[0])
                            except:
                                pass
                        
                        if 'MAR:' in details:
                            try:
                                mar_value = float(details.split('MAR:')[1].strip().split(',')[0])
                            except:
                                pass
                        
                        if 'Score:' in details:
                            try:
                                score_str = details.split('Score:')[1].strip().split('%')[0]
                                score_value = float(score_str)
                            except:
                                pass
                        
                        data.append({
                            'timestamp': timestamp,
                            'event_type': event_type,
                            'ear': ear_value,
                            'mar': mar_value,
                            'score': score_value,
                            'count': int(count)
                        })
            
            if data:
                df = pd.DataFrame(data)
                print(f"✅ Loaded {len(df)} records from {file_path}")
                return df
            else:
                print("⚠ No data found in file")
                return self._create_sample_data()
                
        except Exception as e:
            print(f"⚠ Error reading file: {e}")
            return self._create_sample_data()
    
    def _create_sample_data(self):
        """Create sample data for demonstration"""
        print("📊 Creating sample data for demo...")
        
        # Generate 100 data points
        timestamps = []
        scores = []
        ears = []
        mars = []
        events = []
        
        base_time = datetime.now()
        
        for i in range(100):
            t = base_time - pd.Timedelta(seconds=100-i)
            timestamps.append(t.strftime("%Y-%m-%d %H:%M:%S"))
            
            # Generate realistic pattern
            if i < 30:
                score = np.random.normal(20, 5)
            elif i < 60:
                score = np.random.normal(45, 10)
            else:
                score = np.random.normal(70, 15)
            
            score = max(0, min(100, score))
            scores.append(score)
            ears.append(max(0.15, min(0.35, 0.28 - (score/500) + np.random.normal(0, 0.02))))
            mars.append(max(0.3, min(1.2, 0.4 + (score/200) + np.random.normal(0, 0.05))))
            events.append('DROWSINESS' if score > 60 else 'NORMAL')
        
        df = pd.DataFrame({
            'timestamp': timestamps,
            'event_type': events,
            'score': scores,
            'ear': ears,
            'mar': mars,
            'count': 1
        })
        
        return df
    
    def calculate_statistics(self, df):
        """Calculate statistics from the data"""
        stats = {}
        
        if df.empty:
            return stats
        
        stats['total_events'] = len(df)
        stats['estimated_minutes'] = len(df) / 30  # Approx 30 events per minute
        
        # Count by event type
        if 'event_type' in df.columns:
            stats['yawn_count'] = len(df[df['event_type'] == 'YAWN'])
            stats['drowsy_count'] = len(df[df['event_type'] == 'DROWSINESS'])
            stats['normal_count'] = len(df[df['event_type'] == 'NORMAL'])
        
        # Score statistics
        if 'score' in df.columns:
            valid_scores = df['score'].dropna()
            if len(valid_scores) > 0:
                stats['avg_score'] = valid_scores.mean()
                stats['max_score'] = valid_scores.max()
                stats['min_score'] = valid_scores.min()
                
                # Risk distribution
                stats['safe_percent'] = (valid_scores < 30).sum() / len(valid_scores) * 100
                stats['warning_percent'] = ((valid_scores >= 30) & (valid_scores < 60)).sum() / len(valid_scores) * 100
                stats['high_risk_percent'] = (valid_scores >= 60).sum() / len(valid_scores) * 100
        
        # EAR statistics
        if 'ear' in df.columns:
            valid_ears = df['ear'].dropna()
            if len(valid_ears) > 0:
                stats['avg_ear'] = valid_ears.mean()
                stats['min_ear'] = valid_ears.min()
        
        # MAR statistics
        if 'mar' in df.columns:
            valid_mars = df['mar'].dropna()
            if len(valid_mars) > 0:
                stats['avg_mar'] = valid_mars.mean()
                stats['max_mar'] = valid_mars.max()
        
        return stats
    
    def generate_recommendations(self, stats):
        """Generate recommendations based on statistics"""
        recommendations = []
        
        if not stats:
            recommendations.append({
                'level': 'INFO',
                'message': 'No data available for analysis',
                'action': 'Run the main program to collect data'
            })
            return recommendations
        
        # Drowsiness based recommendations
        if stats.get('drowsy_count', 0) > 10:
            recommendations.append({
                'level': 'CRITICAL',
                'message': f"⚠ High drowsiness detected! ({stats['drowsy_count']} events)",
                'action': 'Take an immediate 20-minute break'
            })
        elif stats.get('drowsy_count', 0) > 5:
            recommendations.append({
                'level': 'WARNING',
                'message': f"⚠ Multiple drowsiness events ({stats['drowsy_count']})",
                'action': 'Take a 15-minute break and stretch'
            })
        
        # Yawn based recommendations
        if stats.get('yawn_count', 0) > 20:
            recommendations.append({
                'level': 'CAUTION',
                'message': f"😮 Frequent yawning detected ({stats['yawn_count']} times)",
                'action': 'Get fresh air and consider resting'
            })
        
        # Score based recommendations
        if stats.get('avg_score', 0) > 50:
            recommendations.append({
                'level': 'WARNING',
                'message': f"📊 High average drowsiness score ({stats['avg_score']:.1f}%)",
                'action': 'You are at risk - consider switching drivers'
            })
        elif stats.get('avg_score', 0) < 30:
            recommendations.append({
                'level': 'GOOD',
                'message': f"✅ Good alertness level ({stats['avg_score']:.1f}%)",
                'action': 'Continue driving safely'
            })
        
        # EAR based recommendations
        if stats.get('min_ear', 0.3) < 0.2:
            recommendations.append({
                'level': 'INFO',
                'message': f"😴 Eyes closed detected (EAR: {stats['min_ear']:.3f})",
                'action': 'Do eye exercises and stay focused'
            })
        
        return recommendations
    
    def create_dashboard_report(self, df, stats, recommendations, output_file=None):
        """Create a dashboard report"""
        if output_file is None:
            output_file = os.path.join(self.reports_dir, 
                                       f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        # Create figure with 2x2 grid
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'🚗 Driver Drowsiness Detection Report\n{self.report_time}', 
                    fontsize=14, fontweight='bold')
        
        # 1. Events Distribution (Top Left)
        ax1 = axes[0, 0]
        event_counts = [
            stats.get('normal_count', 0),
            stats.get('yawn_count', 0),
            stats.get('drowsy_count', 0)
        ]
        event_labels = ['Normal', 'Yawn', 'Drowsy']
        colors = ['green', 'orange', 'red']
        
        if sum(event_counts) > 0:
            bars = ax1.bar(event_labels, event_counts, color=colors, alpha=0.7)
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}', ha='center', va='bottom')
        ax1.set_title('Event Distribution')
        ax1.set_ylabel('Count')
        ax1.grid(True, alpha=0.3)
        
        # 2. Drowsiness Score Timeline (Top Right)
        ax2 = axes[0, 1]
        if 'score' in df.columns and len(df['score'].dropna()) > 0:
            scores = df['score'].dropna()
            ax2.plot(range(len(scores)), scores, 'b-', linewidth=2, alpha=0.7, label='Score')
            ax2.axhline(y=30, color='g', linestyle='--', alpha=0.5, label='Safe')
            ax2.axhline(y=60, color='r', linestyle='--', alpha=0.5, label='Risk')
            ax2.set_title('Drowsiness Score Timeline')
            ax2.set_xlabel('Event Number')
            ax2.set_ylabel('Score (%)')
            ax2.set_ylim(0, 100)
            ax2.legend(fontsize=8)
            ax2.grid(True, alpha=0.3)
        else:
            ax2.text(0.5, 0.5, 'No score data', ha='center', va='center')
            ax2.set_title('Drowsiness Score Timeline')
        
        # 3. Statistics Panel (Bottom Left)
        ax3 = axes[1, 0]
        ax3.axis('off')
        
        stats_text = f"""
        📊 SESSION STATISTICS
        ═══════════════════════
        Total Events: {stats.get('total_events', 0)}
        Duration: {stats.get('estimated_minutes', 0):.1f} minutes
        
        📈 DROWSINESS METRICS
        ═══════════════════════
        Drowsy Events: {stats.get('drowsy_count', 0)}
        Yawn Events: {stats.get('yawn_count', 0)}
        
        Avg Score: {stats.get('avg_score', 0):.1f}%
        Max Score: {stats.get('max_score', 0):.1f}%
        
        👁 EYE METRICS
        ═══════════════════════
        Avg EAR: {stats.get('avg_ear', 0):.3f}
        Min EAR: {stats.get('min_ear', 0):.3f}
        
        😮 MOUTH METRICS
        ═══════════════════════
        Avg MAR: {stats.get('avg_mar', 0):.3f}
        Max MAR: {stats.get('max_mar', 0):.3f}
        """
        
        ax3.text(0.05, 0.95, stats_text, fontsize=10, fontfamily='monospace',
                verticalalignment='top', transform=ax3.transAxes)
        
        # 4. Recommendations Panel (Bottom Right)
        ax4 = axes[1, 1]
        ax4.axis('off')
        
        rec_text = "💡 RECOMMENDATIONS\n═══════════════\n\n"
        for i, rec in enumerate(recommendations[:5], 1):
            rec_text += f"{i}. {rec['message']}\n   → {rec['action']}\n\n"
        
        ax4.text(0.05, 0.95, rec_text, fontsize=9, fontfamily='sans-serif',
                verticalalignment='top', transform=ax4.transAxes)
        
        # Adjust layout and save
        plt.tight_layout()
        plt.savefig(output_file, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"✅ Report saved: {output_file}")
        return output_file
    
    def generate_report(self, file_path=None, report_type='dashboard'):
        """Main function to generate report"""
        print("\n" + "="*60)
        print("📊 GENERATING DROWSINESS DETECTION REPORT")
        print("="*60)
        
        # Use provided file or default
        if file_path is None:
            file_path = self.log_file
        
        # Parse the log file
        df = self.parse_log_file(file_path)
        
        # Calculate statistics
        stats = self.calculate_statistics(df)
        
        # Generate recommendations
        recommendations = self.generate_recommendations(stats)
        
        # Create report
        report_file = self.create_dashboard_report(df, stats, recommendations)
        
        # Print summary
        print("\n📈 REPORT SUMMARY:")
        print(f"   Total Events: {stats.get('total_events', 0)}")
        print(f"   Drowsy Events: {stats.get('drowsy_count', 0)}")
        print(f"   Yawn Events: {stats.get('yawn_count', 0)}")
        print(f"   Avg Score: {stats.get('avg_score', 0):.1f}%")
        print(f"\n✅ Report saved to: {report_file}")
        print("="*60)
        
        return report_file

# ==================== MAIN ====================
if __name__ == "__main__":
    print("="*60)
    print("🚗 DRIVER DROWSINESS DETECTION - REPORT GENERATOR")
    print("="*60)
    print("\nThis tool generates reports from your drowsiness log file.")
    print("\nOptions:")
    print("  1. Generate report from drowsiness_log.csv")
    print("  2. Generate demo report (sample data)")
    print("\n" + "="*60)
    
    choice = input("\nSelect option (1-2) or press Enter for demo: ").strip()
    
    report_gen = DrowsinessReport()
    
    if choice == '1':
        report_gen.generate_report('drowsiness_log.csv')
    else:
        print("\n🎯 Generating demo report...")
        report_gen.generate_report(None)  # This will create sample data