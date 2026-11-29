function setupProblemTables() {
  document.querySelectorAll(".problem-filters").forEach((filters) => {
    const table = filters.nextElementSibling;
    if (!table || !table.classList.contains("problem-table")) {
      return;
    }

    const tbody = table.tBodies[0];
    const rows = Array.from(tbody.rows);
    const count = filters.querySelector("[data-count]");
    const controls = Array.from(filters.querySelectorAll("[data-filter]"));

    function ratingBucket(value) {
      if (value === "999999") {
        return "unrated";
      }
      const rating = Number(value);
      if (rating < 1400) {
        return "lt1400";
      }
      if (rating < 1800) {
        return "1400-1799";
      }
      if (rating < 2200) {
        return "1800-2199";
      }
      return "2200+";
    }

    function value(name) {
      const control = controls.find((item) => item.dataset.filter === name);
      return control ? control.value.trim().toLowerCase() : "";
    }

    function applyFilters() {
      const text = value("text");
      const platform = value("platform");
      const verdict = value("verdict");
      const rating = value("rating");
      let visible = 0;

      rows.forEach((row) => {
        const cells = Array.from(row.cells);
        const haystack = cells
          .map((cell) => (cell.dataset.value || cell.textContent || "").toLowerCase())
          .join(" ");
        const ratingValue = cells[2] ? cells[2].dataset.value : "999999";
        const matches =
          (!text || haystack.includes(text)) &&
          (!platform || (cells[1] && cells[1].dataset.value.toLowerCase() === platform)) &&
          (!verdict || (cells[3] && cells[3].dataset.value.toLowerCase() === verdict)) &&
          (!rating || ratingBucket(ratingValue) === rating);

        row.hidden = !matches;
        if (matches) {
          visible += 1;
        }
      });

      if (count) {
        count.textContent = visible + " of " + rows.length + " notes";
      }
    }

    controls.forEach((control) => {
      const event = control.tagName === "SELECT" ? "change" : "input";
      control.addEventListener(event, applyFilters);
    });

    table.querySelectorAll("th[data-sort]").forEach((header, index) => {
      header.addEventListener("click", () => {
        const direction = header.dataset.direction === "asc" ? -1 : 1;
        table.querySelectorAll("th").forEach((other) => {
          other.removeAttribute("data-direction");
          other.removeAttribute("aria-sort");
        });
        header.dataset.direction = direction === 1 ? "asc" : "desc";
        header.setAttribute("aria-sort", direction === 1 ? "ascending" : "descending");

        const numeric = header.dataset.sort === "rating";
        const sorted = rows.slice().sort((left, right) => {
          const a = left.cells[index] ? left.cells[index].dataset.value : "";
          const b = right.cells[index] ? right.cells[index].dataset.value : "";
          if (numeric) {
            return (Number(a) - Number(b)) * direction;
          }
          return a.localeCompare(b) * direction;
        });
        sorted.forEach((row) => tbody.appendChild(row));
      });
    });

    applyFilters();
  });
}

if (typeof document$ !== "undefined") {
  document$.subscribe(setupProblemTables);
} else {
  document.addEventListener("DOMContentLoaded", setupProblemTables);
}
