
import pandas as pd
import matplotlib.pyplot as plt

# Load generated dataset
df = pd.read_csv("data/generated/generated_transactions.csv")

# Remove missing amounts for plotting
amounts = df["amount"].dropna()

# Plot transaction amount distribution
plt.figure(figsize=(10, 5))

plt.hist(amounts, bins=50, edgecolor="black")

plt.title("Distribution of Transaction Amounts")
plt.xlabel("Transaction Amount")
plt.ylabel("Number of Transactions")

plt.tight_layout()
plt.show()
