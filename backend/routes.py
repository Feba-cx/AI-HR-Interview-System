from flask import jsonify, request
from ai.resume_parser import extract_resume_text
from ai.answer_evaluator import evaluate_answer
from ai.question_generator import generate_questions
from database import (
    save_candidate,
    save_interview,
    save_violation,
    get_dashboard_data,
    get_candidate,
    get_candidate_interviews
)
from flask import render_template
from ai.speech_to_text import(
    start_recording,
    stop_recording,
    transcribe_audio,
    get_current_audio_path
)
import os


def register_routes(app):

    @app.route("/")
    def home():
        return jsonify({
            "message": "AI HR Interview Backend Running"
        })
    



    @app.route("/questions", methods=["GET"])
    def questions():

        resume_path = os.path.join(
            "uploads",
            "resumes",
            "current_resume.pdf"
        )

        if not os.path.exists(resume_path):
            return jsonify({
                "error": "No resume uploaded."
            }), 404

        try:
            text = extract_resume_text(resume_path)

            question_list = generate_questions(text)

            return jsonify(question_list)

        except Exception as e:
            return jsonify({
                "error": str(e)
            }), 500
           




    @app.route("/start_recording", methods=["POST"])
    def start_recording_api():
        start_recording()
        return jsonify({"status": "Recording Started"})

    @app.route("/stop_recording", methods=["POST"])
    def stop_recording_api():
        audio = stop_recording()
        return jsonify({
            "status": "Recording Saved",
            "audio": audio
        })



    @app.route("/speech_to_text", methods=["POST"])
    def speech_to_text_api():

        try:

            audio_path = get_current_audio_path()

            if audio_path is None:

                return jsonify({
                    "error": "No recording available."
                }), 400

            print("Using audio:", audio_path)

            transcript = transcribe_audio(audio_path)

            return jsonify({
                "transcript": transcript,
                "audio_path": audio_path
            })

        except Exception as e:

            import traceback
            traceback.print_exc()

            return jsonify({
                "error": str(e)
            }), 500
        
    
    @app.route("/evaluate_answer", methods=["POST"])
    def evaluate_answer_api():

        data = request.get_json()

        question = data.get("question")
        answer = data.get("answer")

        if not question or not answer:
            return jsonify({
                "error": "Question and answer are required."
            }), 400

        result = evaluate_answer(question, answer)

        return jsonify(result)
    


    @app.route("/save_candidate", methods=["POST"])
    def save_candidate_api():

        data = request.get_json()

        name = data["name"]
        email = data["email"]
        resume_path = data["resume_path"]

        candidate_id = save_candidate(
            name,
            email,
            resume_path
        )

        return jsonify({
            "candidate_id": candidate_id
        })
    

    @app.route("/save_interview", methods=["POST"])
    def save_interview_api():

        try:    

            data = request.get_json()

            print("===== SAVE INTERVIEW =====")
            print(data)

            save_interview(

                data["candidate_id"],
                data["question"],
                data["answer"],
                data["transcript"],
                data["audio_path"],
                data["score"],
                data["feedback"]

            )

            print("Interview saved successfully")

            return jsonify({"status": "Interview Saved"})
        
        except Exception as e:
            import traceback
            traceback.print_exc()

            return jsonify({"error": str(e)}), 500


    @app.route("/dashboard")
    def dashboard():
        return render_template("dashboard.html")


    @app.route("/dashboard_data", methods=["GET"])
    def dashboard_data():

        data = get_dashboard_data()

        return jsonify(data)



    @app.route("/report/<int:candidate_id>")
    def report(candidate_id):

        candidate = get_candidate(candidate_id)

        interviews = get_candidate_interviews(candidate_id)

        return render_template(

            "report.html",

            candidate=candidate,

            interviews=interviews

        )




    