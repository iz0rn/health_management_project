"""건강정보 관리 GUI를 실행하는 프로그램 진입점입니다."""

from modules.health_gui import main as gui_main


def run_gui():
    """건강정보 GUI를 실행합니다."""
    gui_main()


if __name__ == "__main__":
    run_gui()