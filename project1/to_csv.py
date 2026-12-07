from datasets import load_dataset

ds = load_dataset("bitext/Bitext-customer-support-llm-chatbot-training-dataset", split="train")
df = ds.to_pandas()
df.to_csv("project1/data/bitext_full.csv", index=False)

print(df.shape)                       # kitni rows, kitne columns
print(df.head(10).to_string())        # pehli 10 rows