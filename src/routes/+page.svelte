<!--
  Home Page - Landing/Dashboard
-->
<script>
    import { Button, Card } from '$lib/components/ui';
    import { courseStore } from '$lib/stores/course.js';
    import { chatStore } from '$lib/stores/chat.js';
</script>

<svelte:head>
    <title>Imibi — Generador de Cursos</title>
</svelte:head>

<div class="h-full overflow-y-auto">
    <!-- Hero section -->
    <div class="px-8 py-16 lg:px-16 lg:py-24 border-b border-ink-100 bg-grid">
        <div class="max-w-3xl">
            <h1 class="font-display text-5xl lg:text-6xl text-ink-900 tracking-tight mb-6">
                <span class="italic">Imibi</span>
            </h1>
            <p class="text-xl text-ink-600 leading-relaxed mb-8 max-w-2xl">
                Sistema de generación de cursos educativos con investigación de mercado automatizada.
                Utiliza IA con grounding para crear mallas curriculares competitivas.
            </p>
            <div class="flex items-center gap-4">
                <Button variant="primary" size="lg">
                    <a href="/crear" class="flex items-center gap-2">
                        Crear curso
                        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                            <path stroke-linecap="round" stroke-linejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                        </svg>
                    </a>
                </Button>
            </div>
        </div>
    </div>

    <!-- Features -->
    <div class="px-8 py-16 lg:px-16">
        <div class="max-w-5xl">
            <h2 class="font-display text-2xl text-ink-900 mb-8">Funcionalidades</h2>

            <div class="grid md:grid-cols-3 gap-6">
                <!-- Feature 1 -->
                <Card variant="bordered" padding="md">
                    <div class="flex items-center gap-3 mb-3">
                        <div class="w-8 h-8 bg-ink-900 text-white flex items-center justify-center">
                            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                            </svg>
                        </div>
                        <h3 class="font-medium text-ink-900">Interfaz Conversacional</h3>
                    </div>
                    <p class="text-sm text-ink-600 leading-relaxed">
                        Define tu curso mediante chat. El asistente te guía para recopilar todos los datos necesarios.
                    </p>
                </Card>

                <!-- Feature 2 -->
                <Card variant="bordered" padding="md">
                    <div class="flex items-center gap-3 mb-3">
                        <div class="w-8 h-8 bg-ink-900 text-white flex items-center justify-center">
                            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                            </svg>
                        </div>
                        <h3 class="font-medium text-ink-900">Investigación Grounded</h3>
                    </div>
                    <p class="text-sm text-ink-600 leading-relaxed">
                        Búsqueda en tiempo real de competidores, temas y tendencias en el mercado educativo LATAM.
                    </p>
                </Card>

                <!-- Feature 3 -->
                <Card variant="bordered" padding="md">
                    <div class="flex items-center gap-3 mb-3">
                        <div class="w-8 h-8 bg-ink-900 text-white flex items-center justify-center">
                            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                            </svg>
                        </div>
                        <h3 class="font-medium text-ink-900">Export a Excel</h3>
                    </div>
                    <p class="text-sm text-ink-600 leading-relaxed">
                        Genera el Excel de Control listo para enviar a Coordinación Académica.
                    </p>
                </Card>
            </div>
        </div>
    </div>

    <!-- How it works -->
    <div class="px-8 py-16 lg:px-16 border-t border-ink-100">
        <div class="max-w-5xl">
            <h2 class="font-display text-2xl text-ink-900 mb-8">Cómo funciona</h2>

            <div class="space-y-6">
                <div class="flex items-start gap-4">
                    <div class="w-8 h-8 border-2 border-ink-900 flex items-center justify-center flex-shrink-0">
                        <span class="font-mono text-sm">1</span>
                    </div>
                    <div>
                        <h4 class="font-medium text-ink-900 mb-1">Define el curso</h4>
                        <p class="text-sm text-ink-600">
                            Indica nombre, código, temas tentativos y cantidad de talleres mediante el chat.
                        </p>
                    </div>
                </div>

                <div class="flex items-start gap-4">
                    <div class="w-8 h-8 border-2 border-ink-900 flex items-center justify-center flex-shrink-0">
                        <span class="font-mono text-sm">2</span>
                    </div>
                    <div>
                        <h4 class="font-medium text-ink-900 mb-1">Investigación automática</h4>
                        <p class="text-sm text-ink-600">
                            El sistema busca competidores, temas populares y tendencias del mercado educativo.
                        </p>
                    </div>
                </div>

                <div class="flex items-start gap-4">
                    <div class="w-8 h-8 border-2 border-ink-900 flex items-center justify-center flex-shrink-0">
                        <span class="font-mono text-sm">3</span>
                    </div>
                    <div>
                        <h4 class="font-medium text-ink-900 mb-1">Generación de malla</h4>
                        <p class="text-sm text-ink-600">
                            Se crea la malla curricular siguiendo estándares de calidad y reglas de naming.
                        </p>
                    </div>
                </div>

                <div class="flex items-start gap-4">
                    <div class="w-8 h-8 border-2 border-ink-900 flex items-center justify-center flex-shrink-0">
                        <span class="font-mono text-sm">4</span>
                    </div>
                    <div>
                        <h4 class="font-medium text-ink-900 mb-1">Revisión y exportación</h4>
                        <p class="text-sm text-ink-600">
                            Revisa, edita si es necesario, y exporta el Excel de Control.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Footer -->
    <footer class="px-8 py-8 lg:px-16 border-t border-ink-100">
        <div class="flex items-center justify-between text-xs font-mono text-ink-500">
            <span>Imibi v1.0.0</span>
            <span>Desarrollo de Productos</span>
        </div>
    </footer>
</div>
