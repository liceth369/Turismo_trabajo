/* ===================================
   Directorio Turístico Digital - Chocó
   Main JavaScript
   =================================== */

document.addEventListener('DOMContentLoaded', function () {

    // --- Materialize Init ---
    M.Slider.init(document.querySelectorAll('.slider'), {
        height: 500, duration: 500, interval: 5000, indicators: true
    });

    M.Sidenav.init(document.querySelectorAll('.sidenav'), {
        edge: 'left', draggable: true
    });

    M.Modal.init(document.querySelectorAll('.modal'), {
        inDuration: 300, outDuration: 200,
        startingTop: '5%', endingTop: '10%'
    });

    M.Tooltip.init(document.querySelectorAll('.tooltipped'), {
        position: 'bottom', transitionMovement: 10
    });

    // --- Loader ---
    var loader = document.getElementById('loader');
    setTimeout(function () {
        loader.classList.add('hide');
        setTimeout(function () { loader.style.display = 'none'; }, 600);
    }, 2000);

    // --- Navbar Scroll ---
    var mainNav = document.getElementById('main-nav');
    var scrollTopBtn = document.getElementById('scroll-top-btn');

    window.addEventListener('scroll', function () {
        if (window.scrollY > 100) {
            mainNav.classList.add('scrolled');
        } else {
            mainNav.classList.remove('scrolled');
        }
        if (window.scrollY > 500) {
            scrollTopBtn.style.display = 'block';
        } else {
            scrollTopBtn.style.display = 'none';
        }
    });

    // --- Scroll to Top ---
    scrollTopBtn.addEventListener('click', function () {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // --- Stats Counter Animation ---
    var statsSection = document.querySelector('.stats-section');
    var statsNumbers = document.querySelectorAll('.stats-number');
    var statsAnimated = false;

    function animateStats() {
        if (statsAnimated || !statsSection) return;
        var rect = statsSection.getBoundingClientRect();
        if (rect.top < window.innerHeight && rect.bottom > 0) {
            statsAnimated = true;
            statsNumbers.forEach(function (num) {
                var target = parseInt(num.getAttribute('data-target'));
                var current = 0;
                var increment = target / 60;
                var timer = setInterval(function () {
                    current += increment;
                    if (current >= target) {
                        current = target;
                        clearInterval(timer);
                    }
                    num.textContent = Math.floor(current) + '+';
                }, 30);
            });
        }
    }

    window.addEventListener('scroll', animateStats);

    // --- Scroll Reveal ---
    var revealElements = document.querySelectorAll(
        '.card, .card-panel, .why-card, .section-header, .gallery-item'
    );

    revealElements.forEach(function (el) { el.classList.add('fade-in-up'); });

    function revealOnScroll() {
        revealElements.forEach(function (el) {
            var rect = el.getBoundingClientRect();
            if (rect.top < window.innerHeight - 50) {
                el.classList.add('visible');
            }
        });
    }

    window.addEventListener('scroll', revealOnScroll);
    setTimeout(revealOnScroll, 100);

    // --- Contact Form ---
    var contactForm = document.getElementById('contact-form');
    if (contactForm) {
        contactForm.addEventListener('submit', function (e) {
            e.preventDefault();
            var nombre = document.getElementById('nombre').value.trim();
            var email = document.getElementById('email').value.trim();
            var asunto = document.getElementById('asunto').value.trim();
            var mensaje = document.getElementById('mensaje').value.trim();

            if (nombre && email && asunto && mensaje) {
                M.toast({
                    html: '<i class="material-icons left">check_circle</i>Mensaje enviado. ¡Gracias, ' + nombre + '!',
                    classes: 'green darken-1 rounded', displayLength: 4000
                });
                contactForm.reset();
                M.updateTextFields();
            } else {
                M.toast({
                    html: '<i class="material-icons left">warning</i>Completa todos los campos.',
                    classes: 'amber darken-2 black-text rounded', displayLength: 3000
                });
            }
        });
    }

    // --- Login Form ---
    var loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', function (e) {
            e.preventDefault();
            var email = document.getElementById('login-email').value.trim();
            var password = document.getElementById('login-password').value.trim();

            if (email && password) {
                M.toast({
                    html: '<i class="material-icons left">check_circle</i>Sesión iniciada.',
                    classes: 'green darken-1 rounded', displayLength: 3000
                });
                loginForm.reset();
                M.Modal.getInstance(document.getElementById('login-modal')).close();
            } else {
                M.toast({
                    html: '<i class="material-icons left">warning</i>Completa todos los campos.',
                    classes: 'amber darken-2 black-text rounded', displayLength: 3000
                });
            }
        });
    }

    // --- Registro Form ---
    var registroForm = document.getElementById('registro-form');
    if (registroForm) {
        registroForm.addEventListener('submit', function (e) {
            e.preventDefault();
            var nombre = document.getElementById('reg-nombre').value.trim();
            var apellido = document.getElementById('reg-apellido').value.trim();
            var email = document.getElementById('reg-email').value.trim();
            var password = document.getElementById('reg-password').value;
            var password2 = document.getElementById('reg-password2').value;

            if (!nombre || !apellido || !email || !password || !password2) {
                M.toast({
                    html: '<i class="material-icons left">warning</i>Completa todos los campos.',
                    classes: 'amber darken-2 black-text rounded', displayLength: 3000
                });
                return;
            }
            if (password !== password2) {
                M.toast({
                    html: '<i class="material-icons left">error</i>Las contraseñas no coinciden.',
                    classes: 'red darken-1 rounded', displayLength: 3000
                });
                return;
            }
            if (password.length < 6) {
                M.toast({
                    html: '<i class="material-icons left">error</i>Mínimo 6 caracteres.',
                    classes: 'red darken-1 rounded', displayLength: 3000
                });
                return;
            }

            M.toast({
                html: '<i class="material-icons left">check_circle</i>Cuenta creada. ¡Bienvenido, ' + nombre + '!',
                classes: 'green darken-1 rounded', displayLength: 4000
            });
            registroForm.reset();
            M.Modal.getInstance(document.getElementById('registro-modal')).close();
        });
    }

    M.updateTextFields();
});
