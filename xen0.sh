#!/usr/bin/env bash
# ============================================================
#  X E N 0  (X0)
#  Unified Penetration Testing Framework
#  github.com/lethabokhedama-png/xen0
# ============================================================

set -euo pipefail

# ── Colours ───────────────────────────────────────────────────
GREEN='\033[0;32m'
BGREEN='\033[1;32m'
CYAN='\033[0;36m'
BCYAN='\033[1;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BRED='\033[1;31m'
MUTED='\033[0;90m'
BOLD='\033[1m'
DIM='\033[2m'
UNDERLINE='\033[4m'
RESET='\033[0m'

# ── Resolve project root (where this script lives) ────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ── Helpers ───────────────────────────────────────────────────
x0_run() { uv run python -m cli.main "$@"; }

banner() {
cat << 'BANNER'

  ██╗  ██╗███████╗███╗   ██╗ ██████╗
  ╚██╗██╔╝██╔════╝████╗  ██║██╔═████╗
   ╚███╔╝ █████╗  ██╔██╗ ██║██║██╔██║
   ██╔██╗ ██╔══╝  ██║╚██╗██║████╔╝██║
  ██╔╝ ██╗███████╗██║ ╚████║╚██████╔╝
  ╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝ ╚═════╝
BANNER
  echo -e "  ${BGREEN}Unified Penetration Testing Framework${RESET}"
  echo -e "  ${MUTED}github.com/lethabokhedama-png/xen0  •  v0.1.0${RESET}"
  echo
}

section() { echo -e "\n${BCYAN}${UNDERLINE}$1${RESET}"; }
cmd()     { echo -e "  ${BGREEN}$1${RESET}${MUTED}$2${RESET}"; }
flag()    { echo -e "    ${CYAN}$1${RESET}  ${DIM}$2${RESET}"; }
example() { echo -e "    ${MUTED}\$${RESET} ${GREEN}$1${RESET}"; }
note()    { echo -e "  ${YELLOW}ℹ  $1${RESET}"; }
err()     { echo -e "  ${BRED}✖  $1${RESET}" >&2; }
ok()      { echo -e "  ${BGREEN}✔  $1${RESET}"; }
sep()     { echo -e "  ${MUTED}$(printf '─%.0s' {1..56})${RESET}"; }


# ════════════════════════════════════════════════════════════
#  HELP
# ════════════════════════════════════════════════════════════
show_help() {
  banner
  echo -e "  ${BOLD}${UNDERLINE}USAGE${RESET}"
  echo -e "  ${GREEN}xen0${RESET} ${CYAN}<command> [subcommand] [flags]${RESET}"
  echo -e "  ${GREEN}x0${RESET}   ${CYAN}<command> [subcommand] [flags]${RESET}   ${MUTED}(alias)${RESET}"
  echo

  section "COMMANDS"
  cmd "xen0 scan"         "  — Run and manage scan jobs"
  cmd "xen0 report"       "  — Generate and list reports"
  cmd "xen0 tools"        "  — Browse registered tools"
  cmd "xen0 -cli"         "  — Drop into interactive REPL mode"
  cmd "xen0 --help"       "  — Show this help page"
  cmd "xen0 --version"    "  — Show version"
  cmd "xen0 --tools"      "  — Quick-list all tools"
  cmd "xen0 --status"     "  — Check API backend status"

  # ── SCAN ──
  section "SCAN COMMANDS"

  echo -e "\n  ${BOLD}${UNDERLINE}xen0 scan run${RESET}  ${DIM}— Launch a new scan${RESET}"
  sep
  flag "--tool,    -t  <name>"    "Tool to run (required)"
  flag "--target,  -T  <value>"   "Target IP, hostname, or URL (required)"
  flag "--profile, -p  <name>"    "Scan profile — tool specific (optional)"
  flag "--options, -o  <json>"    "Extra options as JSON string (optional)"
  flag "--save,    -s"            "Auto-save output to data/ after scan"
  flag "--output,  -O  <path>"    "Custom output path/filename (no extension)"
  flag "--format,  -f  <fmt>"     "Output format: json (default) | txt"
  flag "--no-stream"              "Submit job and return immediately"
  echo
  note "If --output is a bare name, saves to data/<name>.<fmt>"
  note "If --output is a path, saves exactly there"
  echo
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan run --tool nmap --target 10.0.0.1"
  example "xen0 scan run --tool nmap --target 10.0.0.1 --profile vuln --save"
  example "xen0 scan run --tool nuclei --target https://example.com --options '{\"severity\":\"high,critical\"}' --save"
  example "xen0 scan run --tool sqlmap --target 'http://site.com/page?id=1' --output /tmp/results/sqli --format txt"
  example "xen0 scan run --tool ffuf --target https://example.com --options '{\"mode\":\"dir\",\"threads\":60}'"
  example "xen0 scan run --tool gobuster --target https://example.com --options '{\"mode\":\"dns\"}' --save"
  example "xen0 scan run --tool metasploit --target 10.0.0.5 --options '{\"mode\":\"search\",\"search_term\":\"smb\"}'"
  echo

  echo -e "  ${BOLD}${UNDERLINE}xen0 scan list${RESET}  ${DIM}— List all scan jobs this session${RESET}"
  sep
  echo -e "  ${DIM}No flags required.${RESET}"
  echo -e "  ${UNDERLINE}Example:${RESET}"
  example "xen0 scan list"
  echo

  echo -e "  ${BOLD}${UNDERLINE}xen0 scan status <job-id>${RESET}  ${DIM}— View results of a job${RESET}"
  sep
  flag "--output, -O  <path>"     "Save results to file"
  flag "--format, -f  <fmt>"      "json (default) | txt"
  flag "--save,   -s"             "Auto-save to data/"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan status a1b2c3d4"
  example "xen0 scan status a1b2c3d4 --save"
  example "xen0 scan status a1b2c3d4 --output /tmp/my_result --format txt"
  echo

  echo -e "  ${BOLD}${UNDERLINE}xen0 scan cancel <job-id>${RESET}  ${DIM}— Cancel a running job${RESET}"
  sep
  echo -e "  ${UNDERLINE}Example:${RESET}"
  example "xen0 scan cancel a1b2c3d4"
  echo

  # ── REPORT ──
  section "REPORT COMMANDS"

  echo -e "\n  ${BOLD}${UNDERLINE}xen0 report generate <job-id>${RESET}  ${DIM}— Generate a report${RESET}"
  sep
  flag "--format, -f  <fmt>"      "json | html | all (default: json)"
  flag "--open,   -o"             "Open the report after generation"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 report generate a1b2c3d4"
  example "xen0 report generate a1b2c3d4 --format html --open"
  example "xen0 report generate a1b2c3d4 --format all"
  echo

  echo -e "  ${BOLD}${UNDERLINE}xen0 report list${RESET}  ${DIM}— List all saved reports${RESET}"
  sep
  echo -e "  ${UNDERLINE}Example:${RESET}"
  example "xen0 report list"
  echo

  # ── TOOLS ──
  section "TOOLS COMMANDS"

  echo -e "\n  ${BOLD}${UNDERLINE}xen0 tools list${RESET}  ${DIM}— Show all registered tools${RESET}"
  sep
  example "xen0 tools list"
  echo

  echo -e "  ${BOLD}${UNDERLINE}xen0 tools info <name>${RESET}  ${DIM}— Show tool details and usage hints${RESET}"
  sep
  example "xen0 tools info nmap"
  example "xen0 tools info nuclei"
  echo

  # ── TOOLS REFERENCE ──
  section "TOOL REFERENCE"

  echo -e "\n  ${BOLD}${UNDERLINE}nmap${RESET}  ${MUTED}[category: network]${RESET}"
  sep
  echo -e "  Network discovery, port scanning, service detection, OS fingerprinting."
  echo -e "  ${UNDERLINE}Profiles:${RESET}"
  flag "quick"    "Fast scan of common ports (-T4 -F)"
  flag "full"     "All 65535 ports (-T4 -p-)"
  flag "service"  "Service + version detection — default (-sV -sC)"
  flag "stealth"  "Slow SYN scan to avoid detection (-sS -T2)"
  flag "udp"      "Top 100 UDP ports"
  flag "vuln"     "NSE vulnerability scripts"
  flag "os"       "OS fingerprinting (-O)"
  echo -e "  ${UNDERLINE}Extra options:${RESET}"
  flag "ports"    "Port range e.g. 80,443 or 1-1024"
  flag "scripts"  "Custom NSE script e.g. http-headers"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan run --tool nmap --target 10.0.0.1 --profile service --save"
  example "xen0 scan run --tool nmap --target 10.0.0.0/24 --profile quick"
  example "xen0 scan run --tool nmap --target 10.0.0.1 --options '{\"profile\":\"vuln\",\"ports\":\"80,443,8080\"}'"
  echo

  echo -e "  ${BOLD}${UNDERLINE}sqlmap${RESET}  ${MUTED}[category: web]${RESET}"
  sep
  echo -e "  Automated SQL injection detection and database exploitation."
  flag "level"    "Test depth 1-5 (default: 2)"
  flag "risk"     "Risk of tests 1-3 (default: 1)"
  flag "dbs"      "Enumerate databases (true/false)"
  flag "dump"     "Dump database contents (true/false)"
  flag "dbms"     "Force DBMS e.g. mysql, postgresql, mssql"
  flag "data"     "POST data string"
  flag "cookie"   "Cookie header value"
  flag "headers"  "Array of extra headers"
  flag "tamper"   "Tamper script e.g. space2comment"
  flag "proxy"    "Proxy URL e.g. http://127.0.0.1:8080"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan run --tool sqlmap --target 'http://site.com/page?id=1' --save"
  example "xen0 scan run --tool sqlmap --target 'http://site.com/login' --options '{\"data\":\"user=a&pass=b\",\"level\":3}'"
  echo

  echo -e "  ${BOLD}${UNDERLINE}ffuf${RESET}  ${MUTED}[category: web]${RESET}"
  sep
  echo -e "  Fast web fuzzer for directory, file, and parameter discovery."
  flag "mode"        "dir | vhost | param (default: dir)"
  flag "wordlist"    "Path to wordlist (default: seclists common.txt)"
  flag "threads"     "Concurrent threads (default: 40)"
  flag "extensions"  "File extensions e.g. php,html,js"
  flag "filter_codes" "HTTP codes to filter out (default: 404)"
  flag "filter_size" "Filter by response size"
  flag "recursion"   "Enable recursive fuzzing (true/false)"
  flag "follow_redirects" "Follow HTTP redirects (true/false)"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan run --tool ffuf --target https://site.com --save"
  example "xen0 scan run --tool ffuf --target https://site.com --options '{\"mode\":\"dir\",\"extensions\":\"php,html\",\"threads\":80}'"
  example "xen0 scan run --tool ffuf --target https://site.com --options '{\"mode\":\"vhost\"}'"
  echo

  echo -e "  ${BOLD}${UNDERLINE}nikto${RESET}  ${MUTED}[category: web]${RESET}"
  sep
  echo -e "  Web server scanner — dangerous files, outdated software, misconfigurations."
  flag "port"     "Target port e.g. 8443"
  flag "ssl"      "Force SSL (true/false)"
  flag "tuning"   "Nikto tuning codes e.g. 1234"
  flag "plugins"  "Specific Nikto plugins to run"
  flag "proxy"    "Proxy URL"
  flag "auth"     "Basic auth user:pass"
  flag "timeout"  "Per-request timeout seconds (default: 10)"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan run --tool nikto --target https://site.com --save"
  example "xen0 scan run --tool nikto --target http://site.com --options '{\"port\":8080,\"tuning\":\"1234\"}'"
  echo

  echo -e "  ${BOLD}${UNDERLINE}nuclei${RESET}  ${MUTED}[category: web]${RESET}"
  sep
  echo -e "  Template-based scanner — CVEs, misconfigs, exposed panels, secrets."
  flag "severity"         "info | low | medium | high | critical (comma-separated)"
  flag "tags"             "Template tags e.g. cve,rce,sqli"
  flag "templates"        "Custom template path"
  flag "exclude_tags"     "Tags to skip"
  flag "rate_limit"       "Max requests per second (default: 100)"
  flag "concurrency"      "Parallel templates (default: 25)"
  flag "update_templates" "Pull latest templates before scan"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan run --tool nuclei --target https://site.com --save"
  example "xen0 scan run --tool nuclei --target https://site.com --options '{\"severity\":\"high,critical\"}' --save"
  example "xen0 scan run --tool nuclei --target https://site.com --options '{\"tags\":\"cve,rce\",\"rate_limit\":50}'"
  echo

  echo -e "  ${BOLD}${UNDERLINE}gobuster${RESET}  ${MUTED}[category: recon]${RESET}"
  sep
  echo -e "  Directory brute-forcing, DNS subdomain enumeration, vhost discovery."
  flag "mode"        "dir | dns | vhost | fuzz (default: dir)"
  flag "wordlist"    "Path to wordlist"
  flag "threads"     "Concurrent threads (default: 30)"
  flag "extensions"  "File extensions for dir mode e.g. php,txt"
  flag "status_codes" "Allowed HTTP codes e.g. 200,204,301"
  flag "show_ips"    "Show IPs for DNS results (true/false)"
  flag "proxy"       "Proxy URL"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan run --tool gobuster --target https://site.com --save"
  example "xen0 scan run --tool gobuster --target site.com --options '{\"mode\":\"dns\"}' --save"
  example "xen0 scan run --tool gobuster --target https://site.com --options '{\"mode\":\"dir\",\"extensions\":\"php,bak\"}'"
  echo

  echo -e "  ${BOLD}${UNDERLINE}metasploit${RESET}  ${MUTED}[category: exploit]${RESET}"
  sep
  echo -e "  Exploit framework — module execution, auxiliary scanners, payload generation."
  flag "mode"        "module | auxiliary | payload | search"
  flag "module"      "Module path e.g. auxiliary/scanner/smb/smb_ms17_010"
  flag "search_term" "Search term for search mode"
  flag "rhosts"      "Target hosts (overrides target arg)"
  flag "rport"       "Target port"
  flag "lhost"       "Local host for reverse shells"
  flag "lport"       "Local port (default: 4444)"
  flag "payload"     "Payload for payload mode e.g. linux/x64/shell_reverse_tcp"
  flag "format"      "Payload format e.g. elf, exe, py"
  flag "extra"       "Object of extra module options {\"KEY\":\"value\"}"
  echo -e "  ${UNDERLINE}Examples:${RESET}"
  example "xen0 scan run --tool metasploit --target 10.0.0.5 --options '{\"mode\":\"search\",\"search_term\":\"eternalblue\"}'"
  example "xen0 scan run --tool metasploit --target 10.0.0.5 --options '{\"mode\":\"auxiliary\",\"module\":\"scanner/smb/smb_ms17_010\"}'"
  example "xen0 scan run --tool metasploit --target 10.0.0.5 --options '{\"mode\":\"payload\",\"payload\":\"linux/x64/shell_reverse_tcp\",\"lhost\":\"10.0.0.1\"}'"
  echo

  # ── OUTPUT ──
  section "OUTPUT & SAVING"
  echo
  flag "--save"                    "Auto-save to data/x0_<tool>_<jobid>.<fmt>"
  flag "--output my_scan"          "Save to data/my_scan.json"
  flag "--output results/my_scan"  "Save to results/my_scan.json (relative)"
  flag "--output /tmp/my_scan"     "Save to /tmp/my_scan.json (absolute)"
  flag "--format txt"              "Save as plain text summary instead of JSON"
  echo

  # ── INSTALL ──
  section "ADDING TO PATH (run from anywhere)"
  echo
  example "echo 'export PATH=\"\$PATH:~/xen0\"' >> ~/.bashrc && source ~/.bashrc"
  example "echo 'export PATH=\"\$PATH:~/xen0\"' >> ~/.zshrc  && source ~/.zshrc"
  echo -e "  ${DIM}Then use ${GREEN}xen0${RESET}${DIM} or ${GREEN}x0${RESET}${DIM} from any directory.${RESET}"
  echo

  # ── INTERACTIVE ──
  section "INTERACTIVE MODE"
  echo
  example "xen0 -cli"
  echo -e "  ${DIM}Drops into a live REPL — type commands without the 'xen0' prefix.${RESET}"
  echo -e "  ${DIM}Type ${GREEN}help${RESET}${DIM} inside the REPL for a command list, ${GREEN}exit${RESET}${DIM} to quit.${RESET}"
  echo
}


# ════════════════════════════════════════════════════════════
#  INTERACTIVE REPL
# ════════════════════════════════════════════════════════════
repl_help() {
  echo
  echo -e "  ${BCYAN}${UNDERLINE}INTERACTIVE MODE — COMMANDS${RESET}"
  echo
  echo -e "  ${BGREEN}scan run${RESET}   ${DIM}--tool <name> --target <value> [flags]${RESET}"
  echo -e "  ${BGREEN}scan list${RESET}  ${DIM}List all jobs this session${RESET}"
  echo -e "  ${BGREEN}scan status${RESET} ${DIM}<job-id>${RESET}"
  echo -e "  ${BGREEN}scan cancel${RESET} ${DIM}<job-id>${RESET}"
  echo
  echo -e "  ${BGREEN}report generate${RESET} ${DIM}<job-id> [--format json|html|all] [--open]${RESET}"
  echo -e "  ${BGREEN}report list${RESET}"
  echo
  echo -e "  ${BGREEN}tools list${RESET}"
  echo -e "  ${BGREEN}tools info${RESET} ${DIM}<name>${RESET}"
  echo
  echo -e "  ${BGREEN}status${RESET}     ${DIM}Check API backend health${RESET}"
  echo -e "  ${BGREEN}clear${RESET}      ${DIM}Clear the terminal${RESET}"
  echo -e "  ${BGREEN}help${RESET}       ${DIM}Show this message${RESET}"
  echo -e "  ${BGREEN}exit / quit${RESET} ${DIM}Leave interactive mode${RESET}"
  echo
}

run_repl() {
  banner
  echo -e "  ${BGREEN}Interactive Mode${RESET} — type ${CYAN}help${RESET} for commands, ${CYAN}exit${RESET} to quit"
  echo -e "  ${MUTED}All commands work without the 'xen0' prefix here.${RESET}"
  echo

  while true; do
    printf "${BGREEN}x0 ❯${RESET} "
    read -r input || break
    [[ -z "$input" ]] && continue

    case "$input" in
      exit|quit|q)
        echo -e "  ${MUTED}Exiting Xen0. Stay sharp.${RESET}"
        break
        ;;
      clear|cls)
        clear
        banner
        ;;
      help|--help|-h)
        repl_help
        ;;
      status)
        check_api_status
        ;;
      scan\ *|report\ *|tools\ *)
        # shellcheck disable=SC2086
        x0_run $input
        ;;
      *)
        err "Unknown command: '$input' — type help to see available commands"
        ;;
    esac
    echo
  done
}


# ════════════════════════════════════════════════════════════
#  API STATUS CHECK
# ════════════════════════════════════════════════════════════
check_api_status() {
  local url="http://localhost:8000/health"
  if command -v curl &>/dev/null; then
    local resp
    resp=$(curl -s --max-time 3 "$url" 2>/dev/null || echo "")
    if echo "$resp" | grep -q '"ok"'; then
      ok "API backend is online at http://localhost:8000"
    else
      err "API backend not reachable. Start it with:"
      echo -e "  ${CYAN}uv run uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload${RESET}"
    fi
  else
    note "curl not found — cannot check API status"
  fi
}


# ════════════════════════════════════════════════════════════
#  VERSION
# ════════════════════════════════════════════════════════════
show_version() {
  echo -e "${BGREEN}Xen0 (X0)${RESET} ${CYAN}v0.1.0${RESET}"
  echo -e "${MUTED}github.com/lethabokhedama-png/xen0${RESET}"
}


# ════════════════════════════════════════════════════════════
#  QUICK TOOLS LIST
# ════════════════════════════════════════════════════════════
quick_tools() {
  echo
  echo -e "  ${BCYAN}${UNDERLINE}REGISTERED TOOLS${RESET}\n"
  echo -e "  ${BGREEN}nmap${RESET}        ${MUTED}network${RESET}  — Port scanning, service detection, OS fingerprinting"
  echo -e "  ${BGREEN}sqlmap${RESET}      ${MUTED}web${RESET}      — SQL injection detection and exploitation"
  echo -e "  ${BGREEN}ffuf${RESET}        ${MUTED}web${RESET}      — Fast directory, file, and parameter fuzzing"
  echo -e "  ${BGREEN}nikto${RESET}       ${MUTED}web${RESET}      — Web server vulnerability scanning"
  echo -e "  ${BGREEN}nuclei${RESET}      ${MUTED}web${RESET}      — Template-based CVE and misconfiguration scanning"
  echo -e "  ${BGREEN}gobuster${RESET}    ${MUTED}recon${RESET}    — Directory brute-forcing and DNS enumeration"
  echo -e "  ${BGREEN}metasploit${RESET}  ${MUTED}exploit${RESET}  — Exploit framework, auxiliary scanners, payloads"
  echo
  echo -e "  ${DIM}Run ${GREEN}xen0 tools info <name>${RESET}${DIM} for full options and examples.${RESET}"
  echo
}


# ════════════════════════════════════════════════════════════
#  ENTRY POINT
# ════════════════════════════════════════════════════════════
if [[ $# -eq 0 ]]; then
  banner
  echo -e "  ${DIM}Usage: ${GREEN}xen0 <command> [flags]${RESET}"
  echo -e "  ${DIM}Run   ${GREEN}xen0 --help${RESET}${DIM} for full documentation.${RESET}"
  echo -e "  ${DIM}Run   ${GREEN}xen0 -cli${RESET}${DIM}  for interactive mode.${RESET}"
  echo
  exit 0
fi

case "$1" in
  --help|-h|help)
    show_help
    ;;
  --version|-v|version)
    show_version
    ;;
  --tools)
    quick_tools
    ;;
  --status)
    check_api_status
    ;;
  -cli|cli|interactive)
    run_repl
    ;;
  scan|report|tools)
    x0_run "$@"
    ;;
  *)
    err "Unknown command: '$1'"
    echo -e "  ${DIM}Run ${GREEN}xen0 --help${RESET}${DIM} to see all commands.${RESET}"
    exit 1
    ;;
esac
