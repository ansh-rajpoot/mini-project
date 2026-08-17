// CampusTrack Core JavaScript
document.addEventListener('DOMContentLoaded', () => {
    // Initialize Lucide icons if available
    if (window.lucide) {
        window.lucide.createIcons();
    }

    // Auto-dismiss toast alerts after 5 seconds
    const toastAlerts = document.querySelectorAll('.toast-alert');
    toastAlerts.forEach(toast => {
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-10px)';
            setTimeout(() => toast.remove(), 300);
        }, 5000);
    });

    // Mobile navigation drawer toggle
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    const sidebarDrawer = document.getElementById('sidebarDrawer');
    const drawerBackdrop = document.getElementById('drawerBackdrop');

    if (mobileMenuBtn && sidebarDrawer) {
        mobileMenuBtn.addEventListener('click', () => {
            sidebarDrawer.classList.toggle('-translate-x-full');
            if (drawerBackdrop) drawerBackdrop.classList.toggle('hidden');
        });
    }

    if (drawerBackdrop) {
        drawerBackdrop.addEventListener('click', () => {
            if (sidebarDrawer) sidebarDrawer.classList.add('-translate-x-full');
            drawerBackdrop.classList.add('hidden');
        });
    }
});

// Helper for opening generic modal by ID
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('hidden');
        modal.classList.add('flex');
    }
}

// Helper for closing modal
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('hidden');
        modal.classList.remove('flex');
    }
}
