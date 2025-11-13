document.addEventListener('DOMContentLoaded', function() {
    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('mainContent');
    const sidebarToggle = document.getElementById('sidebarToggle');
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    const submenuItems = document.querySelectorAll('.sidebar-menu-item.has-submenu');

    if (sidebarToggle) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('collapsed');
            mainContent.classList.toggle('expanded');
            
            const isCollapsed = sidebar.classList.contains('collapsed');
            localStorage.setItem('sidebarCollapsed', isCollapsed);
        });
    }

    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', function() {
            sidebar.classList.toggle('mobile-open');
        });
    }

    const savedState = localStorage.getItem('sidebarCollapsed');
    if (savedState === 'true') {
        sidebar.classList.add('collapsed');
        mainContent.classList.add('expanded');
    }

    submenuItems.forEach(item => {
        item.addEventListener('click', function(e) {
            if (sidebar.classList.contains('collapsed')) {
                e.preventDefault();
                sidebar.classList.remove('collapsed');
                mainContent.classList.remove('expanded');
                
                setTimeout(() => {
                    const target = this.getAttribute('data-bs-target');
                    const submenu = document.querySelector(target);
                    const bsCollapse = new bootstrap.Collapse(submenu, {
                        toggle: true
                    });
                }, 300);
            }
        });
    });

    document.addEventListener('click', function(event) {
        if (window.innerWidth < 768) {
            const isClickInsideSidebar = sidebar.contains(event.target);
            const isClickOnMobileBtn = mobileMenuBtn.contains(event.target);
            
            if (!isClickInsideSidebar && !isClickOnMobileBtn && sidebar.classList.contains('mobile-open')) {
                sidebar.classList.remove('mobile-open');
            }
        }
    });

    sidebar.addEventListener('transitionend', function() {
        if (sidebar.classList.contains('collapsed')) {
            const openSubmenus = document.querySelectorAll('.sidebar-submenu.show');
            openSubmenus.forEach(submenu => {
                const bsCollapse = bootstrap.Collapse.getInstance(submenu);
                if (bsCollapse) {
                    bsCollapse.hide();
                }
            });
        }
    });
});