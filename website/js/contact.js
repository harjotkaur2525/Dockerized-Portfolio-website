const contactForm = document.getElementById("contact-form");

if (contactForm) {
    contactForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const status = document.getElementById("form-status");
        const submitButton = contactForm.querySelector("button[type='submit']");
        const formData = new FormData(contactForm);
        const message = Object.fromEntries(formData.entries());

        status.textContent = "Sending message...";
        submitButton.disabled = true;

        try {
            const response = await fetch("/api/contact", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(message)
            });

            const result = await response.json();
            if (!response.ok) {
                throw new Error(result.message || "Unable to send your message.");
            }

            status.textContent = result.message;
            contactForm.reset();
        } catch (error) {
            status.textContent = error.message || "Something went wrong. Please try again.";
        } finally {
            submitButton.disabled = false;
        }
    });
}
