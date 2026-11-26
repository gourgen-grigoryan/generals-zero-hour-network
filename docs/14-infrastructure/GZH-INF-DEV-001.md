# GZH-INF-DEV-001 — Development Infrastructure

## Document Control

| Field | Value |
|---|---|
| Project | Generals Zero Hour Network |
| Document ID | GZH-INF-DEV-001 |
| Version | 1.0.0 |
| Date | 2026-11-26 |
| Task | TASK 003 |
| Classification | Internal |
| Status | Accepted for trusted local development; Git integration pending |
| Functional acceptance | PASS |
| Security acceptance | Residual risks remain open |

## 1. Purpose and Scope

Establish a reproducible local development environment
for the Generals Zero Hour Network project.

The environment is intended for trusted local development,
engineering research, backend development and integration
testing. It is not a production hosting environment.

No paid infrastructure has been provisioned.

## 2. Physical Host

| Component | Configuration |
|---|---|
| Host | PHANTOM |
| Operating system | Windows 11 Pro |
| OS build | 26300.10075 |
| Hardware | ASUS ROG Strix G712LW |
| Processor | Intel Core i7-10750H |
| Physical cores | 6 |
| Logical processors | 12 |
| Physical memory | 16 GB nominal |
| BIOS | G712LW.314 |
| Hypervisor | Microsoft Hyper-V |

## 3. Virtual Machine

| Component | Configuration |
|---|---|
| VM name | GZH-DEV-01 |
| Hostname | gzh-dev-01 |
| Generation | 2 |
| Guest OS | Ubuntu Server 24.04.5 LTS |
| Kernel at acceptance | 6.8.0-151-generic |
| Architecture | x86-64 |
| Virtual processors | 4 |
| Assigned memory | 6 GiB static |
| Virtual disk capacity | 120 GiB |
| Disk format | Dynamic VHDX |
| Secure Boot | Enabled |
| Secure Boot template | MicrosoftUEFICertificateAuthority |
| Automatic start | Nothing |
| Automatic stop | ShutDown |
| Automatic checkpoints | Disabled |
| Manual checkpoint type | ProductionOnly |
| Installation media | Detached |

Virtual disk location:

    C:\Hyper-V\GZH-DEV-01\GZH-DEV-01.vhdx

## 4. Storage

| Component | Capacity |
|---|---|
| Virtual disk | 120 GiB |
| EFI partition | Approximately 1 GiB |
| Boot partition | 2 GiB |
| LVM volume group | Approximately 116.95 GiB |
| Root logical volume | 58.47 GiB |
| Unallocated LVM capacity | 58.47 GiB |
| Swap | 4 GiB |

The unallocated LVM capacity is retained for future
storage expansion.

Disk encryption was not configured for this local VM.

## 5. Network Architecture

The VM uses separate internet and management interfaces.

### Internet Interface

- Hyper-V switch: Default Switch.
- Guest interface: eth0.
- IPv4 addressing: DHCP.
- Default gateway and DNS: supplied dynamically.
- Purpose: outbound internet access.

### Management Interface

| Component | Configuration |
|---|---|
| Hyper-V switch | GZH-DEV-SWITCH |
| Switch type | Internal |
| Network | 192.168.240.0/24 |
| Windows host | 192.168.240.1/24 |
| Ubuntu guest | 192.168.240.10/24 |
| VM adapter | GZH-MANAGEMENT |
| Guest interface | eth1 |
| Guest adapter MAC | 00:15:5d:32:32:0a |
| Default gateway | None |
| DNS configuration | None |

Persistent guest configuration:

    /etc/netplan/60-gzh-management.yaml

Netplan identifies the management adapter by MAC address.

The original DHCP configuration is preserved.

A dedicated WinNAT instance is not required.

## 6. SSH Security

- Authentication: ED25519 public key.
- Private key: passphrase protected.
- Authorized user: gzhdev.
- SSH port: TCP/22.
- Password authentication: disabled.
- Keyboard-interactive authentication: disabled.
- Root SSH login: disabled.
- Empty password authentication: disabled.
- Maximum authentication attempts: 3.
- Login grace time: 30 seconds.
- Strict client host-key verification: enabled.

Server configuration:

    /etc/ssh/sshd_config.d/00-gzh-security.conf

Windows SSH configuration:

    %USERPROFILE%\.ssh\config

Standard connection command:

    ssh gzh-dev-01

Private keys, passphrases and credentials must never
be committed to the project repository.

## 7. Firewall

UFW is enabled and persistent across guest restarts.

| Policy | Configuration |
|---|---|
| Incoming | Deny |
| Outgoing | Allow |
| Routed | Disabled, default deny configured |
| Logging | Low |
| SSH source | 192.168.240.1 |
| SSH destination | 192.168.240.10 |
| SSH interface | eth1 |
| SSH destination port | TCP/22 |

The previous SSH rule for the dynamic network was removed.

SSH listens on wildcard addresses, with inbound access
restricted by UFW. No additional application ports
were opened during this task.

## 8. Time Configuration

- Local time zone: Asia/Yerevan (UTC+04:00).
- NTP: active.
- System clock synchronization: confirmed.
- Hardware clock: UTC.

Application and database timestamp handling is to be
specified using UTC during backend design.

## 9. Legacy Network Cleanup

The Product Owner explicitly authorized removal of:

- LAB07-NAT: 10.77.7.0/24.
- Static route: 10.30.0.0/24.
- Static route: 10.40.0.0/24.

Active and persistent route entries were removed.

Cleanup backups were stored locally outside the repository.

Empty-result PowerShell errors were observed during
cleanup. Subsequent network inspection confirmed removal
of the targeted configuration.

Existing WSL distributions, Docker environments,
physical network interfaces and the Default Switch
were retained.

## 10. CPU Security Assessment

Windows host assessment was performed using
Microsoft SpeculationControl version 1.0.19.

| Protection | Before | After |
|---|---|---|
| Spectre V2 | Enabled | Enabled |
| SSBD system-wide | Disabled | Enabled |
| Branch History Buffer | Disabled | Enabled |
| SBDR | Disabled | Disabled |
| FBSDP | Disabled | Disabled |
| PSDP | Disabled | Disabled |

The guest continues to report MMIO stale data exposure.

Gather Data Sampling and RFDS mitigation support
remain unresolved in the host assessment.

The PowerShell execution policy was temporarily changed
at Process scope for the assessment and then restored.

Hyper-Threading was retained. BIOS and Windows Defender
configuration were not modified by this task.

No performance benchmark has been performed to quantify
the impact of the enabled CPU mitigations.

### Applied Windows Mitigation Policy

The following registry settings were verified after
the host restart.

| Registry property | Type | Value |
|---|---|---|
| FeatureSettingsOverride | DWORD | 0x00800048 (8388680) |
| FeatureSettingsOverrideMask | DWORD | 0x00000003 |
| MinVmVersionForCpuBasedMitigations | String | 1.0 |

Registry locations:

    HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management

    HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Virtualization

Reference:
https://support.microsoft.com/help/4073119

Registry backups were retained locally outside
the project repository.

The three values were absent before the remediation.
Rollback consists of removing only these introduced
values and restarting the Windows host.

Post-restart assessment confirmed that SSBD and BHB
protections were enabled.

MMIO stale data protections remain inactive.
The precise cause has not been conclusively established.
No claim of complete CPU vulnerability remediation
is made.

## 11. Validation Evidence

| Test | Result |
|---|---|
| VM startup | PASS |
| Ubuntu installation | PASS |
| Secure Boot configuration | PASS |
| SSH public-key authentication | PASS |
| SSH password rejection | PASS |
| SSH configuration syntax | PASS |
| Static management connectivity | PASS |
| Guest reboot persistence | PASS |
| Host restart persistence | PASS, operator-reported |
| Firewall persistence | PASS |
| DNS resolution | PASS |
| Ubuntu repository access | PASS |
| Pending package updates at audit | None |
| Package integrity audit | No issues reported |
| Failed systemd units | Zero |
| NTP synchronization | PASS |
| CPU security remediation | PARTIAL |

Functional acceptance is based on operator-provided
command output and observed connection tests.

This assessment is not an independent security audit.

## 12. Incidents and Corrective Actions

### Dynamic Address Changes

The Default Switch assigned different guest addresses
following restarts, interrupting address-based SSH access.

Corrective action: dedicated internal management network
with persistent static IPv4 addressing.

### Network Configuration Interruption

An SSH session was interrupted while applying Netplan.

Recovery: direct Hyper-V console access, network
configuration application and firewall validation.

Static SSH access was subsequently confirmed.

## 13. Operational Recovery

If SSH connectivity fails:

1. Verify that GZH-DEV-01 is running.
2. Verify Windows management address 192.168.240.1.
3. Open the Hyper-V virtual machine console.
4. Inspect guest interfaces and routing.
5. Inspect Netplan configuration and adapter MAC.
6. Verify the SSH socket and UFW policy.
7. Restore only the affected configuration.
8. Repeat connectivity and authentication tests.

The firewall must not be disabled as a routine
connectivity troubleshooting measure.

## 14. Residual Risks and Constraints

| Risk | Status |
|---|---|
| MMIO stale data protections inactive | Open |
| GDS and RFDS mitigation applicability | Unresolved |
| CPU mitigation performance impact | Unmeasured |
| Host memory capacity during compilation | Monitor |
| Management NIC MAC or interface changes | Monitor |
| VM disk encryption | Not configured |

The environment must remain restricted to trusted
local development workloads.

Untrusted execution, public hosting and production
deployment require a separate security assessment.

## 15. Acceptance and Next Task

The development infrastructure has passed functional
validation. CPU remediation remains partial.

Final task closure requires Product Owner review,
documentation reconciliation and GitHub verification.

Next planned task:

TASK 004 — Source Code Acquisition & Engineering Analysis.

Product Owner approval date: 2026-11-27.

Functional acceptance and restricted local development use
were explicitly approved. CPU residual risks remain open.

Production deployment and untrusted workloads are not authorized.

## Revision History

| Version | Date | Description |
|---|---|---|
| 1.0.0 | 2026-11-26 | Initial implemented infrastructure record |
