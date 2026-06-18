# api/app.py  (Module 14 — Flask REST API)
# Run with : python api/app.py
# Test with: http://localhost:5000/api/posts

from flask import Flask, jsonify, request
import pandas as pd
import sqlite3, os, json
from functools import lru_cache

# ── Load .env settings ───────────────────────────────────────────
try:
    from dotenv import load_dotenv; load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

DB  = os.path.join(os.path.dirname(__file__), '..', 'data', 'social_media.db')
CSV = os.path.join(os.path.dirname(__file__), '..', 'data',
                   'social_media_data_cleaned.csv')

FLASK_PORT  = int(os.getenv('FLASK_PORT', 5000))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'

# ── Helper ───────────────────────────────────────────────────────
def get_df():
    if os.path.exists(CSV):
        return pd.read_csv(CSV)
    return pd.DataFrame()

def query_db(sql, params=()):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def success(data, total=None):
    resp = {"status": "success", "data": data}
    if total is not None:
        resp["total"] = total
    return jsonify(resp)

def error(msg, code=400):
    return jsonify({"status": "error", "message": msg}), code

# ════════════════════════════════════════════════════════════════
# ENDPOINTS
# ════════════════════════════════════════════════════════════════

# ── GET /api/health ──────────────────────────────────────────────
@app.route('/api/health', methods=['GET'])
def health():
    df = get_df()
    return success({
        "message"    : "Social Media Analytics API is running",
        "total_posts": len(df),
        "db_exists"  : os.path.exists(DB),
        "csv_exists" : os.path.exists(CSV)
    })

# ── GET /api/posts ───────────────────────────────────────────────
# Query params: platform, sentiment, content_type, limit (default 20)
@app.route('/api/posts', methods=['GET'])
def get_posts():
    df = get_df()
    if df.empty:
        return error("Data not loaded. Run module4_cleaning.py first.")

    platform     = request.args.get('platform')
    sentiment    = request.args.get('sentiment')
    content_type = request.args.get('content_type')
    limit        = int(request.args.get('limit', 20))

    if platform:     df = df[df['platform']     == platform]
    if sentiment:    df = df[df['sentiment']     == sentiment]
    if content_type: df = df[df['content_type'] == content_type]

    cols = ['post_id','platform','content_type','likes','comments',
            'shares','engagement_rate','sentiment','roi_percent',
            'influencer','location','post_date']
    result = df[cols].dropna(subset=['engagement_rate']) \
                     .sort_values('engagement_rate', ascending=False) \
                     .head(limit)
    return success(result.to_dict(orient='records'), total=len(df))

# ── GET /api/platforms ───────────────────────────────────────────
@app.route('/api/platforms', methods=['GET'])
def get_platforms():
    df = get_df()
    plat = (df.groupby('platform')
              .agg(total_posts    = ('post_id','count'),
                   avg_engagement = ('engagement_rate','mean'),
                   avg_roi        = ('roi_percent','mean'),
                   total_reach    = ('reach','sum'))
              .round(2).reset_index()
              .sort_values('avg_engagement', ascending=False))
    return success(plat.to_dict(orient='records'))

# ── GET /api/sentiment ───────────────────────────────────────────
@app.route('/api/sentiment', methods=['GET'])
def get_sentiment():
    df = get_df()
    sent = (df.groupby('sentiment')
              .agg(posts       = ('post_id','count'),
                   avg_eng     = ('engagement_rate','mean'),
                   avg_score   = ('sentiment_score','mean'),
                   avg_roi     = ('roi_percent','mean'))
              .round(3).reset_index())
    return success(sent.to_dict(orient='records'))

# ── GET /api/engagement ──────────────────────────────────────────
@app.route('/api/engagement', methods=['GET'])
def get_engagement():
    df = get_df()
    monthly = (df.groupby(pd.to_datetime(df['post_date']).dt.to_period('M'))
                 .agg(avg_eng           = ('engagement_rate','mean'),
                      avg_reach_growth  = ('reach_growth_pct','mean'),
                      avg_roi           = ('roi_percent','mean'),
                      posts             = ('post_id','count'))
                 .round(2).reset_index())
    monthly['post_date'] = monthly['post_date'].astype(str)
    return success(monthly.to_dict(orient='records'))

# ── GET /api/influencers ─────────────────────────────────────────
@app.route('/api/influencers', methods=['GET'])
def get_influencers():
    df = get_df()
    limit = int(request.args.get('limit', 15))
    inf = (df.groupby('influencer')
             .agg(posts         = ('post_id','count'),
                  avg_eng       = ('engagement_rate','mean'),
                  avg_score     = ('influencer_score','mean'),
                  avg_roi       = ('roi_percent','mean'))
             .round(2).reset_index()
             .sort_values('avg_eng', ascending=False)
             .head(limit))
    return success(inf.to_dict(orient='records'))

# ── GET /api/campaigns ───────────────────────────────────────────
@app.route('/api/campaigns', methods=['GET'])
def get_campaigns():
    df = get_df()
    camp = (df[df['campaign'] != 'No Campaign']
              .groupby('campaign')
              .agg(posts   = ('post_id','count'),
                   avg_eng = ('engagement_rate','mean'),
                   avg_roi = ('roi_percent','mean'))
              .round(2).reset_index()
              .sort_values('avg_roi', ascending=False))
    return success(camp.to_dict(orient='records'))

# ── GET /api/audience ────────────────────────────────────────────
@app.route('/api/audience', methods=['GET'])
def get_audience():
    df = get_df()
    age = (df.groupby('age_group')
             .agg(posts   = ('post_id','count'),
                  avg_eng = ('engagement_rate','mean'),
                  avg_reach=('reach','mean'))
             .round(2).reset_index())
    gender = df['gender'].value_counts().reset_index()
    gender.columns = ['gender','count']
    location = (df[df['location'] != 'Unknown']
                  .groupby('location')
                  .agg(posts=('post_id','count'))
                  .reset_index().sort_values('posts', ascending=False).head(10))
    return success({
        "age_groups": age.to_dict(orient='records'),
        "gender"    : gender.to_dict(orient='records'),
        "top_locations": location.to_dict(orient='records')
    })

# ── GET /api/kpis ────────────────────────────────────────────────
@app.route('/api/kpis', methods=['GET'])
def get_kpis():
    df = get_df()
    return success({
        "total_posts"        : int(len(df)),
        "avg_engagement_rate": round(float(df['engagement_rate'].mean()), 2),
        "total_reach"        : int(df['reach'].sum()),
        "avg_roi"            : round(float(df['roi_percent'].mean()), 2),
        "avg_ctr"            : round(float(df['click_through_rate'].mean()), 2),
        "total_likes"        : int(df['likes'].sum()),
        "total_comments"     : int(df['comments'].sum()),
        "total_shares"       : int(df['shares'].sum()),
        "platforms"          : df['platform'].nunique(),
        "influencers"        : df['influencer'].nunique(),
    })

# ── GET /api/content ─────────────────────────────────────────────
@app.route('/api/content', methods=['GET'])
def get_content():
    df = get_df()
    ct = (df.groupby('content_type')
            .agg(posts   = ('post_id','count'),
                 avg_eng = ('engagement_rate','mean'),
                 avg_reach=('reach','mean'),
                 avg_roi  =('roi_percent','mean'))
            .round(2).reset_index()
            .sort_values('avg_eng', ascending=False))
    return success(ct.to_dict(orient='records'))

# ── 404 handler ──────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return error("Endpoint not found. Available: /api/health /api/posts "
                 "/api/platforms /api/sentiment /api/engagement "
                 "/api/influencers /api/campaigns /api/audience "
                 "/api/kpis /api/content", 404)

if __name__ == '__main__':
    print("\n" + "="*50)
    print("  Social Media Analytics REST API")
    print("  Running at: http://localhost:5000")
    print("  Endpoints:")
    print("    GET /api/health")
    print("    GET /api/kpis")
    print("    GET /api/posts?platform=Instagram&limit=10")
    print("    GET /api/platforms")
    print("    GET /api/sentiment")
    print("    GET /api/engagement")
    print("    GET /api/influencers")
    print("    GET /api/campaigns")
    print("    GET /api/audience")
    print("    GET /api/content")
    print("="*50 + "\n")
    app.run(debug=FLASK_DEBUG, port=FLASK_PORT)