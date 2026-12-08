from urllib.parse import quote
from math import ceil

def create_link(page_url, text):
    """
    Create a GOV.UK clickable link for the given page URL and display text.
    """
    text = quote(text, safe='')
    return f"{page_url}#:~:text={text}"


def create_eligibility_criterion(description, official_text, page_url):
    """
    Create a dictionary representing an eligibility criterion for a UK work visa.
    """
    return {"description": description, "official_text": official_text, "source_url": page_url, "url": create_link(page_url, official_text)}

def calculate_assignment_duration(start_date, end_date):
    """
    Calculate the duration of an assignment in years.
    """
    total_days = (end_date - start_date).days
    years = total_days / 365.25
    rounded_years = round(years)

    if abs(years - rounded_years) < 0.05:
        if rounded_years == 1:
            return "1 year"
        return f"{rounded_years} years"
    return f"{years:.1f} years"

def calculate_immigration_costs(assignment):
    """
    Calculate the estimated immigration costs for a Swiss employee moving to the UK for an assignment.
    """
    total_days = (assignment.end_date - assignment.start_date).days
    if total_days <= 0:
        raise ValueError("The assignment end date must be after the start date.")

    # Actual duration of assignment
    assignment_duration_years = total_days / 365.25

    # Immigration Health Surcharge (IHS) is charged per year of assignment
    ihs_years = ceil(assignment_duration_years* 2) / 2  

    # Current senior or specialist worker visa application fee 
    if ihs_years <= 3:
        visa_fee = 819
    else:
        visa_fee = 1618

    ihs_rate_per_year = 1035
    estimated_ihs = (ihs_years * ihs_rate_per_year)

    applicant_total = visa_fee + estimated_ihs

    return{
        "assignment_duration_years": round(assignment_duration_years, 2),
        "ihs_years": ihs_years,
        "visa_fee_gbp": visa_fee,
        "ihs_rate_per_year_gbp": ihs_rate_per_year,
        "estimated_ihs_gbp": round(estimated_ihs, 2),
        "estimated_applicant_total_gbp": round(applicant_total, 2),
        "certificate_of_sponsorship_gbp": 525,
    }
   

def build_immigration_routes(assignment):
    """
    Five Business
    """
    company_relationship = assignment.company_relationship
    employment_structure = assignment.employment_structure

    senior_status = "Further imformation is required"

    if company_relationship == "existing_uk_subsidiary":
        if employment_structure == "swiss_secondment":
            senior_status = "Relevant"
        else:
            senior_status = "Requires employement structure review"
    elif company_relationship == "new_uk_branch":
        senior_status = "Check whether the UK business has started the trading"
    elif company_relationship == "unrelated_uk_organisation":
        senior_status = "Not indicated by the selected relationship"

    routes = []
    # 1. Senior or Specialist Worker
    routes.append({
        "route": "Senior or Specialist Worker",
        "status": senior_status,
        "description": (
            "For an existing senior manager or specialist employee "
            "transferring to an eligible UK business linked to their employer."
        ),
        "maximum_stay": (
            "Up to 5 years in any 6-year period below £73,900 salary, "
            "or 9 years in any 10-year period at or above £73,900."
        ),
        "processing_time": "Usually 3 weeks outside the UK or 8 weeks inside the UK.",
        "eligibility_criteria": [
            create_eligibility_criterion(
                "The UK employer must be an approved sponsor approved by the Home Office as a sponsor",
                "https://www.gov.uk/senior-specialist-worker-visa"
            ),
            create_eligibility_criterion(
                "The employee must have a valid Certificate of Sponsorship.",
                "https://www.gov.uk/senior-specialist-worker-visa/eligibility"
            ),
            create_eligibility_criterion(
                "The employee must have worked for the oversees employer for atleast 12 months unless earning GBP 73,900 or more.",
                "https://www.gov.uk/senior-specialist-worker-visa/eligibility"
            ),
            create_eligibility_criterion(
                "Salary must meet the general threshold and occupation going rate.",
                "£52,500 or the 'going rate' for your job",
                "https://www.gov.uk/senior-specialist-worker-visa/eligibility"
            )
        ],
        "official_url": (
            "https://www.gov.uk/senior-specialist-worker-visa/eligibility"
        )
    })

    # 2. UK Expansion Worker
    expansion_status = (
        "Potentially relevant - check that the UK branch has not started trading"
        if company_relationship == "new_uk_branch"
        else "Not indicated by the selected relationship"
    )

    routes.append({
        "route": "UK Expansion Worker",
        "status": expansion_status,
        "description": (
            "For a senior manager or specialist employee sent to establish "
            "a UK branch of an overseas business that has not started trading."
        ),
        "maximum_stay": "Up to 2 years.",
        "processing_time": "Usually 3 weeks outside the UK or 8 weeks inside the UK.",
        "eligibility_criteria": [
            create_eligibility_criterion(
                "The UK business must not have started trading.",
                "has not started trading in the UK yet",
                "https://www.gov.uk/uk-expansion-worker-visa"
            ),
            create_eligibility_criterion(
                "The employee must have a valid Certificate of Sponsorship.",
                "valid certificate of sponsorship",
                "https://www.gov.uk/uk-expansion-worker-visa/eligibility"
            ),
            create_eligibility_criterion(
                "The job must use an eligible occupation code.",
                "eligible occupations",
                "https://www.gov.uk/uk-expansion-worker-visa/eligibility"
            ),
            create_eligibility_criterion(
                "The salary  must be paid at least £52,500 per year or the ‘going rate’ for your job - whichever is higher"
            )
        ],
        "official_url": (
            "https://www.gov.uk/uk-expansion-worker-visa/eligibility"
        )
    })

    # 3. Graduate Trainee
    graduate_status = (
        "Conditional - requires a formal graduate training programme"
    )

    routes.append({
        "route": "Graduate Trainee",
        "status": graduate_status,
        "description": (
            "For employees taking part in a structured graduate training "
            "programme leading to a managerial or specialist role."
        ),
        "maximum_stay": "Up to 12 months.",
        "processing_time": "Usually 8 weeks inside the UK.",
        "eligibility_criteria": [
            create_eligibility_criterion(
               "Have a valid certificate of sponsorship from your employer.",
               "valid certificate of sponsorship",
               "https://www.gov.uk/graduate-trainee-visa/eligibility" 
            ),
            create_eligibility_criterion(
                "The employee must be paid at least £27,300 or 70% of the ‘going rate’ for your job - whichever is higher."
                "£27,300 or 70% of the going rate for your job",
                "https://www.gov.uk/graduate-trainee-visa/eligibility"
            ),
            create_eligibility_criterion(
                "The employee must be part of a graduate training programme.",
                "graduate training programme",
                "https://www.gov.uk/graduate-trainee-visa/eligibility"
            ),
            create_eligibility_criterion(
                "The employee must have worked overseas for the required period.",
                "worked for your sponsor outside the UK",
                "https://www.gov.uk/graduate-trainee-visa/eligibility"
            )
        ],
        "official_url": (
            "https://www.gov.uk/graduate-trainee-visa/eligibility"
        )
    })

    # 4. Service Supplier
    routes.append({
        "route": "Service Supplier",
        "status": (
            "Conditional - requires a qualifying international trade agreement"
        ),
        "description": (
            "For an overseas employee or self-employed professional "
            "providing services under a qualifying international trade agreement."
        ),
        "maximum_stay": (
            "Depends on the applicable international trade agreement."
        ),
        "processing_time": "Usually 3 weeks outside the UK or 8 weeks inside the UK.",
        "eligibility_criteria": [
            create_eligibility_criterion(
                "Have a valid certificate of sponsorship from your employer.",
                "valid certificate of sponsorship",
                "https://www.gov.uk/service-supplier-visa/eligibility"
            ),
            create_eligibility_criterion(
                "Must have worked for thier ovrrsees employer for atleast 12 months.",
                "atleast 12 months of professional experience",
                "https://www.gov.uk/service-supplier-visa/eligibility"
            ),
            create_eligibility_criterion(
                "The job must use an eligible occupation code."
                "list of eligible occupations",
                "https://www.gov.uk/service-supplier-visa/eligibility"
            ),
            create_eligibility_criterion(
                "The applicant must meet the relevant nationality, qualification and service requirements under the applicable trade agreement.",
                "eligible under the relevant international trade agreement",
                "https://www.gov.uk/service-supplier-visa/eligibility"
            )
        ],
        "official_url": (
            "https://www.gov.uk/service-supplier-visa/eligibility"
        )
    })

    # 5. Secondment Worker
    secondment_status = (
        "Conditional - requires a qualifying contract worth at least £50 million"
        if company_relationship == "unrelated_uk_organisation"
        else "Not indicated by the selected relationship"
    )

    routes.append({
        "route": "Secondment Worker",
        "status": secondment_status,
        "description": (
            "For an employee seconded to a UK organisation under a "
            "qualifying high-value contract."
        ),
        "maximum_stay": "Up to 2 years.",
        "processing_time": "Usually 3 weeks outside the UK or 3 weeks inside the UK.",
        "eligibility_criteria": [
            create_eligibility_criterion(
                "The contract must be worth at least £50 million.",
                "worth at least £50 million",
                "https://www.gov.uk/secondment-worker-visa/eligibility"
            ),
            create_eligibility_criterion(
                "The employee must have the required overseas employment history.",
                "worked for your overseas employer",
                "https://www.gov.uk/secondment-worker-visa/eligibility"
            )
        ],
        "official_url": (
            "https://www.gov.uk/secondment-worker-visa/eligibility"
        )
    })

    return routes

def get_immigration_route(assignment):
    """
    Identify the immigration route to assess based on the relationship of the company and employment structure.
    """
    company_relationship = assignment.company_relationship
    employment_structure = assignment.employment_structure

    if company_relationship == "not_specified":
        return{
            "route": None,
            "status": "Not specified",
            "reason": "The relationship between the Swiss and UK organisations is not specified."
        }

    if company_relationship == "existing_uk_subsidiary":
        if employment_structure == "swiss_secondment":
            return{
                "route": "Global Business Mobility - Senior or Specialist Worker",
                "status": "Relevant",
                "reason": "The employee is transferred from a Swiss organisation to an existing UK subsidiary."
            }

        return{
            "route": "Skilled Worker",
            "status": "Further assessment required",
            "reason": "The UK subsidiary is the legal employer and the Skilled Worker route may need to be assessed."
        }
    if company_relationship == "new_uk_branch":
        return{
            "route": None,
            "status": "Relevant",
            "reason": "The employee is transferred to a new UK branch that has not started trading."
        }
    if company_relationship == "unrelated_uk_organisation":
        return{
            "route": None,
            "status": "Requires further assessment",
            "reason": "Assess whether the arangement qualifies  under the Secondment Worker route or other applicable routes."
        }

    return{
        "route": None,
        "status" : "Further imformation is required",
        "reason": "The selected company relationship is not clearly defined"
    }


def get_immigration_information(assignment):
    """
    Return UK immigration guidance for a Swiss employee
    undertaking a two-year assignment in London.
    """
    assignment_duration = calculate_assignment_duration(assignment.start_date, assignment.end_date)
    annual_salary_gbp = (float(assignment.annual_salary_chf)/float(assignment.exchange_rate))
    immigration_routes = build_immigration_routes(assignment)
    immigration_costs = calculate_immigration_costs(assignment)
    recommended_route = get_immigration_route(assignment)

    return {
        "employee_nationality": "Swiss",
        "assignment_duration": assignment_duration,
        "immigration_routes": immigration_routes,
        "assignment_details": {
            "employment_structure": assignment.employment_structure,
            "company_relationship": assignment.company_relationship,
            "annual_salary_gbp": round(annual_salary_gbp, 2)
        },

         "recommended_work_visa": {
             "route": recommended_route["route"],
            "status": recommended_route["status"],
            "reason": recommended_route["reason"],
            "employee_salary_gbp": round(annual_salary_gbp, 2),

            "suitable_for": (
                "An existing senior manager or specialist employee transferring temporarily to an eligible UK group company."
                if recommended_route["route"] == "Global Business Mobility - Senior or Specialist Worker"
                else None
            ),

            "requirements": (
                [
                    "The UK sponsor must hold a valid sponsor licence.",
                    "The employee must receive a valid Certificate of Sponsorship.",
                    "The sponsored job must use an eligible occupation code.",
                    "The salary must meet the general threshold and the occupation's going rate.",
                    "The employee must satisfy the route's employment history requirements."
                ]
                if recommended_route["route"] == "Global Business Mobility - Senior or Specialist Worker"
                else []
            ),

            "salary_threshold_gbp": (
                52500
                if recommended_route["route"] == "Global Business Mobility - Senior or Specialist Worker"
                else None
            ),

            "salary_requirement_met": None,

            "important_note": (
                "The salary comparison is indicative. The employer must check eligible guaranteed pay and the occupation-specific going rate before confirming eligibility."
                if recommended_route["route"] == "Global Business Mobility - Senior or Specialist Worker"
                else "Route selection is preliminary. The employer must confirm the route and eligibility requirements with the UK Home Office."
            ),

            "maximum_stay": (
                "Up to 5 years in any 6-year period if salary is below £73,900, or 9 years in any 10-year period if salary is £73,900 or more, subject to visa conditions."
                if recommended_route["route"] == "Global Business Mobility - Senior or Specialist Worker"
                else None
            )
        },

        "business_visit_before_assignment": {
            "visa_required": False,
            "eta_required": True,
            "eta_fee_gbp": 20,
            "maximum_visit": "Usually up to 6 months",
            "permitted_activities": [
                "Attend business meetings.",
                "Attend conferences and trade fairs.",
                "Negotiate and sign contracts."
            ],
            "restrictions": [
                "Cannot take employment with a UK company as a visitor.",
                "Cannot undertake the two-year assignment as a visitor.",
                "Cannot use frequent or successive visits to live in the UK."
            ]
        },

        "passport_requirements": {
            "document": "Valid Swiss passport",
            "guidance": (
                "The employee should apply using the passport they intend "
                "to travel with and ensure it remains valid for the planned trip."
            )
        },

        "application_costs": {
            "work_visa_application_outside_uk_gbp": immigration_costs["visa_fee_gbp"],
            "immigration_health_surcharge_per_year_gbp": immigration_costs["ihs_rate_per_year_gbp"],
            "assignment_duration_years": immigration_costs["assignment_duration_years"],
            "ihs_years": immigration_costs["ihs_years"],
            "estimated_ihs_gbp": immigration_costs["estimated_ihs_gbp"],
            "estimated_applicant_total_gbp": immigration_costs["estimated_applicant_total_gbp"],
            "certificate_of_sponsorship_gbp": immigration_costs["certificate_of_sponsorship_gbp"],
            "additional_employer_costs": [
                "Sponsor licence fee, if the UK company does not already hold a licence.",
                "Immigration Skills Charge, where applicable.",
                "Legal or immigration adviser fees, if used."
            ],
            "note": (
                "These are indicative costs based on the Senior or Specialist Worker route. "
                "Actual fees depend on the immigration route and visa duration."
            )
        },

        "processing_time": {
            "outside_uk": "Usually 3 weeks after identity and documents are provided.",
            "inside_uk": "Usually 8 weeks after identity and documents are provided."
        },

        "employer_obligations": [
            "Obtain a UK sponsor licence if the company does not already have one.",
            "Assign a valid Certificate of Sponsorship.",
            "Check and record the employee's right to work.",
            "Maintain required employee and sponsorship records.",
            "Report relevant changes to the Home Office.",
            "Pay the required Certificate of Sponsorship fee.",
            "Pay the Immigration Skills Charge where applicable."
        ],

        "official_sources": [
            {
                "title": "Senior or Specialist Worker visa - Eligibility",
                "url": "https://www.gov.uk/senior-specialist-worker-visa/eligibility"
            },
            {
                "title": "Senior or Specialist Worker visa - Costs",
                "url": "https://www.gov.uk/senior-specialist-worker-visa/how-much-it-costs"
            },
            {
                "title": "Senior or Specialist Worker visa - Overview",
                "url": "https://www.gov.uk/senior-specialist-worker-visa"
            },
            {
                "title": "Visiting the UK as a Swiss citizen",
                "url": "https://www.gov.uk/guidance/visiting-the-uk-as-an-eu-eea-or-swiss-citizen"
            },
            {
                "title": "UK ETA requirements and fees",
                "url": "https://www.gov.uk/eta"
            },
            {
                "title": "Global Business Mobility sponsor guidance",
                "url": "https://www.gov.uk/government/publications/sponsor-a-global-business-mobility-worker"
            }
        ]
    }