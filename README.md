# CrossBorder – International Assignment Planner

CrossBorder is a web application developed using Python and Django to help companies plan international employee assignments. It focuses on estimating relocation costs and understanding the UK immigration requirements involved in transferring an employee from Switzerland to the United Kingdom.

The application uses a two-year assignment from Zurich to London as its example.

## About the Project

The application has two main sections.

### 1. Assignment Cost Estimation

This section helps estimate the overall cost of an international assignment to the employer. It considers:

- Annual salary and bonus
- Swiss employer social security contributions
- UK income tax paid by the employer
- Employee accommodation
- Relocation allowance and moving expenses
- Temporary accommodation

The application also includes an iterative tax gross-up calculation to estimate the UK income tax liability when the employer agrees to cover the employee's tax.

### 2. UK Immigration Requirements

This section provides information about the potential work visa route for the employee and the requirements for travelling to the UK before the assignment.

It covers:

- Recommended work visa route and eligibility requirements
- Business visitor requirements
- Electronic Travel Authorisation (ETA)
- Visa application costs and processing times
- Employer sponsorship responsibilities
- Links to official UK government guidance

## Example Assignment

The application is based on the following scenario:

| Assignment detail | Value |
|---|---:|
| Home country | Switzerland |
| Home city | Zurich |
| Host country | United Kingdom |
| Host city | London |
| Assignment period | 6 April 2026 – 5 April 2028 |
| Annual salary | CHF 150,000 |
| Annual bonus | CHF 20,000 |
| Monthly housing | £3,000 |
| Relocation allowance | CHF 5,000 (Year 1 only) |
| Moving costs | £6,000 (Year 1 only) |
| Temporary accommodation | £4,000 (Year 1 only) |
| Exchange rate | £1 = CHF 1.10 |

## Technology Used

- Python
- Django
- Django REST Framework
- SQLite
- HTML5
- CSS3
- JavaScript

## Getting Started

Follow these steps to download and run the application locally.

### Requirements

- Python 3.12 or later
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/mihir182001/crossborder-international-assignment-planner.git
cd crossborder-international-assignment-planner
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

Navigate to the backend directory:

```powershell
cd backend
```

Run the database migrations:

```powershell
python manage.py migrate
```

### 5. Start the application

```powershell
python manage.py runserver
```

Open the following address in your browser:

**http://127.0.0.1:8000/api/**

The CrossBorder dashboard should now be available.

## API Endpoints

The Django backend provides the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health/` | Check whether the API is running |
| GET | `/api/assignments/` | Retrieve assignments |
| POST | `/api/assignments/` | Create a new assignment |
| GET | `/api/assignments/1/` | Retrieve assignment details |
| PUT | `/api/assignments/1/` | Update assignment details |
| DELETE | `/api/assignments/1/` | Delete an assignment |
| GET | `/api/assignments/1/cost-estimate/` | Calculate assignment costs |
| GET | `/api/immigration/` | Retrieve UK immigration information |

## Cost Estimation

The cost calculation considers the employee's salary and bonus, Swiss employer social security contributions, employer-paid UK income tax, housing and relocation expenses.

One important part of the implementation is the UK tax gross-up calculation.

When the employer pays the employee's UK income tax, that payment can itself become part of the employee's taxable income. To account for this, the application uses an iterative calculation to estimate the employer's tax liability.

For the example assignment, the estimated costs are:

| Cost component | Year 1 | Year 2 |
|---|---:|---:|
| Total employer cost | £319,659.96 | £299,759.13 |

**Estimated total employer cost over two years: £619,419.09.**

The first year has additional relocation, moving and temporary accommodation expenses, which explains the difference between the two annual costs.

## Immigration Assessment

For the example scenario, the application identifies the **Global Business Mobility – Senior or Specialist Worker** route as a potential option.

The immigration section explains the main requirements, including:

- The UK employer having the appropriate sponsor licence.
- Issuing a valid Certificate of Sponsorship.
- Meeting the eligible occupation code and salary requirements.
- Checking the employee's employment history.
- Understanding visitor and ETA requirements for preliminary business visits.
- Meeting the employer's sponsorship and record-keeping responsibilities.

It also provides estimated application costs and processing times.

The immigration information includes links to official GOV.UK resources so that users can check the latest requirements.

## Running the Tests

The project includes automated tests for the calculation logic.

From the `backend` directory, run:

```powershell
python manage.py test assignments
```

To check the Django configuration, run:

```powershell
python manage.py check
```

The current automated test suite contains two tests, both of which passed during the latest test run.

## Assumptions and Limitations

The figures produced by CrossBorder are estimates intended for initial planning. They should not be treated as formal tax, legal or immigration advice.

The example calculation uses the following assumptions:

- The Swiss parent company remains the legal employer.
- Swiss social security coverage continues, subject to confirmation of the applicable posting arrangements.
- Swiss employer AHV/IV/EO and unemployment insurance contributions are included.
- BVG, accident insurance and family allowance contributions are excluded.
- UK tax rates remain at the configured 2026/27 rates for both assignment years.
- Relocation relief and accommodation benefit calculations use simplified assumptions.

The actual tax treatment will depend on the employee's circumstances and applicable rules. Immigration eligibility will also depend on the employee's role, occupation code, salary, employment history and the UK sponsor's circumstances.

Visa fees and immigration requirements can change, so the latest official guidance should always be checked.

## Official Sources

The following government resources were used when researching the immigration requirements:

1. [Senior or Specialist Worker Visa – Eligibility](https://www.gov.uk/senior-specialist-worker-visa/eligibility)
2. [Senior or Specialist Worker Visa – Costs](https://www.gov.uk/senior-specialist-worker-visa/how-much-it-costs)
3. [Visiting the UK as a Swiss Citizen](https://www.gov.uk/guidance/visiting-the-uk-as-an-eu-eea-or-swiss-citizen)
4. [Electronic Travel Authorisation (ETA)](https://www.gov.uk/eta)
5. [Global Business Mobility Sponsor Guidance](https://www.gov.uk/government/publications/sponsor-a-global-business-mobility-worker)
6. [Immigration Skills Charge](https://www.gov.uk/uk-visa-sponsorship-employers/immigration-skills-charge)
7. [Home Office Immigration and Nationality Fees](https://www.gov.uk/government/publications/visa-regulations-revised-table/home-office-immigration-and-nationality-fees-8-october-2026)

## AI Tools Used

**ChatGPT (OpenAI)** was used during the project for research and technical assistance.

It was used to help with:

- Researching UK immigration routes, including the Global Business Mobility Senior or Specialist Worker visa.
- Understanding UK business visitor and Electronic Travel Authorisation requirements.
- Researching UK income tax rules and Swiss tax and social security considerations.
- Understanding employer sponsorship responsibilities and relocation-related tax considerations.
- Technical guidance, implementation assistance, debugging and documentation support.

Official GOV.UK resources were used to check immigration requirements, fees and guidance.

The implementation was reviewed and the application was tested during development.

