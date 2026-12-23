# «Hice un cambio y no se ve en producción»

También: «se borran efectos» o «la web y la app no coinciden». Tiene causas conocidas: verificalas en orden ANTES de buscar un bug nuevo.

**Preguntá primero dónde lo vio.** La web se actualiza con el deploy; la app nativa empaquetada **NO**: hay que recompilar y reinstalar.

1. **Commits sin subir**, la causa más común: `git fetch` y `git rev-list origin/<rama-principal>..<rama-principal>`. Si devuelve hashes, producción no los tiene.
2. **Deploy en verde** para ese commit: `gh run list --branch <rama-principal> --limit 10`.
3. **Caché del Service Worker**: la versión nueva entra al cerrar y reabrir. Mientras tanto se ve la copia vieja, o HTML nuevo con assets viejos. **Borrar la caché del navegador NO alcanza.** Para forzarla, en la consola de la pestaña:

   ```js
   navigator.serviceWorker.getRegistrations().then(rs => rs.forEach(r => r.unregister()));
   caches.keys().then(ks => ks.forEach(k => caches.delete(k)));
   location.reload();
   ```

   Mejor una página de rescate propia que haga esto, sin tocar los datos locales de la persona.
4. **El ícono o el manifiesto de la PWA** los guarda el sistema operativo: a veces hay que desinstalar y reinstalar.

## El que NO es de caché ni de token

**Errores de autenticación en TODAS las rutas protegidas y error de servidor en alguna sin auth**: sospechá del **pool de conexiones agotado**. La dependencia de auth no consigue conexión y parece «token vencido». Confirmalo en los registros («no quedan conexiones»). Arreglo inmediato, con OK de {{OWNER}}: una revisión nueva que libere las colgadas, cambiando variables en modo **aditivo**, nunca el que reemplaza toda la lista.

## Cierre

Decile a {{OWNER}} el culpable y el paso EXACTO en su dispositivo: reabrir la web; si no alcanza, reinstalar la PWA; si es la app nativa, recompilar.
