def generate_questions(resume_text):

    questions = []

    resume = resume_text.lower()

    # HR Questions
    questions.append("Tell me about yourself.")
    questions.append("Why do you want to work in our company?")

    # Technical Questions
    if "python" in resume:
        questions.append("Explain your experience with Python.")

    if "machine learning" in resume:
        questions.append("What is Machine Learning and where have you used it?")

    if "deep learning" in resume:
        questions.append("What is the difference between Machine Learning and Deep Learning?")

    if "cnn" in resume:
        questions.append("Explain how Convolutional Neural Networks work.")

    if "opencv" in resume:
        questions.append("How did you use OpenCV in your projects?")

    if "yolo" in resume:
        questions.append("Explain YOLO object detection and its advantages.")

    if "flask" in resume:
        questions.append("Explain the architecture of your Flask application.")

    if "nlp" in resume:
        questions.append("What NLP techniques have you worked with?")

    if "bert" in resume:
        questions.append("Explain the BERT model and your sentiment analysis project.")

    if "sql" in resume:
        questions.append("What SQL queries do you use most frequently?")

    # Project Questions
    if "proctored exam" in resume:
        questions.append("Explain your AI-Based Proctored Exam System.")

    if "visionaid" in resume:
        questions.append("Explain the VisionAid AR project.")

    if "vehicle detection" in resume:
        questions.append("How does your Vehicle Detection System work?")

    return questions