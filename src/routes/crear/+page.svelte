<!--
  Create Course Page - Main course creation interface
-->
<script>
    import { ChatContainer } from '$lib/components/chat';
    import { ResearchPanel } from '$lib/components/research';
    import { CurriculumPreview, CourseSummary } from '$lib/components/course';
    import { courseStore, formProgress } from '$lib/stores/course.js';
    import { researchStore, isResearching } from '$lib/stores/research.js';
    import { uiStore } from '$lib/stores/ui.js';

    // Panel state
    let rightPanelTab = 'summary'; // 'summary' | 'research' | 'curriculum'

    // Auto-switch tabs based on status
    $: if ($isResearching) {
        rightPanelTab = 'research';
    } else if ($courseStore.curriculum) {
        rightPanelTab = 'curriculum';
    }

</script>

<svelte:head>
    <title>Crear Curso — Imibi</title>
</svelte:head>

<div class="h-full flex">
    <!-- Left panel: Chat -->
    <div class="w-1/2 border-r border-ink-100">
        <ChatContainer />
    </div>

    <!-- Right panel: Research/Preview -->
    <div class="w-1/2 flex flex-col bg-ink-50">
        <!-- Tab navigation -->
        <div class="flex items-center border-b border-ink-100 bg-white">
            <button
                on:click={() => rightPanelTab = 'summary'}
                class="flex-1 px-4 py-3 text-sm font-medium transition-colors border-b-2
                       {rightPanelTab === 'summary'
                           ? 'text-ink-900 border-ink-900'
                           : 'text-ink-500 border-transparent hover:text-ink-700'}"
            >
                Resumen
            </button>
            <button
                on:click={() => rightPanelTab = 'research'}
                class="flex-1 px-4 py-3 text-sm font-medium transition-colors border-b-2 relative
                       {rightPanelTab === 'research'
                           ? 'text-ink-900 border-ink-900'
                           : 'text-ink-500 border-transparent hover:text-ink-700'}"
            >
                Investigación
                {#if $isResearching}
                    <span class="absolute top-2 right-4 w-2 h-2 bg-ink-900 rounded-full animate-pulse" />
                {/if}
            </button>
            <button
                on:click={() => rightPanelTab = 'curriculum'}
                class="flex-1 px-4 py-3 text-sm font-medium transition-colors border-b-2
                       {rightPanelTab === 'curriculum'
                           ? 'text-ink-900 border-ink-900'
                           : 'text-ink-500 border-transparent hover:text-ink-700'}"
                disabled={!$courseStore.curriculum}
            >
                Malla
                {#if $courseStore.curriculum}
                    <span class="ml-1 text-xs text-ink-500">
                        ({$courseStore.curriculum.talleres?.length || 0})
                    </span>
                {/if}
            </button>
        </div>

        <!-- Tab content -->
        <div class="flex-1 overflow-hidden p-4">
            {#if rightPanelTab === 'summary'}
                <div class="h-full overflow-y-auto">
                    <CourseSummary />
                </div>

            {:else if rightPanelTab === 'research'}
                <div class="h-full overflow-y-auto">
                    <ResearchPanel />
                </div>

            {:else if rightPanelTab === 'curriculum'}
                <CurriculumPreview />
            {/if}
        </div>
    </div>
</div>
