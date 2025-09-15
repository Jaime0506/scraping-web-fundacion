# Script de Web Scraping para Fundación Amigos Como Arroz
# BeautifulSoup + openpyxl + requests
# Extrae información de productos, programas y datos generales

import requests
from bs4 import BeautifulSoup
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import time
import random
import logging
from urllib.parse import urljoin, urlparse
import re

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FundacionScraper:
    """Clase para hacer scraping de la Fundación Amigos Como Arroz."""
    
    def __init__(self):
        self.base_url = "https://fundacionamigoscomoarroz.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        self.products_data = []
        self.programs_data = []
        self.general_data = []
    
    def get_html(self, url, max_retries=3):
        """
        Descarga el HTML de una URL con manejo de errores.
        
        Args:
            url (str): URL a descargar
            max_retries (int): Número máximo de reintentos
            
        Returns:
            str: HTML de la página o None si hay error
        """
        for attempt in range(max_retries):
            try:
                logger.info(f"Descargando: {url} (intento {attempt + 1})")
                time.sleep(random.uniform(1, 3))  # Delay aleatorio
                
                response = self.session.get(url, timeout=15)
                response.raise_for_status()
                response.encoding = 'utf-8'
                
                logger.info(f"Página descargada exitosamente: {url}")
                return response.text
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Error en intento {attempt + 1}: {e}")
                if attempt == max_retries - 1:
                    logger.error(f"Error final al descargar {url}: {e}")
                    return None
                time.sleep(2 ** attempt)  # Backoff exponencial
        
        return None
    
    def extract_products(self, html):
        """
        Extrae información de productos del HTML.
        
        Args:
            html (str): HTML de la página
            
        Returns:
            list: Lista de diccionarios con datos de productos
        """
        soup = BeautifulSoup(html, 'html.parser')
        products = []
        
        try:
            # Buscar sección de productos
            product_section = soup.find('section', {'id': 'products'}) or soup.find('div', class_='products')
            
            if not product_section:
                # Buscar productos por clases comunes
                product_elements = soup.find_all(['div', 'article'], class_=re.compile(r'product|item'))
            else:
                product_elements = product_section.find_all(['div', 'article'], class_=re.compile(r'product|item'))
            
            # Si no encuentra productos por clase, buscar por estructura
            if not product_elements:
                # Buscar elementos que contengan precios
                price_elements = soup.find_all(text=re.compile(r'\$\s*\d+'))
                for price_elem in price_elements:
                    parent = price_elem.parent
                    while parent and parent.name != 'body':
                        if parent.find(text=re.compile(r'\$\s*\d+')):
                            product_elements.append(parent)
                            break
                        parent = parent.parent
            
            for element in product_elements:
                try:
                    product = self._parse_product_element(element)
                    if product and product.get('nombre'):
                        products.append(product)
                except Exception as e:
                    logger.warning(f"Error al parsear producto: {e}")
                    continue
            
            logger.info(f"Extraídos {len(products)} productos")
            return products
            
        except Exception as e:
            logger.error(f"Error al extraer productos: {e}")
            return []
    
    def _parse_product_element(self, element):
        """
        Parsea un elemento individual de producto.
        
        Args:
            element: Elemento BeautifulSoup del producto
            
        Returns:
            dict: Datos del producto
        """
        product = {
            'nombre': '',
            'precio': '',
            'categoria': '',
            'descripcion': '',
            'enlace': '',
            'imagen': ''
        }
        
        # Extraer nombre
        name_selectors = ['h3', 'h4', '.product-title', '.product-name', 'a']
        for selector in name_selectors:
            name_elem = element.find(selector)
            if name_elem:
                product['nombre'] = name_elem.get_text(strip=True)
                break
        
        # Extraer precio
        price_text = element.get_text()
        price_match = re.search(r'\$\s*([\d.,]+)', price_text)
        if price_match:
            product['precio'] = f"${price_match.group(1)}"
        
        # Extraer categoría
        category_selectors = ['.category', '.product-category', 'span']
        for selector in category_selectors:
            cat_elem = element.find(selector)
            if cat_elem and cat_elem.get_text(strip=True):
                product['categoria'] = cat_elem.get_text(strip=True)
                break
        
        # Extraer descripción
        desc_selectors = ['.description', '.product-description', 'p']
        for selector in desc_selectors:
            desc_elem = element.find(selector)
            if desc_elem and desc_elem.get_text(strip=True):
                product['descripcion'] = desc_elem.get_text(strip=True)
                break
        
        # Extraer enlace
        link_elem = element.find('a')
        if link_elem and link_elem.get('href'):
            product['enlace'] = urljoin(self.base_url, link_elem.get('href'))
        
        # Extraer imagen
        img_elem = element.find('img')
        if img_elem and img_elem.get('src'):
            product['imagen'] = urljoin(self.base_url, img_elem.get('src'))
        
        return product
    
    def extract_programs(self, html):
        """
        Extrae información de programas del HTML.
        
        Args:
            html (str): HTML de la página
            
        Returns:
            list: Lista de diccionarios con datos de programas
        """
        soup = BeautifulSoup(html, 'html.parser')
        programs = []
        
        try:
            # Buscar elementos con clase elementor-row que contengan programas
            program_rows = soup.find_all('div', class_='elementor-row')
            
            # Si no encuentra elementor-row, buscar por texto que contenga "programa"
            if not program_rows:
                program_elements = soup.find_all(string=re.compile(r'programa', re.IGNORECASE))
                program_containers = []
                for elem in program_elements:
                    parent = elem.parent
                    while parent and parent.name != 'body':
                        if parent.find(string=re.compile(r'programa', re.IGNORECASE)):
                            program_containers.append(parent)
                            break
                        parent = parent.parent
                program_elements = program_containers
            else:
                program_elements = program_rows
            
            for element in program_elements:
                try:
                    program = self._parse_program_element(element)
                    if program and program.get('nombre'):
                        programs.append(program)
                except Exception as e:
                    logger.warning(f"Error al parsear programa: {e}")
                    continue
            
            logger.info(f"Extraídos {len(programs)} programas")
            return programs
            
        except Exception as e:
            logger.error(f"Error al extraer programas: {e}")
            return []
    
    def _parse_program_element(self, element):
        """
        Parsea un elemento individual de programa.
        
        Args:
            element: Elemento BeautifulSoup del programa
            
        Returns:
            dict: Datos del programa
        """
        program = {
            'nombre': '',
            'descripcion': '',
            'tipo': '',
            'beneficiarios': '',
            'actividades': '',
            'enlace': ''
        }
        
        # Obtener todo el texto del elemento
        text_content = element.get_text().lower()
        
        # Extraer nombre del programa
        name_selectors = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']
        for selector in name_selectors:
            name_elem = element.find(selector)
            if name_elem:
                name_text = name_elem.get_text(strip=True)
                if 'programa' in name_text.lower():
                    program['nombre'] = name_text
                    break
        
        # Si no encuentra nombre en headers, buscar en texto
        if not program['nombre']:
            if 'programa semilla' in text_content:
                program['nombre'] = 'Programa Semilla'
            elif 'programa siembra' in text_content:
                program['nombre'] = 'Programa Siembra'
            elif 'programa cosecha' in text_content:
                program['nombre'] = 'Programa Cosecha'
            elif 'acompañamiento psicosocial' in text_content:
                program['nombre'] = 'Acompañamiento Psicosocial'
        
        # Extraer descripción - buscar párrafos con contenido sustancial
        paragraphs = element.find_all('p')
        descriptions = []
        for p in paragraphs:
            p_text = p.get_text(strip=True)
            if len(p_text) > 50 and 'programa' in p_text.lower():
                descriptions.append(p_text)
        
        if descriptions:
            program['descripcion'] = ' '.join(descriptions[:2])  # Tomar los primeros 2 párrafos
        
        # Extraer tipo de programa
        if 'semilla' in text_content:
            program['tipo'] = 'Semilla'
        elif 'siembra' in text_content:
            program['tipo'] = 'Siembra'
        elif 'cosecha' in text_content:
            program['tipo'] = 'Cosecha'
        elif 'psicosocial' in text_content:
            program['tipo'] = 'Acompañamiento Psicosocial'
        
        # Extraer beneficiarios
        if 'niños' in text_content or 'niñas' in text_content:
            program['beneficiarios'] = 'Niños y jóvenes'
        elif 'madres' in text_content:
            program['beneficiarios'] = 'Madres cabeza de hogar'
        elif 'jóvenes' in text_content or 'jovenes' in text_content:
            program['beneficiarios'] = 'Jóvenes'
        
        # Extraer actividades específicas
        activities = []
        if 'deportivos' in text_content:
            activities.append('Deportivos')
        if 'culturales' in text_content:
            activities.append('Culturales')
        if 'productivos' in text_content:
            activities.append('Productivos')
        if 'futbol' in text_content:
            activities.append('Fútbol')
        if 'taekwondo' in text_content:
            activities.append('Taekwondo')
        if 'danzas' in text_content:
            activities.append('Danzas')
        if 'música' in text_content:
            activities.append('Música')
        if 'inglés' in text_content:
            activities.append('Inglés')
        if 'bisutería' in text_content:
            activities.append('Bisutería')
        if 'manualidades' in text_content:
            activities.append('Manualidades')
        if 'macramé' in text_content:
            activities.append('Macramé')
        
        if activities:
            program['actividades'] = ', '.join(activities)
        
        # Extraer enlace
        link_elem = element.find('a')
        if link_elem and link_elem.get('href'):
            program['enlace'] = urljoin(self.base_url, link_elem.get('href'))
        
        return program
    
    def extract_general_info(self, html):
        """
        Extrae información general de la fundación.
        
        Args:
            html (str): HTML de la página
            
        Returns:
            dict: Información general
        """
        soup = BeautifulSoup(html, 'html.parser')
        general_info = {
            'nombre_fundacion': 'Fundación Amigos Como Arroz',
            'telefono': '',
            'email': '',
            'direccion': '',
            'mision': '',
            'redes_sociales': {},
            'estadisticas': {}
        }
        
        try:
            # Extraer información de contacto del footer
            footer_section = soup.find('div', class_=re.compile(r'elementor.*footer'))
            if not footer_section:
                # Buscar por clase específica del footer
                footer_section = soup.find('div', class_=re.compile(r'elementor-283'))
            
            if not footer_section:
                # Buscar sección de contacto alternativa
                footer_section = soup.find('section', {'id': 'contact'}) or soup.find('div', class_='contact')
            
            if footer_section:
                footer_text = footer_section.get_text()
                
                # Extraer teléfonos
                phone_patterns = [
                    r'(\d{3,4}\s?\d{3,4}\s?\d{3,4})',
                    r'(\d{10})',
                    r'(\d{3}\s?\d{3}\s?\d{4})'
                ]
                phones = []
                for pattern in phone_patterns:
                    matches = re.findall(pattern, footer_text)
                    phones.extend(matches)
                
                if phones:
                    # Filtrar números únicos y válidos
                    unique_phones = list(set(phones))
                    general_info['telefono'] = ', '.join(unique_phones[:2])  # Máximo 2 teléfonos
                
                # Extraer email
                email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', footer_text)
                if email_match:
                    general_info['email'] = email_match.group(1)
                
                # Extraer dirección
                address_patterns = [
                    r'(Carrera\s+\d+[A-Z]?\s+\d+-\d+)',
                    r'(Calle\s+\d+[A-Z]?\s+\d+-\d+)',
                    r'(Neiva\s*-\s*Huila\s*-\s*Colombia)'
                ]
                address_parts = []
                for pattern in address_patterns:
                    match = re.search(pattern, footer_text, re.IGNORECASE)
                    if match:
                        address_parts.append(match.group(1))
                
                if address_parts:
                    general_info['direccion'] = ', '.join(address_parts)
                
                # Extraer redes sociales
                social_links = footer_section.find_all('a', href=True)
                for link in social_links:
                    href = link.get('href', '').lower()
                    if 'facebook' in href:
                        general_info['redes_sociales']['facebook'] = link.get('href')
                    elif 'instagram' in href:
                        general_info['redes_sociales']['instagram'] = link.get('href')
                    elif 'youtube' in href:
                        general_info['redes_sociales']['youtube'] = link.get('href')
                    elif 'whatsapp' in href:
                        general_info['redes_sociales']['whatsapp'] = link.get('href')
            
            # Extraer información "Quiénes somos" y texto sobre la fundación
            # Buscar el widget de texto específico
            text_widget = soup.find('div', class_=re.compile(r'elementor-element-77dcb2e5'))
            if not text_widget:
                # Buscar por widget de texto editor
                text_widget = soup.find('div', class_=re.compile(r'elementor-widget-text-editor'))
            
            if text_widget:
                # Extraer todo el texto del widget
                text_content = text_widget.get_text(strip=True)
                
                # Buscar sección "Quiénes somos"
                if 'quiénes somos' in text_content.lower() or 'quienes somos' in text_content.lower():
                    # Extraer el párrafo que contiene la descripción
                    paragraphs = text_widget.find_all('p')
                    for p in paragraphs:
                        p_text = p.get_text(strip=True)
                        if len(p_text) > 100:  # Párrafo sustancial
                            general_info['mision'] = p_text
                            break
                
                # Si no se encontró en párrafos, usar todo el texto
                if not general_info['mision'] and len(text_content) > 50:
                    general_info['mision'] = text_content
            
            # Fallback: buscar misión por texto
            if not general_info['mision']:
                mission_section = soup.find(text=re.compile(r'misión|mision', re.IGNORECASE))
                if mission_section:
                    parent = mission_section.parent
                    while parent and parent.name != 'body':
                        if parent.find('p'):
                            general_info['mision'] = parent.find('p').get_text(strip=True)
                            break
                        parent = parent.parent
            
            # Extraer estadísticas del div específico
            stats_section = soup.find('div', class_=re.compile(r'elementor-element-5590026'))
            if not stats_section:
                # Buscar por clase más general
                stats_section = soup.find('div', class_=re.compile(r'elementor-col-100.*elementor-top-column'))
            
            if stats_section:
                # Buscar elementos counter de Elementor
                counter_elements = stats_section.find_all('span', class_='elementor-counter-number')
                
                for counter in counter_elements:
                    # Extraer el valor del atributo data-to-value
                    data_to_value = counter.get('data-to-value')
                    if data_to_value:
                        # Buscar el título del counter (NIÑOS Y JOVENES, BECAS, MADRES)
                        counter_title = counter.find_parent('div', class_='elementor-counter')
                        if counter_title:
                            title_element = counter_title.find('div', class_='elementor-counter-title')
                            if title_element:
                                title_text = title_element.get_text(strip=True).upper()
                                
                                # Mapear títulos a claves
                                if 'NIÑOS Y JOVENES' in title_text or 'NIÑOS' in title_text:
                                    general_info['estadisticas']['niños_y_jóvenes'] = data_to_value
                                elif 'BECAS' in title_text:
                                    general_info['estadisticas']['becas_otorgadas'] = data_to_value
                                elif 'MADRES' in title_text:
                                    general_info['estadisticas']['madres_beneficiadas'] = data_to_value
                
                # Si no se encontraron contadores, intentar extraer del texto
                if not general_info['estadisticas']:
                    stats_text = stats_section.get_text()
                    stats_patterns = [
                        (r'(\d+)\s*\+\s*NIÑOS\s*Y\s*JOVENES', 'niños_y_jóvenes'),
                        (r'(\d+)\s*\+\s*NIÑOS', 'niños_atendidos'),
                        (r'(\d+)\s*\+\s*BECAS', 'becas_otorgadas'),
                        (r'(\d+)\s*\+\s*MADRES', 'madres_beneficiadas')
                    ]
                    
                    for pattern, key in stats_patterns:
                        match = re.search(pattern, stats_text, re.IGNORECASE)
                        if match:
                            general_info['estadisticas'][key] = match.group(1)
            else:
                # Fallback: buscar en todo el texto si no encuentra el div específico
                stats_text = soup.get_text()
                stats_patterns = [
                    (r'(\d+)\s*\+\s*NIÑOS', 'niños_atendidos'),
                    (r'(\d+)\s*\+\s*BECAS', 'becas_otorgadas'),
                    (r'(\d+)\s*\+\s*MADRES', 'madres_beneficiadas')
                ]
                
                for pattern, key in stats_patterns:
                    match = re.search(pattern, stats_text, re.IGNORECASE)
                    if match:
                        general_info['estadisticas'][key] = match.group(1)
            
            logger.info("Información general extraída exitosamente")
            return general_info
            
        except Exception as e:
            logger.error(f"Error al extraer información general: {e}")
            return general_info
    
    def save_to_excel(self, filename='fundacion_amigos_como_arroz_final.xlsx'):
        """
        Guarda todos los datos extraídos en un archivo Excel.
        
        Args:
            filename (str): Nombre del archivo Excel
        """
        try:
            wb = openpyxl.Workbook()
            
            # Eliminar hoja por defecto
            wb.remove(wb.active)
            
            # Crear hojas
            self._create_products_sheet(wb)
            self._create_programs_sheet(wb)
            self._create_general_sheet(wb)
            
            # Guardar archivo
            wb.save(filename)
            logger.info(f"Datos guardados exitosamente en {filename}")
            print(f"✅ Archivo Excel creado: {filename}")
            print(f"📊 Productos extraídos: {len(self.products_data)}")
            print(f"📋 Programas extraídos: {len(self.programs_data)}")
            print(f"ℹ️  Información general: {'Sí' if self.general_data else 'No'}")
            
        except Exception as e:
            logger.error(f"Error al guardar Excel: {e}")
            print(f"❌ Error al guardar archivo: {e}")
    
    def _create_products_sheet(self, wb):
        """Crea la hoja de productos."""
        ws = wb.create_sheet("Productos")
        
        # Encabezados
        headers = ['Nombre', 'Precio', 'Categoría', 'Descripción', 'Enlace', 'Imagen']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Datos
        for row, product in enumerate(self.products_data, 2):
            ws.cell(row=row, column=1, value=product.get('nombre', ''))
            ws.cell(row=row, column=2, value=product.get('precio', ''))
            ws.cell(row=row, column=3, value=product.get('categoria', ''))
            ws.cell(row=row, column=4, value=product.get('descripcion', ''))
            ws.cell(row=row, column=5, value=product.get('enlace', ''))
            ws.cell(row=row, column=6, value=product.get('imagen', ''))
        
        # Ajustar ancho de columnas
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _create_programs_sheet(self, wb):
        """Crea la hoja de programas."""
        ws = wb.create_sheet("Programas")
        
        # Encabezados
        headers = ['Nombre', 'Descripción', 'Tipo', 'Beneficiarios', 'Actividades', 'Enlace']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Datos
        for row, program in enumerate(self.programs_data, 2):
            ws.cell(row=row, column=1, value=program.get('nombre', ''))
            ws.cell(row=row, column=2, value=program.get('descripcion', ''))
            ws.cell(row=row, column=3, value=program.get('tipo', ''))
            ws.cell(row=row, column=4, value=program.get('beneficiarios', ''))
            ws.cell(row=row, column=5, value=program.get('actividades', ''))
            ws.cell(row=row, column=6, value=program.get('enlace', ''))
        
        # Ajustar ancho de columnas
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _create_general_sheet(self, wb):
        """Crea la hoja de información general."""
        ws = wb.create_sheet("Información General")
        
        # Encabezados
        headers = ['Campo', 'Valor']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Datos
        row = 2
        if self.general_data:
            for key, value in self.general_data.items():
                if key == 'estadisticas' and isinstance(value, dict):
                    for stat_key, stat_value in value.items():
                        ws.cell(row=row, column=1, value=stat_key.replace('_', ' ').title())
                        ws.cell(row=row, column=2, value=stat_value)
                        row += 1
                elif key == 'redes_sociales' and isinstance(value, dict):
                    for social_key, social_value in value.items():
                        ws.cell(row=row, column=1, value=f"Red Social - {social_key.title()}")
                        ws.cell(row=row, column=2, value=social_value)
                        row += 1
                else:
                    ws.cell(row=row, column=1, value=key.replace('_', ' ').title())
                    ws.cell(row=row, column=2, value=str(value))
                    row += 1
        
        # Ajustar ancho de columnas
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def scrape_website(self):
        """
        Función principal que ejecuta todo el proceso de scraping.
        """
        logger.info("Iniciando scraping de Fundación Amigos Como Arroz")
        print("🚀 Iniciando scraping de Fundación Amigos Como Arroz...")
        
        # Descargar página principal
        html = self.get_html(self.base_url)
        if not html:
            print("❌ Error: No se pudo descargar la página principal")
            return False
        
        print("📄 Página principal descargada exitosamente")
        
        # Extraer datos de la página principal
        print("🔍 Extrayendo productos...")
        self.products_data = self.extract_products(html)
        
        print("🔍 Extrayendo información general...")
        self.general_data = self.extract_general_info(html)
        
        # Descargar página de programas
        programs_url = urljoin(self.base_url, "/nosotros/")
        print(f"📄 Descargando página de programas: {programs_url}")
        programs_html = self.get_html(programs_url)
        
        if programs_html:
            print("🔍 Extrayendo programas...")
            self.programs_data = self.extract_programs(programs_html)
        else:
            print("⚠️ No se pudo descargar la página de programas")
            self.programs_data = []
        
        # Guardar en Excel
        print("💾 Guardando datos en Excel...")
        self.save_to_excel()
        
        print("✅ Scraping completado exitosamente!")
        return True

def main():
    """Función principal del script."""
    print("=" * 60)
    print("🌾 SCRAPER FUNDACIÓN AMIGOS COMO ARROZ 🌾")
    print("=" * 60)
    
    scraper = FundacionScraper()
    success = scraper.scrape_website()
    
    if success:
        print("\n🎉 Proceso completado exitosamente!")
        print("📁 Revisa el archivo 'fundacion_amigos_como_arroz.xlsx' para ver los resultados")
    else:
        print("\n❌ El proceso no se completó correctamente")
        print("🔍 Revisa los logs para más información")

if __name__ == "__main__":
    main()
