/**
 * Chocó Turismo - Main JavaScript
 * Gestiona: Loader, Toasts, Modales, Dropdowns, Favoritos,
 * Galería, Búsqueda, Scroll-to-Top y más.
 */

document.addEventListener('DOMContentLoaded', function () {

    /* ── Loader ── */
    var loader = document.getElementById('page-loader');
    if (loader) {
        window.addEventListener('load', function () {
            setTimeout(function () { loader.classList.add('loaded'); }, 400);
        });
        setTimeout(function () { loader.classList.add('loaded'); }, 3000);
    }

    /* ── Materialize Init ── */
    M.Sidenav.init(document.querySelectorAll('.sidenav'), { edge: 'left', draggable: true });
    M.Modal.init(document.querySelectorAll('.modal'), { inDuration: 300, outDuration: 200 });
    M.Tooltip.init(document.querySelectorAll('.tooltipped'), { position: 'top' });
    M.Tabs.init(document.querySelectorAll('.tabs'), { swipeable: false });
    M.FormSelect.init(document.querySelectorAll('select'));
    M.Dropdown.init(document.querySelectorAll('.dropdown-trigger'), {
        coverTrigger: false,
        constrainWidth: false,
        alignment: 'right',
        hover: false,
        closeOnClick: true
    });

    /* ── Flash Messages → Toast ── */
    var COLORS = {
        success: '#2E8B57',
        error: '#c62828',
        warning: '#F4B400',
        info: '#0077B6',
        default: '#555'
    };

    function showAppToast(msg, type) {
        var bg = COLORS[type] || COLORS.default;
        var icon = 'info';
        if (type === 'success') icon = 'check_circle';
        else if (type === 'error') icon = 'error';
        else if (type === 'warning') icon = 'warning';

        var el = M.toast({
            html: '<i class="material-icons left">' + icon + '</i><span>' + msg + '</span>',
            classes: 'toast-' + type + ' rounded',
            displayLength: 4000,
            inDuration: 300,
            outDuration: 200
        });

        /* Forzar color de fondo (Materialize lo pone como inline style) */
        if (el.el) {
            el.el.style.backgroundColor = bg;
            el.el.style.color = (type === 'warning') ? '#333' : '#fff';
        }
    }

    var flashEl = document.getElementById('flash-messages');
    if (flashEl) {
        try {
            var messages = JSON.parse(flashEl.getAttribute('data-messages'));
            messages.forEach(function (item) {
                showAppToast(item[1], item[0]);
            });
        } catch (e) { console.error('Flash parse error:', e); }
    }

    /* ── Scroll to Top ── */
    var scrollBtn = document.getElementById('scroll-top-btn');
    if (scrollBtn) {
        window.addEventListener('scroll', function () {
            scrollBtn.classList.toggle('visible', window.scrollY > 400);
        });
        scrollBtn.addEventListener('click', function () {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    /* ── Navbar Scroll ── */
    var mainNav = document.getElementById('main-nav');
    if (mainNav) {
        window.addEventListener('scroll', function () {
            mainNav.classList.toggle('z-depth-2', window.scrollY > 50);
        });
    }

    /* ── Toggle Password ── */
    document.querySelectorAll('.toggle-password').forEach(function (icon) {
        icon.addEventListener('click', function () {
            var targetId = this.getAttribute('data-target');
            var input = document.getElementById(targetId);
            if (!input) return;
            var isPassword = input.type === 'password';
            input.type = isPassword ? 'text' : 'password';
            this.textContent = isPassword ? 'visibility' : 'visibility_off';
            this.classList.toggle('green-text', isPassword);
            this.classList.toggle('grey-text', !isPassword);
        });
    });

    /* ── Password Strength ── */
    var pwInput = document.getElementById('password');
    var sBar = document.getElementById('strength-bar');
    var sText = document.getElementById('strength-text');
    var sCont = document.getElementById('password-strength');
    if (pwInput && sBar) {
        pwInput.addEventListener('input', function () {
            var pw = this.value;
            var checks = { length: pw.length >= 8, upper: /[A-Z]/.test(pw), lower: /[a-z]/.test(pw), number: /[0-9]/.test(pw) };
            Object.keys(checks).forEach(function (k) {
                var el = document.querySelector('.req-item[data-req="' + k + '"]');
                if (el) {
                    el.classList.toggle('valid', checks[k]);
                    el.classList.toggle('invalid', !checks[k] && pw.length > 0);
                    el.querySelector('.req-icon').textContent = checks[k] ? 'check_circle' : 'cancel';
                }
            });
            var score = Object.values(checks).filter(Boolean).length;
            var pw2 = document.getElementById('password2');
            if (pw2 && pw2.value.length > 0) {
                pw2.classList.toggle('valid', pw === pw2.value);
                pw2.classList.toggle('invalid', pw !== pw2.value);
            }
            if (pw.length === 0) { sCont.style.display = 'none'; return; }
            sCont.style.display = 'block';
            var pct = (score / 4) * 100;
            var color, text;
            if (score <= 1) { color = '#c62828'; text = 'Débil'; }
            else if (score === 2) { color = '#F4B400'; text = 'Regular'; }
            else if (score === 3) { color = '#0077B6'; text = 'Buena'; }
            else { color = '#2E8B57'; text = 'Excelente'; }
            sBar.style.width = pct + '%';
            sBar.style.backgroundColor = color;
            sText.textContent = 'Seguridad: ' + text;
            sText.style.color = color;
        });
    }

    /* ── Confirm Password Match ── */
    var pw2Input = document.getElementById('password2');
    if (pw2Input && pwInput) {
        pw2Input.addEventListener('input', function () {
            if (this.value.length === 0) { this.classList.remove('valid', 'invalid'); return; }
            this.classList.toggle('valid', this.value === pwInput.value);
            this.classList.toggle('invalid', this.value !== pwInput.value);
        });
    }

    /* ==============================
       PANEL: Search & Filter
       ============================== */
    var searchInput = document.getElementById('search-input');
    var filterMunicipio = document.getElementById('filter-municipio');
    var filterCategoria = document.getElementById('filter-categoria');
    var destCards = document.querySelectorAll('.dest-card');
    var countNum = document.getElementById('count-num');
    var noResults = document.getElementById('no-results');

    function filterDestinations() {
        var query = (searchInput ? searchInput.value : '').toLowerCase().trim();
        var mun = filterMunicipio ? filterMunicipio.value : '';
        var cat = filterCategoria ? filterCategoria.value : '';
        var visible = 0;

        destCards.forEach(function (card) {
            var nombre = card.getAttribute('data-nombre');
            var municipio = card.getAttribute('data-municipio');
            var categoria = card.getAttribute('data-categoria');
            var matchSearch = !query || nombre.indexOf(query) !== -1 || municipio.toLowerCase().indexOf(query) !== -1 || categoria.toLowerCase().indexOf(query) !== -1;
            var matchMun = !mun || municipio === mun;
            var matchCat = !cat || categoria === cat;

            if (matchSearch && matchMun && matchCat) {
                card.classList.remove('hidden-card');
                card.style.display = '';
                visible++;
            } else {
                card.classList.add('hidden-card');
                card.style.display = 'none';
            }
        });

        if (countNum) countNum.textContent = visible;
        if (noResults) noResults.style.display = visible === 0 ? 'block' : 'none';
    }

    if (searchInput) searchInput.addEventListener('input', filterDestinations);
    if (filterMunicipio) filterMunicipio.addEventListener('change', filterDestinations);
    if (filterCategoria) filterCategoria.addEventListener('change', filterDestinations);

    /* ==============================
       PANEL: Favorites (AJAX)
       ============================== */
    function updateFavBtn(btn, isFav) {
        btn.classList.toggle('red', isFav);
        btn.classList.toggle('grey', !isFav);
        btn.classList.remove('lighten-1');
        btn.classList.add(isFav ? 'red' : 'grey', 'lighten-1');
        btn.querySelector('.material-icons').textContent = isFav ? 'favorite' : 'favorite_border';
    }

    document.querySelectorAll('.fav-btn, .fav-btn-modal').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            var destId = parseInt(this.getAttribute('data-id'));
            var self = this;

            fetch('/api/favoritos', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ destino_id: destId })
            })
            .then(function (r) { return r.json(); })
            .then(function (data) {
                var isFav = data.action === 'added';
                updateFavBtn(self, isFav);

                document.querySelectorAll('.fav-btn[data-id="' + destId + '"], .fav-btn-modal[data-id="' + destId + '"]').forEach(function (b) {
                    updateFavBtn(b, isFav);
                });

                M.toast({
                    html: '<i class="material-icons left">' + (isFav ? 'favorite' : 'favorite_border') + '</i><span>' +
                          (isFav ? 'Agregado a favoritos' : 'Eliminado de favoritos') + '</span>',
                    classes: isFav ? 'toast-success rounded' : 'toast-info rounded',
                    displayLength: 2500
                });

                renderFavorites(data.favoritos);
            })
            .catch(function () {
                M.toast({ html: '<i class="material-icons left">error</i><span>Error al actualizar favorito.</span>', classes: 'toast-error rounded', displayLength: 3000 });
            });
        });
    });

    /* ==============================
       PANEL: Render Favorites Tab
       ============================== */
    var favGrid = document.getElementById('favoritos-grid');
    var noFavMsg = document.getElementById('no-fav-msg');

    function renderFavorites(favIds) {
        if (!favGrid) return;
        favGrid.innerHTML = '';

        if (!favIds || favIds.length === 0) {
            if (noFavMsg) noFavMsg.style.display = 'block';
            return;
        }
        if (noFavMsg) noFavMsg.style.display = 'none';

        favIds.forEach(function (id) {
            var card = document.querySelector('.dest-card[data-id="' + id + '"]');
            if (!card) return;
            var item = card.querySelector('.dest-item');
            if (!item) return;

            var clone = item.cloneNode(true);
            var favBtn = clone.querySelector('.fav-btn');
            if (favBtn) favBtn.remove();
            var col = document.createElement('div');
            col.className = 'col s12 m6 l4 dest-fav-card';
            col.appendChild(clone);
            favGrid.appendChild(col);
        });

        M.Modal.init(favGrid.querySelectorAll('.modal'));
    }

    var initialFavs = typeof FavoritosInit !== 'undefined' ? FavoritosInit : [];
    try {
        var favEl = document.getElementById('favoritos-data');
        if (favEl) initialFavs = JSON.parse(favEl.textContent);
    } catch (e) {}
    renderFavorites(initialFavs);

    /* ==============================
       PANEL: Gallery Lightbox
       ============================== */
    var lightboxModal = document.getElementById('lightbox-modal');
    var lightboxImg = document.getElementById('lightbox-img');
    var lightboxCaption = document.getElementById('lightbox-caption');

    document.querySelectorAll('.gallery-img').forEach(function (img) {
        img.addEventListener('click', function () {
            if (lightboxImg) lightboxImg.src = this.getAttribute('data-full');
            if (lightboxCaption) lightboxCaption.textContent = this.getAttribute('data-caption');
            if (lightboxModal) {
                var inst = M.Modal.getInstance(lightboxModal);
                if (inst) inst.open();
            }
        });
    });

    /* ==============================
       PANEL: URL Tab Handling
       ============================== */
    var urlParams = new URLSearchParams(window.location.search);
    var tabParam = urlParams.get('tab');
    if (tabParam) {
        var tabsEl = document.querySelector('.tabs');
        if (tabsEl) {
            var tabsInstance = M.Tabs.getInstance(tabsEl);
            if (tabsInstance) {
                var tabMap = { 'destinos': 0, 'favoritos': 1, 'galeria': 2, 'perfil': 3 };
                if (tabMap[tabParam] !== undefined) {
                    tabsInstance.select('tab-' + tabParam);
                }
            }
        }
    }

    /* ==============================
       Form Validation (Login / Register)
       ============================== */
    document.querySelectorAll('.auth-form').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            var valid = true;
            form.querySelectorAll('[required]').forEach(function (f) {
                if (!f.value.trim()) {
                    f.classList.add('invalid');
                    valid = false;
                } else {
                    f.classList.remove('invalid');
                }
            });
            if (!valid) {
                e.preventDefault();
                M.toast({ html: '<i class="material-icons left">warning</i><span>Por favor completa los campos requeridos.</span>', classes: 'toast-warning rounded', displayLength: 3000 });
            }
        });
    });

    /* ==============================
       ADMIN: Delete Confirmation Modal
       ============================== */
    document.querySelectorAll('.delete-trigger').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            var url = this.getAttribute('data-url');
            var name = this.getAttribute('data-name');
            var type = this.getAttribute('data-type') || 'elemento';
            var modal = document.getElementById('confirm-delete-modal');
            var textEl = document.getElementById('confirm-delete-text');
            var formEl = document.getElementById('confirm-delete-form');
            if (modal && textEl && formEl) {
                textEl.textContent = '¿Estás seguro de que deseas eliminar ' + type + ' "' + name + '"?';
                formEl.action = url;
                var inst = M.Modal.getInstance(modal);
                if (!inst) inst = M.Modal.init(modal)[0];
                inst.open();
            }
        });
    });

    /* ── Animaciones fade-in al hacer scroll ── */
    var fadeEls = document.querySelectorAll('.fade-in');
    if (fadeEls.length && 'IntersectionObserver' in window) {
        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.style.animationPlayState = 'running';
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });
        fadeEls.forEach(function (el) {
            el.style.animationPlayState = 'paused';
            observer.observe(el);
        });
    }
});
