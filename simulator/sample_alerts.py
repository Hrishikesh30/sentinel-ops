SAMPLE_ALERTS = [
    {
        "alert_id": "ALT-1001",
        "service": "storage-node-04",
        "raw_log": "kernel: blk_update_request: I/O error, dev nvme0n1, sector 8842104 op 0x1:(WRITE) ERR_504_NVME_DEGRADED latency=54ms",
    },
    {
        "alert_id": "ALT-1002",
        "service": "telemetry-broker-02",
        "raw_log": "RabbitMQ consumer_tag=worker-7 timeout after 60000ms; unacked_messages=64200; ERR_QUEUE_CONSUMER_STALL",
    },
    {
        "alert_id": "ALT-1003",
        "service": "ingest-worker-11",
        "raw_log": "Out of memory: Killed process 4812 (python3) total-vm:8392100kB, anon-rss:7910400kB, file-rss:1200kB",
    },
]