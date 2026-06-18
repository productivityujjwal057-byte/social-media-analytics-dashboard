# fix_influencer_names.py
# Run once from project root: python fix_influencer_names.py
# Replaces Influencer_A to Influencer_Z with real Indian names
# Updates BOTH CSV files automatically

import pandas as pd
import os

# ── A to Z Real Indian Influencer Names ─────────────────────────
NAME_MAP = {
    'Influencer_A' : 'Aarav Sharma',
    'Influencer_B' : 'Bhavna Mehta',
    'Influencer_C' : 'Chirag Kapoor',
    'Influencer_D' : 'Divya Iyer',
    'Influencer_E' : 'Eshan Verma',
    'Influencer_F' : 'Fatima Sheikh',
    'Influencer_G' : 'Gaurav Nair',
    'Influencer_H' : 'Harsha Desai',
    'Influencer_I' : 'Ishaan Malhotra',
    'Influencer_J' : 'Jiya Reddy',
    'Influencer_K' : 'Karan Choudhary',
    'Influencer_L' : 'Lavanya Gupta',
    'Influencer_M' : 'Mohit Joshi',
    'Influencer_N' : 'Neha Patel',
    'Influencer_O' : 'Om Siddharth',
    'Influencer_P' : 'Priya Agarwal',
    'Influencer_Q' : 'Qasim Ansari',
    'Influencer_R' : 'Rohit Tiwari',
    'Influencer_S' : 'Sneha Kulkarni',
    'Influencer_T' : 'Tarun Bajaj',
    'Influencer_U' : 'Uma Krishnan',
    'Influencer_V' : 'Vikram Singhania',
    'Influencer_W' : 'Wania Khan',
    'Influencer_X' : 'Xenia Rodrigues',
    'Influencer_Y' : 'Yash Oberoi',
    'Influencer_Z' : 'Zara Hussain',
}

FILES = [
    'data/social_media_data.csv',
    'data/social_media_data_cleaned.csv',
]

for filepath in FILES:
    if not os.path.exists(filepath):
        print(f"  SKIP (not found): {filepath}")
        continue

    df = pd.read_csv(filepath)

    if 'influencer' not in df.columns:
        print(f"  SKIP (no influencer column): {filepath}")
        continue

    before = sorted(df['influencer'].dropna().unique().tolist())
    print(f"\nProcessing: {filepath}")
    print(f"  Found   : {before}")

    # Replace — handle all case variants
    df['influencer'] = df['influencer'].astype(str).str.strip()
    for old, new in NAME_MAP.items():
        df['influencer'] = df['influencer'].replace({
            old              : new,
            old.lower()      : new,
            old.upper()      : new,
            old.capitalize() : new,
        })

    after = sorted(df['influencer'].dropna().unique().tolist())
    print(f"  Updated : {after}")

    df.to_csv(filepath, index=False)
    print(f"  Saved -> {filepath}")

print("\n" + "="*50)
print("  ALL INFLUENCER NAMES UPDATED (A to Z)")
print("  Restart: streamlit run dashboard/app.py")
print("="*50)