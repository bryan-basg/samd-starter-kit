# Foto de una pantalla detrás del login, sin levantar el backend

Un arnés temporal que muestra el componente REAL con sus estilos reales y mockea solo lo que sin backend oculta el contenido.

1. **Andamiaje temporal en el frontend**: una carpeta (p. ej. `src/__preview/`) con un entry que renderiza el componente real, un HTML mínimo que lo carga y una config alternativa de Vite con un plugin que **intercepta imports por nombre** y mockea esos hooks (auth, datos, preferencias) con **datos de ejemplo**, nunca reales.
2. **Capturá con un navegador headless local**: ancho del dispositivo (~430 px en móvil), `fullPage` si hace falta. Otro idioma se fuerza antes de renderizar. El PNG va a una carpeta temporal fuera del repo.
3. **Una tira muy alta se corta en franjas** antes de mostrarla.
4. **Para iterar**, tocá el componente real y volvé a capturar.
5. **Borrá TODO el andamiaje al terminar**. Nada de esto se commitea.

**Reglas**: nunca un mockup inventado; mockeá lo mínimo, sin falsear estructura ni contenido.

**Muchas pantallas de una vez**: un spec E2E temporal con la sesión autenticada del proyecto. Cuesta más (levanta todo el stack) y también se borra.
