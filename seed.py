"""
seed.py — Populate MongoDB with sample resumes for testing.
Run: python seed.py
"""

import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db = client[os.getenv("MONGO_DB", "resume_filter")]

RESUMES = [
    {
        "candidate_name": "Alice Chen",
        "email": "alice.chen@email.com",
        "content": """
Alice Chen | alice.chen@email.com | San Francisco, CA

SUMMARY
Senior Software Engineer with 7 years of experience in Python, distributed systems, and data engineering.
Strong background in building scalable ETL pipelines and REST APIs.

SKILLS
Python, FastAPI, Django, Apache Spark, PySpark, Kafka, PostgreSQL, MongoDB, Redis,
Docker, Kubernetes, AWS (S3, EC2, Lambda), Git, CI/CD

EXPERIENCE
Senior Data Engineer — Stripe (2020–present)
- Built real-time fraud detection pipelines processing 2M+ events/day using PySpark and Kafka
- Reduced pipeline latency by 40% through Spark query optimization
- Led migration of legacy ETL jobs to cloud-native architecture on AWS

Software Engineer — Airbnb (2017–2020)
- Developed internal data platform APIs used by 200+ data scientists
- Implemented A/B testing infrastructure with statistical significance tracking

EDUCATION
B.S. Computer Science — UC Berkeley (2017)
        """,
    },
    {
        "candidate_name": "Bob Martinez",
        "email": "bob.m@email.com",
        "content": """
Bob Martinez | bob.m@email.com | Austin, TX

SUMMARY
Full-stack developer with 4 years of experience. Primarily focused on React and Node.js.
Some exposure to Python scripting and SQL databases.

SKILLS
JavaScript, TypeScript, React, Next.js, Node.js, Express, PostgreSQL,
HTML/CSS, Tailwind, Git, Figma

EXPERIENCE
Frontend Engineer — Shopify (2021–present)
- Built merchant dashboard components used by 10k+ sellers
- Improved page load time by 30% via code splitting and lazy loading

Junior Developer — Local Agency (2020–2021)
- Built WordPress and React websites for small businesses

EDUCATION
B.S. Information Technology — UT Austin (2020)
        """,
    },
    {
        "candidate_name": "Carol Okafor",
        "email": "carol.okafor@email.com",
        "content": """
Carol Okafor | carol.okafor@email.com | New York, NY

SUMMARY
Data Scientist with 5 years of experience in ML modeling, NLP, and big data processing.
Expert in Python data stack and distributed computing.

SKILLS
Python, Spark, PySpark, scikit-learn, TensorFlow, PyTorch, Pandas, NumPy,
SQL, MongoDB, Snowflake, Airflow, MLflow, Docker, GCP

EXPERIENCE
Lead Data Scientist — Goldman Sachs (2021–present)
- Trained NLP models on SEC filings corpus using PySpark for distributed preprocessing
- Built ML pipelines on GCP processing 500GB+ datasets daily
- Mentored 3 junior data scientists

Data Scientist — Nielsen (2019–2021)
- Developed audience segmentation models improving ad targeting by 22%
- Built Spark batch jobs for large-scale behavioral data aggregation

EDUCATION
M.S. Data Science — Columbia University (2019)
B.S. Mathematics — University of Lagos (2017)
        """,
    },
    {
        "candidate_name": "David Kim",
        "email": "d.kim@email.com",
        "content": """
David Kim | d.kim@email.com | Seattle, WA

SUMMARY
DevOps / Platform Engineer with 6 years of experience. Expert in Kubernetes, CI/CD, and infrastructure automation.
Moderate Python scripting ability, no data engineering background.

SKILLS
Kubernetes, Helm, Terraform, Ansible, Docker, Jenkins, GitHub Actions,
Python (scripting), Bash, Linux, AWS, GCP, Prometheus, Grafana

EXPERIENCE
Platform Engineer — Amazon (2020–present)
- Managed Kubernetes clusters serving 50+ microservices
- Built self-service deployment platform reducing release time by 60%

DevOps Engineer — Expedia (2018–2020)
- Implemented GitOps workflows and infrastructure-as-code practices
- Reduced cloud spend 25% via right-sizing and spot instance adoption

EDUCATION
B.S. Computer Engineering — University of Washington (2018)
        """,
    },
    {
        "candidate_name": "Eva Rossi",
        "email": "eva.rossi@email.com",
        "content": """
Eva Rossi | eva.rossi@email.com | Chicago, IL

SUMMARY
Backend Engineer specializing in Python microservices and database design.
3 years of experience with MongoDB, REST APIs, and cloud deployment.
Beginner-level PySpark experience from personal projects.

SKILLS
Python, FastAPI, Flask, MongoDB, PostgreSQL, Redis, Docker,
AWS, PySpark (basic), RabbitMQ, Git

EXPERIENCE
Backend Engineer — Grubhub (2022–present)
- Built order management microservices in FastAPI handling 100k+ daily orders
- Designed MongoDB schemas for high-write-throughput workloads
- Integrated async task queues using RabbitMQ

Junior Backend Developer — Startup (2021–2022)
- Developed REST APIs for e-commerce platform in Flask + PostgreSQL

EDUCATION
B.S. Computer Science — DePaul University (2021)
        """,
    },
    {
        "candidate_name": "Frank Liu",
        "email": "frank.liu@email.com",
        "content": """
Frank Liu | frank.liu@email.com | Boston, MA

SUMMARY
Software engineer fresh out of bootcamp with 1 year of professional experience.
Motivated learner with exposure to Python basics and web development.

SKILLS
Python (beginner), JavaScript, HTML, CSS, React (basic), MySQL, Git

EXPERIENCE
Junior Developer — Web Agency (2023–present)
- Assisted in building client websites using React and WordPress
- Fixed bugs in Python Django applications

EDUCATION
Software Development Bootcamp — General Assembly (2023)
B.A. Communications — Boston University (2022)
        """,
    },
    {
        "candidate_name": "Grace Patel",
        "email": "grace.patel@email.com",
        "content": """
Grace Patel | grace.patel@email.com | Denver, CO

SUMMARY
Senior Data Engineer with 8 years of experience architecting large-scale data platforms.
Deep expertise in Spark, Python, and NoSQL databases including MongoDB.
Proven track record delivering data products for Fortune 500 companies.

SKILLS
Apache Spark, PySpark, Python, Scala, MongoDB, Cassandra, Kafka, Flink,
Hadoop, Hive, Delta Lake, AWS Glue, Databricks, Terraform, Docker, Airflow

EXPERIENCE
Principal Data Engineer — Walmart Labs (2019–present)
- Architected real-time inventory data platform using Spark Streaming and Kafka
- Migrated 10TB MongoDB cluster to multi-region setup with zero downtime
- Led team of 5 engineers; drove 3x throughput improvement on core ETL pipelines

Senior Data Engineer — Capital One (2016–2019)
- Built credit risk scoring pipeline using PySpark processing 50M+ records nightly
- Designed MongoDB aggregation pipelines replacing slow SQL queries (10x faster)

EDUCATION
M.S. Computer Science — Georgia Tech (2016)
B.Tech Computer Science — IIT Bombay (2014)
        """,
    },
    {
        "candidate_name": "Henry Walsh",
        "email": "h.walsh@email.com",
        "content": """
Henry Walsh | h.walsh@email.com | Miami, FL

SUMMARY
Project Manager with PMP certification. Strong communication and organizational skills.
Non-technical background, transitioned from management consulting.

SKILLS
Project Management, Agile/Scrum, JIRA, Confluence, Excel, PowerPoint,
Stakeholder Management, Risk Assessment, Budget Planning

EXPERIENCE
Senior Project Manager — Deloitte (2018–present)
- Managed $5M+ software implementation projects for financial clients
- Coordinated cross-functional teams of 20+ members across 3 time zones

Management Consultant — McKinsey (2015–2018)
- Delivered operational improvement strategies for manufacturing clients

EDUCATION
MBA — Wharton School (2015)
B.S. Business — NYU (2013)
        """,
    },
]


def seed():
    db.resumes.drop()
    result = db.resumes.insert_many(RESUMES)
    print(f"✅ Inserted {len(result.inserted_ids)} resumes into '{db.name}.resumes'")


if __name__ == "__main__":
    seed()
