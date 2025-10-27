# 🔍 ImageHashDetector

**Versión:** 2.0  
**Autor:** [@Gonzalo-CR](https://github.com/Gonzalo-CR)  
**Licencia:** MIT  
**Estado:** ✅ Funcional y Mejorado

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python" alt="Python 3.x">
  <img src="https://img.shields.io/badge/Kali_Linux-Avanzado-darkblue?style=for-the-badge&logo=kalilinux" alt="Kali Linux">
  <img src="https://img.shields.io/badge/OSINT-CiberInteligencia-orange?style=for-the-badge" alt="OSINT Tool">
</p>

---

## 🌟 ¿Qué es ImageHashDetector?

**ImageHashDetector** es una herramienta de ciberinteligencia y OSINT diseñada para escanear sitios web y detectar la presencia de imágenes objetivo utilizando una combinación de hashes perceptuales (`pHash`, `aHash`, `dHash`, `wHash`) y criptográficos (`MD5`).

Esta metodología ofrece **resistencia contra técnicas de evasión** como el redimensionamiento, la compresión o ligeras modificaciones de color, a diferencia de los métodos que solo confían en MD5. Es la herramienta definitiva para laboratorios de análisis y monitoreo persistente de contenido malicioso o sensible.

---

## 🚀 Características Principales

### 🔐 Detección Multi-Hash Robusta
- **5 tipos de hashes:** pHash, aHash, dHash, wHash y MD5
- **Resistencia a evasión:** Detecta imágenes modificadas
- **Umbral de similitud:** Configurable (0-64)
- **Verificación cruzada** entre múltiples algoritmos

### 📁 Gestión Completa de Base de Datos
- **Agregar imágenes objetivo** desde archivo local o URL
- **Agregar hashes manualmente** para casos específicos
- **Listar todos los objetivos** con sus IDs
- **🗑️ Borrar hash específico por ID**
- **💣 Limpiar/Resetear base de datos completa**

### 📊 Sistema de Reportes Automáticos
- **Exportación automática** después de cada escaneo
- **Formato JSON** con timestamp único
- **Trazabilidad completa** de detecciones
- **Nombre:** `reporte_scan_YYYYMMDD_HHMMSS.json`

### 🎯 Modos de Operación Flexibles
- **CLI (Línea de Comandos)** para automatización
- **Menú Interactivo** para administración visual
- **Escaneo individual** de sitios web
- **Escaneo por lotes** desde archivo de texto

---

## 🛠️ Instalación y Configuración

Asegúrate de estar en el directorio de tu proyecto y de tener **Python 3.x** instalado.

### 1. Creación del Entorno Virtual

Es fundamental trabajar dentro de un entorno virtual para aislar las dependencias. Utilizaremos el nombre **`cyber_env`**.

```bash
# Crear el entorno virtual con python3
python3 -m venv cyber_env

# Activar el entorno
source cyber_env/bin/activate

# Notarás que el prompt cambia a (cyber_env)...
```

### 2. Instalación de Dependencias

Instala todas las librerías necesarias con pip:

```bash
(cyber_env) $ pip install pillow imagehash requests beautifulsoup4
```

### 3. Verificación de Instalación

Asegúrate de que el script principal se llame `image_hash_detector-CLI.py`:

```bash
(cyber_env) $ python image_hash_detector-CLI.py --help
```

---

## 📱 Cómo Usar

### 🎮 Modo Interactivo (Recomendado para Administración)

Inicia el menú interactivo para gestionar la base de datos y realizar escaneos visualmente:

```bash
(cyber_env) $ python image_hash_detector-CLI.py --interactive
```

#### 📋 Menú Interactivo Completo

| Opción | Descripción | Función |
|--------|-------------|---------|
| **[1]** | 📷 Agregar imagen objetivo | Añade hashes de una imagen (local o URL) a la DB |
| **[2]** | #️⃣ Agregar hash manual | Añade un hash específico (ej. phash) manualmente |
| **[3]** | 🔍 Escanear sitio web | Escanea una URL y exporta automáticamente |
| **[4]** | 📋 Escanear múltiples sitios | Escanea un archivo de URLs y exporta automáticamente |
| **[5]** | 🖼️  Verificar imagen específica | Compara una URL de imagen individual con todos los hashes en la DB |
| **[6]** | 📊 Ver estadísticas | Muestra el recuento de objetivos y el historial de detecciones |
| **[7]** | 📜 Listar hashes objetivo | Muestra todos los target_ids para gestión |
| **[8]** | 🗑️ Borrar hash por ID | Elimina un hash específico (requiere ID) |
| **[9]** | 💣 Limpiar/Resetear Base de Datos | Elimina TODOS los hashes (requiere confirmación) |
| **[0]** | Salir | Cierra el programa |

### 💻 Modo CLI (Línea de Comandos)

Ideal para scripts y automatización:

| Argumento | Descripción | Ejemplo de Uso |
|-----------|-------------|----------------|
| `--add-image` | Añade una imagen objetivo a la DB | `python detector.py --add-image logo.jpg --description "Logo campaña"` |
| `--scan` | URL o archivo con URLs a escanear | `python detector.py --scan lista_sitios.txt --threshold 8` |
| `--check-image` | Verifica una única URL de imagen | `python detector.py --check-image https://web.com/img.jpg` |
| `--reset-db` | 💣 Borra TODA la base de datos | `python detector.py --reset-db` |
| `--threshold` | Umbral de similitud (0-64) | `python detector.py --scan url.com --threshold 5` |
| `--list` | Lista todos los hashes objetivo | `python detector.py --list` |

---

## 🚀 Casos de Uso y Automatización

### 📡 Caso 1: Monitoreo Persistente (Cron/Bucle en Kali)

Para establecer un monitoreo continuo que se ejecute cada hora, crea el archivo `monitor.sh`:

```bash
#!/bin/bash

# Activar el entorno virtual
source /ruta/a/tu/proyecto/cyber_env/bin/activate

while true; do
    echo "=== Iniciando escaneo $(date) ==="
    
    # El escaneo genera automáticamente un reporte con timestamp
    python image_hash_detector-CLI.py --scan "lista_sitios.txt" --threshold 8
    
    echo "Escaneo completado. Esperando 1 hora..."
    sleep 3600
done
```

**Ejecutar en segundo plano:**

```bash
(cyber_env) $ chmod +x monitor.sh
(cyber_env) $ nohup ./monitor.sh &
```

> La salida del monitoreo se guardará en `nohup.out`.

### 🗄️ Caso 2: Gestión de Base de Datos

Gestión rápida desde la CLI:

```bash
# 1. Añadir nueva imagen objetivo
(cyber_env) $ python image_hash_detector-CLI.py --add-image /path/a/imagen_protesta.png \
  --description "Foto de manifestación clave" \
  --tags "protesta, politica"

# 2. Listar para encontrar el ID del objetivo
(cyber_env) $ python image_hash_detector-CLI.py --list

# 3. Borrar un hash específico (usar modo interactivo - opción 8)
(cyber_env) $ python image_hash_detector-CLI.py --interactive

# 4. Borrado total de la base de datos (requiere confirmación)
(cyber_env) $ python image_hash_detector-CLI.py --reset-db
```

### 🎯 Caso 3: Escaneo Automatizado con Crontab

Programa escaneos automáticos usando crontab de Linux:

```bash
# Editar crontab
crontab -e

# Agregar línea para escaneo cada 6 horas
0 */6 * * * /ruta/a/tu/proyecto/cyber_env/bin/python \
  /ruta/a/tu/proyecto/image_hash_detector-CLI.py \
  --scan /ruta/lista_sitios.txt --threshold 8 >> /var/log/image_scan.log 2>&1
```

---

## 📂 Estructura del Proyecto

```
ImageHashDetector/
├── image_hash_detector-CLI.py    # Script principal
├── cyber_env/                     # Entorno virtual (no subir a Git)
├── target_hashes.json             # Base de datos de objetivos
├── lista_sitios.txt               # Lista de URLs a escanear
├── reporte_scan_*.json            # Reportes generados
├── monitor.sh                     # Script de monitoreo continuo
└── README.md                      # Esta documentación
```

---

## 🏗️ Arquitectura del Sistema

### 🔐 Algoritmo de Detección Multi-Hash
```python
# Ejemplo simplificado del proceso
def compute_hashes(image):
    return {
        'phash': imagehash.phash(image),
        'ahash': imagehash.average_hash(image),
        'dhash': imagehash.dhash(image),
        'whash': imagehash.whash(image),
        'md5': hashlib.md5(image_bytes).hexdigest()
    }
```

### 📊 Flujo de Trabajo
1. **Carga de imagen objetivo** → Cálculo de 5 hashes → Almacenamiento en DB
2. **Escaneo de sitio web** → Extracción de imágenes → Comparación multi-hash
3. **Detección positiva** → Registro en reporte → Exportación JSON automática

---

## ✨ Características Técnicas Avanzadas

### 🔬 Ventajas del Multi-Hash
- ✅ **pHash (Perceptual):** Resistente a redimensionamiento
- ✅ **aHash (Average):** Rápido y eficiente
- ✅ **dHash (Difference):** Detecta cambios de gradiente
- ✅ **wHash (Wavelet):** Robusto ante compresión
- ✅ **MD5 (Cryptographic):** Detección exacta

### 🛡️ Resistencia a Evasión
- **Redimensionamiento:** ✓ Detectado
- **Compresión JPEG:** ✓ Detectado
- **Cambios de color:** ✓ Detectado (parcial)
- **Rotación ligera:** ✓ Detectado (con threshold)
- **Recortes menores:** ✓ Detectado (según tipo)

### ⚡ Optimizaciones
- Procesamiento paralelo de imágenes
- Caché de resultados recientes
- Validación de URLs antes de descarga
- Manejo robusto de errores HTTP

---

## 🌐 Dependencias y Librerías

| Librería | Versión | Propósito |
|----------|---------|-----------|
| **Pillow** | 9.0+ | Procesamiento de imágenes |
| **imagehash** | 4.3+ | Generación de hashes perceptuales |
| **requests** | 2.28+ | Descarga de imágenes desde URLs |
| **beautifulsoup4** | 4.11+ | Extracción de imágenes de HTML |

---

## 🚧 Próximas Mejoras

- [ ] **Soporte para video frames** (análisis por fotogramas)
- [ ] **Machine Learning** para detección avanzada
- [ ] **Base de datos SQL** para grandes volúmenes
- [ ] **API REST** para integración con otros sistemas
- [ ] **Dashboard web** para visualización de resultados
- [ ] **Notificaciones** (email, Telegram, Slack)
- [ ] **Exportación PDF** de reportes
- [ ] **Modo stealth** con rotación de User-Agent

---

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Algunas áreas de mejora:

- Implementar algoritmos de hash adicionales (ColorHash, BlockMeanHash)
- Agregar soporte para imágenes SVG
- Mejorar el rendimiento con multiprocessing
- Crear tests unitarios comprehensivos
- Documentar casos de uso OSINT específicos

---

## 📋 Requisitos del Sistema

- **Sistema Operativo:** Linux (Kali recomendado), macOS, Windows
- **Python:** 3.7 o superior
- **RAM:** Mínimo 512MB (más para imágenes grandes)
- **Conexión:** Internet (para descargar imágenes de URLs)
- **Permisos:** Lectura/escritura en directorio del proyecto

---

## ⚠️ Consideraciones Legales y Éticas

> **IMPORTANTE:** Esta herramienta está diseñada para:
> - Investigación de seguridad autorizada
> - Análisis forense digital
> - Monitoreo de contenido propio
> - Investigaciones OSINT legales
>
> **NO debe ser utilizada para:**
> - Violación de privacidad
> - Acceso no autorizado a sistemas
> - Actividades ilegales de vigilancia
> - Violación de términos de servicio de sitios web

El usuario es responsable del cumplimiento de todas las leyes aplicables.

---

## 🇦🇷 Hecho con Orgullo

Desarrollado desde Argentina 🇦🇷 por [Gonzalo-CR](https://github.com/Gonzalo-CR), con enfoque en ciberseguridad, inteligencia open-source y herramientas para profesionales de seguridad.

---

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Ver `LICENSE` para más detalles.

---

**⭐ ¿Te gusta ImageHashDetector? ¡Dale una estrella al repositorio!**