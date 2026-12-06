
from app.services.resume_analyzer import extract_skills


sample_resume = """
I am a CSE student with knowledge of Python,
Java, SQL, Machine Learning and Artificial Intelligence.

I have worked with Pandas, NumPy, React,
FastAPI and PostgreSQL.

My soft skills include Presentation Skills,
Time Management and Problem Solving.
"""


skills = extract_skills(sample_resume)

print("\nSKILLGRAPH - RESUME ANALYSIS")
print("--------------------------------")

for skill in skills:
    print(f"Skill: {skill['name']}")
    print(f"Evidence: {skill['evidence']}")
    print(f"Proficiency: {skill['proficiency']}")
    print("--------------------------------")
