/* ===========================
   TYPING TEXT
=========================== */

const texts = [
    "Building with Docker.",
    "Learning Cloud Computing.",
    "Exploring Artificial Intelligence.",
    "Strengthening Cybersecurity Skills.",
    "Creating Real-World Solutions."
];

let index = 0;

const typingText = document.getElementById("typing-text");

setInterval(() => {

    index = (index + 1) % texts.length;

    typingText.style.opacity = 0;

    setTimeout(() => {
        typingText.textContent = texts[index];
        typingText.style.opacity = 1;
    }, 300);

}, 2500);

/* ===========================
   FLOATING MIST
=========================== */

const canvas = document.getElementById("smoke-canvas");
const ctx = canvas.getContext("2d");

function resizeCanvas(){
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
}

resizeCanvas();
window.addEventListener("resize", resizeCanvas);

const particles = [];

document.addEventListener("mousemove",(e)=>{

    particles.push({

        x:e.clientX,
        y:e.clientY,

        radius:18,

        alpha:0.18,

        dx:(Math.random()-0.5)*0.5,
        dy:(Math.random()-0.5)*0.5

    });

});

function animate(){

    ctx.clearRect(0,0,canvas.width,canvas.height);

    for(let i=particles.length-1;i>=0;i--){

        const p = particles[i];

        p.x += p.dx;
        p.y += p.dy;

        p.radius += 0.35;

        p.alpha -= 0.0035;

        if(p.alpha<=0){

            particles.splice(i,1);
            continue;

        }

        ctx.beginPath();

        ctx.fillStyle = `rgba(135,79,65,${p.alpha})`;

        ctx.arc(p.x,p.y,p.radius,0,Math.PI*2);

        ctx.fill();

    }

    requestAnimationFrame(animate);

}

animate();