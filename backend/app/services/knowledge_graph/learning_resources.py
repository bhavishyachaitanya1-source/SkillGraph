
from app.services.knowledge_graph.learning_roadmap import (
    generate_career_roadmap
)

from app.database import SessionLocal


# ---------------------------------------------------------
# CURATED LEARNING RESOURCES
# ---------------------------------------------------------

LEARNING_RESOURCES = {

    "Python": [
        {
            "title": "Official Python Tutorial",
            "platform": "Python Documentation",
            "url": "https://docs.python.org/3/tutorial/",
            "type": "Documentation",
            "cost": "Free"
        },
        {
            "title": "Python for Everybody",
            "platform": "freeCodeCamp",
            "url": "https://www.freecodecamp.org/learn/",
            "type": "Course",
            "cost": "Free"
        }
    ],

    "SQL": [
        {
            "title": "SQL Tutorial",
            "platform": "W3Schools",
            "url": "https://www.w3schools.com/sql/",
            "type": "Tutorial",
            "cost": "Free"
        },
        {
            "title": "SQLBolt",
            "platform": "SQLBolt",
            "url": "https://sqlbolt.com/",
            "type": "Interactive Course",
            "cost": "Free"
        }
    ],

    "Machine Learning": [
        {
            "title": "Machine Learning Specialization",
            "platform": "DeepLearning.AI and Stanford",
            "url": "https://www.coursera.org/specializations/machine-learning-introduction",
            "type": "Course",
            "cost": "Paid / Audit options"
        },
        {
            "title": "Machine Learning Crash Course",
            "platform": "Google",
            "url": "https://developers.google.com/machine-learning/crash-course",
            "type": "Course",
            "cost": "Free"
        }
    ],

    "Deep Learning": [
        {
            "title": "Deep Learning Specialization",
            "platform": "DeepLearning.AI",
            "url": "https://www.coursera.org/specializations/deep-learning",
            "type": "Course",
            "cost": "Paid / Audit options"
        },
        {
            "title": "PyTorch Tutorials",
            "platform": "PyTorch",
            "url": "https://pytorch.org/tutorials/",
            "type": "Documentation",
            "cost": "Free"
        }
    ],

    "Natural Language Processing": [
        {
            "title": "Natural Language Processing Course",
            "platform": "Hugging Face",
            "url": "https://huggingface.co/learn/nlp-course/",
            "type": "Course",
            "cost": "Free"
        },
        {
            "title": "NLTK Book",
            "platform": "NLTK",
            "url": "https://www.nltk.org/book/",
            "type": "Book",
            "cost": "Free"
        }
    ],

    "Artificial Intelligence": [
        {
            "title": "Elements of AI",
            "platform": "University of Helsinki",
            "url": "https://www.elementsofai.com/",
            "type": "Course",
            "cost": "Free"
        },
        {
            "title": "AI for Everyone",
            "platform": "DeepLearning.AI",
            "url": "https://www.coursera.org/learn/ai-for-everyone",
            "type": "Course",
            "cost": "Paid / Audit options"
        }
    ],

    "NumPy": [
        {
            "title": "NumPy Quickstart",
            "platform": "NumPy Documentation",
            "url": "https://numpy.org/doc/stable/user/quickstart.html",
            "type": "Documentation",
            "cost": "Free"
        },
        {
            "title": "NumPy Tutorial",
            "platform": "W3Schools",
            "url": "https://www.w3schools.com/python/numpy/",
            "type": "Tutorial",
            "cost": "Free"
        }
    ],

    "Pandas": [
        {
            "title": "Getting Started with Pandas",
            "platform": "Pandas Documentation",
            "url": "https://pandas.pydata.org/docs/getting_started/",
            "type": "Documentation",
            "cost": "Free"
        },
        {
            "title": "Pandas Tutorial",
            "platform": "Kaggle",
            "url": "https://www.kaggle.com/learn/pandas",
            "type": "Course",
            "cost": "Free"
        }
    ],

    "Data Analysis": [
        {
            "title": "Data Analysis with Python",
            "platform": "freeCodeCamp",
            "url": "https://www.freecodecamp.org/learn/",
            "type": "Course",
            "cost": "Free"
        },
        {
            "title": "Data Analysis",
            "platform": "Kaggle",
            "url": "https://www.kaggle.com/learn",
            "type": "Course",
            "cost": "Free"
        }
    ],

    "Data Visualization": [
        {
            "title": "Matplotlib Tutorials",
            "platform": "Matplotlib",
            "url": "https://matplotlib.org/stable/tutorials/",
            "type": "Documentation",
            "cost": "Free"
        },
        {
            "title": "Seaborn Tutorial",
            "platform": "Seaborn",
            "url": "https://seaborn.pydata.org/tutorial.html",
            "type": "Documentation",
            "cost": "Free"
        }
    ],

    "React": [
        {
            "title": "React Learn",
            "platform": "React Documentation",
            "url": "https://react.dev/learn",
            "type": "Documentation",
            "cost": "Free"
        },
        {
            "title": "React Tutorial",
            "platform": "freeCodeCamp",
            "url": "https://www.freecodecamp.org/learn/",
            "type": "Course",
            "cost": "Free"
        }
    ],

    "FastAPI": [
        {
            "title": "FastAPI Official Tutorial",
            "platform": "FastAPI",
            "url": "https://fastapi.tiangolo.com/tutorial/",
            "type": "Documentation",
            "cost": "Free"
        }
    ],

    "Git": [
        {
            "title": "Git Book",
            "platform": "Git",
            "url": "https://git-scm.com/book/en/v2",
            "type": "Book",
            "cost": "Free"
        },
        {
            "title": "Learn Git Branching",
            "platform": "Learn Git Branching",
            "url": "https://learngitbranching.js.org/",
            "type": "Interactive Tutorial",
            "cost": "Free"
        }
    ],

    "GitHub": [
        {
            "title": "GitHub Skills",
            "platform": "GitHub",
            "url": "https://skills.github.com/",
            "type": "Interactive Course",
            "cost": "Free"
        },
        {
            "title": "GitHub Documentation",
            "platform": "GitHub",
            "url": "https://docs.github.com/en",
            "type": "Documentation",
            "cost": "Free"
        }
    ],

    "HTML": [
        {
            "title": "HTML Tutorial",
            "platform": "MDN",
            "url": "https://developer.mozilla.org/en-US/docs/Web/HTML",
            "type": "Documentation",
            "cost": "Free"
        }
    ],

    "CSS": [
        {
            "title": "CSS Tutorial",
            "platform": "MDN",
            "url": "https://developer.mozilla.org/en-US/docs/Web/CSS",
            "type": "Documentation",
            "cost": "Free"
        },
        {
            "title": "Flexbox Froggy",
            "platform": "Flexbox Froggy",
            "url": "https://flexboxfroggy.com/",
            "type": "Interactive Tutorial",
            "cost": "Free"
        }
    ],

    "JavaScript": [
        {
            "title": "JavaScript Guide",
            "platform": "MDN",
            "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
            "type": "Documentation",
            "cost": "Free"
        },
        {
            "title": "JavaScript Algorithms and Data Structures",
            "platform": "freeCodeCamp",
            "url": "https://www.freecodecamp.org/learn/",
            "type": "Course",
            "cost": "Free"
        }
    ],

    "PostgreSQL": [
        {
            "title": "PostgreSQL Official Tutorial",
            "platform": "PostgreSQL",
            "url": "https://www.postgresql.org/docs/current/tutorial.html",
            "type": "Documentation",
            "cost": "Free"
        }
    ]
}


# ---------------------------------------------------------
# GET RESOURCES FOR A SKILL
# ---------------------------------------------------------

def get_learning_resources(skill_name):

    if not skill_name:
        return []

    normalized_name = skill_name.strip().lower()

    for skill, resources in LEARNING_RESOURCES.items():

        if skill.lower() == normalized_name:
            return resources

    return []


# ---------------------------------------------------------
# ADD RESOURCES TO EACH ROADMAP STEP
# ---------------------------------------------------------

def recommend_resources_for_roadmap(roadmap):

    learning_steps = roadmap.get("learning_steps", [])

    for step in learning_steps:

        skill_name = step.get("skill", "")

        resources = get_learning_resources(skill_name)

        step["recommended_resources"] = resources

        step["resource_count"] = len(resources)

    return roadmap


# ---------------------------------------------------------
# GENERATE COMPLETE LEARNING RESOURCE REPORT
# ---------------------------------------------------------

def generate_learning_resource_report(
    resume_id,
    career_role,
    db,
    user_id=None
):

    career_roadmap = generate_career_roadmap(
        resume_id,
        career_role,
        db,
        user_id=user_id
    )

    enriched_roadmap = recommend_resources_for_roadmap(
        career_roadmap["roadmap"]
    )

    return {

        "resume_id": resume_id,

        "career_role": career_role,

        "current_match_score": career_roadmap[
            "current_match_score"
        ],

        "learning_roadmap": enriched_roadmap

    }


# ---------------------------------------------------------
# TEST THE LEARNING RESOURCE SERVICE
# ---------------------------------------------------------

if __name__ == "__main__":

    db = SessionLocal()

    try:

        resume_id = 46

        career_role = "AI Engineer"

        # User ID 6 is the authenticated test user
        report = generate_learning_resource_report(
            resume_id,
            career_role,
            db,
            user_id=6
        )

        roadmap = report["learning_roadmap"]

        print("\nSKILLGRAPH LEARNING RESOURCE RECOMMENDATIONS")

        print("--------------------------------------------")

        print("Resume ID:", report["resume_id"])

        print("Target Career:", report["career_role"])

        print(
            "Current Match:",
            str(report["current_match_score"]) + "%"
        )

        print(
            "Total Learning Skills:",
            roadmap["total_learning_skills"]
        )

        print(
            "Estimated Learning Hours:",
            roadmap["total_estimated_hours"]
        )

        for step in roadmap["learning_steps"]:

            print(
                f"\nStep {step['step']}: {step['skill']}"
            )

            print(
                "Learning Reason:",
                step.get("learning_reason", "Not specified")
            )

            print(
                "Estimated Hours:",
                step["estimated_learning_hours"]
            )

            print(
                "Priority:",
                step["priority"]
            )

            print(
                "\nRecommended Resources:"
            )

            if not step["recommended_resources"]:

                print("No resources added yet.")

            for resource in step["recommended_resources"]:

                print("Title:", resource["title"])
                print("Platform:", resource["platform"])
                print("URL:", resource["url"])
                print("Type:", resource["type"])
                print("Cost:", resource["cost"])

    except ValueError as error:

        print("Error:", error)

    finally:

        db.close()
