# Imibi

Sistema de Generación de Cursos Educativos con Grounding de Investigación.

## Stack

- **Frontend**: Svelte 5 + Vite
- **Styling**: TailwindCSS
- **AI**: Gemini API con Google Search Grounding
- **Export**: SheetJS (xlsx)

## Setup

1. Instalar dependencias:

```bash
npm install
```

2. Configurar variables de entorno:

```bash
cp .env.example .env
```

Editar `.env` con tu API key de Gemini:

```
VITE_GEMINI_API_KEY=tu_api_key_aqui
```

3. Iniciar desarrollo:

```bash
npm run dev
```

## Estructura

```
src/
├── lib/
│   ├── components/     # Componentes Svelte
│   │   ├── chat/       # Interfaz de chat
│   │   ├── course/     # Componentes de curso
│   │   ├── research/   # Panel de investigación
│   │   └── ui/         # Componentes UI base
│   ├── services/       # Servicios de API
│   ├── stores/         # Estado global (Svelte stores)
│   ├── utils/          # Utilidades
│   └── constants/      # Constantes
├── routes/
│   ├── +layout.svelte  # Layout principal
│   ├── +page.svelte    # Página de inicio
│   └── crear/
│       └── +page.svelte # Creación de curso
└── app.css             # Estilos globales
```

## Flujo de Uso

1. **Definir curso**: Usa el chat para indicar nombre, código, temas y cantidad de talleres
2. **Investigación**: El sistema investiga competidores y tendencias del mercado
3. **Generación**: Se crea la malla curricular siguiendo estándares de calidad
4. **Revisión**: Revisa y edita los talleres si es necesario
5. **Exportación**: Descarga el Excel de Control para Académico

## Diseño

El diseño sigue un enfoque minimalista editorial:

- Tipografía: Instrument Serif (display) + DM Sans (body)
- Colores: Escala de grises (ink-50 a ink-950)
- Sin emojis, enfoque profesional
- Animaciones sutiles

## API de Gemini

El sistema usa Gemini API con Google Search Grounding para:

- Investigar competidores en LATAM
- Identificar temas del mercado
- Detectar tendencias educativas
- Citar fuentes verificables

## Licencia

Uso interno - Desarrollo de Productos
