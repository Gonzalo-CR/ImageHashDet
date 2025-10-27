#!/usr/bin/env python3
"""
ImageHashDetector - Sistema de Detección de Imágenes por Hash Perceptual
Para laboratorios de ciberinteligencia
"""

import hashlib
import imagehash
from PIL import Image
import requests
from io import BytesIO
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
from typing import List, Dict, Set
import argparse
import sys
import os # Importar para manejo de archivos

# ============================================================================
# COLORES ANSI PARA TERMINAL
# ============================================================================
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# ============================================================================
# ARTE ASCII
# ============================================================================
BANNER = f"""
{Colors.CYAN}{Colors.BOLD}
╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║   ██╗███╗   ███╗ █████╗  ██████╗ ███████╗                             ║
║   ██║████╗ ████║██╔══██╗██╔════╝ ██╔════╝                             ║
║   ██║██╔████╔██║███████║██║  ███╗█████╗                               ║
║   ██║██║╚██╔╝██║██╔══██║██║   ██║██╔══╝                               ║
║   ██║██║ ╚═╝ ██║██║  ██║╚██████╔╝███████╗                             ║
║   ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝                             ║
║                                                                       ║
║   ██╗  ██╗ █████╗ ███████╗██╗  ██╗    ██████╗ ███████╗████████╗       ║
║   ██║  ██║██╔══██╗██╔════╝██║  ██║    ██╔══██╗██╔════╝╚══██╔══╝       ║
║   ███████║███████║███████╗███████║    ██║  ██║█████╗     ██║          ║
║   ██╔══██║██╔══██║╚════██║██╔══██║    ██║  ██║██╔══╝     ██║          ║
║   ██║  ██║██║  ██║███████║██║  ██║    ██████╔╝███████╗   ██║          ║
║   ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝    ╚═════╝ ╚══════╝   ╚═╝          ║
║                                                                       ║
║                   DETECTOR DE IMÁGENES                                ║
║              Sistema de Hash Perceptual v2.0                          ║
║                                                                       ║
║         Laboratorio de Ciberinteligencia y Análisis OSINT             ║
║                                                           by GonzoCR  ║
╚═══════════════════════════════════════════════════════════════════════╝
{Colors.ENDC}"""

MENU_SEPARATOR = f"{Colors.CYAN}{'═' * 75}{Colors.ENDC}"
MENU_SEPARATOR_THIN = f"{Colors.CYAN}{'─' * 75}{Colors.ENDC}"

# ============================================================================
# FUNCIONES DE DISPLAY
# ============================================================================
def print_banner():
    """Imprime el banner ASCII"""
    print(BANNER)

def print_section_header(title: str):
    """Imprime un encabezado de sección"""
    print(f"\n{MENU_SEPARATOR}")
    print(f"{Colors.BOLD}{Colors.YELLOW}  📌 {title.upper()}{Colors.ENDC}")
    print(MENU_SEPARATOR)

def print_success(message: str):
    """Imprime mensaje de éxito"""
    print(f"{Colors.GREEN}✅ {message}{Colors.ENDC}")

def print_error(message: str):
    """Imprime mensaje de error"""
    print(f"{Colors.RED}❌ {message}{Colors.ENDC}")

def print_warning(message: str):
    """Imprime mensaje de advertencia"""
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.ENDC}")

def print_info(message: str):
    """Imprime mensaje informativo"""
    print(f"{Colors.CYAN}ℹ️  {message}{Colors.ENDC}")

def print_detection(message: str):
    """Imprime detección encontrada"""
    print(f"{Colors.RED}{Colors.BOLD}🎯 {message}{Colors.ENDC}")

def print_progress(message: str):
    """Imprime progreso"""
    print(f"{Colors.BLUE}🔍 {message}{Colors.ENDC}")

# ============================================================================
# CLASE PRINCIPAL
# ============================================================================
class ImageHashDetector:
    def __init__(self, hash_database_file: str = "target_hashes.json"):
        """
        Inicializa el detector de imágenes
        """
        self.hash_database_file = hash_database_file
        self.target_hashes = self.load_target_hashes()
        self.detected_matches = []
        
    def load_target_hashes(self) -> Dict[str, Dict]:
        """Carga los hashes objetivo desde el archivo JSON"""
        try:
            with open(self.hash_database_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print_warning(f"Archivo {self.hash_database_file} no encontrado. Creando nuevo...")
            return {}
    
    def save_target_hashes(self):
        """Guarda los hashes objetivo en el archivo JSON"""
        with open(self.hash_database_file, 'w') as f:
            json.dump(self.target_hashes, f, indent=2)
    
    def reset_database(self):
        """
        Borra completamente la base de datos de hashes.
        """
        print_section_header("BORRAR BASE DE DATOS")
        confirm = input(f"{Colors.RED}ADVERTENCIA:{Colors.ENDC} ¿Estás seguro de que quieres borrar TODOS los hashes ({len(self.target_hashes)})? (s/N): ").lower()
        if confirm == 's':
            self.target_hashes = {}
            self.save_target_hashes()
            print_success(f"💣 Base de datos {self.hash_database_file} reseteada y vaciada.")
        else:
            print_info("Operación cancelada.")

    def delete_target_hash(self, target_id: str):
        """
        Borra un hash objetivo por su ID.
        """
        print_section_header("BORRAR HASH POR ID")
        if target_id in self.target_hashes:
            target_data = self.target_hashes.pop(target_id)
            self.save_target_hashes()
            print_success(f"Hash {Colors.BOLD}{target_id}{Colors.ENDC} ({target_data['description']}) eliminado de la base de datos.")
        else:
            print_error(f"ID de hash no encontrado: {target_id}")

    def add_target_hash(self, image_path: str, description: str = "", tags: List[str] = None):
        """
        Añade una imagen objetivo calculando sus múltiples hashes
        """
        try:
            print_progress(f"Procesando imagen: {image_path}")
            
            # Cargar imagen
            if image_path.startswith('http'):
                response = requests.get(image_path, timeout=10)
                img = Image.open(BytesIO(response.content))
            else:
                img = Image.open(image_path)
            
            # Calcular múltiples tipos de hash perceptual
            print_info("Calculando hashes perceptuales...")
            ahash = str(imagehash.average_hash(img))
            phash = str(imagehash.phash(img))
            dhash = str(imagehash.dhash(img))
            whash = str(imagehash.whash(img))
            
            # Hash criptográfico MD5 del contenido original
            if not image_path.startswith('http'):
                with open(image_path, 'rb') as f:
                    file_content = f.read()
                md5_hash = hashlib.md5(file_content).hexdigest()
            else:
                img_bytes = BytesIO()
                img.save(img_bytes, format=img.format or 'PNG')
                md5_hash = hashlib.md5(img_bytes.getvalue()).hexdigest()
            
            # Almacenar en la base de datos
            hash_id = f"target_{len(self.target_hashes) + 1}"
            self.target_hashes[hash_id] = {
                "description": description,
                "tags": tags or [],
                "added_date": datetime.now().isoformat(),
                "source": image_path,
                "hashes": {
                    "md5": md5_hash,
                    "ahash": ahash,
                    "phash": phash,
                    "dhash": dhash,
                    "whash": whash
                }
            }
            
            self.save_target_hashes()
            print_success(f"Imagen agregada con ID: {Colors.BOLD}{hash_id}{Colors.ENDC}")
            print(f"   {Colors.CYAN}MD5:{Colors.ENDC}    {md5_hash}")
            print(f"   {Colors.CYAN}pHash:{Colors.ENDC}  {phash}")
            print(f"   {Colors.CYAN}aHash:{Colors.ENDC}  {ahash}")
            print(f"   {Colors.CYAN}dHash:{Colors.ENDC}  {dhash}")
            print(f"   {Colors.CYAN}wHash:{Colors.ENDC}  {whash}")
            return hash_id
            
        except Exception as e:
            print_error(f"Error al procesar imagen: {e}")
            return None
    
    def add_manual_hash(self, hash_value: str, hash_type: str = "phash", 
                       description: str = "", tags: List[str] = None):
        """
        Añade un hash manualmente sin procesar la imagen
        """
        hash_id = f"manual_{len(self.target_hashes) + 1}"
        self.target_hashes[hash_id] = {
            "description": description,
            "tags": tags or [],
            "added_date": datetime.now().isoformat(),
            "source": "manual",
            "hashes": {
                hash_type: hash_value
            }
        }
        self.save_target_hashes()
        print_success(f"Hash manual agregado con ID: {Colors.BOLD}{hash_id}{Colors.ENDC}")
        print(f"   {Colors.CYAN}Tipo:{Colors.ENDC}  {hash_type}")
        print(f"   {Colors.CYAN}Valor:{Colors.ENDC} {hash_value}")
        return hash_id
    
    def compute_image_hashes(self, image_url: str) -> Dict[str, str]:
        """Calcula todos los hashes de una imagen desde URL"""
        try:
            response = requests.get(image_url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status() # Asegurar que la petición fue exitosa
            img = Image.open(BytesIO(response.content))
            
            return {
                "ahash": str(imagehash.average_hash(img)),
                "phash": str(imagehash.phash(img)),
                "dhash": str(imagehash.dhash(img)),
                "whash": str(imagehash.whash(img)),
                "md5": hashlib.md5(response.content).hexdigest()
            }
        except requests.exceptions.RequestException as req_err:
            # print_warning(f"Error de solicitud al procesar {image_url}: {req_err}") 
            return {}
        except Exception:
            # print_warning(f"Error general al procesar {image_url}: {e}") 
            return {}
    
    def compare_hashes(self, hash1: str, hash2: str, threshold: int = 5) -> bool:
        """
        Compara dos hashes perceptuales (Hamming distance)
        """
        try:
            h1 = imagehash.hex_to_hash(hash1)
            h2 = imagehash.hex_to_hash(hash2)
            return (h1 - h2) <= threshold
        except:
            return hash1 == hash2 
    
    def check_image(self, image_url: str, source: str = "", threshold: int = 5) -> List[Dict]:
        """
        Verifica si una imagen coincide con alguna en la base de datos
        """
        matches = []
        image_hashes = self.compute_image_hashes(image_url)
        
        if not image_hashes:
            return matches
        
        # Comparar con cada hash objetivo
        for target_id, target_data in self.target_hashes.items():
            target_hashes = target_data.get("hashes")
            
            if not target_hashes:
                continue
                
            match_found = False
            match_type = []
            
            # Verificar cada tipo de hash
            for hash_type in ["md5", "phash", "ahash", "dhash", "whash"]:
                if hash_type in target_hashes and hash_type in image_hashes:
                    if hash_type == "md5":
                        if target_hashes[hash_type] == image_hashes[hash_type]:
                            match_found = True
                            match_type.append(f"{hash_type} (exacto)")
                    else:
                        if self.compare_hashes(target_hashes[hash_type], 
                                              image_hashes[hash_type], 
                                              threshold):
                            match_found = True
                            h1 = imagehash.hex_to_hash(target_hashes[hash_type])
                            h2 = imagehash.hex_to_hash(image_hashes[hash_type])
                            distance = h1 - h2
                            match_type.append(f"{hash_type} (distancia: {distance})")
            
            if match_found:
                match = {
                    "target_id": target_id,
                    "description": target_data["description"],
                    "tags": target_data["tags"],
                    "match_types": match_type,
                    "found_url": image_url,
                    "source": source,
                    "timestamp": datetime.now().isoformat()
                }
                matches.append(match)
                self.detected_matches.append(match)
                
                print(f"\n{MENU_SEPARATOR_THIN}")
                print_detection("COINCIDENCIA DETECTADA")
                print(f"   {Colors.BOLD}Target:{Colors.ENDC} {target_id} - {target_data['description']}")
                print(f"   {Colors.BOLD}Match:{Colors.ENDC}  {', '.join(match_type)}")
                print(f"   {Colors.BOLD}URL:{Colors.ENDC}    {image_url}")
                print(f"   {Colors.BOLD}Fuente:{Colors.ENDC} {source}")
                print(MENU_SEPARATOR_THIN)
        
        return matches
    
    def scan_webpage(self, url: str, threshold: int = 5) -> List[Dict]:
        """
        Escanea todas las imágenes de una página web
        """
        print_section_header(f"Escaneando: {url}")
        all_matches = []
        
        try:
            response = requests.get(url, timeout=15, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status() 
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Encontrar todas las imágenes
            images = soup.find_all('img')
            print_info(f"Encontradas {Colors.BOLD}{len(images)}{Colors.ENDC} imágenes")
            print()
            
            # Formatos a ignorar que saturan el output o son incompatibles
            IGNORED_EXTENSIONS = ('.svg', '.gif', '.ico', '.pdf', '.js', '.css') 

            for idx, img in enumerate(images, 1):
                img_url = img.get('src') or img.get('data-src')
                if not img_url:
                    continue
                
                # Convertir URL relativa a absoluta
                if img_url.startswith('//'):
                    img_url = 'https:' + img_url
                elif img_url.startswith('/'):
                    from urllib.parse import urljoin
                    img_url = urljoin(url, img_url)
                elif not img_url.startswith('http'):
                    continue
                
                # Saltar formatos no soportados/irrelevantes
                if img_url.lower().endswith(IGNORED_EXTENSIONS):
                     print(f"   [{idx}/{len(images)}] {Colors.YELLOW}⏭️  Saltando {img_url.split('/')[-1]} (Formato ignorado){Colors.ENDC}")
                     continue
                
                print(f"   [{idx}/{len(images)}] {Colors.BLUE}🔍 Verificando imagen...{Colors.ENDC}", end='\r')
                matches = self.check_image(img_url, source=url, threshold=threshold)
                all_matches.extend(matches)
                
                if not matches:
                    # Limpiar la línea de "Verificando" si no hubo coincidencia
                    sys.stdout.write(f"   [{idx}/{len(images)}] {Colors.GREEN}✓{Colors.ENDC} Verificada{' ' * 50}\r")
                    sys.stdout.flush()
                
                time.sleep(0.1) # Pausa mínima
            
            print()
            print_success(f"Escaneo de {url} completado.")
            
        except requests.exceptions.RequestException as e:
            print_error(f"Error de red/HTTP al escanear {url}: {e}")
        except Exception as e:
            print_error(f"Error general al escanear {url}: {e}")
        
        return all_matches
    
    def export_matches(self, filename: str = "matches_report.json"):
        """Exporta las coincidencias detectadas a un archivo JSON"""
        if not self.detected_matches:
             print_warning("No hay coincidencias detectadas para exportar.")
             return
             
        try:
            with open(filename, 'w') as f:
                json.dump(self.detected_matches, f, indent=2)
            print_success(f"Reporte exportado: {Colors.BOLD}{filename}{Colors.ENDC}")
        except Exception as e:
            print_error(f"Error al exportar el reporte a {filename}: {e}")

    
    def list_targets(self):
        """Muestra todos los hashes objetivo cargados"""
        print_section_header("HASHES OBJETIVO REGISTRADOS")
        
        if not self.target_hashes:
            print_warning("No hay hashes objetivo registrados")
            print_info("Usa la opción 1 o 2 para agregar hashes")
            return
        
        for target_id, data in self.target_hashes.items():
            print(f"\n{Colors.BOLD}{Colors.CYAN}╔═══ {target_id} ═══╗{Colors.ENDC}")
            print(f"{Colors.BOLD}Descripción:{Colors.ENDC} {data['description']}")
            print(f"{Colors.BOLD}Tags:{Colors.ENDC}        {', '.join(data['tags']) if data['tags'] else 'Sin tags'}")
            print(f"{Colors.BOLD}Fecha:{Colors.ENDC}       {data['added_date']}")
            print(f"{Colors.BOLD}Origen:{Colors.ENDC}      {data['source']}")
            print(f"\n{Colors.YELLOW}Hashes:{Colors.ENDC}")
            for hash_type, hash_value in data['hashes'].items():
                print(f"  • {hash_type.upper():6} → {hash_value}")
        
        print(f"\n{MENU_SEPARATOR}")
        print_info(f"Total de hashes objetivo: {Colors.BOLD}{len(self.target_hashes)}{Colors.ENDC}")

    def show_stats(self):
        """Muestra estadísticas del sistema"""
        print_section_header("ESTADÍSTICAS DEL SISTEMA")
        
        print(f"{Colors.BOLD}📊 Base de Datos:{Colors.ENDC}")
        print(f"   • Imágenes objetivo: {Colors.GREEN}{len(self.target_hashes)}{Colors.ENDC}")
        print(f"   • Detecciones totales: {Colors.GREEN}{len(self.detected_matches)}{Colors.ENDC}")
        
        if self.detected_matches:
            print(f"\n{Colors.BOLD}🎯 Última Detección:{Colors.ENDC}")
            last = self.detected_matches[-1]
            print(f"   • Target: {last['target_id']}")
            print(f"   • Descripción: {last['description']}")
            print(f"   • Timestamp: {last['timestamp']}")
        
        print(f"\n{Colors.BOLD}📁 Archivos:{Colors.ENDC}")
        print(f"   • Base de datos: {self.hash_database_file}")
        print(f"   • Estado: {Colors.GREEN}✓ Activa{Colors.ENDC}" if self.target_hashes else f"{Colors.YELLOW}⚠ Vacía{Colors.ENDC}")


# ============================================================================
# MENÚ INTERACTIVO
# ============================================================================
def interactive_menu():
    """Menú interactivo principal"""
    detector = ImageHashDetector()
    
    while True:
        os.system('clear') # Limpiar la terminal para un menú más limpio
        print_banner()
        print(f"\n{Colors.BOLD}{Colors.CYAN}MENÚ PRINCIPAL{Colors.ENDC}")
        print(MENU_SEPARATOR_THIN)
        print(f"{Colors.GREEN}[1]{Colors.ENDC} 📷 Agregar imagen objetivo")
        print(f"{Colors.GREEN}[2]{Colors.ENDC} #️⃣  Agregar hash manual")
        print(f"{Colors.GREEN}[3]{Colors.ENDC} 🔍 Escanear sitio web (y Exportar)")
        print(f"{Colors.GREEN}[4]{Colors.ENDC} 📋 Escanear múltiples sitios (y Exportar)")
        print(f"{Colors.GREEN}[5]{Colors.ENDC} 🖼️  Verificar imagen específica")
        print(f"{Colors.GREEN}[6]{Colors.ENDC} 📊 Ver estadísticas")
        print(f"{Colors.GREEN}[7]{Colors.ENDC} 📜 Listar hashes objetivo")
        print(f"{Colors.YELLOW}[8]{Colors.ENDC} 🗑️  Borrar hash por ID")
        print(f"{Colors.YELLOW}[9]{Colors.ENDC} 💣 Limpiar/Resetear Base de Datos")
        print(f"{Colors.RED}[0]{Colors.ENDC} 🚪 Salir")
        print(MENU_SEPARATOR_THIN)
        
        try:
            choice = input(f"{Colors.BOLD}Seleccione una opción: {Colors.ENDC}").strip()
            
            if choice == '1':
                print_section_header("AGREGAR IMAGEN OBJETIVO")
                path = input("Ruta o URL de la imagen: ").strip()
                desc = input("Descripción: ").strip()
                tags_input = input("Tags (separados por comas): ").strip()
                tags = [t.strip() for t in tags_input.split(',')] if tags_input else []
                detector.add_target_hash(path, desc, tags)
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")
            
            elif choice == '2':
                print_section_header("AGREGAR HASH MANUAL")
                hash_val = input("Valor del hash: ").strip()
                hash_type = input("Tipo (md5/phash/ahash/dhash/whash) [phash]: ").strip() or "phash"
                desc = input("Descripción: ").strip()
                tags_input = input("Tags (separados por comas): ").strip()
                tags = [t.strip() for t in tags_input.split(',')] if tags_input else []
                detector.add_manual_hash(hash_val, hash_type, desc, tags)
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")
            
            elif choice == '3':
                print_section_header("ESCANEAR SITIO WEB")
                url = input("URL del sitio: ").strip()
                threshold = input("Umbral de similitud (0-64) [5]: ").strip()
                threshold = int(threshold) if threshold else 5
                detector.scan_webpage(url, threshold)
                
                # --- EXPORTACIÓN AUTOMÁTICA ---
                if detector.detected_matches:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"reporte_scan_{timestamp}.json"
                    print_section_header("EXPORTANDO RESULTADOS AUTOMÁTICAMENTE")
                    detector.export_matches(filename)
                else:
                    print_warning("Escaneo completado. No se encontraron coincidencias para exportar.")
                # ------------------------------
                
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")
            
            elif choice == '4':
                print_section_header("ESCANEAR MÚLTIPLES SITIOS")
                file_path = input("Ruta del archivo con URLs: ").strip()
                threshold = input("Umbral de similitud (0-64) [5]: ").strip()
                threshold = int(threshold) if threshold else 5
                
                try:
                    with open(file_path, 'r') as f:
                        urls = [line.strip() for line in f if line.strip().startswith(('http://', 'https://'))]
                    print_info(f"Leyendo {len(urls)} URLs desde el archivo")
                    
                    for url in urls:
                        detector.scan_webpage(url, threshold)
                        print()
                        
                    # --- EXPORTACIÓN AUTOMÁTICA DESPUÉS DE TODO EL LOTE ---
                    if detector.detected_matches:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"reporte_scan_lote_{timestamp}.json"
                        print_section_header("EXPORTANDO RESULTADOS AUTOMÁTICAMENTE")
                        detector.export_matches(filename)
                    else:
                        print_warning("Escaneo de lote completado. No se encontraron coincidencias para exportar.")
                    # ----------------------------------------------------
                        
                except FileNotFoundError:
                    print_error(f"Archivo no encontrado: {file_path}")
                
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")
            
            elif choice == '5':
                print_section_header("VERIFICAR IMAGEN ESPECÍFICA")
                url = input("URL de la imagen: ").strip()
                threshold = input("Umbral de similitud (0-64) [5]: ").strip()
                threshold = int(threshold) if threshold else 5
                detector.check_image(url, threshold=threshold)
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")
            
            elif choice == '6':
                detector.show_stats()
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")
            
            elif choice == '7':
                detector.list_targets()
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")

            elif choice == '8': # BORRAR HASH POR ID
                detector.list_targets()
                target_id = input(f"\n{Colors.BOLD}Ingrese el ID del hash a borrar (ej. target_1):{Colors.ENDC} ").strip()
                if target_id:
                    detector.delete_target_hash(target_id)
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")

            elif choice == '9': # RESETEAR BASE DE DATOS
                detector.reset_database()
                input(f"\n{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")
            
            elif choice == '0': # SALIR
                print_section_header("SALIENDO DEL SISTEMA")
                print_info("¡Hasta pronto!")
                sys.exit(0)
            
            else:
                print_error("Opción no válida")
                time.sleep(1)
        
        except KeyboardInterrupt:
            print(f"\n\n{Colors.YELLOW}Operación cancelada{Colors.ENDC}")
            input(f"{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")
        except Exception as e:
            print_error(f"Error: {e}")
            input(f"{Colors.CYAN}Presiona ENTER para continuar...{Colors.ENDC}")


# ============================================================================
# FUNCIÓN PRINCIPAL (CLI)
# ============================================================================
def main():
    parser = argparse.ArgumentParser(
        description="Sistema de Detección de Imágenes por Hash Perceptual",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
{Colors.CYAN}Ejemplos de uso:{Colors.ENDC}
  {Colors.GREEN}Modo interactivo:{Colors.ENDC}
    python {sys.argv[0]} --interactive
  
  {Colors.GREEN}Agregar imagen objetivo:{Colors.ENDC}
    python {sys.argv[0]} --add-image logo.jpg --description "Logo corporativo"
  
  {Colors.GREEN}Limpiar la base de datos completa:{Colors.ENDC}
    python {sys.argv[0]} --reset-db 
  
  {Colors.GREEN}Escanear sitio web (Exporta automáticamente):{Colors.ENDC}
    python {sys.argv[0]} --scan https://ejemplo.com --threshold 5
        """
    )
    
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='Iniciar en modo interactivo (menú visual)')
    parser.add_argument('--add-image', help='Agregar imagen objetivo (ruta o URL)')
    parser.add_argument('--add-hash', help='Agregar hash manualmente')
    parser.add_argument('--hash-type', default='phash', 
                       choices=['md5', 'phash', 'ahash', 'dhash', 'whash'],
                       help='Tipo de hash (para --add-hash)')
    parser.add_argument('--description', default='', help='Descripción de la imagen')
    parser.add_argument('--tags', help='Tags separados por comas')
    parser.add_argument('--scan', help='URL de página web a escanear (o archivo con URLs)')
    parser.add_argument('--check-image', help='Verificar una imagen específica (URL)')
    parser.add_argument('--threshold', type=int, default=5, 
                       help='Umbral de similitud (0-64, menor = más estricto)')
    parser.add_argument('--list', action='store_true', help='Listar hashes objetivo')
    parser.add_argument('--stats', action='store_true', help='Mostrar estadísticas')
    parser.add_argument('--reset-db', action='store_true', help='💣 Borrar TODA la base de datos de hashes (requiere confirmación)') # NUEVA OPCIÓN CLI
    parser.add_argument('--no-banner', action='store_true', help='No mostrar banner ASCII')
    
    args = parser.parse_args()
    
    # Si no hay argumentos, mostrar banner y ayuda
    if len(sys.argv) == 1:
        print_banner()
        parser.print_help()
        print(f"\n{Colors.YELLOW}💡 Tip:{Colors.ENDC} Usa {Colors.GREEN}--interactive{Colors.ENDC} para el menú visual")
        sys.exit(0)
    
    # Modo interactivo
    if args.interactive:
        interactive_menu()
        return
    
    # Mostrar banner (si no está deshabilitado)
    if not args.no_banner:
        print_banner()
    
    detector = ImageHashDetector()

    if args.reset_db:
        detector.reset_database()
        return # Terminar después de resetear la DB
    
    if args.list:
        detector.list_targets()
    
    if args.stats:
        detector.show_stats()
    
    if args.add_image:
        print_section_header("AGREGANDO IMAGEN OBJETIVO")
        tags = args.tags.split(',') if args.tags else []
        detector.add_target_hash(args.add_image, args.description, tags)
    
    if args.add_hash:
        print_section_header("AGREGANDO HASH MANUAL")
        tags = args.tags.split(',') if args.tags else []
        detector.add_manual_hash(args.add_hash, args.hash_type, args.description, tags)
    
    if args.check_image:
        print_section_header("VERIFICANDO IMAGEN")
        detector.check_image(args.check_image, threshold=args.threshold)
    
    if args.scan:
        scan_target = args.scan
        urls_to_scan = []
        is_batch = False

        try:
            # Intentar leer como archivo (una URL por línea)
            with open(scan_target, 'r') as f:
                urls_to_scan = [line.strip() for line in f if line.strip().startswith(('http://', 'https://'))]
            print_info(f"Leyendo {Colors.BOLD}{len(urls_to_scan)}{Colors.ENDC} URLs desde el archivo: {scan_target}")
            is_batch = True
        
        except FileNotFoundError:
            # Si no es un archivo, asume que es una URL simple
            urls_to_scan.append(scan_target)

        # Procesar todas las URLs encontradas
        for url in urls_to_scan:
            detector.scan_webpage(url, threshold=args.threshold)
            print()
            
        # --- LÓGICA DE EXPORTACIÓN AUTOMÁTICA ---
        if detector.detected_matches:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename_prefix = "reporte_scan_lote_" if is_batch else "reporte_scan_"
            filename = f"{filename_prefix}{timestamp}.json"
            print_section_header("EXPORTANDO RESULTADOS AUTOMÁTICAMENTE")
            detector.export_matches(filename)
        else:
            print_warning("Escaneo completado. No se encontraron coincidencias para exportar.")
        # -----------------------------------------------

    
    # Si se ejecutaron comandos, mostrar resumen final
    if any([args.add_image, args.add_hash, args.scan, args.check_image]):
        print(f"\n{MENU_SEPARATOR}")
        print(f"{Colors.BOLD}{Colors.GREEN}✓ Operación completada{Colors.ENDC}")
        if detector.detected_matches:
            print_detection(f"Se encontraron {len(detector.detected_matches)} coincidencias")
        print(MENU_SEPARATOR)


if __name__ == "__main__":
    main()