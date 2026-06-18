# modules/module10_predictive_analytics.py
# Run after module4_cleaning.py
# Output -> outputs/module10_predictive_analytics.png

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.inspection import permutation_importance

COLORS = ['#6366F1','#0EA5E9','#10B981','#F59E0B','#EF4444',
          '#8B5CF6','#EC4899','#14B8A6','#F97316','#64748B']
BG     = '#F9F9FF'

def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 10 - Predictive Analytics | {len(df)} rows")
    os.makedirs('outputs', exist_ok=True)

    # ── Feature engineering: create has_hashtag from 'hashtag' column ─
    # (your dataset has a single 'hashtag' text column, not 'hashtag_count')
    df['has_hashtag'] = df['hashtag'].notna().astype(int)

    # ── Prepare features ────────────────────────────────────────────
    features = ['platform','content_type','followers','reach','impressions',
                'likes','comments','shares','saves','has_hashtag',
                'influencer_score','roi_percent','sentiment_score',
                'click_through_rate','conversion_rate']
    target = 'engagement_rate'

    ml_df = df[features + [target]].dropna()

    # Encode categoricals
    le_plat = LabelEncoder()
    le_ct   = LabelEncoder()
    ml_df = ml_df.copy()
    ml_df['platform']     = le_plat.fit_transform(ml_df['platform'].astype(str))
    ml_df['content_type'] = le_ct.fit_transform(ml_df['content_type'].astype(str))

    X = ml_df[features]
    y = ml_df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42)

    # ── Train 3 models ───────────────────────────────────────────────
    models = {
        'Linear Regression'      : LinearRegression(),
        'Random Forest'          : RandomForestRegressor(n_estimators=100, random_state=42),
        'Gradient Boosting'      : GradientBoostingRegressor(n_estimators=100, random_state=42),
    }
    results = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        results[name] = {
            'model'  : model,
            'y_pred' : y_pred,
            'mae'    : round(mean_absolute_error(y_test, y_pred), 3),
            'r2'     : round(r2_score(y_test, y_pred), 3),
        }
        print(f"{name:25s} | MAE={results[name]['mae']:.3f} | R2={results[name]['r2']:.3f}")

    best_name  = max(results, key=lambda k: results[k]['r2'])
    best_model = results[best_name]['model']
    best_pred  = results[best_name]['y_pred']
    print(f"\nBest model: {best_name}")

    # ── Feature importance (Random Forest) ──────────────────────────
    rf = results['Random Forest']['model']
    imp = pd.Series(rf.feature_importances_, index=features).sort_values(ascending=False)

    # ── Monthly actual vs predicted trend ───────────────────────────
    test_idx = X_test.index
    monthly_actual = (df.loc[test_idx, ['post_date','engagement_rate']]
                        .dropna()
                        .groupby(df.loc[test_idx,'post_date'].dt.to_period('M'))
                        ['engagement_rate'].mean())
    monthly_pred   = (pd.Series(best_pred, index=test_idx)
                        .groupby(df.loc[test_idx,'post_date'].dt.to_period('M'))
                        .mean())

    # Align
    common = monthly_actual.index.intersection(monthly_pred.index)
    m_act  = monthly_actual[common]
    m_pred = monthly_pred[common]

    # ── Residuals ───────────────────────────────────────────────────
    residuals = y_test.values - best_pred

    # ════════════════════════════════════════════════════════════════
    # FIGURE  4 × 2 = 8 charts
    # ════════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(18, 24), facecolor=BG)
    fig.suptitle('Module 10 - Predictive Analytics (ML Models)',
                 fontsize=18, fontweight='bold', y=0.99, color='#1E1B4B')
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.55, wspace=0.38)

    # ── Chart 1: Model comparison - R2 bar ───────────────────────────
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(BG)
    names  = list(results.keys())
    r2s    = [results[n]['r2']  for n in names]
    maes   = [results[n]['mae'] for n in names]
    x = np.arange(len(names)); w = 0.35
    b1 = ax1.bar(x - w/2, r2s,  width=w, color=COLORS[0], label='R2 Score', alpha=0.9)
    b2 = ax1.bar(x + w/2, maes, width=w, color=COLORS[4], label='MAE',       alpha=0.9)
    ax1.bar_label(b1, fmt='%.3f', padding=2, fontsize=9)
    ax1.bar_label(b2, fmt='%.3f', padding=2, fontsize=9)
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, rotation=15, fontsize=9)
    ax1.set_title('Model Comparison - R2 vs MAE', fontweight='bold', fontsize=11)
    ax1.legend(fontsize=9); ax1.spines[['top','right']].set_visible(False)

    # ── Chart 2: Feature importance (horizontal bar) ─────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(BG)
    bars = ax2.barh(imp.index, imp.values,
                    color=COLORS[:len(imp)], edgecolor='white', height=0.65)
    ax2.bar_label(bars, fmt='%.3f', padding=3, fontsize=8)
    ax2.set_title('Feature Importance (Random Forest)',
                  fontweight='bold', fontsize=11)
    ax2.invert_yaxis()
    ax2.spines[['top','right']].set_visible(False)

    # ── Chart 3: Actual vs Predicted scatter ─────────────────────────
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor(BG)
    sample_idx = np.random.choice(len(y_test), min(500, len(y_test)), replace=False)
    ax3.scatter(y_test.values[sample_idx], best_pred[sample_idx],
                alpha=0.4, color=COLORS[1], s=18, edgecolors='none',
                label='Predictions')
    lims = [min(y_test.min(), best_pred.min()),
            max(y_test.max(), best_pred.max())]
    ax3.plot(lims, lims, color=COLORS[4], linewidth=1.8,
             linestyle='--', label='Perfect fit')
    ax3.set_title(f'Actual vs Predicted ({best_name})',
                  fontweight='bold', fontsize=11)
    ax3.set_xlabel('Actual Engagement Rate')
    ax3.set_ylabel('Predicted Engagement Rate')
    ax3.legend(fontsize=8); ax3.spines[['top','right']].set_visible(False)

    # ── Chart 4: Waterfall - feature importance delta (top 8) ────────
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor(BG)
    top8  = imp.head(8)
    mean_imp = top8.mean()
    deltas = (top8 - mean_imp).values
    labels = top8.index.tolist()
    running = 0; bottoms = []
    for v in deltas:
        bottoms.append(running if v >= 0 else running + v)
        running += v
    bar_colors = [COLORS[2] if v >= 0 else COLORS[4] for v in deltas]
    ax4.bar(labels, np.abs(deltas), bottom=bottoms,
            color=bar_colors, edgecolor='white', width=0.6)
    ax4.axhline(0, color='#888', linewidth=1, linestyle='--')
    for i, (b, v) in enumerate(zip(bottoms, deltas)):
        ax4.text(i, b + abs(v) + 0.0005, f'{v:+.4f}',
                 ha='center', fontsize=8, fontweight='bold',
                 color=COLORS[2] if v >= 0 else COLORS[4])
    ax4.set_title('Waterfall - Feature Importance vs Mean',
                  fontweight='bold', fontsize=11)
    ax4.tick_params(axis='x', rotation=30)
    pos_p = mpatches.Patch(color=COLORS[2], label='Above mean')
    neg_p = mpatches.Patch(color=COLORS[4], label='Below mean')
    ax4.legend(handles=[pos_p, neg_p], fontsize=8)
    ax4.spines[['top','right']].set_visible(False)

    # ── Chart 5: Line - Actual vs Predicted monthly trend ────────────
    ax5 = fig.add_subplot(gs[2, 0])
    ax5.set_facecolor(BG)
    x_idx = range(len(m_act))
    ax5.plot(x_idx, m_act.values,  color=COLORS[0], linewidth=2.2,
             marker='o', markersize=5, label='Actual')
    ax5.plot(x_idx, m_pred.values, color=COLORS[4], linewidth=2.2,
             marker='s', markersize=5, linestyle='--', label='Predicted')
    ax5.fill_between(x_idx, m_act.values, m_pred.values,
                     alpha=0.15, color=COLORS[3])
    xlabels = [str(p) for p in common]
    step = max(1, len(xlabels)//8)
    ax5.set_xticks(list(x_idx)[::step])
    ax5.set_xticklabels(xlabels[::step], rotation=35, fontsize=8)
    ax5.set_title('Line - Actual vs Predicted Engagement (Monthly)',
                  fontweight='bold', fontsize=11)
    ax5.set_ylabel('Avg Engagement Rate (%)')
    ax5.legend(fontsize=9); ax5.spines[['top','right']].set_visible(False)

    # ── Chart 6: Residual histogram ───────────────────────────────────
    ax6 = fig.add_subplot(gs[2, 1])
    ax6.set_facecolor(BG)
    ax6.hist(residuals, bins=40, color=COLORS[1], edgecolor='white', alpha=0.85)
    ax6.axvline(0, color=COLORS[4], linewidth=1.8, linestyle='--', label='Zero error')
    ax6.axvline(residuals.mean(), color=COLORS[2], linewidth=1.8,
                linestyle='-', label=f'Mean={residuals.mean():.2f}')
    ax6.set_title('Residual Distribution (Best Model)',
                  fontweight='bold', fontsize=11)
    ax6.set_xlabel('Residual (Actual − Predicted)')
    ax6.set_ylabel('Count')
    ax6.legend(fontsize=8); ax6.spines[['top','right']].set_visible(False)

    # ── Chart 7: Area - cumulative explained variance ────────────────
    ax7 = fig.add_subplot(gs[3, 0])
    ax7.set_facecolor(BG)
    sorted_imp = np.sort(rf.feature_importances_)[::-1]
    cumsum     = np.cumsum(sorted_imp)
    x_idx7     = range(1, len(cumsum)+1)
    ax7.fill_between(x_idx7, cumsum * 100, alpha=0.35, color=COLORS[5])
    ax7.plot(x_idx7, cumsum * 100, color=COLORS[5], linewidth=2.2, marker='o', markersize=5)
    ax7.axhline(80, color=COLORS[4], linewidth=1.5, linestyle='--', label='80% threshold')
    ax7.set_title('Area - Cumulative Feature Importance (%)',
                  fontweight='bold', fontsize=11)
    ax7.set_xlabel('Number of Features')
    ax7.set_ylabel('Cumulative Importance (%)')
    ax7.set_xticks(list(x_idx7))
    ax7.set_xticklabels([features[i] for i in np.argsort(rf.feature_importances_)[::-1]],
                        rotation=35, fontsize=7, ha='right')
    ax7.legend(fontsize=8); ax7.spines[['top','right']].set_visible(False)

    # ── Chart 8: Predicted engagement by platform (box-style bar) ────
    ax8 = fig.add_subplot(gs[3, 1])
    ax8.set_facecolor(BG)
    X_all = ml_df[features].copy()
    all_pred = rf.predict(X_all)
    ml_df2 = ml_df.copy()
    ml_df2['predicted'] = all_pred
    ml_df2['platform_label'] = le_plat.inverse_transform(ml_df2['platform'].astype(int))
    plat_pred = (ml_df2.groupby('platform_label')
                        .agg(actual=('engagement_rate','mean'),
                             predicted=('predicted','mean'))
                        .reset_index())
    x = np.arange(len(plat_pred)); w = 0.35
    b1 = ax8.bar(x - w/2, plat_pred['actual'],    width=w,
                 color=COLORS[0], label='Actual',    alpha=0.9)
    b2 = ax8.bar(x + w/2, plat_pred['predicted'],  width=w,
                 color=COLORS[2], label='Predicted', alpha=0.9)
    ax8.bar_label(b1, fmt='%.1f', padding=2, fontsize=8)
    ax8.bar_label(b2, fmt='%.1f', padding=2, fontsize=8)
    ax8.set_xticks(x)
    ax8.set_xticklabels(plat_pred['platform_label'], rotation=25, fontsize=9)
    ax8.set_title('Actual vs Predicted Engagement by Platform',
                  fontweight='bold', fontsize=11)
    ax8.legend(fontsize=9); ax8.spines[['top','right']].set_visible(False)

    plt.savefig('outputs/module10_predictive_analytics.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("[PASS] Saved -> outputs/module10_predictive_analytics.png")
    return df, results

if __name__ == '__main__':
    run()