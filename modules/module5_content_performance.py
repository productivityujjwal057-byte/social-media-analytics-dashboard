import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import os

# ── colour palette ──────────────────────────────────────────────────
COLORS = ['#6366F1','#0EA5E9','#10B981','#F59E0B','#EF4444',
          '#8B5CF6','#EC4899','#14B8A6','#F97316','#64748B']

def run(filepath='data/social_media_data_cleaned.csv'):

    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Running Module 5 on {len(df)} rows …")

    os.makedirs('outputs', exist_ok=True)

    # ── FEATURE 1 - Platform engagement summary ──────────────────────
    plat = (df.groupby('platform')
              .agg(total_posts    = ('post_id',       'count'),
                   avg_engagement = ('engagement_rate','mean'),
                   total_likes    = ('likes',          'sum'),
                   total_comments = ('comments',       'sum'),
                   total_shares   = ('shares',         'sum'),
                   total_reach    = ('reach',          'sum'))
              .round(2)
              .reset_index()
              .sort_values('total_posts', ascending=False))
    print("\n── Feature 1: Platform Summary ──")
    print(plat.to_string(index=False))

    # ── FEATURE 2 - Top 10 performing posts ─────────────────────────
    top10 = (df[['post_id','platform','content_type',
                 'likes','comments','shares','engagement_rate']]
               .dropna(subset=['engagement_rate'])
               .sort_values('engagement_rate', ascending=False)
               .head(10))
    print("\n── Feature 2: Top 10 Posts by Engagement Rate ──")
    print(top10.to_string(index=False))

    # ── FEATURE 3 - Content type analysis ───────────────────────────
    ctype = (df.groupby('content_type')
               .agg(posts          = ('post_id','count'),
                    avg_engagement = ('engagement_rate','mean'),
                    avg_reach      = ('reach','mean'),
                    total_likes    = ('likes','sum'))
               .round(2)
               .reset_index()
               .sort_values('avg_engagement', ascending=False))
    print("\n── Feature 3: Content Type Performance ──")
    print(ctype.to_string(index=False))

    # ── FEATURE 4 - Hashtag performance ─────────────────────────────
    htag = (df.dropna(subset=['hashtag'])
              .groupby('hashtag')
              .agg(posts          = ('post_id','count'),
                   avg_engagement = ('engagement_rate','mean'),
                   total_reach    = ('reach','sum'))
              .round(2)
              .reset_index()
              .sort_values('avg_engagement', ascending=False)
              .head(10))
    print("\n── Feature 4: Top Hashtags ──")
    print(htag.to_string(index=False))

    # ── FEATURE 5 - Monthly trend ───────────────────────────────────
    monthly = (df.dropna(subset=['post_date'])
                 .groupby(df['post_date'].dt.to_period('M'))
                 .agg(posts          = ('post_id','count'),
                      avg_engagement = ('engagement_rate','mean'))
                 .round(2)
                 .reset_index())
    monthly['post_date'] = monthly['post_date'].astype(str)

    # ── FEATURE 6 - Campaign performance ────────────────────────────
    camp = (df.groupby('campaign')
              .agg(posts          = ('post_id','count'),
                   avg_engagement = ('engagement_rate','mean'),
                   avg_roi        = ('roi_percent','mean'),
                   total_reach    = ('reach','sum'))
              .round(2)
              .reset_index()
              .sort_values('avg_roi', ascending=False))
    print("\n── Feature 6: Campaign ROI ──")
    print(camp.to_string(index=False))

    # ── FEATURE 7 - Reach vs Engagement scatter insight ─────────────
    high_reach_high_eng = df[
        (df['reach']          > df['reach'].median()) &
        (df['engagement_rate']> df['engagement_rate'].median())
    ]
    print(f"\n── Feature 7: High-Reach + High-Engagement Posts: "
          f"{len(high_reach_high_eng)}")

    # ── FEATURE 8 - Post status breakdown ───────────────────────────
    status = df['post_status'].value_counts().reset_index()
    status.columns = ['status','count']
    print("\n── Feature 8: Post Status Breakdown ──")
    print(status.to_string(index=False))

    # ────────────────────────────────────────────────────────────────
    # CHARTS  (2 × 4 grid = 8 charts, one figure)
    # ────────────────────────────────────────────────────────────────
    fig, axes = plt.subplots(4, 2, figsize=(16, 22))
    fig.suptitle('Module 5 - Content Performance Analytics',
                 fontsize=16, fontweight='bold', y=0.98)
    plt.subplots_adjust(hspace=0.55, wspace=0.35)

    # Chart 1 - Total posts per platform
    ax = axes[0][0]
    bars = ax.bar(plat['platform'], plat['total_posts'],
                  color=COLORS[:len(plat)], edgecolor='white', linewidth=0.5)
    ax.bar_label(bars, padding=3, fontsize=8)
    ax.set_title('Total Posts by Platform', fontweight='bold')
    ax.set_ylabel('Posts'); ax.tick_params(axis='x', rotation=30)
    ax.spines[['top','right']].set_visible(False)

    # Chart 2 - Avg engagement rate per platform
    ax = axes[0][1]
    bars = ax.barh(plat['platform'], plat['avg_engagement'],
                   color=COLORS[:len(plat)], edgecolor='white')
    ax.bar_label(bars, fmt='%.1f%%', padding=3, fontsize=8)
    ax.set_title('Avg Engagement Rate by Platform', fontweight='bold')
    ax.set_xlabel('Engagement Rate (%)')
    ax.spines[['top','right']].set_visible(False)

    # Chart 3 - Content type avg engagement
    ax = axes[1][0]
    bars = ax.bar(ctype['content_type'], ctype['avg_engagement'],
                  color=COLORS[:len(ctype)], edgecolor='white', linewidth=0.5)
    ax.bar_label(bars, fmt='%.1f', padding=3, fontsize=7)
    ax.set_title('Avg Engagement Rate by Content Type', fontweight='bold')
    ax.set_ylabel('Avg Engagement (%)'); ax.tick_params(axis='x', rotation=35)
    ax.spines[['top','right']].set_visible(False)

    # Chart 4 - Top hashtags
    ax = axes[1][1]
    bars = ax.barh(htag['hashtag'], htag['avg_engagement'],
                   color=COLORS[:len(htag)], edgecolor='white')
    ax.bar_label(bars, fmt='%.1f', padding=3, fontsize=8)
    ax.set_title('Top 10 Hashtags by Avg Engagement', fontweight='bold')
    ax.set_xlabel('Avg Engagement (%)')
    ax.spines[['top','right']].set_visible(False)

    # Chart 5 - Monthly post trend
    ax = axes[2][0]
    ax.plot(monthly['post_date'], monthly['posts'],
            color=COLORS[0], linewidth=2, marker='o', markersize=4)
    ax.fill_between(range(len(monthly)), monthly['posts'],
                    alpha=0.15, color=COLORS[0])
    ax.set_xticks(range(len(monthly)))
    ax.set_xticklabels(monthly['post_date'], rotation=45, fontsize=7)
    ax.set_title('Monthly Post Volume Trend', fontweight='bold')
    ax.set_ylabel('Posts'); ax.spines[['top','right']].set_visible(False)

    # Chart 6 - Monthly avg engagement trend
    ax = axes[2][1]
    ax.plot(monthly['post_date'], monthly['avg_engagement'],
            color=COLORS[2], linewidth=2, marker='s', markersize=4)
    ax.set_xticks(range(len(monthly)))
    ax.set_xticklabels(monthly['post_date'], rotation=45, fontsize=7)
    ax.set_title('Monthly Avg Engagement Trend', fontweight='bold')
    ax.set_ylabel('Avg Engagement (%)')
    ax.spines[['top','right']].set_visible(False)

    # Chart 7 - Campaign avg ROI
    ax = axes[3][0]
    camp_plot = camp.dropna(subset=['avg_roi']).head(8)
    bars = ax.bar(camp_plot['campaign'], camp_plot['avg_roi'],
                  color=COLORS[:len(camp_plot)], edgecolor='white')
    ax.bar_label(bars, fmt='%.0f%%', padding=3, fontsize=8)
    ax.set_title('Campaign Avg ROI', fontweight='bold')
    ax.set_ylabel('ROI (%)'); ax.tick_params(axis='x', rotation=35)
    ax.spines[['top','right']].set_visible(False)

    # Chart 8 - Post status pie
    ax = axes[3][1]
    ax.pie(status['count'], labels=status['status'],
           autopct='%1.1f%%', colors=COLORS[:len(status)],
           startangle=140, wedgeprops={'edgecolor':'white'})
    ax.set_title('Post Status Distribution', fontweight='bold')

    plt.savefig('outputs/module5_content_performance.png',
                dpi=150, bbox_inches='tight')
    plt.close()
    print("\n[PASS] Chart saved -> outputs/module5_content_performance.png")

    return df, plat, top10, ctype

if __name__ == '__main__':
    run()