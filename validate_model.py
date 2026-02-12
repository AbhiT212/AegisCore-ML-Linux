import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeRegressor, _tree
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix

# 1. Load Data
print("📊 Loading Synthetic Process Data...")
try:
    df = pd.read_csv("process_data.csv")
except FileNotFoundError:
    print("❌ Error: process_data.csv not found. Run generate_dataset.py first!")
    exit(1)

X = df[['cpu_usage', 'ram_usage']].values
y = df['kill'].values

# 2. Split Data (Standard 80/20 Split)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3. Train Model
# max_depth=5 prevents overfitting while handling complex boundaries
dt = DecisionTreeRegressor(max_depth=5).fit(X_train, y_train)

# 4. Predict & Evaluate
preds = dt.predict(X_test)
# Convert regression float outputs (0.0 to 1.0) to binary decisions (0 or 1)
preds_binary = [1 if p > 0.5 else 0 for p in preds]

acc = accuracy_score(y_test, preds_binary)
prec = precision_score(y_test, preds_binary)
rec = recall_score(y_test, preds_binary)
cm = confusion_matrix(y_test, preds_binary)

print("\n--- 🛡️ MODEL REPORT CARD 🛡️ ---")
print(f"✅ Accuracy:  {acc:.4f} (Overall correctness)")
print(f"🎯 Precision: {prec:.4f} (If we kill, is it actually a virus?) -> CRITICAL")
print(f"🔍 Recall:    {rec:.4f} (Did we catch all viruses?)")
print("\n--- CONFUSION MATRIX ---")
print(f"Safe Processes correctly ignored: {cm[0][0]}")
print(f"Viruses correctly killed:       {cm[1][1]}")
print(f"Viruses missed (False Neg):     {cm[1][0]}")
print(f"Safe Apps KILLED (False Pos):   {cm[0][1]}  <-- MUST BE ZERO for Stability")

# 5. Safety Check
if prec < 0.95:
    print("\n❌ SAFETY FAILURE: Precision is too low. We risk killing safe apps.")
    print("   Aborting C-Header generation.")
    exit(1)

# 6. Export to C (Same logic as before)
def tree_to_c(tree):
    tree_ = tree.tree_
    lines = ["static int should_kill(int cpu, int ram) {"]
    
    def recurse(node, depth):
        indent = "    " * (depth + 1)
        if tree_.feature[node] != _tree.TREE_UNDEFINED:
            feat = "cpu" if tree_.feature[node] == 0 else "ram"
            threshold = int(tree_.threshold[node])
            lines.append(f"{indent}if ({feat} <= {threshold}) {{")
            recurse(tree_.children_left[node], depth + 1)
            lines.append(f"{indent}}} else {{")
            recurse(tree_.children_right[node], depth + 1)
            lines.append(f"{indent}}}")
        else:
            action = 1 if tree_.value[node][0][0] > 0.5 else 0
            lines.append(f"{indent}return {action};")

    recurse(0, 0)
    lines.append("    return 0;")
    lines.append("}")
    return "\n".join(lines)

print("\n💾 Precision acceptable. Generating C Header...")
with open("warden_policy.h", "w") as f:
    f.write(tree_to_c(dt))

print("✅ warden_policy.h updated successfully.")
