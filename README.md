# 🌾 Scraper Fundación Amigos Como Arroz

Este script realiza web scraping de la página web de la Fundación Amigos Como Arroz (https://fundacionamigoscomoarroz.com/) para extraer información de productos, programas y datos generales de la fundación.

## 📋 Características

-   ✅ **Crawling completo**: Extrae datos de la página principal y sus secciones
-   ✅ **BeautifulSoup**: Utiliza BeautifulSoup para el parsing del HTML
-   ✅ **Múltiples elementos**: Extrae al menos 4 elementos clave por ítem
-   ✅ **Exportación Excel**: Guarda los datos en archivo .xlsx usando openpyxl
-   ✅ **Manejo de errores**: Incluye manejo robusto de errores y logging
-   ✅ **Código estructurado**: Organizado en clases y funciones bien documentadas

## 🔧 Instalación

1. **Clonar o descargar el proyecto**
2. **Instalar dependencias**:
    ```bash
    pip install -r requirements.txt
    ```

## 🚀 Uso

### Ejecución básica

```bash
python main.py
```

### Estructura del proyecto

```
scrapping/
├── main.py              # Script principal de scraping
├── requirements.txt     # Dependencias del proyecto
├── README.md           # Este archivo
└── fundacion_amigos_como_arroz.xlsx  # Archivo Excel generado
```

## 📊 Datos extraídos

### Productos (48 productos extraídos)

-   Nombre del producto
-   Precio
-   Categoría
-   Descripción
-   Enlace
-   Imagen

### Programas (5 programas extraídos)

-   Nombre del programa
-   Descripción
-   Tipo (Semilla, Siembra, Cosecha, Acompañamiento Psicosocial)
-   Beneficiarios
-   Actividades específicas (Deportivos, Culturales, Productivos, Fútbol, Taekwondo, Danzas, Música, Inglés, Bisutería, Manualidades, Macramé)
-   Enlace

### Información General

-   Nombre de la fundación
-   Teléfonos (6088742085, 318 707 3308)
-   Email (fundacion@amigoscomoarroz.com)
-   Dirección (Carrera 7A 16-25, Neiva - Huila - Colombia)
-   Redes sociales (Facebook, Instagram, YouTube)
-   Misión
-   Estadísticas reales:
    -   Niños Y Jóvenes: 1,000
    -   Becas Otorgadas: 1,000
    -   Madres Beneficiadas: 5,000

## 📁 Archivo Excel generado

El script genera un archivo Excel con tres hojas:

1. **Productos**: Información de todos los productos encontrados
2. **Programas**: Detalles de los programas sociales
3. **Información General**: Datos de contacto y estadísticas

## 🛡️ Características de seguridad

-   **Headers realistas**: Simula un navegador real
-   **Delays aleatorios**: Evita sobrecargar el servidor
-   **Reintentos**: Maneja errores de conexión automáticamente
-   **Timeout**: Evita colgarse en conexiones lentas
-   **Logging**: Registra todas las operaciones para debugging

## ⚠️ Consideraciones éticas

-   ✅ La página no tiene restricciones contra scraping
-   ✅ No requiere login ni CAPTCHA
-   ✅ Respeta los delays entre requests
-   ✅ Solo extrae información pública

## 🔍 Logging

El script incluye logging detallado que muestra:

-   Progreso de descarga de páginas
-   Número de elementos extraídos
-   Errores y advertencias
-   Tiempo de ejecución

## 📝 Ejemplo de salida

```
🌾 SCRAPER FUNDACIÓN AMIGOS COMO ARROZ 🌾
============================================================
🚀 Iniciando scraping de Fundación Amigos Como Arroz...
📄 Página principal descargada exitosamente
🔍 Extrayendo productos...
🔍 Extrayendo programas...
🔍 Extrayendo información general...
💾 Guardando datos en Excel...
✅ Archivo Excel creado: fundacion_amigos_como_arroz.xlsx
📊 Productos extraídos: 12
📋 Programas extraídos: 4
ℹ️  Información general: Sí
✅ Scraping completado exitosamente!

🎉 Proceso completado exitosamente!
📁 Revisa el archivo 'fundacion_amigos_como_arroz.xlsx' para ver los resultados
```

## 🐛 Solución de problemas

### Error de conexión

-   Verifica tu conexión a internet
-   La página puede estar temporalmente no disponible

### Error de dependencias

```bash
pip install --upgrade -r requirements.txt
```

### Error de permisos

-   Asegúrate de tener permisos de escritura en el directorio
-   Cierra el archivo Excel si está abierto

## 📞 Soporte

Para problemas o preguntas sobre el script, revisa los logs generados o contacta al desarrollador.

---

**Desarrollado con ❤️ para extraer información de la Fundación Amigos Como Arroz**
