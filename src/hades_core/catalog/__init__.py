"""
hades_core.catalog — Catálogo unificado de herramientas.

Factoriza las constantes DISTRO_TOOLS y TOOL_CATALOG que hoy viven
duplicadas en hades_local.py (Free) y hades_pro.py (Pro). Free usa
un subset (nmap, nikto, tshark, john, hashcat, aircrack-ng, metasploit);
Pro expande a WiFi, forense, post-explotación y cracking.

Las ediciones consumen este catálogo vía `catalog_for_distro(distro,
edition)` para filtrar qué herramientas ofrecer al usuario.
"""

from __future__ import annotations

from typing import Dict, List, Mapping

CATEGORIES: Dict[str, str] = {
    "recon":     "Reconocimiento y descubrimiento",
    "web":       "Auditoría de servicios web",
    "exploit":   "Explotación y post-explotación",
    "crack":     "Cracking de hashes y passwords",
    "traffic":   "Análisis de tráfico",
    "wifi":      "Auditoría WiFi",
    "forensic":  "Análisis forense y respuesta a incidentes",
    "reverse":   "Ingeniería inversa",
    "misc":      "Utilidades generales",
}


# Catálogo canónico (superset de Free + Pro). Cada entrada declara
# categoría, descripción y ediciones en las que se ofrece por defecto.
TOOL_CATALOG: Dict[str, Dict[str, object]] = {
    # ---- recon ----
    "nmap":         {"cat": "recon",    "desc": "Escáner de red y puertos",      "editions": ["free", "pro"]},
    "masscan":      {"cat": "recon",    "desc": "Escáner masivo de puertos",     "editions": ["pro"]},
    "netdiscover":  {"cat": "recon",    "desc": "Descubrimiento ARP",            "editions": ["pro"]},
    "whois":        {"cat": "recon",    "desc": "Consultas WHOIS",               "editions": ["free", "pro"]},
    "dig":          {"cat": "recon",    "desc": "Consultas DNS",                 "editions": ["free", "pro"]},
    "dnsrecon":     {"cat": "recon",    "desc": "Enumeración DNS",               "editions": ["pro"]},
    "fierce":       {"cat": "recon",    "desc": "Enumeración DNS agresiva",      "editions": ["pro"]},
    "theharvester": {"cat": "recon",    "desc": "OSINT emails/dominios",         "editions": ["pro"]},
    "recon-ng":     {"cat": "recon",    "desc": "Framework OSINT",               "editions": ["pro"]},
    "amass":        {"cat": "recon",    "desc": "Enumeración de subdominios",    "editions": ["pro"]},
    "subfinder":    {"cat": "recon",    "desc": "Búsqueda de subdominios",       "editions": ["pro"]},
    "hping3":       {"cat": "recon",    "desc": "Paquetes TCP/IP personalizados","editions": ["pro"]},
    # ---- web ----
    "nikto":        {"cat": "web",      "desc": "Escáner vulnerabilidades web",  "editions": ["free", "pro"]},
    "dirb":         {"cat": "web",      "desc": "Fuerza bruta directorios",      "editions": ["pro"]},
    "gobuster":     {"cat": "web",      "desc": "Fuerza bruta DNS/web",          "editions": ["pro"]},
    "sqlmap":       {"cat": "web",      "desc": "Inyección SQL",                 "editions": ["pro"]},
    "whatweb":      {"cat": "web",      "desc": "Identificación de tecnologías web", "editions": ["pro"]},
    "wfuzz":        {"cat": "web",      "desc": "Fuzzing web",                   "editions": ["pro"]},
    "wafw00f":      {"cat": "web",      "desc": "Detección de WAF",              "editions": ["pro"]},
    "wpscan":       {"cat": "web",      "desc": "Escáner WordPress",             "editions": ["pro"]},
    "sslscan":      {"cat": "web",      "desc": "Análisis SSL/TLS",              "editions": ["pro"]},
    "testssl":      {"cat": "web",      "desc": "Testing SSL/TLS",               "editions": ["pro"]},
    # ---- exploit ----
    "msfconsole":   {"cat": "exploit",  "desc": "Metasploit Framework",          "editions": ["free", "pro"]},
    "msfvenom":     {"cat": "exploit",  "desc": "Generador de payloads",         "editions": ["pro"]},
    "searchsploit": {"cat": "exploit",  "desc": "Base de datos de exploits",     "editions": ["pro"]},
    "crackmapexec": {"cat": "exploit",  "desc": "Post-explotación SMB/WinRM",    "editions": ["pro"]},
    "evil-winrm":   {"cat": "exploit",  "desc": "Shell WinRM",                   "editions": ["pro"]},
    "responder":    {"cat": "exploit",  "desc": "Spoofing LLMNR/NBT-NS",         "editions": ["pro"]},
    # ---- crack ----
    "hydra":        {"cat": "crack",    "desc": "Brute force de servicios",      "editions": ["pro"]},
    "medusa":       {"cat": "crack",    "desc": "Brute force paralelo",          "editions": ["pro"]},
    "john":         {"cat": "crack",    "desc": "John the Ripper",               "editions": ["free", "pro"]},
    "hashcat":      {"cat": "crack",    "desc": "Cracker GPU de hashes",         "editions": ["free", "pro"]},
    "hashid":       {"cat": "crack",    "desc": "Identificador de hashes",       "editions": ["pro"]},
    # ---- traffic ----
    "tshark":       {"cat": "traffic",  "desc": "Wireshark CLI",                 "editions": ["free", "pro"]},
    "tcpdump":      {"cat": "traffic",  "desc": "Sniffer de paquetes",           "editions": ["free", "pro"]},
    "wireshark":    {"cat": "traffic",  "desc": "Analizador gráfico de tráfico", "editions": ["pro"]},
    "ettercap":     {"cat": "traffic",  "desc": "MitM / ARP spoofing",           "editions": ["pro"]},
    "bettercap":    {"cat": "traffic",  "desc": "MitM moderno",                  "editions": ["pro"]},
    # ---- wifi ----
    "aircrack-ng":  {"cat": "wifi",     "desc": "Cracking WPA/WEP",              "editions": ["free", "pro"]},
    "airodump-ng":  {"cat": "wifi",     "desc": "Captura de paquetes WiFi",      "editions": ["pro"]},
    "aireplay-ng":  {"cat": "wifi",     "desc": "Inyección WiFi",                "editions": ["pro"]},
    "airmon-ng":    {"cat": "wifi",     "desc": "Modo monitor",                  "editions": ["pro"]},
    "iwconfig":     {"cat": "wifi",     "desc": "Config wireless legacy",        "editions": ["free", "pro"]},
    "iwlist":       {"cat": "wifi",     "desc": "Scan de redes",                 "editions": ["free", "pro"]},
    "iw":           {"cat": "wifi",     "desc": "Utilidad wireless moderna",     "editions": ["free", "pro"]},
    # ---- forensic ----
    "volatility3":  {"cat": "forensic", "desc": "Memory forensics",              "editions": ["pro"]},
    "autopsy":      {"cat": "forensic", "desc": "Plataforma forense",            "editions": ["pro"]},
    "binwalk":      {"cat": "forensic", "desc": "Análisis de firmware",          "editions": ["pro"]},
    "foremost":     {"cat": "forensic", "desc": "File carving",                  "editions": ["pro"]},
    "bulk-extractor": {"cat": "forensic","desc": "Extracción de artefactos",     "editions": ["pro"]},
    "strings":      {"cat": "forensic", "desc": "Strings imprimibles",           "editions": ["free", "pro"]},
    "file":         {"cat": "forensic", "desc": "Identificador de archivos",     "editions": ["free", "pro"]},
    "exiftool":     {"cat": "forensic", "desc": "Metadatos de archivos",         "editions": ["pro"]},
    "steghide":     {"cat": "forensic", "desc": "Esteganografía",                "editions": ["pro"]},
    # ---- reverse ----
    "gdb":          {"cat": "reverse",  "desc": "GNU Debugger",                  "editions": ["pro"]},
    "radare2":      {"cat": "reverse",  "desc": "Framework reversing",           "editions": ["pro"]},
    "ghidra":       {"cat": "reverse",  "desc": "NSA reverse engineering suite", "editions": ["pro"]},
    "objdump":      {"cat": "reverse",  "desc": "Disassembler",                  "editions": ["free", "pro"]},
    "ltrace":       {"cat": "reverse",  "desc": "Trazador de libc",              "editions": ["pro"]},
    "strace":       {"cat": "reverse",  "desc": "Trazador de syscalls",          "editions": ["pro"]},
    # ---- misc ----
    "openssl":      {"cat": "misc",     "desc": "Toolkit TLS/SSL",               "editions": ["free", "pro"]},
    "curl":         {"cat": "misc",     "desc": "HTTP client",                   "editions": ["free", "pro"]},
    "wget":         {"cat": "misc",     "desc": "Descarga HTTP",                 "editions": ["free", "pro"]},
    "git":          {"cat": "misc",     "desc": "Control de versiones",          "editions": ["free", "pro"]},
    "python3":      {"cat": "misc",     "desc": "Intérprete Python",             "editions": ["free", "pro"]},
    "nc":           {"cat": "misc",     "desc": "Netcat",                        "editions": ["free", "pro"]},
    "netcat":       {"cat": "misc",     "desc": "Netcat (alias)",                "editions": ["free", "pro"]},
    "socat":        {"cat": "misc",     "desc": "Socat",                         "editions": ["pro"]},
    "proxychains":  {"cat": "misc",     "desc": "Proxy chains",                  "editions": ["pro"]},
    "ss":           {"cat": "misc",     "desc": "Socket statistics",             "editions": ["free", "pro"]},
    "traceroute":   {"cat": "misc",     "desc": "Traza de ruta",                 "editions": ["free", "pro"]},
    "ping":         {"cat": "misc",     "desc": "ICMP echo",                     "editions": ["free", "pro"]},
    "ip":           {"cat": "misc",     "desc": "iproute2",                      "editions": ["free", "pro"]},
    "nmcli":        {"cat": "misc",     "desc": "NetworkManager CLI",            "editions": ["free", "pro"]},
}


# Catálogo por distro — qué paquetes suelen estar disponibles vía apt/pacman.
# Derivado de DISTRO_TOOLS de hades_pro.py. Se usa para sugerir instalaciones.
DISTRO_TOOLS: Dict[str, List[str]] = {
    "kali": [
        "nmap","masscan","netdiscover","nikto","dirb","gobuster","wfuzz","sqlmap",
        "whatweb","wafw00f","hydra","medusa","john","hashcat","aircrack-ng",
        "airodump-ng","aireplay-ng","airmon-ng","iwconfig","iwlist","iw",
        "msfconsole","msfvenom","searchsploit","tshark","tcpdump","wireshark",
        "ettercap","bettercap","responder","crackmapexec","evil-winrm",
        "volatility3","autopsy","binwalk","foremost","bulk-extractor","strings",
        "file","exiftool","steghide","gdb","radare2","ghidra","objdump",
        "ltrace","strace","sslscan","testssl","hashid","hping3","dnsrecon",
        "fierce","theharvester","recon-ng","subfinder","amass","wpscan",
        "openssl","curl","wget","git","python3","nc","netcat","socat","proxychains",
    ],
    "parrot": [
        "nmap","masscan","netdiscover","nikto","dirb","gobuster","sqlmap",
        "hydra","john","hashcat","aircrack-ng","airodump-ng","aireplay-ng",
        "airmon-ng","msfconsole","msfvenom","searchsploit","tshark","tcpdump",
        "wireshark","volatility3","binwalk","strings","file","exiftool",
        "gdb","radare2","objdump","hashid","hping3","dnsrecon","theharvester",
        "recon-ng","wpscan","openssl","curl","wget","git","python3","nc",
        "netcat","socat","sslscan","testssl","crackmapexec",
    ],
    "purple": [
        "nmap","masscan","netdiscover","nikto","dirb","gobuster","sqlmap",
        "hydra","john","hashcat","aircrack-ng","airodump-ng","aireplay-ng",
        "airmon-ng","msfconsole","searchsploit","tshark","tcpdump","wireshark",
        "volatility3","binwalk","strings","file","exiftool","gdb","radare2",
        "hashid","hping3","dnsrecon","openssl","curl","wget","git","python3",
        "nc","netcat","sslscan","crackmapexec","responder",
    ],
    "ubuntu": [
        "nmap","tshark","tcpdump","strings","file","objdump","openssl",
        "curl","wget","git","python3","nc","netcat","ss","dig","whois",
        "traceroute","ping","ip","iwconfig","iwlist","iw","aircrack-ng",
        "john","hashcat","nikto","dirb",
    ],
    "debian": [
        "nmap","tshark","tcpdump","strings","file","objdump","openssl",
        "curl","wget","git","python3","nc","netcat","ss","dig","whois",
    ],
}


def catalog_for_distro(
    distro: str, edition: str = "pro"
) -> Dict[str, Dict[str, object]]:
    """Subconjunto de TOOL_CATALOG aplicable a esta distro y edición.

    Si la distro no figura en DISTRO_TOOLS, devuelve un diccionario vacío
    (estricto): la resolución de "qué hay instalado en un SO desconocido" es
    responsabilidad de `system.detect_tools()`.
    """
    edition = edition.lower()
    distro_norm = distro.lower()
    if distro_norm not in DISTRO_TOOLS:
        return {}
    distro_list = set(DISTRO_TOOLS[distro_norm])
    out: Dict[str, Dict[str, object]] = {}
    for name, meta in TOOL_CATALOG.items():
        editions = meta.get("editions") or []
        if edition not in editions:
            continue
        if name not in distro_list:
            continue
        out[name] = dict(meta)
    return out


def tools_by_category(
    catalog: Mapping[str, Mapping[str, object]] = TOOL_CATALOG,
) -> Dict[str, List[str]]:
    """Agrupa herramientas por categoría."""
    groups: Dict[str, List[str]] = {c: [] for c in CATEGORIES}
    for name, meta in catalog.items():
        cat = str(meta.get("cat", "misc"))
        groups.setdefault(cat, []).append(name)
    for cat in groups:
        groups[cat].sort()
    return groups


__all__ = [
    "CATEGORIES",
    "TOOL_CATALOG",
    "DISTRO_TOOLS",
    "catalog_for_distro",
    "tools_by_category",
]
