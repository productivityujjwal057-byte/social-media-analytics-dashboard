# modules/module8_engagement_tracking.py
# Run after module4_cleaning.py
# Output -> outputs/module8_engagement_tracking.png

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.ticker as mtick
import os

COLORS = ['#6366F1','#0EA5E9','#10B981','#F59E0B','#EF4444',
          '#8B5CF6','#EC4899','#14B8A6','#F97316','#64748B']
BG     = '#F8F9FF'

def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 8 - Engagement Tracking | {len(df)} rows")
    os.makedirs('outputs', exist_ok=True)

    # ── F1: Platform engagement summary ─────────────────────────────
    plat = (df.groupby('platform')
              .agg(avg_eng    = ('engagement_rate','mean'),
                   avg_ctr    = ('click_through_rate','mean'),
                   avg_conv   = ('conversion_rate','mean'),
                   avg_reach  = ('reach','mean'),
                   total_posts= ('post_id','count'))
              .round(2).reset_index()
              .sort_values('avg_eng', ascending=False))

    # ── F2: Monthly engagement + reach growth trend ──────────────────
    df['month'] = df['post_date'].dt.to_period('M')
    monthly = (df.groupby('month')
                 .agg(avg_eng          = ('engagement_rate','mean'),
                      avg_reach_growth = ('reach_growth_pct','mean'),
                      avg_follower_growth=('follower_growth_pct','mean'),
                      posts            = ('post_id','count'))
                 .round(2).reset_index())
    monthly['month'] = monthly['month'].astype(str)

    # ── F3: Engagement tiers ─────────────────────────────────────────
    bins   = [0, 5, 15, 30, 100]
    labels_t = ['Low (0-5%)','Mid (5-15%)','High (15-30%)','Viral (30%+)']
    df['eng_tier'] = pd.cut(df['engagement_rate'].clip(lower=0),
                            bins=bins, labels=labels_t)
    tiers = df['eng_tier'].value_counts().reindex(labels_t).reset_index()
    tiers.columns = ['tier','count']

    # ── F4: CTR vs Conversion by platform ───────────────────────────
    ctr_conv = plat[['platform','avg_ctr','avg_conv']].dropna()

    # ── F5: Heatmap - platform × content_type avg engagement ────────
    heat = (df.groupby(['platform','content_type'])['engagement_rate']
              .mean().unstack(fill_value=0).round(1))

    # ── F6: Waterfall - net engagement change per campaign ──────────
    camp = (df.groupby('campaign')['engagement_rate']
              .mean().reset_index()
              .sort_values('engagement_rate', ascending=False)
              .head(8))

    # ── F7: Video views vs engagement scatter ────────────────────────
    video_df = df[df['video_views'] > 0].dropna(
        subset=['video_views','engagement_rate']).sample(
        min(500, len(df)), random_state=42)

    # ── F8: Saves & shares ROI line chart ───────────────────────────
    saves_monthly = (df.groupby('month')
                       .agg(avg_saves = ('saves','mean'),
                            avg_shares= ('shares','mean'),
                            avg_roi   = ('roi_percent','mean'))
                       .round(2).reset_index())
    saves_monthly['month'] = saves_monthly['month'].astype(str)

    print(f"Platform count: {len(plat)}")
    print(f"Engagement tiers:\n{tiers.to_string(index=False)}")

    # ════════════════════════════════════════════════════════════════
    # FIGURE  4 × 2 = 8 charts
    # ════════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(18, 24), facecolor=BG)
    fig.suptitle('Module 8 - Engagement Tracking Dashboard',
                 fontsize=18, fontweight='bold', y=0.99, color='#1E1B4B')
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.55, wspace=0.38)

    # ── Chart 1: Horizontal grouped bar - Eng / CTR / Conv ───────────
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(BG)
    x = np.arange(len(plat)); w = 0.26
    b1 = ax1.bar(x - w, plat['avg_eng'],  width=w, color=COLORS[0], label='Avg Eng %',  alpha=0.9)
    b2 = ax1.bar(x,     plat['avg_ctr'],  width=w, color=COLORS[1], label='Avg CTR %',  alpha=0.9)
    b3 = ax1.bar(x + w, plat['avg_conv'], width=w, color=COLORS[2], label='Avg Conv %', alpha=0.9)
    for bars in [b1, b2, b3]:
        ax1.bar_label(bars, fmt='%.1f', padding=2, fontsize=7)
    ax1.set_xticks(x)
    ax1.set_xticklabels(plat['platform'], rotation=25, fontsize=9)
    ax1.set_title('Engagement / CTR / Conversion by Platform',
                  fontweight='bold', fontsize=11)
    ax1.legend(fontsize=8); ax1.spines[['top','right']].set_visible(False)

    # ── Chart 2: Donut - engagement tiers ────────────────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(BG)
    valid = tiers.dropna(subset=['count'])
    wedges, texts, autos = ax2.pie(
        valid['count'], labels=valid['tier'],
        autopct='%1.1f%%', colors=COLORS[:len(valid)],
        startangle=130, pctdistance=0.78,
        wedgeprops=dict(width=0.55, edgecolor='white', linewidth=2))
    [t.set_fontsize(9) for t in texts+autos]
    ax2.set_title('Engagement Tier Distribution (Donut)',
                  fontweight='bold', fontsize=11)

    # ── Chart 3: Dual-axis line - monthly eng + follower growth ──────
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor(BG)
    ax3b = ax3.twinx()
    x_idx = range(len(monthly))
    ax3.plot(x_idx, monthly['avg_eng'], color=COLORS[0], linewidth=2.2,
             marker='o', markersize=4, label='Avg Eng %')
    ax3.fill_between(x_idx, monthly['avg_eng'], alpha=0.12, color=COLORS[0])
    ax3b.plot(x_idx, monthly['avg_follower_growth'], color=COLORS[2],
              linewidth=2.2, marker='s', markersize=4,
              linestyle='--', label='Follower Growth %')
    step = max(1, len(monthly)//8)
    ax3.set_xticks(list(x_idx)[::step])
    ax3.set_xticklabels(monthly['month'].tolist()[::step], rotation=35, fontsize=8)
    ax3.set_ylabel('Avg Engagement Rate (%)', color=COLORS[0], fontsize=9)
    ax3b.set_ylabel('Follower Growth (%)', color=COLORS[2], fontsize=9)
    ax3.set_title('Dual-Axis Line - Engagement & Follower Growth',
                  fontweight='bold', fontsize=11)
    lines1, labels1 = ax3.get_legend_handles_labels()
    lines2, labels2 = ax3b.get_legend_handles_labels()
    ax3.legend(lines1+lines2, labels1+labels2, fontsize=8)
    ax3.spines[['top']].set_visible(False)

    # ── Chart 4: Area chart - monthly posts volume + reach growth ────
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor(BG)
    ax4.fill_between(x_idx, monthly['posts'], alpha=0.35,
                     color=COLORS[3], label='Post Volume')
    ax4.plot(x_idx, monthly['posts'], color=COLORS[3], linewidth=1.8)
    ax4b = ax4.twinx()
    ax4b.plot(x_idx, monthly['avg_reach_growth'], color=COLORS[4],
              linewidth=2, marker='^', markersize=4,
              linestyle='--', label='Reach Growth %')
    ax4.set_xticks(list(x_idx)[::step])
    ax4.set_xticklabels(monthly['month'].tolist()[::step], rotation=35, fontsize=8)
    ax4.set_ylabel('Post Volume', color=COLORS[3], fontsize=9)
    ax4b.set_ylabel('Reach Growth (%)', color=COLORS[4], fontsize=9)
    ax4.set_title('Area + Line - Post Volume & Reach Growth',
                  fontweight='bold', fontsize=11)
    lines1, labels1 = ax4.get_legend_handles_labels()
    lines2, labels2 = ax4b.get_legend_handles_labels()
    ax4.legend(lines1+lines2, labels1+labels2, fontsize=8)
    ax4.spines[['top']].set_visible(False)

    # ── Chart 5: Heatmap - Platform × Content Type engagement ────────
    ax5 = fig.add_subplot(gs[2, 0])
    ax5.set_facecolor(BG)
    im = ax5.imshow(heat.values, cmap='Blues', aspect='auto')
    ax5.set_xticks(range(len(heat.columns)))
    ax5.set_xticklabels(heat.columns, rotation=35, ha='right', fontsize=8)
    ax5.set_yticks(range(len(heat.index)))
    ax5.set_yticklabels(heat.index, fontsize=9)
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            val = heat.values[i, j]
            ax5.text(j, i, f'{val:.1f}', ha='center', va='center',
                     fontsize=8,
                     color='white' if val > heat.values.max()*0.65 else 'black')
    fig.colorbar(im, ax=ax5, shrink=0.85, label='Avg Engagement %')
    ax5.set_title('Heatmap - Platform × Content Type Engagement',
                  fontweight='bold', fontsize=11)

    # ── Chart 6: WATERFALL - campaign avg engagement ─────────────────
    ax6 = fig.add_subplot(gs[2, 1])
    ax6.set_facecolor(BG)
    overall_mean = df['engagement_rate'].mean()
    vals   = (camp['engagement_rate'] - overall_mean).values
    labels = camp['campaign'].values
    running = 0
    bottoms = []
    for v in vals:
        bottoms.append(running if v >= 0 else running + v)
        running += v
    bar_colors = [COLORS[2] if v >= 0 else COLORS[4] for v in vals]
    ax6.bar(labels, np.abs(vals), bottom=bottoms,
            color=bar_colors, edgecolor='white', width=0.55)
    ax6.axhline(0, color='#888', linewidth=1, linestyle='--')
    for i, (b, v) in enumerate(zip(bottoms, vals)):
        ax6.text(i, b + abs(v) + 0.1, f'{v:+.1f}',
                 ha='center', fontsize=9, fontweight='bold',
                 color=COLORS[2] if v >= 0 else COLORS[4])
    ax6.set_title('Waterfall - Campaign Engagement vs Overall Mean',
                  fontweight='bold', fontsize=11)
    ax6.set_ylabel('Δ Engagement Rate (%)')
    ax6.tick_params(axis='x', rotation=30)
    pos_p = mpatches.Patch(color=COLORS[2], label='Above avg')
    neg_p = mpatches.Patch(color=COLORS[4], label='Below avg')
    ax6.legend(handles=[pos_p, neg_p], fontsize=8)
    ax6.spines[['top','right']].set_visible(False)

    # ── Chart 7: Scatter - Video Views vs Engagement ─────────────────
    ax7 = fig.add_subplot(gs[3, 0])
    ax7.set_facecolor(BG)
    scatter = ax7.scatter(video_df['video_views'], video_df['engagement_rate'],
                          c=video_df['influencer_score'], cmap='viridis',
                          alpha=0.5, s=20, edgecolors='none')
    fig.colorbar(scatter, ax=ax7, shrink=0.85, label='Influencer Score')
    z = np.polyfit(video_df['video_views'], video_df['engagement_rate'], 1)
    p = np.poly1d(z)
    xs = np.linspace(video_df['video_views'].min(),
                     video_df['video_views'].max(), 100)
    ax7.plot(xs, p(xs), color=COLORS[4], linewidth=1.8,
             linestyle='--', label='Trend')
    ax7.set_title('Scatter - Video Views vs Engagement Rate',
                  fontweight='bold', fontsize=11)
    ax7.set_xlabel('Video Views'); ax7.set_ylabel('Engagement Rate (%)')
    ax7.legend(fontsize=8); ax7.spines[['top','right']].set_visible(False)

    # ── Chart 8: Multi-line - Saves / Shares / ROI over time ─────────
    ax8 = fig.add_subplot(gs[3, 1])
    ax8.set_facecolor(BG)
    si = range(len(saves_monthly))
    ax8.plot(si, saves_monthly['avg_saves'],  color=COLORS[0], linewidth=2,
             marker='o', markersize=4, label='Avg Saves')
    ax8.plot(si, saves_monthly['avg_shares'], color=COLORS[1], linewidth=2,
             marker='s', markersize=4, label='Avg Shares')
    ax8b = ax8.twinx()
    ax8b.plot(si, saves_monthly['avg_roi'],   color=COLORS[3], linewidth=2,
              marker='^', markersize=4, linestyle='--', label='Avg ROI %')
    ax8.set_xticks(list(si)[::step])
    ax8.set_xticklabels(saves_monthly['month'].tolist()[::step],
                        rotation=35, fontsize=8)
    ax8.set_ylabel('Avg Saves / Shares', fontsize=9)
    ax8b.set_ylabel('Avg ROI (%)', color=COLORS[3], fontsize=9)
    ax8.set_title('Multi-Line - Saves, Shares & ROI Over Time',
                  fontweight='bold', fontsize=11)
    lines1, labels1 = ax8.get_legend_handles_labels()
    lines2, labels2 = ax8b.get_legend_handles_labels()
    ax8.legend(lines1+lines2, labels1+labels2, fontsize=8)
    ax8.spines[['top']].set_visible(False)

    plt.savefig('outputs/module8_engagement_tracking.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("[PASS] Saved -> outputs/module8_engagement_tracking.png")
    return df

if __name__ == '__main__':
    run()