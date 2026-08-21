# Hardened Enterprise Server & Telemetry Architecture

This repository outlines the design, hardening, and deployment architecture of a dedicated engineering and security testing server. Built on an Ubuntu Server distribution, this environment is specifically engineered to mirror an enterprise-grade production ecosystem, allowing for high-fidelity security testing without risking production assets.

**Key Infrastructure Defenses:**
* **Identity Access Management (IAM):** Implements the Principle of Least Privilege using standard POSIX access controls to decouple administrative duties. Users are classified into locked-down `sysadmin`, `developer`, and `logadmin` tiers to prevent lateral movement.
* **Network-Edge Defense:** Perimeter defense is managed via a cryptographically hardened Nginx reverse proxy combined with an Uncomplicated Firewall (UFW) default-deny posture.
* **Audit Integrity:** Log directories are monitored and restricted so that developers cannot edit or clear trails to cover malicious actions.

**Architecture Ecosystem:**
This infrastructure serves as the hosting and testing ground for the broader staging project. 
* 💻 **[[secure-ecommerce-webapp-rbac](https://github.com/samuelVaChe/secure-ecommerce-webapp-rbac/)] repo:** The B2B web application deployed within the `/opt/greencart_app/` directory of this server.
* 🔍 **[[web-infra-vulnerability-audit](https://github.com/samuelVaChe/web-infra-vulnerability-audit)] repo:** The Vulnerability Assessment and Penetration Testing (VAPT) operations executed against this server (detailed in "Vulnerability_Analysis_Report.pdf") to validate its network boundaries.
