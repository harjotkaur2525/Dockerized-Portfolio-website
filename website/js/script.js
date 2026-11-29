/* Rotating text on the home page */
const texts = [
    "Building with Docker.",
    "Learning Cloud Computing.",
    "Exploring Artificial Intelligence.",
    "Strengthening Cybersecurity Skills.",
    "Creating Real-World Solutions."
];

const typingText = document.getElementById("typing-text");
if (typingText) {
    let index = 0;
    setInterval(() => {
        index = (index + 1) % texts.length;
        typingText.style.opacity = "0";
        setTimeout(() => {
            typingText.textContent = texts[index];
            typingText.style.opacity = "1";
        }, 300);
    }, 2500);
}

/* Small mouse-mist effect. It runs only on pages with the canvas. */
const canvas = document.getElementById("smoke-canvas");
const ctx = canvas ? canvas.getContext("2d") : null;

if (canvas && ctx) {
    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }

    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);

    const particles = [];

    document.addEventListener("mousemove", (event) => {
        if (particles.length < 80) {
            particles.push({
                x: event.clientX,
                y: event.clientY,
                radius: 18,
                alpha: 0.18,
                dx: (Math.random() - 0.5) * 0.5,
                dy: (Math.random() - 0.5) * 0.5
            });
        }
    });

    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        for (let i = particles.length - 1; i >= 0; i--) {
            const particle = particles[i];
            particle.x += particle.dx;
            particle.y += particle.dy;
            particle.radius += 0.35;
            particle.alpha -= 0.0035;

            if (particle.alpha <= 0) {
                particles.splice(i, 1);
                continue;
            }

            ctx.beginPath();
            ctx.fillStyle = `rgba(135, 79, 65, ${particle.alpha})`;
            ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
            ctx.fill();
        }

        requestAnimationFrame(animate);
    }

    animate();
}
