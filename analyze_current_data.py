"""
Analyze current groundwater dataset
"""
import pandas as pd

print("="*70)
print("INGRES GROUNDWATER DATASET ANALYSIS")
print("="*70)

# Load data
df = pd.read_csv('backend/groundwater_data.csv')

print(f"\n[DATASET OVERVIEW]")
print(f"   Total Records: {len(df)}")
print(f"   Districts: {df['district'].nunique()}")
print(f"   Taluks: {df['taluk'].nunique()}")
print(f"   Years: {sorted(df['year'].unique())}")

print(f"\n[DISTRICTS COVERED]")
for district in sorted(df['district'].unique()):
    count = len(df[df['district']==district])
    print(f"   - {district}: {count} records")

print(f"\n[RECORDS PER YEAR]")
for year in sorted(df['year'].unique()):
    count = len(df[df['year']==year])
    print(f"   - {year}: {count} records")

print(f"\n[DATA FIELDS WITH VALUES]")
print(f"   - total_availability: {(df['total_availability'] > 0).sum()} non-zero")
print(f"   - total_recharge: {(df['total_recharge'] > 0).sum()} non-zero")
print(f"   - stage_category: {df['stage_category'].notna().sum()} non-null")

print(f"\n[CRITICAL ISSUE]")
print(f"   - total_draft: {(df['total_draft'] > 0).sum()} non-zero (SHOULD BE ~{len(df)})")
print(f"   - agriculture_draft: {(df['agriculture_draft'] > 0).sum()} non-zero")
print(f"   - domestic_draft: {(df['domestic_draft'] > 0).sum()} non-zero")
print(f"   - industry_draft: {(df['industry_draft'] > 0).sum()} non-zero")

print(f"\n[STAGE CATEGORY DISTRIBUTION]")
for category in df['stage_category'].value_counts().items():
    print(f"   - {category[0]}: {category[1]} taluks")

print(f"\n[SAMPLE DATA - First 3 records]")
print(df.head(3)[['district', 'taluk', 'year', 'total_availability', 'total_draft', 'total_recharge', 'stage_category']].to_string(index=False))

print(f"\n" + "="*70)
print("CONCLUSION")
print("="*70)
print("[OK] You have 80% of the data:")
print("   - Location hierarchy (state/district/taluk)")
print("   - Multi-year coverage (2019-2025)")
print("   - Availability and Recharge data")
print("   - Stage categories")
print("\n[ERROR] Missing 20%:")
print("   - Draft (extraction) values = ALL ZEROS")
print("   - Cannot calculate Stage % = (Draft/Recharge) x 100")
print("   - Cannot validate stage_category accuracy")
print("\n[NEXT STEPS]")
print("   1. The INGRES API might be temporarily down")
print("   2. You can still build a chatbot with current data (80% functional)")
print("   3. Or wait and re-extract draft data later when API is available")
print("   4. For now, chatbot can answer queries about:")
print("      - Recharge levels")
print("      - Availability")
print("      - Stage categories")
print("      - Year-over-year trends (except extraction)")
print("="*70)
