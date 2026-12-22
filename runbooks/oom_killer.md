# Runbook: Linux Kernel OOM Killer Termination (`OOM_KILLER_TRIGGERED`)

- **Service:** ingest-worker
- **Severity:** P2

## Symptoms

Kernel log reports `Out of memory: Killed process` with `anon-rss` approaching container or host memory limits.

## Root Cause

Unbounded in-memory batch buffering during traffic spikes or a Python memory leak exceeding cgroup limits.

## Diagnostic Steps

1. Inspect container memory usage and cgroup limits via `cat /sys/fs/fs/cgroup/memory.max` and `dmesg -T | grep -i oom`.
2. Check ingestion batch size configuration and active worker concurrency.

## Safe Remediation

1. Restart the affected worker process and reduce max batch size by 50% until memory profiles stabilize.
2. Enable heap profiling (`tracemalloc`) on a single canary worker before scaling back up.
