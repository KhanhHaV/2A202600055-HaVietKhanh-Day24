import os
import pandas as pd
import matplotlib.pyplot as plt

def generate_chart():
    base_dir = os.path.dirname(__file__)
    pairwise_file = os.path.join(base_dir, "pairwise_results.csv")
    
    if not os.path.exists(pairwise_file):
        return
        
    df = pd.read_csv(pairwise_file)
    
    total = len(df)
    b_wins = (df['winner_after_swap'] == 'B').sum()
    a_wins = (df['winner_after_swap'] == 'A').sum()
    ties = (df['winner_after_swap'] == 'tie').sum()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Chart 1: Length Bias Preference
    ax1.bar(['B (Dai hon 2x)', 'A (Ngan gon)', 'Hoa (Tie)'], [b_wins, a_wins, ties], color=['#2b5c8f', '#d95f02', '#7570b3'])
    ax1.set_title('Ty le Thang theo Do dai (Length Bias)')
    ax1.set_ylabel('So luong mau thang')
    ax1.set_ylim(0, total)
    for i, v in enumerate([b_wins, a_wins, ties]):
        ax1.text(i, v + 0.5, f"{v} ({v/total:.0%})", ha='center', fontweight='bold')
        
    # Chart 2: Position Bias
    run1_first_wins = (df['run1_winner'] == 'A').sum()
    run2_first_wins = (df['run2_winner'] == 'A').sum()
    
    ax2.bar(['Luot 1 (A dung dau)', 'Luot 2 (B dung dau)'], [run1_first_wins, run2_first_wins], color=['#e7298a', '#66a61e'])
    ax2.set_title('Tan suat Thang cua Vi tri Dau tien (Position Bias)')
    ax2.set_ylabel('So lan thang')
    ax2.set_ylim(0, total)
    for i, v in enumerate([run1_first_wins, run2_first_wins]):
        ax2.text(i, v + 0.5, f"{v}/{total}", ha='center', fontweight='bold')
        
    plt.tight_layout()
    chart_path = os.path.join(base_dir, "bias_chart.png")
    plt.savefig(chart_path, dpi=150)
    print(f"Successfully generated bias analysis chart at {chart_path}")

if __name__ == "__main__":
    generate_chart()
