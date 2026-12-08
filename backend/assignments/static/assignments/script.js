
const API_BASE_URL = "/api";
const ASSIGNMENT_ID = 1;

let savedAssignment = null;
let immigrationLoaded = false;


// Display messages on the dashboard.
function showMessage(elementId, message) {
    const messageElement = document.getElementById(elementId);

    if (!messageElement) {
        return;
    }

    messageElement.textContent = message;
    messageElement.style.display = "block";
}


// Hide dashboard messages.
function hideMessage(elementId) {
    const messageElement = document.getElementById(elementId);

    if (!messageElement) {
        return;
    }

    messageElement.style.display = "none";
}


// Send requests to the Django API.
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


// Format amounts in British pounds.
function formatMoney(amount) {
    return new Intl.NumberFormat("en-GB", {
        style: "currency",
        currency: "GBP",
        minimumFractionDigits: 2
    }).format(Number(amount || 0));
}


// Display a list of items.
function displayList(elementId, items) {
    const list = document.getElementById(elementId);

    if (!list) {
        return;
    }

    list.replaceChildren();

    (items || []).forEach(function (item) {
        const listItem = document.createElement("li");

        listItem.textContent = item;
        list.appendChild(listItem);
    });
}


// Populate the assignment form with saved information.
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

    Object.entries(fields).forEach(function ([elementId, fieldName]) {
        const element = document.getElementById(elementId);

        if (element && assignment[fieldName] !== undefined) {
            element.value = assignment[fieldName];
        }
    });
}


// Load the saved assignment when the dashboard opens.
async function loadAssignment() {
    try {
        savedAssignment = await fetchApi(
            `${API_BASE_URL}/assignments/${ASSIGNMENT_ID}/`
        );

        populateAssignmentForm(savedAssignment);

        await loadCostEstimate();

    } catch (error) {
        showMessage(
            "error-message",
            "Unable to load assignment details: " + error.message
        );
    }
}


// Retrieve the latest assignment cost estimate.
async function loadCostEstimate() {
    const result = await fetchApi(
        `${API_BASE_URL}/assignments/${ASSIGNMENT_ID}/cost-estimate/`
    );

    displayCostResults(result);
}


// Save the form and calculate the updated assignment cost.
async function calculateAssignmentCost() {
    const calculateButton = document.getElementById("calculate-button");

    hideMessage("error-message");
    hideMessage("success-message");

    if (!savedAssignment) {
        showMessage(
            "error-message",
            "Assignment information is not available."
        );

        return;
    }

    calculateButton.disabled = true;
    calculateButton.textContent = "Calculating...";

    try {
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

        // Update the assignment in the database.
        savedAssignment = await fetchApi(
            `${API_BASE_URL}/assignments/${ASSIGNMENT_ID}/`,
            {
                method: "PUT",
                body: JSON.stringify(updatedAssignment)
            }
        );

        // Calculate the updated employer costs.
        await loadCostEstimate();

        // Assignment changes may affect the immigration assessment.
        immigrationLoaded = false;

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


// Display the employer cost calculation.
function displayCostResults(result) {
    const year1 = result.year_1;
    const year2 = result.year_2;
    const summary = result.two_year_summary;

    // Update the summary cards.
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
        salary: "gross_compensation_gbp",
        social: "swiss_employer_social_security_gbp",
        tax: "employer_paid_uk_tax_gbp",
        housing: "housing_cost_gbp",
        allowance: "relocation_allowance_gbp",
        moving: "moving_cost_gbp",
        temporary: "temporary_housing_cost_gbp",
        total: "total_employer_cost_gbp"
    };

    Object.entries(tableRows).forEach(function ([rowName, fieldName]) {
        document.getElementById(`y1-${rowName}`).textContent =
            formatMoney(year1[fieldName]);

        document.getElementById(`y2-${rowName}`).textContent =
            formatMoney(year2[fieldName]);
    });


    // Display the detailed tax breakdown for both years.
    displayTaxBreakdown(
        year1.uk_tax_breakdown,
        "tax-breakdown-year-1"
    );

    displayTaxBreakdown(
        year2.uk_tax_breakdown,
        "tax-breakdown-year-2"
    );


    // Display the calculation assumptions.
    displayList("assumptions-list", result.assumptions);
}


// Display the detailed income tax calculation for one year.
function displayTaxBreakdown(taxData, containerId) {
    const container = document.getElementById(containerId);

    if (!container) {
        return;
    }

    container.replaceChildren();

    if (!taxData) {
        const message = document.createElement("p");

        message.textContent = "Tax information is not available.";
        container.appendChild(message);

        return;
    }


    // Create a row showing a tax detail.
    function addDetail(label, value) {
        const row = document.createElement("div");
        row.className = "tax-detail-row";

        const labelElement = document.createElement("span");
        labelElement.textContent = label;

        const valueElement = document.createElement("strong");
        valueElement.textContent = value;

        row.append(labelElement, valueElement);

        container.appendChild(row);
    }


    // Display the tax year and region.
    const taxYear = document.createElement("p");

    taxYear.className = "tax-year-label";
    taxYear.textContent =
        `Tax year: ${taxData.tax_year} | Region: ${taxData.tax_region}`;

    container.appendChild(taxYear);


    // Display income calculation details.
    const incomeHeading = document.createElement("h6");

    incomeHeading.textContent = "Income Calculation";
    container.appendChild(incomeHeading);

    addDetail("Gross income", formatMoney(taxData.gross_income));

    addDetail("Personal allowance", formatMoney(taxData.personal_allowance));
    const allowanceReference = taxData.personal_allowance_reference;
    if (allowanceReference && allowanceReference.url) {
        const referenceLink = document.createElement("a");
        referenceLink.textContent = allowanceReference.text;
        referenceLink.href = allowanceReference.url;
        referenceLink.target = "_blank";
        referenceLink.rel = "noopener noreferrer";
        container.appendChild(referenceLink);
    }

    addDetail(
        "Allowance taper starts at",
        formatMoney(taxData.personal_allowance_taper_starts_at)
    );

    addDetail(
        "Taxable income",
        formatMoney(taxData.taxable_income)
    );


    // Create the tax band table.
    const bandsHeading = document.createElement("h6");

    bandsHeading.textContent = "Income Tax Bands";
    container.appendChild(bandsHeading);

    const tableWrapper = document.createElement("div");
    tableWrapper.className = "table-wrapper";

    const table = document.createElement("table");
    table.className = "tax-breakdown-table";

    const tableHead = document.createElement("thead");
    const headerRow = document.createElement("tr");

    const headers = [
        "Tax Band",
        "Rate",
        "Income Taxed",
        "Tax Amount"
    ];

    headers.forEach(function (title) {
        const header = document.createElement("th");

        header.textContent = title;
        headerRow.appendChild(header);
    });

    tableHead.appendChild(headerRow);
    table.appendChild(tableHead);


    // Add the figures for each tax band.
    const tableBody = document.createElement("tbody");

    (taxData.tax_bands || []).forEach(function (band) {
        const row = document.createElement("tr");

        const bandName = document.createElement("td");
        bandName.textContent = band.name;

        const rate = document.createElement("td");
        if (band.url) {
            const link = document.createElement("a");
            link.textContent = band.rate;
            link.href = band.url;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            rate.className = "tax-rate-link";
            rate.appendChild(link);
        } else {
            rate.textContent = band.rate;
        }

        const income = document.createElement("td");
        income.textContent = formatMoney(band.income_taxed);

        const tax = document.createElement("td");
        tax.textContent = formatMoney(band.tax_amount);

        row.append(bandName, rate, income, tax);

        tableBody.appendChild(row);
    });

    table.appendChild(tableBody);
    tableWrapper.appendChild(table);

    container.appendChild(tableWrapper);


    // Display the total income tax.
    const totalTax = document.createElement("div");

    totalTax.className = "tax-total-row";

    const totalLabel = document.createElement("span");
    totalLabel.textContent = "Total Employer-paid UK Income Tax";

    const totalValue = document.createElement("strong");
    totalValue.textContent = formatMoney(taxData.total_tax);

    totalTax.append(totalLabel, totalValue);

    container.appendChild(totalTax);


    // Display official tax references.
    const sourcesHeading = document.createElement("h6");

    sourcesHeading.textContent = "Official Tax References";
    container.appendChild(sourcesHeading);

    const sourcesList = document.createElement("ul");

    sourcesList.className = "tax-sources-list";

    (taxData.sources || []).forEach(function (source) {
        const listItem = document.createElement("li");
        const link = document.createElement("a");

        link.textContent = source.name;

        // Handle URLs returned as Markdown links as well as normal URLs.
        const markdownLink = (source.url || "").match(
            /^\[([^\]]+)\]\((https?:\/\/[^)]+)\)$/
        );

        link.href = markdownLink ? markdownLink[2] : source.url;

        link.target = "_blank";
        link.rel = "noopener noreferrer";

        listItem.appendChild(link);
        sourcesList.appendChild(listItem);
    });

    container.appendChild(sourcesList);
}


// Load immigration information from the Django API.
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


// Display the immigration information.
function displayImmigrationResults(information) {
    const visa = information.recommended_work_visa;
    const visitor = information.business_visit_before_assignment;
    const costs = information.application_costs;
    const processing = information.processing_time;


    // Display immigration route comparisons.
    displayImmigrationRoutes(information.immigration_routes || []);

    document.getElementById("employee-nationality").textContent =
        information.employee_nationality;

    document.getElementById("assignment-duration").textContent =
        information.assignment_duration;

    document.getElementById("visa-total").textContent =
        formatMoney(costs.estimated_applicant_total_gbp);


    // Work visa information.
    document.getElementById("visa-route").textContent =
        visa.route;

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


    // Visa application costs and processing times.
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


    // Create links to official government sources.
    const sourceList = document.getElementById("official-sources");

    sourceList.replaceChildren();

    (information.official_sources || []).forEach(function (source) {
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


// Display the available Global Business Mobility routes.
function displayImmigrationRoutes(routes) {
    const routesContainer = document.getElementById("immigration-routes");

    routesContainer.replaceChildren();

    if (!routes || routes.length === 0) {
        routesContainer.textContent =
            "No immigration route assessments are available.";

        return;
    }

    routes.forEach(function (route) {
        const card = document.createElement("div");

        card.className = "immigration-route-card";


        // Route heading.
        const heading = document.createElement("h4");

        heading.textContent = route.route;


        // Assessment status.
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


        // Processing time.
        const processing = document.createElement("p");

        processing.className = "route-detail";

        const processingLabel = document.createElement("strong");

        processingLabel.textContent = "Processing time: ";

        processing.append(
            processingLabel,
            document.createTextNode(
                route.processing_time || "Not available"
            )
        );


        // Maximum stay.
        const maximumStay = document.createElement("p");

        maximumStay.className = "route-detail";

        const maximumStayLabel = document.createElement("strong");

        maximumStayLabel.textContent = "Maximum stay: ";

        maximumStay.append(
            maximumStayLabel,
            document.createTextNode(
                route.maximum_stay || "Not available"
            )
        );


        // Eligibility criteria.
        const criteriaHeading = document.createElement("h5");

        criteriaHeading.textContent = "Eligibility criteria";

        const criteriaList = document.createElement("ul");

        (route.eligibility_criteria || []).forEach(function (criterion) {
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


            // Display the official source separately.
            if (criterion.source_url) {
                const source = document.createElement("div");

                source.className = "eligibility-source";

                const sourceLink = document.createElement("a");

                sourceLink.textContent = "Official GOV.UK source";
                sourceLink.href = criterion.source_url;
                sourceLink.target = "_blank";
                sourceLink.rel = "noopener noreferrer";

                source.appendChild(sourceLink);
                item.appendChild(source);
            }

            criteriaList.appendChild(item);
        });


        // Add the information to the route card.
        card.append(
            heading,
            status,
            description,
            processing,
            maximumStay,
            criteriaHeading,
            criteriaList
        );

        routesContainer.appendChild(card);
    });
}


// Switch between the dashboard tabs.
function setupTabs() {
    const tabButtons = document.querySelectorAll(".tab-button");
    const tabContents = document.querySelectorAll(".tab-content");

    tabButtons.forEach(function (button) {
        button.addEventListener("click", async function () {
            const targetTab = button.dataset.tab;

            tabButtons.forEach(function (item) {
                item.classList.remove("active");
            });

            tabContents.forEach(function (item) {
                item.classList.remove("active");
            });

            button.classList.add("active");

            document.getElementById(targetTab).classList.add("active");


            // Load immigration information when its tab is opened.
            if (targetTab === "immigration-tab" && !immigrationLoaded) {
                await loadImmigrationInformation();
            }
        });
    });
}


// Set up the dashboard once the page has loaded.
document.addEventListener("DOMContentLoaded", function () {
    setupTabs();

    document.getElementById("calculate-button").addEventListener(
        "click",
        calculateAssignmentCost
    );

    document.getElementById("load-immigration").addEventListener(
        "click",
        loadImmigrationInformation
    );

    loadAssignment();
});
