# AegisCore (Linux Kernel Module)

**AegisCore** is a Linux Kernel Module that uses an embedded Machine Learning model (Decision Tree) to detect and manage runaway processes in real-time.

Unlike standard user-space tools, this runs directly in **Kernel Space**, monitoring `task_struct` metrics with near-zero overhead.

---

##  Features

- **Kernel-Level ML**  
  Transpiles Scikit-Learn Decision Trees into optimized C headers.

- **Ultra-Low Overhead**  
  Model logic compiles into raw assembly instructions (`CMP` / `JMP`)  
  ⚡ < 50ns per inference

- **Resilient Kernel Thread**  
  Runs as a high-priority `kthread`, surviving system freezes.

- **Virtualization Agnostic**  
  Works on:
  - Virtual Machines
  - Bare Metal
    

---

##  Installation

### 1️⃣ Install Dependencies

```bash
sudo apt update
sudo apt install -y build-essential linux-headers-$(uname -r) python3-pip python3-venv stress-ng
```

### 2️⃣ Setup Python Environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install pandas numpy scikit-learn
```

---

## 🛠️ Usage Guide

### 🔹 Step 1: Generate Synthetic Data

Creates a dataset of 10,000 process snapshots  
(Idle, Compute, Memory Leaks)

```bash
python3 generate_dataset.py
```

### 🔹 Step 2: Train & Transpile Model

Trains the Decision Tree and converts logic to `warden_policy.h`

```bash
python3 train_warden.py
```

Before deployment, validate model performance:

```bash
python3 validate_model.py
```

### 🔹 Step 3: Compile Kernel Module

Builds the `ml_warden.ko` object:

```bash
make
```

### 🔹 Step 4: Load the Warden

Insert the module into the running kernel:

```bash
sudo insmod ml_warden.ko
```

### 🔹 Step 5: Monitor & Verify

View real-time logs from the kernel ring buffer:

```bash
sudo dmesg -w
```

---

##  Testing

Use `stress-ng` to simulate system load and verify Warden response.

### Simulate High CPU Load (Safe)

```bash
stress-ng --cpu 2 --timeout 10s
```

### Simulate Memory Pressure (May Trigger Kill)

```bash
stress-ng --vm 1 --vm-bytes 1G --timeout 10s
```

---

## ⚠️ Disclaimer

This is a **Kernel Mode** application.

It has the power to:
- Kill processes
- Modify system behavior
- Potentially crash the system if modified incorrectly

Always develop and test inside a Virtual Machine before deploying to production systems.
