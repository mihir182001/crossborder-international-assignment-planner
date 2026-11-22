# CrossBorder â€“ International Assignment Planner

CrossBorder is a web application built with Python and Django to help companies plan international employee assignments. It focuses on the costs and UK immigration requirements involved when transferring an employee from Switzerland to the United Kingdom.

The application uses a two-year assignment from Zurich to London as its example.

## About the Project

The application has two main sections:

**1. Assignment Cost Estimation**

This section helps estimate how much an international assignment will cost the employer. It considers salary, bonus, social security contributions, UK income tax, accommodation and relocation expenses.

It also includes an iterative tax gross-up calculation to estimate the UK income tax that the employer needs to pay when covering the employee's tax liability.

**2. UK Immigration Requirements**

This section provides information about the potential work visa route for the employee, business visits before the assignment, ETA requirements, visa costs, processing times and the responsibilities of the UK employer.

## Example Assignment

The application is based on the following scenario:

| Assignment detail | Value |
|---|---:|
| Home country | Switzerland |
| Home city | Zurich |
| Host country | United Kingdom |
| Host city | London |
| Assignment period | 6 April 2026 â€“ 5 April 2028 |
| Annual salary | CHF 150,000 |
| Annual bonus | CHF 20,000 |
| Monthly housing | Â£3,000 |
| Relocation allowance | CHF 5,000 (Year 1 only) |
| Moving costs | Â£6,000 (Year 1 only) |
| Temporary accommodation | Â£4,000 (Year 1 only) |
| Exchange rate | Â£1 = CHF 1.10 |

## Technology Used

- Python
- Django
- Django REST Framework
- SQLite
- HTML, CSS and JavaScript

## Getting Started

### Requirements

- Python 3.12 or later
- pip

### 1. Clone the repository

```bash
git clone https://github.com/mihir182001/crossborder-international-assignment-planner.git
cd crossborder
```

### 2. Create and activate a virtual environment

For Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up the database

```bash
cd backend
python manage.py migrate
```

### 5. Start the application

```bash
python manage.py runserver
```

Open the following address in your browser:

http://127.0.0.1:8000/api/

## API Endpoints

The Django backend provides the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health/` | Check whether the API is running |
| GET | `/api/assignments/` | View assignments |
| POST | `/api/assignments/` | Create an assignment |
| GET | `/api/assignments/1/` | View assignment details |
| PUT | `/api/assignments/1/` | Update assignment details |
| DELETE | `/api/assignments/1/` | Delete an assignment |
| GET | `/api/assignments/1/cost-estimate/` | Calculate assignment costs |
| GET | `/api/immigration/` | Retrieve UK immigration information |

## Cost Estimation

The cost calculation takes into account the employee's salary and bonus, Swiss employer social security contributions, employer-paid UK income tax, housing and relocation expenses.

The UK tax calculation uses an iterative gross-up approach. This is important because the employer-paid tax itself forms part of the employee's taxable income.

For the example assignment, the estimated costs are:

| Cost component | Year 1 | Year 2 |
|---|---:|---:|
| Total employer cost | Â£319,659.96 | Â£299,759.13 |

**Estimated total cost over two years: Â£619,419.09.**

## Immigration Assessment

For the example scenario, the application identifies the Global Business Mobility â€“ Senior or Specialist Worker route as a potential option.

It also explains the main requirements, including:

- The UK employer having the appropriate sponsor licence.
- Issuing a valid Certificate of Sponsorship.
- Meeting the eligible occupation and salary requirements.
- Checking the employee's employment history.
- Understanding visitor and ETA requirements for preliminary business visits.
- Meeting the employer's sponsorship and record-keeping responsibilities.

The application includes links to relevant GOV.UK guidance so that users can check the latest requirements.

## Running the Tests

From the `backend` directory, run:

```bash
python manage.py test assignments
```

To check the Django configuration, run:

```bash
python manage.py check
```

## Assumptions and Limitations

The figures produced by CrossBorder are estimates intended for initial planning. They should not be treated as formal tax, legal or immigration advice.

The example calculation assumes that:

- The Swiss parent company remains the legal employer.
- Swiss social security coverage continues, subject to confirmation of the applicable posting arrangements.
- Swiss employer AHV/IV/EO and unemployment insurance contributions are included.
- BVG, accident insurance and family allowance contributions are excluded.
- UK tax rates remain at the configured 2026/27 rates for both years.
- Relocation relief and accommodation benefit calculations use simplified assumptions.

The actual tax treatment will depend on the employee's circumstances and applicable rules. Immigration eligibility will also depend on the job, occupation code, salary, employment history and sponsor.

Visa fees and immigration requirements can change, so the latest official guidance should always be checked.

## Official Sources

The following government resources were used to inform the immigration section:

- [Senior or Specialist Worker visa â€“ Eligibility](https://www.gov.uk/senior-specialist-worker-visa/eligibility)
- [Senior or Specialist Worker visa â€“ Costs](https://www.gov.uk/senior-specialist-worker-visa/how-much-it-costs)
- [Visiting the UK as a Swiss citizen](https://www.gov.uk/guidance/visiting-the-uk-as-an-eu-eea-or-swiss-citizen)
- [Electronic Travel Authorisation](https://www.gov.uk/eta)
- [Global Business Mobility sponsor guidance](https://www.gov.uk/government/publications/sponsor-a-global-business-mobility-worker)
- [Immigration Skills Charge](https://www.gov.uk/uk-visa-sponsorship-employers/immigration-skills-charge)
- [Home Office immigration and nationality fees](https://www.gov.uk/government/publications/visa-regulations-revised-table/home-office-immigration-and-nationality-fees-8-october-2026)




## AI Tools Used

**ChatGPT (OpenAI)** was used during the project for:

- Researching UK immigration routes, including the Global Business Mobility – Senior or Specialist Worker visa.
- Understanding UK business visitor and Electronic Travel Authorisation requirements.
- Researching UK income tax rules and Swiss tax and social security considerations.
- Understanding employer sponsorship responsibilities and relocation-related tax considerations.
- Technical guidance, implementation assistance, debugging and documentation support.

Official GOV.UK resources were used to check immigration requirements, fees and guidance.

The application was reviewed and tested during development.
