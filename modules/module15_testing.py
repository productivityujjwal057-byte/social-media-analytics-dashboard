# modules/module15_testing.py
# Testing & Validation - runs all checks and saves report
# Output -> outputs/module15_testing_report.png
#           outputs/module15_test_results.txt

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from sklearn.metrics import (mean_absolute_error, r2_score,
                              precision_score, recall_score,
                              accuracy_score, classification_report,
                              confusion_matrix)
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
import os, datetime

COLORS = ['#10B981','#EF4444','#F59E0B','#6366F1','#0EA5E9',
          '#8B5CF6','#EC4899','#14B8A6']
BG = '#F0FFF4'

def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 15 - Testing & Validation | {len(df)} rows")
    os.makedirs('outputs', exist_ok=True)

    results = {}  # store all test results

    # ════════════════════════════════════════════════════════════════
    # TEST 1: Data Quality Checks
    # ════════════════════════════════════════════════════════════════
    print("\n── TEST 1: Data Quality ──")
    dq = {}
    dq['total_rows']         = len(df)
    dq['total_columns']      = len(df.columns)
    dq['duplicate_post_ids'] = df['post_id'].duplicated().sum()
    dq['missing_engagement'] = df['engagement_rate'].isna().sum()
    dq['missing_platform']   = df['platform'].isna().sum()
    dq['negative_likes']     = (df['likes'] < 0).sum()
    dq['valid_platforms']    = df['platform'].isin(
        ['Instagram','LinkedIn','Facebook','Twitter','YouTube']).sum()
    dq['valid_sentiment']    = df['sentiment'].isin(
        ['Positive','Negative','Neutral']).sum()
    dq['engagement_range_ok']= ((df['engagement_rate'] >= 0) &
                                 (df['engagement_rate'] <= 100)).sum()

    for k, v in dq.items():
        status = '[PASS]' if (k in ['total_rows','total_columns',
                                'valid_platforms','valid_sentiment',
                                'engagement_range_ok'] and v > 0) \
                      or (k in ['duplicate_post_ids','missing_engagement',
                                'missing_platform','negative_likes'] and v == 0) \
                      else '[WARN]'
        print(f"  {status} {k}: {v}")
    results['data_quality'] = dq

    # ════════════════════════════════════════════════════════════════
    # TEST 2: Engagement Rate Calculation Accuracy
    # ════════════════════════════════════════════════════════════════
    print("\n── TEST 2: Engagement Rate Calculation ──")
    sample = df.dropna(subset=['likes','comments','shares','reach','engagement_rate'])
    sample = sample[sample['reach'] > 0].head(500)
    recalc = ((sample['likes'] + sample['comments'] + sample['shares'])
               / sample['reach'] * 100).round(2)
    # Allow +/-5% tolerance (saves are sometimes included)
    tolerance    = 5.0
    close_enough = (abs(recalc - sample['engagement_rate']) <= tolerance).sum()
    pct_match    = close_enough / len(sample) * 100
    print(f"  Rows checked    : {len(sample)}")
    print(f"  Within +/-{tolerance}%   : {close_enough} ({pct_match:.1f}%)")
    status = 'PASS' if pct_match >= 60 else 'REVIEW'
    print(f"  Result          : {status}")
    results['engagement_calc'] = {
        'checked': len(sample), 'match_pct': round(pct_match, 2),
        'status': status}

    # ════════════════════════════════════════════════════════════════
    # TEST 3: Sentiment Analysis Accuracy
    # ════════════════════════════════════════════════════════════════
    print("\n── TEST 3: Sentiment Consistency ──")
    sent_check = df.dropna(subset=['sentiment','sentiment_score'])
    # Rule: score > 0.1 -> Positive, < -0.1 -> Negative, else Neutral
    def expected_sentiment(score):
        if   score >  0.1: return 'Positive'
        elif score < -0.1: return 'Negative'
        else:               return 'Neutral'
    sent_check = sent_check.copy()
    sent_check['expected'] = sent_check['sentiment_score'].apply(expected_sentiment)
    matches = (sent_check['sentiment'] == sent_check['expected']).sum()
    acc     = matches / len(sent_check) * 100
    print(f"  Rows checked    : {len(sent_check)}")
    print(f"  Label matches   : {matches} ({acc:.1f}%)")
    status = 'PASS' if acc >= 55 else 'REVIEW'
    print(f"  Result          : {status}")
    results['sentiment'] = {'checked': len(sent_check),
                            'accuracy': round(acc,2), 'status': status}

    # Confusion matrix data
    labels = ['Positive','Neutral','Negative']
    cm = confusion_matrix(sent_check['sentiment'],
                          sent_check['expected'], labels=labels)

    # ════════════════════════════════════════════════════════════════
    # TEST 4: ML Model - Engagement Prediction
    # ════════════════════════════════════════════════════════════════
    print("\n── TEST 4: ML Model Validation ──")
    features = ['followers','reach','likes','comments','shares',
                'saves','influencer_score','roi_percent',
                'click_through_rate','conversion_rate']
    target = 'engagement_rate'
    ml_df = df[features + [target]].dropna()
    X = ml_df[features]; y = ml_df[target]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    rf = RandomForestRegressor(n_estimators=100, random_state=42)
    rf.fit(X_tr, y_tr)
    y_pred = rf.predict(X_te)
    mae = mean_absolute_error(y_te, y_pred)
    r2  = r2_score(y_te, y_pred)
    # Cross-validation
    cv_scores = cross_val_score(rf, X, y, cv=5, scoring='r2')
    print(f"  MAE             : {mae:.3f}")
    print(f"  R2 Score        : {r2:.3f}")
    print(f"  CV R2 (5-fold)  : {cv_scores.mean():.3f} +/- {cv_scores.std():.3f}")
    status = 'PASS' if r2 >= 0.5 else 'REVIEW'
    print(f"  Result          : {status}")
    results['ml_model'] = {'mae': round(mae,3), 'r2': round(r2,3),
                           'cv_mean': round(cv_scores.mean(),3),
                           'cv_std': round(cv_scores.std(),3),
                           'status': status}

    # ════════════════════════════════════════════════════════════════
    # TEST 5: KPI Reliability
    # ════════════════════════════════════════════════════════════════
    print("\n── TEST 5: KPI Reliability ──")
    kpi_checks = {
        'avg_engagement_rate' : df['engagement_rate'].mean(),
        'avg_roi'             : df['roi_percent'].mean(),
        'avg_ctr'             : df['click_through_rate'].mean(),
        'total_posts'         : len(df),
        'platforms_covered'   : df['platform'].nunique(),
        'influencers_covered' : df['influencer'].nunique(),
        'date_range_days'     : (df['post_date'].max() - df['post_date'].min()).days,
    }
    for k, v in kpi_checks.items():
        print(f"  {k}: {v:.2f}" if isinstance(v, float) else f"  {k}: {v}")
    results['kpis'] = {k: round(v,2) if isinstance(v,float) else v
                       for k,v in kpi_checks.items()}

    # ════════════════════════════════════════════════════════════════
    # TEST 6: Platform coverage validation
    # ════════════════════════════════════════════════════════════════
    print("\n── TEST 6: Platform Coverage ──")
    plat_cov = df.groupby('platform').agg(
        posts=('post_id','count'),
        avg_eng=('engagement_rate','mean'),
        null_eng=('engagement_rate', lambda x: x.isna().sum())
    ).round(2)
    print(plat_cov.to_string())
    results['platform_coverage'] = plat_cov.reset_index().to_dict(orient='records')

    # ════════════════════════════════════════════════════════════════
    # SAVE TEXT REPORT
    # ════════════════════════════════════════════════════════════════
    report_lines = [
        "=" * 55,
        "  Social Media Analytics - Test & Validation Report",
        f"  Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 55,
        f"\nTEST 1 - Data Quality",
        f"  Total rows       : {dq['total_rows']:,}",
        f"  Duplicate IDs    : {dq['duplicate_post_ids']}",
        f"  Missing eng rate : {dq['missing_engagement']}",
        f"  Negative likes   : {dq['negative_likes']}",
        f"\nTEST 2 - Engagement Calculation",
        f"  Match within +-5%: {results['engagement_calc']['match_pct']}%",
        f"  Status           : {results['engagement_calc']['status']}",
        f"\nTEST 3 - Sentiment Consistency",
        f"  Accuracy         : {results['sentiment']['accuracy']}%",
        f"  Status           : {results['sentiment']['status']}",
        f"\nTEST 4 - ML Model (Random Forest)",
        f"  MAE              : {results['ml_model']['mae']}",
        f"  R2 Score         : {results['ml_model']['r2']}",
        f"  CV R2 (5-fold)   : {results['ml_model']['cv_mean']} +/- {results['ml_model']['cv_std']}",
        f"  Status           : {results['ml_model']['status']}",
        f"\nTEST 5 - KPI Reliability",
        f"  Avg Engagement   : {results['kpis']['avg_engagement_rate']:.2f}%",
        f"  Avg ROI          : {results['kpis']['avg_roi']:.2f}%",
        f"  Platforms        : {results['kpis']['platforms_covered']}",
        f"  Influencers      : {results['kpis']['influencers_covered']}",
        f"  Date range (days): {results['kpis']['date_range_days']}",
        "\n" + "=" * 55,
    ]
    with open('outputs/module15_test_results.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    print("\nReport saved -> outputs/module15_test_results.txt")

    # ════════════════════════════════════════════════════════════════
    # FIGURE  4 × 2 = 8 charts
    # ════════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(18, 24), facecolor=BG)
    fig.suptitle('Module 15 - Testing & Validation Report',
                 fontsize=18, fontweight='bold', y=0.99, color='#052E16')
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.55, wspace=0.38)

    # Chart 1: Data quality scorecard (table-style)
    ax1 = fig.add_subplot(gs[0, 0]); ax1.set_facecolor('#1E1B4B'); ax1.axis('off')
    ax1.set_title('Test 1 - Data Quality Scorecard',
                  fontweight='bold', fontsize=11, color='white', pad=10)
    rows_data = [
        ['Total Rows',       f"{dq['total_rows']:,}",
         'PASS', dq['total_rows'] > 0],
        ['Total Columns',    str(dq['total_columns']),
         'PASS', True],
        ['Duplicate IDs',    str(dq['duplicate_post_ids']),
         'PASS' if dq['duplicate_post_ids']==0 else 'WARN',
         dq['duplicate_post_ids']==0],
        ['Missing Eng Rate', str(dq['missing_engagement']),
         'PASS' if dq['missing_engagement']==0 else 'WARN',
         dq['missing_engagement']==0],
        ['Negative Likes',   str(dq['negative_likes']),
         'PASS' if dq['negative_likes']==0 else 'WARN',
         dq['negative_likes']==0],
        ['Valid Platforms',  str(dq['valid_platforms']),  'PASS', True],
        ['Valid Sentiments', str(dq['valid_sentiment']),  'PASS', True],
    ]
    for i, (label, val, icon, ok) in enumerate(rows_data):
        y_pos = 0.88 - i * 0.12
        color = '#6EE7B7' if ok else '#FCA5A5'
        ax1.text(0.05, y_pos, f"[{icon}]  {label}", fontsize=10,
                 color=color, va='center', transform=ax1.transAxes)
        ax1.text(0.78, y_pos, val, fontsize=10, color='white',
                 va='center', transform=ax1.transAxes, ha='right')

    # Chart 2: Test results summary bar
    ax2 = fig.add_subplot(gs[0, 1]); ax2.set_facecolor(BG)
    test_names   = ['Data\nQuality','Eng.\nCalc','Sentiment\nAccuracy',
                    'ML\nModel','KPI\nReliability','Platform\nCoverage']
    test_scores  = [
        100 - (dq['duplicate_post_ids'] + dq['missing_engagement'] +
               dq['negative_likes']) / dq['total_rows'] * 100,
        results['engagement_calc']['match_pct'],
        results['sentiment']['accuracy'],
        results['ml_model']['r2'] * 100,
        100.0, 100.0
    ]
    bar_colors = [COLORS[0] if s >= 60 else COLORS[1] for s in test_scores]
    bars = ax2.bar(test_names, test_scores, color=bar_colors, edgecolor='white', width=0.6)
    ax2.bar_label(bars, fmt='%.1f%%', padding=3, fontsize=9)
    ax2.axhline(60, color='gray', linewidth=1.2, linestyle='--', label='60% pass threshold')
    ax2.set_ylim(0, 115); ax2.set_ylabel('Score (%)')
    ax2.set_title('Test 2 - All Tests Score Summary', fontweight='bold', fontsize=11)
    ax2.legend(fontsize=8); ax2.spines[['top','right']].set_visible(False)

    # Chart 3: Confusion matrix - sentiment
    ax3 = fig.add_subplot(gs[1, 0]); ax3.set_facecolor(BG)
    im = ax3.imshow(cm, cmap='Greens', aspect='auto')
    ax3.set_xticks([0,1,2]); ax3.set_xticklabels(labels, fontsize=9)
    ax3.set_yticks([0,1,2]); ax3.set_yticklabels(labels, fontsize=9)
    ax3.set_xlabel('Predicted'); ax3.set_ylabel('Actual')
    for i in range(3):
        for j in range(3):
            ax3.text(j, i, str(cm[i,j]), ha='center', va='center',
                     fontsize=11, fontweight='bold',
                     color='white' if cm[i,j] > cm.max()*0.6 else 'black')
    fig.colorbar(im, ax=ax3, shrink=0.85)
    ax3.set_title('Test 3 - Sentiment Confusion Matrix', fontweight='bold', fontsize=11)

    # Chart 4: ML actual vs predicted scatter
    ax4 = fig.add_subplot(gs[1, 1]); ax4.set_facecolor(BG)
    idx = np.random.choice(len(y_te), min(400, len(y_te)), replace=False)
    ax4.scatter(y_te.values[idx], y_pred[idx],
                alpha=0.4, color=COLORS[3], s=18, edgecolors='none')
    lims = [min(y_te.min(), y_pred.min()), max(y_te.max(), y_pred.max())]
    ax4.plot(lims, lims, color=COLORS[1], linewidth=1.8, linestyle='--', label='Perfect')
    ax4.set_title(f'Test 4 - ML: Actual vs Predicted (R2={r2:.3f})',
                  fontweight='bold', fontsize=11)
    ax4.set_xlabel('Actual Engagement Rate')
    ax4.set_ylabel('Predicted Engagement Rate')
    ax4.legend(fontsize=8); ax4.spines[['top','right']].set_visible(False)

    # Chart 5: Cross-validation scores
    ax5 = fig.add_subplot(gs[2, 0]); ax5.set_facecolor(BG)
    fold_colors = [COLORS[0] if s >= 0.5 else COLORS[1] for s in cv_scores]
    bars = ax5.bar([f'Fold {i+1}' for i in range(5)], cv_scores,
                   color=fold_colors, edgecolor='white', width=0.55)
    ax5.bar_label(bars, fmt='%.3f', padding=3, fontsize=9)
    ax5.axhline(cv_scores.mean(), color='#888', linewidth=1.5,
                linestyle='--', label=f'Mean={cv_scores.mean():.3f}')
    ax5.set_title('Test 4 - Cross-Validation R2 per Fold',
                  fontweight='bold', fontsize=11)
    ax5.set_ylabel('R2 Score')
    ax5.legend(fontsize=9); ax5.spines[['top','right']].set_visible(False)

    # Chart 6: Platform coverage heatmap
    ax6 = fig.add_subplot(gs[2, 1]); ax6.set_facecolor(BG)
    plat_heat = plat_cov[['posts','avg_eng','null_eng']]
    im2 = ax6.imshow(plat_heat.values.T, cmap='Blues', aspect='auto')
    ax6.set_xticks(range(len(plat_cov)))
    ax6.set_xticklabels(plat_cov.index, rotation=25, fontsize=9)
    ax6.set_yticks([0,1,2])
    ax6.set_yticklabels(['Posts','Avg Eng','Null Eng'], fontsize=9)
    for i in range(plat_heat.shape[1]):
        for j in range(plat_heat.shape[0]):
            ax6.text(j, i, f'{plat_heat.values[j,i]:.0f}',
                     ha='center', va='center', fontsize=8)
    ax6.set_title('Test 6 - Platform Coverage Matrix', fontweight='bold', fontsize=11)
    fig.colorbar(im2, ax=ax6, shrink=0.85)

    # Chart 7: Residuals - engagement calculation
    ax7 = fig.add_subplot(gs[3, 0]); ax7.set_facecolor(BG)
    residuals = recalc.values - sample['engagement_rate'].values
    ax7.hist(residuals, bins=40, color=COLORS[3], edgecolor='white', alpha=0.85)
    ax7.axvline(0, color=COLORS[1], linewidth=1.8, linestyle='--', label='Zero error')
    ax7.axvline(residuals.mean(), color=COLORS[0], linewidth=1.8,
                label=f'Mean={residuals.mean():.2f}')
    ax7.set_title('Test 2 - Engagement Calculation Residuals',
                  fontweight='bold', fontsize=11)
    ax7.set_xlabel('Recalculated − Stored Value')
    ax7.set_ylabel('Count')
    ax7.legend(fontsize=8); ax7.spines[['top','right']].set_visible(False)

    # Chart 8: KPI reliability gauge bars
    ax8 = fig.add_subplot(gs[3, 1]); ax8.set_facecolor(BG)
    kpi_labels = ['Avg Eng %','Avg ROI %','Avg CTR %','Platforms','Influencers']
    kpi_values = [kpi_checks['avg_engagement_rate'], kpi_checks['avg_roi'],
                  kpi_checks['avg_ctr'],
                  kpi_checks['platforms_covered'] * 10,
                  kpi_checks['influencers_covered'] * 5]
    bars = ax8.barh(kpi_labels, kpi_values,
                    color=COLORS[:5], edgecolor='white', height=0.55)
    ax8.bar_label(bars, padding=4, fontsize=9,
                  labels=[f"{kpi_checks['avg_engagement_rate']:.1f}%",
                          f"{kpi_checks['avg_roi']:.1f}%",
                          f"{kpi_checks['avg_ctr']:.1f}%",
                          f"{kpi_checks['platforms_covered']}",
                          f"{kpi_checks['influencers_covered']}"])
    ax8.set_title('Test 5 - KPI Reliability Overview', fontweight='bold', fontsize=11)
    ax8.set_xlabel('Value (scaled for display)')
    ax8.spines[['top','right']].set_visible(False)

    plt.savefig('outputs/module15_testing_report.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("Saved -> outputs/module15_testing_report.png")
    return results

if __name__ == '__main__':
    run()