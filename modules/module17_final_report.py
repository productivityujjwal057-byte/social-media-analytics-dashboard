# modules/module17_final_report.py  - Module 17: Final Mini Project
# Combines KPIs from every module into ONE final summary dashboard image
# Output -> outputs/module17_final_summary.png
#           outputs/FINAL_REPORT.md

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import os, datetime

COLORS = ['#6366F1','#0EA5E9','#10B981','#F59E0B','#EF4444',
          '#8B5CF6','#EC4899','#14B8A6']
BG = '#F8F9FF'

def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 17 - Final Mini Project Summary | {len(df)} rows")
    os.makedirs('outputs', exist_ok=True)

    # ── Collect final KPIs ───────────────────────────────────────
    kpis = {
        'Total Posts'        : f"{len(df):,}",
        'Total Reach'        : f"{df['reach'].sum()/1e6:.2f}M",
        'Avg Engagement'     : f"{df['engagement_rate'].mean():.2f}%",
        'Avg ROI'            : f"{df['roi_percent'].mean():.2f}%",
        'Platforms Covered'  : df['platform'].nunique(),
        'Influencers Tracked': df['influencer'].nunique(),
        'Date Range'         : f"{df['post_date'].min().date()} to {df['post_date'].max().date()}",
        'Top Platform'       : df.groupby('platform')['engagement_rate'].mean().idxmax(),
    }
    for k, v in kpis.items():
        print(f"  {k}: {v}")

    # ── Feature checklist ────────────────────────────────────────
    checklist = {
        'Content Performance Analysis' : True,
        'Audience Segmentation'        : True,
        'Sentiment Analysis'           : True,
        'Engagement Tracking'          : True,
        'Influencer Analytics'         : True,
        'Predictive Analytics (ML)'    : True,
        'SQL Analytics & Reporting'    : True,
        'Database Integration'         : True,
        'REST API'                     : True,
        'KPI Dashboard'                : True,
        'Testing & Validation'         : True,
        'Deployment Ready'              : True,
    }

    # ── Data for charts ──────────────────────────────────────────
    plat = (df.groupby('platform')
              .agg(posts=('post_id','count'), avg_eng=('engagement_rate','mean'))
              .round(2).reset_index().sort_values('avg_eng', ascending=False))

    sent = df['sentiment'].value_counts()

    age = (df.groupby('age_group')['post_id'].count()
             .reindex(['18-24','25-34','35-44','45-54','55+']).dropna())

    monthly = (df.groupby(df['post_date'].dt.to_period('M'))
                 .agg(avg_eng=('engagement_rate','mean'),
                      avg_roi=('roi_percent','mean'))
                 .reset_index())
    monthly['post_date'] = monthly['post_date'].astype(str)

    top_inf = (df.groupby('influencer')['engagement_rate']
                 .mean().sort_values(ascending=False).head(5))

    # ════════════════════════════════════════════════════════════
    # FIGURE - Final Project Summary Dashboard
    # ════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(18, 22), facecolor=BG)
    fig.suptitle('Module 17 - Final Project: Social Media Analytics System',
                 fontsize=18, fontweight='bold', y=0.99, color='#1E1B4B')
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.55, wspace=0.38)

    # Chart 1: KPI summary card
    ax1 = fig.add_subplot(gs[0, :]); ax1.set_facecolor('#1E1B4B'); ax1.axis('off')
    ax1.set_title('Final KPI Summary', fontweight='bold', fontsize=12,
                  color='white', pad=10)
    kpi_items = list(kpis.items())
    for i, (k, v) in enumerate(kpi_items):
        col = i % 4; row = i // 4
        x = 0.02 + col * 0.245
        y = 0.62 - row * 0.55
        ax1.text(x, y+0.18, str(v), fontsize=15, fontweight='bold',
                 color=COLORS[i % len(COLORS)], transform=ax1.transAxes)
        ax1.text(x, y, k, fontsize=9.5, color='#A5B4FC', transform=ax1.transAxes)

    # Chart 2: Feature completion checklist
    ax2 = fig.add_subplot(gs[1, 0]); ax2.set_facecolor(BG); ax2.axis('off')
    ax2.set_title('Final Features Checklist', fontweight='bold', fontsize=11)
    for i, (feat, done) in enumerate(checklist.items()):
        y = 0.95 - i * 0.082
        icon = '[PASS]' if done else '❌'
        ax2.text(0.02, y, icon, fontsize=12, transform=ax2.transAxes)
        ax2.text(0.10, y, feat, fontsize=10.5, transform=ax2.transAxes, va='center')

    # Chart 3: Platform engagement bar
    ax3 = fig.add_subplot(gs[1, 1]); ax3.set_facecolor(BG)
    bars = ax3.bar(plat['platform'], plat['avg_eng'],
                   color=COLORS[:len(plat)], edgecolor='white')
    ax3.bar_label(bars, fmt='%.1f%%', padding=3, fontsize=9)
    ax3.set_title('Platform Comparison - Avg Engagement',
                  fontweight='bold', fontsize=11)
    ax3.tick_params(axis='x', rotation=25)
    ax3.spines[['top','right']].set_visible(False)

    # Chart 4: Sentiment donut
    ax4 = fig.add_subplot(gs[2, 0]); ax4.set_facecolor(BG)
    sc = {'Positive':'#10B981','Neutral':'#F59E0B','Negative':'#EF4444'}
    wedge_colors = [sc.get(s,'#888') for s in sent.index]
    ax4.pie(sent.values, labels=sent.index, autopct='%1.1f%%',
            colors=wedge_colors, startangle=130, pctdistance=0.78,
            wedgeprops=dict(width=0.55, edgecolor='white', linewidth=2))
    ax4.set_title('Overall Sentiment Distribution', fontweight='bold', fontsize=11)

    # Chart 5: Engagement & ROI trend line
    ax5 = fig.add_subplot(gs[2, 1]); ax5.set_facecolor(BG)
    x_idx = range(len(monthly))
    ax5.plot(x_idx, monthly['avg_eng'], color=COLORS[0], linewidth=2.2,
             marker='o', markersize=4, label='Avg Engagement %')
    ax5.fill_between(x_idx, monthly['avg_eng'], alpha=0.12, color=COLORS[0])
    ax5b = ax5.twinx()
    ax5b.plot(x_idx, monthly['avg_roi'], color=COLORS[4], linewidth=2,
              marker='s', markersize=4, linestyle='--', label='Avg ROI %')
    step = max(1, len(monthly)//8)
    ax5.set_xticks(list(x_idx)[::step])
    ax5.set_xticklabels(monthly['post_date'].tolist()[::step], rotation=35, fontsize=8)
    ax5.set_title('Engagement & ROI Trend Over Time', fontweight='bold', fontsize=11)
    lines1, labels1 = ax5.get_legend_handles_labels()
    lines2, labels2 = ax5b.get_legend_handles_labels()
    ax5.legend(lines1+lines2, labels1+labels2, fontsize=8)
    ax5.spines[['top']].set_visible(False)

    # Chart 6: Age group distribution
    ax6 = fig.add_subplot(gs[3, 0]); ax6.set_facecolor(BG)
    bars = ax6.bar(age.index, age.values, color=COLORS[:len(age)], edgecolor='white')
    ax6.bar_label(bars, padding=3, fontsize=9)
    ax6.set_title('Audience by Age Group', fontweight='bold', fontsize=11)
    ax6.spines[['top','right']].set_visible(False)

    # Chart 7: Top influencers lollipop
    ax7 = fig.add_subplot(gs[3, 1]); ax7.set_facecolor(BG)
    y_pos = range(len(top_inf))
    ax7.hlines(y_pos, 0, top_inf.values, color='#E2E8F0', linewidth=2.5)
    ax7.scatter(top_inf.values, list(y_pos), color=COLORS[5], s=90, zorder=2)
    for i, v in enumerate(top_inf.values):
        ax7.text(v+0.2, i, f'{v:.1f}%', va='center', fontsize=9)
    ax7.set_yticks(list(y_pos)); ax7.set_yticklabels(top_inf.index, fontsize=9)
    ax7.set_title('Top 5 Influencers by Engagement', fontweight='bold', fontsize=11)
    ax7.set_xlabel('Avg Engagement Rate (%)')
    ax7.spines[['top','right']].set_visible(False)

    plt.savefig('outputs/module17_final_summary.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("[PASS] Saved -> outputs/module17_final_summary.png")

    # ── Final Markdown report ──────────────────────────────────────
    md = f"""# Final Project Report - Social Media Analytics & Audience Intelligence System

**Generated:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 1. Final KPIs
| Metric | Value |
|---|---|
""" + "\n".join([f"| {k} | {v} |" for k, v in kpis.items()]) + """

## 2. Features Completed
""" + "\n".join([f"- [{'x' if v else ' '}] {k}" for k, v in checklist.items()]) + f"""

## 3. Platform Performance
| Platform | Posts | Avg Engagement % |
|---|---|---|
""" + "\n".join([f"| {r.platform} | {r.posts} | {r.avg_eng}% |" for r in plat.itertuples()]) + """

## 4. Deliverables
- Source Code (modules 4-17)
- Cleaned Dataset (social_media_data_cleaned.csv)
- KPI Dashboard (Streamlit)
- SQL Reports (module12)
- Sentiment Analysis Output (module7)
- Growth Forecast Report (module10)
- Deployment Files (Dockerfile, docker-compose.yml)
- This Report (FINAL_REPORT.md)

## 5. How to Run
```
python main.py                     # run all analytics modules
streamlit run dashboard/app.py     # launch dashboard
python api/app.py                  # launch API
```
"""
    with open('outputs/FINAL_REPORT.md', 'w') as f:
        f.write(md)
    print("[PASS] Saved -> outputs/FINAL_REPORT.md")

    return kpis, checklist

if __name__ == '__main__':
    run()