# Personal Portfolio Website – Docker Capstone Project

## Project Overview

This project is a personal portfolio website developed to showcase professional skills, technical knowledge, projects, achievements, and learning journey through a clean and organized web interface.

The website serves as a central platform to present personal information, technical expertise, project work, and professional interests. It is designed with multiple pages to provide visitors with an organized and interactive browsing experience.

As part of this capstone project, the website is containerized using **Docker** and served through the **Nginx web server**, demonstrating the practical application of containerization and modern deployment technologies.

## Project Objectives

- Develop a professional and user-friendly personal portfolio website.
- Showcase technical skills, projects, and professional journey.
- Organize personal and project-related information across multiple webpages.
- Implement responsive styling and interactive website elements.
- Understand and demonstrate Docker-based application containerization.
- Use Nginx as a lightweight and efficient web server.
- Apply DevOps concepts through a containerized web application.

## Key Features

- **Home Page:** Introduction and overview of the portfolio.
- **About Page:** Personal background and professional information.
- **Skills Page:** Presentation of technical skills and competencies.
- **Projects Page:** Showcase of projects and practical work.
- **Journey Page:** Highlights of learning experiences and development journey.
- **SafeWaste Project:** Dedicated section presenting the SafeWaste project and its associated visual content.
- **Contact Page:** Contact information and communication section.
- **Responsive Design:** Organized layout with CSS styling for a better browsing experience.
- **Visual Assets:** Images, screenshots, and graphical elements to improve presentation.
- **Docker Containerization:** Application packaged inside a Docker container.
- **Nginx Web Server:** Lightweight web server for delivering the portfolio website.

## Technologies Used

| Technology | Purpose |
|---|---|
| HTML5 | Website structure and content |
| CSS3 | Styling and page layout |
| JavaScript | Interactive website functionality |
| Docker | Application containerization |
| Docker Compose | Container configuration and orchestration |
| Nginx | Web server |
| Linux | Operating system and command-line environment |
| Git & GitHub | Version control and project management |

## Project Architecture

The project follows a simple containerized web application architecture.

The portfolio website consists of frontend resources, including HTML pages, CSS stylesheets, JavaScript files, images, and other visual assets.

Docker packages these resources into a container, while Nginx serves the website through HTTP.

The architecture and workflow diagrams are available in the `website/architecture/` directory.

## Project Structure

```text
docker-capstone-project/
│
├── docs/
│
├── website/
│   ├── architecture/
│   │   ├── system-architecture.png
│   │   └── workflow.png
│   │
│   ├── assets/
│   ├── css/
│   │   └── style.css
│   │
│   ├── images/
│   │
│   ├── js/
│   │   └── script.js
│   │
│   ├── screenshots/
│   │   ├── dashboard.png
│   │   ├── doughnut_chart.jpg
│   │   ├── features.jpg
│   │   ├── gradcam.jpg
│   │   ├── low_confidence.png
│   │   ├── predict.png
│   │   ├── report.jpg
│   │   └── upload.png
│   │
│   ├── index.html
│   ├── about.html
│   ├── contact.html
│   ├── journey.html
│   ├── projects.html
│   ├── safewaste.html
│   └── skills.html
│
├── Dockerfile
├── docker-compose.yml
├── LICENSE
└── README.md
```

## Docker Integration

Docker is used to containerize the portfolio website, making the application portable and consistent across different environments.

Nginx acts as the web server inside the container and delivers the static website resources to visitors.

Docker Compose provides a structured configuration for the containerized application.

This integration demonstrates the use of container technology in a practical web development project.

## Project Outcomes

- Developed a multi-page personal portfolio website.
- Organized professional and technical information in a structured format.
- Integrated visual assets and project documentation.
- Applied Docker containerization concepts.
- Demonstrated the use of Nginx for web hosting.
- Gained practical exposure to frontend development and DevOps technologies.

## Future Scope

- Integration of a GitHub-based CI/CD pipeline.
- Automated deployment using Jenkins.
- Hosting on AWS cloud infrastructure.
- Implementation of custom domain and HTTPS support.
- Continuous improvement of website design and functionality.

## Project Category

**Domain:** Web Development & DevOps

**Project Type:** Personal Portfolio Website

**Capstone Focus:** Docker Containerization and Web Application Deployment

---

*Developed as a practical capstone project to demonstrate web development skills and foundational DevOps concepts.*