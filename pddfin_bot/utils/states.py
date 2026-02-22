from aiogram.fsm.state import State, StatesGroup


class ExamState(StatesGroup):
    in_exam = State()


class ExamMistakesState(StatesGroup):
    in_exam = State()
