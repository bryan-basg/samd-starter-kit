---
name: commit-selectivo-parcial
description: Des-mezcla un archivo compartido (config generada, locale, tipos de contrato) que quedó entreverado con el trabajo de otra sesión paralela, para commitear SOLO lo propio sin pisar lo ajeno. Úsala cuando hay una sesión paralela activa tocando los mismos archivos y necesitás separar tus cambios de los ajenos antes de commitear.
---

# commit-selectivo-parcial — separar lo tuyo de otra sesión

Commiteá SOLO tus cambios sin barrer ni pisar los de la otra sesión. Nunca `git add -A` ni `-u`.

## Caso 1 — un archivo de datos o config con entradas de las dos

(locale, feature flags, fixture)

1. **Backup** del archivo, con TODO mezclado, a un lugar temporal.
2. **`git checkout <archivo>`**: vuelve a HEAD. ⚠️ Borra también lo ajeno del árbol: por eso va primero el backup.
3. **Reaplicá SOLO lo tuyo con un script** que navegue la estructura (JSON/YAML) y escriba únicamente tus claves. Que ningún agente reescriba el archivo entero: se pierden estructura y claves dinámicas.
4. **`git add <archivo>`** y **`git commit -m "<msg>" -- <tus rutas>`**, con OK del dueño. El índice es uno por carpeta de trabajo: sin las rutas, el commit se lleva lo que la otra sesión preparó. Mirá justo antes `git diff --cached --name-only`.
5. **Restaurá el backup**: devuelve el bloque ajeno intacto.

Respetá el contrato del archivo (placeholders, glosario, plurales) y corré su verificador si existe.

## Caso 2 — archivos GENERADOS (contrato de API, tipos)

**Regenerá desde un `git worktree` limpio, NUNCA desde el árbol de trabajo** si hay código ajeno sin commitear: se colaría en el contrato. `git stash` no sirve.

```bash
git worktree add <ruta-temporal> <commit-o-rama-limpia>
# regenerar DENTRO del worktree y copiar el resultado a tu árbol
git worktree remove <ruta-temporal>
```

## Cierre

`git status`: solo lo tuyo entró, lo ajeno sigue sin tocar y el contrato generado no arrastró símbolos de la otra sesión. Reportá qué entró y qué quedó afuera.
