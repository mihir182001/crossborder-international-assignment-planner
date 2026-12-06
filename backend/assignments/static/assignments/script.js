
const API_BASE_URL = "/api";
const ASSIGNMENT_ID = 1;

// Keep the saved assignment details available when the user edits the form.
let savedAssignment = null;
let immigrationLoaded = false;


// Display a message to the user.
function showMessage(elementId, message) {
    const messageElement = document.getElementById(elementId);
    messageElement.textContent = message;
    messageElement.style.display = "block";
}


// Hide a message when it is no longer needed.
function hideMessage(elementId) {
    const messageElement = document.getElementById(elementId);
    messageElement.style.display = "none";
}


// Make an API request and handle unsuccessful responses.
async function fetchApi(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            "Accept": "application/json",
            ...options.headers
        }
    });

    const responseData = await response.json();

    if (!response.ok) {
        throw new Error(JSON.stringify(responseData));
    }

    return responseData;
}


// Format a number as British pounds.
function formatMoney(amount) {
    return new Intl.NumberFormat("en-GB", {
        style: "currency",
        currency: "GBP",
        minimumFractionDigits: 2
    }).format(Number(amount));
}


// Safely display a list of text items.
function displayList(elementId, items) {
    const list = document.getElementById(elementId);
    list.replaceChildren();

    items.forEach(item => {
        const listItem = document.createElement("li");
        listItem.textContent = item;
        list.appendChild(listItem);
    });
}


// Fill the assignment form using the saved database record.
function populateAssignmentForm(assignment) {
    const fields = {
        "employee-name": "employee_name",
        "employment-structure": "employment_structure",
        "company-relationship": "company_relationship",
        "home-country": "home_country",
        "host-country": "host_country",
        "home-city": "home_city",
        "host-city": "host_city",
        "start-date": "start_date",
        "end-date": "end_date",
        "annual-salary": "annual_salary_chf",
        "annual-bonus": "annual_bonus_chf",
        "monthly-housing": "monthly_housing_gbp",
        "relocation-allowance": "relocation_allowance_chf",
        "moving-costs": "moving_costs_gbp",
        "temporary-housing": "temporary_housing_gbp",
        "exchange-rate": "exchange_rate"
    };

    Object.entries(fields).forEach(([elementId, fieldName]) => {
        const element = document.getElementById(elementId);

        if (element) {
            element.value = assignment[fieldName];
        }
    });
}


// Load the existing assignment when the dashboard opens.
async function loadAssignment() {
    try {
        savedAssignment = await fetchApi(
            `${API_BASE_URL}/assignments/${ASSIGNMENT_ID}/`
        );

        populateAssignmentForm(savedAssignment);

        // Display the existing calculation without changing the record.
        await loadCostEstimate();

    } catch (error) {
        showMessage(
            "error-message",
            "Unable to load assignment details: " + error.message
        );
    }
}


// Retrieve the latest employer cost calculation.
async function loadCostEstimate() {
    const result = await fetchApi(
        `${API_BASE_URL}/assignments/${ASSIGNMENT_ID}/cost-estimate/`
    );

    displayCostResults(result);
}


// Update the database using the values entered in the form.
async function calculateAssignmentCost() {
    const calculateButton = document.getElementById("calculate-button");

    hideMessage("error-message");
    hideMessage("success-message");

    if (!savedAssignment) {
        showMessage("error-message", "Assignment information is not available.");
        return;
    }

    calculateButton.disabled = true;
    calculateButton.textContent = "Calculating...";

    try {
        // Keep the existing assignment details and replace editable values.
        const updatedAssignment = {
            ...savedAssignment,
            employee_name: document.getElementById("employee-name").value.trim(),
            employment_structure: document.getElementById("employment-structure").value,
            company_relationship: document.getElementById("company-relationship").value,
            home_city: document.getElementById("home-city").value.trim(),
            host_city: document.getElementById("host-city").value.trim(),
            start_date: document.getElementById("start-date").value,
            end_date: document.getElementById("end-date").value,
            annual_salary_chf: document.getElementById("annual-salary").value,
            annual_bonus_chf: document.getElementById("annual-bonus").value,
            monthly_housing_gbp: document.getElementById("monthly-housing").value,
            relocation_allowance_chf: document.getElementById("relocation-allowance").value,
            moving_costs_gbp: document.getElementById("moving-costs").value,
            temporary_housing_gbp: document.getElementById("temporary-housing").value,
            exchange_rate: document.getElementById("exchange-rate").value
        };

        // Save the updated assignment through the Django API.
        savedAssignment = await fetchApi(
            `${API_BASE_URL}/assignments/${ASSIGNMENT_ID}/`,
            {
                method: "PUT",
                body: JSON.stringify(updatedAssignment)
            }
        );

        // Request the updated Year 1 and Year 2 calculations.
        await loadCostEstimate();

        showMessage(
            "success-message",
            "Assignment details saved and cost estimate updated successfully."
        );

    } catch (error) {
        showMessage(
            "error-message",
            "Unable to calculate assignment cost: " + error.message
        );
    } finally {
        calculateButton.disabled = false;
        calculateButton.textContent = "Calculate Assignment Cost";
    }
}


// Display the cost calculation returned by Django.
function displayCostResults(result) {
    const year1 = result.year_1;
    const year2 = result.year_2;
    const summary = result.two_year_summary;

    // Update the four summary cards.
    document.getElementById("year-1-total").textContent =
        formatMoney(year1.total_employer_cost_gbp);

    document.getElementById("year-2-total").textContent =
        formatMoney(year2.total_employer_cost_gbp);

    document.getElementById("two-year-total").textContent =
        formatMoney(summary.two_year_employer_cost_gbp);

    document.getElementById("cost-multiple").textContent =
        Number(summary.two_year_cost_multiple).toFixed(2) + "x";

    // Update the annual cost breakdown table.
    const tableRows = {
        "salary": "gross_compensation_gbp",
        "social": "swiss_employer_social_security_gbp",
        "tax": "employer_paid_uk_tax_gbp",
        "housing": "housing_cost_gbp",
        "allowance": "relocation_allowance_gbp",
        "moving": "moving_cost_gbp",
        "temporary": "temporary_housing_cost_gbp",
        "total": "total_employer_cost_gbp"
    };

    Object.entries(tableRows).forEach(([rowName, fieldName]) => {
        document.getElementById(`y1-${rowName}`).textContent =
            formatMoney(year1[fieldName]);

        document.getElementById(`y2-${rowName}`).textContent =
            formatMoney(year2[fieldName]);
    });

    // Display the assumptions used in the calculation.
    displayList("assumptions-list", result.assumptions);
}


// Load immigration guidance from the Django API.
async function loadImmigrationInformation() {
    const loadButton = document.getElementById("load-immigration");

    hideMessage("immigration-error");

    loadButton.disabled = true;
    loadButton.textContent = "Loading...";

    try {
        const information = await fetchApi(
            `${API_BASE_URL}/immigration/?assignment_id=${ASSIGNMENT_ID}`
        );

        displayImmigrationResults(information);
        immigrationLoaded = true;

    } catch (error) {
        showMessage(
            "immigration-error",
            "Unable to load immigration information: " + error.message
        );
    } finally {
        loadButton.disabled = false;
        loadButton.textContent = "Load Immigration Information";
    }
}


// Display immigration information in the dashboard.
function displayImmigrationResults(information) {
    const visa = information.recommended_work_visa;
    const visitor = information.business_visit_before_assignment;
    const costs = information.application_costs;
    const processing = information.processing_time;

    // Display Global Business Mobility route comparisons.
    displayImmigrationRoutes(information.immigration_routes || []);

    document.getElementById("employee-nationality").textContent =
        information.employee_nationality;

    document.getElementById("assignment-duration").textContent =
        information.assignment_duration;

    document.getElementById("visa-total").textContent =
        formatMoney(costs.estimated_applicant_total_gbp);

    // Work visa information.
    document.getElementById("visa-route").textContent = visa.route;
    document.getElementById("visa-description").textContent =
        visa.suitable_for;

    document.getElementById("visa-note").textContent =
        visa.important_note;

    displayList("visa-requirements", visa.requirements);

    // Business visitor information.
    document.getElementById("visitor-visa").textContent =
        visitor.visa_required ? "Required" : "Not required";

    document.getElementById("visitor-eta").textContent =
        visitor.eta_required ? "Required" : "Not required";

    document.getElementById("eta-fee").textContent =
        formatMoney(visitor.eta_fee_gbp);

    displayList("visitor-activities", visitor.permitted_activities);
    displayList("visitor-restrictions", visitor.restrictions);

    // Application costs and processing times.
    document.getElementById("visa-application-fee").textContent =
        formatMoney(costs.work_visa_application_outside_uk_gbp);

    document.getElementById("health-surcharge").textContent =
        formatMoney(costs.estimated_ihs_gbp);

    document.getElementById("cos-fee").textContent =
        formatMoney(costs.certificate_of_sponsorship_gbp);

    document.getElementById("processing-outside").textContent =
        processing.outside_uk;

    document.getElementById("processing-inside").textContent =
        processing.inside_uk;

    // Employer responsibilities.
    displayList(
        "employer-obligations",
        information.employer_obligations
    );

    // Create clickable links to official government guidance.
    const sourceList = document.getElementById("official-sources");
    sourceList.replaceChildren();

    information.official_sources.forEach(source => {
        const listItem = document.createElement("li");
        const link = document.createElement("a");

        link.textContent = source.title;
        link.href = source.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";

        listItem.appendChild(link);
        sourceList.appendChild(listItem);
    });
}


// Display available Global Business Mobility immigration routes.
function displayImmigrationRoutes(routes) {
    const routesContainer = document.getElementById("immigration-routes");

    routesContainer.replaceChildren();

    if (!routes || routes.length === 0) {
        routesContainer.textContent =
            "No immigration route assessments are available.";
        return;
    }

    routes.forEach(route => {
        // Create the immigration route card.
        const card = document.createElement("div");
        card.className = "immigration-route-card";

        // Route heading.
        const heading = document.createElement("h4");
        heading.textContent = route.route;

        // Assessment status badge.
        const status = document.createElement("span");
        status.className = "route-status";

        const routeStatus = (route.status || "").toLowerCase();

        if (routeStatus.includes("conditional")) {
            status.classList.add("conditional");
        } else if (
            routeStatus.includes("relevant") &&
            !routeStatus.includes("not indicated")
        ) {
            status.classList.add("relevant");
        } else {
            status.classList.add("not-indicated");
        }

        status.textContent = `Assessment: ${route.status}`;

        // Route description.
        const description = document.createElement("p");
        description.className = "immigration-route-description";
        description.textContent = route.description;

        // Processing time information.
        const processing = document.createElement("p");
        processing.className = "route-detail";

        const processingLabel = document.createElement("strong");
        processingLabel.textContent = "Processing time: ";

        processing.append(
            processingLabel,
            document.createTextNode(route.processing_time || "Not available")
        );

        // Maximum stay information.
        const maximumStay = document.createElement("p");
        maximumStay.className = "route-detail";

        const maximumStayLabel = document.createElement("strong");
        maximumStayLabel.textContent = "Maximum stay: ";

        maximumStay.append(
            maximumStayLabel,
            document.createTextNode(route.maximum_stay || "Not available")
        );

        // Eligibility criteria heading.
        const criteriaHeading = document.createElement("h5");
        criteriaHeading.textContent = "Eligibility criteria";

        const criteriaList = document.createElement("ul");

        // Add individual eligibility criteria.
        (route.eligibility_criteria || []).forEach(criterion => {
            const item = document.createElement("li");

            if (criterion.url) {
                const link = document.createElement("a");

                link.textContent = criterion.description;
                link.href = criterion.url;
                link.target = "_blank";
                link.rel = "noopener noreferrer";

                item.appendChild(link);
            } else {
                item.textContent = criterion.description;
            }

            criteriaList.appendChild(item);
        });

        // Add all elements to the route card.
        card.append(
            heading,
            status,
            description,
            processing,
            maximumStay,
            criteriaHeading,
            criteriaList
        );

        // Add the completed card to the dashboard.
        routesContainer.appendChild(card);
    });
}


// Switch between the two dashboard tabs.
function setupTabs() {
    const tabButtons = document.querySelectorAll(".tab-button");
    const tabContents = document.querySelectorAll(".tab-content");

    tabButtons.forEach(button => {
        button.addEventListener("click", async () => {
            const targetTab = button.dataset.tab;

            tabButtons.forEach(item => item.classList.remove("active"));
            tabContents.forEach(item => item.classList.remove("active"));

            button.classList.add("active");
            document.getElementById(targetTab).classList.add("active");

            // Load immigration data when the user opens that tab.
            if (targetTab === "immigration-tab" && !immigrationLoaded) {
                await loadImmigrationInformation();
            }
        });
    });
}


// Connect the dashboard buttons to their functions.
document.addEventListener("DOMContentLoaded", () => {
    setupTabs();

    document.getElementById("calculate-button").addEventListener(
        "click",
        calculateAssignmentCost
    );

    document.getElementById("load-immigration").addEventListener(
        "click",
        loadImmigrationInformation
    );

    // Load the saved assignment as soon as the dashboard opens.
    loadAssignment();
});
