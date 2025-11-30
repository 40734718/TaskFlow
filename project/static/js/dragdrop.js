document.addEventListener("DOMContentLoaded", () => {
    // Get the task list container
    const list = document.getElementById("taskList");
    if (!list) return;

    let draggingItem = null;

    // When user starts dragging a task
    list.addEventListener("dragstart", (e) => {
        if (e.target.classList.contains("task-item")) {
            draggingItem = e.target;
            e.dataTransfer.effectAllowed = "move"; // basic drag behaviour
        }
    });

    // Handle dragging over other items
    list.addEventListener("dragover", (e) => {
        e.preventDefault(); // needed so drop works
        const target = e.target.closest(".task-item");

        // Make sure we don't drag onto ourselves
        if (target && target !== draggingItem) {
            const box = target.getBoundingClientRect();
            const offset = e.clientY - box.top;

            // If dragging near bottom of item → move after
            if (offset > box.height / 2) {
                target.after(draggingItem);
            } 
            // Otherwise place before
            else {
                target.before(draggingItem);
            }
        }
    });

    // When item is dropped, save the new order
    list.addEventListener("drop", () => {
        saveOrder();
    });

    // Send reordered task IDs to the server
    function saveOrder() {
        const order = [...document.querySelectorAll(".task-item")]
            .map(item => item.getAttribute("data-task-id"));

        fetch("/reorder", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({order})
        });
    }
});
