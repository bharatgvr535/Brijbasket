document.addEventListener("DOMContentLoaded", loadCategories);

function loadCategories() {
    fetch("/qcom/api/category-tree")
        .then(res => res.json())
        .then(data => {
            renderSidebar(data);
            renderCategories(data);
        })
        .catch(err => console.error(err));
}

/* ================= LEFT SIDEBAR ================= */
function renderSidebar(categories) {
    const sidebar = document.getElementById("categorySidebar");
    sidebar.innerHTML = "";

    categories.forEach(cat => {
        const item = document.createElement("div");
        item.className = "sidebar-category";
        item.innerHTML = `
            <img src="${cat.icon}" alt="${cat.name}">
            <span>${cat.name}</span>
        `;

        item.onclick = () => {
            document
                .getElementById(`cat-${cat.id}`)
                .scrollIntoView({ behavior: "smooth", block: "start" });
        };

        sidebar.appendChild(item);
    });
}

/* ================= RIGHT CONTENT ================= */
function renderCategories(categories) {
    const container = document.getElementById("categoryTree");
    container.innerHTML = "";

    categories.forEach(cat => {
        const section = document.createElement("section");
        section.className = "category-section";
        section.id = `cat-${cat.id}`;

        section.innerHTML = `
            <h3 class="category-title">${cat.name}</h3>

            <div class="subcategory-grid">
                ${cat.subcategories.map(sub => `
                    <a href="/qcom/subcategory/${sub.id}" class="subcategory-card">
                        <img src="${sub.image}">
                        <span>${sub.name}</span>
                    </a>
                `).join("")}
            </div>
        `;

        container.appendChild(section);
    });
}
