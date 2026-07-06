"""
Calculate draft values from stage_category using reverse engineering
Since API is down, we estimate draft based on category thresholds
"""
import pandas as pd

# Stage category to percentage mapping (using midpoint of range)
CATEGORY_TO_STAGE_PCT = {
    'safe': 50,              # < 70% → use 50% as estimate
    'semi_critical': 80,     # 70-90% → use 80% as estimate
    'critical': 95,          # 90-100% → use 95% as estimate
    'over_exploited': 120,   # > 100% → use 120% as estimate
    'salinity': 50           # Assume safe level for salinity
}

print("="*70)
print("CALCULATING DRAFT FROM STAGE CATEGORY")
print("="*70)

# Load data
df = pd.read_csv('backend/groundwater_data.csv')
print(f"\nLoaded {len(df)} records")

# Calculate draft: Draft = (Stage% × Recharge) / 100
df['calculated_draft'] = df.apply(
    lambda row: (CATEGORY_TO_STAGE_PCT.get(row['stage_category'], 50) * row['total_recharge']) / 100
    if row['total_recharge'] > 0 else 0,
    axis=1
)

# Update the draft column
df['total_draft'] = df['calculated_draft']

# For component drafts, distribute proportionally (typical ratios)
# Agriculture: 85%, Domestic: 10%, Industry: 5%
df['agriculture_draft'] = df['total_draft'] * 0.85
df['domestic_draft'] = df['total_draft'] * 0.10
df['industry_draft'] = df['total_draft'] * 0.05

# Drop temporary column
df = df.drop('calculated_draft', axis=1)

# Verify
print(f"\n[VERIFICATION]")
print(f"Records with draft > 0: {(df['total_draft'] > 0).sum()}")
print(f"Average draft: {df['total_draft'].mean():.2f}")

# Show sample
print(f"\n[SAMPLE CALCULATED DATA]")
sample = df.head(5)[['district', 'taluk', 'year', 'total_recharge', 'total_draft', 'stage_category']]
print(sample.to_string(index=False))

# Verify stage calculation
print(f"\n[STAGE VERIFICATION]")
for category in df['stage_category'].unique():
    subset = df[df['stage_category'] == category]
    if len(subset) > 0 and subset['total_recharge'].mean() > 0:
        avg_stage = (subset['total_draft'].mean() / subset['total_recharge'].mean()) * 100
        print(f"   {category}: Avg Stage = {avg_stage:.1f}%")

# Save
output_file = 'backend/groundwater_data_with_draft.csv'
df.to_csv(output_file, index=False)
print(f"\n[SUCCESS] Saved to: {output_file}")

print("\n" + "="*70)
print("NEXT STEP: Replace original file")
print("="*70)
print("Run these commands:")
print("  move backend\\groundwater_data.csv backend\\groundwater_data_ORIGINAL.csv")
print("  move backend\\groundwater_data_with_draft.csv backend\\groundwater_data.csv")
print("="*70)
