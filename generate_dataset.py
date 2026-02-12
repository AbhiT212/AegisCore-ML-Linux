import numpy as np
import pandas as pd

def generate_data(n_samples=10000):
    np.random.seed(42)
    
    # --- Define Process Behaviors (Clusters) ---
    
    # 1. Idle Background Processes (Safe)
    # CPU: 0-10%, RAM: 0-100MB
    idle_cpu = np.random.normal(5, 2, n_samples // 4)
    idle_ram = np.random.normal(50, 20, n_samples // 4)
    idle_labels = np.zeros(n_samples // 4)

    # 2. Compute Jobs (Safe - e.g., GCC, Video Encoding)
    # CPU: 70-100%, RAM: 200-800MB
    comp_cpu = np.random.normal(85, 10, n_samples // 4)
    comp_ram = np.random.normal(500, 100, n_samples // 4)
    comp_labels = np.zeros(n_samples // 4)

    # 3. Memory Stores/Databases (Safe - e.g., Redis, Chrome Tabs)
    # CPU: 5-20%, RAM: 1000-4000MB
    db_cpu = np.random.normal(10, 5, n_samples // 4)
    db_ram = np.random.normal(2500, 500, n_samples // 4)
    db_labels = np.zeros(n_samples // 4)

    # 4. MALWARE / Runaway Leaks (KILL)
    # CPU: >50% AND RAM: >1500MB (Heuristic for this demo)
    mal_cpu = np.random.normal(80, 15, n_samples // 4)
    mal_ram = np.random.normal(3000, 800, n_samples // 4)
    mal_labels = np.ones(n_samples // 4)

    # --- Combine & Shuffle ---
    cpu = np.concatenate([idle_cpu, comp_cpu, db_cpu, mal_cpu])
    ram = np.concatenate([idle_ram, comp_ram, db_ram, mal_ram])
    labels = np.concatenate([idle_labels, comp_labels, db_labels, mal_labels])

    # Clip values to realistic bounds
    cpu = np.clip(cpu, 0, 100)
    ram = np.clip(ram, 0, 32000) # Max 32GB

    # Create DataFrame
    df = pd.DataFrame({'cpu_usage': cpu, 'ram_usage': ram, 'kill': labels})
    
    # Save to CSV
    df.to_csv("process_data.csv", index=False)
    print(f"✅ Generated {len(df)} synthetic process snapshots.")

if __name__ == "__main__":
    generate_data()
