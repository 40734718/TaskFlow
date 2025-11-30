document.addEventListener("DOMContentLoaded", function () {
    const body = document.body;
    const btn = document.getElementById("themeToggle");

    // If the button isn't found, stop running
    if (!btn) return;

    // Load previously selected theme (if any)
    const savedTheme = localStorage.getItem("taskflow-theme");
    if (savedTheme) {
        body.setAttribute("data-theme", savedTheme);
        // Update the icon on the button
        btn.textContent = savedTheme === "light" ? "🌙" : "☀️";
    }

    // When user clicks the theme toggle button
    btn.addEventListener("click", function () {
        const current = body.getAttribute("data-theme") || "dark";
        // Switch between light and dark
        const newTheme = current === "dark" ? "light" : "dark";

        // Apply the new theme to the page
        body.setAttribute("data-theme", newTheme);
        localStorage.setItem("taskflow-theme", newTheme);

        // Update the button icon
        btn.textContent = newTheme === "light" ? "🌙" : "☀️";
    });
});
