// Chart initialization and functions
document.addEventListener('DOMContentLoaded', function() {
    // Initialize mermaid with better styling
    if (typeof mermaid !== 'undefined') {
        mermaid.initialize({
            startOnLoad: true,
            theme: 'forest',
            flowchart: {
                useMaxWidth: false,
                htmlLabels: true,
                curve: 'basis'
            },
            securityLevel: 'loose'
        });
    }

    // Initialize chart with a slight delay to ensure proper rendering
    setTimeout(() => {
        refreshChart();
    }, 100);
});

// Show loading state
function showLoading() {
    const loadingElement = document.getElementById('loading');
    if (loadingElement) {
        loadingElement.classList.remove('hidden');
    }
}

// Hide loading state
function hideLoading() {
    const loadingElement = document.getElementById('loading');
    if (loadingElement) {
        loadingElement.classList.add('hidden');
    }
}

// Fullscreen function
function toggleFullscreen() {
    const container = document.getElementById('chart-container');
    if (!container) return;

    if (!document.fullscreenElement) {
        container.requestFullscreen().catch(err => {
            console.error('Error attempting to enable fullscreen:', err);
        });
    } else {
        document.exitFullscreen();
    }
}

// Download function
function downloadChart() {
    showLoading();
    setTimeout(() => {
        const svg = document.querySelector('#chart-container svg');
        if (!svg) {
            hideLoading();
            return;
        }

        const svgData = new XMLSerializer().serializeToString(svg);
        const blob = new Blob([svgData], {type: 'image/svg+xml'});
        const url = URL.createObjectURL(blob);

        const link = document.createElement('a');
        link.href = url;
        link.download = 'vision-chart-' + (document.querySelector('[data-vision-id]')?.dataset.visionId || '') + '.svg';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        hideLoading();
    }, 500);
}

// Refresh chart
function refreshChart() {
    showLoading();
    setTimeout(() => {
        if (typeof mermaid !== 'undefined') {
            mermaid.init(undefined, '.mermaid');
        }
        hideLoading();
    }, 300);
}

// Zoom functions
function updateZoom(value) {
    const chart = document.querySelector('#chart-container');
    if (chart) {
        chart.style.transform = `scale(${value/100})`;
    }
}

function zoomIn() {
    const chart = document.querySelector('#chart-container');
    if (!chart) return;

    const currentScale = parseFloat(chart.style.transform?.replace('scale(', '') || '1');
    const newScale = Math.min(currentScale + 0.1, 2);
    chart.style.transform = `scale(${newScale})`;

    // Update slider value if exists
    const slider = document.querySelector('input[type="range"]');
    if (slider) {
        slider.value = newScale * 100;
    }
}

function zoomOut() {
    const chart = document.querySelector('#chart-container');
    if (!chart) return;

    const currentScale = parseFloat(chart.style.transform?.replace('scale(', '') || '1');
    const newScale = Math.max(currentScale - 0.1, 0.5);
    chart.style.transform = `scale(${newScale})`;

    // Update slider value if exists
    const slider = document.querySelector('input[type="range"]');
    if (slider) {
        slider.value = newScale * 100;
    }
}

// Reset zoom
function resetZoom() {
    const chart = document.querySelector('#chart-container');
    if (chart) {
        chart.style.transform = 'scale(1)';
    }

    // Update slider value if exists
    const slider = document.querySelector('input[type="range"]');
    if (slider) {
        slider.value = 100;
    }
}

// Auto-refresh chart on window resize
window.addEventListener('resize', function() {
    refreshChart();
});

// Add keyboard shortcuts
document.addEventListener('keydown', function(e) {
    if (e.ctrlKey || e.metaKey) {
        switch(e.key) {
            case '+':
                e.preventDefault();
                zoomIn();
                break;
            case '-':
                e.preventDefault();
                zoomOut();
                break;
            case '0':
                e.preventDefault();
                resetZoom();
                break;
            case 'r':
                e.preventDefault();
                refreshChart();
                break;
        }
    }
});

// Export functions for global access
window.chartFunctions = {
    showLoading,
    hideLoading,
    toggleFullscreen,
    downloadChart,
    refreshChart,
    updateZoom,
    zoomIn,
    zoomOut,
    resetZoom
};
