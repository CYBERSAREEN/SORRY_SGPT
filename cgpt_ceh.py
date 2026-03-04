#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║         cgpt-ceh  —  Multi-Provider CEH Study Tool          ║
║         All 20 EC-Council CEH v13 Modules Covered           ║
║         Supports: Claude · Gemini · Groq                    ║
║         Author  : Vedant Sareen (CYBERSAREEN)                ║
║         Contact : securecybernetics@gmail.com                ║
╚══════════════════════════════════════════════════════════════╝
Usage:
    cgpt --shell "scan open ports on 192.168.1.1"
    cgpt --explain "what is ARP spoofing"
    cgpt --code "python syn scanner"
    cgpt --ceh "what is the CEH module for OWASP"
    cgpt --module 5 "explain enumeration techniques"
    cgpt --quiz 3
    cgpt --chat
    cgpt --mitre "lateral movement techniques"
    cgpt --osint "gather info on a domain"
    cgpt --pentest "full pentest methodology"
    cgpt --provider gemini   (use Google Gemini, free)
    cgpt --save <any command above>
Provider Setup:
    Gemini  : export GEMINI_API_KEY="..."  → aistudio.google.com  (FREE)
    Groq    : export GROQ_API_KEY="..."    → console.groq.com     (FREE)
    Claude  : export ANTHROPIC_API_KEY="..." → console.anthropic.com
"""
import os
import sys
import json
import argparse
import datetime
import subprocess as _subprocess
from pathlib import Path
try:
    from rich.console import Console
    from rich.markdown import Markdown
    from rich.panel import Panel
    from rich.prompt import Prompt
    from rich.table import Table
    RICH = True
except ImportError:
    RICH = False
# ── Init ──────────────────────────────────────────────────────────────────────
console = Console() if RICH else None
SAVE_DIR = Path.home() / "cgpt_ceh_outputs"
SAVE_DIR.mkdir(exist_ok=True)
# ── Provider Detection ────────────────────────────────────────────────────────
ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
GEMINI_KEY    = os.environ.get("GEMINI_API_KEY", "")
GROQ_KEY      = os.environ.get("GROQ_API_KEY", "")
def auto_detect_provider():
    """Pick best available provider automatically."""
    if GROQ_KEY:        return "groq"
    if GEMINI_KEY:      return "gemini"
    if ANTHROPIC_KEY:   return "claude"
    return None
# ── Provider Status Banner ────────────────────────────────────────────────────
def show_provider_status():
    lines = []
    lines.append(f"  Groq    : {'✅ Key set' if GROQ_KEY      else '❌ No key  →  console.groq.com     (FREE)'}")
    lines.append(f"  Gemini  : {'✅ Key set' if GEMINI_KEY    else '❌ No key  →  aistudio.google.com  (FREE)'}")
    lines.append(f"  Claude  : {'✅ Key set' if ANTHROPIC_KEY else '❌ No key  →  console.anthropic.com'}")
    detected = auto_detect_provider()
    lines.append(f"\n  Auto-selected: {detected.upper() if detected else 'NONE — set a key above'}")
    msg = "\n".join(lines)
    if RICH:
        console.print(Panel(msg, title="[bold cyan]Provider Status[/bold cyan]", border_style="cyan"))
    else:
        print("\n" + "="*55)
        print(msg)
        print("="*55 + "\n")
# ══════════════════════════════════════════════════════════════
#  PROVIDER BACKENDS
# ══════════════════════════════════════════════════════════════
def _ask_claude(prompt, system, context):
    try:
        import anthropic as _ant
    except ImportError:
        raise RuntimeError("Run: pip install anthropic")
    cli = _ant.Anthropic(api_key=ANTHROPIC_KEY)
    msgs = []
    if context:
        for role, content in context:
            msgs.append({"role": role, "content": content})
    msgs.append({"role": "user", "content": prompt})
    r = cli.messages.create(model="claude-sonnet-4-6", max_tokens=4096,
                             system=system, messages=msgs)
    return r.content[0].text
def _ask_gemini(prompt, system, context):
    try:
        import google.generativeai as genai
    except ImportError:
        raise RuntimeError("Run: pip install google-generativeai")
    genai.configure(api_key=GEMINI_KEY)
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=system
    )
    history = []
    if context:
        for role, content in context:
            g_role = "user" if role == "user" else "model"
            history.append({"role": g_role, "parts": [content]})
    chat = model.start_chat(history=history)
    r = chat.send_message(prompt)
    return r.text
def _ask_groq(prompt, system, context):
    try:
        from groq import Groq
    except ImportError:
        raise RuntimeError("Run: pip install groq")
    cli = Groq(api_key=GROQ_KEY)
    msgs = [{"role": "system", "content": system}]
    if context:
        for role, content in context:
            msgs.append({"role": role, "content": content})
    msgs.append({"role": "user", "content": prompt})
    r = cli.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=msgs,
        max_tokens=4096,
    )
    return r.choices[0].message.content
# ── Core dispatcher ───────────────────────────────────────────────────────────
def ask_ai(prompt, system=None, context=None, provider=None):
    """Route to correct provider. Auto-detects if provider not specified."""
    from cgpt_ceh_state import ACTIVE_PROVIDER
    prov = provider or ACTIVE_PROVIDER or auto_detect_provider()
    if not prov:
        print("\n[ERROR] No AI provider available.")
        show_provider_status()
        sys.exit(1)
    if RICH:
        console.print(f"[dim]  [{prov.upper()}][/dim]", end=" ")
    else:
        print(f"  [{prov.upper()}] ", end="", flush=True)
    system = system or BASE_SYSTEM
    try:
        if prov == "claude":  return _ask_claude(prompt, system, context)
        if prov == "gemini":  return _ask_gemini(prompt, system, context)
        if prov == "groq":    return _ask_groq(prompt, system, context)
    except Exception as e:
        err = str(e)
        print(f"\n[ERROR] {prov} failed: {err}")
        fallback_order = ["groq", "gemini", "claude"]
        for fb in fallback_order:
            if fb == prov: continue
            if fb == "claude" and not ANTHROPIC_KEY: continue
            if fb == "gemini" and not GEMINI_KEY:    continue
            if fb == "groq"   and not GROQ_KEY:      continue
            print(f"[INFO] Falling back to {fb.upper()}...")
            try:
                if fb == "claude":  return _ask_claude(prompt, system, context)
                if fb == "gemini":  return _ask_gemini(prompt, system, context)
                if fb == "groq":    return _ask_groq(prompt, system, context)
            except Exception as e2:
                print(f"[WARN] {fb} also failed: {e2}")
        print("[ERROR] All providers failed.")
        sys.exit(1)
    return ""
# ── CEH v13 — All 20 Modules ──────────────────────────────────────────────────
CEH_MODULES = {
    1:  ("Introduction to Ethical Hacking",
         "ethical hacking concepts, cyber kill chain, TTPs, information security controls, "
         "laws and standards, types of hackers, penetration testing phases, MITRE ATT&CK"),
    2:  ("Footprinting and Reconnaissance",
         "passive/active recon, OSINT, Google dorking, Shodan, Maltego, theHarvester, "
         "WHOIS, DNS enumeration, social engineering recon, footprinting methodology"),
    3:  ("Scanning Networks",
         "network scanning, Nmap, port scanning techniques (SYN, FIN, NULL, XMAS, UDP), "
         "OS fingerprinting, banner grabbing, vulnerability scanning, Nessus, OpenVAS, "
         "IDS/firewall evasion, ping sweeps, IP spoofing"),
    4:  ("Enumeration",
         "NetBIOS, SNMP, LDAP, NTP, SMTP, DNS, IPsec, VoIP enumeration, "
         "username harvesting, enum4linux, SNMPwalk, banner grabbing, "
         "null sessions, RPC enumeration"),
    5:  ("Vulnerability Analysis",
         "CVE, CWE, CVSS scoring, vulnerability databases (NVD, Exploit-DB), "
         "Nessus, OpenVAS, Nikto, vulnerability lifecycle, risk assessment, "
         "OVAL, patch management"),
    6:  ("System Hacking",
         "password cracking (Hashcat, John the Ripper, Hydra), privilege escalation, "
         "maintaining access, covering tracks, NTLM hashes, Pass-the-Hash, "
         "Mimikatz, post-exploitation, rootkits, steganography"),
    7:  ("Malware Threats",
         "viruses, worms, trojans, ransomware, spyware, adware, rootkits, botnets, "
         "fileless malware, APTs, malware analysis (static/dynamic), "
         "sandbox analysis, IOCs, YARA rules, antivirus evasion"),
    8:  ("Sniffing",
         "packet sniffing, Wireshark, tcpdump, ARP poisoning, MAC flooding, "
         "DHCP starvation, DNS poisoning, MITM attacks, Ettercap, Bettercap, "
         "SSL stripping, promiscuous mode, network taps"),
    9:  ("Social Engineering",
         "phishing, spear phishing, vishing, smishing, pretexting, baiting, "
         "tailgating, impersonation, SET (Social Engineering Toolkit), "
         "insider threats, awareness training, human psychology in attacks"),
    10: ("Denial-of-Service",
         "DoS/DDoS attacks, volumetric/protocol/application layer attacks, "
         "SYN flood, ICMP flood, HTTP flood, amplification attacks (DNS/NTP/SSDP), "
         "botnets, Slowloris, LOIC, HOIC, DDoS mitigation, CDN protection"),
    11: ("Session Hijacking",
         "TCP session hijacking, cookie theft, XSS for session stealing, "
         "CSRF, session fixation, token prediction, MITM in sessions, "
         "Burp Suite intercept, prevention techniques"),
    12: ("Evading IDS, Firewalls, and Honeypots",
         "IDS/IPS evasion, firewall bypass, fragmentation, encoding, obfuscation, "
         "tunneling (DNS/ICMP/HTTP), VPN, proxy chains, Tor, honeypot detection, "
         "Snort rules, WAF bypass techniques"),
    13: ("Hacking Web Servers",
         "web server attacks, banner grabbing, directory traversal, HTTP methods, "
         "Metasploit web modules, default credentials, patch management, "
         "Nikto, DirBuster, gobuster, robots.txt, misconfiguration exploitation"),
    14: ("Hacking Web Applications",
         "OWASP Top 10, SQLi, XSS, CSRF, SSRF, XXE, IDOR, broken auth, "
         "insecure deserialization, security misconfiguration, Burp Suite, "
         "OWASP ZAP, file upload vulnerabilities, path traversal, JWT attacks"),
    15: ("SQL Injection",
         "SQL injection types (union, blind, time-based, error-based, out-of-band), "
         "SQLMap, manual SQLi techniques, stored procedures, bypassing WAF, "
         "second-order injection, NoSQL injection, prevention (parameterized queries)"),
    16: ("Hacking Wireless Networks",
         "WEP/WPA/WPA2/WPA3 cracking, evil twin attacks, deauth attacks, "
         "Aircrack-ng suite, PMKID attack, rogue AP, Bluetooth hacking, "
         "RFID/NFC attacks, wireless IDS, 802.11 standards, handshake capture"),
    17: ("Hacking Mobile Platforms",
         "Android/iOS security, APK analysis, mobile OWASP Top 10, "
         "ADB exploitation, mobile malware, MDM bypass, app sandboxing, "
         "certificate pinning bypass, Frida, Drozer, mobile MITM"),
    18: ("IoT and OT Hacking",
         "IoT attack surface, firmware analysis, Shodan for IoT, default creds, "
         "MQTT/CoAP protocol attacks, SCADA/ICS security, Modbus/DNP3, "
         "OT network segmentation, CVEs in IoT devices, binwalk"),
    19: ("Cloud Computing",
         "cloud security threats, misconfigurations, IAM attacks, S3 bucket exposure, "
         "SSRF in cloud, container security, Docker/Kubernetes attacks, "
         "serverless security, shared responsibility model, AWS/Azure/GCP security tools"),
    20: ("Cryptography",
         "symmetric/asymmetric encryption, AES, RSA, DES, hashing (MD5/SHA), "
         "PKI, SSL/TLS, digital signatures, certificates, key exchange, "
         "cryptanalysis, steganography, disk encryption, PGP, blockchain basics"),
}
# ── System Prompts ────────────────────────────────────────────────────────────
BASE_SYSTEM = """You are an elite cybersecurity expert and CEH v13 exam instructor 
with deep expertise in all 20 CEH modules. You help with ethical hacking, 
penetration testing, security concepts, tool usage, and exam preparation.
Always include practical examples. Format responses clearly using markdown.
Only discuss offensive techniques in the context of authorized testing and 
ethical hacking education."""
SHELL_SYSTEM = BASE_SYSTEM + """
When asked for shell/terminal commands:
- Output the exact command(s) first in a code block
- Then briefly explain each flag/option
- Mention the CEH module it relates to
- Add a warning if the command should only be run on authorized systems"""
CODE_SYSTEM = BASE_SYSTEM + """
When writing code:
- Write clean, commented, working Python code
- Include usage examples
- Add ethical use disclaimer at the top
- Mention which CEH module the technique relates to"""
EXPLAIN_SYSTEM = BASE_SYSTEM + """
When explaining concepts:
- Start with a one-line definition
- Give a real-world attack scenario
- List detection and prevention methods
- Map to the relevant CEH module number and name
- Include relevant tools"""
CEH_SYSTEM = BASE_SYSTEM + """
You are in CEH exam preparation mode.
- Answer like an EC-Council certified instructor
- For exam questions: give the answer, explain WHY it's correct
- For wrong options: briefly explain why they are incorrect
- Reference the CEH module number
- Use EC-Council terminology"""
QUIZ_SYSTEM = BASE_SYSTEM + """
Generate exactly 5 CEH exam-style multiple choice questions for the specified module.
Format EXACTLY like this for each question:
Q1. [Question text]
A) [Option]
B) [Option]  
C) [Option]
D) [Option]
Answer: [Letter]) [Correct option]
Explanation: [Why this is correct + why others are wrong]
Make questions exam-difficulty level, covering tools, techniques, and concepts."""
MITRE_SYSTEM = BASE_SYSTEM + """
You are a threat intelligence expert. Map everything to MITRE ATT&CK framework.
- Provide Tactic, Technique ID, and Sub-technique where applicable
- Include real-world APT groups that use this technique
- Provide detection methods (Sigma rules if applicable)
- Map to relevant CEH module"""
OSINT_SYSTEM = BASE_SYSTEM + """
You are an OSINT specialist (CEH Module 2).
- Provide specific tools, commands, and dorks
- Include both passive and active techniques
- Mention legal boundaries clearly
- Format as a step-by-step methodology"""
PENTEST_SYSTEM = BASE_SYSTEM + """
You are a penetration testing methodology expert.
- Map phases to CEH methodology AND PTES/OWASP Testing Guide
- Provide specific tools for each phase
- Include commands where applicable
- Cover reporting requirements"""
# ── Alias ─────────────────────────────────────────────────────────────────────
def ask_claude(prompt, system=BASE_SYSTEM, context=None):
    return ask_ai(prompt, system=system, context=context)
# ── Display ───────────────────────────────────────────────────────────────────
def display(text, title="cgpt-ceh"):
    if RICH:
        console.print(Panel(Markdown(text), title=f"[bold green]{title}[/bold green]",
                            border_style="green"))
    else:
        print(f"\n{'='*60}")
        print(f"  {title}")
        print('='*60)
        print(text)
        print('='*60 + "\n")
def display_modules():
    if RICH:
        t = Table(title="CEH v13 — All 20 Modules", border_style="green",
                  header_style="bold green")
        t.add_column("No.", style="cyan", width=4)
        t.add_column("Module Name", style="white")
        for num, (name, _) in CEH_MODULES.items():
            t.add_row(str(num), name)
        console.print(t)
    else:
        print("\n CEH v13 — All 20 Modules")
        print(" " + "─"*40)
        for num, (name, _) in CEH_MODULES.items():
            print(f"  {num:2}.  {name}")
        print()
# ── Save Output ───────────────────────────────────────────────────────────────
def save_output(mode, prompt, response):
    ts   = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    safe = "".join(c if c.isalnum() else "_" for c in prompt[:40])
    fname = SAVE_DIR / f"{mode}_{safe}_{ts}.md"
    content = f"""# cgpt-ceh Output
**Mode:** {mode}  
**Prompt:** {prompt}  
**Date:** {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
---
{response}
---
*Generated by cgpt-ceh | Author: Vedant Sareen (CYBERSAREEN)*
"""
    fname.write_text(content, encoding="utf-8")
    return str(fname)
# ── Command Extraction & Execution ────────────────────────────────────────────
def extract_commands(text):
    import re
    commands = []
    block_pattern = re.compile(r"```(?:bash|sh|shell|zsh|cmd)?\n([\s\S]*?)```", re.MULTILINE)
    for match in block_pattern.finditer(text):
        block = match.group(1)
        for line in block.strip().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            commands.append(line)
    if not commands:
        inline = re.findall(r"`([^`]{8,})`", text)
        commands.extend(inline)
    seen = set()
    result = []
    for c in commands:
        if c not in seen:
            seen.add(c)
            result.append(c)
    return result
def execute_commands(commands, auto=False):
    if not commands:
        print("\n[EXEC] No executable commands found in response.")
        return
    print("\n" + "─"*60)
    if RICH:
        console.print("\n[bold yellow]⚡ EXTRACTED COMMANDS:[/bold yellow]")
    else:
        print("⚡ EXTRACTED COMMANDS:")
    for i, cmd in enumerate(commands, 1):
        if RICH:
            console.print(f"  [cyan]{i}.[/cyan] [green]{cmd}[/green]")
        else:
            print(f"  {i}. {cmd}")
    print()
    if auto:
        choices = list(range(1, len(commands)+1))
    else:
        if RICH:
            console.print("[bold]Run which commands?[/bold] (e.g. 1,2,3 or 'all' or 'none'): ", end="")
        else:
            print("Run which commands? (e.g. 1,2,3 or 'all' or 'none'): ", end="")
        try:
            # strip() removes spaces; replace(\r, "") kills the ^M carriage return
            # that terminals inject when line endings are CRLF (Windows/some TTYs)
            ans = input().replace("\r", "").strip().lower()
        except (KeyboardInterrupt, EOFError):
            print("\n[Cancelled]")
            return
        if ans in ("none", "n", ""):
            print("[Skipped execution]")
            return
        elif ans in ("all", "a", "y", "yes"):
            choices = list(range(1, len(commands)+1))
        else:
            try:
                choices = [int(x.strip()) for x in ans.replace(" ", ",").split(",") if x.strip()]
            except ValueError:
                print("[Invalid input — skipping execution]")
                return
    print()
    for idx in choices:
        if 1 <= idx <= len(commands):
            cmd = commands[idx-1]
            if RICH:
                console.print(f"\n[bold green]$ {cmd}[/bold green]")
            else:
                print(f"\n$ {cmd}")
            print("─"*60)
            try:
                result = _subprocess.run(
                    cmd, shell=True, text=True,
                    stdout=_subprocess.PIPE, stderr=_subprocess.STDOUT,
                    timeout=120
                )
                output = result.stdout or ""
                if output:
                    print(output)
                if result.returncode != 0:
                    print(f"[Exit code: {result.returncode}]")
            except _subprocess.TimeoutExpired:
                print("[TIMEOUT] Command ran for >120s and was killed.")
            except Exception as e:
                print(f"[ERROR] {e}")
    print("─"*60)
# ── Modes ─────────────────────────────────────────────────────────────────────
def mode_shell(prompt, save=False, execute=False, auto_exec=False):
    r = ask_claude(prompt, SHELL_SYSTEM)
    display(r, "⚡ Shell Commands")
    if save:
        p = save_output("shell", prompt, r)
        print(f"\n[SAVED] {p}")
    if execute or auto_exec:
        cmds = extract_commands(r)
        execute_commands(cmds, auto=auto_exec)
    return r
def mode_explain(prompt, save=False):
    r = ask_claude(prompt, EXPLAIN_SYSTEM)
    display(r, "📖 Explanation")
    if save:
        p = save_output("explain", prompt, r)
        print(f"\n[SAVED] {p}")
    return r
def mode_code(prompt, save=False):
    r = ask_claude(prompt, CODE_SYSTEM)
    display(r, "💻 Code")
    if save:
        p = save_output("code", prompt, r)
        print(f"\n[SAVED] {p}")
    return r
def mode_ceh(prompt, save=False):
    r = ask_claude(prompt, CEH_SYSTEM)
    display(r, "🎓 CEH Prep")
    if save:
        p = save_output("ceh", prompt, r)
        print(f"\n[SAVED] {p}")
    return r
def mode_module(num, prompt, save=False):
    if num not in CEH_MODULES:
        print(f"[ERROR] Module {num} not found. Use 1-20.")
        return
    name, topics = CEH_MODULES[num]
    system = BASE_SYSTEM + f"\nFocus specifically on CEH Module {num}: {name}. Topics: {topics}"
    full   = f"[CEH Module {num}: {name}] {prompt}"
    r = ask_claude(full, system)
    display(r, f"📘 Module {num}: {name}")
    if save:
        p = save_output(f"module{num}", prompt, r)
        print(f"\n[SAVED] {p}")
    return r
def mode_quiz(num, save=False):
    if num not in CEH_MODULES:
        print(f"[ERROR] Module {num} not found. Use 1-20.")
        return
    name, topics = CEH_MODULES[num]
    prompt = f"Generate 5 CEH exam questions for Module {num}: {name}. Topics: {topics}"
    r = ask_claude(prompt, QUIZ_SYSTEM)
    display(r, f"📝 Quiz — Module {num}: {name}")
    if save:
        p = save_output(f"quiz_module{num}", f"Quiz Module {num}", r)
        print(f"\n[SAVED] {p}")
    return r
def mode_mitre(prompt, save=False):
    r = ask_claude(prompt, MITRE_SYSTEM)
    display(r, "🎯 MITRE ATT&CK Mapping")
    if save:
        p = save_output("mitre", prompt, r)
        print(f"\n[SAVED] {p}")
    return r
def mode_osint(prompt, save=False):
    r = ask_claude(prompt, OSINT_SYSTEM)
    display(r, "🔍 OSINT Methodology")
    if save:
        p = save_output("osint", prompt, r)
        print(f"\n[SAVED] {p}")
    return r
def mode_pentest(prompt, save=False):
    r = ask_claude(prompt, PENTEST_SYSTEM)
    display(r, "🛡️ Pentest Methodology")
    if save:
        p = save_output("pentest", prompt, r)
        print(f"\n[SAVED] {p}")
    return r
def mode_all_modules(prompt, save=False):
    system = BASE_SYSTEM + """
    The user wants a comprehensive answer covering all relevant CEH v13 modules.
    Structure your response by module number and name.
    Only include modules that are actually relevant to the question.
    For each relevant module, provide: key concepts, tools, techniques, and exam tips."""
    r = ask_claude(f"Cover all relevant CEH modules for: {prompt}", system)
    display(r, "📚 All CEH Modules View")
    if save:
        p = save_output("all_modules", prompt, r)
        print(f"\n[SAVED] {p}")
    return r
def mode_chat(save=False):
    display_modules()
    if RICH:
        console.print(Panel(
            "[cyan]Interactive CEH Chat Mode[/cyan]\n"
            "Type [yellow]exit[/yellow] to quit  |  "
            "[yellow]save[/yellow] to save session  |  "
            "[yellow]clear[/yellow] to reset context\n"
            "[yellow]quiz N[/yellow] for module quiz  |  "
            "[yellow]modules[/yellow] to list all",
            title="[bold green]cgpt-ceh CHAT[/bold green]",
            border_style="green"
        ))
    else:
        print("\n[CHAT MODE] Type 'exit' to quit, 'save' to save, 'clear' to reset\n")
    context = []
    full_log = []
    while True:
        try:
            if RICH:
                user_input = Prompt.ask("\n[bold green]You[/bold green]")
            else:
                user_input = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nExiting chat.")
            break
        if not user_input:
            continue
        cmd = user_input.lower().strip()
        if cmd == "exit":
            break
        elif cmd == "clear":
            context.clear()
            print("[Context cleared]")
            continue
        elif cmd == "modules":
            display_modules()
            continue
        elif cmd == "save":
            if full_log:
                ts    = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                fname = SAVE_DIR / f"chat_session_{ts}.md"
                fname.write_text("\n\n".join(full_log), encoding="utf-8")
                print(f"[SAVED] {fname}")
            continue
        elif cmd.startswith("quiz "):
            try:
                n = int(cmd.split()[1])
                mode_quiz(n, save)
            except (ValueError, IndexError):
                print("[ERROR] Use: quiz <number> e.g. quiz 5")
            continue
        response = ask_claude(user_input, BASE_SYSTEM, context)
        context.append(("user",      user_input))
        context.append(("assistant", response))
        display(response, "cgpt-ceh")
        full_log.append(f"**You:** {user_input}\n\n**cgpt:** {response}")
        if save and len(full_log) % 5 == 0:
            ts    = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            fname = SAVE_DIR / f"chat_autosave_{ts}.md"
            fname.write_text("\n\n---\n\n".join(full_log), encoding="utf-8")
# ── Banner ────────────────────────────────────────────────────────────────────
def print_banner():
    banner = r"""
  ____  ____  ____  _____     ____  _____ _   _ 
 / ___|/ ___|  _ \|_   _|   / ___|| ____| | | |
| |   | |  _| |_) | | |___  | |    |  _| | |_| |
| |___| |_| |  __/  | |___| | |___ | |___|  _  |
 \____|\____|_|     |_|      \____||_____|_| |_|
  CEH v13 Study Tool | Groq · Gemini · Claude
  Author: Vedant Sareen (CYBERSAREEN)  |  Repo: SORRY_SGPT
"""
    if RICH:
        console.print(f"[bold green]{banner}[/bold green]")
    else:
        print(banner)
# ── Argument Parser ───────────────────────────────────────────────────────────
def build_parser():
    p = argparse.ArgumentParser(
        prog="cgpt",
        description="cgpt-ceh — CEH v13 AI Study Tool (Groq · Gemini · Claude)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  cgpt --shell "scan network for live hosts"
  cgpt --explain "what is pass the hash attack"
  cgpt --code "arp spoof detector in python"
  cgpt --ceh "which tool is used for session hijacking"
  cgpt --module 14 "explain SQL injection types"
  cgpt --quiz 6
  cgpt --mitre "credential dumping"
  cgpt --osint "find emails and subdomains of a target"
  cgpt --pentest "web application pentest methodology"
  cgpt --all "explain encryption used in web apps"
  cgpt --modules
  cgpt --chat
  cgpt --save --shell "nmap stealth scan command"
  cgpt --execute --shell "find open ports on 10.0.2.20"
  cgpt --auto-exec --shell "ping sweep 10.0.2.0/24"
        """
    )
    p.add_argument("--shell",   metavar="PROMPT", help="Generate shell/terminal commands")
    p.add_argument("--explain", metavar="PROMPT", help="Explain a concept in depth")
    p.add_argument("--code",    metavar="PROMPT", help="Generate Python/Bash exploit/tool code")
    p.add_argument("--ceh",     metavar="PROMPT", help="CEH exam Q&A / study mode")
    p.add_argument("--module",  metavar=("NUM","PROMPT"), nargs=2,
                   help="Ask within a specific CEH module (e.g. --module 5 'explain CVEs')")
    p.add_argument("--quiz",    metavar="NUM", type=int,
                   help="Generate 5 exam questions for a module (e.g. --quiz 3)")
    p.add_argument("--mitre",   metavar="PROMPT", help="Map to MITRE ATT&CK framework")
    p.add_argument("--osint",   metavar="PROMPT", help="OSINT methodology and tools")
    p.add_argument("--pentest", metavar="PROMPT", help="Pentest methodology guidance")
    p.add_argument("--all",     metavar="PROMPT", help="Cover topic across all relevant CEH modules")
    p.add_argument("--chat",    action="store_true",  help="Interactive multi-turn chat mode")
    p.add_argument("--modules", action="store_true",  help="List all 20 CEH modules")
    p.add_argument("--save",    action="store_true",
                   help="Save output to ~/cgpt_ceh_outputs/")
    p.add_argument("--execute", action="store_true",
                   help="Extract commands from response and ask which to run")
    p.add_argument("--auto-exec", dest="auto_exec", action="store_true",
                   help="Extract and run ALL commands automatically")
    p.add_argument("--provider", choices=["claude","gemini","groq"],
                   help="Force a specific AI provider (default: auto-detect)")
    p.add_argument("--status",  action="store_true",
                   help="Show which AI providers are available")
    return p
# ── Runtime provider state ────────────────────────────────────────────────────
import types as _types
_state_mod = _types.ModuleType("cgpt_ceh_state")
_state_mod.ACTIVE_PROVIDER = None
sys.modules["cgpt_ceh_state"] = _state_mod
# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print_banner()
    parser = build_parser()
    if len(sys.argv) == 1:
        parser.print_help()
        show_provider_status()
        sys.exit(0)
    args = parser.parse_args()
    save = args.save
    import cgpt_ceh_state
    cgpt_ceh_state.ACTIVE_PROVIDER = args.provider or auto_detect_provider()
    if getattr(args, "status", False):
        show_provider_status()
        return
    if not cgpt_ceh_state.ACTIVE_PROVIDER:
        print("\n[ERROR] No AI provider configured.")
        show_provider_status()
        sys.exit(1)
    if args.modules:
        display_modules()
    elif args.shell:
        mode_shell(args.shell, save, execute=args.execute, auto_exec=args.auto_exec)
    elif args.explain:
        mode_explain(args.explain, save)
    elif args.code:
        mode_code(args.code, save)
    elif args.ceh:
        mode_ceh(args.ceh, save)
    elif args.module:
        try:
            num = int(args.module[0])
        except ValueError:
            print("[ERROR] Module number must be an integer 1-20")
            sys.exit(1)
        mode_module(num, args.module[1], save)
    elif args.quiz is not None:
        mode_quiz(args.quiz, save)
    elif args.mitre:
        mode_mitre(args.mitre, save)
    elif args.osint:
        mode_osint(args.osint, save)
    elif args.pentest:
        mode_pentest(args.pentest, save)
    elif args.all:
        mode_all_modules(args.all, save)
    elif args.chat:
        mode_chat(save)
    else:
        parser.print_help()
if __name__ == "__main__":
    main()
