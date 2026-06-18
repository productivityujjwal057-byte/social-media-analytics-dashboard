# main.py - Run all analytics modules in order
# Place in: social-media-analytics/
# Usage   : python main.py

import sys, os, traceback

# ── Fix import path so Pylance + Python both find the modules ────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
MODULES_DIR = os.path.join(BASE_DIR, 'modules')

if MODULES_DIR not in sys.path:
    sys.path.insert(0, MODULES_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

CLEAN = os.path.join(BASE_DIR, 'data', 'social_media_data_cleaned.csv')
RAW   = os.path.join(BASE_DIR, 'data', 'social_media_data.csv')

passed = []
failed = []

def run_module(step, label, func, *args):
    print(f"\n{'='*58}")
    print(f"  [{step}] {label}")
    print(f"{'='*58}")
    try:
        func(*args)
        passed.append(label)
        print(f"  [DONE] {label}")
    except Exception as e:
        failed.append(label)
        print(f"  [FAILED] {label}")
        print(f"  Error : {e}")
        traceback.print_exc()
        print(f"  Skipping to next module...")

print("=" * 58)
print("   Social Media Analytics - Full Pipeline Runner")
print("=" * 58)

# ── Import all modules upfront so Pylance resolves them ─────────
import importlib

def load(module_name):
    """Safely import a module from the modules/ directory."""
    try:
        return importlib.import_module(module_name)
    except ModuleNotFoundError as e:
        print(f"  [IMPORT ERROR] {module_name}: {e}")
        return None

m4  = load('module4_cleaning')
m5  = load('module5_content_performance')
m6  = load('module6_audience_segmentation')
m7  = load('module7_sentiment_analysis')
m8  = load('module8_engagement_tracking')
m9  = load('module9_influencer_analytics')
m10 = load('module10_predictive_analytics')
m12 = load('module12_sql_analytics')
m13 = load('module13_database')
m15 = load('module15_testing')
m17 = load('module17_final_report')

# ── Run each module ──────────────────────────────────────────────
if m4:
    run_module('1/11', 'Module 4  - Data Cleaning',
               m4.clean_data, RAW)

if m5:
    run_module('2/11', 'Module 5  - Content Performance',
               m5.run, CLEAN)

if m6:
    run_module('3/11', 'Module 6  - Audience Segmentation',
               m6.run, CLEAN)

if m7:
    run_module('4/11', 'Module 7  - Sentiment Analysis',
               m7.run, CLEAN)

if m8:
    run_module('5/11', 'Module 8  - Engagement Tracking',
               m8.run, CLEAN)

if m9:
    run_module('6/11', 'Module 9  - Influencer Analytics',
               m9.run, CLEAN)

if m10:
    run_module('7/11', 'Module 10 - Predictive Analytics',
               m10.run, CLEAN)

if m12:
    run_module('8/11', 'Module 12 - SQL Analytics',
               m12.run, CLEAN)

if m13:
    run_module('9/11', 'Module 13 - Database Integration',
               m13.run, CLEAN)

if m15:
    run_module('10/11', 'Module 15 - Testing and Validation',
               m15.run, CLEAN)

if m17:
    run_module('11/11', 'Module 17 - Final Project Report',
               m17.run, CLEAN)

# ── Final summary ────────────────────────────────────────────────
print("\n" + "=" * 58)
print(f"  PIPELINE COMPLETE")
print(f"  Passed : {len(passed)}/11")
print(f"  Failed : {len(failed)}/11")
print("=" * 58)

if passed:
    print("\n  [PASSED]")
    for p in passed:
        print(f"    + {p}")

if failed:
    print("\n  [FAILED] - fix these:")
    for f in failed:
        print(f"    x {f}")
else:
    print("\n  ALL MODULES PASSED!")

print("\n  Output locations:")
print("    Charts   -> outputs/")
print("    Report   -> outputs/FINAL_REPORT.md")
print("    Database -> data/social_media.db")
print("\n  Next steps:")
print("    Dashboard : streamlit run dashboard/app.py")
print("    API       : python api/app.py")
print("=" * 58)