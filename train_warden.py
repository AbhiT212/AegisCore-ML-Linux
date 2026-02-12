import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeRegressor, _tree

# 1. Load the Big Data
print("⏳ Loading dataset...")
df = pd.read_csv("process_data.csv")
X = df[['cpu_usage', 'ram_usage']].values
y = df['kill'].values

# 2. Train the Model (Deeper tree for complex data)
print("🧠 Training Decision Tree...")
# max_depth=5 allows for more nuanced decisions (e.g., protecting Databases)
dt = DecisionTreeRegressor(max_depth=5).fit(X, y)

# 3. Transpile to C
def tree_to_c(tree):
    tree_ = tree.tree_
    lines = ["static int should_kill(int cpu, int ram) {"]
    
    def recurse(node, depth):
        indent = "    " * (depth + 1)
        if tree_.feature[node] != _tree.TREE_UNDEFINED:
            # Feature 0 is CPU, Feature 1 is RAM
            feat = "cpu" if tree_.feature[node] == 0 else "ram"
            threshold = int(tree_.threshold[node])
            
            lines.append(f"{indent}if ({feat} <= {threshold}) {{")
            recurse(tree_.children_left[node], depth + 1)
            lines.append(f"{indent}}} else {{")
            recurse(tree_.children_right[node], depth + 1)
            lines.append(f"{indent}}}")
        else:
            # Leaf node: Return prediction (0 or 1)
            # We round the prediction because Regression might give 0.99 or 0.01
            action = 1 if tree_.value[node][0][0] > 0.5 else 0
            lines.append(f"{indent}return {action};")

    recurse(0, 0)
    lines.append("    return 0;")
    lines.append("}")
    return "\n".join(lines)

print("💾 Generating C Header...")
with open("warden_policy.h", "w") as f:
    f.write(tree_to_c(dt))

print("✅ warden_policy.h updated with Big Data logic.")

