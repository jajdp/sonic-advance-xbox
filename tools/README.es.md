# tools/

*(English: [README.md](README.md))*

Se ejecutan en este orden, como dice [`../docs/INSTALL.es.md`](../docs/INSTALL.es.md):

| | |
|---|---|
| `preparar.ps1` | Baja el proyecto del juego y aquello con lo que se compila, y pone en él nuestros cambios |
| `compilar.ps1 -Juego sa2 -Rom <tu ROM>` | Compila el juego. Si se corta, o cambias algo, sigue por donde iba |
| `empaquetar.ps1 -Juego sa2 -Version 1.0.0.0` | Lo empaqueta y lo firma con tu certificado |

`-Juego` es `sa2`, *Sonic Advance 2*, o `sa1`, *Sonic Advance*.

Estos son los que usan ellos, y no se ejecutan solos:

| | |
|---|---|
| `comun.ps1` | Lo que comparten los otros tres |
| `cambios.py` | Los cambios que necesita el proyecto del juego |
| `construir_uwp.py` | Compila el juego para la consola, leyendo en el propio proyecto cómo se compila |
| `mosaicos.py` | Dibuja las imágenes que falten en el paquete |

No hay ninguna ruta que editar: todo va en la carpeta que contiene a este repositorio. Cada paso deja todo lo que dice en
`registros\`, al lado.

`-Version` tiene que subir en cada paquete. La consola no cambia un paquete instalado por otro que lleve la misma versión, y el fallo
parece que la compilación nueva está rota.
