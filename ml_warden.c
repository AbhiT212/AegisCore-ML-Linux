#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/sched/signal.h>
#include <linux/sched/cputime.h> // For CPU accounting
#include <linux/kthread.h>
#include <linux/delay.h>
#include <linux/mm.h>
#include "warden_policy.h" // Your AI Header

static struct task_struct *warden_thread;

static int warden_scan(void *data) {
    struct task_struct *p;
    int cpu_usage, ram_usage, action;
    u64 utime, stime, total_time_ns, elapsed_ns;
    u64 start_time_ns;

    pr_info("WARDEN: 🔴 LIVE MODE ACTIVE. Scanning real CPU/RAM usage...\n");

    while (!kthread_should_stop()) {
        rcu_read_lock(); // Lock the process list for safety
        
        for_each_process(p) {
            // --- 🛡️ SAFETY WHITELIST 🛡️ ---
            // 1. Skip Kernel Threads (PF_KTHREAD)
            // 2. Skip Init (PID 1)
            // 3. Skip Root Processes (uid=0) to prevent crashing the OS
            if (p->flags & PF_KTHREAD || p->pid == 1 || __kuid_val(task_uid(p)) == 0) continue;

            // --- 1. REAL RAM USAGE (RSS in MB) ---
            if (p->mm) {
                ram_usage = (get_mm_rss(p->mm) * PAGE_SIZE) / (1024 * 1024);
            } else {
                ram_usage = 0;
            }

            // --- 2. REAL CPU USAGE (Average over lifetime) ---
            // Convert tick-based accounting to nanoseconds
            utime = p->utime;
            stime = p->stime;
            total_time_ns = utime + stime;

            // Get how long the process has been alive
            start_time_ns = p->start_boottime;
            elapsed_ns = ktime_get_boottime_ns() - start_time_ns;

            if (elapsed_ns > 0) {
                // Calculation: (CPU_Time_Used / Total_Alive_Time) * 100
                // We use integer math (multiply by 100 first)
                cpu_usage = (int)((total_time_ns * 100) / elapsed_ns);
            } else {
                cpu_usage = 0;
            }

            // --- 3. AI INFERENCE ---
            // Now we pass REAL data to your trained Decision Tree
            action = should_kill(cpu_usage, ram_usage);

            if (action == 1) {
                // LOG IT
                pr_alert("WARDEN: ⚔️ DETECTED THREAT! PID: %d (%s) | CPU: %d%% | RAM: %dMB\n", 
                         p->pid, p->comm, cpu_usage, ram_usage);
                
                // KILL IT (Uncomment next line to enable lethal force)
                // send_sig(SIGKILL, p, 0); 
            }
        }
        
        rcu_read_unlock();
        msleep(2000); // Scan every 2 seconds
    }
    return 0;
}

static int __init warden_init(void) {
    warden_thread = kthread_run(warden_scan, NULL, "ml_warden");
    return 0;
}

static void __exit warden_exit(void) {
    if (warden_thread) kthread_stop(warden_thread);
    pr_info("WARDEN: Sentinel Stopped.\n");
}

module_init(warden_init);
module_exit(warden_exit);
MODULE_LICENSE("GPL");
