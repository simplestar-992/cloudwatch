#!/usr/bin/env python3
"""
CloudWatch CLI - AWS CloudWatch monitoring
Get metrics and alarms
"""
import sys
import os
import boto3
import json
from datetime import datetime, timedelta

def list_metrics(namespace=None):
    cw = boto3.client('cloudwatch')
    kwargs = {}
    if namespace:
        kwargs['Namespace'] = namespace
    metrics = cw.list_metrics(**kwargs)['Metrics']
    for m in metrics:
        print(f"{m.get('Namespace', 'N/A'):<30} {m.get('MetricName', 'N/A'):<30}")
        for dim in m.get('Dimensions', []):
            print(f"  {dim['Name']}={dim['Value']}")

def get_metric_statistics(namespace, metric_name, hours=1, period=60):
    cw = boto3.client('cloudwatch')
    end = datetime.utcnow()
    start = end - timedelta(hours=hours)
    
    stats = cw.get_metric_statistics(
        Namespace=namespace,
        MetricName=metric_name,
        StartTime=start.isoformat(),
        EndTime=end.isoformat(),
        Period=period,
        Statistics=['Average', 'Maximum', 'Minimum']
    )['Datapoints']
    
    for point in sorted(stats, key=lambda x: x['Timestamp']):
        print(f"{point['Timestamp']} Avg:{point['Average']:.2f} Max:{point['Maximum']:.2f}")

def list_alarms():
    cw = boto3.client('cloudwatch')
    for alarm in cw.describe_alarms()['MetricAlarms']:
        state = alarm['StateValue']
        name = alarm['AlarmName']
        print(f"[{state}] {name}")

def main():
    if len(sys.argv) < 2:
        print("Usage: cloudwatch <metrics|stats|alarms> [args]")
        sys.exit(1)
    
    cmd = sys.argv[1]
    if cmd == "metrics":
        list_metrics(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "stats" and len(sys.argv) > 3:
        get_metric_statistics(sys.argv[2], sys.argv[3])
    elif cmd == "alarms":
        list_alarms()

if __name__ == "__main__":
    main()
