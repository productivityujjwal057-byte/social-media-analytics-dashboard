# modules/module12_sql_analytics.py
# SQL Analytics using SQLite (no setup needed - works offline)
# Output -> outputs/module12_sql_analytics.png + prints results

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import sqlite3, os

COLORS = ['#6366F1','#0EA5E9','#10B981','#F59E0B','#EF4444',
          '#8B5CF6','#EC4899','#14B8A6','#F97316','#64748B']
BG = '#F9FAFB'
DB = 'data/social_media.db'

def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 12 - SQL Analytics | {len(df)} rows")
    os.makedirs('outputs', exist_ok=True)
    os.makedirs('data', exist_ok=True)

    # ── Step 1: Load CSV into SQLite ─────────────────────────────
    conn = sqlite3.connect(DB)
    df.to_sql('posts', conn, if_exists='replace', index=False)
    print(f"[PASS] Data loaded into SQLite -> {DB}")

    def query(sql):
        return pd.read_sql_query(sql, conn)

    # ── Query 1: Platform summary ────────────────────────────────
    q1 = query("""
        SELECT platform,
               COUNT(*)                     AS total_posts,
               ROUND(AVG(engagement_rate),2) AS avg_engagement,
               ROUND(AVG(roi_percent),2)     AS avg_roi,
               ROUND(SUM(likes),0)           AS total_likes,
               ROUND(AVG(reach),0)           AS avg_reach
        FROM posts
        WHERE platform IS NOT NULL
        GROUP BY platform
        ORDER BY avg_engagement DESC
    """)
    print("\n── Q1: Platform Summary ──");  print(q1.to_string(index=False))

    # ── Query 2: Top 10 posts by engagement ──────────────────────
    q2 = query("""
        SELECT post_id, platform, content_type,
               ROUND(engagement_rate,2) AS eng_rate,
               likes, comments, shares
        FROM posts
        WHERE engagement_rate IS NOT NULL
        ORDER BY engagement_rate DESC
        LIMIT 10
    """)
    print("\n── Q2: Top 10 Posts ──"); print(q2.to_string(index=False))

    # ── Query 3: Monthly post volume + avg engagement ─────────────
    q3 = query("""
        SELECT SUBSTR(post_date,1,7)          AS month,
               COUNT(*)                       AS posts,
               ROUND(AVG(engagement_rate),2)  AS avg_eng,
               ROUND(AVG(roi_percent),2)       AS avg_roi
        FROM posts
        WHERE post_date IS NOT NULL
        GROUP BY month
        ORDER BY month
    """)

    # ── Query 4: Sentiment breakdown ─────────────────────────────
    q4 = query("""
        SELECT sentiment,
               COUNT(*)                       AS posts,
               ROUND(AVG(engagement_rate),2)  AS avg_eng,
               ROUND(AVG(sentiment_score),3)  AS avg_score,
               ROUND(AVG(roi_percent),2)       AS avg_roi
        FROM posts
        WHERE sentiment IS NOT NULL
        GROUP BY sentiment
        ORDER BY avg_eng DESC
    """)
    print("\n── Q4: Sentiment Breakdown ──"); print(q4.to_string(index=False))

    # ── Query 5: Campaign ROI ranking ────────────────────────────
    q5 = query("""
        SELECT campaign,
               COUNT(*)                      AS posts,
               ROUND(AVG(roi_percent),2)      AS avg_roi,
               ROUND(AVG(engagement_rate),2)  AS avg_eng
        FROM posts
        WHERE campaign NOT IN ('No Campaign','')
          AND campaign IS NOT NULL
        GROUP BY campaign
        ORDER BY avg_roi DESC
    """)
    print("\n── Q5: Campaign ROI ──"); print(q5.to_string(index=False))

    # ── Query 6: Top influencer stats ────────────────────────────
    q6 = query("""
        SELECT influencer,
               COUNT(*)                      AS posts,
               ROUND(AVG(engagement_rate),2)  AS avg_eng,
               ROUND(AVG(influencer_score),1) AS avg_score,
               ROUND(AVG(roi_percent),2)       AS avg_roi
        FROM posts
        WHERE influencer IS NOT NULL
        GROUP BY influencer
        ORDER BY avg_eng DESC
        LIMIT 10
    """)
    print("\n── Q6: Top Influencers ──"); print(q6.to_string(index=False))

    # ── Query 7: Gender × age group engagement heatmap data ──────
    q7 = query("""
        SELECT age_group, gender,
               ROUND(AVG(engagement_rate),2) AS avg_eng,
               COUNT(*) AS posts
        FROM posts
        WHERE gender NOT IN ('Unknown','')
          AND age_group NOT IN ('Unknown','')
          AND gender IS NOT NULL
          AND age_group IS NOT NULL
        GROUP BY age_group, gender
        ORDER BY avg_eng DESC
    """)

    # ── Query 8: Content type performance ────────────────────────
    q8 = query("""
        SELECT content_type,
               COUNT(*)                      AS posts,
               ROUND(AVG(engagement_rate),2)  AS avg_eng,
               ROUND(AVG(reach),0)            AS avg_reach,
               ROUND(AVG(roi_percent),2)       AS avg_roi
        FROM posts
        WHERE content_type IS NOT NULL
        GROUP BY content_type
        ORDER BY avg_eng DESC
    """)
    print("\n── Q8: Content Type ──"); print(q8.to_string(index=False))

    conn.close()

    # ════════════════════════════════════════════════════════════
    # FIGURE  4 × 2 = 8 charts
    # ════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(18, 24), facecolor=BG)
    fig.suptitle('Module 12 - SQL Analytics & Reporting',
                 fontsize=18, fontweight='bold', y=0.99, color='#111827')
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.55, wspace=0.38)

    # Chart 1: Platform avg engagement bar
    ax1 = fig.add_subplot(gs[0,0]); ax1.set_facecolor(BG)
    bars = ax1.bar(q1['platform'], q1['avg_engagement'],
                   color=COLORS[:len(q1)], edgecolor='white')
    ax1.bar_label(bars, fmt='%.1f%%', padding=3, fontsize=9)
    ax1.set_title('SQL Q1 - Platform Avg Engagement', fontweight='bold', fontsize=11)
    ax1.set_ylabel('Avg Engagement (%)'); ax1.tick_params(axis='x', rotation=25)
    ax1.spines[['top','right']].set_visible(False)

    # Chart 2: Campaign ROI horizontal bar
    ax2 = fig.add_subplot(gs[0,1]); ax2.set_facecolor(BG)
    bars = ax2.barh(q5['campaign'], q5['avg_roi'],
                    color=COLORS[:len(q5)], edgecolor='white', height=0.6)
    ax2.bar_label(bars, fmt='%.1f%%', padding=4, fontsize=8)
    ax2.invert_yaxis()
    ax2.set_title('SQL Q5 - Campaign Avg ROI', fontweight='bold', fontsize=11)
    ax2.set_xlabel('Avg ROI (%)'); ax2.spines[['top','right']].set_visible(False)

    # Chart 3: Monthly trend line
    ax3 = fig.add_subplot(gs[1,0]); ax3.set_facecolor(BG)
    x_idx = range(len(q3))
    ax3.plot(x_idx, q3['avg_eng'], color=COLORS[0], linewidth=2.2,
             marker='o', markersize=4, label='Avg Eng %')
    ax3.fill_between(x_idx, q3['avg_eng'], alpha=0.15, color=COLORS[0])
    ax3b = ax3.twinx()
    ax3b.bar(x_idx, q3['posts'], color=COLORS[1], alpha=0.25, label='Posts')
    step = max(1, len(q3)//8)
    ax3.set_xticks(list(x_idx)[::step])
    ax3.set_xticklabels(q3['month'].tolist()[::step], rotation=35, fontsize=8)
    ax3.set_ylabel('Avg Engagement (%)', color=COLORS[0])
    ax3b.set_ylabel('Post Count', color=COLORS[1])
    ax3.set_title('SQL Q3 - Monthly Trend (Engagement + Volume)',
                  fontweight='bold', fontsize=11)
    ax3.spines[['top']].set_visible(False)

    # Chart 4: Sentiment grouped bar
    ax4 = fig.add_subplot(gs[1,1]); ax4.set_facecolor(BG)
    sent_colors = {'Positive':'#10B981','Neutral':'#F59E0B','Negative':'#EF4444'}
    x = np.arange(len(q4)); w = 0.35
    b1 = ax4.bar(x-w/2, q4['avg_eng'], width=w,
                 color=[sent_colors.get(s,'gray') for s in q4['sentiment']],
                 label='Avg Eng', alpha=0.9)
    b2 = ax4.bar(x+w/2, q4['avg_roi'], width=w,
                 color=COLORS[3], label='Avg ROI', alpha=0.7)
    ax4.bar_label(b1, fmt='%.1f', padding=2, fontsize=8)
    ax4.bar_label(b2, fmt='%.1f', padding=2, fontsize=8)
    ax4.set_xticks(x); ax4.set_xticklabels(q4['sentiment'])
    ax4.set_title('SQL Q4 - Sentiment vs Engagement & ROI',
                  fontweight='bold', fontsize=11)
    ax4.legend(fontsize=9); ax4.spines[['top','right']].set_visible(False)

    # Chart 5: Gender × Age heatmap
    ax5 = fig.add_subplot(gs[2,0]); ax5.set_facecolor(BG)
    heat = q7.pivot(index='age_group', columns='gender', values='avg_eng').fillna(0)
    im = ax5.imshow(heat.values, cmap='YlGnBu', aspect='auto')
    ax5.set_xticks(range(len(heat.columns)))
    ax5.set_xticklabels(heat.columns, fontsize=10)
    ax5.set_yticks(range(len(heat.index)))
    ax5.set_yticklabels(heat.index, fontsize=9)
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            ax5.text(j, i, f'{heat.values[i,j]:.1f}', ha='center', va='center', fontsize=9)
    fig.colorbar(im, ax=ax5, shrink=0.85, label='Avg Engagement %')
    ax5.set_title('SQL Q7 - Heatmap: Age × Gender Engagement',
                  fontweight='bold', fontsize=11)

    # Chart 6: Content type avg engagement + reach (dual bar)
    ax6 = fig.add_subplot(gs[2,1]); ax6.set_facecolor(BG)
    x = np.arange(len(q8)); w = 0.35
    b1 = ax6.bar(x-w/2, q8['avg_eng'],  width=w, color=COLORS[2], label='Avg Eng %', alpha=0.9)
    b2 = ax6.bar(x+w/2, q8['avg_roi'],  width=w, color=COLORS[3], label='Avg ROI %', alpha=0.9)
    ax6.bar_label(b1, fmt='%.1f', padding=2, fontsize=7)
    ax6.bar_label(b2, fmt='%.1f', padding=2, fontsize=7)
    ax6.set_xticks(x); ax6.set_xticklabels(q8['content_type'], rotation=30, fontsize=8)
    ax6.set_title('SQL Q8 - Content Type: Engagement & ROI',
                  fontweight='bold', fontsize=11)
    ax6.legend(fontsize=9); ax6.spines[['top','right']].set_visible(False)

    # Chart 7: Top influencer lollipop
    ax7 = fig.add_subplot(gs[3,0]); ax7.set_facecolor(BG)
    y_pos = range(len(q6))
    ax7.hlines(y_pos, 0, q6['avg_eng'], color='#E2E8F0', linewidth=2.5)
    ax7.scatter(q6['avg_eng'], list(y_pos), color=COLORS[0], s=90, zorder=2)
    for i, (v, name) in enumerate(zip(q6['avg_eng'], q6['influencer'])):
        ax7.text(v+0.2, i, f'{v:.1f}%', va='center', fontsize=9)
    ax7.set_yticks(list(y_pos)); ax7.set_yticklabels(q6['influencer'], fontsize=9)
    ax7.set_title('SQL Q6 - Top Influencers by Avg Engagement',
                  fontweight='bold', fontsize=11)
    ax7.set_xlabel('Avg Engagement (%)')
    ax7.spines[['top','right']].set_visible(False)

    # Chart 8: Monthly ROI area chart
    ax8 = fig.add_subplot(gs[3,1]); ax8.set_facecolor(BG)
    ax8.fill_between(x_idx, q3['avg_roi'], alpha=0.35, color=COLORS[4])
    ax8.plot(x_idx, q3['avg_roi'], color=COLORS[4], linewidth=2,
             marker='D', markersize=4)
    ax8.set_xticks(list(x_idx)[::step])
    ax8.set_xticklabels(q3['month'].tolist()[::step], rotation=35, fontsize=8)
    ax8.axhline(q3['avg_roi'].mean(), color='#888', linewidth=1.2,
                linestyle='--', label=f"Mean ROI={q3['avg_roi'].mean():.1f}%")
    ax8.set_title('SQL Q3 - Monthly Avg ROI Area Chart',
                  fontweight='bold', fontsize=11)
    ax8.set_ylabel('Avg ROI (%)')
    ax8.legend(fontsize=9); ax8.spines[['top','right']].set_visible(False)

    plt.savefig('outputs/module12_sql_analytics.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("\n[PASS] Saved -> outputs/module12_sql_analytics.png")
    print(f"[PASS] SQLite DB saved -> {DB}")
    return conn

if __name__ == '__main__':
    run()