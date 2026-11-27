from ai.resume_parser import extract_resume_text
from ai.question_generator import generate_questions

resume_path = "uploads/resumes/feba_resume.pdf"

resume_text = extract_resume_text(resume_path)

questions = generate_questions(resume_text)

print("\nGenerated Interview Questions:\n")

for i, question in enumerate(questions, start=1):
    print(f"{i}. {question}")