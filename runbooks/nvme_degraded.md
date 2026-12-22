# Runbook: NVMe Drive I/O Latency Degradation (`ERR_504_NVME_DEGRADED`)

- **Service:** storage-node
- **Severity:** P1

## Symptoms

Kernel logs emit `blk_update_request: I/O error` on `nvme0n1` with write latency exceeding 40ms.

## Root Cause

NAND flash wear exhaustion, controller thermal throttling, or PCIe link reset causing I/O queue saturation.

## Diagnostic Steps

1. Inspect SMART health counters via `nvme smart-log /dev/nvme0n1` and `smartctl -a /dev/nvme0n1`.
2. Measure active queue depth and await time with `iostat -xz 1 3`.

## Safe Remediation

1. Cordon the storage node (`kubectl cordon <node>`) to halt new volume placements.
2. Trigger storage pool replica failover before draining active workloads.
