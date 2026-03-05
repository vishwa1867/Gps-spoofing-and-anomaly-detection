import pandas as pd

# Load your data
df = pd.read_csv('AV-GPS-Dataset-1.csv')

# Print the list of columns
print(df.columns.tolist())