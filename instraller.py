#!/usr/bin/env python3
"""
╔════════════════════════════════════════════════════════════════════════════════╗
║                         ██╗███╗   ██╗███████╗████████╗ █████╗ ██╗     ██╗     ║
║                         ██║████╗  ██║██╔════╝╚══██╔══╝██╔══██╗██║     ██║     ║
║                         ██║██╔██╗ ██║███████╗   ██║   ███████║██║     ██║     ║
║                         ██║██║╚██╗██║╚════██║   ██║   ██╔══██║██║     ██║     ║
║                         ██║██║ ╚████║███████║   ██║   ██║  ██║███████╗███████╗║
║                         ╚═╝╚═║  ╚═══╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚══════╝║
║                                                                                ║
║                    Ultimate Wi‑Fi Handshake Tool Installer                     ║
║         Installs: aircrack-ng, hcxtools, mdk4, reaver, hashcat, etc.          ║
║                   Python: rich | Config file | Launcher                        ║
╚════════════════════════════════════════════════════════════════════════════════╝
"""

import subprocess
import sys
import os
import platform
import json
from pathlib import Path

# ========== CONSTANTS ==========
REQUIRED_TOOLS = [
    "aircrack-ng", "tcpdump", "iw", "curl"
]
OPTIONAL_TOOLS = {
    "hcxtools": "For PMKID capture (recommended)",
    "mdk4": "For advanced flood attacks (stealth deauth)",
    "reaver": "For WPS PIN attacks (if target has WPS)",
    "hashcat": "For automatic cracking (highly recommended)"
}
PYTHON_PACKAGES = ["rich"]
CONFIG_PATH = Path.home() / ".wifi_ultimate_config.json"
LAUNCHER_PATH = "/usr/local/bin/wifi-ultimate"


# ========== UTILITIES ==========
def run_cmd(cmd: str, capture=True, timeout=60) -> tuple:
    """Run shell command, return (stdout, stderr, returncode)."""
    try:
        if capture:
            proc = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
            return proc.stdout, proc.stderr, proc.returncode
        else:
            proc = subprocess.run(cmd, shell=True, timeout=timeout)
            return "", "", proc.returncode
    except subprocess.TimeoutExpired:
        return "", "Timeout", -1
    except Exception as e:
        return "", str(e), -1


def print_banner():
    banner = r"""
[1;36m
╔════════════════════════════════════════════════════════════════════════════════╗
║                         ██╗███╗   ██╗███████╗████████╗ █████╗ ██╗     ██╗     ║
║                         ██║████╗  ██║██╔════╝╚══██╔══╝██╔══██╗██║     ██║     ║
║                         ██║██╔██╗ ██║███████╗   ██║   ███████║██║     ██║     ║
║                         ██║██║╚██╗██║╚════██║   ██║   ██╔══██║██║     ██║     ║
║                         ██║██║ ╚████║███████║   ██║   ██║  ██║███████╗███████╗║
║                         ╚═╝╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚══════╝║
║                                                                                ║
║                    Ultimate Wi‑Fi Handshake Tool Installer                     ║
║         Installs: aircrack-ng, hcxtools, mdk4, reaver, hashcat, etc.          ║
║                   Python: rich | Config file | Launcher                        ║
╚════════════════════════════════════════════════════════════════════════════════╝
[0m
"""
    print(banner)


def check_os():
    """Only allow Linux."""
    if platform.system().lower() != "linux":
        print("[ERROR] This installer works only on Linux (Kali/Ubuntu/Debian).")
        sys.exit(1)
    print("[✓] OS: Linux")


def check_python():
    """Require Python 3.8+."""
    if sys.version_info < (3, 8):
        print("[ERROR] Python 3.8 or higher required.")
        sys.exit(1)
    print(f"[✓] Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")


def install_system_tools():
    """Install required and optional tools via apt."""
    print("\n[*] Checking system tools...")
    missing_required = []
    for tool in REQUIRED_TOOLS:
        if run_cmd(f"which {tool}", capture=True)[2] != 0:
            missing_required.append(tool)
    if missing_required:
        print(f"[!] Missing required tools: {', '.join(missing_required)}")
        ans = input("Install them with apt? (y/n): ").strip().lower()
        if ans == 'y':
            print("    Updating package list...")
            run_cmd("sudo apt update", capture=False)
            print(f"    Installing: {' '.join(missing_required)}")
            run_cmd(f"sudo apt install -y {' '.join(missing_required)}", capture=False)
            print("[✓] Required tools installed.")
        else:
            print("[ERROR] Required tools missing. Exiting.")
            sys.exit(1)
    else:
        print("[✓] All required tools present.")

    # Optional tools (ask user)
    print("\n[*] Optional tools (for advanced attacks):")
    install_optional = {}
    for tool, desc in OPTIONAL_TOOLS.items():
        if run_cmd(f"which {tool}", capture=True)[2] == 0:
            print(f"    [✓] {tool} already installed")
            install_optional[tool] = True
        else:
            print(f"    [ ] {tool} – {desc}")
            ans = input(f"        Install {tool}? (y/n): ").strip().lower()
            install_optional[tool] = (ans == 'y')
    # Install selected optional tools
    to_install = [t for t, yes in install_optional.items() if yes]
    if to_install:
        print(f"    Installing: {' '.join(to_install)}")
        run_cmd(f"sudo apt install -y {' '.join(to_install)}", capture=False)
        print("[✓] Optional tools installed.")
    else:
        print("[*] No optional tools selected.")


def install_python_packages():
    """Install required Python packages."""
    print("\n[*] Installing Python packages...")
    for pkg in PYTHON_PACKAGES:
        print(f"    → {pkg}", end=" ")
        _, err, code = run_cmd(f"pip3 install {pkg}")
        if code == 0:
            print("[✓] OK")
        else:
            # Try --user
            _, err2, code2 = run_cmd(f"pip3 install --user {pkg}")
            if code2 == 0:
                print("[✓] OK (--user)")
            else:
                print(f"[✗] Failed: {err2[:60]}")
                print("    You may need to run: pip3 install --user rich")


def create_config():
    """Create configuration file interactively."""
    print("\n[*] Creating configuration file...")
    if CONFIG_PATH.exists():
        overwrite = input(f"Config already exists at {CONFIG_PATH}. Overwrite? (y/n): ").strip().lower()
        if overwrite != 'y':
            print("[*] Keeping existing config.")
            return
    # Ask for settings
    print("\n    Configuration options (press Enter for defaults):")
    capture_duration = input("    Passive capture duration (seconds) [180]: ").strip()
    capture_duration = int(capture_duration) if capture_duration.isdigit() else 180
    deauth_packets = input("    Deauth packets per burst [5]: ").strip()
    deauth_packets = int(deauth_packets) if deauth_packets.isdigit() else 5
    stealth = input("    Enable stealth mode (random delays, mdk4 if available) [y/n] (default y): ").strip().lower()
    stealth_mode = stealth != 'n'
    enable_pmkid = input("    Enable PMKID capture [y/n] (default y): ").strip().lower()
    enable_pmkid = enable_pmkid != 'n'
    enable_wps = input("    Enable WPS PIN attacks [y/n] (default n): ").strip().lower()
    enable_wps = enable_wps == 'y'
    # Wordlist paths
    wordlist_paths = []
    default_wl = "/usr/share/wordlists/rockyou.txt"
    if os.path.exists(default_wl):
        wordlist_paths.append(default_wl)
    extra = input("    Extra wordlist path (or press Enter): ").strip()
    if extra and os.path.exists(extra):
        wordlist_paths.append(extra)
    if not wordlist_paths:
        wordlist_paths = ["/usr/share/wordlists/rockyou.txt"]  # will be checked at runtime
    # Hashcat rules/masks
    rules = ["best64.rule", "rockyou-30000.rule"]
    masks = ["?l?l?l?l?l?l?l?l", "?d?d?d?d?d?d?d?d"]
    config = {
        "capture_duration_passive": capture_duration,
        "deauth_packets": deauth_packets,
        "deauth_rate_limit": 2,
        "enable_pmkid": enable_pmkid,
        "enable_wps": enable_wps,
        "stealth_mode": stealth_mode,
        "wordlist_paths": wordlist_paths,
        "hashcat_rules": rules,
        "hashcat_masks": masks,
        "interface": "auto",
        "max_attack_attempts": 10
    }
    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=4)
    print(f"[✓] Config saved to {CONFIG_PATH}")


def create_launcher():
    """Create launcher script in /usr/local/bin."""
    script_dir = Path(__file__).parent.absolute()
    main_script = script_dir / "wifi_ultimate.py"
    if not main_script.exists():
        print(f"[!] main script not found at {main_script}. Launcher not created.")
        print("    Please ensure wifi_ultimate.py is in the same directory as this installer.")
        return
    content = f"""#!/bin/bash
# Launcher for Ultimate Wi‑Fi Handshake Tool
echo "Starting Ultimate Wi‑Fi Handshake Capture & Cracking Tool..."
sudo python3 {main_script}
"""
    try:
        with open(LAUNCHER_PATH, "w") as f:
            f.write(content)
        os.chmod(LAUNCHER_PATH, 0o755)
        print(f"[✓] Launcher created: {LAUNCHER_PATH}")
        print("    You can now run: wifi-ultimate")
    except PermissionError:
        print(f"[!] Could not write to {LAUNCHER_PATH}. Run installer with sudo?")
        print("    Alternatively, run main script directly: sudo python3 wifi_ultimate.py")


def main():
    print_banner()
    print("[*] Starting installation...\n")
    check_os()
    check_python()
    install_system_tools()
    install_python_packages()
    create_config()
    create_launcher()
    print("\n[✓] Installation completed successfully!")
    print("\n[*] Next steps:")
    print("    1. If you installed optional tools, ensure they work (mdk4, reaver, hashcat).")
    print("    2. Run: wifi-ultimate")
    print("    3. For help, read the tool's on-screen instructions.")
    print("\n[dim]Note: The tool will automatically try 10 attack methods until handshake is captured.[/dim]")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Installation interrupted.")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        sys.exit(1)