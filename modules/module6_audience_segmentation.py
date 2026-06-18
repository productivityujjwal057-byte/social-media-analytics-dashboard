# modules/module6_audience_segmentation.py
# Run after module4_cleaning.py
# Output -> outputs/module6_audience_segmentation.png

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import os

COLORS  = ['#6366F1','#0EA5E9','#10B981','#F59E0B','#EF4444',
           '#8B5CF6','#EC4899','#14B8A6','#F97316','#64748B']
BG      = '#F8F9FF'
ACCENT  = '#6366F1'

def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 6 - Audience Segmentation | {len(df)} rows")
    os.makedirs('outputs', exist_ok=True)

    # ── F1: Age group ────────────────────────────────────────────────
    age = (df.groupby('age_group')
             .agg(users=('post_id','count'),
                  avg_eng=('engagement_rate','mean'),
                  avg_reach=('reach','mean'))
             .round(2).reset_index()
             .sort_values('users', ascending=False))

    # ── F2: Gender split ─────────────────────────────────────────────
    gender = df['gender'].value_counts().reset_index()
    gender.columns = ['gender','count']
    gender = gender[gender['gender'] != 'Unknown']

    # ── F3: Location top 10 ──────────────────────────────────────────
    loc = (df[df['location'] != 'Unknown']
             .groupby('location')
             .agg(posts=('post_id','count'),
                  avg_eng=('engagement_rate','mean'))
             .reset_index().sort_values('posts', ascending=False).head(10))

    # ── F4: Interest category ────────────────────────────────────────
    interest = (df[df['interest_category'] != 'Unknown']
                  .groupby('interest_category')
                  .agg(posts=('post_id','count'),
                       avg_eng=('engagement_rate','mean'))
                  .reset_index().sort_values('avg_eng', ascending=False))

    # ── F5: Age × Platform heatmap data ─────────────────────────────
    heat = df.groupby(['age_group','platform'])['engagement_rate'].mean().unstack(fill_value=0)

    # ── F6: Follower growth by age (waterfall-style) ─────────────────
    age_growth = (df.groupby('age_group')['follower_growth_pct']
                    .mean().reset_index()
                    .sort_values('follower_growth_pct', ascending=False))

    # ── F7: Gender × Engagement line comparison ──────────────────────
    gender_month = (df[df['gender'].isin(['Male','Female'])]
                      .groupby([df['post_date'].dt.to_period('M'), 'gender'])
                      ['engagement_rate'].mean().unstack(fill_value=0)
                      .reset_index())
    gender_month['post_date'] = gender_month['post_date'].astype(str)

    # ── F8: Active audience (post_status=Published, top locations) ───
    active = (df[df['post_status']=='Published']
                .groupby('location')['engagement_rate']
                .mean().reset_index()
                .sort_values('engagement_rate', ascending=False)
                .head(8))

    print(f"Age groups   : {age['age_group'].tolist()}")
    print(f"Genders      : {gender['gender'].tolist()}")
    print(f"Top location : {loc['location'].iloc[0]} ({loc['posts'].iloc[0]} posts)")
    print(f"Top interest : {interest['interest_category'].iloc[0]}")

    # ════════════════════════════════════════════════════════════════
    # FIGURE  4 × 2 = 8 charts
    # ════════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(18, 24), facecolor=BG)
    fig.suptitle('Module 6 - Audience Segmentation Analytics',
                 fontsize=18, fontweight='bold', y=0.99, color='#1E1B4B')
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.55, wspace=0.38)

    # ── Chart 1: Age group bar (grouped: posts + avg_eng) ────────────
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(BG)
    x = np.arange(len(age))
    w = 0.38
    b1 = ax1.bar(x - w/2, age['users'],    width=w, color=COLORS[0], label='Posts',       alpha=0.9)
    b2 = ax1.bar(x + w/2, age['avg_eng'],  width=w, color=COLORS[1], label='Avg Eng %',   alpha=0.9)
    ax1.set_xticks(x); ax1.set_xticklabels(age['age_group'], fontsize=9)
    ax1.bar_label(b1, fmt='%d',   padding=2, fontsize=8)
    ax1.bar_label(b2, fmt='%.1f', padding=2, fontsize=8)
    ax1.set_title('Age Group - Posts vs Avg Engagement', fontweight='bold', fontsize=11)
    ax1.legend(fontsize=8); ax1.spines[['top','right']].set_visible(False)

    # ── Chart 2: Gender donut ─────────────────────────────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(BG)
    wedges, texts, autotexts = ax2.pie(
        gender['count'], labels=gender['gender'],
        autopct='%1.1f%%', colors=COLORS[:len(gender)],
        startangle=140, pctdistance=0.78,
        wedgeprops=dict(width=0.55, edgecolor='white', linewidth=2))
    [t.set_fontsize(10) for t in texts]
    [t.set_fontsize(9)  for t in autotexts]
    ax2.set_title('Gender Distribution (Donut)', fontweight='bold', fontsize=11)

    # ── Chart 3: Location horizontal bar ─────────────────────────────
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor(BG)
    bars = ax3.barh(loc['location'], loc['posts'],
                   color=COLORS[:len(loc)], edgecolor='white', height=0.6)
    ax3.bar_label(bars, padding=4, fontsize=8)
    ax3.set_title('Top 10 Locations by Post Volume', fontweight='bold', fontsize=11)
    ax3.invert_yaxis()
    ax3.spines[['top','right']].set_visible(False)

    # ── Chart 4: Interest category - horizontal bar (sorted by eng) ──
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor(BG)
    bars = ax4.barh(interest['interest_category'], interest['avg_eng'],
                   color=COLORS[2], edgecolor='white', height=0.6)
    ax4.bar_label(bars, fmt='%.1f%%', padding=4, fontsize=8)
    ax4.set_title('Interest Category - Avg Engagement Rate', fontweight='bold', fontsize=11)
    ax4.invert_yaxis()
    ax4.spines[['top','right']].set_visible(False)

    # ── Chart 5: Heatmap - Age × Platform ────────────────────────────
    ax5 = fig.add_subplot(gs[2, 0])
    ax5.set_facecolor(BG)
    im = ax5.imshow(heat.values, cmap='YlOrRd', aspect='auto')
    ax5.set_xticks(range(len(heat.columns)))
    ax5.set_xticklabels(heat.columns, rotation=30, ha='right', fontsize=9)
    ax5.set_yticks(range(len(heat.index)))
    ax5.set_yticklabels(heat.index, fontsize=9)
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            val = heat.values[i, j]
            ax5.text(j, i, f'{val:.1f}', ha='center', va='center',
                     fontsize=8, color='black' if val < heat.values.max()*0.7 else 'white')
    fig.colorbar(im, ax=ax5, shrink=0.85, label='Avg Engagement %')
    ax5.set_title('Heatmap - Age Group × Platform Engagement', fontweight='bold', fontsize=11)

    # ── Chart 6: WATERFALL - Follower growth by age ───────────────────
    ax6 = fig.add_subplot(gs[2, 1])
    ax6.set_facecolor(BG)
    vals   = age_growth['follower_growth_pct'].values
    labels = age_growth['age_group'].values
    running = 0
    bottoms = []
    for v in vals:
        bottoms.append(running if v >= 0 else running + v)
        running += v
    bar_colors = [COLORS[2] if v >= 0 else COLORS[4] for v in vals]
    bars = ax6.bar(labels, np.abs(vals), bottom=bottoms,
                   color=bar_colors, edgecolor='white', width=0.55)
    ax6.axhline(0, color='#888', linewidth=0.8, linestyle='--')
    for bar, v in zip(bars, vals):
        ax6.text(bar.get_x() + bar.get_width()/2,
                 bar.get_y() + bar.get_height() + 0.3,
                 f'{v:+.1f}%', ha='center', fontsize=9, fontweight='bold',
                 color=COLORS[2] if v >= 0 else COLORS[4])
    ax6.set_title('Waterfall - Follower Growth % by Age Group',
                  fontweight='bold', fontsize=11)
    ax6.set_ylabel('Follower Growth %')
    pos_patch = mpatches.Patch(color=COLORS[2], label='Positive')
    neg_patch = mpatches.Patch(color=COLORS[4], label='Negative')
    ax6.legend(handles=[pos_patch, neg_patch], fontsize=8)
    ax6.spines[['top','right']].set_visible(False)

    # ── Chart 7: LINE - Male vs Female engagement over time ──────────
    ax7 = fig.add_subplot(gs[3, 0])
    ax7.set_facecolor(BG)
    months = gender_month['post_date'].tolist()
    x_idx  = range(len(months))
    if 'Male' in gender_month.columns:
        ax7.plot(x_idx, gender_month['Male'],   color=COLORS[0], linewidth=2.2,
                 marker='o', markersize=4, label='Male')
        ax7.fill_between(x_idx, gender_month['Male'],   alpha=0.12, color=COLORS[0])
    if 'Female' in gender_month.columns:
        ax7.plot(x_idx, gender_month['Female'], color=COLORS[6], linewidth=2.2,
                 marker='s', markersize=4, label='Female')
        ax7.fill_between(x_idx, gender_month['Female'], alpha=0.12, color=COLORS[6])
    step = max(1, len(months)//8)
    ax7.set_xticks(list(x_idx)[::step])
    ax7.set_xticklabels(months[::step], rotation=35, fontsize=8)
    ax7.set_title('Line - Male vs Female Engagement Over Time',
                  fontweight='bold', fontsize=11)
    ax7.set_ylabel('Avg Engagement Rate (%)')
    ax7.legend(fontsize=9)
    ax7.spines[['top','right']].set_visible(False)

    # ── Chart 8: Lollipop - Active audience engagement by location ───
    ax8 = fig.add_subplot(gs[3, 1])
    ax8.set_facecolor(BG)
    y_pos = range(len(active))
    ax8.hlines(y_pos, 0, active['engagement_rate'],
               color='#CBD5E1', linewidth=2, zorder=1)
    ax8.scatter(active['engagement_rate'], list(y_pos),
                color=COLORS[3], s=80, zorder=2)
    for i, (val, loc_name) in enumerate(zip(active['engagement_rate'],
                                            active['location'])):
        ax8.text(val + 0.2, i, f'{val:.1f}%', va='center', fontsize=9)
    ax8.set_yticks(list(y_pos))
    ax8.set_yticklabels(active['location'], fontsize=9)
    ax8.set_title('Lollipop - Active Audience Engagement by City',
                  fontweight='bold', fontsize=11)
    ax8.set_xlabel('Avg Engagement Rate (%)')
    ax8.spines[['top','right']].set_visible(False)

    plt.savefig('outputs/module6_audience_segmentation.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("[PASS] Saved -> outputs/module6_audience_segmentation.png")
    return df

if __name__ == '__main__':
    run()