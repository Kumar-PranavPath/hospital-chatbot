
class AppointmentState:

    def __init__(self):
        self.patient_name = None
        self.department = None
        self.date = None
        self.time = None

    def get_next_question(self):

        if self.patient_name is None:
            return "What is your name?"

        if self.department is None:
            return "Which department would you like?"

        if self.date is None:
            return "What date would you prefer?"

        if self.time is None:
            return "What time would you prefer?"

        return "All appointment details have been provided."

    def is_complete(self):

        return (
            self.patient_name is not None
            and self.department is not None
            and self.date is not None
            and self.time is not None
        )


class CancellationState:

    def __init__(self):
        self.patient_name = None
        self.date = None
        self.time = None

    def get_next_question(self):

        if self.patient_name is None:
            return "What name was the appointment booked under?"

        if self.date is None:
            return "What was the appointment date?"

        if self.time is None:
            return "What was the appointment time?"

        return "All cancellation details have been provided."
