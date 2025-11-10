import os
import requests
from bs4 import BeautifulSoup

# ---------- CONFIG ----------
EMAIL = "dawsonmatthews@mines.edu"
PASSWORD = "#6%5UCKD5nGQeTLK"

COURSES = {
    "290815": "Intro to Computer Science/Assignments",
    "324697": "Intro to Computer Science/Exams",
    "313479": "Physics",
    "304375": "Calculus II",
    "388858": "Programming Concepts",
    "353045": "Calculus III",
    "444432": "Data Structures and Algorithms",
    "454455": "Intro to Linux",
    "449770": "Chemistry",
    "417539": "Differential Equations",
    "944738": "Cryptography",
}

DOWNLOAD_DIR = "assignments/"
# ----------------------------

BASE_URL = "https://www.gradescope.com"
LOGIN_URL = "https://www.gradescope.com/login"

session = requests.Session()

def login():
    # Get CSRF token
    r = session.get(LOGIN_URL)
    soup = BeautifulSoup(r.text, "html.parser")
    csrf = soup.find("input", {"name": "authenticity_token"})["value"]

    payload = {
        "utf8": "✓",
        "session[email]": EMAIL,
        "session[password]": PASSWORD,
        "authenticity_token": csrf,
    }

    r = session.post(LOGIN_URL, data=payload)
    if r.url == f"https://www.gradescope.com/account":
        print("✅ Logged in successfully")
    else:
        print("❌ Login failed")
        exit(1)

def get_course_title(course_url):
    r = session.get(course_url)
    soup = BeautifulSoup(r.text, "html.parser")

    class_descriptions = soup.find_all("div", class_="courseDashboard--panel courseDashboard--panel-description")
    class_name = class_descriptions[0]

    return class_name

def get_assignments(course_url):
    r = session.get(course_url)
    soup = BeautifulSoup(r.text, "html.parser")

    assignments = []
    links = soup.find_all("th", class_="table--primaryLink")
    for a in links:
        name = a.text.strip()
        a_tag = a.find("a")

        if a_tag is None:
            continue

        href = a_tag["href"]

        link = f"https://www.gradescope.com/{href}"
        assignments.append((name, link))
    return assignments

def download_graded_copy(assignment_name, assignment_url, output_directory):
    download_url = f"{assignment_url}.pdf"
    pdf = session.get(download_url)

    os.makedirs(output_directory, exist_ok=True)
    filename = os.path.join(output_directory, f"{assignment_name.replace("/", "\/")}.pdf")

    with open(filename, "wb") as f:
        f.write(pdf.content)

    print(f"⬇ Downloaded {assignment_name} → {filename}")

if __name__ == "__main__":
    login()

    for course_id in COURSES:
        course_url = f"{BASE_URL}/courses/{course_id}"
        course_name = COURSES[course_id]
        assignments = get_assignments(course_url)
        print(f"Found {len(assignments)} assignments for {course_name}")

        download_dir =  os.path.join(DOWNLOAD_DIR, course_name)
        for name, url in assignments:
            download_graded_copy(name, url, download_dir)
