# modules/module13_database.py
# Database Integration using SQLAlchemy + SQLite
# For PostgreSQL: change DB_URL in .env to postgresql://user:pass@host/dbname
# Output -> outputs/module13_db_schema.png

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from sqlalchemy import create_engine, text, Column, Integer, Float, String
from sqlalchemy.orm import declarative_base, Session
import os

COLORS = ['#6366F1','#0EA5E9','#10B981','#F59E0B','#EF4444',
          '#8B5CF6','#EC4899','#14B8A6']
BG = '#FAFAFA'

# DB URL: SQLite by default
try:
    from dotenv import load_dotenv; load_dotenv()
    DB_URL = os.getenv('DB_URL', 'sqlite:///data/social_media.db')
except:
    DB_URL = 'sqlite:///data/social_media.db'

Base = declarative_base()

# ORM Model
class Post(Base):
    __tablename__ = 'posts'
    id                  = Column(Integer, primary_key=True, autoincrement=True)
    post_id             = Column(String)
    platform            = Column(String)
    content_type        = Column(String)
    post_date           = Column(String)
    location            = Column(String)
    age_group           = Column(String)
    gender              = Column(String)
    sentiment           = Column(String)
    campaign            = Column(String)
    influencer          = Column(String)
    post_status         = Column(String)
    interest_category   = Column(String)
    followers           = Column(Float)
    reach               = Column(Float)
    impressions         = Column(Float)
    likes               = Column(Float)
    comments            = Column(Float)
    shares              = Column(Float)
    saves               = Column(Float)
    video_views         = Column(Float)
    engagement_rate     = Column(Float)
    click_through_rate  = Column(Float)
    conversion_rate     = Column(Float)
    follower_growth_pct = Column(Float)
    reach_growth_pct    = Column(Float)
    sentiment_score     = Column(Float)
    influencer_score    = Column(Float)
    roi_percent         = Column(Float)
    total_interactions  = Column(Integer)


def run(filepath='data/social_media_data_cleaned.csv'):
    df = pd.read_csv(filepath, parse_dates=['post_date'])
    print(f"Module 13 - Database Integration | {len(df)} rows")
    os.makedirs('data',    exist_ok=True)
    os.makedirs('outputs', exist_ok=True)

    # Step 1: Create engine + tables
    engine = create_engine(DB_URL, echo=False)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    print(f"Tables created in: {DB_URL}")

    # Step 2: Insert rows via pandas
    keep_cols = [c for c in df.columns if c in Post.__table__.columns.keys()]
    df[keep_cols].to_sql('posts', engine, if_exists='append', index=False)
    print(f"{len(df)} rows inserted into 'posts' table")

    # Step 3: Verification queries
    with engine.connect() as con:
        total = con.execute(text("SELECT COUNT(*) FROM posts")).scalar()
        print(f"   Total rows in DB: {total:,}")

        # FIX: cast count to int so matplotlib handles it as int not float
        platforms = pd.read_sql(
            "SELECT platform, CAST(COUNT(*) AS INTEGER) as c FROM posts GROUP BY platform ORDER BY c DESC",
            con)
        platforms['c'] = platforms['c'].astype(int)
        platforms['platform'] = platforms['platform'].astype(str)
        print("\n-- Platform counts --")
        print(platforms.to_string(index=False))

        top_eng = pd.read_sql("""
            SELECT post_id, platform, engagement_rate, roi_percent
            FROM posts ORDER BY engagement_rate DESC LIMIT 5""", con)
        print("\n-- Top 5 by Engagement --")
        print(top_eng.to_string(index=False))

        monthly = pd.read_sql("""
            SELECT SUBSTR(post_date,1,7) as month,
                   CAST(COUNT(*) AS INTEGER) as posts,
                   ROUND(AVG(engagement_rate),2) as avg_eng,
                   ROUND(AVG(roi_percent),2) as avg_roi
            FROM posts GROUP BY month ORDER BY month""", con)
        monthly['posts'] = monthly['posts'].astype(int)
        monthly['month'] = monthly['month'].astype(str)

        camp_summary = pd.read_sql("""
            SELECT campaign,
                   CAST(COUNT(*) AS INTEGER) as posts,
                   ROUND(AVG(engagement_rate),2) as avg_eng,
                   ROUND(AVG(roi_percent),2) as avg_roi
            FROM posts WHERE campaign NOT IN ('No Campaign','')
            GROUP BY campaign ORDER BY avg_roi DESC""", con)
        camp_summary['posts'] = camp_summary['posts'].astype(int)
        camp_summary['campaign'] = camp_summary['campaign'].astype(str)

        sentiment_summary = pd.read_sql("""
            SELECT sentiment,
                   CAST(COUNT(*) AS INTEGER) as posts,
                   ROUND(AVG(engagement_rate),2) as avg_eng
            FROM posts WHERE sentiment IS NOT NULL
            GROUP BY sentiment""", con)
        sentiment_summary['posts'] = sentiment_summary['posts'].astype(int)
        sentiment_summary['sentiment'] = sentiment_summary['sentiment'].astype(str)

    # ════════════════════════════════════════════════════════════
    # FIGURE - DB schema diagram + verification charts
    # ════════════════════════════════════════════════════════════
    fig = plt.figure(figsize=(18, 22), facecolor=BG)
    fig.suptitle('Module 13 - Database Schema & Verification',
                 fontsize=18, fontweight='bold', y=0.99, color='#111827')
    gs = gridspec.GridSpec(3, 2, figure=fig, hspace=0.55, wspace=0.38)

    # Chart 1: DB Schema visual
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor('#1E1B4B'); ax1.set_xlim(0,10); ax1.set_ylim(0,10)
    ax1.axis('off')
    ax1.set_title('Database Schema - Posts Table', fontweight='bold',
                  fontsize=11, color='white', pad=10)
    schema_cols = [
        ('post_id',       'TEXT',  '#A5B4FC'), ('platform',      'TEXT',  '#A5B4FC'),
        ('content_type',  'TEXT',  '#A5B4FC'), ('post_date',     'TEXT',  '#A5B4FC'),
        ('likes',         'FLOAT', '#6EE7B7'), ('comments',      'FLOAT', '#6EE7B7'),
        ('shares',        'FLOAT', '#6EE7B7'), ('engagement_rate','FLOAT','#FDE68A'),
        ('roi_percent',   'FLOAT', '#FDE68A'), ('influencer_score','FLOAT','#FDE68A'),
        ('sentiment',     'TEXT',  '#FCA5A5'), ('sentiment_score','FLOAT','#FCA5A5'),
        ('location',      'TEXT',  '#C4B5FD'), ('age_group',     'TEXT',  '#C4B5FD'),
    ]
    cols_per_row = 2; row_h = 0.62; start_y = 9.3
    for i, (col, dtype, color) in enumerate(schema_cols):
        row = i // cols_per_row; cidx = i % cols_per_row
        x = 0.3 + cidx * 5; y = start_y - row * row_h
        rect = mpatches.FancyBboxPatch((x, y-0.25), 4.4, 0.45,
                                        boxstyle='round,pad=0.05',
                                        facecolor=color, alpha=0.25,
                                        edgecolor=color)
        ax1.add_patch(rect)
        ax1.text(x+0.15, y, col,   fontsize=8.5, color='white', va='center')
        ax1.text(x+3.8,  y, dtype, fontsize=7.5, color=color,
                 va='center', ha='right', style='italic')
    for x, color, label in [(0.3,'#A5B4FC','Text/ID'),
                              (2.5,'#6EE7B7','Metrics'),
                              (4.7,'#FDE68A','Analytics'),
                              (6.9,'#FCA5A5','Sentiment')]:
        ax1.text(x, 0.3, f'  {label}', fontsize=8, color=color, va='center')

    # Chart 2: Platform row counts - FIX: ensure string x-axis + int y-axis
    ax2 = fig.add_subplot(gs[0, 1]); ax2.set_facecolor(BG)
    x_positions = range(len(platforms))
    bars = ax2.bar(x_positions, platforms['c'].tolist(),
                   color=COLORS[:len(platforms)], edgecolor='white')
    ax2.bar_label(bars, labels=[str(v) for v in platforms['c'].tolist()],
                  padding=3, fontsize=9)
    ax2.set_xticks(list(x_positions))
    ax2.set_xticklabels(platforms['platform'].tolist(), rotation=25, fontsize=9)
    ax2.set_title('DB Verified - Posts per Platform', fontweight='bold', fontsize=11)
    ax2.set_ylabel('Row Count')
    ax2.spines[['top','right']].set_visible(False)

    # Chart 3: Monthly data completeness line
    step = max(1, len(monthly)//8)
    ax3 = fig.add_subplot(gs[1, 0]); ax3.set_facecolor(BG)
    x_idx = range(len(monthly))
    ax3.plot(x_idx, monthly['posts'].tolist(), color=COLORS[0], linewidth=2.2,
             marker='o', markersize=4, label='Posts stored')
    ax3.fill_between(x_idx, monthly['posts'].tolist(), alpha=0.15, color=COLORS[0])
    ax3.set_xticks(list(x_idx)[::step])
    ax3.set_xticklabels(monthly['month'].tolist()[::step], rotation=35, fontsize=8)
    ax3.set_title('DB - Monthly Data Completeness', fontweight='bold', fontsize=11)
    ax3.set_ylabel('Rows Stored')
    ax3.spines[['top','right']].set_visible(False)

    # Chart 4: Campaign ROI from DB
    ax4 = fig.add_subplot(gs[1, 1]); ax4.set_facecolor(BG)
    camp_plot = camp_summary.dropna(subset=['avg_roi'])
    bars = ax4.barh(camp_plot['campaign'].tolist(),
                    camp_plot['avg_roi'].tolist(),
                    color=COLORS[:len(camp_plot)], edgecolor='white', height=0.6)
    ax4.bar_label(bars, fmt='%.1f%%', padding=4, fontsize=8)
    ax4.invert_yaxis()
    ax4.set_title('DB - Campaign Avg ROI', fontweight='bold', fontsize=11)
    ax4.set_xlabel('Avg ROI (%)')
    ax4.spines[['top','right']].set_visible(False)

    # Chart 5: Monthly ROI area
    ax5 = fig.add_subplot(gs[2, 0]); ax5.set_facecolor(BG)
    monthly_roi = monthly['avg_roi'].fillna(0).tolist()
    ax5.fill_between(x_idx, monthly_roi, alpha=0.3, color=COLORS[3])
    ax5.plot(x_idx, monthly_roi, color=COLORS[3], linewidth=2,
             marker='D', markersize=4)
    mean_roi = float(np.mean(monthly_roi))
    ax5.axhline(mean_roi, color='gray', linewidth=1.2, linestyle='--',
                label=f'Mean={mean_roi:.1f}%')
    ax5.set_xticks(list(x_idx)[::step])
    ax5.set_xticklabels(monthly['month'].tolist()[::step], rotation=35, fontsize=8)
    ax5.set_title('DB - Monthly Avg ROI Trend', fontweight='bold', fontsize=11)
    ax5.set_ylabel('Avg ROI (%)')
    ax5.legend(fontsize=9)
    ax5.spines[['top','right']].set_visible(False)

    # Chart 6: Sentiment donut from DB
    ax6 = fig.add_subplot(gs[2, 1]); ax6.set_facecolor(BG)
    sc = {'Positive': '#10B981', 'Neutral': '#F59E0B', 'Negative': '#EF4444'}
    wedge_colors = [sc.get(str(s), '#888') for s in sentiment_summary['sentiment']]
    wedges, texts, autos = ax6.pie(
        sentiment_summary['posts'].tolist(),
        labels=sentiment_summary['sentiment'].tolist(),
        autopct='%1.1f%%', colors=wedge_colors,
        startangle=130, pctdistance=0.78,
        wedgeprops=dict(width=0.55, edgecolor='white', linewidth=2))
    ax6.set_title('DB - Sentiment Split (DB Verified)',
                  fontweight='bold', fontsize=11)

    plt.savefig('outputs/module13_db_schema.png',
                dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()
    print("Saved -> outputs/module13_db_schema.png")
    return engine

if __name__ == '__main__':
    run()