document.addEventListener('DOMContentLoaded', () => {
    const authToken = new URLSearchParams(window.location.search).get('_auth');
    if (authToken) {
        document.querySelectorAll('a[href^="/"]').forEach((link) => {
            const href = link.getAttribute('href');
            if (!href || href.startsWith('/logout') || href.startsWith('/login')) return;
            const url = new URL(href, window.location.origin);
            url.searchParams.set('_auth', authToken);
            link.setAttribute('href', url.pathname + url.search + url.hash);
        });
        document.querySelectorAll('form[method="post"]').forEach((form) => {
            const action = form.getAttribute('action') || '';
            if (action.startsWith('/logout')) return;
            const input = document.createElement('input');
            input.type = 'hidden';
            input.name = '_auth';
            input.value = authToken;
            form.appendChild(input);
        });
    }

    const collapseBtn = document.getElementById('sidebar-collapse-btn');
    if (collapseBtn) {
        if (localStorage.getItem('gradely_sidebar_collapsed') === '1') {
            document.body.classList.add('sidebar-collapsed');
            collapseBtn.setAttribute('aria-expanded', 'false');
        }
        collapseBtn.addEventListener('click', () => {
            const isCollapsed = document.body.classList.toggle('sidebar-collapsed');
            collapseBtn.setAttribute('aria-expanded', String(!isCollapsed));
            localStorage.setItem('gradely_sidebar_collapsed', isCollapsed ? '1' : '0');
        });
    }

    const sidebar = document.getElementById('sidebar');
    const backdrop = document.getElementById('sidebar-backdrop');
    const menuBtn = document.getElementById('mobile-menu-btn');

    function toggleSidebar(open) {
        if (!sidebar || !backdrop) return;
        sidebar.classList.toggle('open', open);
        backdrop.classList.toggle('open', open);
    }

    if (menuBtn) {
        menuBtn.addEventListener('click', () => toggleSidebar(true));
    }
    if (backdrop) {
        backdrop.addEventListener('click', () => toggleSidebar(false));
    }

    document.querySelectorAll('.alert-dismiss').forEach((btn) => {
        btn.addEventListener('click', () => {
            const banner = btn.closest('.alert-banner');
            if (banner) banner.remove();
        });
    });

    const topSearchBtn = document.getElementById('top-search-btn');
    if (topSearchBtn) {
        topSearchBtn.addEventListener('click', () => {
            const searchInput = document.querySelector('[data-search-input]');
            if (searchInput) {
                searchInput.focus();
                searchInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
            } else {
                window.location.href = '/';
            }
        });
    }

    const bellBtn = document.getElementById('top-bell-btn');
    const bellPopover = document.getElementById('bell-popover');
    if (bellBtn && bellPopover) {
        bellBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            bellPopover.hidden = !bellPopover.hidden;
        });
        document.addEventListener('click', (e) => {
            if (!bellPopover.hidden && !bellPopover.contains(e.target) && e.target !== bellBtn) {
                bellPopover.hidden = true;
            }
        });
    }

    const commentInput = document.querySelector('.comment-textarea');
    const charCounter = document.getElementById('comment-char-counter');
    if (commentInput && charCounter) {
        const updateCount = () => {
            charCounter.textContent = `${commentInput.value.length}/500`;
        };
        commentInput.addEventListener('input', updateCount);
        updateCount();
    }

    document.querySelectorAll('[data-paginated-table]').forEach((container) => {
        const tbody = container.querySelector('tbody');
        if (!tbody) return;

        const rows = Array.from(tbody.querySelectorAll('tr[data-row]'));
        const emptyRow = tbody.querySelector('tr[data-empty-row]');
        const searchInput = container.querySelector('[data-search-input]') || document.querySelector('[data-search-input]');
        const gradeSelect = document.querySelector('[data-grade-filter]');
        const clearBtn = document.querySelector('[data-clear-filters]');
        const rangeText = container.querySelector('[data-range-text]');
        const paginationWrap = container.querySelector('[data-pagination]');
        const pageSize = parseInt(container.dataset.pageSize || '6', 10);
        const noun = container.dataset.noun || '';

        let currentPage = 1;

        function getFilteredRows() {
            const query = searchInput ? searchInput.value.trim().toLowerCase() : '';
            const gradeGroup = gradeSelect ? gradeSelect.value : '';

            return rows.filter((row) => {
                const nameText = (row.dataset.search || '').toLowerCase();
                const rowGrade = row.dataset.grade || '';
                const matchesSearch = !query || nameText.includes(query);
                const matchesGrade = !gradeGroup || rowGrade === gradeGroup;
                return matchesSearch && matchesGrade;
            });
        }

        function render() {
            const filtered = getFilteredRows();
            const total = filtered.length;
            const totalPages = Math.max(1, Math.ceil(total / pageSize));
            if (currentPage > totalPages) currentPage = totalPages;

            const startIdx = (currentPage - 1) * pageSize;
            const endIdx = Math.min(startIdx + pageSize, total);

            rows.forEach((row) => {
                row.style.display = 'none';
            });

            filtered.slice(startIdx, endIdx).forEach((row) => {
                row.style.display = '';
            });

            if (emptyRow) {
                emptyRow.style.display = total === 0 ? '' : 'none';
            }

            if (clearBtn) {
                const hasFilter = (searchInput && searchInput.value.trim() !== '') || (gradeSelect && gradeSelect.value !== '');
                clearBtn.hidden = !hasFilter;
            }

            if (rangeText) {
                if (total === 0) {
                    rangeText.textContent = noun ? `0 of ${rows.length} ${noun}` : `0 of ${rows.length}`;
                } else {
                    const suffix = noun ? ` ${noun}` : '';
                    rangeText.textContent = `${startIdx + 1} – ${endIdx} of ${total}${suffix}`;
                }
            }

            if (paginationWrap) {
                paginationWrap.innerHTML = '';

                const prevBtn = document.createElement('button');
                prevBtn.type = 'button';
                prevBtn.className = 'page-btn';
                prevBtn.setAttribute('aria-label', 'Previous page');
                prevBtn.textContent = '←';
                prevBtn.disabled = currentPage <= 1;
                prevBtn.addEventListener('click', () => {
                    if (currentPage > 1) {
                        currentPage -= 1;
                        render();
                    }
                });
                paginationWrap.appendChild(prevBtn);

                for (let p = 1; p <= totalPages; p += 1) {
                    const btn = document.createElement('button');
                    btn.type = 'button';
                    btn.className = `page-btn${p === currentPage ? ' active' : ''}`;
                    btn.textContent = String(p);
                    btn.addEventListener('click', () => {
                        currentPage = p;
                        render();
                    });
                    paginationWrap.appendChild(btn);
                }

                const nextBtn = document.createElement('button');
                nextBtn.type = 'button';
                nextBtn.className = 'page-btn';
                nextBtn.setAttribute('aria-label', 'Next page');
                nextBtn.textContent = '→';
                nextBtn.disabled = currentPage >= totalPages;
                nextBtn.addEventListener('click', () => {
                    if (currentPage < totalPages) {
                        currentPage += 1;
                        render();
                    }
                });
                paginationWrap.appendChild(nextBtn);
            }
        }

        if (searchInput) {
            searchInput.addEventListener('input', () => {
                currentPage = 1;
                render();
            });
        }
        if (gradeSelect) {
            gradeSelect.addEventListener('change', () => {
                currentPage = 1;
                render();
            });
        }
        if (clearBtn) {
            clearBtn.addEventListener('click', () => {
                if (searchInput) searchInput.value = '';
                if (gradeSelect) gradeSelect.value = '';
                currentPage = 1;
                render();
            });
        }

        render();
    });
});
