const projectList = document.getElementById("managed-projects-list");

if (projectList) {
    fetch("/api/projects")
        .then((response) => {
            if (!response.ok) throw new Error("Could not load projects");
            return response.json();
        })
        .then((projects) => {
            if (projects.length === 0) {
                projectList.innerHTML = "<p>More projects will be added here soon.</p>";
                return;
            }

            projectList.innerHTML = projects.map((project) => {
                const technologies = (project.technologies || "")
                    .split(",")
                    .map((item) => item.trim())
                    .filter(Boolean)
                    .map((item) => `<span>${escapeText(item)}</span>`)
                    .join("");

                const link = safeProjectLink(project.project_url);
                return `
                    <article class="project-card">
                        <div class="project-top">
                            <div><h2>${escapeText(project.title)}</h2></div>
                        </div>
                        <p class="project-description">${escapeText(project.description)}</p>
                        <div class="tech-stack">${technologies}</div>
                        ${link}
                    </article>
                `;
            }).join("");
        })
        .catch(() => {
            projectList.textContent = "Project information is temporarily unavailable.";
        });
}

function escapeText(value) {
    const element = document.createElement("span");
    element.textContent = value || "";
    return element.innerHTML;
}

function safeProjectLink(value) {
    try {
        const url = new URL(value);
        if (url.protocol === "https:" || url.protocol === "http:") {
            return `<p><a class="primary-btn" href="${url.href}" target="_blank" rel="noopener noreferrer">View project</a></p>`;
        }
    } catch (error) {
        return "";
    }
    return "";
}
