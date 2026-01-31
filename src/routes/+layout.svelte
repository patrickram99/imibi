<!--
  Root Layout - Minimal black & white design
-->
<script>
    import '../app.css';
    import { Sidebar, ToastContainer } from '$lib/components/ui';
    import { uiStore } from '$lib/stores/ui.js';
</script>

<div class="flex h-screen bg-white">
    <!-- Sidebar -->
    <Sidebar />

    <!-- Main content -->
    <main class="flex-1 overflow-hidden">
        <slot />
    </main>
</div>

<!-- Toast notifications -->
<ToastContainer />
