# Laboratorio de Esteganografía — Criptografía Aplicada

Universidad Mariano Gálvez de Guatemala  
Maestría en Redes y Telecomunicaciones — Seguridad Informática

## Descripción

Laboratorio forense que demuestra la detección y extracción de información oculta en imágenes mediante esteganografía, utilizando una wordlist personalizada construida con datos demográficos reales de Guatemala.

El flujo completo es:
1. Generar la wordlist guatemalteca
2. Ejecutar el ataque con stegseek
3. Extraer el archivo oculto en la imagen

---

## Requisitos

- Python 3.x
- stegseek

### Instalar stegseek en Kali Linux

```bash
sudo apt install stegseek
```

Si no está en los repos:

```bash
wget https://github.com/RickdeJager/stegseek/releases/download/v0.6/stegseek_0.6-1.deb
sudo dpkg -i stegseek_0.6-1.deb
```

---

## Estructura del proyecto

```
wordlist-custom/
├── generate_wordlist.py      # Generador de wordlist
├── ataque.sh                 # Script de ataque con stegseek
├── img.jpeg                  # Imagen analizada
├── male_names.txt            # Nombres masculinos guatemaltecos
├── female_names.txt          # Nombres femeninos guatemaltecos
├── surnames.txt              # Apellidos guatemaltecos
├── cities.txt                # Municipios de Guatemala
├── teams.txt                 # Equipos de fútbol guatemaltecos
├── cultural.txt              # Términos culturales guatemaltecos
├── sequences.txt             # Secuencias y patrones comunes
├── date_formats.txt          # Meses, días y años (1950-2026)
├── config_symbols.txt        # Símbolos usados en variaciones
├── config_separators.txt     # Separadores usados en combinaciones
└── .gitignore
```

> `guate_wordlist.txt`, `salida.txt` y `secreto.txt` no se incluyen en el repositorio y deben generarse localmente.

---

## Paso 1 — Generar la wordlist

```bash
python3 generate_wordlist.py
```

Esto genera `guate_wordlist.txt` en el mismo directorio. Dependiendo del hardware puede tardar entre 30 y 90 minutos. El archivo resultante pesa aproximadamente 5-15 GB antes de deduplicar.

Para deduplicar y reducir el tamaño:

```bash
sort -u guate_wordlist.txt -o guate_wordlist.txt
```

Para verificar que la contraseña objetivo está en la wordlist:

```bash
grep -c "Guate2026!" guate_wordlist.txt
```

---

## Paso 2 — Ejecutar el ataque

Dar permisos de ejecución al script:

```bash
chmod +x ataque.sh
```

Correr el ataque:

```bash
./ataque.sh
```

stegseek probará cada contraseña de la wordlist a ~100,000 intentos por segundo. Al encontrar la correcta extrae automáticamente el archivo oculto como `salida.txt` y se detiene.

---

## Resultado esperado

```
[i] Found passphrase: "Guate2026!"
[i] Original filename: "secreto.txt"
[i] Extracting to "salida.txt"
```

Esto demuestra que una contraseña aparentemente compleja (`Guate2026!`) es vulnerable frente a una wordlist contextualizada construida con datos demográficos, culturales y geográficos del entorno del objetivo.

---
