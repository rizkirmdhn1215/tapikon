# pH Titration CNN Web Application

**Implementasi Convolutional Neural Network (CNN) pada Aplikasi Web untuk Estimasi Nilai pH dan Deteksi Titik Akhir Titrasi Asam Basa Berdasarkan Perubahan Warna Indikator**

Research-grade web application for SMA Negeri 5 Payakumbuh chemistry laboratory titration analysis.

## Architecture

```
┌─────────────┐     REST API      ┌─────────────┐     Prisma      ┌────────────┐
│  Next.js 15 │ ◄──────────────► │   FastAPI   │ ◄─────────────► │ PostgreSQL │
│  Frontend   │                   │   Backend   │                 │            │
└─────────────┘                   └──────┬──────┘                 └────────────┘
                                         │
                    ┌────────────────────┼────────────────────┐
                    ▼                    ▼                    ▼
              OpenCV Pipeline      TensorFlow/Keras     Scikit-Learn
              (Preprocessing)      (CNN + Hybrid)       (Random Forest)
```

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | Next.js 15, TypeScript, TailwindCSS, Shadcn UI, React Query |
| Backend | FastAPI, Python 3.12 |
| Database | PostgreSQL |
| ORM | Prisma |
| ML | TensorFlow, Keras, OpenCV, Scikit-Learn |
| Container | Docker, Docker Compose |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (local development)
- Python 3.12+ (local development)

### Docker (Recommended)

```bash
cp .env.example .env
docker compose up -d --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Local Development

**Database & Prisma:**

```bash
cd prisma
npm install
npx prisma migrate dev
npx prisma generate
```

**Backend:**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
prisma generate --schema=../prisma/schema.prisma
uvicorn app.main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## ML Models

| Model | Input | Algorithm | Purpose |
|-------|-------|-----------|---------|
| Model 1 | RGB + HSV + LAB features | Random Forest Regressor | Baseline |
| Model 2 | 224×224 RGB image | CNN (Conv→Dense) | Main thesis model |
| Model 3 | CNN features + color features | Hybrid | Comparison |

## Project Structure

```
pikon/
├── backend/          # FastAPI application
├── frontend/         # Next.js application
├── prisma/           # Database schema & migrations
├── docs/             # API, deployment, UML
└── docker-compose.yml
```

## Documentation

- [REST API Documentation](docs/API.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [UML Diagrams](docs/UML.md)
- [Dataset Schema](docs/DATASET_SCHEMA.md)
- [Evaluation Workflow](docs/EVALUATION.md)

## Research Context

Developed for undergraduate thesis research at SMA Negeri 5 Payakumbuh to provide objective pH estimation and titration endpoint detection from smartphone-captured indicator color images.

## License

Academic research use — SMA Negeri 5 Payakumbuh.
