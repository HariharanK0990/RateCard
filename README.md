# Rate Card Management System

A CRM system for managing price catalogs (Rate Cards) with approval workflows, version control, and audit trails. Built with a serverless AWS Lambda backend and React frontend.

## Features

- **Dual Pricing Models**: Per Asset (flat/tiered + surge pricing) and Per Seat (role-based)
- **Approval Workflows**: Draft → Pending Approval → Approved/Rejected status flow
- **Version Control**: Full versioning with history tracking
- **Role-Based Access Control (RBAC)**:
  - CRM: Create & edit rate cards
  - CCO/Sales Lead: Approve rate cards
  - BU Head/Finance: View-only access
  - PM/TL: No access
- **Audit Trails**: Track who created, modified, submitted, and approved each version

## Screenshots

### Rate Card List
![Rate Card List](screenshots/list.png)

### Create Rate Card
![Create Rate Card](screenshots/create.png)

### Rate Card Details
![Rate Card Details](screenshots/details.png)

### Version History
![Version History](screenshots/history.png)

### Approval Workflow
![Approval Workflow](screenshots/approval.png)

## Tech Stack

### Backend

- **Runtime**: Python 3.14 (AWS Lambda)
- **Framework**: AWS SAM (Serverless Application Model)
- **Database**: PostgreSQL (AWS RDS)
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic
- **Validation**: Pydantic

### Frontend

- **Framework**: React 19 + TypeScript
- **Build Tool**: Vite
- **Routing**: TanStack Router
- **State Management**: TanStack React Query
- **Forms**: React Hook Form + Zod
- **UI**: Shadcn + Tailwind CSS

## Project Structure

```
RateCard/
├── lambda-backend/
│   ├── functions/           # Lambda handlers
│   │   ├── auth/           # Authentication endpoints
│   │   ├── health/         # Health check
│   │   └── rate_cards/     # Rate card CRUD operations
│   ├── layers/common/      # Shared code layer
│   │   └── python/common/
│   │       ├── models/     # SQLAlchemy ORM models
│   │       ├── schemas/    # Pydantic validation schemas
│   │       ├── database.py # Database connection
│   │       └── response.py # API response helpers
│   ├── alembic/            # Database migrations
│   ├── tests/              # Unit & integration tests
│   └── template.yaml       # AWS SAM template
│
├── frontend/
│   └── src/
│       ├── components/     # React components
│       │   ├── layout/     # App layout
│       │   ├── rate-card/  # Rate card features
│       │   └── ui/         # Radix UI components
│       ├── hooks/          # Custom React hooks
│       ├── routes/         # TanStack Router routes
│       ├── types/          # TypeScript interfaces
│       └── lib/            # Utilities (axios config)
│
└── CLAUDE.md               # Project documentation
```

## Prerequisites

- Python 3.14+
- Node.js 18+
- AWS CLI configured
- AWS SAM CLI
- PostgreSQL database

## Getting Started

### Backend Setup

1. Navigate to the backend directory:

   ```bash
   cd lambda-backend
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   # or
   .venv\Scripts\activate     # Windows
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   pip install -r layers/common/requirements.txt
   ```

4. Set up environment variables:

   ```bash
   export DATABASE_URL="postgresql://user:password@host:5432/dbname?sslmode=require"
   ```

5. Run database migrations:

   ```bash
   alembic upgrade head
   ```

6. Start local development:
   ```bash
   sam build
   sam local start-api
   ```

### Frontend Setup

1. Navigate to the frontend directory:

   ```bash
   cd frontend
   ```

2. Install dependencies:

   ```bash
   npm install
   ```

3. Start the development server:

   ```bash
   npm run dev
   ```

4. Open [http://localhost:5173](http://localhost:5173) in your browser.

## API Endpoints

| Method | Endpoint                          | Description                |
| ------ | --------------------------------- | -------------------------- |
| POST   | `/auth/login`                     | User login                 |
| GET    | `/users`                          | List all users             |
| GET    | `/health`                         | Health check               |
| GET    | `/rate-cards`                     | List rate cards            |
| POST   | `/rate-cards`                     | Create rate card           |
| GET    | `/rate-cards/{id}`                | Get rate card details      |
| GET    | `/rate-cards/{id}/versions`       | Get version history        |
| POST   | `/rate-cards/{id}/draft`          | Create draft from approved |
| PUT    | `/rate-cards/version/{id}`        | Update draft               |
| PUT    | `/rate-cards/version/{id}/status` | Change status              |

## Environment Variables

### Backend

| Variable       | Description                  | Required |
| -------------- | ---------------------------- | -------- |
| `DATABASE_URL` | PostgreSQL connection string | Yes      |
| `DEBUG`        | Enable SQL query logging     | No       |

### Frontend

Configure the API base URL in `src/lib/axios.ts`.

## Testing

```bash
# Run unit tests
cd lambda-backend
python -m pytest tests/unit -v

# Run integration tests (requires deployed stack)
AWS_SAM_STACK_NAME="your-stack-name" python -m pytest tests/integration -v
```

## Deployment

Deploy to AWS using SAM CLI:

```bash
cd lambda-backend
sam build
sam deploy --guided
```

## Business Rules

- **Unique Names**: Catalog names must be unique
- **Mandatory Fields**: Name, Currency, HSN/SAC Code
- **Version Workflow**: Editing an approved rate card creates a new version; the previous version becomes inactive
- **Code Types**: HSN for goods, SAC for services

## License

[MIT](LICENSE)
