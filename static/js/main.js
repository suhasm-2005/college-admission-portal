const navToggle = document.querySelector("[data-nav-toggle]");
const siteNav = document.querySelector("[data-site-nav]");

if (navToggle && siteNav) {
    navToggle.addEventListener("click", () => {
        const isOpen = siteNav.classList.toggle("open");
        navToggle.setAttribute("aria-expanded", String(isOpen));
    });
}

const coursePreview = document.querySelector("[data-course-preview]");
const courseSelect = document.querySelector("[data-course-select]");

const courseDetails = {
    "B.Tech Computer Science": "Focus: programming, cloud systems, AI basics, data structures, and software projects. Fee: Rs. 95,000 / year. Duration: 01 Aug 2026 to 31 May 2030.",
    "B.Tech Mechanical": "Focus: CAD, robotics, manufacturing, thermodynamics, and product design labs. Fee: Rs. 95,000 / year. Duration: 01 Aug 2026 to 31 May 2030.",
    "B.Tech Civil": "Focus: structures, surveying, construction management, and sustainable infrastructure. Fee: Rs. 95,000 / year. Duration: 01 Aug 2026 to 31 May 2030.",
    BBA: "Focus: management, marketing, finance, communication, and startup fundamentals. Fee: Rs. 58,000 / year. Duration: 15 Jul 2026 to 30 Apr 2029.",
    BCA: "Focus: web development, databases, networks, and application programming. Fee: Rs. 58,000 / year. Duration: 15 Jul 2026 to 30 Apr 2029.",
    MBA: "Focus: leadership, analytics, strategy, finance, and operations. Fee: Rs. 1,20,000 / year. Duration: 01 Aug 2026 to 30 Apr 2028."
};

if (coursePreview && courseSelect) {
    courseSelect.addEventListener("change", () => {
        coursePreview.textContent = courseDetails[courseSelect.value] || "Select a course to see the focus area.";
    });
}

const applicationForm = document.querySelector("[data-application-form]");
const nameInput = document.querySelector("[data-name-input]");
const emailInput = document.querySelector("[data-email-input]");

if (applicationForm && nameInput && emailInput) {
    applicationForm.addEventListener("submit", (event) => {
        const namePattern = /^[A-Za-z][A-Za-z .'-]{2,98}$/;
        const emailPattern = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;

        if (!namePattern.test(nameInput.value.trim())) {
            event.preventDefault();
            nameInput.focus();
            nameInput.setCustomValidity("Enter a valid full name using letters and spaces.");
            nameInput.reportValidity();
            return;
        }

        nameInput.setCustomValidity("");

        if (!emailPattern.test(emailInput.value.trim())) {
            event.preventDefault();
            emailInput.focus();
            emailInput.setCustomValidity("Enter a valid email address.");
            emailInput.reportValidity();
            return;
        }

        emailInput.setCustomValidity("");
    });
}

function fillReason(selectElement, textareaId) {
    const textarea = document.getElementById(textareaId);
    if (textarea && selectElement.value) {
        textarea.value = selectElement.value;
    }
}

const table = document.querySelector("[data-admin-table]");
const tableSearch = document.querySelector("[data-table-search]");
const statusFilter = document.querySelector("[data-status-filter]");

function filterAdminTable() {
    if (!table) {
        return;
    }

    const searchValue = tableSearch ? tableSearch.value.trim().toLowerCase() : "";
    const statusValue = statusFilter ? statusFilter.value : "all";

    table.querySelectorAll("tbody tr[data-status]").forEach((row) => {
        const matchesSearch = row.textContent.toLowerCase().includes(searchValue);
        const matchesStatus = statusValue === "all" || row.dataset.status === statusValue;
        row.hidden = !(matchesSearch && matchesStatus);
    });
}

if (tableSearch) {
    tableSearch.addEventListener("input", filterAdminTable);
}

if (statusFilter) {
    statusFilter.addEventListener("change", filterAdminTable);
}
