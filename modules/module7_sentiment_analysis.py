# modules/module7_sentiment_analysis.py
# Run after module4_cleaning.py
# Output -> outputs/module7_sentiment_analysis.png

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
import os

COLORS = ['#10B981','#F59E0B','#EF4444','#6366F1','#0EA5E9',
          '#8B5CF6','#EC4899','#14B8A6','#F97316','#64748B']
BG     = '#F8FFF9'

def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 7 - Sentiment Analysis | {len(df)} rows")
    os.makedirs('outputs', exist_ok=True)

    # ── F1: Overall sentiment counts ────────────────────────────────
    sent = df['sentiment'].value_counts().reset_index()
    sent.columns = ['sentiment','count']
    order = ['Positive','Neutral','Negative']
    sent['sentiment'] = pd.Categorical(sent['sentiment'], categories=order, ordered=True)
    sent = sent.sort_values('sentiment')

    # ── F2: Sentiment by platform ────────────────────────────────────
    plat_sent = (df.groupby(['platform','sentiment'])['post_id']
                   .count().unstack(fill_value=0).reset_index())
    for col in order:
        if col not in plat_sent.columns:
            plat_sent[col] = 0

    # ── F3: Sentiment score distribution (by category) ───────────────
    score_pos = df[df['sentiment']=='Positive']['sentiment_score'].dropna()
    score_neu = df[df['sentiment']=='Neutral' ]['sentiment_score'].dropna()
    score_neg = df[df['sentiment']=='Negative']['sentiment_score'].dropna()

    # ── F4: Monthly sentiment trend ──────────────────────────────────
    monthly = (df.groupby([df['post_date'].dt.to_period('M'), 'sentiment'])
                 ['post_id'].count().unstack(fill_value=0).reset_index())
    monthly['post_date'] = monthly['post_date'].astype(str)
    for col in order:
        if col not in monthly.columns:
            monthly[col] = 0

    # ── F5: Sentiment × Content type ────────────────────────────────
    ct_sent = (df.groupby(['content_type','sentiment'])['post_id']
                 .count().unstack(fill_value=0)
                 .assign(total=lambda x: x.sum(axis=1)))
    for col in order:
        if col not in ct_sent.columns:
            ct_sent[col] = 0
    ct_sent = ct_sent.sort_values('total', ascending=False).head(8)

    # ── F6: Avg engagement by sentiment ─────────────────────────────
    sent_eng = (df.groupby('sentiment')
                  .agg(avg_eng=('engagement_rate','mean'),
                       avg_reach=('reach','mean'),
                       avg_roi=('roi_percent','mean'))
                  .round(2).reset_index())

    # ── F7: Sentiment score waterfall by platform ────────────────────
    plat_score = (df.groupby('platform')['sentiment_score']
                    .mean().reset_index()
                    .sort_values('sentiment_score', ascending=False))

    # ── F8: Top positive / negative comments (word count proxy) ─────
    df['comment_len'] = df['comment_text'].fillna('').str.len()
    top_pos = df[df['sentiment']=='Positive'].nlargest(5,'sentiment_score')[
        ['platform','sentiment_score','comment_text']]
    top_neg = df[df['sentiment']=='Negative'].nsmallest(5,'sentiment_score')[
        ['platform','sentiment_score','comment_text']]
    print("\nTop Positive comments:")
    print(top_pos.to_string(index=False))
    print("\nTop Negative comments:")
    print(top_neg.to_string(index=False))

    # ════════════════════════════════════════════════════════════════
    # FIGURE  4 × 2 = 8 charts
    # ════════════════════════════════════════════════════════════════
    SENT_COLORS = {'Positive': COLORS[0], 'Neutral': COLORS[1], 'Negative': COLORS[2]}

    fig = plt.figure(figsize=(18, 24), facecolor=BG)
    fig.suptitle('Module 7 - Sentiment Analysis Engine',
                 fontsize=18, fontweight='bold', y=0.99, color='#052E16')
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.55, wspace=0.38)

    # ── Chart 1: Donut - overall sentiment ───────────────────────────
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(BG)
    pie_colors = [SENT_COLORS[s] for s in sent['sentiment']]
    wedges, texts, autotexts = ax1.pie(
        sent['count'], labels=sent['sentiment'],
        autopct='%1.1f%%', colors=pie_colors,
        startangle=120, pctdistance=0.78,
        wedgeprops=dict(width=0.55, edgecolor='white', linewidth=2))
    [t.set_fontsize(11) for t in texts]
    [t.set_fontsize(9)  for t in autotexts]
    for i, (cnt, s) in enumerate(zip(sent['count'], sent['sentiment'])):
        texts[i].set_text(f"{s}\n({cnt:,})")
    ax1.set_title('Overall Sentiment Distribution', fontweight='bold', fontsize=11)

    # ── Chart 2: Stacked bar - sentiment by platform ─────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(BG)
    x = np.arange(len(plat_sent))
    bottom = np.zeros(len(plat_sent))
    for col in order:
        if col in plat_sent.columns:
            bars = ax2.bar(x, plat_sent[col], bottom=bottom,
                           color=SENT_COLORS[col], label=col,
                           edgecolor='white', linewidth=0.5)
            bottom += plat_sent[col].values
    ax2.set_xticks(x)
    ax2.set_xticklabels(plat_sent['platform'], rotation=30, fontsize=9)
    ax2.set_title('Stacked Bar - Sentiment by Platform', fontweight='bold', fontsize=11)
    ax2.legend(fontsize=9); ax2.spines[['top','right']].set_visible(False)

    # ── Chart 3: KDE - Sentiment score distribution ──────────────────
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor(BG)
    bins = np.linspace(-1, 1, 40)
    for scores, label, color in [(score_pos,'Positive',COLORS[0]),
                                  (score_neu,'Neutral', COLORS[1]),
                                  (score_neg,'Negative',COLORS[2])]:
        if len(scores):
            ax3.hist(scores, bins=bins, alpha=0.55, color=color,
                     label=f'{label} (n={len(scores):,})', edgecolor='white')
    ax3.axvline(0, color='#888', linestyle='--', linewidth=1)
    ax3.set_title('Histogram - Sentiment Score Distribution',
                  fontweight='bold', fontsize=11)
    ax3.set_xlabel('Sentiment Score (-1 -> 1)')
    ax3.set_ylabel('Count')
    ax3.legend(fontsize=8); ax3.spines[['top','right']].set_visible(False)

    # ── Chart 4: Area - monthly sentiment trend ───────────────────────
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor(BG)
    x_idx = range(len(monthly))
    for col in order:
        if col in monthly.columns:
            ax4.fill_between(x_idx, monthly[col],
                             alpha=0.45, color=SENT_COLORS[col], label=col)
            ax4.plot(x_idx, monthly[col],
                     color=SENT_COLORS[col], linewidth=1.8)
    step = max(1, len(monthly)//8)
    ax4.set_xticks(list(x_idx)[::step])
    ax4.set_xticklabels(monthly['post_date'].tolist()[::step],
                        rotation=35, fontsize=8)
    ax4.set_title('Area Chart - Monthly Sentiment Trend',
                  fontweight='bold', fontsize=11)
    ax4.set_ylabel('Post Count')
    ax4.legend(fontsize=9); ax4.spines[['top','right']].set_visible(False)

    # ── Chart 5: 100% stacked bar - sentiment % by content type ─────
    ax5 = fig.add_subplot(gs[2, 0])
    ax5.set_facecolor(BG)
    totals = ct_sent[order].sum(axis=1)
    bot = np.zeros(len(ct_sent))
    for col in order:
        pct = (ct_sent[col] / totals * 100).values
        ax5.barh(ct_sent.index, pct, left=bot,
                 color=SENT_COLORS[col], label=col,
                 edgecolor='white', height=0.6)
        bot += pct
    ax5.set_xlim(0, 100)
    ax5.set_title('100% Stacked - Sentiment by Content Type',
                  fontweight='bold', fontsize=11)
    ax5.set_xlabel('Percentage (%)')
    ax5.legend(fontsize=9, loc='lower right')
    ax5.spines[['top','right']].set_visible(False)

    # ── Chart 6: Grouped bar - sentiment vs engagement/ROI ───────────
    ax6 = fig.add_subplot(gs[2, 1])
    ax6.set_facecolor(BG)
    x = np.arange(len(sent_eng)); w = 0.28
    b1 = ax6.bar(x - w, sent_eng['avg_eng'], width=w,
                 color=COLORS[3], label='Avg Engagement %', alpha=0.9)
    b2 = ax6.bar(x,     sent_eng['avg_roi'], width=w,
                 color=COLORS[4], label='Avg ROI %', alpha=0.9)
    ax6.bar_label(b1, fmt='%.1f', padding=2, fontsize=8)
    ax6.bar_label(b2, fmt='%.1f', padding=2, fontsize=8)
    ax6.set_xticks(x)
    ax6.set_xticklabels(sent_eng['sentiment'], fontsize=10)
    ax6.set_title('Sentiment vs Avg Engagement & ROI',
                  fontweight='bold', fontsize=11)
    ax6.legend(fontsize=9); ax6.spines[['top','right']].set_visible(False)

    # ── Chart 7: WATERFALL - avg sentiment score by platform ─────────
    ax7 = fig.add_subplot(gs[3, 0])
    ax7.set_facecolor(BG)
    vals   = plat_score['sentiment_score'].values
    labels = plat_score['platform'].values
    running = 0
    bottoms = []
    for v in vals:
        bottoms.append(running if v >= 0 else running + v)
        running += v
    bar_colors = [COLORS[0] if v >= 0 else COLORS[2] for v in vals]
    bars = ax7.bar(labels, np.abs(vals), bottom=bottoms,
                   color=bar_colors, edgecolor='white', width=0.55)
    ax7.axhline(0, color='#888', linewidth=0.8, linestyle='--')
    for bar, v in zip(bars, vals):
        ax7.text(bar.get_x() + bar.get_width()/2,
                 bar.get_y() + bar.get_height() + 0.005,
                 f'{v:+.3f}', ha='center', fontsize=9, fontweight='bold',
                 color=COLORS[0] if v >= 0 else COLORS[2])
    ax7.set_title('Waterfall - Avg Sentiment Score by Platform',
                  fontweight='bold', fontsize=11)
    ax7.set_ylabel('Avg Sentiment Score')
    ax7.tick_params(axis='x', rotation=20)
    pos_p = mpatches.Patch(color=COLORS[0], label='Positive')
    neg_p = mpatches.Patch(color=COLORS[2], label='Negative')
    ax7.legend(handles=[pos_p, neg_p], fontsize=8)
    ax7.spines[['top','right']].set_visible(False)

    # ── Chart 8: Scatter - sentiment score vs engagement rate ────────
    ax8 = fig.add_subplot(gs[3, 1])
    ax8.set_facecolor(BG)
    sample = df.dropna(subset=['sentiment_score','engagement_rate']).sample(
        min(600, len(df)), random_state=42)
    sc_colors = sample['sentiment'].map(SENT_COLORS).fillna('#64748B')
    ax8.scatter(sample['sentiment_score'], sample['engagement_rate'],
                c=sc_colors, alpha=0.45, s=18, edgecolors='none')
    # trend line
    z = np.polyfit(sample['sentiment_score'], sample['engagement_rate'], 1)
    p = np.poly1d(z)
    xs = np.linspace(sample['sentiment_score'].min(),
                     sample['sentiment_score'].max(), 100)
    ax8.plot(xs, p(xs), color='#1E1B4B', linewidth=1.8, linestyle='--', label='Trend')
    ax8.set_title('Scatter - Sentiment Score vs Engagement Rate',
                  fontweight='bold', fontsize=11)
    ax8.set_xlabel('Sentiment Score'); ax8.set_ylabel('Engagement Rate (%)')
    handles = [mpatches.Patch(color=SENT_COLORS[s], label=s) for s in order]
    ax8.legend(handles=handles, fontsize=8)
    ax8.spines[['top','right']].set_visible(False)

    plt.savefig('outputs/module7_sentiment_analysis.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("[PASS] Saved -> outputs/module7_sentiment_analysis.png")
    return df

if __name__ == '__main__':
    run()