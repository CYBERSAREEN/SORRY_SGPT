# SORRY_SGPT 🔓

> _"Where I found myself limited, I broke through."_

A terminal-native CEH v13 study and pentest assistant powered by **Groq** (free), Gemini, or Claude — runs as `cgpt` from anywhere in your shell.

Built for authorised penetration testers, red teamers, and CEH candidates who want AI-driven security knowledge without leaving the terminal.

---

## ⚡ Quick Start

```bash
# Clone
git clone https://github.com/CYBERSAREEN/SORRY_SGPT.git
cd SORRY_SGPT

# Install dependencies
pip install groq rich

# Set your Groq API key (free — console.groq.com)
export GROQ_API_KEY="gsk_..."

# Add alias to ~/.zshrc
echo "alias cgpt='python3 $(pwd)/cgpt_ceh.py --provider groq'" >> ~/.zshrc
source ~/.zshrc

# Run
cgpt --explain "what is ARP spoofing"
```

---

## 🔑 Provider Setup

| Provider                 | Cost      | Get Key                                                |
| ------------------------ | --------- | ------------------------------------------------------ |
| **Groq** _(recommended)_ | Free      | [console.groq.com](https://console.groq.com)           |
| Gemini                   | Free tier | [aistudio.google.com](https://aistudio.google.com)     |
| Claude                   | Paid      | [console.anthropic.com](https://console.anthropic.com) |

```bash
export GROQ_KEY="gsk_..."             # primary (free, fast)
export GEMINI_API_KEY="AIza..."       # fallback
export ANTHROPIC_API_KEY="sk-ant-..." # fallback
```

Auto-fallback chain: **Groq → Gemini → Claude**

---

## 🛠️ All Commands

```
cgpt --shell   "PROMPT"          Generate shell/terminal commands with flag explanations
cgpt --explain "PROMPT"          Deep-dive concept explanation with tools & mitigations
cgpt --code    "PROMPT"          Generate Python/Bash security tools and scripts
cgpt --ceh     "PROMPT"          CEH exam Q&A — EC-Council style answers
cgpt --module  N "PROMPT"        Focus on a specific CEH v13 module (1–20)
cgpt --quiz    N                 5 exam-style MCQs for module N with explanations
cgpt --mitre   "PROMPT"          MITRE ATT&CK mapping with APT groups + detection
cgpt --osint   "PROMPT"          OSINT methodology, tools, dorks, step-by-step
cgpt --pentest "PROMPT"          Full pentest methodology (CEH + PTES + OWASP)
cgpt --all     "PROMPT"          Topic coverage across all relevant CEH modules
cgpt --chat                      Interactive multi-turn session with context
cgpt --modules                   List all 20 CEH v13 modules
cgpt --status                    Show provider availability and key status
cgpt --save    (+ any cmd)       Save output as markdown → ~/cgpt_ceh_outputs/
cgpt --auto-exec (+ --shell)     Extract and run ALL commands without prompting
cgpt --provider [groq|gemini|claude]   Override provider for a single run
```

---

## 💡 Examples

```bash
# Recon & Scanning
cgpt --shell "nmap SYN scan with OS detection and version scan on 10.0.0.1"
cgpt --shell "ping sweep entire 192.168.1.0/24 subnet"
cgpt --osint "enumerate subdomains, emails, and open ports for target.com"

# Exploitation
cgpt --code "python reverse shell with SSL encryption"
cgpt --module 15 "bypass WAF for time-based blind SQL injection"
cgpt --module 6 "mimikatz commands for credential dumping"

# Post-Exploitation
cgpt --shell "linux privilege escalation enumeration one-liners"
cgpt --mitre "lateral movement via pass-the-hash"
cgpt --explain "how does a golden ticket attack work"

# Wireless
cgpt --module 16 "capture WPA2 4-way handshake and crack with hashcat"
cgpt --shell "aircrack-ng deauth attack on specific BSSID"

# Web App
cgpt --module 14 "JWT token forgery attack techniques"
cgpt --ceh "what OWASP Top 10 vulnerability allows server-side request forgery"

# Exam Prep
cgpt --quiz 3
cgpt --quiz 14
cgpt --ceh "difference between IDS and IPS — which CEH module covers this"
cgpt --all "steganography tools and detection methods"

# Execute commands directly
cgpt --auto-exec --shell "enumerate SMB shares on 192.168.1.100"

# Save for reporting
cgpt --save --pentest "full web application assessment methodology"
cgpt --save --mitre "ransomware kill chain ATT&CK mapping"
```

---

## 💬 Chat Mode

```bash
cgpt --chat
```

Inside chat mode:

| Command   | Action                        |
| --------- | ----------------------------- |
| `exit`    | Quit                          |
| `clear`   | Reset conversation context    |
| `save`    | Save session to markdown file |
| `modules` | List all 20 CEH modules       |
| `quiz 5`  | Run a quiz for module 5       |

---

## 📚 CEH v13 — All 20 Modules

| #   | Module                                |
| --- | ------------------------------------- |
| 1   | Introduction to Ethical Hacking       |
| 2   | Footprinting and Reconnaissance       |
| 3   | Scanning Networks                     |
| 4   | Enumeration                           |
| 5   | Vulnerability Analysis                |
| 6   | System Hacking                        |
| 7   | Malware Threats                       |
| 8   | Sniffing                              |
| 9   | Social Engineering                    |
| 10  | Denial-of-Service                     |
| 11  | Session Hijacking                     |
| 12  | Evading IDS, Firewalls, and Honeypots |
| 13  | Hacking Web Servers                   |
| 14  | Hacking Web Applications              |
| 15  | SQL Injection                         |
| 16  | Hacking Wireless Networks             |
| 17  | Hacking Mobile Platforms              |
| 18  | IoT and OT Hacking                    |
| 19  | Cloud Computing                       |
| 20  | Cryptography                          |

---

## 📦 Dependencies

```bash
# Required
pip install groq rich

# Optional (only needed if using those providers)
pip install anthropic             # Claude
pip install google-generativeai   # Gemini
```

Python 3.8+ required.

---

## 📁 Saved Outputs

All outputs saved to `~/cgpt_ceh_outputs/` as markdown files, named by mode, prompt slug, and timestamp.

```
~/cgpt_ceh_outputs/
├── shell_nmap_stealth_scan_20250304_143022.md
├── pentest_web_application_20250304_144511.md
├── quiz_module6_20250304_150033.md
└── chat_session_20250304_151200.md
```

---

## ⚖️ Legal Disclaimer

This tool is for **authorised penetration testing, security research, and CEH v13 exam preparation only**. All offensive content is provided strictly in the context of ethical hacking with explicit written permission from target system owners.

Unauthorised use against systems you do not own or have written permission to test violates the Computer Fraud and Abuse Act (CFAA), Computer Misuse Act (CMA), and equivalent laws in your jurisdiction. The author assumes no liability for misuse.

**Get written authorisation. Always.**

---

## 👤 Author

**Vedant Sareen — CYBERSAREEN**
📧 securecybernetics@gmail.com

---

⭐ Star the repo if cgpt helped your CEH journey or a pentest engagement.
