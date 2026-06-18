import pandas as pd
import numpy as np

def clean_data(filepath='data/social_media_data.csv'):

    df = pd.read_csv(filepath)
    print(f"Loaded: {df.shape[0]} rows, {df.shape[1]} columns")

    # ── 1. Fix column names ──────────────────────────────────────────
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

    # ── 2. Standardize text columns (mixed case like TWITTER, linkedin ) ─
    for col in ['platform', 'content_type', 'gender', 'sentiment',
                'post_status', 'age_group', 'location', 'campaign',
                'interest_category']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
            df[col] = df[col].replace('Nan', np.nan)

    # ── 3. Fix known platform typos ──────────────────────────────────
    platform_map = {
        'Twitter': 'Twitter', 'Linkedin': 'LinkedIn',
        'Linkedin ': 'LinkedIn', 'Facebook': 'Facebook',
        'Instagram': 'Instagram', 'Youtube': 'YouTube',
        'Facebook ': 'Facebook', 'Linkedin': 'LinkedIn'
    }
    df['platform'] = df['platform'].replace(platform_map)

    # ── 4. Fix gender typos ──────────────────────────────────────────
    gender_map = {'Male': 'Male', 'Female': 'Female',
                  'M': 'Male', 'F': 'Female', 'Other': 'Other'}
    df['gender'] = df['gender'].replace(gender_map)

    # ── 5. Convert date ──────────────────────────────────────────────
    df['post_date'] = pd.to_datetime(df['post_date'], errors='coerce')
    df['month'] = df['post_date'].dt.month
    df['year']  = df['post_date'].dt.year
    df['month_name'] = df['post_date'].dt.strftime('%b %Y')

    # ── 6. Fix numeric columns ───────────────────────────────────────
    num_cols = ['followers','reach','impressions','likes','comments',
                'shares','saves','video_views','engagement_rate',
                'click_through_rate','conversion_rate',
                'follower_growth_pct','reach_growth_pct',
                'sentiment_score','influencer_score','roi_percent']
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # ── 7. Fix negative likes (data error) ──────────────────────────
    df['likes'] = df['likes'].apply(lambda x: np.nan if pd.notna(x) and x < 0 else x)

    # ── 8. Remove exact duplicate post_ids ──────────────────────────
    before = len(df)
    df.drop_duplicates(subset='post_id', keep='first', inplace=True)
    print(f"Duplicates removed: {before - len(df)}")

    # ── 9. Fill missing engagement_rate using formula ────────────────
    # engagement = (likes+comments+shares) / reach * 100
    mask = df['engagement_rate'].isna() & df['reach'].notna() & (df['reach'] > 0)
    df.loc[mask, 'engagement_rate'] = (
        (df.loc[mask, 'likes'].fillna(0) +
         df.loc[mask, 'comments'].fillna(0) +
         df.loc[mask, 'shares'].fillna(0)) / df.loc[mask, 'reach'] * 100
    ).round(2)

    # ── 10. Fill missing reach where 0 or NaN using impressions proxy ─
    df['reach'] = df.apply(
        lambda r: r['impressions'] * 0.7
        if (pd.isna(r['reach']) or r['reach'] == 0) and pd.notna(r['impressions'])
        else r['reach'], axis=1
    )

    # ── 11. Fill remaining numeric NaN with column median ────────────
    for col in ['likes','comments','shares','saves','followers',
                'influencer_score','roi_percent','sentiment_score']:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].median())

    # ── 12. Fill categorical NaN ────────────────────────────────────
    df['gender']    = df['gender'].fillna('Unknown')
    df['location']  = df['location'].fillna('Unknown')
    df['campaign']  = df['campaign'].fillna('No Campaign')
    df['interest_category'] = df['interest_category'].fillna('Unknown')
    df['age_group'] = df['age_group'].fillna('Unknown')

    # ── 13. Add extra useful columns ────────────────────────────────
    df['total_interactions'] = (
        df['likes'].fillna(0) + df['comments'].fillna(0) +
        df['shares'].fillna(0) + df['saves'].fillna(0)
    ).astype(int)

    df['has_video'] = df['video_views'].fillna(0) > 0

    # ── 14. Save cleaned file ────────────────────────────────────────
    out = filepath.replace('.csv', '_cleaned.csv')
    df.to_csv(out, index=False)
    print(f"\n[PASS] Cleaned data saved -> {out}")
    print(f"   Final shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"\nMissing values remaining:\n{df.isnull().sum()[df.isnull().sum()>0]}")
    return df

if __name__ == '__main__':
    df = clean_data('data/social_media_data.csv')
    print("\nSample:")
    print(df[['post_id','platform','likes','engagement_rate','sentiment']].head(5))