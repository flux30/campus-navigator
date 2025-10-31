/**
 * GSAP Animations & ScrollTrigger Effects - FIXED VERSION
 * Intelligent Campus Assistant - AI Project
 */

// Register GSAP plugins
gsap.registerPlugin(ScrollTrigger);

// Animation configuration
const animConfig = {
    headerDuration: 1.2,
    cardDuration: 1,
    elementDelay: 0.1,
    easeDefault: 'power3.out',
    easeSmooth: 'power2.inOut',
    transitionFast: 0.2,
    transitionBase: 0.3
};

// ========================================
// INITIALIZATION
// ========================================

document.addEventListener('DOMContentLoaded', () => {
    initializeHeaderAnimations();
    initializeControlsAnimations();
    initializeInteractiveAnimations();
});

// ========================================
// HEADER ANIMATIONS
// ========================================

function initializeHeaderAnimations() {
    gsap.from('.logo-glow', {
        scale: 0.5,
        opacity: 0,
        duration: animConfig.headerDuration,
        ease: animConfig.easeDefault
    });

    gsap.from('.title-main', {
        opacity: 0,
        y: -50,
        duration: animConfig.headerDuration,
        ease: animConfig.easeDefault,
        delay: 0.2
    });

    gsap.from('.title-accent', {
        opacity: 0,
        x: -30,
        duration: animConfig.headerDuration,
        ease: animConfig.easeDefault,
        delay: 0.4
    });

    gsap.from('.header-subtitle', {
        opacity: 0,
        y: 20,
        duration: 0.8,
        ease: animConfig.easeDefault,
        delay: 0.6
    });

    // Continuous glow
    gsap.to('.title-accent', {
        textShadow: '0 0 60px rgba(0, 229, 255, 0.5)',
        duration: 2.5,
        repeat: -1,
        yoyo: true,
        ease: 'sine.inOut'
    });
}

// ========================================
// CONTROLS ANIMATIONS
// ========================================

function initializeControlsAnimations() {
    gsap.from('.controls-card', {
        opacity: 0,
        y: 50,
        duration: animConfig.cardDuration,
        ease: animConfig.easeDefault,
        delay: 0.8,
        scrollTrigger: {
            trigger: '.controls-section',
            start: 'top 80%',
            toggleActions: 'play none none reverse'
        }
    });

    gsap.from('.input-group', {
        opacity: 0,
        y: 20,
        duration: 0.6,
        stagger: 0.1,
        ease: animConfig.easeDefault,
        delay: 1,
        scrollTrigger: {
            trigger: '.input-grid',
            start: 'top 80%',
            toggleActions: 'play none none reverse'
        }
    });
}

// ========================================
// INTERACTIVE ANIMATIONS - FIXED
// ========================================

function initializeInteractiveAnimations() {
    // Button hover effects
    const buttons = document.querySelectorAll('.btn-primary, .btn-secondary');
    buttons.forEach(btn => {
        btn.addEventListener('mouseenter', () => {
            gsap.to(btn, {
                scale: 1.05,
                duration: animConfig.transitionFast,
                ease: animConfig.easeSmooth
            });
        });

        btn.addEventListener('mouseleave', () => {
            gsap.to(btn, {
                scale: 1,
                duration: animConfig.transitionFast,
                ease: animConfig.easeSmooth
            });
        });
    });

    // Card hover effects
    const cards = document.querySelectorAll('.card');
    cards.forEach(card => {
        card.addEventListener('mouseenter', () => {
            gsap.to(card, {
                y: -5,
                duration: animConfig.transitionBase,
                ease: animConfig.easeSmooth
            });
        });

        card.addEventListener('mouseleave', () => {
            gsap.to(card, {
                y: 0,
                duration: animConfig.transitionBase,
                ease: animConfig.easeSmooth
            });
        });
    });

    // Select focus
    const selects = document.querySelectorAll('.custom-select');
    selects.forEach(select => {
        select.addEventListener('focus', () => {
            gsap.to(select, {
                borderColor: '#00E5FF',
                duration: animConfig.transitionFast
            });
        });

        select.addEventListener('blur', () => {
            gsap.to(select, {
                borderColor: 'rgba(255, 255, 255, 0.1)',
                duration: animConfig.transitionFast
            });
        });
    });
}

// ========================================
// RESULTS ANIMATIONS
// ========================================

function animateResultsEntry() {
    const timeline = gsap.timeline();

    timeline.from('.results-card', {
        opacity: 0,
        y: 50,
        duration: 0.8,
        ease: animConfig.easeDefault
    }, 0);

    timeline.from('.stat-card', {
        opacity: 0,
        scale: 0.8,
        duration: 0.6,
        stagger: 0.1,
        ease: 'back.out(1.7)'
    }, 0.2);

    return timeline;
}

function animateComparisonEntry() {
    const timeline = gsap.timeline();

    timeline.from('.comparison-card', {
        opacity: 0,
        y: 50,
        duration: 0.8,
        ease: animConfig.easeDefault
    }, 0);

    timeline.from('.comparison-item', {
        opacity: 0,
        scale: 0.9,
        duration: 0.6,
        stagger: 0.15,
        ease: 'back.out(1.5)'
    }, 0.3);

    return timeline;
}

// ========================================
// LOADING STATE
// ========================================

function showLoadingState(buttonElement) {
    const originalHTML = buttonElement.innerHTML;
    
    buttonElement.disabled = true;
    buttonElement.innerHTML = '<span style="display:inline-block; width:16px; height:16px; border:2px solid rgba(255,255,255,0.3); border-top-color:#fff; border-radius:50%; animation:spin 0.8s linear infinite; margin-right:8px;"></span>Processing...';

    return () => {
        buttonElement.disabled = false;
        buttonElement.innerHTML = originalHTML;
    };
}

// ========================================
// NOTIFICATION SYSTEM - FIXED
// ========================================

let notificationActive = false;

function showNotification(message, type = 'info') {
    // Prevent stack overflow
    if (notificationActive) return;
    notificationActive = true;

    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #1A1A1E;
        color: #E8E8EA;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #00E5FF;
        z-index: 3000;
        max-width: 400px;
        font-family: 'Lexend', sans-serif;
        font-size: 0.95rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
    `;

    const colors = {
        'success': '#00D9A3',
        'error': '#FF4757',
        'warning': '#FFB946',
        'info': '#00E5FF'
    };

    notification.style.borderLeftColor = colors[type] || colors['info'];
    notification.textContent = message;

    document.body.appendChild(notification);

    gsap.to(notification, {
        opacity: 1,
        x: 0,
        duration: 0.3,
        ease: 'power2.out'
    });

    setTimeout(() => {
        gsap.to(notification, {
            opacity: 0,
            x: 20,
            duration: 0.3,
            ease: 'power2.in',
            onComplete: () => {
                notification.remove();
                notificationActive = false;
            }
        });
    }, 3000);
}

// ========================================
// EXPORTS
// ========================================

window.animateResultsEntry = animateResultsEntry;
window.animateComparisonEntry = animateComparisonEntry;
window.showLoadingState = showLoadingState;
window.showNotification = showNotification;
