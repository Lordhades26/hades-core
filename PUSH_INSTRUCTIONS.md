# Cómo publicar `hades-core` en tu GitHub

Este repo local ya está listo para subir como **nuevo proyecto** en tu cuenta
`Lordhades26`, sin tocar el existente `hades_local`.

> Requiere `gh` (GitHub CLI) autenticado. Si no lo tienes:
> `sudo apt install gh` y luego `gh auth login`.

## Opción A — con GitHub CLI (recomendado, 2 comandos)

Desde la raíz del proyecto (`hades-core/`):

```bash
# 1) Crear el repo público en tu cuenta y empujar main
gh repo create Lordhades26/hades-core \
    --public \
    --source=. \
    --remote=origin \
    --description "HADES Core — autonomous security agent (Free + Pro)" \
    --push

# 2) Publicar la release v0.1.0 (opcional pero recomendado)
gh release create v0.1.0 \
    --title "hades-core v0.1.0" \
    --notes-file CHANGELOG.md
```

## Opción B — manualmente por web + git

1. Entra a https://github.com/new
2. **Owner**: `Lordhades26`
3. **Repository name**: `hades-core`
4. **Public**
5. **No** marques "Initialize with README" (ya tenemos uno).
6. Crea el repo.
7. Desde la raíz local:

```bash
git remote add origin git@github.com:Lordhades26/hades-core.git
# o https: git remote add origin https://github.com/Lordhades26/hades-core.git
git push -u origin main
git push origin v0.1.0   # si creaste el tag
```

## Habilitar GitHub Pages (landing page)

El landing está en `docs/index.html`. Para servirlo en
`https://lordhades26.github.io/hades-core/`:

1. Settings → Pages.
2. Source: **Deploy from a branch**.
3. Branch: `main`, folder: `/docs`.
4. Save. En 1-2 minutos el sitio estará online.

Después puedes actualizar `install.sh` y el README para que apunten al dominio
corto (opcional).

## Verificación post-push

```bash
# CI debería correr automáticamente (.github/workflows/ci.yml)
gh run list --limit 5

# Ver el instalador one-liner funcionando desde el repo público:
curl -fsSL https://raw.githubusercontent.com/Lordhades26/hades-core/main/install.sh | less
```

## Lo que NO se toca

- El repo existente `https://github.com/Lordhades26/hades_local` queda
  intacto. Este proyecto (`hades-core`) es un repo NUEVO y separado.
- El código privado de `hades_pro.py` no se incluye: sólo el wrapper de
  migración (`examples/hades_pro_wrapper.py`) que demuestra cómo adoptar
  `hades-core` sin exponer lógica propietaria.
