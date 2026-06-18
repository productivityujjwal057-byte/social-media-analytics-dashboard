# modules/module9_influencer_analytics.py
# Run after module4_cleaning.py
# Output -> outputs/module9_influencer_analytics.png

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import os

COLORS = ['#8B5CF6','#6366F1','#0EA5E9','#10B981','#F59E0B',
          '#EF4444','#EC4899','#14B8A6','#F97316','#64748B']
BG     = '#FDF8FF'

def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 9 - Influencer Analytics | {len(df)} rows")
    os.makedirs('outputs', exist_ok=True)

    # ── F1: Influencer overall stats ────────────────────────────────
    inf = (df.groupby('influencer')
             .agg(total_posts    = ('post_id','count'),
                  avg_eng        = ('engagement_rate','mean'),
                  avg_reach      = ('reach','mean'),
                  avg_roi        = ('roi_percent','mean'),
                  avg_inf_score  = ('influencer_score','mean'),
                  total_likes    = ('likes','sum'),
                  avg_ctr        = ('click_through_rate','mean'))
             .round(2).reset_index()
             .sort_values('avg_eng', ascending=False))

    top10_eng  = inf.head(10)
    top10_roi  = inf.sort_values('avg_roi', ascending=False).head(10)
    top10_score= inf.sort_values('avg_inf_score', ascending=False).head(10)

    # ── F2: Influencer × Platform heatmap ───────────────────────────
    heat = (df.groupby(['influencer','platform'])['engagement_rate']
              .mean().unstack(fill_value=0).round(1))

    # ── F3: Monthly influencer engagement trend (top 4) ──────────────
    top4 = inf.head(4)['influencer'].tolist()
    monthly_inf = (df[df['influencer'].isin(top4)]
                     .groupby([df['post_date'].dt.to_period('M'), 'influencer'])
                     ['engagement_rate'].mean()
                     .unstack(fill_value=0).reset_index())
    monthly_inf['post_date'] = monthly_inf['post_date'].astype(str)

    # ── F4: Influencer score vs ROI scatter ──────────────────────────
    scatter_df = df.dropna(subset=['influencer_score','roi_percent'])

    # ── F5: Waterfall - ROI delta vs platform average ────────────────
    plat_avg_roi = df['roi_percent'].mean()
    inf_roi_delta = (df.groupby('influencer')['roi_percent']
                       .mean().reset_index())
    inf_roi_delta['delta'] = inf_roi_delta['roi_percent'] - plat_avg_roi
    inf_roi_delta = inf_roi_delta.sort_values('delta', ascending=False).head(10)

    # ── F6: Content type preference per influencer (stacked) ─────────
    top5_inf = inf.head(5)['influencer'].tolist()
    ct_inf = (df[df['influencer'].isin(top5_inf)]
                .groupby(['influencer','content_type'])['post_id']
                .count().unstack(fill_value=0))

    # ── F7: Influencer tier by score ────────────────────────────────
    df['inf_tier'] = pd.cut(df['influencer_score'].clip(lower=0),
                            bins=[0,30,60,80,100],
                            labels=['Nano','Micro','Macro','Mega'])
    tier_counts = df['inf_tier'].value_counts().reset_index()
    tier_counts.columns = ['tier','count']

    # ── F8: Avg ROI by campaign + influencer (top 6 influencers) ─────
    top6 = inf.head(6)['influencer'].tolist()
    camp_inf = (df[df['influencer'].isin(top6)]
                  .groupby(['campaign','influencer'])['roi_percent']
                  .mean().unstack(fill_value=0).round(1))

    print(f"Total influencers : {len(inf)}")
    print(f"Best by engagement: {top10_eng.iloc[0]['influencer']} "
          f"({top10_eng.iloc[0]['avg_eng']:.1f}%)")
    print(f"Best by ROI       : {top10_roi.iloc[0]['influencer']} "
          f"({top10_roi.iloc[0]['avg_roi']:.1f}%)")

    # ════════════════════════════════════════════════════════════════
    # FIGURE  4 × 2 = 8 charts
    # ════════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(18, 26), facecolor=BG)
    fig.suptitle('Module 9 - Influencer Analytics Dashboard',
                 fontsize=18, fontweight='bold', y=0.99, color='#2E1065')
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.58, wspace=0.38)

    # ── Chart 1: Lollipop - Top 10 influencers by avg engagement ─────
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(BG)
    y_pos = range(len(top10_eng))
    ax1.hlines(y_pos, 0, top10_eng['avg_eng'],
               color='#E2E8F0', linewidth=2.5, zorder=1)
    ax1.scatter(top10_eng['avg_eng'], list(y_pos),
                color=COLORS[0], s=90, zorder=2)
    for i, (v, name) in enumerate(zip(top10_eng['avg_eng'],
                                      top10_eng['influencer'])):
        ax1.text(v + 0.2, i, f'{v:.1f}%', va='center', fontsize=8.5)
    ax1.set_yticks(list(y_pos))
    ax1.set_yticklabels(top10_eng['influencer'], fontsize=9)
    ax1.set_title('Lollipop - Top 10 by Avg Engagement',
                  fontweight='bold', fontsize=11)
    ax1.set_xlabel('Avg Engagement Rate (%)')
    ax1.spines[['top','right']].set_visible(False)

    # ── Chart 2: Horizontal bar - Top 10 by avg ROI ──────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(BG)
    bars = ax2.barh(top10_roi['influencer'], top10_roi['avg_roi'],
                    color=COLORS[1:len(top10_roi)+1],
                    edgecolor='white', height=0.6)
    ax2.bar_label(bars, fmt='%.1f%%', padding=4, fontsize=8)
    ax2.set_title('Top 10 Influencers by Avg ROI',
                  fontweight='bold', fontsize=11)
    ax2.invert_yaxis()
    ax2.set_xlabel('Avg ROI (%)')
    ax2.spines[['top','right']].set_visible(False)

    # ── Chart 3: Heatmap - Influencer × Platform engagement ──────────
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor(BG)
    im = ax3.imshow(heat.values, cmap='Purples', aspect='auto')
    ax3.set_xticks(range(len(heat.columns)))
    ax3.set_xticklabels(heat.columns, rotation=30, ha='right', fontsize=9)
    ax3.set_yticks(range(len(heat.index)))
    ax3.set_yticklabels(heat.index, fontsize=8)
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            val = heat.values[i, j]
            ax3.text(j, i, f'{val:.0f}', ha='center', va='center',
                     fontsize=7.5,
                     color='white' if val > heat.values.max()*0.65 else 'black')
    fig.colorbar(im, ax=ax3, shrink=0.85, label='Avg Engagement %')
    ax3.set_title('Heatmap - Influencer × Platform Engagement',
                  fontweight='bold', fontsize=11)

    # ── Chart 4: Multi-line - Top 4 influencer engagement over time ──
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor(BG)
    x_idx = range(len(monthly_inf))
    for i, inf_name in enumerate(top4):
        if inf_name in monthly_inf.columns:
            ax4.plot(x_idx, monthly_inf[inf_name],
                     color=COLORS[i], linewidth=2, marker='o',
                     markersize=4, label=inf_name)
            ax4.fill_between(x_idx, monthly_inf[inf_name],
                             alpha=0.08, color=COLORS[i])
    step = max(1, len(monthly_inf)//8)
    ax4.set_xticks(list(x_idx)[::step])
    ax4.set_xticklabels(monthly_inf['post_date'].tolist()[::step],
                        rotation=35, fontsize=8)
    ax4.set_title('Multi-Line - Top 4 Influencers Engagement Trend',
                  fontweight='bold', fontsize=11)
    ax4.set_ylabel('Avg Engagement Rate (%)')
    ax4.legend(fontsize=8); ax4.spines[['top','right']].set_visible(False)

    # ── Chart 5: WATERFALL - ROI delta vs platform avg (top 10) ─────
    ax5 = fig.add_subplot(gs[2, 0])
    ax5.set_facecolor(BG)
    vals   = inf_roi_delta['delta'].values
    labels = inf_roi_delta['influencer'].values
    running = 0
    bottoms = []
    for v in vals:
        bottoms.append(running if v >= 0 else running + v)
        running += v
    bar_colors = [COLORS[3] if v >= 0 else COLORS[5] for v in vals]
    ax5.bar(labels, np.abs(vals), bottom=bottoms,
            color=bar_colors, edgecolor='white', width=0.55)
    ax5.axhline(0, color='#888', linewidth=1, linestyle='--')
    for i, (b, v) in enumerate(zip(bottoms, vals)):
        ax5.text(i, b + abs(v) + 0.5, f'{v:+.0f}',
                 ha='center', fontsize=8.5, fontweight='bold',
                 color=COLORS[3] if v >= 0 else COLORS[5])
    ax5.set_title('Waterfall - Influencer ROI Delta vs Platform Avg',
                  fontweight='bold', fontsize=11)
    ax5.set_ylabel('Δ ROI (%)')
    ax5.tick_params(axis='x', rotation=30)
    pos_p = mpatches.Patch(color=COLORS[3], label='Above avg')
    neg_p = mpatches.Patch(color=COLORS[5], label='Below avg')
    ax5.legend(handles=[pos_p, neg_p], fontsize=8)
    ax5.spines[['top','right']].set_visible(False)

    # ── Chart 6: Stacked bar - content type per top 5 influencer ─────
    ax6 = fig.add_subplot(gs[2, 1])
    ax6.set_facecolor(BG)
    x = np.arange(len(ct_inf)); w = 0.65
    bottom = np.zeros(len(ct_inf))
    for i, col in enumerate(ct_inf.columns):
        bars = ax6.bar(x, ct_inf[col], bottom=bottom, width=w,
                       color=COLORS[i % len(COLORS)], label=col,
                       edgecolor='white', linewidth=0.5)
        bottom += ct_inf[col].values
    ax6.set_xticks(x)
    ax6.set_xticklabels(ct_inf.index, rotation=20, fontsize=9)
    ax6.set_title('Stacked Bar - Content Type Mix (Top 5 Influencers)',
                  fontweight='bold', fontsize=11)
    ax6.set_ylabel('Post Count')
    ax6.legend(fontsize=7, loc='upper right', ncol=2)
    ax6.spines[['top','right']].set_visible(False)

    # ── Chart 7: Scatter - Influencer Score vs ROI ───────────────────
    ax7 = fig.add_subplot(gs[3, 0])
    ax7.set_facecolor(BG)
    sample = scatter_df.sample(min(500, len(scatter_df)), random_state=42)
    ax7.scatter(sample['influencer_score'], sample['roi_percent'],
                c=sample['engagement_rate'], cmap='plasma',
                alpha=0.45, s=20, edgecolors='none')
    sc = ax7.scatter([], [], c=[], cmap='plasma')
    fig.colorbar(sc, ax=ax7, shrink=0.85, label='Engagement Rate %')
    z = np.polyfit(sample['influencer_score'], sample['roi_percent'], 1)
    p = np.poly1d(z)
    xs = np.linspace(sample['influencer_score'].min(),
                     sample['influencer_score'].max(), 100)
    ax7.plot(xs, p(xs), color=COLORS[5], linewidth=2,
             linestyle='--', label='Trend')
    ax7.set_title('Scatter - Influencer Score vs ROI (color=Engagement)',
                  fontweight='bold', fontsize=11)
    ax7.set_xlabel('Influencer Score'); ax7.set_ylabel('ROI (%)')
    ax7.legend(fontsize=8); ax7.spines[['top','right']].set_visible(False)

    # ── Chart 8: Donut - Influencer tier distribution ────────────────
    ax8 = fig.add_subplot(gs[3, 1])
    ax8.set_facecolor(BG)
    valid_tiers = tier_counts.dropna()
    wedges, texts, autos = ax8.pie(
        valid_tiers['count'], labels=valid_tiers['tier'],
        autopct='%1.1f%%', colors=COLORS[:len(valid_tiers)],
        startangle=130, pctdistance=0.75,
        wedgeprops=dict(width=0.55, edgecolor='white', linewidth=2))
    [t.set_fontsize(11) for t in texts]
    [t.set_fontsize(9)  for t in autos]
    centre = plt.Circle((0,0), 0.35, fc=BG)
    ax8.add_patch(centre)
    ax8.text(0, 0, 'Tier\nSplit', ha='center', va='center',
             fontsize=10, fontweight='bold', color='#2E1065')
    ax8.set_title('Influencer Tier Distribution\n(Nano/Micro/Macro/Mega)',
                  fontweight='bold', fontsize=11)

    plt.savefig('outputs/module9_influencer_analytics.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("[PASS] Saved -> outputs/module9_influencer_analytics.png")
    return df

if __name__ == '__main__':
    run()