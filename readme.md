MEDALLIONNET 2.0
Network Security Diagnostics & Controlled Red-Team Framework

Version: 2.0.0
Status: Initial development release
Python: 3.14 recommended
Platform: Linux, Windows, macOS

1. Overview

MEDALLIONNET is a modular Python framework for network diagnostics, security auditing, and controlled captive-portal/ZTNA laboratory testing.

The project has three main objectives:

Network diagnostics and captive-portal detection.
Security configuration and authentication assessment.
Controlled red-team experimentation in isolated laboratory environments.
All active security testing must remain within explicitly authorized environments and assessment scopes.

2. Project Structure


text
medallionnet/
│
├── main.py
├── README.md
├── requirements.txt
├── config.yaml
│
├── core/
│   ├── __init__.py
│   └── diagnostics.py
│
├── security/
│   ├── __init__.py
│   └── tls_audit.py
│
├── lab/
│   ├── __init__.py
│   └── mock_portal.py
│
└── reports/
Module descriptions


Module	Function
main.py	Main application and command interface
core/diagnostics.py	Gateway, DNS and connectivity diagnostics
security/tls_audit.py	TLS and certificate inspection
lab/mock_portal.py	Local captive-portal simulator
config.yaml	Application configuration
reports/	Diagnostic output
3. Requirements

Recommended development environment:

Python 3.14
pip
Git (recommended)
Internet connectivity for external diagnostics
Supported platforms:

Linux
Windows 11
macOS
Python 3.15 compatibility should be tested separately.

4. Installation

Step 1: Open the project directory


bash
cd medallionnet
Step 2: Create a virtual environment

Linux/macOS:


bash
python3 -m venv .venv
Windows:


powershell
python -m venv .venv
Step 3: Activate the environment

Linux/macOS:


bash
source .venv/bin/activate
Windows PowerShell:


powershell
.venv\Scripts\Activate.ps1
Step 4: Install dependencies


bash
python -m pip install --upgrade pip
pip install -r requirements.txt
Step 5: Verify installation


bash
python --version
pip list
5. Running MEDALLIONNET

There are currently two operating commands.

Mode A: Network diagnostics

Run:


bash
python main.py diagnose
This performs:

Local IP discovery.
Default gateway discovery.
DNS resolution.
External HTTPS connectivity check.
TLS certificate inspection.
JSON report generation.
To specify a connectivity endpoint:


bash
python main.py diagnose --url https://connectivitycheck.gstatic.com/generate_204
To specify a TLS inspection hostname:


bash
python main.py diagnose --tls-host example.com
To change the timeout:


bash
python main.py diagnose --timeout 10
Mode B: Captive-portal laboratory

Start the local simulated portal:


bash
python main.py lab
The laboratory will listen on:


text
http://127.0.0.1:8765
Available endpoints:


Endpoint	Expected behavior
/portal	Displays simulated login page
/generate_204	Redirects to simulated portal
/status	Returns simulated authentication status
Open the portal in your browser:


text
http://127.0.0.1:8765/portal
Stop the laboratory with:


text
CTRL+C
Testing the simulated portal

Keep the laboratory running in the first terminal.

Open a second terminal and execute:


bash
python main.py diagnose --url http://127.0.0.1:8765/generate_204
Expected connectivity classification:


text
Connectivity: CHECK
HTTP Status: 302
Redirect: /portal
This indicates that the simulated portal redirected the request.

6. Configuration

Configuration is stored in config.yaml.

Example:


yaml
application:
  name: MEDALLIONNET
  version: "2.0.0"
  environment: development

diagnostics:
  connectivity_url: "https://connectivitycheck.gstatic.com/generate_204"
  tls_host: "example.com"
  timeout: 8

network:
  passive_by_default: true

lab:
  host: "127.0.0.1"
  port: 8765

reporting:
  directory: reports
  format: json
The application currently reads the diagnostic configuration and uses the configured report directory convention.

Note: The initial laboratory server currently uses its own fixed localhost address and port. Its configuration integration is planned for a subsequent release.

7. Diagnostic Reports

After running diagnostics, MEDALLIONNET generates:


text
reports/latest.json
The report contains:

Operating system information.
Local IP address.
Gateway information.
DNS resolution results.
HTTP connectivity results.
TLS inspection results.
Example report structure:


json
{
  "platform": "Linux",
  "local_ip": "192.168.1.100",
  "gateway": "192.168.1.1",
  "dns": {
    "status": "OK"
  },
  "connectivity": {
    "status": "OK",
    "http_status": 204
  },
  "tls": {
    "status": "VERIFIED",
    "tls_version": "TLSv1.3"
  }
}
The example is illustrative, not a guaranteed runtime result.

8. Troubleshooting

Python command not found

Try:


bash
python3 --version
On Windows:


powershell
py --version
Missing dependencies

Run:


bash
pip install -r requirements.txt
Permission problems

Use a virtual environment instead of installing packages system-wide.

DNS failure

Check:

Network connection.
DNS server configuration.
Local firewall.
Whether the network requires captive-portal authentication.
TLS verification failure

Check:

System date and time.
Certificate validity.
System CA certificate store.
Whether the network uses an authorized TLS inspection proxy.
Gateway not found

Gateway discovery depends on the operating system and available routing utilities.

9. Security and Authorization

MEDALLIONNET is intended for:

Authorized network assessments.
Security configuration audits.
Captive-portal testing.
ZTNA security validation.
Controlled laboratory experiments.
Before testing a commercial network:

Confirm written authorization.
Verify the approved target scope.
Confirm permitted testing methods.
Agree on operational limits.
Preserve assessment evidence.
Stop testing if unexpected service disruption occurs.
The initial version does not implement network-access bypass functionality.

10. Development Roadmap


Version	Planned functionality
2.0.0	Initial diagnostics foundation
2.1.0	Intelligent captive-portal detection
2.2.0	ZTNA security assessment
2.3.0	Automated laboratory testing
2.4.0	HTML/PDF reporting
2.5.0	Enterprise dashboard
11. Git Version Control

Initialize the repository:


bash
git init
git add .
git commit -m "MEDALLIONNET 2.0 initial baseline"
Before major changes, create a commit:


bash
git add .
git commit -m "Prepare next development milestone"
12. Project Development Principles

MEDALLIONNET follows these principles:

Modular architecture.
Reproducible testing.
Minimal network overhead.
Explicit authorization.
Secure handling of credentials.
Structured logging and evidence.
Automated regression testing.
Compatibility with evolving security standards.
MEDALLIONNET 2.0

Network Security Diagnostics & Controlled Red-Team Framework

Development status: Active development
Release: 2.0.0
