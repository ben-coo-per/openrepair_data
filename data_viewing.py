import pandas as pd
import pprint

df = pd.read_csv('aggregate_data/OpenRepairData_v0.3_aggregate_202507.csv')
sample = df.sample(n=100, random_state=42)
sample.to_csv('sample_data.csv',index=False)