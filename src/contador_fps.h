/* El contador de FPS. Lo incluye src/platform/pret_sdl/sdl2.c, donde lo pone tools/cambios.py.
 *
 * Arranca encendido, y R3 lo apaga y lo enciende (input_uwp.c). Se pinta sobre la propia imagen del juego, justo antes de
 * enseñarla: no hay ninguna capa de texto en la que apoyarse. */
int gMostrarFps = 1;

#define FPS_ANCHO 5
#define FPS_ALTO  7

/* 0-9 y F, P, S en 5x7. Un bit por píxel; el bit 4 es la columna de la izquierda. */
static const unsigned char sFpsFuente[13][FPS_ALTO] = {
    { 0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E },  /* 0 */
    { 0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E },  /* 1 */
    { 0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F },  /* 2 */
    { 0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E },  /* 3 */
    { 0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02 },  /* 4 */
    { 0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E },  /* 5 */
    { 0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E },  /* 6 */
    { 0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08 },  /* 7 */
    { 0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E },  /* 8 */
    { 0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C },  /* 9 */
    { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10 },  /* F */
    { 0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10 },  /* P */
    { 0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E },  /* S */
};

static int FpsIndiceGlifo(char c)
{
    if (c >= '0' && c <= '9') {
        return c - '0';
    }
    if (c == 'F') {
        return 10;
    }
    if (c == 'P') {
        return 11;
    }
    if (c == 'S') {
        return 12;
    }
    return -1;  /* el espacio y cualquier otra cosa: solo avanzan */
}

static void FpsDibujaTexto(uint16_t *lienzo, const char *s, int x0, int y0)
{
    int pasada;

    /* Dos pasadas: primero la sombra negra, un píxel más ancha por cada lado, y después el trazo blanco. A la vez, la sombra
     * de un píxel borraría el centro del vecino ya pintado y el número saldría descosido. */
    for (pasada = 0; pasada < 2; pasada++) {
        const uint16_t color = pasada ? 0xFFFF : 0x8000;  /* ABGR1555: blanco y negro, opacos */
        const int d = pasada ? 0 : 1;
        int x = x0;
        int i;

        for (i = 0; s[i] != '\0'; i++) {
            const int g = FpsIndiceGlifo(s[i]);
            int fila;

            if (g >= 0) {
                for (fila = 0; fila < FPS_ALTO; fila++) {
                    int col;
                    for (col = 0; col < FPS_ANCHO; col++) {
                        int dy;
                        if ((sFpsFuente[g][fila] & (1 << (FPS_ANCHO - 1 - col))) == 0) {
                            continue;
                        }
                        for (dy = -d; dy <= d; dy++) {
                            int dx;
                            for (dx = -d; dx <= d; dx++) {
                                const int px = x + col + dx;
                                const int py = y0 + fila + dy;
                                if (px < 0 || px >= DISPLAY_WIDTH
                                    || py < 0 || py >= DISPLAY_HEIGHT) {
                                    continue;
                                }
                                lienzo[py * DISPLAY_WIDTH + px] = color;
                            }
                        }
                    }
                }
            }
            x += FPS_ANCHO + 1;
        }
    }
}

static void FpsDibuja(uint16_t *lienzo)
{
    static Uint32 t0 = 0;
    static int cuadros = 0;
    static char texto[16];
    const Uint32 ahora = SDL_GetTicks();

    /* La medida sigue corriendo con el contador oculto: al encenderlo ya hay un valor fresco, en vez de medio segundo en
     * blanco. */
    if (t0 == 0) {
        t0 = ahora;
    }
    cuadros++;
    if (ahora - t0 >= 500) {
        SDL_snprintf(texto, sizeof texto, "%d FPS",
                     (int)((double)cuadros * 1000.0 / (double)(ahora - t0) + 0.5));
        t0 = ahora;
        cuadros = 0;
    }
    if (!gMostrarFps || texto[0] == '\0') {
        return;
    }
    FpsDibujaTexto(lienzo, texto,
                   DISPLAY_WIDTH - (int)SDL_strlen(texto) * (FPS_ANCHO + 1) - 2, 3);
}
