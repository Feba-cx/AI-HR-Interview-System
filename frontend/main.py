from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager

from screens import (
    LoginScreen,
    DashboardScreen,
    InterviewScreen,
    ReportScreen,
    AdminDashboardScreen
)

from widgets import CameraWidget


class WindowManager(ScreenManager):
    pass


class AIHRInterviewApp(App):

    def build(self):

        Builder.load_file("ui.kv")

        sm = WindowManager()

        sm.add_widget(
            LoginScreen(name="login")
        )

        sm.add_widget(
            DashboardScreen(name="dashboard")
        )

        sm.add_widget(
            InterviewScreen(name="interview")
        )

        sm.add_widget(
            ReportScreen(name="report")
        )

        sm.add_widget(AdminDashboardScreen(name="admin"))

        return sm


if __name__ == "__main__":

    AIHRInterviewApp().run()
   