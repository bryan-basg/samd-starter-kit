---
description: Escribir o auditar los textos que una persona lee cuando algo falla o cambia de estado — plantilla de 3 partes, palabras que no van y comandos de auditoría.
argument-hint: '<redactar un mensaje | auditar | revisar un diff>'
---

Todo mensaje de fallo dice, en este orden: **qué pasó** (sin culpar) · **qué pasa con lo suyo** (solo si es verdad) · **qué puede hacer** (una sola cosa).

* Nunca `error.message` ni el `detail` crudo en pantalla; nunca códigos HTTP, «token», «servidor» o «Error desconocido».
* Clave de i18n en todos los idiomas, un solo trato, glosario pre-certificación. Un fallo en un flujo de crisis dice qué hacer **ahora**.
* Zona off-limits: se audita y se ficha; cambiarla exige pedido dirigido de {{OWNER}}.

Procedimiento completo y comandos: skill `/mensajes-al-usuario`.
