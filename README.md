# Automated EC2 Backup and Disaster Recovery Using AWS Backup

BCA final-year project at Larsen & Toubro (L&T) - Milestone 1 (Foundation).

Automates daily backups of an Amazon EC2 workload with AWS Backup, copies recovery points to a second region, and restores the workload there after a simulated instance failure to measure RTO.

## Architecture

```mermaid
flowchart LR
  subgraph P["Primary region: ap-south-1 (Mumbai)"]
    EC2["EC2 t3.micro<br/>Amazon Linux 2023<br/>Flask + SQLite"]
    ROOT["EBS root volume"]
    DATA["EBS data volume<br/>mounted at /data"]
    AB["AWS Backup<br/>daily plan, 7-day retention"]
    V1["Backup vault<br/>dr-primary-vault"]
    EC2 --- ROOT
    EC2 --- DATA
    AB --> V1
  end
  subgraph S["Secondary region: ap-southeast-1 (Singapore)"]
    V2["Backup vault<br/>dr-secondary-vault"]
    R["Restored EC2<br/>(manual restore)"]
    V2 --> R
  end
  EC2 -. protected by .-> AB
  V1 -- "cross-region copy" --> V2
```

This is backup-and-restore disaster recovery. It is not live replication and not automatic failover.

## Environment

| Item | Value |
|---|---|
| Primary region | ap-south-1 (Mumbai) |
| Secondary region | ap-southeast-1 (Singapore) |
| OS | Amazon Linux 2023 |
| Instance type | t3.micro |
| Storage | 8 GiB gp3 root + 4 GiB gp3 data volume (xfs, /data) |
| Application | Python Flask + SQLite (/data/app/app.db) |
| Backup service | AWS Backup, daily, 7-day retention, cross-region copy |

## Repository contents

- `app.py` - Flask application (home, dashboard, add record, records list)
- `flaskapp.service` - systemd unit (starts the app after reboot)

## Setup summary

1. Launch EC2 in Mumbai, open ports 22 and 5000 in the security group.
2. Create and attach a 4 GiB gp3 volume, format as xfs, mount at /data, persist in /etc/fstab.
3. Create a venv in /data/app, install Flask, copy app.py, install flaskapp.service, enable it.
4. Create vaults in both regions, then an AWS Backup plan with a daily rule, 7-day retention and a copy rule to Singapore.
5. Assign the EC2 instance to the plan.

## Disaster recovery test

1. Confirm the backup job and copy job show Completed and the Singapore vault holds the recovery point.
2. Record the record count and failure time (T0), then terminate the primary instance.
3. Restore the recovery point in Singapore (VPC, subnet, security group, instance type).
4. Verify /data is mounted, the service is running, old records exist, and new records can be added.
5. Record T1 when the application responds.

RTO = T1 - T0. RPO = T0 - recovery point creation time.

## Results

To be filled with measured values after the test.

## Limitations

- Daily backups can lose data written after the latest recovery point.
- Restore is manual and needs networking, security group, IAM and KMS settings.
- The test simulates an instance-level failure, not a full regional outage.
