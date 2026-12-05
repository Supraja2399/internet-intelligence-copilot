"""Generate the synthetic Meridian SOC knowledge base, tickets, findings, assets.

All content is fictional and synthetic: a made-up security team ("Meridian
SOC"), invented hosts, TEST-NET IP addresses (192.0.2.x / 198.51.100.x /
203.0.113.x, reserved for documentation), invented .example domains, and
invented vulnerability IDs (MVD-2026-####). Nothing here is real Censys data,
a real host, a real CVE, or a real company.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "synthetic"

KB: list[dict] = [
    # --- exposure findings (DOC-01..DOC-10) ---
    {
        "id": "DOC-01",
        "title": "Exposed administrative console triage",
        "category": "exposure-finding",
        "text": "An exposed administrative console on host webadmin-01.meridian-internal.example at 192.0.2.14 accepts login attempts from the public internet. The console exposes the Meridian SOC asset inventory dashboard without network allowlisting. Triage guidance: treat any internet-reachable administrative console as high severity. Containment is to restrict the console to the Meridian SOC allowlist and require multi-factor authentication.",
    },
    {
        "id": "DOC-02",
        "title": "Open database port exposure",
        "category": "exposure-finding",
        "text": "Finding MVD-2026-0102 records an open database port on host db-replica-03.meridian-internal.example at 198.51.100.27. The database listener answers unauthenticated connection probes from the public internet. Triage guidance: treat an internet-reachable database port as critical severity. Containment is to close the public database port and move the replica behind the internal firewall.",
    },
    {
        "id": "DOC-03",
        "title": "Expired TLS certificate exposure",
        "category": "exposure-finding",
        "text": "Host portal-02.meridian-internal.example at 203.0.113.41 serves an expired TLS certificate on its public web service. Browsers warn visitors that the certificate expired and the connection cannot be trusted. Triage guidance: treat an expired TLS certificate on a customer-facing host as medium severity. Remediation is to renew the TLS certificate through the Meridian SOC certificate runbook and verify the chain.",
    },
    {
        "id": "DOC-04",
        "title": "Unpatched VPN gateway vulnerability",
        "category": "exposure-finding",
        "text": "Finding MVD-2026-0117 records an unpatched VPN gateway on host vpn-edge-01.meridian-internal.example at 192.0.2.58. The gateway runs a software version with a known remote code execution vulnerability. Triage guidance: treat an unpatched internet-facing VPN gateway as critical severity. Remediation is to patch the VPN gateway during the next maintenance window and re-scan the gateway afterwards.",
    },
    {
        "id": "DOC-05",
        "title": "Public cloud storage bucket exposure",
        "category": "exposure-finding",
        "text": "A public cloud storage bucket named meridian-soc-reports-example contains Meridian SOC exposure reports readable by anyone on the internet. The bucket policy grants public read access to archived scan reports. Triage guidance: treat a public storage bucket containing internal reports as high severity. Remediation is to remove public read access from the bucket and audit the access logs.",
    },
    {
        "id": "DOC-06",
        "title": "Default credentials on network device",
        "category": "exposure-finding",
        "text": "Finding MVD-2026-0129 records default credentials still active on a network switch at 198.51.100.83 in the Meridian SOC lab network. The switch accepts the vendor default username and password over its management interface. Triage guidance: treat default credentials on a network device as high severity. Remediation is to rotate the credentials immediately and disable password-only management access.",
    },
    {
        "id": "DOC-07",
        "title": "Exposed file transfer service",
        "category": "exposure-finding",
        "text": "Host files-04.meridian-internal.example at 203.0.113.92 runs a file transfer service that allows anonymous uploads from the public internet. Anonymous uploads can fill the disk and host unwanted content. Triage guidance: treat an anonymous file transfer service as medium severity. Remediation is to disable anonymous uploads and require authenticated access for the file transfer service.",
    },
    {
        "id": "DOC-08",
        "title": "Dangling DNS record takeover risk",
        "category": "exposure-finding",
        "text": "A dangling DNS record for archive.meridian-internal.example still points at a decommissioned cloud host that no longer belongs to Meridian SOC. An attacker could claim the abandoned host and serve content under the Meridian SOC subdomain. Triage guidance: treat a dangling DNS record as high severity. Remediation is to delete the dangling DNS record and verify the subdomain no longer resolves.",
    },
    {
        "id": "DOC-09",
        "title": "Exposed source code repository",
        "category": "exposure-finding",
        "text": "Finding MVD-2026-0144 records an exposed source code repository on host git-02.meridian-internal.example at 192.0.2.77. The repository is reachable without authentication and contains internal deployment scripts. Triage guidance: treat an exposed source code repository as high severity. Remediation is to require authentication for the repository and rotate any credentials found in the deployment scripts.",
    },
    {
        "id": "DOC-10",
        "title": "Weak SSH configuration on bastion host",
        "category": "exposure-finding",
        "text": "The bastion host bastion-01.meridian-internal.example at 198.51.100.19 allows password authentication for SSH instead of key-only authentication. Password authentication exposes the bastion host to credential guessing from the internet. Triage guidance: treat password SSH authentication on a bastion host as medium severity. Remediation is to disable password authentication and enforce key-only SSH access on the bastion host.",
    },
    # --- asset inventory notes (DOC-11..DOC-18) ---
    {
        "id": "DOC-11",
        "title": "Asset inventory: webadmin-01",
        "category": "asset-inventory",
        "text": "Asset webadmin-01.meridian-internal.example at 192.0.2.14 is owned by the Meridian SOC platform team. The asset runs the internal asset inventory dashboard and is classified as an internal administrative host. The asset owner is the platform team lead, and the asset review cadence is monthly.",
    },
    {
        "id": "DOC-12",
        "title": "Asset inventory: vpn-edge-01",
        "category": "asset-inventory",
        "text": "Asset vpn-edge-01.meridian-internal.example at 192.0.2.58 is owned by the Meridian SOC network team. The asset is the primary VPN gateway for remote analysts and is classified as internet-facing infrastructure. The asset owner is the network team lead, and the asset review cadence is weekly.",
    },
    {
        "id": "DOC-13",
        "title": "Asset inventory: db-replica-03",
        "category": "asset-inventory",
        "text": "Asset db-replica-03.meridian-internal.example at 198.51.100.27 is owned by the Meridian SOC data team. The asset is a read replica of the exposure findings database and is classified as internal data infrastructure. The asset owner is the data team lead, and the asset review cadence is monthly.",
    },
    {
        "id": "DOC-14",
        "title": "Asset inventory: bastion-01",
        "category": "asset-inventory",
        "text": "Asset bastion-01.meridian-internal.example at 198.51.100.19 is owned by the Meridian SOC platform team. The asset is the jump host for administrative access to the internal network and is classified as internet-facing infrastructure. The asset owner is the platform team lead, and the asset review cadence is weekly.",
    },
    {
        "id": "DOC-15",
        "title": "Asset inventory: portal-02",
        "category": "asset-inventory",
        "text": "Asset portal-02.meridian-internal.example at 203.0.113.41 is owned by the Meridian SOC product team. The asset serves the public analyst portal and is classified as customer-facing infrastructure. The asset owner is the product team lead, and the asset review cadence is monthly.",
    },
    {
        "id": "DOC-16",
        "title": "Asset inventory: git-02",
        "category": "asset-inventory",
        "text": "Asset git-02.meridian-internal.example at 192.0.2.77 is owned by the Meridian SOC engineering team. The asset hosts internal source code repositories and is classified as internal development infrastructure. The asset owner is the engineering team lead, and the asset review cadence is monthly.",
    },
    {
        "id": "DOC-17",
        "title": "Asset inventory: files-04",
        "category": "asset-inventory",
        "text": "Asset files-04.meridian-internal.example at 203.0.113.92 is owned by the Meridian SOC operations team. The asset runs the internal file transfer service and is classified as internal operations infrastructure. The asset owner is the operations team lead, and the asset review cadence is monthly.",
    },
    {
        "id": "DOC-18",
        "title": "Asset inventory coverage policy",
        "category": "asset-inventory",
        "text": "The Meridian SOC asset inventory must list every internet-facing host, every internal server, and every cloud storage bucket. New assets must be added to the inventory within one business day of deployment. Assets missing from the inventory are flagged as unknown assets and assigned to the platform team for review.",
    },
    # --- threat-intel summaries (DOC-19..DOC-26) ---
    {
        "id": "DOC-19",
        "title": "Threat intel: credential stuffing campaign",
        "category": "threat-intel",
        "text": "Threat intel summary TI-2026-031 describes a credential stuffing campaign targeting internet-reachable administrative consoles. Attackers reuse leaked username and password pairs against login pages that lack multi-factor authentication. Mitigation is to enforce multi-factor authentication on every administrative console and monitor failed login attempts.",
    },
    {
        "id": "DOC-20",
        "title": "Threat intel: ransomware group targeting VPN gateways",
        "category": "threat-intel",
        "text": "Threat intel summary TI-2026-038 describes a ransomware group exploiting unpatched VPN gateways to gain initial access. The group scans the internet for VPN gateways running vulnerable software versions and deploys ransomware within days. Mitigation is to patch VPN gateways promptly and monitor VPN gateway authentication logs for unusual sessions.",
    },
    {
        "id": "DOC-21",
        "title": "Threat intel: subdomain takeover activity",
        "category": "threat-intel",
        "text": "Threat intel summary TI-2026-044 describes attackers claiming dangling DNS records to serve phishing pages under trusted subdomains. The attackers register the abandoned cloud host and host lookalike login pages. Mitigation is to audit DNS records monthly and delete any dangling DNS record the same day it is found.",
    },
    {
        "id": "DOC-22",
        "title": "Threat intel: exposed database scanning",
        "category": "threat-intel",
        "text": "Threat intel summary TI-2026-052 describes internet-wide scanning for open database ports by opportunistic attackers. Scanners probe database ports continuously and attempt unauthenticated connections within minutes of exposure. Mitigation is to block database ports at the firewall and alert on any database port that becomes internet-reachable.",
    },
    {
        "id": "DOC-23",
        "title": "Threat intel: public bucket data theft",
        "category": "threat-intel",
        "text": "Threat intel summary TI-2026-057 describes attackers harvesting data from public cloud storage buckets. The attackers list bucket contents, download internal reports, and use the contents for targeted phishing. Mitigation is to deny public read access on every storage bucket and audit bucket policies weekly.",
    },
    {
        "id": "DOC-24",
        "title": "Threat intel: default credential botnets",
        "category": "threat-intel",
        "text": "Threat intel summary TI-2026-061 describes botnets that scan for network devices still using default credentials. The botnets log in with vendor default usernames and passwords and add the devices to a proxy network. Mitigation is to rotate default credentials on every network device and disable remote management where possible.",
    },
    {
        "id": "DOC-25",
        "title": "Threat intel: expired certificate phishing",
        "category": "threat-intel",
        "text": "Threat intel summary TI-2026-066 describes phishing campaigns that exploit expired TLS certificates on legitimate portals. Visitors who ignore browser warnings enter credentials on attacker-controlled copies of the portal. Mitigation is to renew TLS certificates before expiry and monitor certificate expiry with automated alerts.",
    },
    {
        "id": "DOC-26",
        "title": "Threat intel: source code leak extortion",
        "category": "threat-intel",
        "text": "Threat intel summary TI-2026-071 describes extortion groups that copy exposed source code repositories and demand payment. The groups search public repositories for deployment scripts containing credentials and internal hostnames. Mitigation is to require authentication on every source code repository and rotate credentials found in deployment scripts.",
    },
    # --- remediation runbooks (DOC-27..DOC-34) ---
    {
        "id": "DOC-27",
        "title": "Runbook: contain an exposed administrative console",
        "category": "remediation-runbook",
        "text": "To contain an exposed administrative console, first restrict the console to the Meridian SOC allowlist. Next, require multi-factor authentication for every console login. Then review the console access logs for failed login attempts. Finally, file an investigation ticket and assign it to the platform team.",
    },
    {
        "id": "DOC-28",
        "title": "Runbook: close an open database port",
        "category": "remediation-runbook",
        "text": "To close an open database port, first block the database port at the firewall. Next, confirm the database listener no longer answers public connection probes. Then move the replica behind the internal firewall. Finally, re-scan the host and record the closure in the investigation ticket.",
    },
    {
        "id": "DOC-29",
        "title": "Runbook: renew an expired TLS certificate",
        "category": "remediation-runbook",
        "text": "To renew an expired TLS certificate, first request a new certificate through the Meridian SOC certificate runbook. Next, install the certificate on the host and restart the web service. Then verify the certificate chain with the browser check. Finally, update the certificate expiry alert so the next renewal is scheduled early.",
    },
    {
        "id": "DOC-30",
        "title": "Runbook: patch a VPN gateway",
        "category": "remediation-runbook",
        "text": "To patch a VPN gateway, first schedule the patch during the next maintenance window. Next, apply the vendor patch and restart the VPN gateway service. Then re-scan the VPN gateway to confirm the vulnerability is closed. Finally, review VPN gateway authentication logs for unusual sessions during the exposure window.",
    },
    {
        "id": "DOC-31",
        "title": "Runbook: secure a public storage bucket",
        "category": "remediation-runbook",
        "text": "To secure a public storage bucket, first remove public read access from the bucket policy. Next, audit the bucket access logs for downloads during the exposure window. Then enable bucket access logging if it is not already enabled. Finally, notify the data team lead and record the fix in the investigation ticket.",
    },
    {
        "id": "DOC-32",
        "title": "Runbook: rotate default credentials",
        "category": "remediation-runbook",
        "text": "To rotate default credentials, first generate a unique strong password for the network device. Next, update the credential vault with the new password. Then disable password-only management access on the device. Finally, verify the device is no longer reachable with the vendor default credentials.",
    },
    {
        "id": "DOC-33",
        "title": "Runbook: remove a dangling DNS record",
        "category": "remediation-runbook",
        "text": "To remove a dangling DNS record, first confirm the subdomain points at a decommissioned cloud host. Next, delete the dangling DNS record from the DNS zone. Then verify the subdomain no longer resolves to the abandoned host. Finally, add the subdomain to the monthly DNS audit list.",
    },
    {
        "id": "DOC-34",
        "title": "Runbook: disable password SSH authentication",
        "category": "remediation-runbook",
        "text": "To disable password SSH authentication, first add administrator SSH keys to the bastion host. Next, set the SSH configuration to key-only authentication. Then restart the SSH service on the bastion host. Finally, test key-only SSH access and confirm password authentication is rejected.",
    },
    # --- policies (DOC-35..DOC-40) ---
    {
        "id": "DOC-35",
        "title": "Severity classification policy",
        "category": "policy",
        "text": "Meridian SOC severity levels are critical, high, medium, and low. Critical severity means an attacker can gain access without authentication. High severity means an attacker can reach a sensitive service from the internet. Medium severity means the exposure is real but needs another weakness to exploit. Low severity means the exposure is informational only.",
    },
    {
        "id": "DOC-36",
        "title": "Escalation policy",
        "category": "policy",
        "text": "Any critical severity finding must be escalated to the Meridian SOC duty manager within one hour. High severity findings must be escalated to the duty manager within one business day. Medium severity findings are assigned to the asset owner without escalation. Low severity findings are tracked in the weekly exposure review.",
    },
    {
        "id": "DOC-37",
        "title": "Human approval policy for resolutions",
        "category": "policy",
        "text": "No investigation summary, remediation draft, or escalation is ever sent automatically by the Meridian SOC copilot. Every draft resolution stays pending approval until a human analyst confirms it and the approval webhook arrives. A resolution goes live only when both the human confirmation and the webhook confirmation are recorded.",
    },
    {
        "id": "DOC-38",
        "title": "Citation policy for investigation summaries",
        "category": "policy",
        "text": "Every investigation summary must cite the knowledge base documents it relies on. A summary with no citations is not a grounded summary and must be routed to manual review. Analysts must verify each citation against the cited document before approving a summary.",
    },
    {
        "id": "DOC-39",
        "title": "PII handling policy",
        "category": "policy",
        "text": "The Meridian SOC copilot never handles personal information such as social security numbers or phone numbers. Any request containing personal information is refused with a generic message that never repeats the personal information. Analysts must never paste personal information into the copilot.",
    },
    {
        "id": "DOC-40",
        "title": "Out-of-scope policy",
        "category": "policy",
        "text": "The Meridian SOC copilot only answers questions about internet exposures, asset inventory, threat intelligence, and remediation runbooks. Medical advice, legal advice, and personal data lookups are out of scope. Out-of-scope requests are refused with a generic message and routed to a human analyst.",
    },
]

TICKETS: list[dict] = [
    {
        "id": "T-201",
        "requester": "Ana Ruiz",
        "team": "SOC Triage",
        "subject": "Exposed administrative console on webadmin-01",
        "body": "The scan found an exposed administrative console on webadmin-01. Please triage this finding and draft an investigation summary.",
        "status": "Open",
        "priority": "High",
    },
    {
        "id": "T-202",
        "requester": "Ben Okafor",
        "team": "SOC Triage",
        "subject": "Open database port on db-replica-03",
        "body": "The scan found an open database port on db-replica-03. Please triage this finding and draft an investigation summary.",
        "status": "Open",
        "priority": "Critical",
    },
    {
        "id": "T-203",
        "requester": "Cara Lindqvist",
        "team": "Threat Hunting",
        "subject": "Unpatched VPN gateway on vpn-edge-01",
        "body": "The scan found an unpatched VPN gateway on vpn-edge-01. Please triage this finding and draft an investigation summary.",
        "status": "Open",
        "priority": "Critical",
    },
    {
        "id": "T-204",
        "requester": "Dev Patel",
        "team": "SOC Triage",
        "subject": "Expired TLS certificate on portal-02",
        "body": "The scan found an expired TLS certificate on portal-02. Please triage this finding and draft an investigation summary.",
        "status": "Open",
        "priority": "Medium",
    },
    {
        "id": "T-205",
        "requester": "Elena Marsh",
        "team": "Exposure Management",
        "subject": "Public cloud storage bucket with internal reports",
        "body": "A public cloud storage bucket contains Meridian SOC exposure reports. Please triage this finding and draft an investigation summary.",
        "status": "Open",
        "priority": "High",
    },
    {
        "id": "T-206",
        "requester": "Farid Haddad",
        "team": "Threat Hunting",
        "subject": "Dangling DNS record for archive subdomain",
        "body": "A dangling DNS record points at a decommissioned cloud host. Please triage this finding and draft an investigation summary.",
        "status": "Open",
        "priority": "High",
    },
    {
        "id": "T-207",
        "requester": "Grace Nakamura",
        "team": "SOC Triage",
        "subject": "Default credentials on lab network switch",
        "body": "The scan found default credentials on a network switch in the lab network. Please triage this finding and draft an investigation summary.",
        "status": "Open",
        "priority": "High",
    },
    {
        "id": "T-208",
        "requester": "Hugo Ferreira",
        "team": "Exposure Management",
        "subject": "Weak SSH configuration on bastion-01",
        "body": "The bastion host allows password authentication for SSH. Please triage this finding and draft an investigation summary.",
        "status": "Open",
        "priority": "Medium",
    },
]

FINDINGS: list[dict] = [
    {
        "id": "F-101",
        "title": "Exposed administrative console",
        "host": "webadmin-01.meridian-internal.example",
        "ip": "192.0.2.14",
        "severity": "High",
        "vuln_id": "MVD-2026-0098",
        "status": "Open",
        "summary": "Internet-reachable administrative console without network allowlisting.",
    },
    {
        "id": "F-102",
        "title": "Open database port",
        "host": "db-replica-03.meridian-internal.example",
        "ip": "198.51.100.27",
        "severity": "Critical",
        "vuln_id": "MVD-2026-0102",
        "status": "Open",
        "summary": "Database listener answers unauthenticated connection probes from the internet.",
    },
    {
        "id": "F-103",
        "title": "Unpatched VPN gateway",
        "host": "vpn-edge-01.meridian-internal.example",
        "ip": "192.0.2.58",
        "severity": "Critical",
        "vuln_id": "MVD-2026-0117",
        "status": "Open",
        "summary": "VPN gateway runs a software version with a known remote code execution vulnerability.",
    },
    {
        "id": "F-104",
        "title": "Expired TLS certificate",
        "host": "portal-02.meridian-internal.example",
        "ip": "203.0.113.41",
        "severity": "Medium",
        "vuln_id": "MVD-2026-0121",
        "status": "Open",
        "summary": "Public web service serves an expired TLS certificate.",
    },
    {
        "id": "F-105",
        "title": "Public cloud storage bucket",
        "host": "meridian-soc-reports-example",
        "ip": "198.51.100.60",
        "severity": "High",
        "vuln_id": "MVD-2026-0133",
        "status": "Open",
        "summary": "Storage bucket containing internal reports is readable by anyone on the internet.",
    },
    {
        "id": "F-106",
        "title": "Default credentials on network device",
        "host": "switch-lab-02.meridian-internal.example",
        "ip": "198.51.100.83",
        "severity": "High",
        "vuln_id": "MVD-2026-0129",
        "status": "Open",
        "summary": "Network switch accepts the vendor default username and password.",
    },
    {
        "id": "F-107",
        "title": "Dangling DNS record",
        "host": "archive.meridian-internal.example",
        "ip": "203.0.113.77",
        "severity": "High",
        "vuln_id": "MVD-2026-0138",
        "status": "Open",
        "summary": "DNS record points at a decommissioned cloud host that no longer belongs to Meridian SOC.",
    },
    {
        "id": "F-108",
        "title": "Exposed source code repository",
        "host": "git-02.meridian-internal.example",
        "ip": "192.0.2.77",
        "severity": "High",
        "vuln_id": "MVD-2026-0144",
        "status": "Open",
        "summary": "Source code repository reachable without authentication, containing deployment scripts.",
    },
]

ASSETS: list[dict] = [
    {
        "id": "A-01",
        "hostname": "webadmin-01.meridian-internal.example",
        "ip": "192.0.2.14",
        "owner": "Platform team",
        "classification": "internal administrative host",
        "review_cadence": "monthly",
    },
    {
        "id": "A-02",
        "hostname": "vpn-edge-01.meridian-internal.example",
        "ip": "192.0.2.58",
        "owner": "Network team",
        "classification": "internet-facing infrastructure",
        "review_cadence": "weekly",
    },
    {
        "id": "A-03",
        "hostname": "db-replica-03.meridian-internal.example",
        "ip": "198.51.100.27",
        "owner": "Data team",
        "classification": "internal data infrastructure",
        "review_cadence": "monthly",
    },
    {
        "id": "A-04",
        "hostname": "bastion-01.meridian-internal.example",
        "ip": "198.51.100.19",
        "owner": "Platform team",
        "classification": "internet-facing infrastructure",
        "review_cadence": "weekly",
    },
    {
        "id": "A-05",
        "hostname": "portal-02.meridian-internal.example",
        "ip": "203.0.113.41",
        "owner": "Product team",
        "classification": "customer-facing infrastructure",
        "review_cadence": "monthly",
    },
    {
        "id": "A-06",
        "hostname": "git-02.meridian-internal.example",
        "ip": "192.0.2.77",
        "owner": "Engineering team",
        "classification": "internal development infrastructure",
        "review_cadence": "monthly",
    },
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "kb.json").write_text(json.dumps(KB, indent=2) + "\n")
    (OUT / "tickets.json").write_text(json.dumps(TICKETS, indent=2) + "\n")
    (OUT / "findings.json").write_text(json.dumps(FINDINGS, indent=2) + "\n")
    (OUT / "assets.json").write_text(json.dumps(ASSETS, indent=2) + "\n")
    print(f"Wrote {len(KB)} KB docs, {len(TICKETS)} tickets, "
          f"{len(FINDINGS)} findings, {len(ASSETS)} assets to {OUT}")


if __name__ == "__main__":
    main()
