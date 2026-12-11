

const canvas = document.getElementById("expensesByCategory");

if (
    canvas &&
    typeof categoryLabels !== "undefined" &&
    typeof categoryValues !== "undefined" &&
    categoryLabels.length > 0
) {
    new Chart(canvas, {
        type: "doughnut",

        data: {
            labels: categoryLabels,

            datasets: [{
                label: "Despesas",
                data: categoryValues,
                borderWidth: 2
            }]
        },

        options: {
            responsive: true,

            plugins: {
                legend: {
                    position: "bottom"
                }
            }
        }
    });
}


const monthlyCanvas = document.getElementById("expensesOverTime");

if (
    monthlyCanvas &&
    typeof monthlyLabels !== "undefined" &&
    typeof monthlyValues !== "undefined" &&
    monthlyLabels.length > 0
) {
    new Chart(monthlyCanvas, {
        type: "line",

        data: {
            labels: monthlyLabels,

            datasets: [{
                label: "Despesas mensais (Kz)",
                data: monthlyValues,
                borderWidth: 2,
                tension: 0.3,
                fill: false
            }]
        },

        options: {
            responsive: true,

            plugins: {
                legend: {
                    position: "bottom"
                }
            }
        }
    });
}
