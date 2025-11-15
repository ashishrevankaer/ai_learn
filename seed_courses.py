# seed_courses.py
import json
from app import app
from models import db, Course

def make_course(domain, title, description, roadmap_list, resources_list):
    return Course(
        domain=domain,
        title=title,
        description=description,
        roadmap=json.dumps(roadmap_list),
        resources=json.dumps(resources_list)
    )

def seed():
    with app.app_context():
        db.create_all()
        existing = {(c.domain, c.title) for c in Course.query.all()}
        courses = []

        courses.append(make_course(
            "UI/UX Design",
            "UI/UX Design Roadmap",
            "A roadmap from basics of visual design to prototyping and testing.",
            ["Design fundamentals & typography","Color theory & layout","Wireframing","High-fidelity UI (Figma)","User research","Prototyping","Design systems","Portfolio projects"],
            [{"title":"Figma Learn","url":"https://www.figma.com/learn/","type":"tool"},{"title":"Don Norman - The Design of Everyday Things","url":"https://en.wikipedia.org/wiki/The_Design_of_Everyday_Things","type":"book"}]
        ))

        courses.append(make_course(
            "Cybersecurity",
            "Cybersecurity Roadmap",
            "From networking basics to penetration testing and incident response.",
            ["Networking fundamentals","OS basics (Linux/Windows)","Security fundamentals","OWASP Top 10","Penetration testing basics","Incident response","Certifications"],
            [{"title":"OWASP Top 10","url":"https://owasp.org/www-project-top-ten/","type":"guide"},{"title":"TryHackMe","url":"https://tryhackme.com/","type":"lab"}]
        ))

        courses.append(make_course(
            "Web Development",
            "Web Development Roadmap",
            "Full-stack web development path from HTML/CSS to deployment.",
            ["HTML & CSS","Responsive design","JavaScript & DOM","Modern JS & async","Frontend frameworks","Backend (Flask/Node)","Databases","Deployment"],
            [{"title":"MDN Web Docs","url":"https://developer.mozilla.org/","type":"docs"},{"title":"FreeCodeCamp","url":"https://www.freecodecamp.org/","type":"course"}]
        ))

        courses.append(make_course(
            "Data Analyst",
            "Data Analyst Roadmap",
            "Data cleaning, SQL, visualization and statistics for analysts.",
            ["Excel & spreadsheets","SQL","Pandas for data cleaning","Visualization","Statistics & hypothesis testing","Intro ML","Dashboards"],
            [{"title":"Kaggle Learn","url":"https://www.kaggle.com/learn","type":"course"},{"title":"Pandas docs","url":"https://pandas.pydata.org/","type":"docs"}]
        ))

        courses.append(make_course(
            "Data Science",
            "Data Science Roadmap",
            "From probability & stats to machine learning and deep learning.",
            ["Probability & statistics","Python for data analysis","Exploratory data analysis","Machine learning","Deep learning basics","Model deployment","Advanced topics"],
            [{"title":"Andrew Ng ML Course","url":"https://www.coursera.org/learn/machine-learning","type":"course"},{"title":"Fast.ai","url":"https://www.fast.ai/","type":"course"}]
        ))

        courses.append(make_course(
            "Marketing",
            "Digital Marketing Roadmap",
            "Content strategy, SEO, analytics and paid campaign planning.",
            ["Marketing fundamentals","Content creation","SEO basics","Social media strategy","Email marketing","Analytics & ADs","CRO"],
            [{"title":"Google Digital Garage","url":"https://learndigital.withgoogle.com/digitalgarage","type":"course"},{"title":"Moz Guide","url":"https://moz.com/beginners-guide-to-seo","type":"guide"}]
        ))

        courses.append(make_course(
            "Cloud Engineering",
            "Cloud Engineering Roadmap",
            "Cloud foundations, IaC, containers, and Kubernetes.",
            ["Cloud basics","Linux & networking","AWS/Azure/GCP basics","IaC (Terraform)","Containers & Kubernetes","CI/CD","Monitoring"],
            [{"title":"AWS Training","url":"https://aws.amazon.com/training","type":"platform"},{"title":"Kubernetes Docs","url":"https://kubernetes.io/docs/","type":"docs"}]
        ))

        courses.append(make_course(
            "Software Development",
            "Software Development Roadmap",
            "Programming fundamentals, data structures, and system design.",
            ["Programming fundamentals","Data structures & algorithms","Design patterns","Testing","System design basics","DevOps & CI/CD","Projects & portfolio"],
            [{"title":"System Design Primer","url":"https://github.com/donnemartin/system-design-primer","type":"repo"},{"title":"LeetCode","url":"https://leetcode.com/","type":"practice"}]
        ))

        added = 0
        for c in courses:
            key = (c.domain, c.title)
            if key not in existing:
                db.session.add(c)
                added += 1
        db.session.commit()
        print(f"Seed complete. Added {added} courses.")

if __name__ == "__main__":
    seed()
