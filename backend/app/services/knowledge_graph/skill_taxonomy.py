
SKILL_TAXONOMY = {

    "Programming": {
        "Python": [
            "Variables", "Data Types", "Functions", "OOP",
            "Exception Handling", "File Handling", "Modules",
            "Decorators", "Generators", "Type Hints"
        ],
        "Java": [
            "OOP", "Collections", "Exception Handling",
            "Multithreading", "JDBC", "Spring Boot"
        ],
        "JavaScript": [
            "ES6", "DOM", "Async Programming",
            "Promises", "Fetch API", "TypeScript"
        ],
        "C": ["Pointers", "Memory Management", "Data Structures"],
        "C++": ["OOP", "STL", "Memory Management", "Templates"],
        "SQL": [
            "Queries", "Joins", "Subqueries", "Database Design",
            "Aggregations", "Window Functions"
        ],
        "Git": ["Version Control", "Commits", "Branches", "Merging"],
        "GitHub": ["Repositories", "Pull Requests", "Issues", "GitHub Actions"]
    },

    "Artificial Intelligence": {
        "Artificial Intelligence": ["AI Fundamentals", "AI Applications", "Intelligent Agents"],
        "Machine Learning": [
            "Supervised Learning", "Unsupervised Learning",
            "Model Evaluation", "Feature Engineering", "Scikit-learn"
        ],
        "Deep Learning": [
    "Neural Networks",
    "CNN",
    "RNN",
    "Transformers",
    "TensorFlow",
    "PyTorch"
],
"PyTorch": [
    "Tensors",
    "Autograd",
    "Neural Network Modules",
    "Model Training"
],
"TensorFlow": [
    "Tensors",
    "Keras",
    "Model Training",
    "Model Deployment"
],
        "Natural Language Processing": [
            "Text Processing", "Tokenization", "Sentiment Analysis",
            "Language Models", "spaCy", "NLTK"
        ],
        "Computer Vision": [
            "Image Classification", "Object Detection",
            "Image Segmentation", "OpenCV"
        ],
        "Generative AI": [
            "Large Language Models", "Prompt Engineering",
            "Retrieval Augmented Generation", "Vector Databases",
            "AI Agents", "Fine Tuning"
        ],
        "MLOps": [
            "Model Deployment", "Model Monitoring",
            "ML Pipelines", "Experiment Tracking"
        ]
    },

    "Data Science": {
        "NumPy": ["Arrays", "Array Operations", "Linear Algebra"],
        "Pandas": ["DataFrames", "Data Wrangling", "Data Manipulation"],
        "Data Analysis": [
            "Data Cleaning", "Exploratory Data Analysis",
            "Statistical Analysis", "Data Interpretation"
        ],
        "Data Visualization": ["Matplotlib", "Seaborn", "Plotly"],
        "Statistics": [
            "Probability", "Hypothesis Testing",
            "Regression Analysis", "Descriptive Statistics"
        ],
        "Linear Algebra": [
    "Vectors",
    "Matrices",
    "Matrix Operations",
    "Eigenvalues",
    "Eigenvectors"
],
        "Apache Spark": ["RDD", "Spark SQL", "Data Processing"],
        "ETL": ["Data Extraction", "Data Transformation", "Data Loading"],
        "Business Intelligence": [
            "Power BI", "Tableau", "Dashboards", "KPI Reporting"
        ]
    },

    "Web Development": {
        "HTML": ["Elements", "Forms", "Semantic HTML"],
        "CSS": ["Flexbox", "Grid", "Responsive Design"],
        "React": ["Components", "Props", "Hooks", "State Management"],
        "FastAPI": ["REST APIs", "Routing", "Request Validation"],
        "Node.js": ["Event Loop", "Express.js", "Middleware"],
        "Angular": ["Components", "Services", "Routing"],
        "Next.js": ["Server Components", "Routing", "Rendering"],
        "Django": ["Models", "Views", "Templates", "ORM"]
    },

    "Databases": {
        "PostgreSQL": ["Tables", "Joins", "Indexes", "Database Design"],
        "MySQL": ["Queries", "Joins", "Indexes"],
        "MongoDB": ["Documents", "Collections", "Aggregation"],
        "Redis": ["Caching", "Key Value Storage", "Data Structures"],
        "Vector Databases": ["Embeddings", "Similarity Search", "Indexing"]
    },

    "Cloud and DevOps": {
        "AWS": ["EC2", "S3", "Lambda", "IAM"],
        "Microsoft Azure": ["Azure Functions", "Azure Storage", "Azure AI"],
        "Google Cloud": ["Compute Engine", "Cloud Storage", "BigQuery"],
        "Docker": ["Containers", "Images", "Docker Compose"],
        "Kubernetes": ["Pods", "Deployments", "Services"],
        "CI/CD": ["Continuous Integration", "Continuous Deployment"],
        "Linux": ["Shell Scripting", "File Permissions", "Process Management"]
    },

    "Cybersecurity and Networking": {
        "Cybersecurity": [
            "Network Security", "Encryption",
            "Authentication", "Vulnerability Assessment"
        ],
        "Networking": ["TCP/IP", "DNS", "HTTP", "Routing"],
        "Ethical Hacking": ["Penetration Testing", "Security Auditing"]
    },

    "Robotics and IoT": {
        "Internet of Things": ["Sensors", "MQTT", "IoT Protocols"],
        "Robotics": ["Robot Kinematics", "Motion Planning", "ROS"],
        "Embedded Systems": ["Microcontrollers", "Arduino", "ESP32"]
    },

    "Soft Skills": {
        "Communication": [
            "Written Communication", "Verbal Communication",
            "Active Listening"
        ],
        "Public Speaking": [
            "Presentation Skills", "Speech Delivery", "Audience Engagement"
        ],
        "Problem Solving": ["Critical Thinking", "Analytical Thinking"],
        "Teamwork": ["Collaboration", "Conflict Resolution"],
        "Leadership": ["Decision Making", "Team Management"]
    },

    "Languages": {
        "English": ["Reading", "Writing", "Speaking", "Listening"]
    }
}


CAREER_ROLES = {

    # Original six careers — preserved

    "Python Developer": {
        "Python": "Advanced",
        "SQL": "Intermediate",
        "Git": "Intermediate",
        "GitHub": "Intermediate"
    },

    "Data Analyst": {
        "Python": "Intermediate",
        "SQL": "Advanced",
        "Pandas": "Intermediate",
        "NumPy": "Intermediate",
        "Data Analysis": "Advanced",
        "Data Visualization": "Intermediate",
        "PostgreSQL": "Intermediate"
    },

    "Machine Learning Engineer": {
        "Python": "Advanced",
        "SQL": "Intermediate",
        "Machine Learning": "Advanced",
        "Deep Learning": "Intermediate",
        "NumPy": "Intermediate",
        "Pandas": "Intermediate",
        "PostgreSQL": "Intermediate"
    },

    "AI Engineer": {
        "Python": "Advanced",
        "Artificial Intelligence": "Intermediate",
        "Machine Learning": "Intermediate",
        "Deep Learning": "Intermediate",
      "Natural Language Processing": "Intermediate",
        "FastAPI": "Intermediate"
    },

    "Frontend Developer": {
        "HTML": "Intermediate",
        "CSS": "Advanced",
        "JavaScript": "Advanced",
        "React": "Advanced",
        "Git": "Intermediate",
        "GitHub": "Intermediate"
    },

    "Backend Developer": {
        "Python": "Advanced",
        "SQL": "Advanced",
        "FastAPI": "Advanced",
        "Git": "Intermediate",
        "GitHub": "Intermediate",
        "PostgreSQL": "Advanced"
    },

    # AI and Machine Learning careers

    "NLP Engineer": {
        "Python": "Advanced",
        "Natural Language Processing": "Advanced",
        "Machine Learning": "Advanced",
        "Deep Learning": "Intermediate",
        "SQL": "Intermediate"
    },

    "Computer Vision Engineer": {
        "Python": "Advanced",
        "Computer Vision": "Advanced",
        "Deep Learning": "Advanced",
        "Machine Learning": "Intermediate",
        "NumPy": "Intermediate"
    },

    "Deep Learning Engineer": {
        "Python": "Advanced",
        "Deep Learning": "Advanced",
        "Machine Learning": "Advanced",
        "PyTorch": "Intermediate",
        "TensorFlow": "Intermediate"
    },

    "Generative AI Engineer": {
        "Python": "Advanced",
        "Generative AI": "Advanced",
        "Natural Language Processing": "Advanced",
        "Machine Learning": "Intermediate",
        "Vector Databases": "Intermediate",
        "FastAPI": "Intermediate"
    },

    "MLOps Engineer": {
        "Python": "Advanced",
        "MLOps": "Advanced",
        "Machine Learning": "Advanced",
        "Docker": "Intermediate",
        "Kubernetes": "Intermediate",
        "CI/CD": "Intermediate"
    },

    # Data careers

    "Data Scientist": {
        "Python": "Advanced",
        "Statistics": "Advanced",
        "Machine Learning": "Advanced",
        "Pandas": "Advanced",
        "NumPy": "Advanced",
        "SQL": "Intermediate",
        "Data Visualization": "Intermediate"
    },

    "Business Intelligence Analyst": {
        "SQL": "Advanced",
        "Business Intelligence": "Advanced",
        "Data Analysis": "Advanced",
        "Data Visualization": "Advanced",
        "Statistics": "Intermediate"
    },

    "Data Engineer": {
        "Python": "Advanced",
        "SQL": "Advanced",
        "Apache Spark": "Intermediate",
        "ETL": "Advanced",
        "PostgreSQL": "Advanced",
        "Docker": "Intermediate"
    },

    "Data Architect": {
        "SQL": "Advanced",
        "PostgreSQL": "Advanced",
        "Data Analysis": "Intermediate",
        "Apache Spark": "Intermediate",
        "AWS": "Intermediate"
    },

    "Analytics Engineer": {
        "SQL": "Advanced",
        "Python": "Intermediate",
        "ETL": "Advanced",
        "Data Analysis": "Advanced",
        "PostgreSQL": "Advanced",
        "Business Intelligence": "Intermediate"
    },

    # Software careers

    "Java Developer": {
        "Java": "Advanced",
        "SQL": "Intermediate",
        "Git": "Intermediate",
        "GitHub": "Intermediate"
    },

    "Full Stack Developer": {
        "HTML": "Advanced",
        "CSS": "Advanced",
        "JavaScript": "Advanced",
        "React": "Advanced",
        "Node.js": "Intermediate",
        "SQL": "Intermediate",
        "Git": "Intermediate"
    },

    "Software Engineer": {
        "Python": "Advanced",
        "Java": "Intermediate",
        "Data Analysis": "Intermediate",
        "Git": "Advanced",
        "GitHub": "Advanced",
        "SQL": "Intermediate"
    },

    "API Developer": {
        "Python": "Advanced",
        "FastAPI": "Advanced",
        "SQL": "Advanced",
        "PostgreSQL": "Advanced",
        "Git": "Intermediate"
    },

    "Cloud Backend Engineer": {
        "Python": "Advanced",
        "FastAPI": "Advanced",
        "AWS": "Intermediate",
        "Docker": "Intermediate",
        "PostgreSQL": "Advanced",
        "CI/CD": "Intermediate"
    },

    # Cloud and infrastructure careers

    "Cloud Engineer": {
        "AWS": "Advanced",
        "Microsoft Azure": "Intermediate",
        "Linux": "Advanced",
        "Networking": "Intermediate",
        "Docker": "Intermediate"
    },

    "DevOps Engineer": {
        "Linux": "Advanced",
        "Docker": "Advanced",
        "Kubernetes": "Intermediate",
        "CI/CD": "Advanced",
        "AWS": "Intermediate",
        "Git": "Advanced"
    },

    "Site Reliability Engineer": {
        "Linux": "Advanced",
        "Networking": "Advanced",
        "Docker": "Intermediate",
        "Kubernetes": "Advanced",
        "Python": "Intermediate",
        "AWS": "Intermediate"
    },

    "Cybersecurity Analyst": {
        "Cybersecurity": "Advanced",
        "Networking": "Advanced",
        "Linux": "Intermediate",
        "Ethical Hacking": "Intermediate"
    },

    "Database Administrator": {
        "SQL": "Advanced",
        "PostgreSQL": "Advanced",
        "MySQL": "Advanced",
        "Redis": "Intermediate",
        "Linux": "Intermediate"
    },

    # Emerging technology careers

    "Robotics Software Engineer": {
        "Python": "Advanced",
        "C++": "Advanced",
        "Robotics": "Advanced",
        "Computer Vision": "Intermediate",
        "Linux": "Intermediate"
    },

    "IoT Developer": {
        "C": "Advanced",
        "Python": "Intermediate",
        "Internet of Things": "Advanced",
        "Embedded Systems": "Advanced",
        "Networking": "Intermediate"
    },

    "Embedded Systems Engineer": {
        "C": "Advanced",
        "C++": "Advanced",
        "Embedded Systems": "Advanced",
        "Linux": "Intermediate"
    },

    "AI Research Engineer": {
        "Python": "Advanced",
        "Artificial Intelligence": "Advanced",
        "Machine Learning": "Advanced",
        "Deep Learning": "Advanced",
        "Statistics": "Advanced"
    },

    "Quantum Computing Researcher": {
        "Python": "Advanced",
        "Linear Algebra": "Advanced",
        "Statistics": "Advanced",
        "C++": "Intermediate"
    }
}

# ============================================================
# CAREER-SKILL RELATIONSHIP METADATA
# ============================================================

RELATIONSHIP_TYPES = {
    "REQUIRED_FOR",
    "PREFERRED_FOR",
    "OPTIONAL_FOR"
}

RELATIONSHIP_CONFIDENCE_LEVELS = {
    "low",
    "medium",
    "high"
}

# Existing CAREER_ROLES entries are preserved as legacy labels.
# They are not independently industry-verified.
#
# Do not treat an absent relationship as a negative label.
# Add preferred/optional relationships only after review.


# Relationship metadata for career-skill connections.
# Existing CAREER_ROLES requirements remain unchanged.

CAREER_SKILL_RELATIONSHIPS = {
    role: {
        skill: {
            "relationship": "REQUIRED_FOR",
            "proficiency": proficiency,
            "confidence": 0.50,
            "confidence_level": "medium",
            "source": "legacy_curated_taxonomy",
            "verified": False
        }
        for skill, proficiency in requirements.items()
    }
    for role, requirements in CAREER_ROLES.items()
}


def set_skill_relationship(
    role,
    skill,
    relationship,
    confidence,
    source,
    verified=False
):
    """Update relationship metadata for an existing career-skill pair."""

    if role not in CAREER_SKILL_RELATIONSHIPS:
        raise ValueError(f"Unknown career role: {role}")

    if skill not in CAREER_SKILL_RELATIONSHIPS[role]:
        raise ValueError(
            f"Skill '{skill}' is not mapped to career role '{role}'."
        )

    if relationship not in RELATIONSHIP_TYPES:
        raise ValueError(f"Invalid relationship type: {relationship}")

    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
        raise ValueError("Confidence must be a number between 0 and 1.")

    if not 0 <= confidence <= 1:
        raise ValueError("Confidence must be between 0 and 1.")

    if not isinstance(source, str) or not source.strip():
        raise ValueError("Source must be a non-empty string.")

    CAREER_SKILL_RELATIONSHIPS[role][skill].update({
        "relationship": relationship,
        "confidence": float(confidence),
        "confidence_level": (
            "high" if confidence >= 0.80
            else "medium" if confidence >= 0.50
            else "low"
        ),
        "source": source,
        "verified": verified
    })

set_skill_relationship(
    "AI Engineer",
    "Natural Language Processing",
    "PREFERRED_FOR",
    0.50,
    "curated_initial_classification"
)

set_skill_relationship(
    "AI Engineer",
    "FastAPI",
    "PREFERRED_FOR",
    0.50,
    "curated_initial_classification"
)