from kivy.uix.screenmanager import Screen
from kivy.core.window import Window
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.app import App
from datetime import datetime
from plyer import filechooser
from kivy.properties import (
    StringProperty,
    BooleanProperty
)
import requests
import shutil
import os


class LoginScreen(Screen):

    def login(self):
        self.manager.current = "dashboard"


class DashboardScreen(Screen):

    def upload_resume(self):

        file_path = filechooser.open_file(
            filters=[("PDF Files", "*.pdf")]
        )

        if not file_path:
            return

        source = file_path[0]

        project_root = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        destination_folder = os.path.join(
            project_root,
            "backend",
            "uploads",
            "resumes"
        )

        os.makedirs(destination_folder, exist_ok=True)

        destination = os.path.join(
            destination_folder,
            "current_resume.pdf"
        )

        shutil.copy2(source, destination)

        print("Resume Uploaded Successfully!")
        print(destination)

        try:

            response = requests.post(
                "http://127.0.0.1:5000/save_candidate",

                json={

                    "name": self.ids.name.text,

                    "email": self.ids.email.text,

                    "resume_path": destination
                }
            )

            result = response.json()

            app = App.get_running_app()

            setattr(app, "candidate_id", result["candidate_id"])

            print("Candidate ID:", app.candidate_id)

            print(
                "Candidate ID:",
                result["candidate_id"]
        
            )

            Popup(

                title="Success",

                content=Label(
                    text="Resume uploaded successfully."
                ),
                 size_hint=(0.7, 0.4)

            ).open()

        except Exception as e:

            import traceback
            traceback.print_exc()

            print("FULL ERROR:", e)

            Popup(
                title="Database Error",

                content=Label(text=str(e)),
                size_hint=(0.7, 0.4)
            ).open()




    def start_interview(self):

        if not hasattr(
            App.get_running_app(),
            "candidate_id"
        ):
            Popup(
                title="Resume Required",
                content=Label(
                    text="Please upload your resume first."
                ),
                size_hint=(0.7, 0.4)
            ).open()
            
            return

        self.manager.current = "interview"



class InterviewScreen(Screen):


    question = StringProperty("Loading questions...")

    transcript = StringProperty(
        "Your answer will appear here."
    )

    score = StringProperty("")

    feedback = StringProperty("")

    show_result = BooleanProperty(False)


    tab_switches = 0
    tab_switch_log = []


    def on_enter(self):

        Window.bind(on_focus=self.window_focus)

        if not hasattr(self, "interview_results"):
            self.interview_results = []

        self.ids.candidate_camera.start_camera()

        try:

            response = requests.get(
                "http://127.0.0.1:5000/questions"
            )

            self.questions = response.json()

            self.index = 0

            if len(self.questions) > 0:

                self.question = self.questions[0]

            else:

                self.question = "No questions generated."

        except Exception as e:

            self.question = "Cannot connect to backend."

            print(e)

    def window_focus(self, window, focused):
        if not focused:

            self.tab_switches += 1
            current_time =  datetime.now().strftime("%H:%M:%S")
            self.tab_switch_log.append(current_time)
            print(f"Window Lost Focus ({self.tab_switches})")
        
        else:
            print("Candidate returned.")


    def next_question(self):

        if self.index < len(self.questions) - 1:

            self.index += 1

            self.question = self.questions[self.index]

            self.transcript = (
                "Your answer will appear here."
            )

            self.score = "Score: --"

            self.feedback = (
                "Feedback will appear here."
            )

            self.show_result = False

        else:

            self.question = "Interview Completed."


    def start_recording(self):

        try:

            response = requests.post(
                "http://127.0.0.1:5000/start_recording"
            )

            print(response.json())

        except Exception as e:

            print("Recording Error:", e)


    def stop_recording(self):

        try:

            response = requests.post(
                "http://127.0.0.1:5000/stop_recording"
            )

            print(response.json())


            response = requests.post(
                "http://127.0.0.1:5000/speech_to_text"
            )

            result = response.json()


            if "transcript" not in result:

                print(
                    "Speech-to-Text Error:",
                    result
                )

                return


            self.transcript = result["transcript"]
            self.audio_path = result["audio_path"]

            print("Transcript:",self.transcript)


        except Exception as e:

            print("Speech Error:", e)


    def submit_answer(self):

        try:

            if (
                not self.transcript
                or self.transcript
                == "Your answer will appear here."
            ):

                print("No answer available.")

                return


            response = requests.post(

                "http://127.0.0.1:5000/evaluate_answer",

                json={

                    "question": self.question,

                    "answer": self.transcript

                }

            )


            result = response.json()


            if "score" in result:

                self.score = (

                    "Score: "

                    + str(result["score"])

                    + " / 10"

                )


                self.feedback = (

                    "Feedback: "

                    + result["feedback"]

                )


                interview_data = {

                    "question": self.question,

                    "answer": self.transcript,

                    "score": result["score"],

                    "feedback": result["feedback"]

                }


                self.interview_results.append(interview_data)

                print("Candidate ID:", App.get_running_app().candidate_id)
                print("Audio Path:", self.audio_path)

                save_response = requests.post(

                    "http://127.0.0.1:5000/save_interview",

                    json={

                        "candidate_id": App.get_running_app().candidate_id,

                        "question": self.question,

                        "answer": self.transcript,

                        "transcript": self.transcript,

                        "audio_path": self.audio_path,

                        "score": result["score"],

                        "feedback": result["feedback"]

                    }

                )

                print(save_response.status_code)
                print(save_response.text)


                print("Answer Saved Successfully")

                print(self.interview_results)

                print("Total Answer:", len(self.interview_results))



                self.show_result = True


            else:

                print("Evaluation Error:",result)

        except Exception as e:

            print("Evaluation Error:",e)


    def submit_interview(self):

        print("Interview Results:", self.interview_results)

        Window.unbind(on_focus=self.window_focus)

        self.ids.candidate_camera.stop_camera()

        report_screen = self.manager.get_screen("report")

        report_screen.show_report(self.interview_results,
                                  self.tab_switches,
                                  self.tab_switch_log)

        self.manager.current = "report"

        

class ReportScreen(Screen):

    report_text = StringProperty(
        "Interview Report"
    )

    def show_report(self,
                    results,
                    tab_switches,
                    tab_switch_log):

        if not results:

            self.report_text = (
                "No interview results available."
            )

            return


        total_score = 0

        report = ""

        for index, result in enumerate(
            results,
            start=1
        ):

            score = result["score"]

            total_score += score


            report += (

                f"Question {index}\n"

                f"Score: {score} / 10\n"

                f"Feedback: "
                f"{result['feedback']}\n\n"

            )


        average_score = (
            total_score / len(results)
        )


        report += (

            "====================\n"

            f"FINAL SCORE: "
            f"{average_score:.2f} / 10\n"

            "===================="

        )

        report += "\nCandidate Monitoring\n"

        report += "------------------------\n"

        report += f"Application Switches : {tab_switches}\n\n"

        if len(tab_switch_log) > 0:

            report += "Switch Times:\n"

            for switch_time in tab_switch_log:

                report += f"• {switch_time}\n"

        else:

            report += "No application switching detected.\n"


        self.report_text = report

class AdminDashboardScreen(Screen):

    total_candidates = StringProperty("0")
    total_interviews = StringProperty("0")
    average_score = StringProperty("0")
    total_violations = StringProperty("0")
    recent_candidates = StringProperty("Loading...")

    def on_enter(self):
        self.load_dashboard()

    def load_dashboard(self):

        try:

            response = requests.get(
                "http://127.0.0.1:5000/dashboard_data"
            )

            data = response.json()

            self.total_candidates = str(
                data["total_candidates"]
            )

            self.total_interviews = str(
                data["total_interviews"]
            )

            self.average_score = str(
                data["average_score"]
            )

            self.total_violations = str(
                data["total_violations"]
            )

            text = ""

            for candidate in data["recent_candidates"]:

                text += (
                    candidate["name"]
                    + " ("
                    + candidate["email"]
                    + ")\n"
                )

            self.recent_candidates = text

        except Exception as e:

            print(e)

            self.recent_candidates = (
                "Unable to load dashboard."
            )