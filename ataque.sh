#!/bin/bash

IMAGE="img.jpeg"
WORDLIST="guate_wordlist.txt"
OUTPUT="salida.txt"
LOG="ataque_log.txt"

echo "[*] Iniciando ataque con stegseek..."
echo "[*] Imagen   : $IMAGE"
echo "[*] Wordlist : $WORDLIST"
echo "[*] Inicio   : $(date)" | tee $LOG

stegseek "$IMAGE" "$WORDLIST" "$OUTPUT" 2>&1 | tee -a $LOG

if [ -f "$OUTPUT" ]; then
    echo ""
    echo "================================"
    echo "[+] ARCHIVO EXTRAIDO: $OUTPUT"
    echo "[+] Fin: $(date)"
    echo "================================"
    echo ""
    echo "[*] Contenido:"
    cat "$OUTPUT"
else
    echo "[-] No se encontró la contraseña."
fi
