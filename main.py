import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
import matplotlib.pyplot as plt

# Generate synthetic transaction data
data = {'TransactionID': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        'Items': [['A', 'B', 'C'], ['A', 'B'], ['A', 'C'], ['B', 'C', 'D'], ['A', 'B', 'D'],
                  ['B', 'C'], ['A', 'B', 'C', 'D'], ['A', 'B', 'C'], ['A', 'B', 'D'], ['B', 'C', 'E']]}
df = pd.DataFrame(data)

# Convert transaction data to a one-hot encoded format
def encode_units(x):
    if x <= 0:
        return 0
    if x >= 1:
        return 1

def create_basket(df):
    basket = df['Items'].apply(pd.Series).stack().reset_index(level=1, drop=True)
    basket.name = 'item'
    basket = basket.to_frame().join(df['TransactionID'], how='left')
    return basket

basket = create_basket(df)
basket = pd.get_dummies(basket['item'])
transaction_data = basket.groupby(basket.index).sum()

# Apply the Apriori algorithm to find frequent itemsets
frequent_itemsets = apriori(transaction_data, min_support=0.2, use_colnames=True)

# Generate association rules
rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1)

# Filter rules based on confidence and lift
filtered_rules = rules[(rules['confidence'] >= 0.6) & (rules['lift'] >= 1.2)]

# Sort rules by lift for better insights
filtered_rules = filtered_rules.sort_values('lift', ascending=False)

# Display the top association rules
print("Top Association Rules for Discount Bundles:")
print(filtered_rules[['antecedents', 'consequents', 'support', 'confidence', 'lift']])

# Visualize the relationship between support, confidence, and lift
plt.figure(figsize=(10, 6))
plt.scatter(rules['support'], rules['confidence'], c=rules['lift'], cmap='viridis')
plt.xlabel('Support')
plt.ylabel('Confidence')
plt.title('Association Rules: Support vs. Confidence (Colored by Lift)')
plt.colorbar(label='Lift')
plt.grid(True)
plt.show()

# Example: Recommend a discount bundle based on the rules
if not filtered_rules.empty:
    best_rule = filtered_rules.iloc[0]
    antecedents = ", ".join(best_rule['antecedents'])
    consequents = ", ".join(best_rule['consequents'])
    print(f"\nRecommended Discount Bundle: If customers buy {antecedents}, offer a discount on {consequents}.")
else:
    print("\nNo strong association rules found based on the current data and thresholds.")