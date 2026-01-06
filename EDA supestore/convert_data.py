import pandas as pd
import xlrd

# Read the XLS file using xlrd engine
print("Reading Excel file...")
workbook = xlrd.open_workbook('Sample - Superstore.xls')
sheet = workbook.sheet_by_index(0)

# Get headers
headers = [sheet.cell_value(0, col) for col in range(sheet.ncols)]

# Get data
data = []
for row in range(1, sheet.nrows):
    row_data = [sheet.cell_value(row, col) for col in range(sheet.ncols)]
    data.append(row_data)

# Create DataFrame
df = pd.DataFrame(data, columns=headers)

print(f"Shape: {df.shape}")
print(f"\nColumns:\n{df.columns.tolist()}")
print(f"\nFirst 3 rows:\n{df.head(3)}")
print(f"\nData types:\n{df.dtypes}")
print(f"\nMissing values:\n{df.isnull().sum()}")

# Save to CSV
df.to_csv('superstore_data.csv', index=False)
print("\n✅ Data successfully converted to superstore_data.csv")
