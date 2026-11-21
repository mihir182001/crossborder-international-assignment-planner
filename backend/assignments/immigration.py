
def get_immigration_information():
    """
    Return UK immigration guidance for a Swiss employee
    undertaking a two-year assignment in London.
    """

    return {
        "employee_nationality": "Swiss",
        "assignment_duration": "2 years",

        "recommended_work_visa": {
            "route": "Global Business Mobility - Senior or Specialist Worker",
            "suitable_for": (
                "An existing senior manager or specialist employee "
                "transferring temporarily to an eligible UK group company."
            ),
            "requirements": [
                "The UK sponsor must hold a valid sponsor licence.",
                "The employee must receive a valid Certificate of Sponsorship.",
                "The sponsored job must use an eligible occupation code.",
                "The salary must meet the general threshold and the occupation's going rate.",
                "The employee must satisfy the route's employment history requirements."
            ],
            "salary_threshold_gbp": 52500,
            "employee_salary_gbp": 154545.45,
            "salary_requirement_met": True,
            "important_note": (
                "The salary comparison is indicative. The employer must "
                "check eligible guaranteed pay and the occupation-specific "
                "going rate before confirming eligibility."
            ),
            "maximum_stay": (
                "Up to 5 years in any 6-year period if salary is below "
                "£73,900, or 9 years in any 10-year period if salary is "
                "£73,900 or more, subject to visa conditions."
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
            "work_visa_application_outside_uk_gbp": 819,
            "immigration_health_surcharge_per_year_gbp": 1035,
            "assignment_duration_years": 2,
            "estimated_health_surcharge_gbp": 2070,
            "estimated_applicant_total_gbp": 2889,
            "certificate_of_sponsorship_gbp": 525,
            "additional_employer_costs": [
                "Sponsor licence fee, if the UK company does not already hold a licence.",
                "Immigration Skills Charge, where applicable.",
                "Legal or immigration adviser fees, if used."
            ],
            "note": (
                "Fees are indicative published amounts and should be "
                "checked again when the application is submitted."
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
