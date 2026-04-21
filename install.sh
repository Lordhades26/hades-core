#!/usr/bin/env bash
#
# install.sh — instalador one-liner para HADES Free / hades-core
#
# Uso:
#   curl -fsSL https://raw.githubusercontent.com/Lordhades26/hades-core/main/install.sh | bash
#   o, mejor, descárgalo primero, audítalo, y ejecútalo:
#       curl -fsSL .../install.sh -o install.sh
#       less install.sh
#       bash install.sh
#
# Variables de entorno opcionales:
#   HADES_INSTALL_DIR   destino del clone (default: $HOME/.hades-core)
#   HADES_BIN_DIR       destino del symlink hades-agent (default: $HOME/.local/bin)
#   HADES_BRANCH        rama a instalar (default: main)
#   HADES_NO_OLLAMA=1   omite la verificación/instalación de Ollama
#   HADES_VENV=1        instala en un venv aislado (recomendado)
#

set -Eeuo pipefail

# ─── colores ────────────────────────────────────────────────────────────────
if [[ -t 1 ]]; then
  RED=$'\e[31m'; GRN=$'\e[32m'; YLW=$'\e[33m'; BLU=$'\e[34m'
  BLD=$'\e[1m'; DIM=$'\e[2m'; RST=$'\e[0m'
else
  RED=""; GRN=""; YLW=""; BLU=""; BLD=""; DIM=""; RST=""
fi

say()  { printf "%s▸%s %s\n" "$BLU" "$RST" "$*"; }
ok()   { printf "%s✓%s %s\n" "$GRN" "$RST" "$*"; }
warn() { printf "%s!%s %s\n" "$YLW" "$RST" "$*" >&2; }
die()  { printf "%s✗%s %s\n" "$RED" "$RST" "$*" >&2; exit 1; }

trap 'die "Instalación interrumpida (línea $LINENO)."' ERR

# ─── defaults ───────────────────────────────────────────────────────────────
INSTALL_DIR="${HADES_INSTALL_DIR:-$HOME/.hades-core}"
BIN_DIR="${HADES_BIN_DIR:-$HOME/.local/bin}"
BRANCH="${HADES_BRANCH:-main}"
REPO_URL="https://github.com/Lordhades26/hades-core.git"

cat <<'BANNER'

 ██╗  ██╗ █████╗ ██████╗ ███████╗███████╗
 ██║  ██║██╔══██╗██╔══██╗██╔════╝██╔════╝
 ███████║███████║██║  ██║█████╗  ███████╗
 ██╔══██║██╔══██║██║  ██║██╔══╝  ╚════██║
 ██║  ██║██║  ██║██████╔╝███████╗███████║
 ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝ ╚══════╝╚══════╝
        Autonomous Security Agent — installer

BANNER

# ─── 1. dependencias del sistema ───────────────────────────────────────────
say "Verificando dependencias mínimas…"
need=(python3 git curl)
for cmd in "${need[@]}"; do
  command -v "$cmd" >/dev/null 2>&1 || die "Falta '$cmd'. Instálalo y reintenta."
done

PY_VER=$(python3 -c 'import sys;print(f"{sys.version_info.major}.{sys.version_info.minor}")')
PY_MAJ=${PY_VER%%.*}
PY_MIN=${PY_VER##*.}
if (( PY_MAJ < 3 || (PY_MAJ == 3 && PY_MIN < 8) )); then
  die "Python ≥ 3.8 requerido (encontré $PY_VER)."
fi
ok "Python $PY_VER OK"

# ─── 2. detectar distro y sugerir paquetes opcionales ─────────────────────
DISTRO="unknown"
if [[ -r /etc/os-release ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  case "${ID:-}${ID_LIKE:-}" in
    *kali*)   DISTRO=kali   ;;
    *parrot*) DISTRO=parrot ;;
    *ubuntu*) DISTRO=ubuntu ;;
    *debian*) DISTRO=debian ;;
    *)        DISTRO="${ID:-unknown}" ;;
  esac
fi
say "Distro detectada: $DISTRO"

if [[ "$DISTRO" == "ubuntu" || "$DISTRO" == "debian" ]]; then
  if ! command -v nmap >/dev/null 2>&1; then
    warn "nmap no está instalado. HADES funciona sin él, pero los comandos"
    warn "scan/recon/audit lo necesitan. Instálalo cuando puedas:"
    echo  "    sudo apt-get install -y nmap nikto whois dnsutils openssl"
  fi
fi

# ─── 3. ollama (opcional pero recomendado) ─────────────────────────────────
if [[ "${HADES_NO_OLLAMA:-0}" != "1" ]]; then
  if command -v ollama >/dev/null 2>&1; then
    ok "Ollama detectado: $(ollama --version 2>&1 | head -n1 || true)"
  else
    warn "Ollama no encontrado. Puedes instalarlo después con:"
    echo  "    curl -fsSL https://ollama.com/install.sh | sh"
    warn "Mientras tanto, HADES corre con backend 'noop' (sin IA real)."
  fi
fi

# ─── 4. clone del repo ────────────────────────────────────────────────────
if [[ -d "$INSTALL_DIR/.git" ]]; then
  say "Repo ya existe en $INSTALL_DIR — actualizando…"
  git -C "$INSTALL_DIR" fetch --quiet origin "$BRANCH"
  git -C "$INSTALL_DIR" reset --quiet --hard "origin/$BRANCH"
else
  say "Clonando $REPO_URL → $INSTALL_DIR"
  mkdir -p "$(dirname "$INSTALL_DIR")"
  git clone --quiet --branch "$BRANCH" --depth 1 "$REPO_URL" "$INSTALL_DIR"
fi
ok  "Código en $INSTALL_DIR"

# ─── 5. instalación Python (venv opcional) ────────────────────────────────
PY_BIN="python3"
if [[ "${HADES_VENV:-0}" == "1" ]]; then
  say "Creando venv en $INSTALL_DIR/.venv"
  "$PY_BIN" -m venv "$INSTALL_DIR/.venv"
  # shellcheck disable=SC1091
  . "$INSTALL_DIR/.venv/bin/activate"
  PY_BIN="$INSTALL_DIR/.venv/bin/python"
fi

say "Instalando hades-core…"
"$PY_BIN" -m pip install --quiet --upgrade pip
"$PY_BIN" -m pip install --quiet -e "$INSTALL_DIR"
ok "hades-core instalado"

# ─── 6. wrapper hades-agent en $BIN_DIR ───────────────────────────────────
mkdir -p "$BIN_DIR"
WRAPPER="$BIN_DIR/hades-agent"
cat > "$WRAPPER" <<EOF
#!/usr/bin/env bash
exec "$PY_BIN" "$INSTALL_DIR/examples/hades_agent.py" "\$@"
EOF
chmod +x "$WRAPPER"
ok "Wrapper en $WRAPPER"

case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *)
    warn "$BIN_DIR no está en \$PATH. Añade a tu shell rc:"
    echo  "    export PATH=\"$BIN_DIR:\$PATH\""
    ;;
esac

# ─── 7. config inicial (opt-in) ───────────────────────────────────────────
USER_CFG="$HOME/.config/hades"
if [[ ! -f "$USER_CFG/hades.yaml" ]]; then
  mkdir -p "$USER_CFG"
  cp "$INSTALL_DIR/examples/hades.yaml"  "$USER_CFG/hades.yaml"
  cp "$INSTALL_DIR/examples/scope.yaml"  "$USER_CFG/scope.yaml"
  ok "Config de ejemplo en $USER_CFG/{hades,scope}.yaml — revísala antes de auditar."
fi

cat <<EOF

${BLD}${GRN}┌──────────────────────────────────────────────────────────────────┐${RST}
${BLD}${GRN}│  HADES instalado correctamente.                                  │${RST}
${BLD}${GRN}└──────────────────────────────────────────────────────────────────┘${RST}

  Próximos pasos:

    ${BLD}1.${RST} Comprobar estado:
       ${DIM}\$${RST} hades-agent status

    ${BLD}2.${RST} Editar tu scope autorizado:
       ${DIM}\$${RST} \$EDITOR $USER_CFG/scope.yaml

    ${BLD}3.${RST} Auditar tu red local (¡sólo redes autorizadas!):
       ${DIM}\$${RST} HADES_CONFIG=$USER_CFG/hades.yaml hades-agent fullaudit 192.168.1.0/24

  Documentación:  https://github.com/Lordhades26/hades-core
  Issues:         https://github.com/Lordhades26/hades-core/issues
  Pricing/Pro:    https://github.com/Lordhades26/hades-core/blob/main/PRICING.md

EOF
