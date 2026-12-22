# Runbook: RabbitMQ Consumer Timeout & Queue Stall (`ERR_QUEUE_CONSUMER_STALL`)

- **Service:** telemetry-broker
- **Severity:** P2

## Symptoms

Broker logs report `consumer_tag` timeout after 60000ms with `unacked_messages` exceeding 50,000.

## Root Cause

Downstream consumer worker deadlock or slow database writes preventing message acknowledgments (`basic.ack`) within the broker `consumer_timeout` window.

## Diagnostic Steps

1. Check unacknowledged message depth and consumer prefetch counts via `rabbitmqctl list_queues name messages_ready messages_unacknowledged`.
2. Inspect consumer worker thread dumps and downstream DB connection pool saturation.

## Safe Remediation

1. Restart stalled consumer workers gracefully to requeue unacknowledged messages.
2. Temporarily lower consumer `prefetch_count` to prevent single-worker memory overload.
